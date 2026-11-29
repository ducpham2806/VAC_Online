import { writeFileSync } from "node:fs";
import { expect,it } from "vitest";
import { plotId,RECLAIM_REGIONS } from "../src/domain/estate";
import { findItem,harvestQty } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { diffVfxEvents } from "../src/domain/vfxEvents";
import { applyActions,type Action } from "../src/engine/applyActions";
import { newSliceSave,reconcileSliceSave } from "../src/game/slice/sliceSave";

const at=SEASON_EPOCH_MS+86_400_000, crop="CROP_01";
function build(reverse:boolean) {
  const farm=newSliceSave(at);
  const land=farm.tiles.find(t=>t.zoneType==="LAND"), edge=RECLAIM_REGIONS[0]?.[0], rice=findItem(crop);
  if(!land||!edge||!rice) throw Error("Thiếu ruộng gốc / mới và Lúa.");
  const old=land.id,next=plotId(edge.x,edge.y);
  const order=reverse?[next,old]:[old,next];
  const grown=applyActions(farm,[{type:"RECLAIM",regionIndex:0},
    ...order.map((tileId):Action=>({type:"PLANT",tileId,itemId:crop}))],{
    now:at,season:"XUAN",gameStage:1,slice:false,rng:()=>.5,
  });
  expect(grown.results.map(r=>r.ok)).toEqual([true,true,true]);
  const farmScope=reconcileSliceSave(JSON.parse(JSON.stringify(grown.save)));
  const mature=farmScope?.tiles.find(t=>t.id===old)?.matureAt;
  if(!farmScope||!mature) throw Error("Thiếu bản lưu mẫu đã gieo.");
  let current=farmScope;
  const reqs=[{tileId:order[0],at:mature-1,ok:false},{tileId:order[0],at:mature,ok:true},
    {tileId:order[0],at:mature,ok:false},{tileId:order[1],at:mature,ok:true}];
  const receipts=reqs.map((q,index)=>{
    const before=current;
    const found=before.tiles.find(t=>t.id===q.tileId);
    if(!found) throw Error("Thiếu ô đang thử.");
    const output=applyActions(before,[{type:"HARVEST",tileId:q.tileId}],{now:q.at,season:"XUAN",gameStage:1,slice:false,rng:()=>.5});
    expect(output.results[0]?.ok).toBe(q.ok);
    expect(output.ledger).toEqual([]);
    const after=reconcileSliceSave(JSON.parse(JSON.stringify(output.save)));
    if(!after) throw Error("Không mở lại được sau gặt.");
    const harvest=diffVfxEvents(before,after).filter(e=>e.kind==="harvest");
    const displayed=harvestQty(rice,found,before.region);
    expect(harvest).toEqual(q.ok?[{kind:"harvest",tileId:q.tileId,text:`+${displayed} ${rice.emoji}`}]:[]);
    expect(after.tiles.filter(t=>t.id!==q.tileId)).toEqual(before.tiles.filter(t=>t.id!==q.tileId));
    if(q.ok) expect(after.tiles.find(t=>t.id===q.tileId)?.itemId).toBeNull();
    current=after;
    return {serial:index+1,ok:output.results[0].ok,source:"HARVEST",tileId:q.tileId};
  });
  return {plotIds:[old,next],receipts};
}

it.each([false,true])("routes exact harvest events in both plot orders (reverse %s)",reverse=>{
  expect(build(reverse).receipts.map(q=>q.ok)).toEqual([false,true,false,true]);
});
it("exports the engine-backed sample when requested",()=>{
  const rows=[build(false),build(true)];
  if(process.env.VAC_GRAIN_JSON) writeFileSync(process.env.VAC_GRAIN_JSON,JSON.stringify(rows,null,2)+"\n");
  expect(rows).toHaveLength(2);
});
