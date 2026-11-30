import { writeFileSync } from 'node:fs';
import { expect,it } from 'vitest';
import { SLICE_KITCHEN_ID, sliceUnlockLevel } from '../src/data/sliceContent';
import { craftDurationMs, STARTER_RECIPE_ID } from '../src/domain/cooking';
import { OBSTACLES } from '../src/domain/estate';
import { findItem, type FarmSave } from '../src/domain/farm';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { STAMINA_REGEN_MS } from '../src/domain/stamina';
import { applyActions, type Action } from '../src/engine/applyActions';
import { newSliceSave, reconcileSliceSave } from '../src/game/slice/sliceSave';

const start=SEASON_EPOCH_MS+86_400_000;
const meal=STARTER_RECIPE_ID;
const cases=[['NORTH','one-before'],['CENTRAL','full-on-tick'],['CENTRAL','partial-before']] as const;
const eat:Action={type:'EAT',productId:meal};
function reopen(s:FarmSave){
 const r=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!r)throw Error('Không mở được phần cơm mẫu.');
 return r;
}
function scenario([region,path]:typeof cases[number]){
 const recipe=findItem(meal);
 if(!recipe)throw Error('Không thấy Cơm Trắng.');
 const farm={...newSliceSave(start),region,level:sliceUnlockLevel(recipe)};
 const plots=farm.tiles.filter(t=>t.zoneType==='LAND').slice(0,2);
 const timber=OBSTACLES.find(o=>o.kind==='TREE'), stone=OBSTACLES.find(o=>o.kind==='ROCK');
 if(plots.length!==2||!timber||!stone)throw Error('Thiếu nền mẫu.');
 let state=reopen(farm);
 const act=(at:number, actions:Action[])=>{
  const r=applyActions(state,actions,{now:at,gameStage:1,slice:true,season:'XUAN',rng:()=>0.5});
  state=reopen(r.save);return r;
 };
 const prep=act(start,[{type:'CLEAR',obstacleId:timber.id},{type:'CLEAR',obstacleId:stone.id},
  {type:'REPAIR',structureId:'KITCHEN'},...plots.map(({id}):Action=>({type:'PLANT',tileId:id,itemId:'CROP_01'}))]);
 expect(prep.results.every(r=>r.ok)).toBe(true);
 const ripe=Math.max(...state.tiles.filter(t=>plots.some(x=>x.id===t.id)).map(t=>t.matureAt??0));
 expect(act(ripe,plots.map(({id}):Action=>({type:'HARVEST',tileId:id}))).results.every(r=>r.ok)).toBe(true);
 expect(act(ripe,[{type:'COOK',productId:meal}]).results[0]?.ok).toBe(true);
 const ready=ripe+craftDurationMs(recipe, region);
 expect(state.machines?.[SLICE_KITCHEN_ID]?.readyAt).toBe(ready);
 expect(act(ready,[{type:'COLLECT_DISH'}]).results[0]?.ok).toBe(true);
 expect(state.inventory[meal]).toBe(1);
 const max=state.maxStamina;
 const headroom=path==='partial-before'?recipe.staminaDelta+3:1;
 state=reopen({...state,stamina:max-headroom,staminaUpdatedAt:ready});
 const attempt=ready+STAMINA_REGEN_MS-(path==='full-on-tick'?0:1);
 const row=(key:string,at:number,a?:Action)=>{
  const before=state.stamina, beforeMeal=state.inventory[meal]??0;
  const out=a?act(at,[a]):null;
  if(!a)state=reopen(state);
  return {key,action:a?.type??'RESTORE',ok:out?.results[0]?.ok??null,
   before, hp:state.stamina, max, beforeMeal, meal:state.inventory[meal]??0,
   delta:out?.ledger.find(l=>l.reason==='EAT'&&l.currency==='STAMINA'&&l.ref===meal)?.delta??0};
 };
 const loaded=row('ready',ready), attempted=row('eat',attempt,eat);
 const restored=row('restore',attempt), duplicate=row('retry',attempt+1,eat), saved=row('done',attempt+1);
 const expected=path==='full-on-tick'?0:Math.min(headroom,recipe.staminaDelta);
 expect(attempted.delta).toBe(expected);
 expect(attempted.ok).toBe(expected>0);
 expect(attempted.meal).toBe(expected>0?0:1);
 if(path==='full-on-tick')expect([attempted.before,attempted.hp,attempted.delta]).toEqual([max-1,max,0]);
 expect(restored.delta).toBe(0);
 expect(restored.meal).toBe(attempted.meal);
 expect(duplicate.ok).toBe(false);
 expect(duplicate.delta).toBe(0);
 expect(saved.meal).toBe(attempted.meal);
 return {region,path,rows:[loaded,attempted,restored,duplicate,saved]};
}
it.each(cases.map(x=>[x] as const))('uses only the genuine EAT ledger for %j',(c)=>{
 expect(scenario(c).rows).toHaveLength(5);
});
it('exports real refusal, cap clamp, and partial gain',()=>{
 const data=cases.map(scenario);
 expect(data.map(x=>x.rows[1].delta)).toEqual([1,0,findItem(meal)?.staminaDelta]);
 if(process.env.VAC_EAT_CUE_JSON)writeFileSync(process.env.VAC_EAT_CUE_JSON,JSON.stringify(data,null,2)+'\n');
});
