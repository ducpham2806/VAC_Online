import { writeFileSync } from 'node:fs';
import { expect,it } from 'vitest';
import { NPCS, type NpcId } from '../src/data/npcs';
import { findItem, type FarmSave } from '../src/domain/farm';
import { GIFT_POINTS, HEART_EVENT_AT, HEART_POINTS, TALK_POINTS, npcOf, vnDay } from '../src/domain/npc';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { applyActions, type Action } from '../src/engine/applyActions';
import { newSliceSave, reconcileSliceSave } from '../src/game/slice/sliceSave';

const DAY=86_400_000;
const testDay=SEASON_EPOCH_MS+4*DAY;
const combos=[
 ['BAC_BAY','CROP_01','CROP_02','gift-first'],
 ['BAC_BAY','CROP_01','CROP_02','talk-first'],
 ['CO_HUONG','CROP_02','CROP_01','gift-first'],
 ['CO_HUONG','CROP_02','CROP_01','talk-first'],
] as const;
function assertReopen(old:FarmSave) {
 const reopened=reconcileSliceSave(JSON.parse(JSON.stringify(old)));
 if(!reopened)throw Error('Không mở được bản lưu mẫu 130 điểm.');
 return reopened;
}
function route([npc,liked,neutral,order]:typeof combos[number]) {
 const def=NPCS[npc];
 const crop=findItem(liked), otherCrop=findItem(neutral);
 if(!crop||!otherCrop)throw Error('Thiếu giống thật.');
 expect(def.likes).toContain(liked);
 expect([...def.likes,...def.dislikes]).not.toContain(neutral);
 const sowAt=testDay-3*DAY;
 const initial=newSliceSave(sowAt);
 let farm=assertReopen({...initial,level:Math.max(crop.unlockLevel,otherCrop.unlockLevel),inventory:{}});
 const plots=farm.tiles.filter(x=>x.zoneType==='LAND').slice(0,2);
 if(plots.length!==2)throw Error('Thiếu ô ruộng.');
 const talk:Action={type:'TALK',npcId:npc};
 const likedGift:Action={type:'GIFT',npcId:npc,itemId:liked};
 const neutralGift:Action={type:'GIFT',npcId:npc,itemId:neutral};
 const otherNpc:NpcId=npc==='BAC_BAY'?'CO_HUONG':'BAC_BAY';
 const run=(now:number,a:Action)=>{
  const r=applyActions(farm,[a],{now,gameStage:1,slice:false,season:'XUAN',rng:()=>0.5});
  farm=assertReopen(r.save);
  expect(r.results[0]?.ok).toBe(true);
  if(a.type==='GIFT'||a.type==='TALK')expect(r.ledger).toEqual([]);
  return r.results[0];
 };
 for(const [i,id] of [liked,neutral].entries())run(sowAt,{type:'PLANT',tileId:plots[i].id,itemId:id});
 for(const p of plots)run(testDay-2*DAY,{type:'HARVEST',tileId:p.id});
 expect(farm.inventory[liked]).toBeGreaterThanOrEqual(2);
 expect(farm.inventory[neutral]).toBeGreaterThanOrEqual(1);
 run(testDay-2*DAY,talk);
 run(testDay-2*DAY,likedGift);
 run(testDay-DAY,neutralGift);
 expect(npcOf(farm,npc).points).toEqual(TALK_POINTS+GIFT_POINTS.LIKED+GIFT_POINTS.NEUTRAL);
 expect(npcOf(farm,npc).points).toBe(130);
 expect(npcOf(farm,npc).seenEvents).toEqual([]);
 const untouched=npcOf(farm,otherNpc);
 const startStock=farm.inventory[liked];
 const row=(label:string,at:number,a?:Action)=>{
  const before=npcOf(farm,npc);
  const res=a?run(at,a):null;
  if(!a)farm=assertReopen(farm);
  const st=npcOf(farm,npc);
  const opened=!before.seenEvents.includes(HEART_EVENT_AT)&&st.seenEvents.includes(HEART_EVENT_AT);
  expect(res?.message.includes(def.event2)??false).toBe(opened);
  expect(npcOf(farm,otherNpc)).toEqual(untouched);
  return {label,npc,action:a?.type??'REOPEN',ok:res?.ok??null,day:vnDay(at),points:st.points,
     talkUsed:st.talkDay===vnDay(at), crossed:st.points>=HEART_EVENT_AT*HEART_POINTS,
     seen:st.seenEvents.includes(HEART_EVENT_AT), opened, story:opened?def.event2:null,
     stock:farm.inventory[liked]??0};
 };
 const giftFirst=order==='gift-first';
 const state=[
   row('start',testDay),row('first',testDay,giftFirst?likedGift:talk),row('second',testDay+1,giftFirst?talk:likedGift),
   row('reload',testDay+1),row('repeat',testDay+2,talk),
   row('next_before',testDay+DAY),row('next_talk',testDay+DAY,talk),row('final',testDay+DAY),
 ];
 expect(state.map(x=>x.points)).toEqual(giftFirst?[130,210,230,230,230,230,250,250]:[130,150,230,230,230,230,250,250]);
 expect(state.map(x=>x.opened)).toEqual([false,false,giftFirst,false,false,false,!giftFirst,false]);
 expect(state.map(x=>x.seen)).toEqual([false,false,giftFirst,giftFirst,giftFirst,giftFirst,true,true]);
 expect(state[1].talkUsed).toBe(!giftFirst);
 expect(state[4].stock).toBe(startStock-1);
 expect(state[6].day).toBe(state[4].day+1);
 expect(npcOf(farm,npc).seenEvents).toEqual([2]);
 return {npc,order,state};
}
it.each(combos.map(c=>[c] as const))('honors first daily TALK with two arrival orders for %j',c=>{
 expect(route(c).state.filter(x=>x.opened)).toHaveLength(1);
});
it('exports four real receipt sequences without changing NPC logic',()=>{
 const data=combos.map(route);
 expect(data.map(x=>x.state.length)).toEqual([8,8,8,8]);
 if(process.env.VAC_NPC_STORY_JSON)writeFileSync(process.env.VAC_NPC_STORY_JSON,JSON.stringify(data,null,2)+'\n');
});
