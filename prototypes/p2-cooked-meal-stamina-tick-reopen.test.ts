import { expect, it, vi } from "vitest";
import { SLICE_KITCHEN_ID, sliceUnlockLevel } from "../src/data/sliceContent";
import { craftDurationMs, STARTER_RECIPE_ID } from "../src/domain/cooking";
import { OBSTACLES } from "../src/domain/estate";
import { findItem, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { STAMINA_REGEN_MS } from "../src/domain/stamina";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const start = SEASON_EPOCH_MS + 86_400_000;
const rice = "CROP_01";
const meal = STARTER_RECIPE_ID;
const eat: Action = {type:"EAT", productId:meal};
const collect: Action = {type:"COLLECT_DISH"};
const cook: Action = {type:"COOK", productId:meal};

function reopen(save: FarmSave): FarmSave {
  const opened = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!opened) throw Error("Không mở lại được Bếp Củi cục bộ.");
  return opened;
}

it.each([
  ["NORTH","tick-minus-one"],
  ["NORTH","tick-exact"],
  ["CENTRAL","tick-minus-one"],
  ["CENTRAL","tick-exact"],
  ["NORTH","partial-clock"],
  ["CENTRAL","partial-clock"],
] as const)("handles an actual cooked meal around the stamina boundary after reopen (%s, %s)", (region, path) => {
  const item = findItem(meal);
  if (!item) throw Error("Thiếu Cơm Trắng chuẩn.");
  const rng = vi.fn(() => .5);
  const apply = (s:FarmSave,now:number,actions:readonly Action[]) =>
    applyActions(s,actions,{now,gameStage:1,slice:true,season:"XUAN",rng});

  const farm = {...newSliceSave(start),region,level:sliceUnlockLevel(item)};
  const plots = farm.tiles.filter(t=>t.zoneType==="LAND").slice(0,2);
  const wood = OBSTACLES.find(o=>o.kind==="TREE"), stone = OBSTACLES.find(o=>o.kind==="ROCK");
  if (!wood || !stone || plots.length!==2) throw Error("Thiếu ô lúa/đá/gốc cây.");
  const prep = apply(farm,start,[
    {type:"CLEAR", obstacleId:wood.id}, {type:"CLEAR", obstacleId:stone.id}, {type:"REPAIR", structureId:"KITCHEN"},
    ...plots.map(({id}):Action=>({type:"PLANT",tileId:id,itemId:rice})),
  ]);
  expect(prep.results.map(x=>x.ok)).toEqual([true,true,true,true,true]);
  const shouldRipen = prep.save.tiles.filter(t=>plots.some(p=>p.id===t.id)).map(t=>t.matureAt??0);
  const at = Math.max(...shouldRipen);
  expect(at).toBeGreaterThan(start);
  const harvested = apply(reopen(prep.save),at,plots.map(({id}):Action=>({type:"HARVEST",tileId:id})));
  expect(harvested.results.map(x=>x.ok)).toEqual([true,true]);
  const cooking = apply(reopen(harvested.save),at,[cook]);
  expect(cooking.results[0]?.ok).toBe(true);
  const simmer = reopen(cooking.save);
  const due = at+craftDurationMs(item,region);
  expect(simmer.machines?.[SLICE_KITCHEN_ID]).toEqual({craftItemId:meal,readyAt:due});
  const early = apply(simmer,due-1,[collect,eat]);
  expect(early.results.map(x=>x.ok)).toEqual([false,false]);
  expect(early.ledger).toEqual([]);
  expect(early.save.machines).toEqual(simmer.machines);
  expect(early.save.inventory).toEqual(simmer.inventory);

  const ready = apply(reopen(early.save),due,[collect,collect]);
  expect(ready.results.map(x=>x.ok)).toEqual([true,false]);
  expect(ready.ledger).toEqual([]);
  const plate = reopen(ready.save);
  expect(plate.inventory[meal]).toBe(1);
  expect(plate.counters?.[COUNTER.COOK]).toBe(1);
  const xp = applyXp(simmer.level,simmer.xp,item.xpReward);
  expect([plate.level,plate.xp]).toEqual([xp.level,xp.xp]);

  // Fix only the clock/energy in a synthetic save *after* the genuine plate is cooked.
  const max = plate.maxStamina;
  const headroom = path==="partial-clock" ? item.staminaDelta+3 : 1;
  expect(headroom).toBeLessThan(max);
  const tired = reopen({...plate,stamina:max-headroom,staminaUpdatedAt:due});
  const when = due+STAMINA_REGEN_MS-(path==="tick-exact"?0:1);
  const result = apply(tired,when,[eat,eat]);
  const got = reopen(result.save);
  expect([got.gold,got.gems,got.level,got.xp,got.machines,got.counters])
    .toEqual([plate.gold,plate.gems,plate.level,plate.xp,plate.machines,plate.counters]);

  if (path==="tick-exact") {
    expect(result.results.map(x=>x.ok)).toEqual([false,false]);
    expect(result.results.every(x=>x.message.includes("Năng lượng đang đầy"))).toBe(true);
    expect(result.ledger).toEqual([]);
    expect(got.inventory).toEqual(tired.inventory);
    expect([got.stamina,got.staminaUpdatedAt]).toEqual([max,when]);
    const keep = apply(got,when+1,[eat]);
    expect(keep.results[0]?.ok).toBe(false);
    expect(keep.save.inventory[meal]).toBe(1);
  } else {
    const delta = Math.min(headroom,item.staminaDelta);
    expect(result.results.map(x=>x.ok)).toEqual([true,false]);
    expect(result.results[1]?.message).toContain("Kho không còn");
    expect(result.ledger).toEqual([{currency:"STAMINA",delta,balance_after:max-headroom+delta,reason:"EAT",ref:meal}]);
    expect(got.inventory).toEqual({...tired.inventory,[meal]:0});
    expect(got.staminaUpdatedAt).toBe(path==="partial-clock"?due:when);
    const next = reopen(apply(got,when+1,[]).save);
    expect(next.stamina).toBe(path==="partial-clock"?max-headroom+delta+1:max);
    expect(next.staminaUpdatedAt).toBe(when+1);
    expect(next.inventory[meal]).toBe(0);
  }
  expect(rng).not.toHaveBeenCalled();
});
