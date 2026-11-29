import { writeFileSync } from "node:fs";
import { expect, it, vi } from "vitest";
import { applyMud, findItem, GOLDEN_CHANCE, MUD_ITEM_ID, type FarmSave } from "../src/domain/farm";
import { diffVfxEvents, MAX_TILE_EVENTS_PER_UPDATE } from "../src/domain/vfxEvents";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";
import { sliceUnlockLevel } from "../src/data/sliceContent";

const at = Date.UTC(2026,10,28);
const clone = <T>(source:T):T => JSON.parse(JSON.stringify(source));
function reopen(save: FarmSave): FarmSave {
  const out = reconcileSliceSave(clone(save));
  if (!out) throw Error("Không nạp được JSON mẫu.");
  return out;
}
const run = (save: FarmSave, now: number, ...actions: Action[]) =>
  applyActions(reopen(save), actions, { now, gameStage: 1, slice: false, season: "XUAN", rng: () => 0 });

it.each(["CROP_01", "CROP_02"])("GP12 emits one golden event for %s and suppresses non-edges", itemId => {
  const farm = newSliceSave(at), item = findItem(itemId);
  const plotIds = farm.tiles.filter(t => t.zoneType === "LAND").slice(0, MAX_TILE_EVENTS_PER_UPDATE + 1).map(t => t.id);
  if (!item || plotIds.length <= MAX_TILE_EVENTS_PER_UPDATE) throw Error("Thiếu ruộng mẫu hoặc giống.");
  const [target, another] = plotIds;
  const base = {...farm, stamina: 100, level: sliceUnlockLevel(item), inventory: {[MUD_ITEM_ID]:plotIds.length}};
  let wet = base as FarmSave;
  for (const tileId of plotIds) {
    const prepared = run(wet,at,{ type:"PLANT", tileId, itemId }, { type:"WATER", tileId });
    expect(prepared.results.map(r=>r.ok)).toEqual([true,true]);
    wet = reopen(prepared.save);
  }
  const rng = (value:number) => vi.fn(()=>value);
  const drawing = rng(GOLDEN_CHANCE-0.000001);
  const edge = applyMud(reopen(wet),target,at+1,drawing);
  if (!edge.ok) throw Error(edge.message);
  expect(drawing).toHaveBeenCalledTimes(1);
  const gold = reopen(edge.save);
  const golden = diffVfxEvents(wet,gold);
  expect(golden).toEqual([{kind:"golden",tileId:target}]);
  expect(gold.tiles.find(t=>t.id===another)).toEqual(wet.tiles.find(t=>t.id===another));

  const normal = applyMud(reopen(wet),target,at+1,()=>GOLDEN_CHANCE);
  if (!normal.ok) throw Error(normal.message);
  expect(normal.save.tiles.find(t=>t.id===target)).toMatchObject({mudApplied:true,isGolden:false});
  const ordinary = diffVfxEvents(wet,reopen(normal.save));
  expect(ordinary).toEqual([]);
  const stable = diffVfxEvents(gold,reopen(gold));
  expect(stable).toEqual([]);
  const repeatRng = rng(0);
  const redo = applyMud(reopen(gold),target,at+2,repeatRng);
  expect(redo.ok).toBe(false);
  expect(repeatRng).not.toHaveBeenCalled();
  const rejected = diffVfxEvents(gold,reopen(gold));
  expect(rejected).toEqual([]);
  const picked = run(gold,at+2,{type:"HARVEST",tileId:target});
  expect(picked.results[0]?.ok).toBe(true);
  const collected = diffVfxEvents(gold,reopen(picked.save));
  expect(collected.map(x=>x.kind)).toContain("harvest");
  expect(collected.map(x=>x.kind)).not.toContain("golden");
  const other = applyMud(reopen(wet),another,at+1,()=>0);
  if (!other.ok) throw Error(other.message);
  const differentTile = diffVfxEvents(wet,reopen(other.save));
  expect(differentTile).toEqual([{kind:"golden",tileId:another}]);

  let afterBulk = wet;
  for (const tileId of plotIds) {
    const b = applyMud(reopen(afterBulk),tileId,at+1,()=>0);
    if (!b.ok) throw Error(b.message);
    afterBulk = b.save;
  }
  const bulk = diffVfxEvents(wet,reopen(afterBulk));
  expect(bulk).toEqual([]);
  if (itemId==="CROP_01" && process.env.VAC_ART_FIXTURE) {
    writeFileSync(process.env.VAC_ART_FIXTURE,
      JSON.stringify({target, golden, ordinary, stable, rejected, collected, differentTile, bulk},null,2)+"\n");
  }
});
