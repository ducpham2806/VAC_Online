import { expect, it, vi } from "vitest";
import { applyMud, findItem, GOLDEN_CHANCE, GOLDEN_YIELD_MULTIPLIER, harvestQty, MUD_ITEM_ID, type FarmSave } from "../src/domain/farm";
import { boardOf } from "../src/domain/orders";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = Date.UTC(2026, 10, 28);
const rice = "CROP_01";
const run = (save: FarmSave, at: number, ...actions: Action[]) =>
  applyActions(save, actions, { now: at, gameStage: 1, slice: false, season: "XUAN", rng: () => 0 });
const sell = (qty: number): Action => ({ type: "SELL", itemId: rice, qty });

function reopen(save: FarmSave): FarmSave {
  const loaded = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!loaded) throw Error("Không mở được bản lưu bán lúa mẫu.");
  return loaded;
}

it.each([[GOLDEN_CHANCE - .000001, true], [GOLDEN_CHANCE, false]] as const)(
  "multiplies the available rice but keeps its unit price after reopen (roll %s, golden %s)",
  (roll, golden) => {
    const crop = findItem(rice), seed = newSliceSave(now);
    const plot = seed.tiles.find(t => t.zoneType === "LAND");
    if (!crop || !plot) throw Error("Thiếu giống Lúa hoặc ruộng mẫu.");
    const id = plot.id, tile = (save: FarmSave) => save.tiles.find(t => t.id === id);
    const seeded = run({ ...seed, inventory: { [MUD_ITEM_ID]: 1 } }, now,
      { type: "REFRESH_ORDERS" }, { type: "PLANT", tileId: id, itemId: rice }, { type: "WATER", tileId: id });
    expect(seeded.results.map(row => row.ok)).toEqual([true, true, true]);
    const wet = reopen(seeded.save), watered = tile(wet);
    if (!watered?.watered || !watered.matureAt) throw Error("Thiếu lúa đã tưới.");
    expect(watered.matureAt).toBeGreaterThan(now + 1);
    const held = boardOf(wet);
    expect(held.slots.every(Boolean)).toBe(true);
    const draws = vi.fn(() => roll);
    const fed = applyMud(wet, id, now + 1, draws);
    if (!fed.ok) throw Error(fed.message);
    expect(draws).toHaveBeenCalledTimes(1);
    const fertilized = reopen(fed.save);
    expect(tile(fertilized)).toMatchObject({ watered: true, mudApplied: true, isGolden: golden });
    expect(fertilized.inventory[MUD_ITEM_ID]).toBe(0);

    const collect = { type: "HARVEST", tileId: id } as const;
    const harvest = run(fertilized, now + 1, collect, collect);
    const raw = harvestQty(crop, watered, wet.region);
    const storedCount = golden ? raw * GOLDEN_YIELD_MULTIPLIER : raw;
    expect(harvest.results.map(row => row.ok)).toEqual([true, false]);
    expect(harvest.ledger).toEqual([]);
    const stocked = reopen(harvest.save);
    expect(stocked.inventory[rice]).toBe(storedCount);
    expect(tile(stocked)).toMatchObject({ itemId: null, watered: false, mudApplied: false, isGolden: false });
    expect(stocked.gold).toBe(wet.gold);
    expect(stocked.counters?.[COUNTER.harvest(rice)]).toBe(1);
    const first = run(stocked, now + 1, sell(1));
    const unit = crop.baseSellGold;
    expect(first.results[0].ok).toBe(true);
    expect(first.ledger).toEqual([{ currency: "GOLD", delta: unit, balance_after: stocked.gold + unit, reason: "SELL", ref: rice }]);
    const afterOne = reopen(first.save), left = storedCount - 1;
    expect(afterOne.inventory[rice]).toBe(left);
    expect(boardOf(afterOne)).toEqual(held);
    const finish = run(afterOne, now + 1, sell(storedCount), sell(left), sell(1));
    expect(finish.results.map(row => row.ok)).toEqual([false, true, false]);
    expect(finish.ledger).toEqual([{ currency: "GOLD", delta: left * unit, balance_after: stocked.gold + storedCount * unit, reason: "SELL", ref: rice }]);
    const final = reopen(finish.save), xp = applyXp(wet.level, wet.xp, crop.xpReward);
    expect(final).toMatchObject({
      gold: stocked.gold + storedCount * unit, gems: wet.gems, stamina: wet.stamina,
      inventory: { [rice]: 0, [MUD_ITEM_ID]: 0 }, level: xp.level, xp: xp.xp,
    });
    expect(final.counters).toEqual(stocked.counters);
    expect(boardOf(final)).toEqual(held);
    expect(afterOne.inventory[rice]).toBe(left);
  },
);
