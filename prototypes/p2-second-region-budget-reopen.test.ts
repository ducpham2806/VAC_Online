import { expect, it } from 'vitest';
import { estateOf, reclaimCost, RECLAIM_REGIONS } from '../src/domain/estate';
import {
  EXPAND_FENG_SHUI, EXPAND_STAMINA, EXPAND_XP, findItem, type FarmSave,
} from '../src/domain/farm';
import { applyXp } from '../src/domain/progression';
import { SEASON_EPOCH_MS } from '../src/domain/season';
import { applyActions, type Action } from '../src/engine/applyActions';
import { newSliceSave, reconcileSliceSave } from '../src/game/slice/sliceSave';

const now = SEASON_EPOCH_MS + 86_400_000;
const cropId = 'CROP_01';
const open = (regionIndex: number): Action => ({ type: 'RECLAIM', regionIndex });
const run = (save: FarmSave, ...actions: Action[]) =>
  applyActions(save, actions, { now, gameStage: 1, slice: false, rng: () => 0 });
const key = ({ x, y }: { x: number; y: number }) => `${x}:${y}`;
const plotKey = ({ tileX, tileY }: { tileX: number; tileY: number }) => `${tileX}:${tileY}`;
function reopen(save: FarmSave): FarmSave {
  const restored = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!restored) throw Error('Không mở lại điền trang từ JSON.');
  return restored;
}

it.each(['GOLD', 'STAMINA'] as const)('cannot skip or silently retry land clearing: one %s short', (short) => {
  const initial = newSliceSave(now);
  const seed = findItem(cropId);
  const [r1, r2] = RECLAIM_REGIONS;
  if (!seed || !r1?.length || !r2?.length) throw Error('Thiếu vùng khai hoang hoặc giống chuẩn.');
  const gold0 = reclaimCost(0) + reclaimCost(1) + seed.buyCostGold - Number(short === 'GOLD');
  const energy0 = 2 * EXPAND_STAMINA - Number(short === 'STAMINA');
  const before = { ...initial, gold: gold0, stamina: energy0 };
  const oldTiles = new Set(before.tiles.map(t => t.id));

  // The first rejected command must not be replayed when region one opens.
  const first = run(before, open(1), open(0), open(0));
  expect(first.results.map(({ index, ok }) => [index, ok])).toEqual([[0, false], [1, true], [2, false]]);
  expect(first.results[0].message).toMatch(/vùng 1 trước/i);
  expect(first.ledger).toEqual([
    { reason: 'RECLAIM', ref: 'REGION_0', currency: 'GOLD', delta: -reclaimCost(0), balance_after: gold0 - reclaimCost(0) },
    { reason: 'RECLAIM', ref: 'REGION_0', currency: 'STAMINA', delta: -EXPAND_STAMINA, balance_after: energy0 - EXPAND_STAMINA },
  ]);
  expect(estateOf(first.save).reclaimed).toBe(1);
  expect(first.save.tiles.filter(t => !oldTiles.has(t.id)).map(plotKey).sort()).toEqual(r1.map(key).sort());
  const farmPlot = first.save.tiles.find(t => !oldTiles.has(t.id) && t.zoneType === 'LAND');
  if (!farmPlot) throw Error('Thiếu ô ruộng mới.');
  const sow = run(first.save, { type: 'PLANT', tileId: farmPlot.id, itemId: cropId });
  expect(sow.results[0].ok).toBe(true);
  const planted = reopen(sow.save);
  expect(planted.tiles.find(t => t.id === farmPlot.id)?.itemId).toBe(cropId);

  const refused = run(planted, open(1));
  expect(refused.results.map(({ ok }) => ok)).toEqual([false]);
  expect(refused.ledger).toEqual([]);
  expect(reopen(refused.save)).toEqual(planted);
  expect(planted.gold).toBe(reclaimCost(1) - Number(short === 'GOLD'));
  expect(planted.stamina).toBe(EXPAND_STAMINA - Number(short === 'STAMINA'));

  // Supply one short resource only; the fixture is not a new grant or feature.
  const funded = reopen({ ...planted, gold: reclaimCost(1), stamina: EXPAND_STAMINA });
  expect(estateOf(funded).reclaimed).toBe(1);
  const second = run(funded, open(1), open(1));
  expect(second.results.map(({ ok }) => ok)).toEqual([true, false]);
  expect(second.ledger).toEqual([
    { reason: 'RECLAIM', ref: 'REGION_1', currency: 'GOLD', delta: -reclaimCost(1), balance_after: 0 },
    { reason: 'RECLAIM', ref: 'REGION_1', currency: 'STAMINA', delta: -EXPAND_STAMINA, balance_after: 0 },
  ]);
  const done = reopen(second.save);
  const prev = new Set(funded.tiles.map(t => t.id));
  expect(done.tiles.filter(t => prev.has(t.id))).toEqual(funded.tiles);
  expect(done.tiles.filter(t => !prev.has(t.id)).map(plotKey).sort()).toEqual(r2.map(key).sort());
  expect(done.tiles.filter(t => !prev.has(t.id)).every(t => t.itemId === null && t.zoneType === 'LAND')).toBe(true);
  expect(new Set(done.tiles.map(t => t.id)).size).toBe(done.tiles.length);
  expect(estateOf(done).reclaimed).toBe(2);
  const { level, xp } = applyXp(funded.level, funded.xp, EXPAND_XP);
  expect(done).toMatchObject({
    level, xp,
    gold: 0, stamina: 0, fengShuiScore: funded.fengShuiScore + EXPAND_FENG_SHUI, inventory: funded.inventory,
  });
  const retry = run(done, open(1));
  expect(retry.results[0].ok).toBe(false);
  expect(retry.ledger).toEqual([]);
  expect(reopen(retry.save)).toEqual(done);
});
