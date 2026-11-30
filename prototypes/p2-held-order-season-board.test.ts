import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { sliceUnlockLevel } from "../src/data/sliceContent";
import { findItem, type FarmSave } from "../src/domain/farm";
import { boardOf, orderPool } from "../src/domain/orders";
import { canSowInSeason, SEASON_EPOCH_MS, SEASON_LENGTH_DAYS, seasonAt } from "../src/domain/season";
import { CROP_SEASONS } from "../src/data/seasons";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const summer = SEASON_EPOCH_MS + SEASON_LENGTH_DAYS * 86_400_000;
const spring = summer - 1;
const json = (x: unknown): unknown => JSON.parse(JSON.stringify(x));
const ship = { type: "DELIVER_ORDER", slot: 0 };
function run(s: FarmSave, now: number, intents: unknown[], values: number[] = []) {
  const actions = parseActions(json(intents));
  if (!actions) throw Error("Không đọc được lô thử P2.");
  return serverApply(json(s), actions, now, () => values.shift() ?? 0);
}
function lane(species: "CROP_03" | "CROP_04") {
  const crop = findItem(species);
  const initial = newSliceSave(spring);
  const [a,b,c] = initial.tiles.filter(t => t.zoneType === "LAND");
  if (!crop || !a || !b || !c) throw Error("Thiếu ô hoặc hạt thử.");
  const base = { ...initial, level: sliceUnlockLevel(crop), inventory: {} };
  const pool = orderPool(base,"XUAN");
  const roll = (pool.indexOf(species) + .5) / pool.length;
  expect(pool).toContain(species);
  const sow = (tileId: string) => ({ type:"PLANT", itemId:species, tileId });
  const reap = (tileId: string) => ({ type:"HARVEST", tileId });
  const issued = run(base,spring,[{type:"REFRESH_ORDERS"},sow(a.id),sow(b.id)],[0,roll,0]);
  expect(issued.results.map(r=>r.ok)).toEqual([true,true,true]);
  const prev = boardOf(issued.save);
  const held = prev.slots[0];
  if (!held) throw Error("Thiếu đơn giữ.");
  expect(held.lines.map(x=>x.itemId)).toEqual([species]);
  const due = issued.save.tiles.find(t => t.id===a.id)?.matureAt;
  if (due==null) throw Error("Thiếu mốc chín.");
  expect(due).toBeGreaterThan(summer);
  expect(issued.save.tiles.find(t=>t.id===b.id)?.matureAt).toBe(due);
  const sample=(label: string, s: FarmSave, t: number, payout: number | null = null) => {
    const snap = loadServerSave(json(s),t);
    const season = seasonAt(t).season;
    const active = boardOf(snap).slots[0];
    return {
      label, season, sowable:canSowInSeason(CROP_SEASONS[species],season),
      activeId:active?.id??null, requested:active?.lines[0]?.itemId??null,
       requestedName:findItem(active?.lines[0]?.itemId??"")?.name??"",
      required:active?.lines[0]?.qty??0, oldStock:snap.inventory[species]??0,
      balance:snap.gold, payout,
    };
  };
  const blocked = run(issued.save,summer,[sow(c.id),reap(a.id),ship]);
  expect(blocked.results.map(r=>r.ok)).toEqual([false,false,false]);
  expect(blocked.ledger).toEqual([]);
  expect(boardOf(blocked.save)).toEqual(prev);
  const boundary = run(blocked.save,due-1,[reap(a.id),reap(b.id),ship]);
  expect(boundary.results.map(r=>r.ok)).toEqual([false,false,false]);
  expect(boundary.ledger).toEqual([]);
  const stock = run(boundary.save,due,[reap(a.id),reap(b.id)]);
  expect(stock.results.map(r=>r.ok)).toEqual([true,true]);
  expect(stock.ledger).toEqual([]);
  expect(stock.save.inventory[species]).toBeGreaterThanOrEqual(held.lines[0]!.qty);
  const sent = run(stock.save,due,[ship]);
  expect(sent.results.map(r=>r.ok)).toEqual([true]);
  expect(sent.ledger).toEqual([{currency:"GOLD",delta:held.gold,balance_after:stock.save.gold+held.gold,reason:"DELIVER_ORDER",ref:"ORDER_0"}]);
  const replacement = boardOf(sent.save);
  expect(replacement.slots[0]?.id).not.toBe(held.id);
  expect(replacement.slots[0]?.lines.map(r=>r.itemId)).not.toContain(species);
  expect(replacement.slots.slice(1)).toEqual(prev.slots.slice(1));
  expect(sent.save.inventory[species]??0).toBe((stock.save.inventory[species]??0)-held.lines[0]!.qty);
  const rejected=run(sent.save,due,[ship]);
  expect(rejected.results.map(r=>r.ok)).toEqual([false]);
  expect(rejected.ledger).toEqual([]);
  return { id:species, name:crop.name, heldId:held.id, steps:[
    sample("Đơn Xuân",issued.save,spring),
    sample("Qua Hạ: không gieo mới",blocked.save,summer),
    sample("Chưa đến giờ thu",boundary.save,due-1),
    sample("Vừa thu hai ô đã gieo",stock.save,due),
    sample("Giao đơn thành công",sent.save,due,sent.ledger[0]?.delta??null),
    sample("Lượt giao tiếp bị từ chối",rejected.save,due),
  ] };
}
it("feeds detached HTX board from original two crops and actual receipts",()=>{
  const rows=[lane("CROP_03"),lane("CROP_04")];
  for(const l of rows) {
    expect(l.steps.map(s=>s.sowable)).toEqual([true,false,false,false,false,false]);
    expect(l.steps.slice(0,4).map(s=>s.activeId)).toEqual(Array(4).fill(l.heldId));
    expect(l.steps[5]?.activeId).toBe(l.steps[4]?.activeId);
    expect(l.steps[5]?.balance).toBe(l.steps[4]?.balance);
  }
  if(process.env.VAC_HELD_ORDER_JSON) writeFileSync(process.env.VAC_HELD_ORDER_JSON,JSON.stringify(rows,null,2)+"\n");
});
