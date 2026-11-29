import { expect, it, vi } from "vitest";
import { plotId, reclaimCost, RECLAIM_REGIONS } from "../src/domain/estate";
import { findItem, growMs, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { batchFromDrag } from "../src/domain/tools";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const cropId = "CROP_01";
const at = SEASON_EPOCH_MS + 86_400_000;
const run = (s: FarmSave, now: number, actions: readonly Action[], rng = () => 0) =>
  applyActions(s, actions, { now, gameStage: 1, slice: false, rng });
const plant = (id: string): Action => ({ type: "PLANT", tileId: id, itemId: cropId });
const tile = (s: FarmSave, id: string) => s.tiles.find(t => t.id === id);
function reopen(save: FarmSave): FarmSave {
  const out = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!out) throw Error("Không đọc lại được bản lưu mẫu.");
  return out;
}

it.each([false, true])("mixed drag buys exactly one seed and waits for retry on the other plot (new plot first=%s)", newFirst => {
  const crop = findItem(cropId);
  const fresh = newSliceSave(at);
  const [ripe, growing, old] = fresh.tiles.filter(t => t.zoneType === "LAND");
  const freshPlot = RECLAIM_REGIONS[0]?.[0];
  const closedPlot = RECLAIM_REGIONS[1]?.[0];
  if (!crop || !ripe || !growing || !old || !freshPlot || !closedPlot) throw Error("Thiếu ô ruộng mẫu.");
  const incoming = plotId(freshPlot.x, freshPlot.y);
  const locked = plotId(closedPlot.x, closedPlot.y);
  const [first, second] = newFirst ? [incoming, old.id] : [old.id, incoming];
  const opening = { ...fresh, gold: reclaimCost(0) + crop.buyCostGold * 3 };
  const start = run(opening, at, [{ type: "RECLAIM", regionIndex: 0 }, plant(ripe.id)]);
  expect(start.results.map(x => x.ok)).toEqual([true, true]);
  const late = run(start.save, at + 1, [plant(growing.id)]);
  expect(late.results.map(x => x.ok)).toEqual([true]);
  const ready = reopen(late.save);
  const ripeBefore = tile(ready, ripe.id), growingBefore = tile(ready, growing.id);
  const due = ripeBefore?.matureAt;
  if (due == null || !growingBefore) throw Error("Thiếu mốc chín của lúa.");
  expect(growingBefore.matureAt).toBe(due + 1);
  expect(ready.gold).toBe(crop.buyCostGold);
  expect(tile(ready, locked)).toBeUndefined();
  expect(tile(ready, incoming)).toMatchObject({ tileX: freshPlot.x, tileY: freshPlot.y, itemId: null });

  const gesture = batchFromDrag([first, growing.id, locked, ripe.id, first, second, second], ready.tiles, due, cropId);
  expect(gesture).toEqual({ tool: "SEED", actions: [plant(first), plant(second)] });
  const quiet = vi.fn(() => 0);
  const purchase = run(ready, due, gesture.actions, quiet);
  expect(purchase.results.map(x => x.ok)).toEqual([true, false]);
  expect(purchase.results[1].message).toContain("Không đủ Xu Vàng");
  expect(purchase.ledger).toEqual([
    { currency: "GOLD", delta: -crop.buyCostGold, balance_after: 0, reason: "PLANT", ref: cropId },
  ]);
  const saved = reopen(purchase.save);
  expect([saved.inventory, saved.level, saved.xp, saved.counters]).toEqual([ready.inventory, ready.level, ready.xp, ready.counters]);
  expect(tile(saved, ripe.id)).toEqual(ripeBefore);
  expect(tile(saved, growing.id)).toEqual(growingBefore);
  expect(tile(saved, first)).toMatchObject({ itemId: cropId, plantedAt: due, matureAt: due + growMs(crop, saved.region) });
  expect(tile(saved, second)).toEqual(tile(ready, second));
  expect(tile(saved, locked)).toBeUndefined();

  const fund = run(saved, due, [{ type: "HARVEST", tileId: ripe.id }, { type: "SELL", itemId: cropId, qty: 1 }], quiet);
  expect(fund.results.map(x => x.ok)).toEqual([true, true]);
  expect(fund.ledger).toEqual([
    { currency: "GOLD", delta: crop.baseSellGold, balance_after: crop.baseSellGold, reason: "SELL", ref: cropId },
  ]);
  const funded = reopen(fund.save);
  expect(tile(funded, second)).toEqual(tile(ready, second));
  expect(tile(funded, first)).toEqual(tile(saved, first));
  expect(tile(funded, growing.id)).toEqual(growingBefore);

  const retry = batchFromDrag([second, second], funded.tiles, due + 2, cropId);
  expect(retry).toEqual({ tool: "SEED", actions: [plant(second)] });
  const planted = run(funded, due + 2, retry.actions, quiet);
  expect(planted.results.map(x => x.ok)).toEqual([true]);
  expect(planted.ledger).toEqual([
    { currency: "GOLD", delta: -crop.buyCostGold, balance_after: crop.baseSellGold - crop.buyCostGold, reason: "PLANT", ref: cropId },
  ]);
  const end = reopen(planted.save);
  expect(tile(end, second)).toMatchObject({ itemId: cropId, plantedAt: due + 2 });
  expect(tile(end, first)).toEqual(tile(saved, first));
  expect([end.inventory, end.xp, end.level]).toEqual([funded.inventory, funded.xp, funded.level]);
  expect(quiet).not.toHaveBeenCalled();
});
