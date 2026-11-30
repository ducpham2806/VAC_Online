import { writeFileSync } from 'node:fs';
import { expect,it } from 'vitest';
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from '../src/data/sliceContent';
import { plotId, REPAIRS } from '../src/domain/estate';
import { findItem,growMs,harvestCycles,isMature,type FarmSave } from '../src/domain/farm';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { parseActions,serverApply } from '../src/engine/sliceServer';
import { newSliceSave,reconcileSliceSave } from '../src/game/slice/sliceSave';

const at=SEASON_EPOCH_MS+86_400_000;
const species=SLOT_SPECIES.HEN;
const slots=ANIMAL_SLOTS.filter(a=>a.kind==='HEN').slice(0,2);
const cases=[0,1] as const;
function reopen(s:FarmSave){
 const opened=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!opened)throw Error('Không mở được chuồng mẫu.');
 return opened;
}
function route(pick:typeof cases[number]){
 const hen=findItem(species);
 if(!hen||slots.length!==2)throw Error('Thiếu Gà Ri và hai ô chuồng.');
 const ids=slots.map(p=>plotId(p.x,p.y)), target=ids[pick], beside=ids[1-pick];
 const start=newSliceSave(at);
 let save=reopen({...start,level:sliceUnlockLevel(hen),
  gold:REPAIRS.COOP.gold+2*hen.buyCostGold,inventory:{...start.inventory,...REPAIRS.COOP.mats}});
 const send=(now:number,...intents:unknown[])=>{
  const a=parseActions(JSON.parse(JSON.stringify(intents)));
  if(!a)throw Error('Không đọc được thao tác mẫu.');
  const out=serverApply(save,a,now,()=>0.5);
  save=reopen(out.save);
  return out;
 };
 expect(send(at,{type:'REPAIR',structureId:'COOP'}).results[0]?.ok).toBe(true);
 expect(send(at,...ids.map(id=>({type:'PLANT',tileId:id,itemId:species}))).results.every(x=>x.ok)).toBe(true);
 const owned=save.tiles.find(t=>t.id===beside);
 expect(owned?.itemId).toBe(species);
 const period=growMs(hen,save.region), cycles=harvestCycles(hen);
 expect(cycles).toBeGreaterThan(1);
 const snap=(key:string,now:number,harvest=false)=>{
  const before=save.inventory[species]??0;
  const out=harvest?send(now,{type:'HARVEST',tileId:target}):null;
  if(!out)save=reopen(save);
  else expect(out.ledger).toEqual([]);
  expect(save.tiles.find(t=>t.id===beside)).toEqual(owned);
  const board=ids.map(id=>{
   const t=save.tiles.find(x=>x.id===id);
   return {id,stocked:t?.itemId===species,mature:t?isMature(t,now):false,cycles:t?.harvestsLeft??0};
  });
  const after=save.inventory[species]??0;
  return {key,at:now-at,action:harvest?'HARVEST':'SNAPSHOT',ok:out?.results[0]?.ok??null,
    receiptTarget:harvest?target:null,pick,board,before,after,qty:after-before};
 };
 const opening=snap('opening',at+period-1);
 const tooEarly=snap('early',at+period-1,true);
 const ready=snap('first_ready',at+period);
 const first=snap('first',at+period,true);
 const loaded=snap('first_reload',at+period);
 const retry=snap('first_retry',at+period,true);
 for(let i=2;i<cycles;i++){
  const extra=snap('hidden_middle',at+i*period,true);
  expect(extra.ok).toBe(true);
 }
 const lastReady=snap('last_ready',at+cycles*period);
 const last=snap('last',at+cycles*period,true);
 const loadedLast=snap('last_reload',at+cycles*period);
 const after=snap('last_retry',at+cycles*period,true);
 expect([tooEarly,first,retry,last,after].map(r=>r.ok)).toEqual([false,true,false,true,false]);
 expect([first.qty,last.qty]).toEqual([1,1]);
 expect(first.board[pick]).toMatchObject({stocked:true,cycles:cycles-1,mature:false});
 expect(lastReady.board[pick]).toMatchObject({stocked:true,cycles:1,mature:true});
 expect(last.board[pick]).toMatchObject({stocked:false,cycles:0,mature:false});
 expect(loadedLast).toMatchObject({qty:0,after:last.after,board:last.board});
 expect(ready.board[1-pick]).toMatchObject({stocked:true,mature:true});
 return {pick,rows:[opening,tooEarly,ready,first,loaded,retry,lastReady,last,loadedLast,after]};
}
it.each(cases)('exports the exact first and last egg receipt only for target %j', i=>{
 expect(route(i).rows.filter(r=>r.qty>0)).toHaveLength(2);
});
it('carries the unchanged other hen for both target lanes',()=>{
 const data=cases.map(route);
 expect(data.map(x=>x.rows.length)).toEqual([10,10]);
 if(process.env.VAC_EGG_PICKUP_JSON)writeFileSync(process.env.VAC_EGG_PICKUP_JSON,JSON.stringify(data,null,2)+'\n');
});
