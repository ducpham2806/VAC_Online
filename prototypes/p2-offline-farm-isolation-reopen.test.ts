import { afterEach,beforeEach,expect,it } from "vitest";
import { estateOf,plotId,reclaimCost,RECLAIM_REGIONS } from "../src/domain/estate";
import { findItem,type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions,type Action } from "../src/engine/applyActions";
import {
  newSliceSave,preserveOfflineSliceSave,reconcileSliceSave,SLICE_OFFLINE_SAVE_KEY,SLICE_SAVE_KEY,SLICE_SAVE_VERSION,
} from "../src/game/slice/sliceSave";

const start=SEASON_EPOCH_MS+86_400_000;
const crop="CROP_01";
const reset=()=>{
  localStorage.removeItem(SLICE_SAVE_KEY);
  localStorage.removeItem(SLICE_OFFLINE_SAVE_KEY);
};
beforeEach(reset);
afterEach(reset);

const run=(s:FarmSave,now:number,...actions:Action[])=>applyActions(s,actions,{
  now,gameStage:1,slice:false,season:"XUAN",rng:()=>.5,
});
const encode=(save:FarmSave)=>JSON.stringify({
  state:{save,seedId:crop,seasonOverride:null,tut:{ moved:true, sold:false, hidden:false }},
  version:SLICE_SAVE_VERSION,
});
function open(key:string):FarmSave|null {
  const raw=localStorage.getItem(key);
  if (raw===null) return null;
  const value=JSON.parse(raw);
  return value===null?null:reconcileSliceSave(value.state.save);
}
function setup(index:number) {
  const original=newSliceSave(start), seed=findItem(crop), cell=RECLAIM_REGIONS[0]?.[index];
  if (!seed || !cell) throw Error("Thiếu giống hoặc ô khai hoang.");
  const id=plotId(cell.x,cell.y);
  const sow=run({...original,gold:reclaimCost(0)+reclaimCost(1)+seed.buyCostGold},start,
    {type:"RECLAIM",regionIndex:0},{type:"PLANT",tileId:id,itemId:crop});
  if(!sow.results.every(r=>r.ok)) throw Error("Không tạo được ruộng đã gieo thật.");
  const tile=sow.save.tiles.find(t=>t.id===id);
  if(!tile?.matureAt) throw Error("Thiếu giờ chín.");
  const maturation=tile.matureAt;
  const newer=run(sow.save,maturation,{type:"HARVEST",tileId:id},{type:"RECLAIM",regionIndex:1});
  expect(newer.results.map(r=>r.ok)).toEqual([true,true]);
  return {legacy:sow.save,updated:newer.save,id,maturation};
}

it.each([0,5])("keeps independent reclaimed progress after newer common writes (plot %i)",index=>{
  const {legacy,updated,id,maturation}=setup(index);
  const oldBytes=encode(legacy);
  localStorage.setItem(SLICE_SAVE_KEY,oldBytes);
  expect(localStorage.getItem(SLICE_OFFLINE_SAVE_KEY)).toBeNull();

  preserveOfflineSliceSave(localStorage);
  expect(localStorage.getItem(SLICE_OFFLINE_SAVE_KEY)).toBe(oldBytes);
  expect(localStorage.getItem(SLICE_SAVE_KEY)).toBe(oldBytes);

  const newBytes=encode(updated);
  expect(newBytes).not.toBe(oldBytes);
  localStorage.setItem(SLICE_SAVE_KEY,newBytes);
  preserveOfflineSliceSave(localStorage);
  expect(localStorage.getItem(SLICE_OFFLINE_SAVE_KEY)).toBe(oldBytes);
  const old=open(SLICE_OFFLINE_SAVE_KEY), common=open(SLICE_SAVE_KEY);
  if (!old||!common) throw Error("Thiếu một trong hai bản lưu.");
  expect(estateOf(old).reclaimed).toBe(1);
  expect(estateOf(common).reclaimed).toBe(2);
  expect(old.tiles.find(t=>t.id===id)).toMatchObject({itemId:crop,matureAt:maturation,watered:false});
  expect(common.tiles.find(t=>t.id===id)).toMatchObject({itemId:null,matureAt:null,watered:false});
  expect(common.inventory[crop]).toBeGreaterThan(old.inventory[crop]??0);

  // Continue the isolated local branch at a time when its crop still grows.
  const watered=run(old,start+1,{type:"WATER",tileId:id});
  expect(watered.results.map(r=>r.ok)).toEqual([true]);
  expect(watered.ledger).toEqual([]);
  const waterBytes=encode(watered.save);
  localStorage.setItem(SLICE_OFFLINE_SAVE_KEY,waterBytes);
  preserveOfflineSliceSave(localStorage);
  expect(localStorage.getItem(SLICE_SAVE_KEY)).toBe(newBytes);
  expect(localStorage.getItem(SLICE_OFFLINE_SAVE_KEY)).toBe(waterBytes);
  expect(open(SLICE_OFFLINE_SAVE_KEY)?.tiles.find(t=>t.id===id)?.watered).toBe(true);
  expect(open(SLICE_SAVE_KEY)?.tiles.find(t=>t.id===id)?.itemId).toBeNull();
});

it("preserves a deliberately empty offline branch rather than importing a subsequent common farm",()=>{
  preserveOfflineSliceSave(localStorage);
  expect(localStorage.getItem(SLICE_SAVE_KEY)).toBeNull();
  expect(localStorage.getItem(SLICE_OFFLINE_SAVE_KEY)).toBe("null");
  const {updated}=setup(0);
  const later=encode(updated);
  localStorage.setItem(SLICE_SAVE_KEY,later);
  preserveOfflineSliceSave(localStorage);
  expect(localStorage.getItem(SLICE_OFFLINE_SAVE_KEY)).toBe("null");
  expect(open(SLICE_OFFLINE_SAVE_KEY)).toBeNull();
  expect(estateOf(open(SLICE_SAVE_KEY)!).reclaimed).toBe(2);
});
