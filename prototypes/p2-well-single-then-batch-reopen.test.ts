import { expect, it } from 'vitest';
import { estateOf } from '../src/domain/estate';
import type { FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Work = {
  gold: number; stamina: number; xp: number;
  groups: { jobs: { id: string; label: string }[] }[];
};
type Receipt = Work & { ok: boolean; message: string };

it('GP-14 qua Bảng Việc: tưới riêng một ô rồi mở lại, Giếng chỉ tưới loạt hai ô còn khô', () => {
  const opts = { workFixture: true, fullStamina: true };
  let session = createFarmSession(opts);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const fixture = snapshot();
  const [ripe, single, batchA, batchB, wet] = fixture.save.tiles.filter(({ zoneType }) => zoneType === 'LAND');
  if (!ripe?.itemId || ripe.matureAt !== fixture.now || !single?.itemId ||
      single.plantedAt === null || single.matureAt === null || single.matureAt <= fixture.now ||
      single.watered || !batchA || !batchB || !wet) throw new Error('Thiếu ô thủy lợi trong hồ sơ thử.');
  const model = {
    itemId: single.itemId, plantedAt: single.plantedAt, matureAt: single.matureAt,
    totalYield: single.totalYield, remainingYield: single.remainingYield, harvestsLeft: single.harvestsLeft,
  };
  const estate = estateOf(fixture.save);
  fixture.save = {
    ...fixture.save,
    staminaUpdatedAt: fixture.now,
    estate: { ...estate, repaired: [...new Set([...estate.repaired, 'WELL' as const])] },
    counters: { ...fixture.save.counters, WATER: 1 },
    tiles: fixture.save.tiles.map((tile) => {
      if (tile.id === batchA.id) return { ...tile, ...model, matureAt: model.matureAt - 3_001 };
      if (tile.id === batchB.id) return { ...tile, ...model, matureAt: model.matureAt - 7_003 };
      if (tile.id === wet.id) return { ...tile, ...model, matureAt: model.matureAt - 9_000, watered: true };
      return tile;
    }),
  };
  session = createFarmSession({ ...opts, persisted: fixture });

  const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
    const result = session.dispatch(method, path, raw);
    expect(result.status).toBe(200);
    return result.payload as T;
  };
  const work = () => call<Work>('GET', '/work');
  const post = (raw: string) => call<Receipt>('POST', '/work/run', raw);
  const jobs = (view: Work) => view.groups.flatMap(({ jobs }) => jobs);
  const job = (view: Work, id: string) => jobs(view).find((candidate) => candidate.id === id);
  const waterId = (id: string) => `water:${id}`;
  const dryJobs = (view: Work) => jobs(view).map(({ id }) => id).filter((id) => id.startsWith('water:')).sort();
  const singleBody = JSON.stringify({ id: waterId(single.id) });
  const batchBody = JSON.stringify({ id: 'water-all' });
  const remaining = [batchA.id, batchB.id];
  const reopen = () => {
    const raw = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
    expect(session.serialize()).toBe(raw);
  };
  const stale = (raw: string) => {
    const unchanged = session.serialize(), view = work();
    expect(post(raw)).toMatchObject({ ...view, ok: false, message: expect.stringContaining('Việc đã đổi') });
    expect(session.serialize()).toBe(unchanged);
  };
  const expectWater = (before: Snapshot, ids: string[]) => {
    // Independent KT-11 oracle: cut 15% of remaining time, not full growth time.
    expect(snapshot()).toStrictEqual({
      ...before,
      save: {
        ...before.save,
        counters: { ...before.save.counters, WATER: (before.save.counters?.WATER ?? 0) + ids.length },
        tiles: before.save.tiles.map((tile) => {
          if (!ids.includes(tile.id)) return tile;
          if (tile.matureAt === null) throw new Error('Ô thử thiếu mốc chín.');
          return { ...tile, watered: true,
            matureAt: tile.matureAt - Math.floor((tile.matureAt - before.now) * 15 / 100) };
        }),
      },
    });
  };

  const opening = work(), beforeOne = snapshot();
  expect(estateOf(beforeOne.save).repaired).toContain('WELL');
  expect(dryJobs(opening)).toEqual([single.id, ...remaining].map(waterId).sort());
  expect(job(opening, 'water-all')?.label).toContain('3 ô');
  expect(post(singleBody)).toMatchObject({
    ok: true, gold: opening.gold, stamina: opening.stamina, xp: opening.xp, message: expect.stringContaining('Đã tưới'),
  });
  expectWater(beforeOne, [single.id]);
  expect(snapshot().save.counters?.WATER).toBe(2);
  stale(singleBody);

  reopen();
  const afterLoad = work();
  expect(dryJobs(afterLoad)).toEqual(remaining.map(waterId).sort());
  expect(job(afterLoad, 'water-all')?.label).toContain('2 ô');
  stale(singleBody);
  const beforeBatch = snapshot();
  expect(post(batchBody)).toMatchObject({
    ok: true, gold: afterLoad.gold, stamina: afterLoad.stamina, xp: afterLoad.xp, message: expect.stringContaining('Đã tưới 2/2 ô'),
  });
  expectWater(beforeBatch, remaining);
  expect(snapshot().save.counters?.WATER).toBe(4);
  expect(dryJobs(work())).toEqual([]);
  expect(job(work(), 'water-all')).toBeUndefined();
  stale(singleBody);
  stale(batchBody);
  reopen();
  stale(singleBody);
  stale(batchBody);

  // Separate branch from the post-reopen checkpoint: one dry tile is not a batch.
  session = createFarmSession({ ...opts, persisted: beforeBatch });
  expect(post(JSON.stringify({ id: waterId(batchA.id) })).ok).toBe(true);
  expectWater(beforeBatch, [batchA.id]);
  expect(dryJobs(work())).toEqual([waterId(batchB.id)]);
  expect(job(work(), 'water-all')).toBeUndefined();
  stale(batchBody);
});
