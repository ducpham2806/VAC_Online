import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { findItem, growMs, MAX_POND_MUD, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
function run(save: FarmSave, now: number, ...intents: unknown[]) {
  const actions = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!actions) throw Error("Lô Ao không qua được bộ đọc JSON.");
  return serverApply(JSON.parse(JSON.stringify(save)), actions, now, () => .5);
}

it.each([0, 2])("exports verified last-unit pond snapshot and preserves it after reopen in pond slot %i", (index) => {
  const fish = findItem(SLOT_SPECIES.FISH), slot = ANIMAL_SLOTS.filter(x => x.kind === "FISH")[index];
  if (!fish || !slot) throw Error("Thiếu cá hoặc ô ao.");
  const tileId = plotId(slot.x, slot.y);
  const state = { ...newSliceSave(at), level: sliceUnlockLevel(fish), pondMudCounter: MAX_POND_MUD - 1 };
  const stocked = run(state, at, { type: "PLANT", itemId: fish.id, tileId });
  expect(stocked.results[0]?.ok).toBe(true);
  const harvest = { type: "HARVEST", tileId };
  const span = growMs(fish, state.region);
  const early = run(stocked.save, at + span - 1, harvest);
  expect(early.results[0]?.ok).toBe(false);
  expect(early.save.pondMudCounter).toBe(MAX_POND_MUD - 1);
  const finish = run(early.save, at + span, harvest, harvest);
  expect(finish.results.map(row => row.ok)).toEqual([true, false]);
  expect(finish.save.pondMudCounter).toBe(MAX_POND_MUD);
  const reloaded = loadServerSave(JSON.parse(JSON.stringify(finish.save)), at + span + 1);
  expect(reloaded.pondMudCounter).toBe(MAX_POND_MUD);
  const capped = run(reloaded, at + 2 * span, harvest);
  expect(capped.results[0]?.ok).toBe(true);
  expect(capped.save.pondMudCounter).toBe(MAX_POND_MUD);
  const destination = process.env.VAC_BOARD_FIXTURE;
  if (destination && index === 0) {
    const sample = (save: FarmSave) => ({ pondMudCounter: save.pondMudCounter });
    writeFileSync(destination, JSON.stringify({
      source: "offline engine pond harvest / decoded save; not connected",
      capacity: MAX_POND_MUD,
      waiting_before_harvest: sample(early.save),
      ready_after_harvest: sample(finish.save),
      ready_after_reopen: sample(reloaded),
      ready_after_next_harvest: sample(capped.save),
    }, null, 2) + "\n");
  }
});
