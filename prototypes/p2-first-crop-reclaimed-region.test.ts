import { expect, it } from "vitest";
import { estateOf, plotId, reclaimCost, RECLAIM_REGIONS } from "../src/domain/estate";
import { EXPAND_STAMINA, findItem, harvestQty, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const seed = "CROP_01";
const spring = SEASON_EPOCH_MS + 86_400_000;
const apply = (save: FarmSave, now: number, actions: readonly Action[]) =>
  applyActions(save, actions, { now, gameStage: 1, slice: false, rng: () => 0 });

function reopen(save: FarmSave): FarmSave {
  const restored = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!restored) throw Error("Bản lưu không mở lại được.");
  return restored;
}

it.each([0, 1] as const)("requires a fresh planting action for the first crop on reclaim region %d", regionIndex => {
  const crop = findItem(seed);
  const patch = RECLAIM_REGIONS[regionIndex];
  const opening = newSliceSave(spring);
  const sentinel = opening.tiles.find(t => t.zoneType === "LAND");
  if (!crop || !patch?.length || !sentinel) throw Error("Thiếu dữ liệu điền trang thử.");
  const cell = patch[0];
  const id = plotId(cell.x, cell.y);
  const plant = (tileId: string): Action => ({ type: "PLANT", tileId, itemId: seed });
  const reclaim = (r: number): Action => ({ type: "RECLAIM", regionIndex: r });
  const reap: Action = { type: "HARVEST", tileId: id };
  const tile = (save: FarmSave, tileId = id) => save.tiles.find(t => t.id === tileId);
  const reserve = crop.buyCostGold * 2 + reclaimCost(0) + reclaimCost(1);
  const prepared = apply({ ...opening, gold: reserve }, spring, [
    plant(sentinel.id), ...(regionIndex === 1 ? [reclaim(0)] : []),
  ]);
  expect(prepared.results.every(result => result.ok)).toBe(true);
  const pre = reopen(prepared.save);
  expect(estateOf(pre).reclaimed).toBe(regionIndex);
  expect(tile(pre)).toBeUndefined();

  const open = apply(pre, spring, [plant(id), reclaim(regionIndex)]);
  expect(open.results.map(r => r.ok)).toEqual([false, true]);
  expect(open.ledger.map(r => [r.reason, r.currency, r.delta])).toEqual([
    ["RECLAIM", "GOLD", -reclaimCost(regionIndex)], ["RECLAIM", "STAMINA", -EXPAND_STAMINA],
  ]);
  const soil = reopen(open.save);
  expect(estateOf(soil).reclaimed).toBe(regionIndex + 1);
  expect(soil.tiles.length - pre.tiles.length).toBe(patch.length);
  expect(new Set(soil.tiles.map(t => t.id)).size).toBe(soil.tiles.length);
  expect(soil.inventory).toEqual(pre.inventory);
  expect(tile(soil)).toMatchObject({ tileX: cell.x, tileY: cell.y, zoneType: "LAND", itemId: null });
  expect(tile(soil, sentinel.id)).toEqual(tile(pre, sentinel.id));

  const firstPlant = apply(soil, spring, [plant(id), plant(id)]);
  expect(firstPlant.results.map(r => r.ok)).toEqual([true, false]);
  expect(firstPlant.ledger.map(r => [r.reason, r.currency, r.delta])).toEqual([["PLANT", "GOLD", -crop.buyCostGold]]);
  const growing = reopen(firstPlant.save);
  const planted = tile(growing);
  if (!planted?.matureAt) throw Error("Bản lưu làm mất vụ đầu.");
  expect(planted).toEqual(tile(firstPlant.save));
  expect(planted.itemId).toBe(seed);

  const early = apply(growing, planted.matureAt - 1, [reap]);
  expect(early.results.map(r => r.ok)).toEqual([false]);
  expect(early.save.inventory).toEqual(growing.inventory);
  expect(early.save.xp).toBe(growing.xp);
  expect(tile(early.save)).toEqual(planted);
  const harvest = apply(reopen(early.save), planted.matureAt, [reap]);
  expect(harvest.results.map(r => r.ok)).toEqual([true]);
  const done = reopen(harvest.save);
  const xp = applyXp(growing.level, growing.xp, crop.xpReward);
  expect([done.level, done.xp]).toEqual([xp.level, xp.xp]);
  expect(done.gold).toBe(growing.gold);
  expect(done.inventory[seed]).toBe((growing.inventory[seed] ?? 0) + harvestQty(crop, planted, growing.region));
  expect(tile(done)).toMatchObject({ id, tileX: cell.x, tileY: cell.y, itemId: null });
  expect(tile(done, sentinel.id)).toEqual(tile(pre, sentinel.id));
  const again = apply(done, planted.matureAt, [reap, reclaim(regionIndex)]);
  expect(again.results.map(r => r.ok)).toEqual([false, false]);
  expect(again.ledger).toEqual([]);
  expect(reopen(again.save)).toEqual(done);
});
