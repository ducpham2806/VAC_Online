import { writeFileSync } from 'node:fs';
import { expect,it } from 'vitest';
import { boardOf, ORDER_SKIP_COOLDOWN_MS } from '../src/domain/orders';
import type { FarmSave } from '../src/domain/farm';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { applyActions, type Action } from '../src/engine/applyActions';
import { newSliceSave, reconcileSliceSave } from '../src/game/slice/sliceSave';

const now=SEASON_EPOCH_MS+2*86_400_000;
const stagger=73_000;
const one=now+ORDER_SKIP_COOLDOWN_MS;
const two=one+stagger;
const cases=[[0,2],[2,0]] as const;
const refresh:Action={type:'REFRESH_ORDERS'};
const skip=(slot:number):Action=>({type:'SKIP_ORDER',slot});
function reopen(s:FarmSave) {
 const r=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!r)throw Error('Không mở được hai đồng hồ HTX.');
 return r;
}
function route([first,second]:typeof cases[number]){
 let save=reopen(newSliceSave(now));
 const act=(at:number,action:Action)=>{
  const out=applyActions(save,[action],{now:at,season:'XUAN',gameStage:1,slice:false,rng:()=>0});
  save=reopen(out.save);
  expect(out.ledger).toEqual([]);
  return out.results[0]?.ok??null;
 };
 expect(act(now,refresh)).toBe(true);
 const initial=boardOf(save);
 const slots=initial.slots.map(o=>o?.id??null);
 expect(slots).toEqual([1,2,3]);
 const points={gold:save.gold,xp:save.xp,inventory:save.inventory};
 const step=(label:string,at:number,a?:Action)=>{
  const ok=a?act(at,a):null;
  if(!a)save=reopen(save);
  const board=boardOf(save);
  expect(board.slots[1]).toEqual(initial.slots[1]);
  expect(save).toMatchObject(points);
  return {label,at:at-now,action:a?.type??'CLOCK',ok,
    board:board.slots.map((o,i)=>({id:o?.id??null,item:o?.lines[0].itemId??null,
     due:board.readyAt[i]===0?0:board.readyAt[i]-now}))};
 };
 const rows=[
   step('open',now),step('skip_first',now,skip(first)),step('skip_second',now+stagger,skip(second)),
   step('load_early',one-1),step('try_early',one-1,refresh),step('only_clock_due_1',one),
   step('fill_first',one,refresh),step('wait_second',two-1),
   step('only_clock_due_2',two),step('fill_second',two,refresh),step('load_final',two+1),
 ];
 expect(rows[1].board[first]).toEqual({id:null,item:null,due:600_000});
 expect(rows[2].board[second]).toEqual({id:null,item:null,due:673_000});
 expect(rows[3].board).toEqual(rows[4].board);
 expect(rows[4].ok).toBe(false);
 expect(rows[5].board).toEqual(rows[4].board);
 expect(rows[6].ok).toBe(true);
 expect(rows[6].board[first]).toMatchObject({id:4,due:0});
 expect(rows[6].board[second]).toMatchObject({id:null,due:673_000});
 expect(rows[8].board).toEqual(rows[7].board);
 expect(rows[9].ok).toBe(true);
 expect(rows[9].board[second]).toMatchObject({id:5,due:0});
 expect(rows[10].board).toEqual(rows[9].board);
 return {first,second,rows};
}
it.each(cases.map(x=>[x] as const))('resumes the right slots and refills only on a fresh dispatcher action: %j',(x)=>{
 expect(route(x).rows.filter(x=>x.action==='REFRESH_ORDERS'&&x.ok)).toHaveLength(2);
});
it('exports both saved board sequences at exact clock boundaries',()=>{
 const data=cases.map(route);
 expect(data.map(x=>x.rows.length)).toEqual([11,11]);
 if(process.env.VAC_HTX_CLOCK_JSON)writeFileSync(process.env.VAC_HTX_CLOCK_JSON,JSON.stringify(data,null,2)+'\n');
});
