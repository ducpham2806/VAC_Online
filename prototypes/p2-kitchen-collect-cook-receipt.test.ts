import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { SLICE_KITCHEN_ID, sliceUnlockLevel } from "../src/data/sliceContent";
import { craftDurationMs, STARTER_RECIPE_ID } from "../src/domain/cooking";
import { MAT_DA, MAT_GO, REPAIRS } from "../src/domain/estate";
import { findItem, type FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86_400_000;
const cook: Action = { type: "COOK", productId: STARTER_RECIPE_ID };
const collect: Action = { type: "COLLECT_DISH" };
function reopened(s: FarmSave) {
  const r = reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if (!r) throw new Error("Không mở được ảnh chụp thử nghiệm.");
  return r;
}
it("exports actual ordered batch receipts across collection and next cook", () => {
  const dish = findItem(STARTER_RECIPE_ID);
  const recipe = dish?.recipe;
  if (!dish || !recipe?.length) throw new Error("Thiếu công thức.");
  const cases = (["NORTH", "CENTRAL"] as const).map(region => {
    if (!dish || !recipe) throw new Error("Thiếu công thức.");
    const dur = craftDurationMs(dish, region);
    let save = reopened({ ...newSliceSave(now), region, level: sliceUnlockLevel(dish), inventory: {
      [MAT_DA]: REPAIRS.KITCHEN.mats[MAT_DA] ?? 0, [MAT_GO]: REPAIRS.KITCHEN.mats[MAT_GO] ?? 0,
      ...Object.fromEntries(recipe.map(x => [x.itemId, 2*x.qty])),
    }});
    const exec = (time: number, actions: readonly Action[]) => {
      const r = applyActions(save, actions, { now: now+time, season: "XUAN", gameStage: 1, slice: true, rng: () => .5 });
      save = reopened(r.save);
      return r;
    };
    expect(exec(0, [{ type: "REPAIR", structureId: "KITCHEN" }]).results[0].ok).toBe(true);
    const gold = save.gold;
    function record(at: number, actions: readonly Action[], expected: boolean[], n: number, next: number|null) {
      const response = exec(at, actions);
      const oks = response.results.map(r=>r.ok);
      expect(oks).toEqual(expected);
      const m = save.machines?.[SLICE_KITCHEN_ID];
      const readyAt = m?.readyAt == null ? null : m.readyAt-now;
      expect(readyAt).toBe(next);
      expect(m?.craftItemId ?? null).toBe(next === null ? null : STARTER_RECIPE_ID);
      expect(save.inventory[STARTER_RECIPE_ID] ?? 0).toBe(n);
      expect(save.counters?.[COUNTER.COOK] ?? 0).toBe(n);
      expect(save.gold).toBe(gold);
      expect(response.ledger).toEqual([]);
      return { at, id: m?.craftItemId ?? null, readyAt, bowls:n, accepted:oks.at(-1)??null, results:oks };
    }
    const states = [
      record(0, [], [], 0, null),
      record(0, [cook], [true], 0, dur),
      record(dur-1, [collect, cook], [false,false], 0, dur),
      record(dur, [cook], [false], 0, dur),
      record(dur, [collect,cook,collect], [true,true,false], 1, dur*2),
      record(dur*2-1, [collect], [false], 1, dur*2),
      record(dur*2, [collect,collect], [true,false], 2, null),
    ];
    for(const mat of recipe) expect(save.inventory[mat.itemId] ?? 0).toBe(0);
    return { region, id:dish.id, duration:dur, states };
  });
  expect(cases).toHaveLength(2);
  if (process.env.VAC_BEP_JSON) writeFileSync(process.env.VAC_BEP_JSON, JSON.stringify(cases,null,2)+"\n");
});
