import { expect, it, vi } from "vitest";
import { applyMud, findItem, GOLDEN_CHANCE, GOLDEN_YIELD_MULTIPLIER, growMs,
  harvestQty, MUD_ITEM_ID, type FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86400000, rice="CROP_01", greens="CROP_02";
const run=(s:FarmSave, at:number, ...actions:Action[])=>
  applyActions(s, actions,{now:at,gameStage:1,slice:false,season:"XUAN",rng:()=>0});
function reopen(s:FarmSave):FarmSave {
  const loaded=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if(!loaded) throw Error("Không nạp được ruộng thử.");
  return loaded;
}
it.each([[rice,greens],[greens,rice]] as const)
("does not carry a Golden crop into the next species on the exact reused plot (%s then %s)", (previous,next)=>{
  const seed=newSliceSave(now), plots=seed.tiles.filter(t=>t.zoneType==="LAND");
  const [a,b]=plots;
  const first=findItem(previous), later=findItem(next);
  if (!a || !b || !first || !later) throw Error("Thiếu hai ô hoặc dữ liệu giống.");
  const sow=(id:string,itemId:string):Action=>({type:"PLANT",tileId:id,itemId});
  const water=(id:string):Action=>({type:"WATER",tileId:id});
  const gather=(id:string):Action=>({type:"HARVEST",tileId:id});
  const tile=(s:FarmSave,id=a.id)=>s.tiles.find(t=>t.id===id)!;
  const planted=run({...seed,level:3,inventory:{[MUD_ITEM_ID]:1}},now,
    sow(a.id,previous),sow(b.id,previous),water(a.id));
  expect(planted.results.map(x=>x.ok)).toEqual([true,true,true]);
  const wet=reopen(planted.save), roll=vi.fn(()=>GOLDEN_CHANCE-.000001), at=now+1;
  const fed=applyMud(wet,a.id,at,roll);
  if(!fed.ok) throw Error(fed.message);
  const gold=reopen(fed.save);
  expect(roll).toHaveBeenCalledTimes(1);
  expect(tile(gold)).toMatchObject({itemId:previous,isGolden:true,watered:true,mudApplied:true});
  expect(tile(gold,b.id)).toEqual(tile(wet,b.id));
  expect(gold.inventory[MUD_ITEM_ID]).toBe(0);
  const baseFirst=harvestQty(first,tile(wet),wet.region);

  const clearOnly=run(gold,at,gather(a.id));
  expect(clearOnly.results[0].ok).toBe(true);
  const cleared=reopen(clearOnly.save);
  expect(tile(cleared)).toMatchObject({itemId:null,watered:false,mudApplied:false,isGolden:false});
  expect(tile(cleared,b.id)).toEqual(tile(wet,b.id));

  // Exact atomic action order: first reap the old Golden crop, then sow the new one into the same plot.
  const change=run(gold,at,gather(a.id),sow(a.id,next),gather(a.id));
  expect(change.results.map(x=>x.ok)).toEqual([true,true,false]);
  expect(change.ledger).toEqual([{currency:"GOLD",delta:-later.buyCostGold,balance_after:gold.gold-later.buyCostGold,
    reason:"PLANT",ref:next}]);
  let opened=reopen(change.save);
  const fresh=tile(opened);
  expect(fresh).toMatchObject({id:a.id,itemId:next,watered:false,mudApplied:false,isGolden:false,
    plantedAt:at,matureAt:at+growMs(later,gold.region)});
  expect(tile(opened,b.id)).toEqual(tile(wet,b.id));
  expect(opened.inventory[previous]).toBe(baseFirst*GOLDEN_YIELD_MULTIPLIER);
  expect(opened.inventory[next]??0).toBe(0);
  expect(opened.counters?.[COUNTER.harvest(previous)]).toBe(1);
  const ready=run(opened,at+1,water(a.id),water(a.id));
  expect(ready.results.map(x=>x.ok)).toEqual([true,false]);
  expect(ready.ledger).toEqual([]);
  opened=reopen(ready.save);
  const watered=tile(opened);
  expect(watered).toMatchObject({itemId:next,watered:true,mudApplied:false,isGolden:false});
  const due=watered.matureAt;
  if(!due)throw Error("Thiếu giờ chín sau tưới.");
  const early=run(opened,due-1,gather(a.id));
  expect(early.results[0].ok).toBe(false);
  const result=run(reopen(early.save),due,gather(a.id),gather(a.id));
  expect(result.results.map(x=>x.ok)).toEqual([true,false]);
  expect(result.ledger).toEqual([]);
  const end=reopen(result.save);
  expect(end.inventory[next]).toBe(harvestQty(later,{...watered,isGolden:false},gold.region));
  expect(end.inventory[previous]).toBe(opened.inventory[previous]);
  expect(end.counters?.[COUNTER.harvest(next)]).toBe(1);
  expect(end.counters?.[COUNTER.APPLY_MUD]).toBe(1);
  expect(end.gold).toBe(opened.gold);
  expect(end.gems).toBe(opened.gems);
  expect(tile(end,b.id)).toEqual(tile(wet,b.id));
  expect(tile(end)).toMatchObject({itemId:null,watered:false,mudApplied:false,isGolden:false});
});
