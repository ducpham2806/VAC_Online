import { expect, it } from 'vitest';
import { estateOf, MAT_DA, REPAIRS } from '../src/domain/estate';
import { WATER_TIME_CUT, type FarmSave } from '../src/domain/farm';
import { COUNTER } from '../src/domain/quests';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type Job = { id: string; label: string; confirm?: string };
type WorkView = { gold: number; stamina: number; groups: { jobs: Job[] }[] };
type WorkReceipt = WorkView & { ok: boolean; message: string };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());
const jobs = (view: WorkView) => view.groups.flatMap(({ jobs }) => jobs);
const findJob = (view: WorkView, id: string) => jobs(view).find((job) => job.id === id);
const waterIds = (view: WorkView) => jobs(view).map(({ id }) => id).filter((id) => id.startsWith('water:')).sort();

it('GP-14 qua dispatcher: sửa Giếng mở tưới đúng hai ô đang lớn, không tốn tài nguyên hay tưới lặp', () => {
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  const [mature, dryA, dryB, wet] = seed.save.tiles.filter((tile) => tile.zoneType === 'LAND');
  if (!mature?.itemId || mature.matureAt !== seed.now || !dryA?.itemId || dryA.plantedAt === null ||
      dryA.matureAt === null || dryA.matureAt <= seed.now || dryA.watered || !dryB || !wet) {
    throw new Error('Hồ sơ mẫu cần một ô vừa chín, một ô lúa khô đang lớn và hai ô trống.');
  }
  const dryIds = [dryA.id, dryB.id];
  const expectedWaterIds = dryIds.map((id) => `water:${id}`).sort();
  const crop = {
    itemId: dryA.itemId, plantedAt: dryA.plantedAt, matureAt: dryA.matureAt,
    totalYield: dryA.totalYield, remainingYield: dryA.remainingYield, harvestsLeft: dryA.harvestsLeft,
  };
  seed.save.tiles = seed.save.tiles.map((tile) => {
    if (tile.id === dryB.id) return {
      ...tile, ...crop, plantedAt: crop.plantedAt - 5000, matureAt: crop.matureAt - 5000,
    };
    return tile.id === wet.id ? {
      ...tile, ...crop, watered: true,
      matureAt: crop.matureAt - Math.floor((crop.matureAt - seed.now) * WATER_TIME_CUT),
    } : tile;
  });
  seed.save.counters = { ...seed.save.counters, [COUNTER.WATER]: 1 };
  seed.save.staminaUpdatedAt = seed.now;
  let session = createFarmSession({ ...opts, persisted: seed });

  const get = (): WorkView => {
    const result = session.dispatch('GET', '/work', '');
    expect(result.status).toBe(200);
    return result.payload as WorkView;
  };
  const post = (id: string, confirmed = false): WorkReceipt => {
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id, confirmed }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };
  const expectStale = () => {
    const start = session.serialize();
    const view = get();
    expect(findJob(view, 'water-all')).toBeUndefined();
    expect(post('water-all')).toMatchObject({ ...view, ok: false, message: expect.stringContaining('Việc đã đổi') });
    expect(session.serialize()).toBe(start);
  };

  expect(estateOf(snapshot(session).save).repaired).not.toContain('WELL');
  expect(waterIds(get())).toEqual(expectedWaterIds);
  expectStale();

  const beforeRepair = snapshot(session);
  expect(findJob(get(), 'repair:WELL')?.confirm).toContain('Chi phí');
  const repair = post('repair:WELL', true);
  expect(repair).toMatchObject({ ok: true, gold: beforeRepair.save.gold - REPAIRS.WELL.gold, stamina: beforeRepair.save.stamina });
  expect(findJob(repair, 'repair:WELL')).toBeUndefined();
  expect(findJob(repair, 'water-all')?.label).toContain('2 ô');
  expect(findJob(get(), 'water-all')).toEqual(findJob(repair, 'water-all'));
  expect(waterIds(get())).toEqual(expectedWaterIds);
  const before = snapshot(session);
  expect(estateOf(before.save).repaired).toContain('WELL');
  expect(before.save.inventory[MAT_DA]).toBe(beforeRepair.save.inventory[MAT_DA] - (REPAIRS.WELL.mats[MAT_DA] ?? 0));
  expect(before.save.tiles).toStrictEqual(beforeRepair.save.tiles);

  const receipt = post('water-all');
  expect(receipt).toMatchObject({
    ok: true, message: expect.stringContaining('Đã tưới 2/2 ô'),
    gold: before.save.gold, stamina: before.save.stamina,
  });
  expect(waterIds(receipt)).toEqual([]);
  expect(waterIds(get())).toEqual([]);
  const after = snapshot(session);
  expect(after).toStrictEqual({
    ...before, save: {
      ...before.save,
      counters: { ...before.save.counters, [COUNTER.WATER]: (before.save.counters?.[COUNTER.WATER] ?? 0) + 2 },
      tiles: before.save.tiles.map((tile) => {
        if (!dryIds.includes(tile.id)) return tile;
        if (tile.matureAt === null) throw new Error('Ô thử tưới thiếu thời điểm chín.');
        return {
          ...tile, watered: true,
          matureAt: tile.matureAt - Math.floor((tile.matureAt - before.now) * WATER_TIME_CUT),
        };
      }),
    },
  });

  expectStale();
  const accepted = session.serialize();
  session = createFarmSession({ ...opts, persisted: JSON.parse(accepted) });
  expect(session.serialize()).toBe(accepted);
  expectStale();
});
