import {writeFileSync} from "node:fs";
import {expect,it,vi} from "vitest";
import {GAME_CATALOG} from "../src/data/masterData";
import {CROP_SEASONS} from "../src/data/seasons";
import type {FarmSave} from "../src/domain/farm";
import {boardOf,makeOrder,orderPool,ORDER_SKIP_COOLDOWN_MS} from "../src/domain/orders";
import {canSowInSeason,seasonAt,SEASON_EPOCH_MS,SEASON_LENGTH_DAYS} from "../src/domain/season";
import {loadServerSave,parseActions,serverApply} from "../src/engine/sliceServer";
import {newSliceSave} from "../src/game/slice/sliceSave";

const span=SEASON_LENGTH_DAYS*86_400_000,winter=SEASON_EPOCH_MS+3*span;
const skipAt=winter-ORDER_SKIP_COOLDOWN_MS, sugar="CROP_09",greens="CROP_N01",rice="CROP_01";
const refresh={type:"REFRESH_ORDERS"},skip=(slot:number)=>({type:"SKIP_ORDER",slot});
const mutant=process.env.VAC_DUAL_MUTANT;
const clone=(s:FarmSave):unknown=>JSON.parse(JSON.stringify(s));
const reopen=(s:FarmSave,t:number)=>loadServerSave(clone(s),t);
function run(s:FarmSave,t:number,rng:()=>number,...raw:unknown[]){
 const a=parseActions(raw);if(!a)throw new Error("Fixture HTX không hợp lệ.");
 return serverApply(clone(s),a,t,rng);
}
function preview(s:FarmSave,t:number){
 const b=boardOf(s), current=seasonAt(t).season, previous=seasonAt(t-span).season;
 const items=GAME_CATALOG.filter(c=>c.unlockWave===1 && c.unlockLevel<=s.level &&
   (c.region==="ALL"||c.region==="NORTH") && (c.category==="ANIMAL"||c.category==="AQUA"||
   (c.category==="CROP"&&(canSowInSeason(CROP_SEASONS[c.id],current)||canSowInSeason(CROP_SEASONS[c.id],previous))))).map(c=>c.id);
 let seq=b.seq,draws=0;
 const issued:number[]=[];
 const slots=b.slots.map((o,i)=>{
  if(o || (!items.length) || (t<b.readyAt[i]!&&mutant!=="early"))return o;
  const desired=i===0?greens:rice, k=items.indexOf(desired), rolls=[0,k<0?0:(k+.5)/items.length,0];
  const number=mutant==="duplicate"?b.seq+1:++seq;
  issued.push(i);return makeOrder(items,()=>{draws++;return rolls.shift()??0;},number);
 });
 const save={...s,orders:{seq,slots,readyAt:b.readyAt.map((v,i)=>issued.includes(i)?0:v)}};
 return {save,issued,draws};
}
it("refills both equally due slots in stable order only once across Thu → Đông and reload",()=>{
 const start={...newSliceSave(skipAt-2),level:7,inventory:{[sugar]:99}};
 const standard=run(start,skipAt-1,()=>0,refresh).save,b=boardOf(standard);
 const held=makeOrder([sugar],()=>0,b.seq+1);
 const base={...standard,orders:{...b,seq:held.id,slots:[b.slots[0]!,held,b.slots[2]!]}};
 const quiet=vi.fn(()=>0),discard=run(base,skipAt,quiet,skip(2),skip(0));
 expect(seasonAt(skipAt).season).toBe("THU");
 expect(discard.results.map(r=>r.ok)).toEqual([true,true]);expect(discard.ledger).toEqual([]);expect(quiet).not.toHaveBeenCalled();
 const waiting=reopen(discard.save,winter-1);
 expect(boardOf(waiting)).toEqual({seq:held.id,slots:[null,held,null],readyAt:[winter,0,winter]});
 const earlyP1=run(waiting,winter-1,quiet,refresh);
 expect(earlyP1.results.map(r=>r.ok)).toEqual([false]);expect(quiet).not.toHaveBeenCalled();
 const activeP1=run(waiting,winter,quiet,refresh,refresh);
 expect(activeP1.results.map(r=>r.ok)).toEqual([true,false]);expect(quiet).toHaveBeenCalledTimes(6);
 const p1=boardOf(activeP1.save),pool=orderPool(waiting,"DONG");
 expect(p1.slots.map(x=>x?.id)).toEqual([held.id+1,held.id,held.id+2]);
 expect(p1.slots[0]?.lines.every(l=>pool.includes(l.itemId))).toBe(true);
 expect(p1.slots[2]?.lines.every(l=>pool.includes(l.itemId))).toBe(true);
 expect(p1.slots[1]).toEqual(held);expect(activeP1.ledger).toEqual([]);
 const early=preview(waiting,winter-1),due=preview(waiting,winter),again=preview(reopen(due.save,winter),winter);
 const stages=[["early",early,winter-1],["due",due,winter],["again",again,winter]] as const;
 const output=stages.map(([name,r,t])=>{
   const x=boardOf(r.save);
   return {name,season:seasonAt(t).season,issued:r.issued,draws:r.draws,ids:x.slots.map(o=>o?.id??null),
    rows:x.slots.map(o=>o?.lines[0]?.itemId??null),wait:x.readyAt.map(v=>v===0?0:Math.max(0,v-t)),
    heldUnchanged:JSON.stringify(x.slots[1])===JSON.stringify(held),
    balanceUnchanged:r.save.gold===waiting.gold&&JSON.stringify(r.save.inventory)===JSON.stringify(waiting.inventory)};
 });
 if(process.env.VAC_GATE_JSON)writeFileSync(process.env.VAC_GATE_JSON,JSON.stringify({schema:1,heldId:held.id,stages:output},null,2)+"\n");
 expect(output.map(x=>[x.season,x.issued,x.draws,x.ids,x.rows,x.wait])).toEqual([
  ["THU",[],0,[null,held.id,null],[null,sugar,null],[1,0,1]],
  ["DONG",[0,2],6,[held.id+1,held.id,held.id+2],[greens,sugar,rice],[0,0,0]],
  ["DONG",[],0,[held.id+1,held.id,held.id+2],[greens,sugar,rice],[0,0,0]],
 ]);
 expect(output.every(x=>x.heldUnchanged&&x.balanceUnchanged)).toBe(true);
 expect(due.save).toMatchObject({gold:waiting.gold,xp:waiting.xp,inventory:waiting.inventory});
 expect(activeP1.save).toMatchObject({gold:waiting.gold,xp:waiting.xp,inventory:waiting.inventory});
});
