import { writeFileSync } from 'node:fs';
import { expect,it,vi } from 'vitest';
import { sliceUnlockLevel } from '../src/data/sliceContent';
import { findItem,type FarmSave } from '../src/domain/farm';
import { SEASON_EPOCH_MS,SEASON_LENGTH_DAYS,seasonAt } from '../src/domain/season';
import { parseActions,serverApply } from '../src/engine/sliceServer';
import { newSliceSave,reconcileSliceSave,sowableSeeds } from '../src/game/slice/sliceSave';

const summer=SEASON_EPOCH_MS+SEASON_LENGTH_DAYS*86_400_000;
const seasonal=['CROP_03','CROP_04'] as const;
const staple='CROP_01';
function reloaded(s:FarmSave){
 const n=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!n)throw Error('Không mở lại được khay giống mẫu.');
 return n;
}
function route(id:typeof seasonal[number]){
 const seed=findItem(id),rice=findItem(staple);
 if(!seed||!rice)throw Error('Thiếu giống chuẩn.');
 const farm=newSliceSave(summer-1);
 const target=farm.tiles.find(t=>t.zoneType==='LAND');
 if(!target)throw Error('Thiếu ô ruộng mẫu.');
 let state=reloaded({...farm,level:sliceUnlockLevel(seed),gold:seed.buyCostGold+rice.buyCostGold});
 const gold=state.gold, original=state.tiles;
 const rng=vi.fn(()=>0.5);
 let selected:string=id;
 const step=(key:string,button:string,at:number,item:string|null=null)=>{
  const season=seasonAt(at).season;
  const available=sowableSeeds(state,season).map(x=>x.id);
  if(button==='pick'){
   expect(available).toContain(staple);
   selected=staple;
  }
  const selectedOk=available.includes(selected);
  const requested=button==='sow'?item:null;
  const oldGold=state.gold;
  const intent=requested?parseActions(JSON.parse(JSON.stringify([{type:'PLANT',tileId:target.id,itemId:requested}]))):null;
  if(requested)expect(intent).toEqual([{type:'PLANT',tileId:target.id,itemId:requested}]);
  const out=intent?serverApply(state,intent,at,rng):null;
  state=reloaded(out?.save??state);
  const plot=state.tiles.find(t=>t.id===target.id);
  return {key,button,season,selected,selectedOk,requested,ok:out?.results[0]?.ok??null,
   outsideDue:out?.results[0]?.message.includes('không gieo được')??false,
   gold:state.gold,spent:oldGold-state.gold,planted:plot?.itemId??null};
 };
 const rows=[
  step('spring','start',summer-1),step('summer','clock',summer),step('denied','sow',summer,id),
  step('reload','clock',summer),step('pick','pick',summer),step('accepted','sow',summer,staple),
  step('final','clock',summer+1),
 ];
 expect(rows.map(r=>r.season)).toEqual(['XUAN','HA','HA','HA','HA','HA','HA']);
 expect(rows.map(r=>r.selected)).toEqual([id,id,id,id,staple,staple,staple]);
 expect(rows.map(r=>r.selectedOk)).toEqual([true,false,false,false,true,true,true]);
 expect(rows.map(r=>r.spent)).toEqual([0,0,0,0,0,rice.buyCostGold,0]);
 expect(rows[2]).toMatchObject({requested:id,ok:false,outsideDue:true,planted:null,gold});
 expect(rows[3]).toMatchObject({planted:null,gold});
 expect(rows[5]).toMatchObject({requested:staple,ok:true,outsideDue:false,planted:staple,gold:gold-rice.buyCostGold});
 expect(rows[6]).toMatchObject({planted:staple,gold:gold-rice.buyCostGold});
 expect(state.tiles.filter(t=>t.id!==target.id)).toEqual(original.filter(t=>t.id!==target.id));
 expect(rng).not.toHaveBeenCalled();
 return {id,name:seed.name,rows};
}
it.each(seasonal)('does not implicitly select rice after stale %s denial on the same tile',(id)=>{
 expect(route(id).rows.filter(x=>x.ok===true)).toHaveLength(1);
});
it('exports the authentic season/order/receipt boundaries',()=>{
 const data=seasonal.map(route);
 expect(data.map(x=>x.rows.length)).toEqual([7,7]);
 if(process.env.VAC_STALE_SEED_JSON)writeFileSync(process.env.VAC_STALE_SEED_JSON,JSON.stringify(data,null,2)+'\n');
});
