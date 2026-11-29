import { expect, it, vi } from "vitest";
import { findItem, harvestQty, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { applyXp } from "../src/domain/progression";
import { SEASON_EPOCH_MS, SEASON_LENGTH_DAYS, seasonAt } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const summer = SEASON_EPOCH_MS + SEASON_LENGTH_DAYS * 86_400_000;
const spring = summer - 1;
const deliver = { type: "DELIVER_ORDER", slot: 0 } as const;
const act = (s: FarmSave, now: number, actions: Action[], rng = () => 0) =>
  applyActions(s, actions, { now, gameStage: 1, slice: false, rng });
function reopen(save: FarmSave) {
  const s = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!s) throw Error("Không mở được mẫu chuyển mùa.");
  return s;
}

it.each(["CROP_03", "CROP_04"] as const)("finishes the spring quote with an actual summer harvest of %s", id => {
  const crop = findItem(id);
  if (!crop) throw Error("Thiếu giống Đợt 1.");
  const base = { ...newSliceSave(spring), level: crop.unlockLevel };
  const [a, b, c] = base.tiles.filter(t => t.zoneType === "LAND");
  if (!a || !b || !c) throw Error("Thiếu ô ruộng.");
  expect(seasonAt(spring).season).toBe("XUAN");
  expect(seasonAt(summer).season).toBe("HA");
  const springPool = orderPool(base, "XUAN");
  const index = springPool.indexOf(id);
  expect(index).toBeGreaterThanOrEqual(0);
  const roll = (index + .5) / springPool.length;
  const newRng = () => {
    const draws = [0, roll, 0];
    return vi.fn(() => draws.shift() ?? 0);
  };
  const plant = (tileId: string): Action => ({ type: "PLANT", tileId, itemId: id });
  const reap = (tileId: string): Action => ({ type: "HARVEST", tileId });
  const setup = act(base, spring, [{ type: "REFRESH_ORDERS" }, plant(a.id), plant(b.id)], newRng());
  expect(setup.results.map(row => row.ok)).toEqual([true, true, true]);
  const seeded = reopen(setup.save), old = boardOf(seeded), quote = old.slots[0];
  if (!quote || quote.lines.length !== 1 || quote.lines[0].itemId !== id) throw Error("Phiếu Xuân chưa đúng giống.");
  const tile = (s: FarmSave, tileId: string) => s.tiles.find(t => t.id === tileId);
  const tileA = tile(seeded, a.id), tileB = tile(seeded, b.id);
  const due = tileA?.matureAt;
  if (!tileA || !tileB || due == null) throw Error("Thiếu giờ chín.");
  expect(due).toBeGreaterThan(summer);
  expect(tileB.matureAt).toBe(due);
  const quiet = vi.fn(() => 0);
  const blocked = act(seeded, summer, [plant(c.id), reap(a.id), deliver], quiet);
  expect(blocked.results.map(row => row.ok)).toEqual([false, false, false]);
  expect(blocked.results[0].message).toContain("không gieo");
  expect(blocked.ledger).toEqual([]);
  const before = reopen(blocked.save);
  expect(tile(before, a.id)).toEqual(tileA);
  expect(tile(before, b.id)).toEqual(tileB);
  expect(boardOf(before)).toEqual(old);
  const early = act(before, due - 1, [reap(a.id), reap(b.id), deliver], quiet);
  expect(early.results.map(row => row.ok)).toEqual([false, false, false]);
  expect(early.ledger).toEqual([]);
  expect(quiet).not.toHaveBeenCalled();
  const restored = reopen(early.save);
  const replacement = newRng();
  const receipt = act(restored, due, [reap(a.id), reap(b.id), deliver, reap(a.id), deliver], replacement);
  expect(receipt.results.map(row => row.ok)).toEqual([true, true, true, false, false]);
  expect(replacement).toHaveBeenCalledTimes(3);
  expect(receipt.ledger).toEqual([{ currency: "GOLD", delta: quote.gold, balance_after: seeded.gold + quote.gold, reason: "DELIVER_ORDER", ref: "ORDER_0" }]);
  const final = reopen(receipt.save), xp = applyXp(seeded.level, seeded.xp, 2 * crop.xpReward + quote.xp);
  const quantity = harvestQty(crop, tileA, seeded.region) + harvestQty(crop, tileB, seeded.region);
  expect(final).toMatchObject({ gold: seeded.gold + quote.gold, level: xp.level, xp: xp.xp, stamina: seeded.stamina, inventory: { [id]: quantity - quote.lines[0].qty } });
  expect([a.id, b.id, c.id].map(tileId => tile(final, tileId)?.itemId)).toEqual([null, null, null]);
  const board = boardOf(final);
  const summerPool = orderPool(final, "HA");
  expect(summerPool).not.toContain(id);
  expect(board.slots[0]).toMatchObject({
    id: old.seq + 1, lines: [{ itemId: summerPool[Math.floor(roll * summerPool.length)] }],
  });
  expect(board.slots.slice(1)).toEqual(old.slots.slice(1));
  expect(board.readyAt).toEqual(old.readyAt);
});
