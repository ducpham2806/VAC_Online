import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, harvestQty, MAX_POND_MUD, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave, seedForTile } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const gap = 1_000;
const run = (save: FarmSave, now: number, ...actions: Action[]) =>
  applyActions(save, actions, { now, gameStage: 1, slice: true, season: "XUAN", rng: () => 0 });
function reopen(save: FarmSave): FarmSave {
  const value = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!value) throw Error("Không mở được điền trang thử.");
  return value;
}
function pondKey(index: number) {
  const pos = ANIMAL_SLOTS.filter(slot => slot.kind === "FISH")[index];
  if (!pos) throw Error("Thiếu chỗ Cá Rô trên bản đồ.");
  return plotId(pos.x, pos.y);
}

it.each([[0, 2, 2], [2, 0, 1]] as const)("keeps fish %s and %s separate after reopening with %s spare mud", (first, second, headroom) => {
  const fishId = SLOT_SPECIES.FISH;
  const fish = findItem(fishId);
  const duckSlot = ANIMAL_SLOTS.find(slot => slot.kind === "DUCK");
  if (!fish || !duckSlot) throw Error("Thiếu dữ liệu Cá Rô hoặc mép ao.");
  const a = pondKey(first), b = pondKey(second), shore = plotId(duckSlot.x, duckSlot.y);
  const planted = (tileId: string, itemId = fishId): Action => ({ type: "PLANT", tileId, itemId });
  const collect = (tileId: string): Action => ({ type: "HARVEST", tileId });
  const take = (save: FarmSave, key: string) => {
    const tile = save.tiles.find(t => t.id === key);
    if (!tile) throw Error("Thiếu ô " + key);
    return tile;
  };
  const fresh = newSliceSave(at), land = fresh.tiles.find(tile => tile.zoneType === "LAND");
  if (!land) throw Error("Thiếu ruộng trong điền trang.");
  const initial = reopen({
    ...fresh, level: sliceUnlockLevel(fish), pondMudCounter: MAX_POND_MUD - headroom,
    gold: 3 * fish.buyCostGold,
  });
  expect(seedForTile(take(initial, a), "CROP_01")).toBe(fishId);
  expect(seedForTile(take(initial, shore), fishId)).toBe(SLOT_SPECIES.DUCK);
  expect(seedForTile(land, "CROP_01")).toBe("CROP_01");

  const early = run(initial, at, planted(shore), planted(land.id), planted(a, "CROP_01"), planted(a));
  expect(early.results.map(r => r.ok)).toEqual([false, false, false, true]);
  expect(early.results.slice(0, 3).map(r => r.message)).toEqual([
    "⚠️ Chỗ này không nuôi loài đó.", "⚠️ Vật nuôi phải thả ở chuồng hoặc ao.", "⚠️ Chỗ này không nuôi loài đó.",
  ]);
  expect(early.ledger).toEqual([{ currency: "GOLD", delta: -fish.buyCostGold, balance_after: 2 * fish.buyCostGold, reason: "PLANT", ref: fishId }]);
  const paid = run(reopen(early.save), at + gap, planted(a), planted(b));
  expect(paid.results.map(r => r.ok)).toEqual([false, true]);
  expect(paid.ledger).toEqual([{ currency: "GOLD", delta: -fish.buyCostGold, balance_after: fish.buyCostGold, reason: "PLANT", ref: fishId }]);
  const saved = reopen(paid.save);
  expect(saved.tiles.filter(t => t.id !== a && t.id !== b)).toEqual(initial.tiles.filter(t => t.id !== a && t.id !== b));
  const duration = growMs(fish, saved.region), dueA = at + duration, dueB = dueA + gap;
  const cycles = harvestCycles(fish);
  expect(cycles).toBeGreaterThan(1);
  expect(take(saved, a)).toMatchObject({ itemId: fishId, matureAt: dueA, harvestsLeft: cycles, zoneType: "POND" });
  expect(take(saved, b)).toMatchObject({ itemId: fishId, matureAt: dueB, harvestsLeft: cycles, zoneType: "POND" });

  const wait = run(saved, dueA - 1, { type: "WATER", tileId: a }, collect(a), collect(b));
  expect(wait.results.map(r => r.ok)).toEqual([false, false, false]);
  expect(wait.save.tiles).toEqual(saved.tiles);
  expect(wait.save.pondMudCounter).toBe(initial.pondMudCounter);
  expect(wait.ledger).toEqual([]);

  const firstTake = run(reopen(wait.save), dueA, collect(b), collect(a), collect(a));
  expect(firstTake.results.map(r => r.ok)).toEqual([false, true, false]);
  expect(firstTake.ledger).toEqual([]);
  const middle = reopen(firstTake.save);
  const qtyA = harvestQty(fish, take(saved, a), saved.region);
  expect(qtyA).toBeGreaterThan(0);
  expect(middle.inventory[fishId]).toBe(qtyA);
  expect(middle.pondMudCounter).toBe(initial.pondMudCounter + 1);
  expect(take(middle, b)).toEqual(take(saved, b));
  expect(take(middle, a)).toMatchObject({ matureAt: dueA + duration, harvestsLeft: cycles - 1 });

  const otherTake = run(middle, dueB, collect(a), collect(b), collect(b));
  expect(otherTake.results.map(r => r.ok)).toEqual([false, true, false]);
  expect(otherTake.ledger).toEqual([]);
  const final = reopen(otherTake.save);
  const qtyB = harvestQty(fish, take(saved, b), saved.region);
  const progress = applyXp(saved.level, saved.xp, 2 * fish.xpReward);
  expect(final).toMatchObject({
    inventory: { [fishId]: qtyA + qtyB }, pondMudCounter: MAX_POND_MUD,
    gold: saved.gold, gems: saved.gems, xp: progress.xp, level: progress.level,
    counters: { [COUNTER.harvest(fishId)]: 2 },
  });
  expect(take(final, a)).toEqual(take(middle, a));
  expect(take(final, b)).toMatchObject({ matureAt: dueB + duration, harvestsLeft: cycles - 1 });
});
