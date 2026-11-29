import { writeFileSync } from 'node:fs';
import { expect,it } from 'vitest';
import { boardOf, orderPool } from '../src/domain/orders';
import { findItem, type FarmSave } from '../src/domain/farm';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { applyActions, type Action } from '../src/engine/applyActions';
import { newSliceSave, reconcileSliceSave } from '../src/game/slice/sliceSave';

const now=SEASON_EPOCH_MS+2*86_400_000;
const cases=[['CROP_01',0],['CROP_02',2]] as const;
function reopen(s:FarmSave):FarmSave{
 const next=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!next)throw Error('Không mở được kho và bảng mẫu.');
 return next;
}
function scenario([id, slot]:typeof cases[number]){
 const item=findItem(id);
 if(!item)throw Error('Thiếu giống mẫu.');
 const initial=newSliceSave(now);
 let farm=reopen({...initial,level:item.unlockLevel,inventory:{}});
 const plots=farm.tiles.filter(x=>x.zoneType==='LAND').slice(0,2);
 if(plots.length!==2)throw Error('Thiếu luống mẫu.');
 const pool=orderPool(farm,'XUAN');
 const selected=pool.indexOf(id);
 expect(selected).toBeGreaterThanOrEqual(0);
 const quote=()=>{const trio=[0,(selected+0.5)/pool.length,0];let i=0;return ()=>trio[i++%3];};
 const act=(at:number,actions:Action[],rng:()=>number=()=>0)=>{
  const result=applyActions(farm,actions,{now:at,gameStage:1,slice:false,season:'XUAN',rng});
  farm=reopen(result.save);
  return result;
 };
 const before=act(now,[{type:'REFRESH_ORDERS'}],quote());
 expect(before.results.map(r=>r.ok)).toEqual([true]);
 const slots=()=>boardOf(farm).slots.map(o=>o?{id:o.id,item:o.lines[0].itemId,qty:o.lines[0].qty}:null);
 const order=boardOf(farm).slots[slot];
 if(!order)throw Error('Thiếu phiếu mẫu.');
 expect(order.lines).toEqual([{itemId:id,qty:3}]);
 const step=(label:string,at:number,a?:Action[])=>{
  const old=boardOf(farm).slots[slot];
  const out=a?act(at,a):null;
  return {label, action:a?.[0].type??'RESTORE', ok:out?.results.every(r=>r.ok)??null, slot,
     from:old?.id??null, to:boardOf(farm).slots[slot]?.id??null, board:slots(), stock:farm.inventory[id]??0,
     gold:out?.ledger.find(l=>l.reason==='DELIVER_ORDER')?.delta??0};
 };
 const dry=step('open',now), deliver:Action={type:'DELIVER_ORDER',slot};
 const denied=step('denied',now+1,[deliver]);
 expect(denied).toMatchObject({ok:false,from:order.id,to:order.id,stock:0,gold:0});
 expect(denied.board).toEqual(dry.board);
 const sow=act(now+2,plots.map(({id:tileId})=>({type:'PLANT',tileId,itemId:id})));
 expect(sow.results.map(r=>r.ok)).toEqual([true,true]);
 const at=Math.max(...farm.tiles.filter(t=>plots.some(p=>p.id===t.id)).map(t=>t.matureAt??0));
 expect(at).toBeGreaterThan(now+2);
 const harvested=step('ready',at,plots.map(({id:tileId})=>({type:'HARVEST',tileId})));
 expect(harvested.ok).toBe(true);
 expect(harvested.stock).toBeGreaterThanOrEqual(order.lines[0].qty);
 const accepted=step('accepted',at+1,[deliver]);
 expect(accepted).toMatchObject({ok:true,from:order.id,to:4,stock:harvested.stock-order.lines[0].qty,gold:order.gold});
 expect(accepted.board.filter((_,i)=>i!==slot)).toEqual(dry.board.filter((_,i)=>i!==slot));
 const after=step('restore',at+2);
 expect(after).toMatchObject({ok:null,from:accepted.to,to:accepted.to,board:accepted.board,stock:accepted.stock,gold:0});
 return {id,slot,states:[dry,denied,harvested,accepted,after]};
}
it.each(cases.map(x=>[x] as const))('preserves original receipt id and fresh replacement: %j',(x)=>{
 expect(scenario(x).states[3].gold).toBeGreaterThan(0);
});
it('exports two real board transitions for detached visual verification',()=>{
 const result=cases.map(scenario);
 expect(result.map(x=>x.states[3].from)).toEqual([1,3]);
 if(process.env.VAC_ORDER_STAMP_JSON)writeFileSync(process.env.VAC_ORDER_STAMP_JSON,JSON.stringify(result,null,2)+'\n');
});
