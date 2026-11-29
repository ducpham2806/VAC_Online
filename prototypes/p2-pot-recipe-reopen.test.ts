import { expect, it } from "vitest";
import { SLICE_KITCHEN_ID, sliceUnlockLevel } from "../src/data/sliceContent";
import { craftDurationMs, DISCOVER_GEMS, DISCOVER_XP } from "../src/domain/cooking";
import { OBSTACLES } from "../src/domain/estate";
import { findItem, type FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const fish = "AQUA_01", greens = "CROP_05", onion = "CROP_04";
const dishId = "PROD_03";
const stock = { [fish]: 2, [greens]: 3, [onion]: 2, CROP_01: 1 };
const discover = (...ingredientIds: string[]) => ({ type: "DISCOVER", ingredientIds });
const cook = { type: "COOK", productId: dishId };
const collect = { type: "COLLECT_DISH" };
const repair = { type: "REPAIR", structureId: "KITCHEN" };
const dish = findItem(dishId);
if (!dish?.recipe) throw Error("Thiếu Canh Cải Cá Rô Đồng trong danh mục.");
const recipe = dish;
const ingredientsNeeded = dish.recipe;

function run(save: FarmSave, now: number, ...intents: unknown[]) {
  const actions = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!actions) throw Error("Lô thao tác mẫu không đọc được.");
  return serverApply(JSON.parse(JSON.stringify(save)), actions, now, () => .5);
}

function provision(region: FarmSave["region"] = "NORTH", level = sliceUnlockLevel(recipe)) {
  return { ...newSliceSave(at), region, level, inventory: { ...stock } };
}

function clear(kind: "TREE" | "ROCK") {
  const obstacle = OBSTACLES.find(x => x.kind === kind);
  if (!obstacle) throw Error("Thiếu chướng ngại mẫu.");
  return { type: "CLEAR", obstacleId: obstacle.id };
}

it("requires a repaired pot and the recipe's slice level without taking stock", () => {
  const level = sliceUnlockLevel(recipe) - 1;
  const input = provision("NORTH", level);
  const trial = discover(fish, greens, onion, greens);
  const repaired = run(input, at, trial, clear("TREE"), clear("ROCK"), repair, trial, cook);
  expect(repaired.results.map(x => x.ok)).toEqual([false, true, true, true, false, false]);
  expect(repaired.results[0]?.message).toContain("Hãy xây Bếp Củi");
  expect(repaired.results[4]?.message).toContain("Chưa thành món");
  expect(repaired.results[5]?.message).toContain("Cần đạt Cấp");
  expect(repaired.save.inventory).toMatchObject(stock);
  expect(repaired.save.discoveredRecipes ?? []).toEqual([]);
  expect(repaired.save.gems).toBe(input.gems);
  expect(repaired.ledger.some(x => x.reason === "DISCOVER" || x.reason === "COOK")).toBe(false);
});

it.each([
  ["NORTH", [fish, greens, onion, greens]],
  ["CENTRAL", [greens, greens, fish, onion]],
] as const)("discovers and cooks Canh once across reloads in %s", (region, ingredients) => {
  const input = provision(region);
  const prep = run(input, at, clear("TREE"), clear("ROCK"), repair);
  expect(prep.results.map(x => x.ok)).toEqual([true, true, true]);
  const base = prep.save;
  const good = discover(...ingredients);
  const checks = run(base, at, cook, discover(fish, greens, onion),
    discover(greens, greens, greens, greens), discover("CROP_01", fish), discover(fish, greens, greens, onion, onion));
  expect(checks.results.map(x => x.ok)).toEqual([false, false, false, false, false]);
  expect(checks.results.map(x => x.message)).toEqual([
    expect.stringContaining("Chưa biết công thức"), expect.stringContaining("Có mùi rồi"),
    expect.stringContaining("Kho không đủ"), expect.stringContaining("Chưa thành món"),
    expect.stringContaining("Bỏ từ 1 đến"),
  ]);
  expect(checks.ledger).toEqual([]);
  expect(checks.save).toEqual(base);

  const found = run(checks.save, at, good, discover(...[...ingredients].reverse()));
  expect(found.results.map(x => x.ok)).toEqual([true, false]);
  expect(found.results[1]?.message).toContain("Đã biết món");
  expect(found.ledger).toEqual([
    { currency: "GEM", delta: DISCOVER_GEMS, balance_after: base.gems + DISCOVER_GEMS,
      reason: "DISCOVER", ref: ingredients.join("+") },
  ]);
  const { xp, level } = applyXp(base.level, base.xp, DISCOVER_XP);
  expect(found.save).toMatchObject({ xp, level, inventory: base.inventory, discoveredRecipes: [dishId],
    gold: base.gold, stamina: base.stamina, gems: base.gems + DISCOVER_GEMS, machines: base.machines });
  expect(found.save.inventory).toEqual(base.inventory);
  expect(found.save.counters).toEqual(base.counters);

  const start = run(found.save, at + 1, good, cook, cook);
  expect(start.results.map(x => x.ok)).toEqual([false, true, false]);
  expect(start.results[0]?.message).toContain("Đã biết món");
  expect(start.ledger).toEqual([]);
  const readyAt = at + 1 + craftDurationMs(recipe, region);
  expect(start.save.machines?.[SLICE_KITCHEN_ID]).toEqual({ craftItemId: dishId, readyAt });
  const remaining = { ...base.inventory, ...Object.fromEntries(ingredientsNeeded.map(
    x => [x.itemId, base.inventory[x.itemId] - x.qty],
  )) };
  expect(start.save.inventory).toEqual(remaining);
  const early = run(start.save, readyAt - 1, collect);
  expect(early.results.map(x => x.ok)).toEqual([false]);

  const done = run(early.save, readyAt, collect, collect);
  expect(done.results.map(x => x.ok)).toEqual([true, false]);
  expect(done.ledger).toEqual([]);
  const finalXp = applyXp(level, xp, recipe.xpReward);
  expect(done.save).toMatchObject({ discoveredRecipes: [dishId], xp: finalXp.xp, level: finalXp.level,
    gems: found.save.gems, inventory: { ...remaining, [dishId]: 1 }, machines: {
      [SLICE_KITCHEN_ID]: { craftItemId: null, readyAt: null },
    },
  });
  expect(done.save.counters?.[COUNTER.COOK]).toBe((base.counters?.[COUNTER.COOK] ?? 0) + 1);
});
