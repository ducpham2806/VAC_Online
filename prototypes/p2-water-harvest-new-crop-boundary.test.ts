import { expect, it } from "vitest";
import { sliceUnlockLevel } from "../src/data/sliceContent";
import { findItem, growMs, harvestQty, WATER_TIME_CUT, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
function run(saved: FarmSave, now: number, ...intents: unknown[]) {
  const actions = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!actions) throw Error("Lô gieo/tưới/gặt mẫu không đọc được.");
  return serverApply(JSON.parse(JSON.stringify(saved)), actions, now, () => .5);
}

it.each([
  ["NORTH", "CROP_01", 1, 0],
  ["CENTRAL", "CROP_05", 7, 1],
] as const)("waters once near %s maturity and renews it only for the next crop", (region, itemId, leadMs, cutMs) => {
  const seed = findItem(itemId), farm = newSliceSave(at);
  const [plot, other] = farm.tiles.filter(x => x.zoneType === "LAND");
  if (!seed || !plot || !other) throw Error("Thiếu dữ liệu giống hoặc ruộng.");
  const state = { ...farm, region, level: sliceUnlockLevel(seed) };
  const tile = (s: FarmSave) => s.tiles.find(x => x.id === plot.id);
  const sow = { type: "PLANT", itemId, tileId: plot.id };
  const water = { type: "WATER", tileId: plot.id };
  const reap = { type: "HARVEST", tileId: plot.id };

  const first = run(state, at, water, sow, sow);
  expect(first.results.map(r => r.ok)).toEqual([false, true, false]);
  expect(first.ledger).toEqual([{ currency: "GOLD", delta: -seed.buyCostGold,
    balance_after: state.gold - seed.buyCostGold, reason: "PLANT", ref: itemId }]);
  const naturalAt = at + growMs(seed, region);
  expect(tile(first.save)).toMatchObject({ itemId, watered: false, matureAt: naturalAt });
  expect(first.save.counters?.[COUNTER.WATER] ?? 0).toBe(0);

  const wetAt = naturalAt - leadMs;
  const due = naturalAt - cutMs;
  const wrongHarvest = run(first.save, wetAt, reap, water);
  expect(wrongHarvest.results.map(r => r.ok)).toEqual([false, true]);
  expect(wrongHarvest.ledger).toEqual([]);
  expect(tile(wrongHarvest.save)).toMatchObject({ itemId, watered: true, matureAt: due });
  expect(wrongHarvest.save.inventory).toEqual(first.save.inventory);
  expect(wrongHarvest.save.counters?.[COUNTER.WATER]).toBe(1);

  const near = run(wrongHarvest.save, due - 1, water, reap);
  expect(near.results.map(r => r.ok)).toEqual([false, false]);
  expect(near.results[0]?.message).toContain("đã được tưới");
  expect(near.results[1]?.message).toContain("Chưa chín");
  expect(near.ledger).toEqual([]);
  expect(tile(near.save)).toEqual(tile(wrongHarvest.save));

  const ripe = run(near.save, due, water, reap, reap);
  expect(ripe.results.map(r => r.ok)).toEqual([false, true, false]);
  expect(ripe.results[0]?.message).toContain("Đã chín");
  expect(ripe.results[2]?.message).toContain("đang trống");
  expect(ripe.ledger).toEqual([]);
  expect(tile(ripe.save)).toMatchObject({ itemId: null, watered: false, matureAt: null, mudApplied: false });
  const planted = tile(first.save);
  if (!planted) throw Error("Không có trạng thái ô lúc gieo.");
  expect(ripe.save.inventory[itemId]).toBe(harvestQty(seed, planted, region));
  expect(ripe.save.counters).toMatchObject({ [COUNTER.WATER]: 1, [COUNTER.harvest(itemId)]: 1 });
  const progress = applyXp(state.level, state.xp, seed.xpReward);
  expect([ripe.save.level, ripe.save.xp]).toEqual([progress.level, progress.xp]);

  const again = run(ripe.save, due, water, sow, reap, water);
  expect(again.results.map(r => r.ok)).toEqual([false, true, false, true]);
  expect(again.ledger).toEqual([{ currency: "GOLD", delta: -seed.buyCostGold,
    balance_after: state.gold - 2 * seed.buyCostGold, reason: "PLANT", ref: itemId }]);
  const dur = growMs(seed, region);
  expect(tile(again.save)).toMatchObject({ itemId, plantedAt: due, watered: true,
    matureAt: due + dur - Math.floor(dur * WATER_TIME_CUT) });
  expect(again.save.inventory).toEqual(ripe.save.inventory);
  expect(again.save.counters).toMatchObject({ [COUNTER.WATER]: 2, [COUNTER.harvest(itemId)]: 1 });
  expect(again.save.tiles.find(x => x.id === other.id)).toEqual(other);
});
