import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { sliceUnlockLevel } from "../src/data/sliceContent";
import { findItem, growMs, isMature, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const start = SEASON_EPOCH_MS + 86_400_000;
const run = (save: FarmSave, now: number, ...intents: unknown[]) => {
  const parsed = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!parsed) throw Error("Không đọc được lô kiểm thử.");
  return serverApply(JSON.parse(JSON.stringify(save)), parsed, now, () => .5);
};

it.each([["CROP_01", "NORTH"], ["CROP_05", "CENTRAL"]] as const)
("shows an exact harvest marker through JSON for %s (%s)", (species, region) => {
  const farm = newSliceSave(start);
  const tile = farm.tiles.find(t => t.zoneType === "LAND");
  const crop = findItem(species);
  if (!tile || !crop) throw Error("Thiếu cây và ô chuẩn.");
  const initial = { ...farm, level: sliceUnlockLevel(crop), region };
  const harvest = { type: "HARVEST", tileId: tile.id };
  const planted = run(initial, start, { type: "PLANT", itemId: species, tileId: tile.id });
  expect(planted.results[0]?.ok).toBe(true);
  const due = start + growMs(crop, region);
  const pre = run(planted.save, due - 1, harvest);
  expect(pre.results[0]?.ok).toBe(false);

  const view = (saved: FarmSave, now: number) => {
    const plot = saved.tiles.find(t => t.id === tile.id);
    if (!plot?.itemId) return { marker: "empty", itemId: null };
    return { marker: isMature(plot, now) ? "ready" : "growing", itemId: plot.itemId };
  };
  const early = view(pre.save, due - 1);
  const reopened = loadServerSave(JSON.parse(JSON.stringify(pre.save)), due);
  const ready = view(reopened, due);
  const took = run(reopened, due, harvest);
  expect(took.results[0]?.ok).toBe(true);
  const empty = view(loadServerSave(JSON.parse(JSON.stringify(took.save)), due + 1), due + 1);
  expect([early.marker, ready.marker, empty.marker]).toEqual(["growing", "ready", "empty"]);
  const path = process.env.VAC_HARVEST_TAG_FIXTURE;
  if (path && species === "CROP_01") writeFileSync(path,
    JSON.stringify({ source: "offline parseActions/serverApply/loadServerSave",
      growing_before: early, ready_at: ready, empty_after: empty }, null, 2) + "\n");
});
