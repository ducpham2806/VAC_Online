import { expect, it, vi } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { applyMud, findItem, GOLDEN_CHANCE, MUD_ITEM_ID, type FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { diffVfxEvents } from "../src/domain/vfxEvents";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";
import { applyP2Mud, prepareP2Mud, type MudIntent } from "./p2-mud-target";
const at=SEASON_EPOCH_MS+86_400_000;
const clone=<T>(v:T):T=>JSON.parse(JSON.stringify(v));
function run(save:FarmSave,now:number,...intents:unknown[]){
  const actions=parseActions(clone(intents));
  if(!actions) throw Error("invalid sample intents");
  const out=serverApply(clone(save),actions,now,()=>0);
  expect(out.results.map(r=>r.ok)).toEqual(intents.map(()=>true));
  return clone(out.save);
}
const tile=(s:FarmSave,id:string)=>s.tiles.find(t=>t.id===id)!;
const sow=(tileId:string,itemId:string)=>({type:"PLANT",tileId,itemId});
const water=(tileId:string)=>({type:"WATER",tileId});
const take=(tileId:string)=>({type:"HARVEST",tileId});
const capture=(s:FarmSave,id:string,now:number)=>{
  const out=prepareP2Mud(s,id,now);
  if(!out.ok) throw Error(out.reason);
  return out.intent;
};

it.each([["CROP_01",false],["CROP_02",true]] as const)("only watered LAND selection drives same-tile %s success, golden %s", (id,golden)=>{
  const start=newSliceSave(at), crop=findItem(id);
  const [a,b]=start.tiles.filter(t=>t.zoneType==="LAND");
  if(!a||!b||!crop) throw Error("need fixture crop and two plots");
  const base={...start,level:sliceUnlockLevel(crop),inventory:{[MUD_ITEM_ID]:2}};
  const planted=run(base,at,sow(a.id,id),sow(b.id,id));
  const draw=vi.fn(()=>golden ? GOLDEN_CHANCE-.000001 : GOLDEN_CHANCE);
  const dry={tileId:a.id,itemId:id,plantedAt:at} satisfies MudIntent;
  const before=clone(planted);
  // Demonstrate why the P2 gate exists: the older generic domain delegate itself has no water check.
  expect(applyMud(planted,a.id,at+1,()=>0).ok).toBe(true);
  expect(prepareP2Mud(planted,a.id,at+1)).toMatchObject({ok:false,reason:"NEED_WATER"});
  expect(applyP2Mud(planted,dry,at+1,draw)).toMatchObject({ok:false,reason:"NEED_WATER"});
  expect(draw).not.toHaveBeenCalled();
  expect(planted).toEqual(before);
  const wet=run(planted,at+2,water(a.id));
  const permit=capture(wet,a.id,at+2);
  expect(permit).toEqual(dry);
  const done=applyP2Mud(clone(wet),permit,at+3,draw);
  if(!done.ok) throw Error(done.reason);
  expect(draw).toHaveBeenCalledTimes(1);
  expect(tile(done.save,a.id)).toMatchObject({watered:true,mudApplied:true,isGolden:golden});
  expect(tile(done.save,b.id)).toEqual(tile(wet,b.id));
  expect(done.save.inventory[MUD_ITEM_ID]).toBe(1);
  expect(done.save.counters?.[COUNTER.APPLY_MUD]).toBe(1);
  expect(diffVfxEvents(wet,done.save).filter(e=>e.kind==="golden")).toEqual(golden ? [{kind:"golden",tileId:a.id}]:[]);
  expect(applyP2Mud(clone(done.save),permit,at+3,draw)).toMatchObject({ok:false,reason:"ALREADY_APPLIED"});
  expect(draw).toHaveBeenCalledTimes(1);
});

it.each([false,true])("revalidates after walking: replant same species = %s", same=>{
  const id="CROP_01", replacement=same?id:"CROP_02";
  const farm=newSliceSave(at);
  const [a,b]=farm.tiles.filter(t=>t.zoneType==="LAND");
  const newCrop=findItem(replacement);
  if(!a||!b||!newCrop) throw Error("need both plots");
  const base={...farm,level:sliceUnlockLevel(newCrop),inventory:{[MUD_ITEM_ID]:1}};
  const planted=run(base,at,sow(a.id,id),sow(b.id,id),water(a.id));
  const intent=capture(planted,a.id,at+1);
  const due=tile(planted,a.id).matureAt!;
  const draw=vi.fn(()=>0);
  expect(applyP2Mud(clone(planted),intent,due,draw)).toMatchObject({ok:false,reason:"READY_TO_HARVEST"});
  expect(draw).not.toHaveBeenCalled();
  const newSave=run(planted,due,take(a.id),sow(a.id,replacement),water(a.id));
  expect(tile(newSave,a.id).plantedAt).not.toBe(intent.plantedAt);
  const ready=capture(newSave,a.id,due+1);
  const unchanged=clone(newSave);
  expect(applyP2Mud(newSave,intent,due+1,draw)).toMatchObject({ok:false,reason:"STALE_CROP"});
  expect(newSave).toEqual(unchanged);
  expect(draw).not.toHaveBeenCalled();
  const result=applyP2Mud(newSave,ready,due+1,draw);
  if(!result.ok) throw Error(result.reason);
  expect(draw).toHaveBeenCalledTimes(1);
  expect(tile(result.save,b.id)).toEqual(tile(newSave,b.id));
});

it("rejects absent and non-crop targets, exhausted/corrupt stock and invalid crop before RNG", ()=>{
  const farm=newSliceSave(at), crop=findItem("CROP_01"), fish=findItem(SLOT_SPECIES.FISH);
  const [a,empty]=farm.tiles.filter(t=>t.zoneType==="LAND");
  const pond=ANIMAL_SLOTS.find(t=>t.kind==="FISH");
  if(!a||!empty||!pond||!crop||!fish) throw Error("expected engine data");
  const id=plotId(pond.x,pond.y);
  const planted=run({...farm,level:Math.max(sliceUnlockLevel(crop),sliceUnlockLevel(fish)),inventory:{[MUD_ITEM_ID]:1}},at,
    sow(a.id,crop.id),water(a.id),sow(id,fish.id));
  const valid=capture(planted,a.id,at+1);
  const draw=vi.fn(()=>0);
  expect(applyP2Mud(planted,{...valid,tileId:"missing"},at+1,draw)).toMatchObject({ok:false,reason:"UNKNOWN_PLOT"});
  expect(applyP2Mud(planted,{...valid,tileId:empty.id},at+1,draw)).toMatchObject({ok:false,reason:"NOT_CROP"});
  expect(applyP2Mud(planted,{...valid,tileId:id,itemId:fish.id},at+1,draw)).toMatchObject({ok:false,reason:"NOT_CROP"});
  for(const malformed of [null,Infinity]) {
    const state={...planted,tiles:planted.tiles.map(t=>t.id===a.id ? {...t,matureAt:malformed} : t)};
    expect(applyP2Mud(state,valid,at+1,draw)).toMatchObject({ok:false,reason:"INVALID_CROP"});
  }
  for(const stock of [0,-1,.5,Infinity]){
    const invalid={...planted,inventory:{[MUD_ITEM_ID]:stock}};
    expect(applyP2Mud(invalid,valid,at+1,draw)).toMatchObject({ok:false,reason:"NO_MUD"});
  }
  expect(draw).not.toHaveBeenCalled();
});
