import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { findItem, growMs, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { SEASON_EPOCH_MS, seasonAt } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000, rice = "CROP_01", greens = "CROP_02", fish = SLOT_SPECIES.FISH;
const ship = { type: "DELIVER_ORDER", slot: 0 };
const clone = <T>(source: T): T => JSON.parse(JSON.stringify(source));
function run(save: FarmSave, now: number, ...intents: unknown[]) {
  const actions = parseActions(clone(intents));
  if (!actions) throw Error("Thiếu bộ đọc lô JSON.");
  return serverApply(clone(save), actions, now, () => 0);
}
function sample(save: FarmSave, trackedId: number) {
  const active = boardOf(clone(save)).slots[0];
  return { trackedId, activeId: active?.id ?? null, lines: active?.lines.map(line => ({
    itemId: line.itemId, required: line.qty, onHand: save.inventory[line.itemId] ?? 0,
  })) ?? [] };
}

it.each([greens, fish])("shows stock, not payout or slot identity, for GP-40 after %s first", first => {
  const ids = [rice, greens, fish];
  const crops = ids.map(id => {
    const item = findItem(id);
    if (!item) throw Error("Thiếu " + id);
    return item;
  });
  const original = newSliceSave(at);
  const land = original.tiles.find(x => x.zoneType === "LAND");
  const pond = ANIMAL_SLOTS.find(x => x.kind === "FISH");
  if (!land || !pond) throw Error("Thiếu ô ruộng hoặc ao.");
  const tileById = { [greens]: land.id, [fish]: plotId(pond.x, pond.y) };
  const base = { ...original, level: Math.max(...crops.map(sliceUnlockLevel)), inventory: {} };
  const pool = [...orderPool(base, seasonAt(at).season)];
  const rolls = [.99];
  for (const id of ids) {
    const i = pool.indexOf(id);
    expect(i).toBeGreaterThanOrEqual(0);
    rolls.push((i+.5)/pool.length, 0);
    pool.splice(i,1);
  }
  const intents = parseActions([{ type: "REFRESH_ORDERS" }]);
  if (!intents) throw Error("Mất REFRESH_ORDERS.");
  const issued = serverApply(clone(base), intents, at, () => rolls.shift() ?? 0);
  expect(issued.results[0]?.ok).toBe(true);
  const order = boardOf(issued.save).slots[0];
  if (!order) throw Error("Thiếu đơn.");
  expect(order.lines.map(line => line.itemId)).toEqual(ids);
  const stock = Object.fromEntries(order.lines.map(line => [line.itemId, line.qty - Number(line.itemId !== rice)]));
  const start = { ...issued.save, inventory: stock };
  let save = start, time = at;
  const shortage = sample(start, order.id);
  expect(shortage.lines.map(l => l.required - l.onHand)).toEqual([0,1,1]);
  expect(run(start,time,ship).results[0]?.ok).toBe(false);
  let partial = shortage;
  for (const id of [first, first === greens ? fish : greens]) {
    expect(typeof tileById[id]).toBe("string");
    const plant = run(save,time,{ type: "PLANT", tileId: tileById[id], itemId: id });
    expect(plant.results[0]?.ok).toBe(true);
    const crop = crops.find(c => c.id === id)!;
    time += growMs(crop, base.region);
    const gather = run(plant.save,time,{ type: "HARVEST", tileId: tileById[id] });
    expect(gather.results[0]?.ok).toBe(true);
    expect(gather.ledger).toEqual([]);
    save = gather.save;
    if (id === first) {
      partial = sample(save, order.id);
      expect(partial.lines.filter(l => l.onHand < l.required)).toHaveLength(1);
      const reject = run(save,time,ship);
      expect(reject.results[0]?.ok).toBe(false);
      expect(reject.ledger).toEqual([]);
    }
  }
  const complete = sample(save,order.id);
  expect(complete.activeId).toBe(order.id);
  expect(complete.lines.every(l => l.onHand >= l.required)).toBe(true);
  expect(complete.lines.filter(l => l.onHand === l.required)).not.toHaveLength(0);
  const shipped = run(save,time+1,ship);
  expect(shipped.results[0]?.ok).toBe(true);
  const retired = sample(shipped.save,order.id);
  expect(retired.activeId).not.toBe(order.id);
  const skip = run(save,time+1,{type:"SKIP_ORDER",slot:0});
  expect(skip.results[0]?.ok).toBe(true);
  const empty = sample(skip.save,order.id);
  expect(empty.activeId).toBeNull();
  if (first === greens && process.env.VAC_ART_FIXTURE) {
    writeFileSync(process.env.VAC_ART_FIXTURE, JSON.stringify({shortage,partial,complete,retired,empty},null,2)+"\n");
  }
});
