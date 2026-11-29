import {writeFileSync} from "node:fs";
import {expect,it} from "vitest";
import {plotId,RECLAIM_REGIONS} from "../src/domain/estate";
import {findItem} from "../src/domain/farm";
import {SEASON_EPOCH_MS} from "../src/domain/season";
import {diffVfxEvents} from "../src/domain/vfxEvents";
import {applyActions} from "../src/engine/applyActions";
import {newSliceSave,reconcileSliceSave} from "../src/game/slice/sliceSave";

const at=SEASON_EPOCH_MS+86_400_000;
function build(reverse:boolean) {
  const farm=newSliceSave(at);
  const land=farm.tiles.find(t=>t.zoneType==="LAND"),edge=RECLAIM_REGIONS[0]?.[0];
  const wet=RECLAIM_REGIONS[1]?.[0];
  const rice=findItem("CROP_01"),greens=findItem("CROP_02");
  if(!land||!edge||!wet||!rice||!greens) throw Error("Thiếu giống hoặc ruộng.");
  const a=land.id,b=plotId(edge.x,edge.y),closed=plotId(wet.x,wet.y);
  const ctx={now:at,gameStage:1,slice:false,season:"XUAN" as const,rng:()=>.5};
  const opened=applyActions({...farm,level:greens.unlockLevel},[{type:"RECLAIM",regionIndex:0}],ctx);
  expect(opened.results[0]?.ok).toBe(true);
  let current=reconcileSliceSave(JSON.parse(JSON.stringify(opened.save)));
  if(!current) throw Error("Không mở được ruộng đã khai.");
  const plan=[
    {ok:false,tileId:closed,cropId:rice.id},
    {ok:true,tileId:reverse?b:a,cropId:rice.id},
    {ok:false,tileId:reverse?b:a,cropId:rice.id},
    {ok:true,tileId:reverse?a:b,cropId:greens.id},
  ];
  const receipts=plan.map((q,index)=>{
    const before=current!;
    const out=applyActions(before,[{type:"PLANT",itemId:q.cropId,tileId:q.tileId}],ctx);
    expect(out.results[0]?.ok).toBe(q.ok);
    const expected=q.cropId===rice.id?rice.buyCostGold:greens.buyCostGold;
    expect(out.ledger).toEqual(q.ok?[{currency:"GOLD",delta:-expected,balance_after:before.gold-expected,reason:"PLANT",ref:q.cropId}]:[]);
    const load=reconcileSliceSave(JSON.parse(JSON.stringify(out.save)));
    if(!load) throw Error("Không mở lại được ảnh chụp thử.");
    expect(diffVfxEvents(before,load).filter(e=>e.kind==="plant")).toEqual(q.ok?[{kind:"plant",tileId:q.tileId}]:[]);
    expect(load.tiles.filter(t=>t.id!==q.tileId)).toEqual(before.tiles.filter(t=>t.id!==q.tileId));
    if(q.ok) expect(load.tiles.find(t=>t.id===q.tileId)).toMatchObject({itemId:q.cropId,plantedAt:at});
    current=load;
    return {serial:index+1,source:"PLANT",tileId:q.tileId,cropId:q.cropId,ok:out.results[0].ok};
  });
  const loaded=current.tiles.filter(t=>[a,b].includes(t.id)).map(t=>({tileId:t.id,cropId:t.itemId}));
  expect(loaded.every(t=>t.cropId)).toBe(true);
  return {plotIds:[a,b],receipts,loaded};
}
it.each([false,true])("only accepted sowing yields plant feedback (reverse %s)", reverse=>{
  expect(build(reverse).receipts.map(r=>r.ok)).toEqual([false,true,false,true]);
});
it("exports a replay and a silent restore snapshot",()=>{
  const rows=[build(false),build(true)];
  if(process.env.VAC_SOW_JSON) writeFileSync(process.env.VAC_SOW_JSON,JSON.stringify(rows,null,2)+"\n");
  expect(rows.map(r=>r.loaded.length)).toEqual([2,2]);
});
