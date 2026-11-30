import { writeFileSync } from "node:fs";
import { expect, it, vi } from "vitest";
import { CROP_SEASONS } from "../src/data/seasons";
import { GAME_CATALOG } from "../src/data/masterData";
import type { FarmSave } from "../src/domain/farm";
import { boardOf, makeOrder, orderPool, ORDER_SKIP_COOLDOWN_MS } from "../src/domain/orders";
import { canSowInSeason, seasonAt, SEASON_EPOCH_MS, SEASON_LENGTH_DAYS } from "../src/domain/season";
import { loadServerSave, parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const span=SEASON_LENGTH_DAYS*86_400_000;
const winter=SEASON_EPOCH_MS+3*span;
const skipped=winter-ORDER_SKIP_COOLDOWN_MS;
const sugar="CROP_09", greens="CROP_N01", rice="CROP_01";
const mutant=process.env.VAC_REFILL_MUTANT;
const clone=(x: unknown): unknown=>JSON.parse(JSON.stringify(x));
const refresh={type:"REFRESH_ORDERS"};
function run(save: FarmSave, at: number, rng: ()=>number, ...raw: unknown[]) {
  const actions=parseActions(raw);
  if(!actions) throw new Error("Lô QA HTX không hợp lệ.");
  return serverApply(clone(save),actions,at,rng);
}
function pool(save: FarmSave, at: number) {
  const source=mutant==="skip-season" ? skipped : at;
  const current=seasonAt(source).season;
  const previous=seasonAt(source-span).season;
  return GAME_CATALOG.filter(c=>c.unlockWave===1 && c.unlockLevel<=save.level &&
    (c.region==="ALL" || c.region==="NORTH") &&
    (c.category==="ANIMAL" || c.category==="AQUA" || (c.category==="CROP" &&
       (canSowInSeason(CROP_SEASONS[c.id],current) || canSowInSeason(CROP_SEASONS[c.id],previous))))).map(c=>c.id);
}
function preview(save: FarmSave, at: number) {
  const b=boardOf(save), index=0;
  if(b.slots[index] || (at<b.readyAt[index]! && mutant!=="early")) {
    return {draws:0,lines:[],sugarEligible:null,refillId:null};
  }
  const items=pool(save,at), left=[...items];
  // Deliberately choose two distinct canonical rows; if the old window leaks, force it to be visible.
  const preferred=[items.includes(sugar)?sugar:greens,rice];
  const rolls=[(1.5)/Math.min(3,items.length)];
  for(const id of preferred) {
    const i=left.indexOf(id);
    if(i<0) throw new Error("Mẫu tạo đơn mất hàng đối chiếu.");
    rolls.push((i+.5)/left.length,0);
    left.splice(i,1);
  }
  const rng=vi.fn(()=>rolls.shift()??0);
  const sample=makeOrder(items,rng,b.seq+1);
  return {draws:rng.mock.calls.length,lines:sample.lines.map(x=>x.itemId),sugarEligible:items.includes(sugar),refillId:sample.id};
}
it("opens at the exact skipped-slot deadline and uses the refill season without changing P1 or held orders",()=>{
  const start={...newSliceSave(skipped-1),level:7,inventory:{[sugar]:99}};
  const base=run(start,skipped-1,()=>0,refresh);
  expect(base.results[0]?.ok).toBe(true);
  const b=boardOf(base.save);
  expect(b.slots.every(Boolean)).toBe(true);
  const held=makeOrder([sugar],()=>0,b.seq+1);
  const previous={...base.save,orders:{...b,seq:held.id,slots:[b.slots[0]!,held,b.slots[2]!]}};
  const discard=run(previous,skipped,()=>0,{type:"SKIP_ORDER",slot:0});
  expect(seasonAt(skipped).season).toBe("THU");
  expect(discard.results[0]?.ok).toBe(true);
  expect(discard.ledger).toEqual([]);
  const restored=loadServerSave(clone(discard.save),winter-1);
  expect(boardOf(restored).readyAt[0]).toBe(winter);
  expect(boardOf(restored).slots[1]).toEqual(held);
  expect(boardOf(restored).slots[0]).toBeNull();
  const p1rng=vi.fn(()=>0);
  const p1Early=run(restored,winter-1,p1rng,refresh);
  expect(p1Early.results[0]?.ok).toBe(false);
  expect(p1rng).not.toHaveBeenCalled();
  expect(boardOf(p1Early.save)).toEqual(boardOf(restored));
  const p1At=run(restored,winter,p1rng,refresh,refresh);
  expect(p1At.results.map(x=>x.ok)).toEqual([true,false]);
  expect(p1rng).toHaveBeenCalledTimes(3);
  expect(boardOf(p1At.save).slots[1]).toEqual(held);
  expect(p1At.ledger).toEqual([]);
  expect(p1At.save.inventory).toEqual(restored.inventory);
  expect(p1At.save.gold).toBe(restored.gold);
  expect(boardOf(p1At.save).readyAt[0]).toBe(0);
  expect(boardOf(p1At.save).slots[0]?.id).toBe(held.id+1);
  const p1Ids=orderPool(restored,"DONG");
  expect(p1Ids).not.toContain(sugar);
  expect(p1Ids).not.toContain(greens);
  expect(boardOf(p1At.save).slots[0]?.lines.every(x=>p1Ids.includes(x.itemId))).toBe(true);
  const snapshots=[skipped,winter-1,winter].map(at=> ({
    season:seasonAt(at).season,
    remaining:winter-at,
    ...preview(restored,at),
    held:boardOf(restored).slots[1]?.lines[0]?.itemId,
    p1Success:at===skipped ? null : at<winter ? p1Early.results[0]?.ok : p1At.results[0]?.ok,
    balanceUnchanged:p1At.save.gold===restored.gold,
  }));
  if(process.env.VAC_GATE_JSON)writeFileSync(process.env.VAC_GATE_JSON,JSON.stringify({schema:1,snapshots},null,2)+"\n");
  expect(snapshots.map(s=>[s.season,s.remaining,s.draws,s.lines,s.sugarEligible,s.refillId])).toEqual([
    ["THU",ORDER_SKIP_COOLDOWN_MS,0,[],null,null],
    ["THU",1,0,[],null,null],
    ["DONG",0,5,[greens,rice],false,held.id+1],
  ]);
  expect(snapshots.every(s=>s.held===sugar && s.balanceUnchanged)).toBe(true);
});
