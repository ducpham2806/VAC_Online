import { expect, it, vi } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { findItem, growMs, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { applyXp } from "../src/domain/progression";
import { SEASON_EPOCH_MS, seasonAt } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const rice = "CROP_01", greens = "CROP_02", fish = SLOT_SPECIES.FISH;
const deliver = { type: "DELIVER_ORDER", slot: 0 };
function run(save: FarmSave, now: number, rng: () => number, ...intents: unknown[]) {
  const actions = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!actions) throw Error("Thiếu bộ đọc lô JSON.");
  return serverApply(JSON.parse(JSON.stringify(save)), actions, now, rng);
}

it.each([false, true] as const)("requires all three lawful HTX lines after reopening, greens first = %s", (greensFirst) => {
  const species = [rice, greens, fish];
  const crops = species.map(id => {
    const item = findItem(id);
    if (!item) throw Error("Thiếu dữ liệu " + id);
    return item;
  });
  const farm = newSliceSave(at);
  const land = farm.tiles.find(t => t.zoneType === "LAND");
  const pond = ANIMAL_SLOTS.find(t => t.kind === "FISH");
  if (!land || !pond) throw Error("Thiếu ô ruộng/ao.");
  const tileBySpecies = { [greens]: land.id, [fish]: plotId(pond.x, pond.y) };
  const season = seasonAt(at).season;
  const base = { ...farm, level: Math.max(...crops.map(sliceUnlockLevel)), inventory: {} };
  const pool = [...orderPool(base, season)];
  const rolls = [.99];
  for (const id of species) {
    const index = pool.indexOf(id);
    expect(index).toBeGreaterThanOrEqual(0);
    rolls.push((index + .5) / pool.length, 0);
    pool.splice(index, 1);
  }
  const posted = run(base, at, () => rolls.shift() ?? 0, { type: "REFRESH_ORDERS" });
  expect(posted.results[0]?.ok).toBe(true);
  const board = boardOf(posted.save);
  const order = board.slots[0];
  if (!order) throw Error("Không thấy đơn ba loại.");
  expect(order.lines.map(line => line.itemId)).toEqual(species);
  const [riceLine, greensLine, fishLine] = order.lines;
  const decorated = { ...posted.save, inventory: { [rice]: riceLine.qty, [greens]: greensLine.qty - 1, [fish]: fishLine.qty - 1 } };
  const noop = () => 0;
  const firstItem = greensFirst ? greens : fish, secondItem = greensFirst ? fish : greens;
  const first = run(decorated, at, noop, { type: "PLANT", tileId: tileBySpecies[firstItem], itemId: firstItem });
  expect(first.results[0]?.ok).toBe(true);
  const itemById = Object.fromEntries(crops.map(x => [x.id, x]));
  const due = at + growMs(itemById[firstItem], farm.region);
  const failRng = vi.fn(() => 0);
  const prep = first.save;
  const early = run(prep, due - 1, failRng, deliver);
  expect(early.results[0]?.ok).toBe(false);
  expect(early.results[0]?.message).toContain(itemById[firstItem].name);
  expect(early.results[0]?.message).toContain(itemById[secondItem].name);
  expect(early.results[0]?.message).not.toContain(itemById[rice].name);
  expect(early.ledger).toEqual([]);
  expect(early.save.inventory).toEqual(prep.inventory);
  expect(boardOf(early.save)).toEqual(board);
  expect([early.save.gold, early.save.level, early.save.xp]).toEqual([prep.gold, prep.level, prep.xp]);

  const harvest = (id: string) => ({ type: "HARVEST", tileId: tileBySpecies[id] });
  const partial = run(early.save, due, failRng, harvest(firstItem), deliver);
  expect(partial.results.map(x => x.ok)).toEqual([true, false]);
  expect(partial.results[1]?.message).toContain(itemById[secondItem].name);
  expect(partial.results[1]?.message).not.toContain(itemById[firstItem].name);
  expect(partial.ledger).toEqual([]);
  expect(partial.save.inventory[rice]).toBe(riceLine.qty);
  expect(boardOf(partial.save)).toEqual(board);
  expect(failRng).not.toHaveBeenCalled();
  const second = run(partial.save, due, noop, { type: "PLANT", tileId: tileBySpecies[secondItem], itemId: secondItem });
  expect(second.results[0]?.ok).toBe(true);
  const completeAt = due + growMs(itemById[secondItem], farm.region);
  const full = run(second.save, completeAt, noop, harvest(secondItem));
  expect(full.results[0]?.ok).toBe(true);
  expect(boardOf(full.save)).toEqual(board);
  for (const line of order.lines) expect(full.save.inventory[line.itemId]).toBeGreaterThanOrEqual(line.qty);
  const done = run(full.save, completeAt + 1, noop, deliver);
  expect(done.results[0]?.ok).toBe(true);
  expect(done.ledger).toEqual([{ currency: "GOLD", delta: order.gold,
    balance_after: full.save.gold + order.gold, reason: "DELIVER_ORDER", ref: "ORDER_0" }]);
  const progress = applyXp(full.save.level, full.save.xp, order.xp);
  expect([done.save.level, done.save.xp]).toEqual([progress.level, progress.xp]);
  for (const line of order.lines) expect(done.save.inventory[line.itemId]).toBe(full.save.inventory[line.itemId] - line.qty);
  const replacement = boardOf(done.save);
  expect(replacement.seq).toBe(board.seq + 1);
  expect(replacement.slots[0]?.id).toBe(replacement.seq);
  expect(replacement.slots[0]?.lines.map(line => line.itemId)).toEqual([rice]);
  expect(replacement.slots.slice(1)).toEqual(board.slots.slice(1));
  const dup = run(done.save, completeAt + 2, failRng, deliver);
  expect(dup.results[0]?.ok).toBe(false);
  expect(dup.ledger).toEqual([]);
  expect(dup.save.inventory).toEqual(done.save.inventory);
  expect(boardOf(dup.save)).toEqual(replacement);
  expect(failRng).not.toHaveBeenCalled();
});
