import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { GAME_CATALOG } from "../src/data/masterData";
import { CROP_SEASONS } from "../src/data/seasons";
import type { FarmSave } from "../src/domain/farm";
import { boardOf, emptyBoard, makeOrder, orderPool } from "../src/domain/orders";
import { canSowInSeason, seasonAt, SEASON_EPOCH_MS, SEASON_LENGTH_DAYS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const span=SEASON_LENGTH_DAYS*86_400_000;
const spring=SEASON_EPOCH_MS+4*span;
const catalogIds=["CROP_N01","CROP_C01","CROP_13"];
const mutant=process.env.VAC_P2_POOL_OMIT;
const json=(value:unknown):unknown=>JSON.parse(JSON.stringify(value));
function gate(c:typeof GAME_CATALOG[number],save:FarmSave) {
  const current=seasonAt(spring).season;
  const previous=seasonAt(spring-1).season;
  if ((!c.unlockWave || c.unlockWave>1) && mutant!=="wave") return "Đợt chưa mở";
  if (c.region!=="ALL" && c.region!=="NORTH" && mutant!=="region") return "Ngoài miền Bắc Bộ";
  if (save.level<c.unlockLevel && mutant!=="level") return "Chưa đủ cấp";
  if (c.category==="ANIMAL" || c.category==="AQUA") return "Quanh năm";
  if (c.category!=="CROP") return "Ngoài nhóm thử";
  if(canSowInSeason(CROP_SEASONS[c.id],current)) return "Đúng mùa";
  if(canSowInSeason(CROP_SEASONS[c.id],previous)) return "Còn từ mùa Đông";
  return "Hết cửa sổ mùa";
}
const allowed=["Quanh năm","Đúng mùa","Còn từ mùa Đông"];
function pool(save:FarmSave) {
  return GAME_CATALOG.filter(c=>allowed.includes(gate(c,save))).map(c=>c.id);
}
function picks(save:FarmSave,id:string) {
  const ids=pool(save), i=ids.indexOf(id);
  if(i<0) return false;
  const rolls=[0,(i+.5)/ids.length,0];
  return makeOrder(ids,()=>rolls.shift()??0,boardOf(save).seq+1).lines[0]?.itemId===id;
}
it("keeps the Northern region, unlocked wave and level independent at the Winter-to-Spring rollover",()=>{
  expect([seasonAt(spring-1).season,seasonAt(spring).season,seasonAt(spring).year]).toEqual(["DONG","XUAN",2]);
  const base=newSliceSave(spring);
  const stock=Object.fromEntries(catalogIds.map(id=>[id,99]));
  const fixture=[5,6,9].map(level=>{
    const saved={...base,level,orders:emptyBoard(),inventory:level===9 ? stock : {}};
    const reopened=loadServerSave(json(saved),spring);
    const acts=parseActions([{type:"REFRESH_ORDERS"}]);
    if(!acts) throw new Error("REFRESH_ORDERS parse failed");
    const result=serverApply(json(reopened),acts,spring,()=>0);
    expect(result.results[0]?.ok).toBe(true);
    expect(result.ledger).toEqual([]);
    expect(result.save.inventory).toEqual(reopened.inventory);
    const p1=orderPool(result.save,"XUAN");
    expect(boardOf(result.save).slots.filter(Boolean)).toHaveLength(3);
    return {level,rows:catalogIds.map(id=>{
      const item=GAME_CATALOG.find(c=>c.id===id);
      if(!item) throw new Error("Missing catalog row");
      return {id,reason:gate(item,reopened),canPick:picks(reopened,id),canSow:canSowInSeason(CROP_SEASONS[id],"XUAN"),
        p1:p1.includes(id)||boardOf(result.save).slots.some(o=>o?.lines.some(l=>l.itemId===id)),quantity:reopened.inventory[id]??0};
    })};
  });
  const path=process.env.VAC_GATE_JSON;
  if(path) writeFileSync(path,JSON.stringify({schema:1,region:"Bắc Bộ",wave:1,states:fixture},null,2)+"\n");
  expect(fixture.map(s=>s.rows.map(r=>r.canPick))).toEqual([[false,false,false],[true,false,false],[true,false,false]]);
  expect(fixture.map(s=>s.rows.map(r=>r.reason))).toEqual([
    ["Chưa đủ cấp","Ngoài miền Bắc Bộ","Đợt chưa mở"],
    ["Còn từ mùa Đông","Ngoài miền Bắc Bộ","Đợt chưa mở"],
    ["Còn từ mùa Đông","Ngoài miền Bắc Bộ","Đợt chưa mở"],
  ]);
  expect(fixture.every(s=>s.rows.every(r=>!r.p1))).toBe(true);
  expect(fixture[2]?.rows.map(r=>r.quantity)).toEqual([99,99,99]);
  // Seasonal availability alone is not permission to sow or populate a P2 order.
  expect(fixture[2]?.rows.map(r=>r.canSow)).toEqual([false,false,true]);
});
