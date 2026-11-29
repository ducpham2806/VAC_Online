import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES } from "../src/data/sliceContent";
import { estateOf, MAT_GO, plotId, REPAIRS } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86_400_000;
const species = SLOT_SPECIES.HEN;
const authoredSlots = ANIMAL_SLOTS.filter(slot => slot.kind === "HEN");
const run = (save: FarmSave, at: number, ...actions: Action[]) =>
  applyActions(save, actions, { now: at, gameStage: 1, slice: false, rng: () => 0 });

function reopen(save: FarmSave): FarmSave {
  const restored = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!restored) throw Error("Không mở được bản lưu chuồng mẫu.");
  return restored;
}

it.each([0, 3])("buys one hen only on the fresh action after coop restoration (slot %i)", index => {
  const animal = findItem(species), coords = authoredSlots[index], coop = REPAIRS.COOP;
  const wood = coop.mats[MAT_GO];
  if (!animal || !coords || !wood) throw Error("Thiếu Gà Ri, ô chuồng hoặc vật liệu chuẩn.");
  const key = plotId(coords.x, coords.y);
  const opening = newSliceSave(now);
  const reserve = animal.buyCostGold * 2;
  const start = reopen({
    ...opening, level: animal.unlockLevel, gold: coop.gold + reserve, inventory: { [MAT_GO]: wood },
  });
  const stock: Action = { type: "PLANT", tileId: key, itemId: species };
  const fix: Action = { type: "REPAIR", structureId: "COOP" };
  const tile = (save: FarmSave) => save.tiles.find(t => t.id === key);
  const outside = (save: FarmSave) => save.tiles.filter(t => t.zoneType !== "COOP");
  expect(tile(start)).toBeUndefined();

  const arrival = run(start, now, stock, fix, fix);
  expect(arrival.results.map(row => row.ok)).toEqual([false, true, false]);
  expect(arrival.results[0].message).toMatch(/Không tìm thấy ô đất/);
  expect(arrival.ledger).toEqual([{
    reason: "REPAIR", currency: "GOLD", ref: "COOP", delta: -coop.gold, balance_after: reserve,
  }]);
  const repaired = reopen(arrival.save);
  expect(estateOf(repaired).repaired).toEqual(["COOP"]);
  expect(repaired).toMatchObject({
    gold: reserve, gems: start.gems, level: start.level, xp: start.xp,
    stamina: start.stamina, inventory: { [MAT_GO]: 0 }, fengShuiScore: start.fengShuiScore + coop.fengShui,
  });
  expect(outside(repaired)).toEqual(outside(start));
  expect(repaired.tiles.filter(t => t.zoneType === "COOP").map(t => [t.id, t.tileX, t.tileY, t.itemId]))
    .toEqual(authoredSlots.map(p => [plotId(p.x, p.y), p.x, p.y, null]));
  const dx = 5;
  const retry = run(repaired, now + dx, stock);
  expect(retry.results.map(row => row.ok)).toEqual([true]);
  expect(retry.ledger).toEqual([{
    reason: "PLANT", currency: "GOLD", ref: species, delta: -animal.buyCostGold, balance_after: animal.buyCostGold,
  }]);
  const occupied = reopen(retry.save);
  expect(tile(occupied)).toMatchObject({
    id: key, tileX: coords.x, tileY: coords.y, zoneType: "COOP",
    itemId: species, plantedAt: now + dx, matureAt: now + dx + growMs(animal, opening.region),
    harvestsLeft: harvestCycles(animal),
  });
  expect(occupied.tiles.filter(t => t.itemId === species)).toHaveLength(1);
  expect(occupied.tiles.filter(t => t.id !== key)).toEqual(repaired.tiles.filter(t => t.id !== key));

  const duplicate = run(occupied, now + dx + 1, stock);
  expect(duplicate.results.map(row => row.ok)).toEqual([false]);
  expect(duplicate.results[0].message).toMatch(/đang có cây\/vật nuôi/);
  expect(duplicate.ledger).toEqual([]);
  expect(reopen(duplicate.save)).toEqual({ ...occupied, staminaUpdatedAt: now + dx + 1 });
});
