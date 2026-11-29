import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { effectiveCharAt, estateOf, plotId, RECLAIM_REGIONS } from "../src/domain/estate";
import type { FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const run = (save: FarmSave, ...intents: unknown[]) => {
  const actions = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!actions) throw Error("Không đọc được lô khai hoang.");
  return serverApply(JSON.parse(JSON.stringify(save)), actions, at, () => .5);
};

it.each([0,1])("exports a marker from map and actual plot after reclaiming region %s", (target) => {
  const [coord] = RECLAIM_REGIONS[target];
  if (!coord) throw Error("Thiếu tọa độ vùng đã thiết kế.");
  const key = plotId(coord.x,coord.y);
  const look = (save: FarmSave, x = coord.x, y = coord.y) => {
    const tile = effectiveCharAt(x,y,estateOf(save));
    const plotPresent = save.tiles.some(t => t.id === plotId(x,y) && t.zoneType === "LAND");
    return { marker: tile === "F" && plotPresent ? "open" : tile === "w" && !plotPresent ? "locked" : "unknown",
      mapTile: tile, plotPresent };
  };
  const start = newSliceSave(at);
  const locked = look(start);
  expect(locked).toEqual({ marker:"locked",mapTile:"w",plotPresent:false });
  const reclaim = (regionIndex: number) => ({ type:"RECLAIM", regionIndex });
  let prepared = start;
  if (target === 1) {
    const refused = run(start, reclaim(1));
    expect(refused.results[0]?.ok).toBe(false);
    expect(look(refused.save)).toEqual(locked);
    const first = run(refused.save, reclaim(0));
    expect(first.results[0]?.ok).toBe(true);
    prepared = loadServerSave(JSON.parse(JSON.stringify(first.save)), at);
    expect(look(prepared)).toEqual(locked);
  }
  const changed = run(prepared,reclaim(target));
  expect(changed.results[0]?.ok).toBe(true);
  if (target === 0) {
    const outside = RECLAIM_REGIONS[1][0];
    expect(look(changed.save,outside.x,outside.y)).toEqual(locked);
  }
  const open = look(changed.save);
  const reopened = loadServerSave(JSON.parse(JSON.stringify(changed.save)), at);
  expect(open).toEqual({ marker:"open",mapTile:"F",plotPresent:true });
  expect(look(reopened)).toEqual(open);
  expect(reopened.tiles.filter(t => t.id === key)).toHaveLength(1);
  if (process.env.VAC_RECLAIM_MARKER_FIXTURE && target === 0) writeFileSync(
    process.env.VAC_RECLAIM_MARKER_FIXTURE,
    JSON.stringify({ source:"offline parseActions/serverApply/effectiveCharAt", locked, open:look(reopened) },null,2)+"\n");
});
