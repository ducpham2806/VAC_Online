import { expect, it, vi } from "vitest";
import { type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool, ORDER_SKIP_COOLDOWN_MS } from "../src/domain/orders";
import { SEASON_EPOCH_MS, SEASON_LENGTH_DAYS, seasonAt } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const summer = SEASON_EPOCH_MS + SEASON_LENGTH_DAYS * 86_400_000;
const firstSkip = summer + 17 - ORDER_SKIP_COOLDOWN_MS;
const secondSkip = firstSkip + 47;
const firstDue = firstSkip + ORDER_SKIP_COOLDOWN_MS;
const secondDue = secondSkip + ORDER_SKIP_COOLDOWN_MS;
const refresh: Action = { type: "REFRESH_ORDERS" };
const skip = (slot: number): Action => ({ type: "SKIP_ORDER", slot });
const deliver = (slot: number): Action => ({ type: "DELIVER_ORDER", slot });
const run = (input: FarmSave, now: number, actions: Action[], rng = () => 0) =>
  applyActions(input, actions, { now, gameStage: 1, slice: false, rng });
function reopen(save: FarmSave) {
  const restored = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!restored) throw Error("Không đọc lại được bản lưu VAC.");
  return restored;
}

it.each([[0, 2], [2, 0]])("reopens independent HTX cooldowns from spring to summer (%i then %i)", (first, second) => {
  const held = 1;
  const springItem = "CROP_03", summerItem = "CROP_01";
  const initial = { ...newSliceSave(firstSkip - 1), level: 3, inventory: { [springItem]: 12, [summerItem]: 9 } };
  const springPool = orderPool(initial, "XUAN");
  const springIndex = springPool.indexOf(springItem);
  expect(springIndex).toBeGreaterThanOrEqual(0);
  expect(seasonAt(firstSkip).season).toBe("XUAN");
  expect(seasonAt(secondSkip).season).toBe("XUAN");
  expect(seasonAt(firstDue - 1).season).toBe("HA");
  expect(seasonAt(secondDue).season).toBe("HA");
  const draws = Array.from({ length: 3 }, () => [0, (springIndex + .5) / springPool.length, 0]).flat();
  const setupRng = vi.fn(() => draws.shift() ?? 0);
  const opened = run(initial, firstSkip - 1, [refresh], setupRng);
  expect(opened.results.map(x => x.ok)).toEqual([true]);
  expect(opened.ledger).toEqual([]);
  expect(setupRng).toHaveBeenCalledTimes(9);
  const start = reopen(opened.save);
  const original = boardOf(start);
  expect(original.slots.map(order => order?.lines[0]?.itemId)).toEqual(Array(3).fill(springItem));
  const unchanged = (s: FarmSave) => {
    expect(s).toMatchObject({
      gold: start.gold, gems: start.gems, level: start.level, xp: start.xp,
      stamina: start.stamina, inventory: start.inventory, tiles: start.tiles,
    });
    expect(boardOf(s).slots[held]).toEqual(original.slots[held]);
  };
  const quiet = vi.fn(() => 0);
  const a = run(start, firstSkip, [skip(first)], quiet);
  expect(a.results.map(x => x.ok)).toEqual([true]);
  expect(a.ledger).toEqual([]);
  const aSave = reopen(a.save);
  expect(boardOf(aSave).readyAt[first]).toBe(firstDue);
  expect(boardOf(aSave).slots[second]).toEqual(original.slots[second]);
  unchanged(aSave);
  const b = run(aSave, secondSkip, [skip(first), skip(second)], quiet);
  expect(b.results.map(x => x.ok)).toEqual([false, true]);
  expect(b.ledger).toEqual([]);
  const bSave = reopen(b.save);
  expect(boardOf(bSave).readyAt[first]).toBe(firstDue);
  expect(boardOf(bSave).readyAt[second]).toBe(secondDue);
  expect(boardOf(bSave).seq).toBe(original.seq);
  unchanged(bSave);

  const tooSoon = run(bSave, firstDue - 1, [refresh, deliver(first)], quiet);
  expect(tooSoon.results.map(x => x.ok)).toEqual([false, false]);
  expect(tooSoon.ledger).toEqual([]);
  expect(quiet).not.toHaveBeenCalled();
  const waiting = reopen(tooSoon.save);
  expect(boardOf(waiting)).toEqual(boardOf(bSave));
  unchanged(waiting);

  const summerPool = orderPool(waiting, "HA");
  const summerIndex = summerPool.indexOf(summerItem);
  expect(summerIndex).toBeGreaterThanOrEqual(0);
  expect(summerPool).not.toContain(springItem);
  const rng = () => {
    const roll = [0, (summerIndex + .5) / summerPool.length, 0];
    return vi.fn(() => roll.shift() ?? 0);
  };
  const firstRng = rng();
  const fillFirst = run(waiting, firstDue, [refresh, refresh], firstRng);
  expect(fillFirst.results.map(x => x.ok)).toEqual([true, false]);
  expect(fillFirst.ledger).toEqual([]);
  expect(firstRng).toHaveBeenCalledTimes(3);
  const onlyFirst = reopen(fillFirst.save);
  const firstBoard = boardOf(onlyFirst);
  expect(firstBoard.slots[first]).toMatchObject({ id: original.seq + 1, lines: [{ itemId: summerItem }] });
  expect(firstBoard.seq).toBe(original.seq + 1);
  expect(firstBoard.readyAt[first]).toBe(0);
  expect(firstBoard.slots[second]).toBeNull();
  expect(firstBoard.readyAt[second]).toBe(secondDue);
  unchanged(onlyFirst);

  const secondEarly = run(onlyFirst, secondDue - 1, [refresh], quiet);
  expect(secondEarly.results.map(x => x.ok)).toEqual([false]);
  expect(secondEarly.ledger).toEqual([]);
  expect(quiet).not.toHaveBeenCalled();
  const readyForSecond = reopen(secondEarly.save);
  expect(boardOf(readyForSecond)).toEqual(firstBoard);
  const secondRng = rng();
  const fillSecond = run(readyForSecond, secondDue, [refresh, refresh], secondRng);
  expect(fillSecond.results.map(x => x.ok)).toEqual([true, false]);
  expect(fillSecond.ledger).toEqual([]);
  expect(secondRng).toHaveBeenCalledTimes(3);
  const complete = reopen(fillSecond.save);
  const end = boardOf(complete);
  expect(end.slots[second]).toMatchObject({ id: original.seq + 2, lines: [{ itemId: summerItem }] });
  expect(end.seq).toBe(original.seq + 2);
  expect(end.slots[first]).toEqual(firstBoard.slots[first]);
  expect(end.readyAt).toEqual([0, 0, 0]);
  unchanged(complete);
});
