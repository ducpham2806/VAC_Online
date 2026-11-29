import { writeFileSync } from "node:fs";
import { expect,it } from "vitest";
import { ANIMAL_SLOTS } from "../src/data/sliceContent";
import { plotId } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, harvestQty, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions,type Action } from "../src/engine/applyActions";
import { newSliceSave,reconcileSliceSave } from "../src/game/slice/sliceSave";
const start=SEASON_EPOCH_MS+86400000;
function load(s:FarmSave) {
 const r=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!r)throw Error("Bản lưu không đọc lại.");
 return r;
}
function scenario(reverse:boolean) {
 const fish=findItem("AQUA_01");
 if(!fish)throw Error("Thiếu Cá Rô.");
 const slots=ANIMAL_SLOTS.filter(p=>p.kind==="FISH");
 const ids=[slots[0],slots[2]].map(p=>plotId(p.x,p.y));
 if(reverse)ids.reverse();
 const time=(s:FarmSave,n:number)=>start+growMs(fish,s.region)*n;
 const act=(s:FarmSave,at:number,...actions:Action[])=>applyActions(s,actions,{now:at,gameStage:1,slice:false,season:"XUAN",rng:()=>0});
 const prepared=act({...newSliceSave(start),level:3},start,...ids.map((tileId)=>({type:"PLANT",tileId,itemId:fish.id} as const)));
 expect(prepared.results.map(r=>r.ok)).toEqual([true,true]);
 let save=load(prepared.save);
 const initial=save, cycles=harvestCycles(fish);
 expect(cycles).toBeGreaterThan(1);
 const events=[{slot:0,at:time(save,1)-1,expectOk:false},{slot:0,at:time(save,1),expectOk:true},
  {slot:0,at:time(save,1),expectOk:false},{slot:1,at:time(save,1),expectOk:true},
  ...Array.from({length:cycles-1},(_,i)=>({slot:0,at:time(save,i+2),expectOk:true})),
  {slot:0,at:time(save,cycles),expectOk:false}];
 const receipts=events.map((e,i)=>{
  const tileId=ids[e.slot], before=save;
  const oldTile=before.tiles.find(t=>t.id===tileId)!;
  const result=act(before,e.at,{type:"HARVEST",tileId});
  expect(result.results[0].ok).toBe(e.expectOk);
  expect(result.ledger).toEqual([]);
  save=load(result.save);
  const actual=(save.inventory[fish.id]??0)-(before.inventory[fish.id]??0);
  expect(actual).toBe(e.expectOk?harvestQty(fish,oldTile,before.region):0);
  expect(save.tiles.filter(t=>t.id!==tileId)).toEqual(before.tiles.filter(t=>t.id!==tileId));
  const occupied=save.tiles.find(t=>t.id===tileId)?.itemId===fish.id;
  return {serial:i+1, tileId, ok:result.results[0].ok, kind:"FISH_HARVEST", qty:actual, occupied};
 });
 expect(receipts.some(r=>r.ok&&r.occupied)).toBe(true);
 expect(receipts.filter(r=>r.ok&&!r.occupied).map(r=>r.tileId)).toEqual([ids[0]]);
 return {ids, initial:ids.map(id=>initial.tiles.find(t=>t.id===id)?.itemId===fish.id),receipts,
  loaded:ids.map(id=>save.tiles.find(t=>t.id===id)?.itemId===fish.id)};
}
it.each([false,true])("records only real first and final fish harvests (reverse %s)",reverse=>{
 const x=scenario(reverse);
 expect(x.loaded).toEqual([false,true]);
});
it("exports two read-only fixture sequences",()=>{
 const rows=[scenario(false),scenario(true)];
 if(process.env.VAC_FISH_SPLASH_JSON)writeFileSync(process.env.VAC_FISH_SPLASH_JSON,JSON.stringify(rows,null,2)+"\n");
 expect(rows[0].ids).toEqual([...rows[1].ids].reverse());
});
