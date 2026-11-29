import { expect, it, vi } from "vitest";
import { isRepaired, MAT_DA, OBSTACLES, plotId, reclaimCost, RECLAIM_REGIONS, REPAIRS } from "../src/domain/estate";
import { findItem, isMature, WATER_TIME_CUT, type FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { batchFromDrag, BATCH_DRAG_MAX } from "../src/domain/tools";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const start = SEASON_EPOCH_MS+86_400_000;
const rice = "CROP_01";
const water = (id:string):Action=>({type:"WATER",tileId:id});
const plant = (id:string):Action=>({type:"PLANT",tileId:id,itemId:rice});
const idOf = ({x,y}:{x:number;y:number})=>plotId(x,y);
const tile = (s:FarmSave,id:string)=>s.tiles.find(t=>t.id===id);
function reopen(s:FarmSave):FarmSave {
  const save = reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if (!save) throw Error("Không mở lại được ruộng đã kéo.");
  return save;
}

it.each(["first", "reverse"] as const)(
  "limits post-well watering to the first twelve eligible tiles and waits for a fresh stroke (%s)", orientation=>{
    const fresh = newSliceSave(start), crop = findItem(rice), [left,right] = RECLAIM_REGIONS;
    const [a,b,sentry] = fresh.tiles.filter(t=>t.zoneType==="LAND");
    const rock = OBSTACLES.filter(x=>x.kind==="ROCK").slice(0,2);
    if (!crop || !left || !right || !a || !b || !sentry || rock.length!==2) throw Error("Thiếu dữ liệu điền trang.");
    const leftIds = left.slice(0,6).map(idOf), rightIds=right.slice(0,6).map(idOf);
    const zigzag = [a.id,...leftIds.flatMap((id,i)=>[id,rightIds[i]]),b.id];
    const valid = orientation==="first"?zigzag:[...zigzag].reverse();
    const well = REPAIRS.WELL;
    const limit = BATCH_DRAG_MAX;
    expect(limit).toBe(12);
    expect(valid).toHaveLength(14);
    expect(new Set(valid).size).toBe(valid.length);
    const rng = vi.fn(()=>.5);
    const run = (s:FarmSave,now:number,...actions:Action[])=>applyActions(s,actions,{now,gameStage:1,slice:false,season:"XUAN",rng});
    const gold = reclaimCost(0)+reclaimCost(1)+well.gold+15*crop.buyCostGold;
    const opened = run({...fresh,gold},start,
      ...rock.map(({id}):Action=>({type:"CLEAR",obstacleId:id})),
      {type:"RECLAIM",regionIndex:0},{type:"RECLAIM",regionIndex:1},plant(sentry.id));
    expect(opened.results.every(x=>x.ok)).toBe(true);
    const first = tile(opened.save,sentry.id);
    if (!first?.matureAt) throw Error("Thiếu lúa mốc.");
    const now=first.matureAt, late=start+Math.floor((now-start)/2);
    const sown=run(reopen(opened.save),late,...valid.map(plant));
    expect(sown.results.every(x=>x.ok)).toBe(true);
    const before = reopen(sown.save);
    expect(isRepaired(before,"WELL")).toBe(false);
    expect(valid.every(id=>!isMature(tile(before,id)!,now))).toBe(true);
    expect(isMature(tile(before,sentry.id)!,now)).toBe(true);

    const scratch="invalid-plot";
    const trail = [scratch,valid[0],sentry.id,valid[0],...valid.slice(1),valid[1]];
    const select = (s:FarmSave,path:readonly string[])=>batchFromDrag(path,s.tiles,now,null);
    const firstStroke = select(before,trail);
    expect(firstStroke).toEqual({tool:"WATER",actions:valid.slice(0,limit).map(water)});

    // No well: the very same UI batch can irrigate one plot only, even after dedupe.
    const unopened = run(before,now,...firstStroke.actions);
    expect(unopened.results.map(x=>x.ok)).toEqual([true,...Array(limit-1).fill(false)]);
    expect(unopened.ledger).toEqual([]);
    expect(unopened.save.counters?.[COUNTER.WATER]).toBe(1);
    expect(unopened.save.tiles.filter(x=>x.watered).map(x=>x.id)).toEqual([valid[0]]);

    const repaired=run(before,now,{type:"REPAIR",structureId:"WELL"});
    expect(repaired.results[0]?.ok).toBe(true);
    expect(repaired.ledger).toEqual([{currency:"GOLD",delta:-well.gold,balance_after:0,reason:"REPAIR",ref:"WELL"}]);
    const restored = reopen(repaired.save);
    expect(isRepaired(restored,"WELL")).toBe(true);
    expect(restored.inventory[MAT_DA]).toBe(before.inventory[MAT_DA]-(well.mats[MAT_DA]??0));
    const checkLedger = (s:FarmSave)=>[s.gold,s.gems,s.stamina,s.level,s.xp,s.inventory];
    const stroke = run(restored,now,...select(restored,trail).actions);
    expect(stroke.results.map(x=>x.ok)).toEqual(Array(limit).fill(true));
    expect(stroke.ledger).toEqual([]);
    const saved = reopen(stroke.save);
    expect(saved.counters?.[COUNTER.WATER]).toBe(limit);
    expect(checkLedger(saved)).toEqual(checkLedger(restored));
    expect(select(saved,trail)).toEqual({tool:"NONE",actions:[]});

    const remaining=valid.slice(limit);
    const retryPath = [remaining[0],sentry.id,valid[0],remaining[0],remaining[1],remaining[1]];
    const second=select(saved,retryPath);
    expect(second).toEqual({tool:"WATER",actions:remaining.map(water)});
    const last=run(saved,now,...second.actions);
    expect(last.results.map(x=>x.ok)).toEqual([true,true]);
    expect(last.ledger).toEqual([]);
    const done=reopen(last.save);
    expect(done.counters?.[COUNTER.WATER]).toBe(valid.length);
    expect(checkLedger(done)).toEqual(checkLedger(saved));
    expect(rng).not.toHaveBeenCalled();

    for (const [i,id] of valid.entries()) {
      const original=tile(restored,id)!;
      const due=original.matureAt!;
      const wet={...original,watered:true,matureAt:due-Math.floor((due-now)*WATER_TIME_CUT)};
      expect(tile(saved,id)).toEqual(i<limit?wet:original);
      expect(tile(done,id)).toEqual(wet);
    }
    expect(done.tiles.filter(t=>!valid.includes(t.id))).toEqual(restored.tiles.filter(t=>!valid.includes(t.id)));
    expect(select(done,retryPath)).toEqual({tool:"NONE",actions:[]});
  },
);
