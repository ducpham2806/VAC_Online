import { expect, it, vi } from "vitest";
import { NPCS } from "../src/data/npcs";
import { findItem, harvestQty, type FarmSave } from "../src/domain/farm";
import { emptyNpc, GIFT_POINTS, npcOf, vnDay } from "../src/domain/npc";
import { boardOf, orderPool } from "../src/domain/orders";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const rice = "CROP_01";
const npc = "BAC_BAY";
const at = SEASON_EPOCH_MS + 2 * 86_400_000;
const gap = 1000;
const season = "XUAN";
const gift: Action = { type: "GIFT", itemId: rice, npcId: npc };
const sow = (tileId: string): Action => ({ type: "PLANT", itemId: rice, tileId });
const gather = (tileId: string): Action => ({ type: "HARVEST", tileId });
function read(save: FarmSave): FarmSave {
  const reopened = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!reopened) throw Error("Không đọc lại được kho Lúa mẫu.");
  return reopened;
}
const run = (s: FarmSave, now: number, actions: readonly Action[], rng = () => 0) =>
  applyActions(s, actions, { now, gameStage: 1, slice: false, season, rng });
const settle = (s: FarmSave) => s.inventory[rice] ?? 0;

it.each([["gift-first", 0], ["order-first", 0], ["gift-first", 2], ["order-first", 2]] as const)(
  "uses shared Lúa once per action across save/reopen (%s, slot %i)", (priority, slot) => {
    const crop = findItem(rice);
    const start = newSliceSave(at);
    const [a, b, c] = start.tiles.filter(t => t.zoneType === "LAND");
    if (!crop || !a || !b || !c) throw Error("Thiếu lúa hoặc ba ô ruộng.");
    expect(NPCS[npc].likes).toContain(rice);
    const deliver: Action = { type: "DELIVER_ORDER", slot };
    function draft(s: FarmSave, offers: number) {
      const pool = orderPool(s, season);
      const target = pool.indexOf(rice);
      expect(target).toBeGreaterThanOrEqual(0);
      const rolls = Array.from({length: offers}, () => [0, (target+.5)/pool.length, 0]).flat();
      return vi.fn(() => rolls.shift() ?? 0);
    }

    const seed = run(start, at, [sow(a.id), sow(b.id)]);
    expect(seed.results.map(r => r.ok)).toEqual([true, true]);
    const lastSeed = run(read(seed.save), at+gap, [sow(c.id)]);
    expect(lastSeed.results.map(r => r.ok)).toEqual([true]);
    const ready = read(lastSeed.save);
    const plot = (s: FarmSave, id: string) => s.tiles.find(t => t.id === id);
    const plotA = plot(ready,a.id), plotB = plot(ready,b.id), plotC = plot(ready,c.id);
    if (!plotA?.matureAt || !plotB?.matureAt || !plotC?.matureAt) throw Error("Thiếu mốc lúa chín.");
    const early = plotA.matureAt, late = plotC.matureAt;
    expect([plotB.matureAt, late]).toEqual([early, early+gap]);
    expect(vnDay(early)).toBe(vnDay(late));

    const refreshRng = draft(ready, 3);
    const offers = run(ready, early, [{type:"REFRESH_ORDERS"}], refreshRng);
    expect(offers.results.map(r => r.ok)).toEqual([true]);
    expect(refreshRng).toHaveBeenCalledTimes(9);
    const before = read(offers.save);
    const board = boardOf(before), order = board.slots[slot];
    if (!order || order.lines.length !== 1 || order.lines[0].itemId !== rice) throw Error("Thiếu đơn Lúa đúng bản.");
    const need = order.lines[0].qty;
    const yieldFirst = harvestQty(crop,plotA,before.region)+harvestQty(crop,plotB,before.region);
    const yieldLast = harvestQty(crop,plotC,before.region);
    expect(yieldFirst).toBeGreaterThan(need);
    expect(yieldLast).toBeGreaterThanOrEqual(1);
    expect(yieldLast-1).toBeLessThan(need);
    const spare = yieldFirst-need;
    const firstHarvest = run(before, early, [gather(c.id), gather(a.id), gather(b.id), {type:"SELL", itemId: rice, qty:spare}]);
    expect(firstHarvest.results.map(r => r.ok)).toEqual([false,true,true,true]);
    const cash = spare*crop.baseSellGold;
    expect(firstHarvest.ledger).toEqual([{currency:"GOLD", reason:"SELL", ref:rice, delta:cash, balance_after:before.gold+cash}]);
    const scarce = read(firstHarvest.save);
    expect(settle(scarce)).toBe(need);
    expect(plot(scarce,c.id)).toEqual(plotC);
    expect(boardOf(scarce)).toEqual(board);

    const personalFirst = priority === "gift-first";
    const rngFirst = draft(scarce,1);
    const competing = run(scarce, early, personalFirst ? [gift,deliver] : [deliver,gift], rngFirst);
    expect(competing.results.map(r => r.ok)).toEqual([true,false]);
    expect(competing.results[1].message).toContain(personalFirst ? "Còn thiếu: 1" : "Kho không còn");
    expect(rngFirst).toHaveBeenCalledTimes(personalFirst ? 0 : 3);
    const held = read(competing.save);
    const recipient = { ...emptyNpc(), points:GIFT_POINTS.LIKED, giftDay:vnDay(early), knownLikes:[rice] };
    expect(npcOf(held,npc)).toEqual(personalFirst ? recipient : emptyNpc());
    expect(settle(held)).toBe(personalFirst ? need-1 : 0);
    const receipt = {currency:"GOLD", reason:"DELIVER_ORDER", ref:`ORDER_${slot}`, delta:order.gold, balance_after:scarce.gold+order.gold};
    expect(competing.ledger).toEqual(personalFirst ? [] : [receipt]);
    const boardAfterFirst = boardOf(held);
    if (personalFirst) expect(boardAfterFirst).toEqual(board);
    else expect(boardAfterFirst.slots[slot]?.id).toBe(board.seq+1);
    expect(plot(held,c.id)).toEqual(plotC);

    const replenish = run(held, late, [gather(c.id)]);
    expect(replenish.results.map(r => r.ok)).toEqual([true]);
    expect(replenish.ledger).toEqual([]);
    const stocked = read(replenish.save);
    expect(settle(stocked)).toBe(settle(held)+yieldLast);
    const rngRetry = draft(stocked,1);
    const replay = run(stocked, late, personalFirst ? [gift,deliver,deliver,gift] : [deliver,gift,gift,deliver], rngRetry);
    expect(replay.results.map(r => r.ok)).toEqual([false,true,false,false]);
    expect(replay.ledger).toEqual(personalFirst ? [receipt] : []);
    expect(rngRetry).toHaveBeenCalledTimes(personalFirst ? 3 : 0);
    const done = read(replay.save);
    expect(npcOf(done,npc)).toEqual(recipient);
    expect(settle(done)).toBe(yieldLast-1);
    expect(done).toMatchObject({gold:scarce.gold+order.gold,gems:scarce.gems,stamina:scarce.stamina,
      ...(({level,xp}) => ({level,xp}))(applyXp(before.level,before.xp,3*crop.xpReward+order.xp))});
    expect(done.counters?.[COUNTER.harvest(rice)]).toBe(3);
    expect(boardOf(done).seq).toBe(board.seq+1);
    expect(boardOf(done).slots[slot]?.id).toBe(board.seq+1);
    expect(boardOf(done).slots.filter((_,i) => i!==slot)).toEqual(board.slots.filter((_,i) => i!==slot));
    expect(boardOf(done).readyAt).toEqual(board.readyAt);
  },
);
