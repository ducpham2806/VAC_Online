import { expect, it } from "vitest";
import { findItem, growMs, type FarmSave } from "../src/domain/farm";
import { boardOf } from "../src/domain/orders";
import { xpToNext } from "../src/domain/progression";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = Date.UTC(2026, 10, 28);
const rice = "CROP_01", greens = "CROP_02";
const deliver = { type: "DELIVER_ORDER", slot: 0 } as const;
const run = (save: FarmSave, ...actions: Action[]) =>
  applyActions(save, actions, { now, gameStage: 1, slice: false, season: "XUAN", rng: () => 0 });

function reopen(save: FarmSave): FarmSave {
  const loaded = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!loaded) throw Error("Không mở được bản lưu HTX/giống mẫu.");
  return loaded;
}

it.each([[0, true], [0, false], [1, true], [1, false]] as const)(
  "honors seed level and batch order across reopen (XP short=%s, deliver first=%s)",
  (short, deliverFirst) => {
    const item = findItem(greens), initial = newSliceSave(now);
    const plot = initial.tiles.find(t => t.zoneType === "LAND");
    if (!item || !plot) throw Error("Thiếu giống hoặc ô mẫu.");
    expect(item.unlockLevel).toBe(2);
    const offered = run(initial, { type: "REFRESH_ORDERS" });
    expect(offered.results[0].ok).toBe(true);
    const before = boardOf(offered.save), order = before.slots[0];
    if (!order || order.lines.length !== 1 || order.lines[0].itemId !== rice) throw Error("Thiếu đơn lúa cấp 1.");
    const xp = xpToNext(1) - order.xp - short;
    expect(xp).toBeGreaterThanOrEqual(0);
    const ready = reopen({ ...offered.save, xp, inventory: { [rice]: order.lines[0].qty } });
    expect(ready.gold).toBeGreaterThanOrEqual(item.buyCostGold); // Only level, not affordability, gates the seed.
    const snapshot = structuredClone(ready);
    const sow = { type: "PLANT", tileId: plot.id, itemId: greens } as const;
    const openedAtOnce = short === 0 && deliverFirst;
    const ack = run(ready, ...(deliverFirst ? [deliver, sow] : [sow, deliver]));
    expect(ack.results.map(row => row.ok)).toEqual(deliverFirst ? [true, openedAtOnce] : [false, true]);
    if (!openedAtOnce) expect(ack.results[deliverFirst ? 1 : 0].message).toMatch(/mở ở Lv\.2/);
    const paidGold = ready.gold + order.gold;
    const award = { currency: "GOLD", delta: order.gold, balance_after: paidGold, reason: "DELIVER_ORDER", ref: "ORDER_0" };
    const seedCost = { currency: "GOLD", delta: -item.buyCostGold, balance_after: paidGold - item.buyCostGold, reason: "PLANT", ref: greens };
    expect(ack.ledger).toEqual(openedAtOnce ? [award, seedCost] : [award]);
    const primed = reopen(ack.save);
    expect(primed).toMatchObject({
      level: short ? 1 : 2, xp: short ? xpToNext(1) - 1 : 0,
      stamina: ready.stamina, gold: paidGold - (openedAtOnce ? item.buyCostGold : 0), inventory: { [rice]: 0 },
    });
    const current = boardOf(primed);
    expect(current.slots[0]?.id).toBe(before.seq + 1);
    expect(current.slots.slice(1)).toEqual(before.slots.slice(1));
    expect(current.readyAt).toEqual(before.readyAt);
    const tile = (s: FarmSave) => s.tiles.find(t => t.id === plot.id);
    if (!openedAtOnce) expect(tile(primed)).toEqual(plot);

    const fresh = run(primed, deliver, sow, sow);
    const canSowNow = short === 0 && !deliverFirst;
    expect(fresh.results.map(row => row.ok)).toEqual([false, canSowNow, false]);
    expect(fresh.ledger).toEqual(canSowNow ? [seedCost] : []);
    const done = reopen(fresh.save);
    if (short) {
      expect(tile(done)).toEqual(plot);
      expect(done.gold).toBe(paidGold);
    } else {
      expect(tile(done)).toMatchObject({ itemId: greens, plantedAt: now, matureAt: now + growMs(item, ready.region) });
      expect(done.tiles.filter(t => t.itemId === greens)).toHaveLength(1);
      expect(done.gold).toBe(paidGold - item.buyCostGold);
    }
    expect(done.level).toBe(primed.level);
    expect(done.xp).toBe(primed.xp);
    expect(boardOf(done)).toEqual(current);
    expect(ready).toEqual(snapshot);
  },
);
