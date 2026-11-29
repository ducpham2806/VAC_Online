import { writeFileSync } from "node:fs";
import { expect, it, vi } from "vitest";
import { DREDGE_MUD_GAIN, DREDGE_STAMINA, GOLDEN_CHANCE, MAX_POND_MUD, MUD_ITEM_ID, applyMud, dredgePond, type FarmSave } from "../src/domain/farm";
import { questProgress, COUNTER } from "../src/domain/quests";
import { chapterQuest, SLICE_CHAPTERS } from "../src/domain/story";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const at=SEASON_EPOCH_MS+86_400_000;
const clone=<T>(v:T):T=>JSON.parse(JSON.stringify(v));
function reopen(s:FarmSave){
  const parsed=reconcileSliceSave(clone(s));
  if(!parsed) throw Error("Không đọc được save VAC.");
  return parsed;
}
function slice(s:FarmSave, now:number, ...intents:unknown[]){
  const acts=parseActions(clone(intents));
  if(!acts) throw Error("Không đọc được lô hành động.");
  return serverApply(clone(s),acts,now,()=>0);
}
const candidates:Record<string,unknown>={};
it.each([[false,GOLDEN_CHANCE],[true,GOLDEN_CHANCE-.000001]] as const)("an actual %s golden mud application satisfies exactly authoritative CH2 counters but never unlocks P1", (golden,roll)=>{
  const q=chapterQuest(2);
  if(!q?.objectives) throw Error("Thiếu mục tiêu Ch.2 từ catalog.");
  expect(q.objectives.map(o=>[o.counter,o.target])).toEqual([[COUNTER.DREDGE,1],[COUNTER.APPLY_MUD,1]]);
  expect(q.minLevel).toBe(3);
  expect(SLICE_CHAPTERS).not.toContain(2);
  const farm=newSliceSave(at), land=farm.tiles.find(t=>t.zoneType==="LAND");
  if(!land) throw Error("Thiếu ô trồng lúa.");
  const prep=slice({...farm,level:q.minLevel,stamina:DREDGE_STAMINA,pondMudCounter:MAX_POND_MUD},at,
    {type:"PLANT",tileId:land.id,itemId:"CROP_01"},{type:"WATER",tileId:land.id});
  expect(prep.results.map(r=>r.ok)).toEqual([true,true]);
  const before=reopen(prep.save);
  const check=(s:FarmSave)=>questProgress(q.objectives!,s.counters).map(({have,target,done},index)=>({
    key:q.objectives![index].counter,have,target,done
  }));
  expect(check(before).map(x=>x.done)).toEqual([false,false]);
  const noEnergy=dredgePond({...before,stamina:DREDGE_STAMINA-1},at);
  expect(noEnergy.ok).toBe(false);
  const noMud=applyMud(before,land.id,at+1,()=>0);
  expect(noMud.ok).toBe(false);
  const scoop=dredgePond(before,at);
  if(!scoop.ok) throw Error(scoop.message);
  const dredged=reopen(scoop.save);
  expect(dredged.pondMudCounter).toBe(0);
  expect(dredged.inventory[MUD_ITEM_ID]).toBe(DREDGE_MUD_GAIN);
  expect(check(dredged).map(x=>x.done)).toEqual([true,false]);
  const reject=dredgePond(dredged,at+1);
  expect(reject.ok).toBe(false);
  const draw=vi.fn(()=>roll);
  const fertilized=applyMud(dredged,land.id,at+1,draw);
  if(!fertilized.ok) throw Error(fertilized.message);
  expect(draw).toHaveBeenCalledTimes(1);
  const final=reopen(fertilized.save);
  expect(final.tiles.find(t=>t.id===land.id)).toMatchObject({watered:true,mudApplied:true,isGolden:golden});
  expect(final.inventory[MUD_ITEM_ID]).toBe(DREDGE_MUD_GAIN-1);
  expect(check(final).map(x=>x.done)).toEqual([true,true]);
  const repeat=applyMud(final,land.id,at+1,draw);
  expect(repeat.ok).toBe(false);
  expect(draw).toHaveBeenCalledTimes(1);
  const locked=slice(final,at+1,{type:"CLAIM_CHAPTER",chapterNo:2});
  expect(locked.results[0]?.ok).toBe(false);
  expect(locked.ledger).toEqual([]);
  expect(reopen(locked.save)).toEqual(final);
  candidates[golden ? "golden" : "ordinary"]={before:check(before),dredged:check(dredged),applied:check(final),isGolden:golden};
  if(golden&&process.env.VAC_ART_FIXTURE) writeFileSync(process.env.VAC_ART_FIXTURE,
    JSON.stringify({chapter:q.chapter,minLevel:q.minLevel,live:false,...candidates},null,2)+"\n");
});
