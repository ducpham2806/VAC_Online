import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { GAME_CATALOG } from "../src/data/masterData";
import { CROP_SEASONS } from "../src/data/seasons";
import type { FarmSave } from "../src/domain/farm";
import { boardOf, emptyBoard, makeOrder, orderPool } from "../src/domain/orders";
import { canSowInSeason, SEASON_EPOCH_MS, SEASON_LENGTH_DAYS, SEASON_ORDER, seasonAt } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const span=SEASON_LENGTH_DAYS*86_400_000;
const winter=SEASON_EPOCH_MS+3*span;
const crop=GAME_CATALOG.find(item=>item.id==="CROP_09")!;
const json=(data: unknown): unknown=>JSON.parse(JSON.stringify(data));
const when=(n: number)=>seasonAt(n).season;
const stale=process.env.VAC_PREVIOUS_STALE_WINDOW==="1";
const refresh={type:"REFRESH_ORDERS"};
const deliver={type:"DELIVER_ORDER",slot:0};
function run(save: FarmSave, now: number, ...input: unknown[]) {
  const actions=parseActions(json(input));
  if (!actions) throw new Error("Lô QA không hợp lệ.");
  return serverApply(json(save),actions,now,()=>0);
}
// GP-20/61 projection shared with 04h and 05h cases conceptually; never generates a live P2 order.
function pool(save: FarmSave, now: number) {
  const current=when(now);
  const previous=SEASON_ORDER[(SEASON_ORDER.indexOf(current)+3)%4]!;
  const staleEarlier=SEASON_ORDER[(SEASON_ORDER.indexOf(current)+2)%4]!;
  return GAME_CATALOG.filter(c=>c.unlockWave===1 && c.unlockLevel<=save.level &&
    (c.region==="ALL"||c.region==="NORTH") &&
    (c.category==="ANIMAL"||c.category==="AQUA"|| (c.category==="CROP" &&
      (canSowInSeason(CROP_SEASONS[c.id],current)||canSowInSeason(CROP_SEASONS[c.id],previous)||
        (stale && canSowInSeason(CROP_SEASONS[c.id],staleEarlier)))))).map(c=>c.id);
}
function candidate(save:FarmSave, now:number) {
  const p=pool(save,now);
  const i=p.indexOf(crop.id);
  if(i<0)return null;
  const rng=[0,(i+.5)/p.length,0];
  return makeOrder(p,()=>rng.shift()??0,boardOf(save).seq+1);
}
it("drops the crop from fresh refresh and replacement previews exactly when Winter starts",()=>{
  expect(CROP_SEASONS[crop.id]).toEqual(["XUAN","HA"]);
  expect(crop.unlockWave).toBe(1);
  expect(when(winter-1)).toBe("THU");
  expect(when(winter)).toBe("DONG");
  expect(when(winter+span)).toBe("XUAN");
  const initial={...newSliceSave(winter-1),level:crop.unlockLevel,orders:emptyBoard(),inventory:{}};
  expect(candidate({...initial,level:crop.unlockLevel-1},winter-1)).toBeNull();
  const p1=run(initial,winter,refresh);
  expect(p1.results[0]?.ok).toBe(true);
  expect(p1.ledger).toEqual([]);
  const sample=candidate(initial,winter-1);
  if (!sample) throw new Error("Thiếu mẫu đơn cuối Thu.");
  expect(sample.lines.map(l=>l.itemId)).toEqual([crop.id]);
  const [line]=sample.lines;
  if (!line) throw new Error("Thiếu dòng hàng.");
  const board={...emptyBoard(),slots:[sample,...boardOf(p1.save).slots.slice(1)],seq:boardOf(p1.save).seq+1};
  const failing=loadServerSave(json({...p1.save,orders:board}),winter);
  const rejected=run(failing,winter,deliver);
  expect(rejected.results[0]?.message).toMatch(/Còn thiếu/);
  expect(rejected.results[0]?.ok).toBe(false);
  expect(boardOf(rejected.save)).toEqual(board);
  expect(rejected.ledger).toEqual([]);
  const loaded=loadServerSave(json({...rejected.save,inventory:{[crop.id]:line.qty}}),winter);
  const paid=run(loaded,winter,deliver);
  expect(paid.results[0]?.ok).toBe(true);
  expect(paid.ledger).toEqual([{currency:"GOLD",delta:sample.gold,balance_after:loaded.gold+sample.gold,reason:"DELIVER_ORDER",ref:"ORDER_0"}]);
  expect(paid.save.inventory[crop.id]).toBe(0);
  expect(boardOf(paid.save).slots[0]?.id).not.toBe(sample.id);
  expect(boardOf(paid.save).slots.slice(1)).toEqual(board.slots.slice(1));
  expect(boardOf(paid.save).slots[0]?.lines.some(l=>l.itemId===crop.id)).toBe(false);
  const nextAttempt=run(loadServerSave(json(paid.save),winter),winter,deliver);
  expect(nextAttempt.results[0]?.ok).toBe(false);
  expect(nextAttempt.ledger).toEqual([]);
  const where=[winter-1,winter,winter+span];
  const snapshots=where.map(t=> ({
    season:when(t),fresh: !!candidate(initial,t),replacement:!!candidate(paid.save,t),
    sowSeason:canSowInSeason(CROP_SEASONS[crop.id],when(t)),
    p1:orderPool(paid.save,when(t)).includes(crop.id),
  }));
  if(process.env.VAC_MIA_JSON)writeFileSync(process.env.VAC_MIA_JSON,JSON.stringify({
    name:crop.name,snapshots,receipt:{qty:line.qty,before:loaded.gold,added:paid.ledger[0]?.delta,after:paid.save.gold},
  },null,2)+"\n");
  expect(snapshots.map(({fresh,replacement,sowSeason,p1})=>[fresh,replacement,sowSeason,p1])).toEqual([
    [true,true,false,false],[false,false,false,false],[true,true,true,false],
  ]);
});
