import {writeFileSync} from "node:fs";
import {expect,it,vi} from "vitest";
import {applyMud,findItem,harvestQty,MUD_ITEM_ID,GOLDEN_YIELD_MULTIPLIER,type FarmSave} from "../src/domain/farm";
import {COUNTER} from "../src/domain/quests";
import {diffVfxEvents} from "../src/domain/vfxEvents";
import {SEASON_EPOCH_MS} from "../src/domain/season";
import {loadServerSave,parseActions,serverApply} from "../src/engine/sliceServer";
import {newSliceSave} from "../src/game/slice/sliceSave";

const at=SEASON_EPOCH_MS+86_400_000,rice="CROP_01",mut=process.env.VAC_LAST_BUCKET_MUTANT;
const clone=(s:FarmSave)=>JSON.parse(JSON.stringify(s)) as FarmSave;
const reopen=(s:FarmSave,t=at)=>loadServerSave(clone(s),t);
function run(s:FarmSave,t:number,...raw:unknown[]){
 const a=parseActions(raw);if(!a)throw new Error("Fixture VAC không hợp lệ.");
 return serverApply(clone(s),a,t,()=>0);
}
const crop=(s:FarmSave,id:string)=>s.tiles.find(t=>t.id===id)!;
const count=(s:FarmSave)=>s.counters?.[COUNTER.APPLY_MUD]??0;
const row=(s:FarmSave,ids:string[])=>({mud:s.inventory[MUD_ITEM_ID]??0,counter:count(s),rice:s.inventory[rice]??0,plots:ids.map(id=>({mud:!!crop(s,id).mudApplied,gold:!!crop(s,id).isGolden,item:crop(s,id).itemId??null}))});

function replay(reverse:boolean){
 const start={...newSliceSave(at),level:3,inventory:{[MUD_ITEM_ID]:1}};
 const ids=start.tiles.filter(t=>t.zoneType==="LAND").slice(0,2).map(t=>t.id);
 expect(ids).toHaveLength(2);
 let wet:FarmSave=start;
 for (const tileId of ids){
  const prepared=run(wet,at,{type:"PLANT",tileId,itemId:rice},{type:"WATER",tileId});
  expect(prepared.results.map(a=>a.ok)).toEqual([true,true]);
  wet=reopen(prepared.save);
  expect(crop(wet,tileId).watered).toBe(true);
 }
 const winner=ids[reverse?1:0], loser=ids[reverse?0:1];
 const draw=vi.fn(()=>0), invoke=(s:FarmSave,id:string)=>applyMud(s,id,at+1,draw);
 const first=invoke(wet,winner);if(!first.ok)throw Error(first.message);
 const after=reopen(first.save,at+1);
 const beforeRetry=draw.mock.calls.length;
 const second=invoke(mut==="stale-bucket"?wet:after,loser);
 const rejectedDraws=draw.mock.calls.length-beforeRetry;
 const end=second.ok?reopen(second.save,at+1):after;
 const fx=(a:FarmSave,b:FarmSave)=>diffVfxEvents(a,b).flatMap(e=>e.kind==="golden" ? [e.tileId] : []);
 const successFx=fx(wet,after),reopenFx=mut==="repeat-fx"?fx(wet,after):fx(after,reopen(after,at+1));
 const expectedCrop=findItem(rice)!;
 const expectedQty=harvestQty(expectedCrop,crop(wet,winner),wet.region)*GOLDEN_YIELD_MULTIPLIER;
 const beforeHarvest=(after.inventory[rice]??0);
 const picked=run(after,at+2,{type:"HARVEST",tileId:winner},{type:"HARVEST",tileId:loser});
 const harvest=reopen(picked.save,at+2);
 return {ids,winner,loser,ready:row(wet,ids),spent:row(end,ids),winnerStatePreserved:JSON.stringify(crop(after,winner))===JSON.stringify(crop(end,winner)),
   loserStatePreserved:JSON.stringify(crop(wet,loser))===JSON.stringify(crop(end,loser)),accepted:[first.ok,second.ok],draws:[beforeRetry,rejectedDraws],
   successFx,reopenFx,noGoldDebit:after.gold===wet.gold,harvest:row(harvest,ids),harvestOk:picked.results.map(r=>r.ok),harvestQty:(harvest.inventory[rice]??0)-beforeHarvest,expectedQty,
   noHarvestGold:picked.ledger.length===0&&harvest.gold===after.gold};
}
it("only the first watered plot spends the last bucket; reload and retry do not duplicate the result",()=>{
 const rows=[replay(false),replay(true)];
 if(process.env.VAC_GATE_JSON)writeFileSync(process.env.VAC_GATE_JSON,JSON.stringify({schema:1,rows},null,2)+"\n");
 for(const r of rows){
  expect(r.ready.mud).toBe(1);expect(r.accepted).toEqual([true,false]);expect(r.draws).toEqual([1,0]);expect(r.spent.mud).toBe(0);
  expect(r.spent.counter).toBe(r.ready.counter+1);expect(r.winnerStatePreserved&&r.loserStatePreserved&&r.noGoldDebit).toBe(true);
  expect(r.spent.plots.filter(t=>t.mud&&t.gold)).toHaveLength(1);
  expect(r.successFx).toEqual([r.winner]);expect(r.reopenFx).toEqual([]);
  expect(r.harvestOk).toEqual([true,false]);expect(r.harvestQty).toBe(r.expectedQty);expect(r.noHarvestGold).toBe(true);
 }
 expect(rows[0].winner).toBe(rows[1].loser);
});
