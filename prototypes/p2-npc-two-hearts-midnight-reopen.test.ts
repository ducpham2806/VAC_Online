import { expect,it,vi } from "vitest";
import { NPCS,type NpcId } from "../src/data/npcs";
import { findItem,harvestQty,type FarmSave } from "../src/domain/farm";
import { emptyNpc,greeting,GIFT_POINTS,HEART_EVENT_AT,HEART_POINTS,heartsOf,npcOf,TALK_POINTS,vnDay } from "../src/domain/npc";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions,type Action } from "../src/engine/applyActions";
import { newSliceSave,reconcileSliceSave } from "../src/game/slice/sliceSave";

const day=86_400_000;
const midnight=SEASON_EPOCH_MS+3*day;
const sowAt=midnight-day+1_000;
const before=midnight-1;

function reopen(s:FarmSave):FarmSave {
  const save=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if (!save) throw Error("Không mở lại được nhật ký hàng xóm.");
  return save;
}

it.each([
  ["BAC_BAY","CROP_01","gift-first"],
  ["BAC_BAY","CROP_01","talk-first"],
  ["CO_HUONG","CROP_02","gift-first"],
  ["CO_HUONG","CROP_02","talk-first"],
] as const)("opens %s's two-heart scene only once across Vietnamese midnight (%s, %s)",(id:NpcId,cropId,priority)=>{
  const def=NPCS[id], other:NpcId=id==="BAC_BAY"?"CO_HUONG":"BAC_BAY";
  const crop=findItem(cropId);
  const farm=newSliceSave(sowAt);
  const plots=farm.tiles.filter(t=>t.zoneType==="LAND").slice(0,2);
  if (!crop || plots.length!==2) throw Error("Thiếu giống hoặc ruộng mẫu.");
  expect(def.likes).toContain(cropId);
  const rng=vi.fn(()=>.5);
  const apply=(s:FarmSave,now:number,...actions:Action[])=>applyActions(s,actions,{
    now,gameStage:1,slice:false,season:"XUAN",rng,
  });
  const sow=apply({...farm,level:crop.unlockLevel},sowAt,
    ...plots.map(({id:tileId}):Action=>({type:"PLANT",tileId,itemId:cropId})));
  expect(sow.results.map(r=>r.ok)).toEqual([true,true]);
  const planted=reopen(sow.save);
  const target=planted.tiles.filter(t=>plots.some(p=>p.id===t.id));
  expect(target.every(t=>t.matureAt!==null && t.matureAt<before)).toBe(true);
  const grown=target.reduce((n,t)=>n+harvestQty(crop,t,planted.region),0);
  expect(grown).toBeGreaterThan(2);
  const harvested=apply(planted,before,...plots.map(({id:tileId}):Action=>({type:"HARVEST",tileId})));
  expect(harvested.results.map(r=>r.ok)).toEqual([true,true]);
  expect(harvested.ledger).toEqual([]);
  const stocked=reopen(harvested.save);
  expect(stocked.inventory[cropId]).toBe(grown);
  expect(npcOf(stocked,id)).toEqual(emptyNpc());

  const talk:Action={type:"TALK",npcId:id}, gift:Action={type:"GIFT",npcId:id,itemId:cropId};
  const first=apply(stocked,before,...(priority==="gift-first"?[gift,talk]:[talk,gift]),gift,talk);
  expect(first.results.map(r=>r.ok)).toEqual([true,true,false,true]);
  expect(first.results[2]?.message).toMatch(/Hôm nay đã tặng/);
  expect(first.results.every(r=>!r.message.includes(def.event2))).toBe(true);
  const one=reopen(first.save), low=TALK_POINTS+GIFT_POINTS.LIKED;
  expect(heartsOf(low)).toBe(1);
  expect(npcOf(one,id)).toEqual({...emptyNpc(),points:low,talkDay:vnDay(before),giftDay:vnDay(before),knownLikes:[cropId]});
  expect(one.inventory[cropId]).toBe(grown-1);
  expect(npcOf(one,other)).toEqual(emptyNpc());
  expect(Math.floor(before/day)).toBe(Math.floor(midnight/day)); // UTC day has not changed.
  expect(vnDay(midnight)).toBe(vnDay(before)+1);

  const reopenedGift=apply(one,midnight,gift);
  expect(reopenedGift.results[0]?.ok).toBe(true);
  expect(reopenedGift.results[0]?.message).not.toContain(def.event2);
  const justUnder=reopen(reopenedGift.save);
  expect(heartsOf(npcOf(justUnder,id).points)).toBe(1);
  expect(npcOf(justUnder,id).seenEvents).toEqual([]);
  const unlock=apply(justUnder,midnight,talk,talk,gift);
  expect(unlock.results.map(r=>r.ok)).toEqual([true,true,false]);
  expect(unlock.results[0]?.message).toContain(def.event2);
  expect(unlock.results[1]?.message).toContain(greeting(id,HEART_EVENT_AT));
  expect(unlock.results[1]?.message).not.toContain(def.event2);
  expect(unlock.results[2]?.message).toMatch(/Hôm nay đã tặng/);
  const unlocked=reopen(unlock.save);
  expect(npcOf(unlocked,id)).toEqual({
    ...emptyNpc(),points:HEART_EVENT_AT*HEART_POINTS,talkDay:vnDay(midnight),giftDay:vnDay(midnight),
    seenEvents:[HEART_EVENT_AT],knownLikes:[cropId],
  });
  expect(unlocked.inventory[cropId]).toBe(grown-2);

  const d3=apply(unlocked,midnight+day,talk,talk);
  expect(d3.results.map(r=>r.ok)).toEqual([true,true]);
  expect(d3.results.every(r=>!r.message.includes(def.event2))).toBe(true);
  const sealed=reopen(d3.save);
  expect(npcOf(sealed,id)).toMatchObject({points:HEART_EVENT_AT*HEART_POINTS+TALK_POINTS,seenEvents:[HEART_EVENT_AT]});
  expect(npcOf(sealed,other)).toEqual(emptyNpc());
  expect(sealed.inventory[cropId]).toBe(grown-2);
  for (const output of [first,reopenedGift,unlock,d3]) {
    expect(output.ledger).toEqual([]);
    expect([output.save.gold,output.save.gems,output.save.level,output.save.xp])
      .toEqual([stocked.gold,stocked.gems,stocked.level,stocked.xp]);
  }
  expect(rng).not.toHaveBeenCalled();
});
