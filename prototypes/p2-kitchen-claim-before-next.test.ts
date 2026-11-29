import { expect, it, vi } from "vitest";
import { SLICE_KITCHEN_ID, sliceUnlockLevel } from "../src/data/sliceContent";
import { craftDurationMs, STARTER_RECIPE_ID } from "../src/domain/cooking";
import { OBSTACLES } from "../src/domain/estate";
import { findItem, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86_400_000;
const rice = "CROP_01";
const cook: Action = { type: "COOK", productId: STARTER_RECIPE_ID };
const collect: Action = { type: "COLLECT_DISH" };
const clear = (kind: "ROCK" | "TREE"): Action => {
  const obstacle = OBSTACLES.find(o => o.kind === kind);
  if (!obstacle) throw Error("Thiếu chướng ngại của điền trang.");
  return { type: "CLEAR", obstacleId: obstacle.id };
};
function reopen(save: FarmSave): FarmSave {
  const opened = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!opened) throw Error("Không mở lại được bản lưu mẫu.");
  return opened;
}

it.each(["NORTH", "CENTRAL"] as const)("keeps a finished Wood Stove dish until collected in %s", region => {
  const dish = findItem(STARTER_RECIPE_ID);
  if (!dish) throw Error("Thiếu Cơm Trắng trong danh mục.");
  const cost = dish.recipe?.find(i => i.itemId === rice)?.qty ?? 0;
  expect(cost).toBeGreaterThan(0);
  const rng = vi.fn(() => 0.5);
  const run = (s: FarmSave, at: number, actions: readonly Action[]) =>
    applyActions(s, actions, { now: at, season: "XUAN", gameStage: 1, slice: true, rng });
  const fresh = { ...newSliceSave(now), region, level: sliceUnlockLevel(dish) };
  const targets = fresh.tiles.filter(t => t.zoneType === "LAND").slice(0, 3);
  expect(targets).toHaveLength(3);
  const sow: Action[] = targets.map(tile => ({ type: "PLANT", tileId: tile.id, itemId: rice }));
  const prep = run(fresh, now, [clear("TREE"), clear("ROCK"), { type: "REPAIR", structureId: "KITCHEN" }, ...sow]);
  expect(prep.results.map(r => r.ok)).toEqual([true, true, true, true, true, true]);
  const ripeAt = Math.max(...prep.save.tiles.filter(t => targets.some(x => x.id === t.id)).map(t => t.matureAt ?? 0));
  expect(ripeAt).toBeGreaterThan(now);
  const reap: Action[] = targets.map(tile => ({ type: "HARVEST", tileId: tile.id }));
  const harvest = run(prep.save, ripeAt, reap);
  expect(harvest.results.map(r => r.ok)).toEqual([true, true, true]);
  const stocked = reopen(harvest.save), stockedRice = stocked.inventory[rice];
  expect(stockedRice).toBeGreaterThanOrEqual(2 * cost);
  const dur = craftDurationMs(dish, region);
  const firstReady = ripeAt + dur;
  const first = run(stocked, ripeAt, [cook, cook]);
  expect(first.results.map(r => r.ok)).toEqual([true, false]);
  expect(first.ledger).toEqual([]);
  const firstOpen = reopen(first.save);
  expect(firstOpen.inventory[rice]).toBe(stockedRice - cost);
  expect(firstOpen.machines?.[SLICE_KITCHEN_ID]).toEqual({ craftItemId: dish.id, readyAt: firstReady });

  const early = run(firstOpen, firstReady - 1, [collect, cook]);
  expect(early.results.map(r => r.ok)).toEqual([false, false]);
  expect(early.save.inventory).toEqual(firstOpen.inventory);
  expect(early.save.machines).toEqual(firstOpen.machines);

  const unclaimed = reopen(early.save);
  const wrongOrder = run(unclaimed, firstReady, [cook, collect, collect]);
  expect(wrongOrder.results.map(r => r.ok)).toEqual([false, true, false]);
  expect(wrongOrder.results[0].message).toContain("Xưởng đang nấu");
  expect(wrongOrder.ledger).toEqual([]);
  const firstClaimed = reopen(wrongOrder.save);
  expect(firstClaimed.machines?.[SLICE_KITCHEN_ID]).toEqual({ craftItemId: null, readyAt: null });
  expect(firstClaimed.inventory[rice]).toBe(stockedRice - cost);
  expect(firstClaimed.inventory[dish.id]).toBe(1);
  expect(firstClaimed.counters?.[COUNTER.COOK]).toBe(1);
  const firstXp = applyXp(stocked.level, stocked.xp, dish.xpReward);
  expect([firstClaimed.level, firstClaimed.xp]).toEqual([firstXp.level, firstXp.xp]);

  const secondStarted = run(firstClaimed, firstReady + 1, [cook, collect]);
  expect(secondStarted.results.map(r => r.ok)).toEqual([true, false]);
  const secondReady = firstReady + 1 + dur;
  const secondOpen = reopen(secondStarted.save);
  expect(secondOpen.machines?.[SLICE_KITCHEN_ID]).toEqual({ craftItemId: dish.id, readyAt: secondReady });
  expect(secondOpen.inventory[rice]).toBe(stockedRice - 2 * cost);
  const second = run(secondOpen, secondReady, [collect, collect]);
  expect(second.results.map(r => r.ok)).toEqual([true, false]);
  expect(second.ledger).toEqual([]);
  const done = reopen(second.save), finalXp = applyXp(firstXp.level, firstXp.xp, dish.xpReward);
  expect(done.inventory[dish.id]).toBe(2);
  expect(done.counters?.[COUNTER.COOK]).toBe(2);
  expect([done.gold, done.gems, done.level, done.xp]).toEqual([stocked.gold, stocked.gems, finalXp.level, finalXp.xp]);
});
