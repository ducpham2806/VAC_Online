import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId, REPAIRS, estateOf } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, isMature, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const species = SLOT_SPECIES.HEN;
const clone = <T>(raw: T): T => JSON.parse(JSON.stringify(raw));
function run(save: FarmSave, now: number, ...intents: unknown[]) {
  const actions = parseActions(clone(intents));
  if (!actions) throw Error("Không đọc được hành động.");
  return serverApply(clone(save), actions, now, () => 0);
}
function sample(state: FarmSave, id: string, now: number) {
  const save = clone(state);
  const tile = save.tiles.find(tile => tile.id === id);
  return { coopOpen: estateOf(save).repaired.includes("COOP"), zone: tile?.zoneType ?? null,
    itemId: tile?.itemId ?? null, cycles: tile?.harvestsLeft ?? null, ripe: tile ? isMature(tile, now) : false };
}
it.each([false, true])("independent GP13 egg badge from coop repair to final harvest (swap slots: %s)", swap => {
  const hen = findItem(species);
  const slots = ANIMAL_SLOTS.filter(x => x.kind === "HEN");
  const a = slots[Number(swap)], b = slots[Number(!swap)];
  if (!hen || !a || !b) throw Error("Thiếu ô chuồng hoặc Gà Ri.");
  const main = plotId(a.x,a.y), next = plotId(b.x,b.y);
  const farm = newSliceSave(at);
  const base = { ...farm, level: sliceUnlockLevel(hen), gold: REPAIRS.COOP.gold + 3*hen.buyCostGold,
    inventory: { ...farm.inventory, ...REPAIRS.COOP.mats } };
  const locked = sample(base, main, at);
  expect(locked).toMatchObject({coopOpen:false, zone:null, ripe:false});
  const buy = (id: string) => ({type:"PLANT",tileId:id,itemId:species});
  expect(run(base,at,buy(main)).results[0]?.ok).toBe(false);
  const repaired = run(base,at,{type:"REPAIR",structureId:"COOP"});
  expect(repaired.results[0]?.ok).toBe(true);
  const empty = sample(repaired.save,main,at);
  expect(empty).toMatchObject({coopOpen:true, zone:"COOP", itemId:null, ripe:false});
  const filled = run(repaired.save,at,buy(main),buy(next));
  expect(filled.results.map(x=>x.ok)).toEqual([true,true]);
  const ms = growMs(hen,farm.region), n = harvestCycles(hen);
  expect(n).toBeGreaterThan(1);
  let save = filled.save;
  const growing = sample(save,main,at+ms-1);
  expect(growing).toMatchObject({itemId:species, cycles:n, ripe:false});
  const many = sample(save,main,at+ms);
  expect(many).toMatchObject({itemId:species, cycles:n, ripe:true});
  const collect = {type:"HARVEST",tileId:main};
  let laterGrowing = growing, last = many;
  for (let i=1;i<=n;i++) {
    const due = at+i*ms;
    expect(sample(save,main,due-1)).toMatchObject({itemId:species, cycles:n-i+1, ripe:false});
    const ripe = sample(save,main,due);
    expect(ripe).toMatchObject({itemId:species, cycles:n-i+1, ripe:true});
    if (i===n) {
      last = ripe;
      laterGrowing = sample(save,main,due-1);
    }
    const neighbor = sample(save,next,due);
    const take = run(save,due,collect,collect);
    expect(take.results.map(x=>x.ok)).toEqual([true,false]);
    expect(take.ledger).toEqual([]);
    expect(sample(take.save,next,due)).toEqual(neighbor);
    save = take.save;
  }
  const gone = sample(save,main,at+n*ms);
  expect(gone).toEqual(empty);
  const neighbor = sample(save,next,at+n*ms);
  expect(neighbor).toEqual(many);
  const added = run(save,at+n*ms+1,buy(main));
  expect(added.results[0]?.ok).toBe(true);
  const restarted = sample(added.save,main,at+n*ms+1);
  expect(restarted).toEqual(growing);
  if (!swap && process.env.VAC_ART_FIXTURE) writeFileSync(process.env.VAC_ART_FIXTURE,
    JSON.stringify({species,locked,empty,growing,many,laterGrowing,last,gone,neighbor,restarted},null,2)+"\n");
});
