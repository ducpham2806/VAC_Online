import { expect, it, vi } from "vitest";
import { NPCS, type NpcId } from "../src/data/npcs";
import { findItem, harvestQty, type FarmSave } from "../src/domain/farm";
import { emptyNpc, GIFT_POINTS, npcOf, vnDay } from "../src/domain/npc";
import { applyXp } from "../src/domain/progression";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const rice = "CROP_01";
const start = SEASON_EPOCH_MS + 86_400_000;
const run = (s: FarmSave, now: number, actions: readonly Action[], rng = () => 0) =>
  applyActions(s, actions, { now, gameStage: 1, slice: false, rng });
const sow = (id: string): Action => ({ type: "PLANT", tileId: id, itemId: rice });
const reap = (id: string): Action => ({ type: "HARVEST", tileId: id });
const gift = (npcId: NpcId): Action => ({ type: "GIFT", npcId, itemId: rice });
function reopen(save: FarmSave): FarmSave {
  const reopened = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!reopened) throw Error("Không mở lại được bản lưu mẫu.");
  return reopened;
}
const changed = (npcId: NpcId, now: number) => {
  const liked = NPCS[npcId].likes.includes(rice);
  return { ...emptyNpc(), points: liked ? GIFT_POINTS.LIKED : GIFT_POINTS.NEUTRAL,
    giftDay: vnDay(now), knownLikes: liked ? [rice] : [] };
};

it.each([
  ["BAC_BAY", "CO_HUONG"],
  ["CO_HUONG", "BAC_BAY"],
] as const)("does not spend %s's or %s's turn when a same-day shared gift runs out", (first, second) => {
  const crop = findItem(rice), fresh = newSliceSave(start);
  const [early, late] = fresh.tiles.filter(t => t.zoneType === "LAND");
  if (!crop || !early || !late) throw Error("Thiếu cây lúa hoặc ô điền trang.");
  expect(NPCS.BAC_BAY.likes).toContain(rice);
  expect(NPCS.CO_HUONG.likes).not.toContain(rice);
  expect(NPCS.CO_HUONG.dislikes).not.toContain(rice);
  const firstPlant = run(fresh, start, [sow(early.id)]);
  const secondPlant = run(firstPlant.save, start + 1, [sow(late.id)]);
  expect([firstPlant.results[0].ok, secondPlant.results[0].ok]).toEqual([true, true]);
  const seeded = reopen(secondPlant.save);
  const a = seeded.tiles.find(t => t.id === early.id), b = seeded.tiles.find(t => t.id === late.id);
  if (!a?.matureAt || !b?.matureAt) throw Error("Thiếu mốc chín.");
  expect(b.matureAt).toBe(a.matureAt + 1);
  expect(vnDay(a.matureAt)).toBe(vnDay(b.matureAt));
  const qtyA = harvestQty(crop, a, seeded.region), qtyB = harvestQty(crop, b, seeded.region);
  expect(qtyA).toBeGreaterThan(1);
  const retail: Action = { type: "SELL", itemId: rice, qty: qtyA - 1 };
  const quiet = vi.fn(() => 0.5);
  const sale = run(seeded, a.matureAt, [reap(early.id), retail], quiet);
  expect(sale.results.map(r => r.ok)).toEqual([true, true]);
  const cash = crop.baseSellGold * (qtyA - 1);
  expect(sale.ledger).toEqual([{ currency: "GOLD", reason: "SELL", ref: rice, delta: cash, balance_after: seeded.gold + cash }]);
  const one = reopen(sale.save);
  expect(one.inventory[rice]).toBe(1);
  const double = run(one, a.matureAt, [gift(first), gift(second)], quiet);
  expect(double.results.map(r => r.ok)).toEqual([true, false]);
  expect(double.results[1].message).toContain("Kho không còn");
  expect(double.ledger).toEqual([]);
  const empty = reopen(double.save);
  expect(empty.inventory[rice]).toBe(0);
  expect(npcOf(empty, first)).toEqual(changed(first, a.matureAt));
  expect(npcOf(empty, second)).toEqual(emptyNpc());
  expect([empty.gold, empty.gems, empty.xp, empty.level, empty.tiles]).toEqual([one.gold, one.gems, one.xp, one.level, one.tiles]);

  const refilled = run(empty, b.matureAt, [reap(late.id)], quiet);
  expect(refilled.results.map(r => r.ok)).toEqual([true]);
  expect(refilled.ledger).toEqual([]);
  const ready = reopen(refilled.save);
  expect(ready.inventory[rice]).toBe(qtyB);
  expect(npcOf(ready, second)).toEqual(emptyNpc());
  const replay = run(ready, b.matureAt, [gift(first), gift(second)], quiet);
  expect(replay.results.map(r => r.ok)).toEqual([false, true]);
  expect(replay.results[0].message).toContain("Hôm nay đã tặng");
  expect(replay.ledger).toEqual([]);
  const done = reopen(replay.save);
  expect(done.inventory[rice]).toBe(qtyB - 1);
  expect(npcOf(done, first)).toEqual(changed(first, a.matureAt));
  expect(npcOf(done, second)).toEqual(changed(second, b.matureAt));
  const progress = applyXp(seeded.level, seeded.xp, crop.xpReward * 2);
  expect([done.gold, done.gems, done.level, done.xp]).toEqual([seeded.gold + cash, seeded.gems, progress.level, progress.xp]);
  expect(quiet).not.toHaveBeenCalled();
});
