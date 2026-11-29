import { expect, it } from "vitest";
import { estateOf, plotId, RECLAIM_REGIONS } from "../src/domain/estate";
import { findItem, growMs, harvestQty, isMature, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { nearestActionablePlot, plotAction } from "../src/domain/tools";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave, targetAt } from "../src/game/slice/sliceSave";

const rice = "CROP_01";
const start = SEASON_EPOCH_MS + 86_400_000;
const run = (s: FarmSave, now: number, ...actions: Action[]) =>
  applyActions(s, actions, { now, gameStage: 1, slice: false, rng: () => 0 });
function reopen(save: FarmSave): FarmSave {
  const out = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!out) throw Error("Không đọc lại được bản lưu điền trang.");
  return out;
}
function tile(s: FarmSave, x: number, y: number) {
  const t = s.tiles.find(p => p.id === plotId(x, y));
  if (!t) throw Error(`Thiếu ô ${x}:${y}`);
  return t;
}
const plant = (x: number, y: number): Action => ({ type: "PLANT", tileId: plotId(x, y), itemId: rice });

it.each([
  { hereX: 8, standingRipe: true, chosenX: 8, chosenY: 8 },
  { hereX: 8, standingRipe: false, chosenX: 7, chosenY: 7 },
  { hereX: 9, standingRipe: false, chosenX: 8, chosenY: 7 },
])("action button targets $chosenX:$chosenY from $hereX:8 when standing ripe=$standingRipe", ({ hereX, standingRipe, chosenX, chosenY }) => {
  const stock = newSliceSave(start);
  const crop = findItem(rice);
  if (!crop) throw Error("Thiếu lúa trong danh mục.");
  expect(RECLAIM_REGIONS[0]).toContainEqual({ x: 8, y: 7 });
  expect(targetAt(7, 7, estateOf(stock))).toBe("PLOT");
  expect(targetAt(8, 7, estateOf(stock))).toBe("WILD");
  const open = run(stock, start, { type: "RECLAIM", regionIndex: 0 });
  expect(open.results.map(r => r.ok)).toEqual([true]);
  expect(targetAt(8, 7, estateOf(open.save))).toBe("PLOT");
  expect(targetAt(8, 9, estateOf(open.save))).toBe("WILD");
  const early = run(open.save, start, plant(6, 7), plant(7, 7), plant(8, 7), plant(9, 7),
    ...(standingRipe ? [plant(8, 8)] : []));
  expect(early.results.every(r => r.ok)).toBe(true);
  const duration = growMs(crop, stock.region);
  const delay = Math.floor(duration / 2);
  const late = run(early.save, start + delay, plant(9, 8), ...(!standingRipe ? [plant(8, 8)] : []));
  expect(late.results.every(r => r.ok)).toBe(true);
  const water9 = run(late.save, start + delay + 1, { type: "WATER", tileId: plotId(9, 8) });
  expect(water9.results.map(r => r.ok)).toEqual([true]);
  const done = standingRipe ? water9 : run(water9.save, start + delay + 1, { type: "WATER", tileId: plotId(8, 8) });
  expect(done.results.map(r => r.ok)).toEqual([true]);

  const before = reopen(done.save);
  const now = start + duration;
  expect(isMature(tile(before, 6, 7), now)).toBe(true);
  expect(isMature(tile(before, 7, 7), now)).toBe(true);
  expect(tile(before, hereX, 8).watered).toBe(!standingRipe);
  expect(isMature(tile(before, hereX, 8), now)).toBe(standingRipe);
  const target = nearestActionablePlot([...before.tiles].reverse(), hereX, 8, now);
  const chosen = tile(before, chosenX, chosenY);
  expect(target).toEqual({ tile: chosen, tool: "SICKLE" });
  const action = target && plotAction(target.tool, target.tile.id, null);
  if (!action) throw Error("Nút không tạo được lệnh thu.");
  expect(action).toEqual({ type: "HARVEST", tileId: chosen.id });
  const receipt = run(before, now, action, action);
  expect(receipt.results.map(r => r.ok)).toEqual([true, false]);
  expect(receipt.ledger).toEqual([]);
  const saved = reopen(receipt.save);
  expect(tile(saved, chosenX, chosenY).itemId).toBeNull();
  expect(saved.tiles.filter(t => t.id !== chosen.id)).toEqual(before.tiles.filter(t => t.id !== chosen.id));
  expect(saved.inventory[rice]).toBe((before.inventory[rice] ?? 0) + harvestQty(crop, chosen, before.region));
  const progress = applyXp(before.level, before.xp, crop.xpReward);
  expect([saved.gold, saved.gems, saved.level, saved.xp]).toEqual([before.gold, before.gems, progress.level, progress.xp]);
});

it("returns no action if both reachable plots are watered and the only ripe one sits two tiles away", () => {
  const crop = findItem(rice);
  if (!crop) throw Error("Thiếu lúa trong danh mục.");
  const initial = newSliceSave(start);
  const open = run(initial, start, { type: "RECLAIM", regionIndex: 0 }, plant(10, 7));
  expect(open.results.map(r => r.ok)).toEqual([true, true]);
  const duration = growMs(crop, initial.region);
  const delay = Math.floor(duration / 2);
  const late = run(open.save, start + delay, plant(11, 7), plant(11, 8));
  expect(late.results.map(r => r.ok)).toEqual([true, true]);
  const water7 = run(late.save, start + delay + 1, { type: "WATER", tileId: plotId(11, 7) });
  const water8 = run(water7.save, start + delay + 1, { type: "WATER", tileId: plotId(11, 8) });
  expect([water7.results[0].ok, water8.results[0].ok]).toEqual([true, true]);
  const now = start + duration;
  const saved = reopen(water8.save);
  expect(targetAt(12, 8, estateOf(saved))).toBe("GROUND");
  expect(targetAt(11, 9, estateOf(saved))).toBe("WILD");
  expect(isMature(tile(saved, 10, 7), now)).toBe(true);
  for (const y of [7, 8]) {
    const reachable = tile(saved, 11, y);
    expect(reachable.watered).toBe(true);
    expect(isMature(reachable, now)).toBe(false);
  }
  expect(nearestActionablePlot([...saved.tiles].reverse(), 12, 8, now)).toBeNull();
  expect(tile(saved, 10, 7).itemId).toBe(rice);
});
