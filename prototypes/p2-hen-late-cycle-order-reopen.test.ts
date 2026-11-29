import { expect, it, vi } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES } from "../src/data/sliceContent";
import { plotId, REPAIRS } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = Date.UTC(2026, 10, 28);
const egg = SLOT_SPECIES.HEN;
const season = "XUAN";
const deliver = { type: "DELIVER_ORDER", slot: 0 } as const;
const act = (save: FarmSave, at: number, actions: Action[], rng = () => 0) =>
  applyActions(save, actions, { now: at, gameStage: 1, slice: true, season, rng });

function reopen(save: FarmSave): FarmSave {
  const loaded = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!loaded) throw Error("Không mở được bản lưu chuồng mẫu.");
  return loaded;
}

it.each([0, 3] as const)("collects one batch on return and requires the next real egg for HTX (late cycles=%s)", late => {
  const hen = findItem(egg), coords = ANIMAL_SLOTS.find(slot => slot.kind === "HEN");
  if (!hen || !coords) throw Error("Thiếu Gà Ri hoặc ô chuồng.");
  const seed = newSliceSave(now), id = plotId(coords.x, coords.y);
  const tile = (save: FarmSave) => save.tiles.find(t => t.id === id);
  const stocked = act({
    ...seed, level: hen.unlockLevel, inventory: { ...REPAIRS.COOP.mats },
    gold: seed.gold + REPAIRS.COOP.gold + hen.buyCostGold,
  }, now, [{ type: "REPAIR", structureId: "COOP" }, { type: "PLANT", tileId: id, itemId: egg }]);
  expect(stocked.results.map(row => row.ok)).toEqual([true, true]);
  const base = reopen(stocked.save);
  const pool = orderPool(base, season), species = pool.indexOf(egg);
  expect(species).toBeGreaterThanOrEqual(0);
  const rng = [0, (species + .5) / pool.length, .5];
  const offered = act(base, now, [{ type: "REFRESH_ORDERS" }], () => rng.shift() ?? 0);
  const board = boardOf(offered.save), quote = board.slots[0];
  if (!quote) throw Error("Thiếu phiếu trứng mẫu.");
  expect(offered.results[0].ok).toBe(true);
  expect(quote.lines).toEqual([{ itemId: egg, qty: 2 }]);
  const farm = reopen(offered.save), cycles = harvestCycles(hen), duration = growMs(hen, farm.region);
  expect(cycles).toBeGreaterThan(2);
  const firstDue = now + duration, firstAt = firstDue + late * duration;
  expect(tile(farm)).toMatchObject({ itemId: egg, matureAt: firstDue, harvestsLeft: cycles });
  const collect = { type: "HARVEST", tileId: id } as const;
  const draws = vi.fn(() => 0);
  const early = act(farm, firstDue - 1, [collect, deliver], draws);
  expect(early.results.map(row => row.ok)).toEqual([false, false]);
  expect(early.ledger).toEqual([]);
  const first = act(reopen(early.save), firstAt, [collect, collect, deliver], draws);
  expect(first.results.map(row => row.ok)).toEqual([true, false, false]);
  expect(first.results[2].message).toContain("Còn thiếu: 1");
  expect(first.ledger).toEqual([]);
  expect(draws).not.toHaveBeenCalled();
  const next = reopen(first.save), secondAt = firstAt + duration;
  expect(tile(next)).toMatchObject({ itemId: egg, matureAt: secondAt, harvestsLeft: cycles - 1 });
  expect(next.inventory[egg]).toBe(1);
  expect(boardOf(next)).toEqual(board);

  const wait = act(next, secondAt - 1, [collect, deliver], draws);
  expect(wait.results.map(row => row.ok)).toEqual([false, false]);
  expect(wait.ledger).toEqual([]);
  expect(draws).not.toHaveBeenCalled();
  const last = act(reopen(wait.save), secondAt, [collect, deliver, collect, deliver], draws);
  expect(last.results.map(row => row.ok)).toEqual([true, true, false, false]);
  expect(last.ledger).toEqual([{ currency: "GOLD", delta: quote.gold, balance_after: farm.gold + quote.gold, reason: "DELIVER_ORDER", ref: "ORDER_0" }]);
  const after = reopen(last.save), xp = applyXp(farm.level, farm.xp, 2 * hen.xpReward + quote.xp);
  expect(after).toMatchObject({
    level: xp.level, xp: xp.xp, gold: farm.gold + quote.gold, gems: farm.gems,
    stamina: farm.stamina, pondMudCounter: farm.pondMudCounter, inventory: { [egg]: 0 },
  });
  expect(after.counters?.[COUNTER.harvest(egg)]).toBe(2);
  expect(tile(after)).toMatchObject({ itemId: egg, matureAt: secondAt + duration, harvestsLeft: cycles - 2 });
  const replaced = boardOf(after);
  expect(replaced.seq).toBe(board.seq + 1);
  expect(replaced.slots.slice(1)).toEqual(board.slots.slice(1));
  expect(replaced.readyAt).toEqual(board.readyAt);
});
