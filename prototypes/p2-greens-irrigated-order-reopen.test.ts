import { expect, it, vi } from "vitest";
import { findItem, harvestQty, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = Date.UTC(2026, 10, 28);
const greens = "CROP_02";
const season = "XUAN";
const deliver = { type: "DELIVER_ORDER", slot: 0 } as const;
const act = (save: FarmSave, at: number, actions: Action[], rng = () => 0) =>
  applyActions(save, actions, { now: at, gameStage: 1, slice: false, season, rng });

function reopen(save: FarmSave): FarmSave {
  const loaded = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!loaded) throw Error("Không mở được bản lưu rau và HTX mẫu.");
  return loaded;
}

it.each([0, 1] as const)("preserves each crop clock and one order receipt after reopen; watered plot index %s", irrigated => {
  const crop = findItem(greens);
  if (!crop) throw Error("Thiếu Rau Muống.");
  const prepared = { ...newSliceSave(now), level: crop.unlockLevel };
  const plots = prepared.tiles.filter(t => t.zoneType === "LAND").slice(0, 2);
  if (plots.length !== 2) throw Error("Thiếu hai ô ruộng.");
  const pool = orderPool(prepared, season);
  const choice = pool.indexOf(greens);
  expect(choice).toBeGreaterThanOrEqual(0);
  // First generated quote: one line, choose Rau Muống, minimum configured quantity.
  const rolls = [0, (choice + .5) / pool.length, 0];
  const rng = () => rolls.shift() ?? 0;
  const offered = act(prepared, now, [{ type: "REFRESH_ORDERS" }], rng);
  expect(offered.results[0].ok).toBe(true);
  const original = boardOf(offered.save), quote = original.slots[0];
  if (!quote || quote.lines.length !== 1 || quote.lines[0].itemId !== greens) throw Error("Thiếu đơn rau mẫu.");
  const before = act(offered.save, now, [
    ...plots.map(({ id }): Action => ({ type: "PLANT", tileId: id, itemId: greens })),
    { type: "WATER", tileId: plots[irrigated].id },
  ]);
  expect(before.results.map(row => row.ok)).toEqual([true, true, true]);
  const planted = reopen(before.save);
  const tile = (save: FarmSave, index: number) => save.tiles.find(t => t.id === plots[index].id);
  const wet = tile(planted, irrigated), dry = tile(planted, 1 - irrigated);
  if (!wet?.matureAt || !dry?.matureAt) throw Error("Thiếu giờ chín của rau.");
  expect(wet.watered).toBe(true);
  expect(dry.watered).toBe(false);
  expect(wet.matureAt).toBeLessThan(dry.matureAt);
  const wetCount = harvestQty(crop, wet, planted.region), dryCount = harvestQty(crop, dry, planted.region);
  expect(wetCount).toBeLessThan(quote.lines[0].qty);
  expect(wetCount + dryCount).toBeGreaterThanOrEqual(quote.lines[0].qty);
  const harvest = (index: number): Action => ({ type: "HARVEST", tileId: plots[index].id });
  const missing = vi.fn(() => 0);
  const early = act(planted, wet.matureAt - 1, [harvest(irrigated), harvest(1 - irrigated), deliver], missing);
  expect(early.results.map(row => row.ok)).toEqual([false, false, false]);
  expect(early.ledger).toEqual([]);
  const reopened = reopen(early.save);
  expect(tile(reopened, irrigated)).toEqual(wet);
  expect(tile(reopened, 1 - irrigated)).toEqual(dry);
  expect(boardOf(reopened)).toEqual(original);

  const first = act(reopened, wet.matureAt, [harvest(1 - irrigated), harvest(irrigated), deliver], missing);
  expect(first.results.map(row => row.ok)).toEqual([false, true, false]);
  expect(first.results[2].message).toContain(`Còn thiếu: ${quote.lines[0].qty - wetCount}`);
  expect(first.ledger).toEqual([]);
  expect(missing).not.toHaveBeenCalled();
  const middling = reopen(first.save);
  expect(middling.inventory[greens]).toBe(wetCount);
  expect(tile(middling, irrigated)?.itemId).toBeNull();
  expect(tile(middling, 1 - irrigated)).toEqual(dry);
  expect(boardOf(middling)).toEqual(original);

  const last = act(middling, dry.matureAt, [harvest(1 - irrigated), deliver, harvest(1 - irrigated), deliver]);
  expect(last.results.map(row => row.ok)).toEqual([true, true, false, false]);
  expect(last.ledger).toEqual([
    { currency: "GOLD", delta: quote.gold, balance_after: planted.gold + quote.gold, reason: "DELIVER_ORDER", ref: "ORDER_0" },
  ]);
  const done = reopen(last.save);
  const exp = applyXp(planted.level, planted.xp, 2 * crop.xpReward + quote.xp);
  expect(done).toMatchObject({ stamina: planted.stamina, gold: planted.gold + quote.gold, level: exp.level, xp: exp.xp });
  expect(done.inventory[greens]).toBe(wetCount + dryCount - quote.lines[0].qty);
  expect(done.counters?.[COUNTER.harvest(greens)]).toBe(2);
  expect(boardOf(done).seq).toBe(original.seq + 1);
  expect(boardOf(done).slots.slice(1)).toEqual(original.slots.slice(1));
  expect(boardOf(done).readyAt).toEqual(original.readyAt);
});
