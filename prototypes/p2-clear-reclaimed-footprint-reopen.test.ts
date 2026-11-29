import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { layoutCharAt } from "../src/data/estateLayout";
import { CLEAR_RULES, OBSTACLES, REPAIRS, effectiveCharAt, estateOf, obstacleAt, reclaimCost, type Obstacle } from "../src/domain/estate";
import { EXPAND_STAMINA, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const clone = <T>(value:T):T => JSON.parse(JSON.stringify(value));
function run(save: FarmSave, ...intents:unknown[]) {
  const actions = parseActions(clone(intents));
  if (!actions) throw Error("Thiếu bộ đọc JSON.");
  return serverApply(clone(save),actions,at,()=>0);
}
function footprint(save: FarmSave, obstacle: Obstacle) {
  return obstacle.tiles.map(pos=>({...pos, terrain:effectiveCharAt(pos.x,pos.y,estateOf(save))}));
}
const fixtures: Record<string,unknown> = {};

it.each([["TREE","COOP"],["ROCK","WELL"]] as const)("GP14 clears the full %s footprint after opening region 1, then repairs %s once", (kind,structureId) => {
  const [chosen, neighbor] = OBSTACLES.filter(o => o.kind===kind);
  const sacred = OBSTACLES.find(o=>o.tiles.some(({x,y})=>layoutCharAt(x,y)==="D"));
  if (!chosen || !neighbor) throw Error("Thiếu cặp chướng ngại đúng bố cục.");
  expect(sacred).toBeUndefined();
  if (kind==="TREE") expect(chosen.tiles.length).toBeGreaterThan(1);
  const clear = CLEAR_RULES[kind], repair = REPAIRS[structureId];
  const need = repair.mats[clear.item] ?? 0;
  expect(need).toBeGreaterThan(clear.qty);
  const base = {...newSliceSave(at), gold:reclaimCost(0)+repair.gold, stamina:EXPAND_STAMINA+clear.stamina,
    inventory:{[clear.item]:need-clear.qty}};
  const opened = run(base,{type:"RECLAIM",regionIndex:0});
  expect(opened.results[0]?.ok).toBe(true);
  const before = clone(opened.save);
  expect(estateOf(before).reclaimed).toBe(1);
  const expectedBlocked = kind==="TREE" ? "T" : "R";
  expect(footprint(before,chosen).map(t=>t.terrain)).toEqual(chosen.tiles.map(()=>expectedBlocked));
  for (const cell of chosen.tiles) expect(obstacleAt(cell.x,cell.y)?.id).toBe(chosen.id);
  const clearAction = {type:"CLEAR",obstacleId:chosen.id};
  const repairAction = {type:"REPAIR",structureId};
  const refusal = run({...before,stamina:clear.stamina-1},clearAction);
  expect(refusal.results[0]?.ok).toBe(false);
  expect(refusal.ledger).toEqual([]);
  expect(estateOf(refusal.save)).toEqual(estateOf(before));
  expect(refusal.save.inventory).toEqual(before.inventory);
  const initialRepair = run(before,repairAction);
  expect(initialRepair.results[0]?.ok).toBe(false);
  expect(initialRepair.ledger).toEqual([]);
  expect(initialRepair.save.gold).toBe(before.gold);
  const rejectSacred = run(before,{type:"CLEAR",obstacleId:"T_25_2"});
  expect(rejectSacred.results[0]?.ok).toBe(false);
  expect(rejectSacred.ledger).toEqual([]);
  const first = run(before,clearAction,clearAction);
  expect(first.results.map(r=>r.ok)).toEqual([true,false]);
  expect(first.ledger).toEqual([{currency:"STAMINA",delta:-clear.stamina,balance_after:0,reason:"CLEAR",ref:chosen.id}]);
  const after = clone(first.save);
  expect(after.inventory[clear.item]).toBe(need);
  expect(after.gold).toBe(before.gold);
  expect(new Map(after.tiles.map(t=>[t.id,t]))).toEqual(new Map(before.tiles.map(t=>[t.id,t])));
  expect(estateOf(after)).toEqual({...estateOf(before),cleared:[chosen.id]});
  expect(footprint(after,chosen).map(t=>t.terrain)).toEqual(chosen.tiles.map(()=>"."));
  expect(footprint(after,neighbor)).toEqual(footprint(before,neighbor));
  const fixed = run(after,repairAction,clearAction,repairAction);
  expect(fixed.results.map(r=>r.ok)).toEqual([true,false,false]);
  expect(fixed.ledger).toEqual([{currency:"GOLD",delta:-repair.gold,balance_after:0,reason:"REPAIR",ref:structureId}]);
  const done = clone(fixed.save);
  expect(done.inventory[clear.item]).toBe(0);
  expect(estateOf(done)).toEqual({...estateOf(after),repaired:[structureId]});
  expect(footprint(done,chosen)).toEqual(footprint(after,chosen));
  expect(footprint(done,neighbor)).toEqual(footprint(before,neighbor));
  expect(run(done,clearAction,repairAction).ledger).toEqual([]);
  const fundedRetry = run({...done,stamina:clear.stamina},clearAction);
  expect(fundedRetry.results[0]?.ok).toBe(false);
  expect(fundedRetry.ledger).toEqual([]);
  expect(fundedRetry.save.inventory).toEqual(done.inventory);
  fixtures[kind] = {chosen:chosen.id, neighbor:neighbor.id, structureId, footprintCells:chosen.tiles.length,
    before:{estate:estateOf(before)}, after:{estate:estateOf(after)}, done:{estate:estateOf(done)}};
  if (kind==="ROCK" && process.env.VAC_ART_FIXTURE) {
    writeFileSync(process.env.VAC_ART_FIXTURE,JSON.stringify(fixtures,null,2)+"\n");
  }
});
