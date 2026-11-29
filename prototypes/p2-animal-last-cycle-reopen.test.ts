import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId, REPAIRS } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, harvestQty, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
function run(save: FarmSave, now: number, ...intents: unknown[]) {
  const parsed = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!parsed) throw Error("Lô thả/thu mẫu không qua bộ đọc JSON.");
  return serverApply(JSON.parse(JSON.stringify(save)), parsed, now, () => .5);
}

it.each(["HEN", "FISH"] as const)("clears only the exhausted %s slot and starts a full new cycle on explicit refill", (kind) => {
  const species = SLOT_SPECIES[kind];
  const animal = findItem(species);
  const [slot, neighbor] = ANIMAL_SLOTS.filter(x => x.kind === kind);
  if (!animal || !slot || !neighbor) throw Error("Thiếu dữ liệu vật nuôi/chỗ nuôi.");
  const first = plotId(slot.x, slot.y), second = plotId(neighbor.x, neighbor.y);
  const get = (save: FarmSave, id: string) => {
    const found = save.tiles.find(x => x.id === id);
    if (!found) throw Error("Không tìm thấy ô " + id);
    return found;
  };
  const farm = newSliceSave(at);
  const needsCoop = kind === "HEN";
  const prepared = { ...farm, level: sliceUnlockLevel(animal),
    gold: 4 * animal.buyCostGold + (needsCoop ? REPAIRS.COOP.gold : 0),
    inventory: needsCoop ? { ...farm.inventory, ...REPAIRS.COOP.mats } : farm.inventory };
  const repair = { type: "REPAIR", structureId: "COOP" };
  const stock = (tileId: string) => ({ type: "PLANT", tileId, itemId: species });
  const collect = { type: "HARVEST", tileId: first };
  const pair = run(prepared, at, ...(needsCoop ? [repair] : []), stock(first), stock(second));
  expect(pair.results.map(x => x.ok)).toEqual(needsCoop ? [true, true, true] : [true, true]);
  expect(pair.save.gold).toBe(2 * animal.buyCostGold);
  const base = pair.save;
  const duration = growMs(animal, base.region);
  const cycles = harvestCycles(animal);
  const spare = get(base, second);
  const qty = harvestQty(animal, get(base, first), base.region);
  expect(cycles).toBeGreaterThan(1);

  let save = base;
  for (let cycle = 1; cycle <= cycles; cycle++) {
    const due = at + cycle * duration;
    expect(get(save, first)).toMatchObject({ itemId: species, matureAt: due, harvestsLeft: cycles - cycle + 1 });
    const tooSoon = run(save, due - 1, collect);
    expect(tooSoon.results[0]?.ok).toBe(false);
    expect(tooSoon.ledger).toEqual([]);
    expect(get(tooSoon.save, first)).toEqual(get(save, first));

    const take = run(tooSoon.save, due, collect, collect);
    expect(take.results.map(x => x.ok)).toEqual([true, false]);
    expect(take.ledger).toEqual([]);
    expect(take.save.inventory[species]).toBe(qty * cycle);
    expect(take.save.counters?.[COUNTER.harvest(species)]).toBe(cycle);
    expect(get(take.save, second)).toEqual(spare);
    save = take.save;
  }

  expect(get(save, first)).toMatchObject({ itemId: null, matureAt: null, plantedAt: null, watered: false, mudApplied: false, isGolden: false });
  expect(get(save, first).harvestsLeft).toBeUndefined();
  const progress = applyXp(base.level, base.xp, cycles * animal.xpReward);
  expect([save.level, save.xp]).toEqual([progress.level, progress.xp]);
  const later = at + (cycles + 3) * duration;
  const empty = run(save, later, collect);
  expect(empty.results[0]?.ok).toBe(false);
  expect(empty.results[0]?.message).toContain("đang trống");
  expect(empty.save.inventory).toEqual(save.inventory);
  expect(empty.save.counters).toEqual(save.counters);
  expect(empty.save.pondMudCounter).toBe(save.pondMudCounter);
  expect(empty.save.gold).toBe(base.gold);

  const refilled = run(empty.save, later, stock(first), collect, stock(first));
  expect(refilled.results.map(x => x.ok)).toEqual([true, false, false]);
  expect(refilled.ledger).toEqual([{ currency: "GOLD", delta: -animal.buyCostGold,
    balance_after: animal.buyCostGold, reason: "PLANT", ref: species }]);
  const fresh = run(refilled.save, later + 1, collect);
  expect(fresh.results[0]?.ok).toBe(false);
  expect(fresh.save.inventory).toEqual(save.inventory);
  expect(fresh.save.counters).toEqual(save.counters);
  expect(fresh.save.pondMudCounter).toBe(save.pondMudCounter);
  expect(fresh.save.gold).toBe(animal.buyCostGold);
  expect(get(fresh.save, first)).toMatchObject({ itemId: species, plantedAt: later,
    matureAt: later + duration, harvestsLeft: cycles, watered: false });
  expect(get(fresh.save, second)).toEqual(spare);

  const newTake = run(fresh.save, later + duration, collect, collect);
  expect(newTake.results.map(x => x.ok)).toEqual([true, false]);
  expect(newTake.ledger).toEqual([]);
  expect(newTake.save.inventory[species]).toBe(qty * (cycles + 1));
  expect(newTake.save.counters?.[COUNTER.harvest(species)]).toBe(cycles + 1);
  expect(get(newTake.save, first)).toMatchObject({ itemId: species, harvestsLeft: cycles - 1,
    matureAt: later + 2 * duration });
  expect(get(newTake.save, second)).toEqual(spare);
});
