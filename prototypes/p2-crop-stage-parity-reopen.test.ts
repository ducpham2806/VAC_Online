import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { plotId, reclaimCost, RECLAIM_REGIONS } from "../src/domain/estate";
import { findItem, isMature, type FarmSave } from "../src/domain/farm";
import { growthFrame, growthStage, GROWTH_STAGE_CUTS, type GrowthStage } from "../src/domain/growth";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const start=SEASON_EPOCH_MS+86_400_000;
const input=[
  ["CROP_01","original",false],
  ["CROP_01","reclaimed",true],
  ["CROP_02","original",true],
  ["CROP_02","reclaimed",false],
] as const;
function reopen(save:FarmSave):FarmSave {
  const s = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!s) throw Error("Không mở lại trang trại mẫu.");
  return s;
}
function proof(cropId:string,where:string,wet:boolean) {
  let saved=newSliceSave(start);
  const item=findItem(cropId), first=saved.tiles.find(t=>t.zoneType==="LAND");
  const reclaimed = RECLAIM_REGIONS[0]?.[0];
  if (!item||!first||!reclaimed) throw Error("Thiếu giống hoặc ô ruộng chuẩn.");
  const run=(s:FarmSave,now:number,actions:readonly Action[])=>applyActions(s,actions,{
    now,gameStage:1,slice:false,season:"XUAN",rng:()=>.5,
  });
  saved={...saved,level:item.unlockLevel,gold:reclaimCost(0)+item.buyCostGold};
  const open=where==="reclaimed";
  const tileId=open?plotId(reclaimed.x,reclaimed.y):first.id;
  if (open) expect(saved.tiles.some(x=>x.id===tileId)).toBe(false);
  const planting=run(saved,start,[...(open?[{type:"RECLAIM",regionIndex:0} as const]:[]),{type:"PLANT",tileId,itemId:cropId}]);
  expect(planting.results.every(r=>r.ok)).toBe(true);
  const planted=reopen(planting.save);
  const base=planted.tiles.find(t=>t.id===tileId);
  if (!base?.plantedAt||!base.matureAt) throw Error("Không có mốc gieo hoặc chín.");
  const atWater=start+60;
  const after=wet?run(planted,atWater,[{type:"WATER",tileId}]):null;
  if(after) expect(after.results[0]?.ok).toBe(true);
  const checked=reopen(after?.save??planted);
  const grown=checked.tiles.find(t=>t.id===tileId);
  if (!grown?.plantedAt||!grown.matureAt) throw Error("Không có vụ sau mở.");
  expect(grown.watered).toBe(wet);
  expect(grown.plantedAt).toBe(start);
  expect(grown.matureAt < base.matureAt).toBe(wet);
  expect(GROWTH_STAGE_CUTS).toEqual([.25,.6]);
  const span=grown.matureAt-grown.plantedAt;

  const a=start+Math.ceil(span*.25), b=start+Math.ceil(span*.60), end=grown.matureAt;
  const expected:[number,GrowthStage][]=[[start,0],[a-1,0],[a,1],[b-1,1],[b,2],[end-1,2],[end,3]];
  const samples=expected.map(([at,stage])=>{
    expect(growthStage(grown.plantedAt,grown.matureAt,at)).toBe(stage);
    expect(isMature(grown,at)).toBe(stage===3);
    return {at,stage,frame:growthFrame(cropId,stage)};
  });
  const early=run(checked,end-1,[{type:"HARVEST",tileId}]);
  expect(early.results[0]?.ok).toBe(false);
  const atEnd=run(reopen(early.save),end,[{type:"HARVEST",tileId}]);
  expect(atEnd.results[0]?.ok).toBe(true);
  const endTile=reopen(atEnd.save).tiles.find(t=>t.id===tileId);
  expect(endTile).toMatchObject({itemId:null,watered:false,plantedAt:null,matureAt:null});
  return {cropId,where,wet,tile:grown,after:endTile,samples};
}
it.each(input)("matches maturity and visual stage boundaries in %s %s watered %s",(...params)=>{
  proof(...params);
});
it("exports exactly the four native parity samples when requested",()=>{
  const rows=input.map(([id,where,wet])=>proof(id,where,wet));
  expect(rows).toHaveLength(4);
  const path=process.env.VAC_STAGE_JSON;
  if(path) writeFileSync(path,JSON.stringify({cuts:GROWTH_STAGE_CUTS,rows},null,2)+"\n");
});
