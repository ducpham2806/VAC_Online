import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { findItem, growMs, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { SEASON_EPOCH_MS, seasonAt } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";
const now = SEASON_EPOCH_MS + 86_400_000;
const rice = "CROP_01", fish=SLOT_SPECIES.FISH;
const clone = <T>(x:T):T => JSON.parse(JSON.stringify(x));
function run(state: FarmSave, at: number, intents: unknown[], rng=()=>0) {
  const actions = parseActions(clone(intents));
  if (!actions) throw Error("Không đọc được lô JSON.");
  return serverApply(clone(state),actions,at,rng);
}
const fixtures: unknown[] = [];

it.each([0,2])("order row %i consumes shared rice; sibling resumes only after a real harvest", first => {
  const second = first===0 ? 2 : 0, stable=1;
  const farm=newSliceSave(now), crop=findItem(rice), aqua=findItem(fish), plot=farm.tiles.find(t=>t.zoneType==="LAND");
  if (!crop || !plot || !aqua) throw Error("Thiếu ruộng hoặc giống.");
  const base={...farm,level:Math.max(sliceUnlockLevel(aqua),sliceUnlockLevel(crop)),inventory:{}};
  const sow=run(base,now,[{type:"CHOOSE_PATH",path:"EMP"},{type:"PLANT",itemId:rice,tileId:plot.id}]);
  expect(sow.results.map(r=>r.ok)).toEqual([true,true]);
  const choose=(left:string[],id:string)=>{
    const k=left.indexOf(id); expect(k).toBeGreaterThanOrEqual(0);
    const roll=(k+.5)/left.length;
    left.splice(k,1);
    return roll;
  };
  const pool=[...orderPool(sow.save,seasonAt(now).season)];
  expect(pool.length).toBeGreaterThanOrEqual(3);
  const single=()=>[0,choose([...pool],rice),0];
  const left=[...pool];
  const rng=[...single(),...single(),.5,choose(left,rice),0,choose(left,fish),0];
  const issued=run(sow.save,now,[{type:"REFRESH_ORDERS"}],()=>rng.shift()??0);
  const board=boardOf(issued.save);
  expect(board.slots.map(x=>x?.lines.length)).toEqual([1,1,2]);
  const selected=(slot:number)=>board.slots[slot]!;
  expect(selected(2).lines.map(x=>x.itemId)).toEqual([rice,fish]);
  const riceNeed=(slot:number)=>selected(slot).lines[0].qty;
  const start=clone({...issued.save,inventory:{[rice]:riceNeed(first)+riceNeed(second)-1,[fish]:selected(2).lines[1].qty}});
  function deliver(slot:number){return {type:"DELIVER_ORDER",slot};}
  const d1=run(start,now+1,[deliver(first)]);
  expect(d1.results[0]?.ok).toBe(true);
  expect(d1.ledger).toHaveLength(1);
  expect(d1.save.inventory[rice]).toBe(riceNeed(second)-1);
  const after=clone(d1.save);
  expect(boardOf(after).slots[second]).toEqual(selected(second));
  expect(boardOf(after).slots[stable]).toEqual(selected(stable));
  expect(boardOf(after).slots[first]?.id).not.toBe(selected(first).id);
  const reject=run(after,now+2,[deliver(second)]);
  expect(reject.results[0]?.ok).toBe(false);
  expect(reject.ledger).toEqual([]);
  expect(reject.save.inventory).toEqual(after.inventory);
  const at=now+growMs(crop,start.region);
  const harv=run(after,at,[{type:"HARVEST",tileId:plot.id}]);
  expect(harv.results[0]?.ok).toBe(true);
  expect(harv.save.inventory[rice]).toBeGreaterThanOrEqual(riceNeed(second));
  const end=run(harv.save,at+1,[deliver(second)]);
  expect(end.results[0]?.ok).toBe(true);
  expect(end.ledger).toHaveLength(1);
  expect(boardOf(end.save).slots[stable]).toEqual(selected(stable));
  const reply=(state:FarmSave,serverNow:number,results:unknown[]=[])=>({state,serverNow,results,clockRate:1});
  fixtures.push({first,second,stable,riceNeed:riceNeed(second), originalFirstId:selected(first).id,
    originalSecondId:selected(second).id, stages:[
      {want:[], reply:reply(start,now)},
      {want:[deliver(first)],reply:reply(after,now+1,d1.results)},
      {want:[],reply:reply(harv.save,at)},
      {want:[deliver(second)],reply:reply(end.save,at+1,end.results)},
    ]});
  if (first===2 && process.env.VAC_ART_FIXTURE) writeFileSync(process.env.VAC_ART_FIXTURE,JSON.stringify(fixtures,null,2)+"\n");
});
