import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { GAME_CATALOG } from "../src/data/masterData";
import { CROP_SEASONS } from "../src/data/seasons";
import { type FarmSave } from "../src/domain/farm";
import { boardOf, emptyBoard, makeOrder, orderPool } from "../src/domain/orders";
import { xpToNext } from "../src/domain/progression";
import { canSowInSeason, SEASON_EPOCH_MS, SEASON_LENGTH_DAYS, SEASON_ORDER, seasonAt } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + SEASON_LENGTH_DAYS * 86_400_000;
const id = "CROP_04";
const stale = process.env.VAC_STALE_PAID_LEVEL === "1";
const json = (x: unknown): unknown => JSON.parse(JSON.stringify(x));
const source = GAME_CATALOG.find(c => c.id === id)!;
function run(save: FarmSave, ...input: unknown[]) {
  const actions = parseActions(json(input));
  if (!actions) throw Error("Thiếu dữ liệu QA.");
  return serverApply(json(save), actions, now, () => 0);
}
// Same GP-20/61 Wave-1 North/ALL projection as 04h, no runtime writes.
function pool(level: number) {
  const season = seasonAt(now).season;
  const previous = SEASON_ORDER[(SEASON_ORDER.indexOf(season) + SEASON_ORDER.length - 1) % SEASON_ORDER.length]!;
  return GAME_CATALOG.filter(c => c.unlockWave===1 && c.unlockLevel<=level &&
    (c.region==="NORTH" || c.region==="ALL") &&
    (c.category==="AQUA" || c.category==="ANIMAL" || (c.category==="CROP" &&
      (canSowInSeason(CROP_SEASONS[c.id], season) || canSowInSeason(CROP_SEASONS[c.id], previous))))).map(c=>c.id);
}
function scenario(short: 0 | 1) {
  const initial = {...newSliceSave(now - 1), level:2, inventory:{}, orders:emptyBoard()};
  const fresh = run(initial, {type:"REFRESH_ORDERS"});
  const order = boardOf(fresh.save).slots[0]!;
  expect(order.lines.every(line=>line.itemId!==id)).toBe(true);
  const stocked = loadServerSave(json({...fresh.save,
    inventory:Object.fromEntries(order.lines.map(line=>[line.itemId,line.qty])),
    xp:xpToNext(2)-order.xp-short}), now);
  expect(stocked.xp).toBeGreaterThanOrEqual(0);
  const receipt=run(stocked,{type:"DELIVER_ORDER",slot:0});
  const paid=loadServerSave(json(receipt.save),now);
  expect(receipt.results.map(z=>z.ok)).toEqual([true]);
  expect(receipt.ledger).toEqual([{currency:"GOLD",delta:order.gold,balance_after:stocked.gold+order.gold,reason:"DELIVER_ORDER",ref:"ORDER_0"}]);
  expect(paid.level).toBe(short ? 2 : 3);
  expect(paid.xp).toBe(short ? xpToNext(2)-1 : 0);
  expect(paid.inventory[id]??0).toBe(0);
  expect(boardOf(paid).slots[0]?.id).not.toBe(order.id);
  expect(boardOf(paid).slots.slice(1)).toEqual(boardOf(stocked).slots.slice(1));
  expect(orderPool(paid,"HA")).not.toContain(id);
  const plot=paid.tiles.find(t=>t.zoneType==="LAND")!;
  const sow=run(paid,{type:"PLANT",itemId:id,tileId:plot.id});
  expect(sow.results[0]?.ok).toBe(false);
  expect(sow.ledger).toEqual([]);
  expect(sow.save.tiles).toEqual(paid.tiles);
  const make=(s:FarmSave,label:string,previewLevel:number)=>{
    const p=pool(previewLevel), i=p.indexOf(id);
    const rng=[0,(i+.5)/p.length,0];
    const selected=i>=0?makeOrder(p,()=>rng.shift()??0,boardOf(paid).seq+1):null;
    let shortage: boolean|null=null;
    if(selected){
      const draft={...s,orders:{slots:[selected,null,null],readyAt:[0,0,0],seq:selected.id}};
      const attempt=run(draft,{type:"DELIVER_ORDER",slot:0});
      shortage=attempt.results[0]?.ok===false && /^🧺 Còn thiếu/.test(attempt.results[0]?.message??"");
      expect(attempt.ledger).toEqual([]);
      expect(boardOf(attempt.save)).toEqual(boardOf(draft));
      expect(attempt.save.gold).toBe(s.gold);
    }
    return { label, level:s.level, eligible:selected!==null, stock:s.inventory[id]??0,
      needed:selected?.lines[0]?.qty??null, shortage, sowable:canSowInSeason(CROP_SEASONS[id],"HA"),
      p1:orderPool(s,"HA").includes(id) };
  };
  return {id,name:source.name,short,steps:[
    make(stocked,"Trước khi giao",stocked.level),
    make(paid,"Sau biên nhận",stale ? stocked.level : paid.level),
  ]};
}
it("matches exact and one-XP-short scenarios in the P2 preview, not P1 generation",()=>{
  expect(seasonAt(now-1).season).toBe("XUAN");
  expect(seasonAt(now).season).toBe("HA");
  expect(source.unlockLevel).toBe(3);
  expect(canSowInSeason(CROP_SEASONS[id],"XUAN")).toBe(true);
  const rows=[scenario(0),scenario(1)];
  if(process.env.VAC_PAID_ORDER_JSON)writeFileSync(process.env.VAC_PAID_ORDER_JSON,JSON.stringify(rows,null,2)+"\n");
  expect(rows.map(r=>r.steps.map(s=>s.eligible))).toEqual([[false,true],[false,false]]);
  expect(rows[0]?.steps[1]?.shortage).toBe(true);
  expect(rows.flatMap(r=>r.steps).every(s=>s.stock===0&&!s.sowable&&!s.p1)).toBe(true);
});
