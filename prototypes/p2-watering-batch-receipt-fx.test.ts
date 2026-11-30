import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { isRepaired, REPAIRS } from "../src/domain/estate";
import type { FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86_400_000;
const jsonClone = <T>(value: T): T => JSON.parse(JSON.stringify(value));
const water = (tileId: string) => ({ type: "WATER", tileId });
const sow = (tileId: string) => ({ type: "PLANT", itemId: "CROP_01", tileId });
const read = (save: FarmSave, at: number) => loadServerSave(jsonClone(save), at);
function run(save: FarmSave, at: number, intents: unknown[]) {
  const actions = parseActions(jsonClone(intents));
  if (!actions) throw Error("Lô thao tác mẫu không đọc được.");
  return { actions, ...serverApply(jsonClone(save), actions, at, () => .5) };
}

it("round-trips mixed WATER receipts through actual dispatcher and save load", () => {
  const initial = newSliceSave(now);
  const cells = initial.tiles.filter(t => t.zoneType === "LAND").slice(0,2).map(t => t.id);
  const [a,b] = cells;
  if (!a || !b) throw Error("Thiếu hai ô lúa.");
  const repair = REPAIRS.WELL;
  const seeded = run({...initial, gold: initial.gold + repair.gold, inventory: {...initial.inventory,...repair.mats}}, now, [sow(a),sow(b)]);
  expect(seeded.results.map(r => r.ok)).toEqual([true,true]);
  expect(isRepaired(seeded.save, "WELL")).toBe(false);
  const wet = (s: FarmSave) => cells.map(id => s.tiles.find(t => t.id === id)?.watered);
  expect(wet(seeded.save)).toEqual([false,false]);
  const first = run(seeded.save, now+1, [water(a),water(b)]);
  expect(first.results.map(r=>[r.index, r.ok])).toEqual([[0,true],[1,false]]);
  expect(first.results[1]?.message).toContain("Sửa Giếng");
  expect(wet(first.save)).toEqual([true,false]);
  const loaded = read(first.save,now+2);
  expect(wet(loaded)).toEqual([true,false]);
  const fixed = run(loaded,now+3,[{type:"REPAIR",structureId:"WELL"}]);
  expect(fixed.results.map(r=>r.ok)).toEqual([true]);
  expect(isRepaired(fixed.save,"WELL")).toBe(true);
  expect(wet(fixed.save)).toEqual([true,false]);
  const second = run(fixed.save,now+4,[water(a),water(b)]);
  const repeated = run(read(second.save,now+5),now+6,[water(a),water(b)]);
  expect(second.results.map(r=>[r.index,r.ok])).toEqual([[0,false],[1,true]]);
  expect(repeated.results.map(r=>[r.index,r.ok])).toEqual([[0,false],[1,false]]);
  expect(wet(second.save)).toEqual([true,true]);
  expect(wet(repeated.save)).toEqual([true,true]);
  for (const item of [first,second,repeated]) expect(item.ledger).toEqual([]);
  expect(repeated.save.counters?.[COUNTER.WATER]).toBe(2);
  const response = (r: ReturnType<typeof run>) => ({ actions:r.actions,results:r.results,wet:wet(r.save) });
  if(process.env.VAC_WATER_JSON) writeFileSync(process.env.VAC_WATER_JSON,JSON.stringify({cells,initial:wet(seeded.save),first:response(first),reopened:wet(loaded),fixed:response(fixed),second:response(second),repeated:response(repeated)},null,2)+"\n");
});
