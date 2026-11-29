import { expect, it } from "vitest";
import { isRepaired, MAT_DA, REPAIRS } from "../src/domain/estate";
import { findItem, type FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { applyActions, type Action } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86_400_000;
const rice = "CROP_01";
const run = (save: FarmSave, ...actions: Action[]) =>
  applyActions(save, actions, { now, gameStage: 1, slice: false, rng: () => 0 });
function reopen(save: FarmSave): FarmSave {
  const restored = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!restored) throw Error("Không mở được bản lưu vườn và Giếng.");
  return restored;
}

it.each([true, false])("uses the well state at each action, not at batch boundaries (repair before second = %s)", repairFirst => {
  const farm = newSliceSave(now);
  const [a, b, untouched] = farm.tiles.filter(t => t.zoneType === "LAND");
  const crop = findItem(rice);
  const well = REPAIRS.WELL;
  const stones = well.mats[MAT_DA];
  if (!a || !b || !untouched || !crop || !stones) throw Error("Thiếu dữ liệu chuẩn để thử Giếng.");
  const planted = run({ ...farm, gold: well.gold + crop.buyCostGold * 2, inventory: { [MAT_DA]: stones } },
    { type: "PLANT", tileId: a.id, itemId: rice }, { type: "PLANT", tileId: b.id, itemId: rice });
  expect(planted.results.map(r => r.ok)).toEqual([true, true]);
  const before = reopen(planted.save);
  expect(isRepaired(before, "WELL")).toBe(false);
  expect(before.gold).toBe(well.gold);
  const tile = (s: FarmSave, id: string) => s.tiles.find(t => t.id === id);
  const wetA = { type: "WATER", tileId: a.id } as const;
  const wetB = { type: "WATER", tileId: b.id } as const;
  const repair = { type: "REPAIR", structureId: "WELL" } as const;
  const baselineA = run(before, wetA).save;
  const baselineB = run(before, wetB).save;
  expect(tile(baselineA, a.id)).toMatchObject({ watered: true });
  expect(tile(baselineB, b.id)).toMatchObject({ watered: true });

  const batch = run(before, wetA, ...(repairFirst ? [repair, wetB] : [wetB, repair]));
  expect(batch.results.map(r => [r.index, r.ok])).toEqual([[0, true], [1, repairFirst], [2, true]]);
  if (!repairFirst) expect(batch.results[1].message).toMatch(/Sửa Giếng/);
  expect(batch.ledger).toEqual([{ reason: "REPAIR", currency: "GOLD", ref: "WELL", delta: -well.gold, balance_after: 0 }]);
  const restored = reopen(batch.save);
  expect(isRepaired(restored, "WELL")).toBe(true);
  expect(restored).toMatchObject({
    gold: 0, stamina: before.stamina, level: before.level, xp: before.xp,
    fengShuiScore: before.fengShuiScore + well.fengShui, inventory: { [MAT_DA]: 0 },
  });
  expect(restored.counters?.WATER).toBe(repairFirst ? 2 : 1);
  expect(tile(restored, a.id)).toEqual(tile(baselineA, a.id));
  expect(tile(restored, b.id)).toEqual(tile(repairFirst ? baselineB : before, b.id));
  expect(tile(restored, untouched.id)).toEqual(untouched);

  const retry = run(restored, wetA, wetB, repair);
  expect(retry.results.map(r => r.ok)).toEqual([false, !repairFirst, false]);
  expect(retry.ledger).toEqual([]);
  const done = reopen(retry.save);
  expect(done).toEqual({
    ...restored, counters: { ...restored.counters, WATER: 2 },
    tiles: restored.tiles.map(t => t.id === b.id ? tile(baselineB, b.id) : t),
  });
  expect(tile(done, a.id)).toEqual(tile(baselineA, a.id));
  expect(tile(done, b.id)).toEqual(tile(baselineB, b.id));
});
