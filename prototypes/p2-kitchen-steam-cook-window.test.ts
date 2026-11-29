import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { SLICE_KITCHEN_ID, sliceUnlockLevel } from "../src/data/sliceContent";
import { craftDurationMs, STARTER_RECIPE_ID } from "../src/domain/cooking";
import { isRepaired, MAT_DA, MAT_GO, REPAIRS } from "../src/domain/estate";
import { findItem, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now=SEASON_EPOCH_MS+86_400_000;
const paid = { [MAT_DA]: REPAIRS.KITCHEN.mats[MAT_DA], [MAT_GO]: REPAIRS.KITCHEN.mats[MAT_GO] };
function reopen(save:FarmSave){
  const loaded=reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if(!loaded)throw Error("Không đọc được ảnh chụp cục bộ.");
  return loaded;
}
const routes=[["NORTH", STARTER_RECIPE_ID], ["CENTRAL","PROD_03"]] as const;
function scenario([region,id]:typeof routes[number]){
  const item=findItem(id);
  if(!item?.recipe)throw Error("Thiếu công thức của bếp trong bản thử.");
  const recipe=[...item.recipe];
  const recipeItems=recipe.flatMap(x=>Array(x.qty).fill(x.itemId));
  const amounts=Object.fromEntries(recipe.map(x=>[x.itemId,x.qty]));
  const seed=Object.fromEntries(Object.entries(paid).filter((pair):pair is [string,number]=>typeof pair[1]==="number"));
  let save=reopen({...newSliceSave(now),region,level:sliceUnlockLevel(item),
   inventory:{...seed,...(id===STARTER_RECIPE_ID?{}:amounts)}});
  const exec=(at:number,action:Action)=>{
    const r=applyActions(save,[action],{now:at,season:"XUAN",gameStage:1,slice:true,rng:()=>0.5});
    save=reopen(r.save);
    return r.results[0].ok;
  };
  const cook:Action={type:"COOK",productId:id}, collect:Action={type:"COLLECT_DISH"};
  expect(exec(now,{type:"REPAIR",structureId:"KITCHEN"})).toBe(true);
  expect(isRepaired(save,"KITCHEN")).toBe(true);
  const record=(key:string, at:number, action?:Action)=>{
   const accepted=action?exec(at,action):null;
   const m=save.machines?.[SLICE_KITCHEN_ID];
   return {key, action:action?.type??"CLOCK", accepted, at:at-now, id:m?.craftItemId??null,
     readyAt:m?.readyAt==null?null:m.readyAt-now };
  };
  const idle=record("idle",now);
  const denied=record("denied",now,cook);
  expect(denied.accepted).toBe(false);
  expect(denied.id).toBeNull();
  if(id===STARTER_RECIPE_ID){
   // Simulate the inventory on the next visit; the cooking decision remains the real dispatcher.
   save=reopen({...save,inventory:{...save.inventory,...amounts}});
  } else {
   const before=save.inventory;
   expect(exec(now,{type:"DISCOVER",ingredientIds:recipeItems})).toBe(true);
   expect(save.inventory).toEqual(before);
  }
  const started=record("started",now,cook);
  expect(started.accepted).toBe(true);
  const duration=craftDurationMs(item,region);
  expect(started).toMatchObject({id,readyAt:duration});
  expect(recipe.every(r=>save.inventory[r.itemId]===0)).toBe(true);
  const retry=record("retry",now+77,cook);
  expect(retry).toMatchObject({accepted:false,id,readyAt:duration});
  const early=record("early",now+duration-1,collect);
  expect(early).toMatchObject({accepted:false,id,readyAt:duration});
  const exact=record("exact",now+duration);
  expect(exact).toMatchObject({accepted:null,id,readyAt:duration});
  const done=record("done",now+duration,collect);
  const duplicate=record("duplicate",now+duration+1,collect);
  expect([done.accepted,duplicate.accepted,save.inventory[id]]).toEqual([true,false,1]);
  expect(done).toMatchObject({id:null,readyAt:null});
  return {region,id, duration, states:[idle,denied,started,retry,early,exact,done,duplicate]};
}
it.each(routes.map(route=>[route] as const))("exports genuine local Bếp Củi scheduling for %j", r=>{
 expect(scenario(r).states).toHaveLength(8);
});
it("writes the two authoritative timer boundaries for the Godot fixture", ()=>{
 const cases=routes.map(scenario);
 expect(cases.map(r=>r.duration)).toEqual([300_000,1_080_000]);
 if(process.env.VAC_KITCHEN_STEAM_JSON)writeFileSync(process.env.VAC_KITCHEN_STEAM_JSON,JSON.stringify(cases,null,2)+"\n");
});
