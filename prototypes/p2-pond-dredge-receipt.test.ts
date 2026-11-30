import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { dredgePond, DREDGE_MUD_GAIN, DREDGE_STAMINA, findItem, growMs, MAX_POND_MUD, MUD_ITEM_ID, type FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const json = <T>(v: T) => JSON.parse(JSON.stringify(v)) as T;
const reopen = (s: FarmSave, now: number) => loadServerSave(json(s), now);
function dispatch(save: FarmSave, now: number, ...actions: unknown[]) {
  const parsed = parseActions(json(actions));
  if (!parsed) throw Error("Lô ao không qua đọc JSON");
  return serverApply(json(save), parsed, now, () => 0.5);
}
function report(save: FarmSave) {
  return { mud: save.pondMudCounter, buckets: save.inventory[MUD_ITEM_ID] ?? 0,
    energy: save.stamina, dredges: save.counters?.[COUNTER.DREDGE] ?? 0 };
}
function scenario(slotIndex: number) {
  const fish = findItem(SLOT_SPECIES.FISH), slot = ANIMAL_SLOTS.filter(x => x.kind === "FISH")[slotIndex];
  if (!fish || !slot) throw Error("Thiếu ô ao");
  const tileId = plotId(slot.x, slot.y);
  const fresh = { ...newSliceSave(at), level: sliceUnlockLevel(fish), pondMudCounter: MAX_POND_MUD - 1 };
  const sow = dispatch(fresh, at, { type: "PLANT", itemId: fish.id, tileId });
  expect(sow.results[0]?.ok).toBe(true);
  const now = at + growMs(fish, fresh.region);
  const harvest = { type: "HARVEST", tileId };
  const early = dispatch(sow.save, now - 1, harvest);
  const full = dispatch(reopen(early.save, now - 1), now, harvest, harvest);
  expect(early.results.map(r => r.ok)).toEqual([false]);
  expect(full.results.map(r => r.ok)).toEqual([true, false]);
  const fullSaved = reopen(full.save, now);
  expect(fullSaved.pondMudCounter).toBe(MAX_POND_MUD);
  expect(fullSaved.inventory[fish.id]).toBeGreaterThan(0);
  const sameFish = fullSaved.tiles.find(t => t.id === tileId);
  const tired = { ...fullSaved, stamina: DREDGE_STAMINA - 1, staminaUpdatedAt: now };
  const denied = dredgePond(tired, now);
  expect(denied.ok).toBe(false);
  const canDredge = { ...tired, stamina: DREDGE_STAMINA };
  const dug = dredgePond(canDredge, now);
  if (!dug.ok) throw Error(dug.message);
  const saved = reopen(dug.save, now);
  expect(report(saved)).toEqual({ mud: 0, buckets: DREDGE_MUD_GAIN, energy: 0, dredges: 1 });
  expect(saved.tiles.find(t => t.id === tileId)).toEqual(sameFish);
  expect(saved.inventory[fish.id]).toBe(fullSaved.inventory[fish.id]);
  expect(saved.gold).toBe(fullSaved.gold);
  const duplicate = dredgePond(saved, now);
  expect(duplicate.ok).toBe(false);
  const final = reopen(saved, now);
  expect(report(final)).toEqual(report(saved));
  return { tileId, capacity: MAX_POND_MUD, actions: [
    { id: "nearly", accepted: null, ...report(early.save) },
    { id: "filled", accepted: full.results[0]?.ok, ...report(fullSaved) },
    { id: "denied", accepted: denied.ok, ...report(tired) },
    { id: "dredged", accepted: dug.ok, ...report(saved) },
    { id: "duplicate", accepted: duplicate.ok, ...report(final) },
    { id: "reloaded", accepted: null, ...report(final) },
  ] };
}
it("exports two actual filled pond and dredge receipts without a false award", () => {
  const rows = [scenario(0), scenario(2)];
  expect(rows[0].tileId).not.toBe(rows[1].tileId);
  for (const row of rows) expect(row.actions.map(x => x.accepted)).toEqual([null, true, false, true, false, null]);
  if (process.env.VAC_DREDGE_JSON) writeFileSync(process.env.VAC_DREDGE_JSON, JSON.stringify(rows, null, 2)+"\n");
});
