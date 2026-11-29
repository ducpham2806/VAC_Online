import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { NPCS, type NpcId } from '../src/data/npcs';
import { findItem, type FarmSave } from '../src/domain/farm';
import { npcOf, GIFT_POINTS, vnDay } from '../src/domain/npc';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { applyActions, type Action } from '../src/engine/applyActions';
import { newSliceSave, reconcileSliceSave } from '../src/game/slice/sliceSave';

const midnight = SEASON_EPOCH_MS + 4 * 86_400_000;
const sowAt = midnight - 62_000_000;
const cases = [['BAC_BAY', 'CROP_01'], ['CO_HUONG','CROP_02']] as const;
function load(s: FarmSave): FarmSave {
  const r = reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if (!r) throw Error('Không mở được ảnh kho và quà.');
  return r;
}

function run([npc, item]:typeof cases[number]) {
  const crop = findItem(item);
  if (!crop || !NPCS[npc].likes.includes(item)) throw Error('Quà mẫu không còn đúng dữ liệu.');
  const seed = newSliceSave(sowAt);
  const plot = seed.tiles.find(x=>x.zoneType==='LAND');
  if (!plot) throw Error('Không có ruộng.');
  let state: FarmSave = load({...seed,level:crop.unlockLevel});
  const action = (now:number,a:Action) => {
    const out = applyActions(state,[a],{now,season:'XUAN',gameStage:1,slice:false,rng:()=>0.5});
    if (a.type==='GIFT') expect(out.ledger).toEqual([]);
    state = load(out.save);
    return out.results[0]?.ok;
  };
  const gift:Action = {type:'GIFT',npcId:npc,itemId:item};
  const snap = (key:string, at:number, a?:Action) => {
    const from = npcOf(state,npc).points;
    const ok = a ? action(at,a) : null;
    const p = npcOf(state,npc);
    return {key, action:a?.type??'RESTORE', npc, item, ok, day:vnDay(at), points:p.points,
       gain:p.points-from, liked:p.knownLikes.includes(item), stock:state.inventory[item]??0};
  };
  const empty = snap('empty',sowAt,gift);
  expect(empty).toMatchObject({ok:false,points:0,stock:0,liked:false});
  expect(action(sowAt,{type:'PLANT',tileId:plot.id,itemId:item})).toBe(true);
  const grow = state.tiles.find(x=>x.id===plot.id)?.matureAt;
  if (grow==null) throw Error('Không có mốc chín.');
  expect(grow).toBeLessThan(midnight-4);
  const other:NpcId = npc==='BAC_BAY' ? 'CO_HUONG' : 'BAC_BAY';
  const ready = snap('ready',midnight-4,{type:'HARVEST',tileId:plot.id});
  expect(ready.stock).toBeGreaterThanOrEqual(2);
  const first = snap('first',midnight-3,gift);
  expect(first).toMatchObject({ok:true,gain:GIFT_POINTS.LIKED,stock:ready.stock-1,liked:true});
  expect(npcOf(state,other).points).toBe(0);
  const sameDay = snap('repeat',midnight-1,gift);
  expect(sameDay).toMatchObject({ok:false,gain:0,stock:first.stock,liked:true,day:first.day});
  state=load(state);
  const restored = snap('restore',midnight-1);
  expect(restored).toMatchObject({ok:null,points:first.points,gain:0,stock:first.stock,liked:true});
  const nextDay = snap('next',midnight,gift);
  expect(nextDay).toMatchObject({ok:true,gain:GIFT_POINTS.LIKED,stock:first.stock-1,liked:true,day:first.day+1});
  expect(npcOf(state,other).points).toBe(0);
  const after = snap('after',midnight+1);
  expect(after).toMatchObject({ok:null,points:nextDay.points,gain:0,stock:nextDay.stock,liked:true});
  return {npc,item,states:[empty,ready,first,sameDay,restored,nextDay,after]};
}
it.each(cases.map(c=>[c] as const))('uses the true crop, liked result, and midnight retry: %j',c=>{
  expect(run(c).states.filter(s=>s.ok && s.action==='GIFT')).toHaveLength(2);
});
it('exports real dispatcher receipts without synthetic production changes',()=>{
  const data=cases.map(run);
  if (process.env.VAC_GIFT_CUE_JSON) writeFileSync(process.env.VAC_GIFT_CUE_JSON,JSON.stringify(data,null,2)+'\n');
  expect(data.map(c=>c.states.length)).toEqual([7,7]);
});
