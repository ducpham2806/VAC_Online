import { expect, it } from 'vitest';
import { MUD_ITEM_ID, type FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Work = { gold: number; mud: number; xp: number; stamina: number; groups: { jobs: { id: string }[] }[] };
type Receipt = Work & { ok: boolean; message: string };
type Garden = { board: { id: string; stocked: boolean; mature: boolean }[] };
type Inventory = { rice: number; mudBuckets: number; wallet: number; stamina: number };

it('GP-12 qua dispatcher: sau khi mở lại, bón đúng ô đã tưới và không dùng xô còn lại cho ô bên cạnh', () => {
  const opts = { workFixture: true, fullStamina: true };
  let session = createFarmSession(opts);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const seed = snapshot();
  const [neighbor, target] = seed.save.tiles.filter(({ zoneType }) => zoneType === 'LAND');
  if (!neighbor?.itemId || !target?.itemId || target.plantedAt === null || target.matureAt === null ||
      target.matureAt <= seed.now || target.watered || neighbor.watered) throw new Error('Thiếu hai ô lúa mẫu đang lớn.');
  // Put both rows into the same growing phase. Select the second row explicitly so
  // an accidental fallback to the first eligible row cannot pass this test.
  seed.save.tiles = seed.save.tiles.map((tile) => tile.id === neighbor.id
    ? { ...tile, plantedAt: target.plantedAt, matureAt: target.matureAt } : tile);
  seed.save.inventory = { ...seed.save.inventory, CROP_01: 3, [MUD_ITEM_ID]: 2 };
  seed.save.staminaUpdatedAt = seed.now;
  session = createFarmSession({ ...opts, persisted: seed });

  const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
    const result = session.dispatch(method, path, raw);
    expect(result.status).toBe(200);
    return result.payload as T;
  };
  const work = () => call<Work>('GET', '/work');
  const garden = () => call<Garden>('GET', '/garden');
  const inventory = () => call<Inventory>('GET', '/inventory');
  const post = (raw: string) => call<Receipt>('POST', '/work/run', raw);
  const has = (view: Work, id: string) => view.groups.some(({ jobs }) => jobs.some((job) => job.id === id));
  const mudTarget = `mud:${target.id}`, mudNeighbor = `mud:${neighbor.id}`;
  const cached = JSON.stringify({ id: mudTarget });
  const reopen = () => {
    const saved = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(saved) });
    expect(session.serialize()).toBe(saved);
  };

  for (const plot of [neighbor, target]) {
    const water = `water:${plot.id}`;
    expect(has(work(), water)).toBe(true);
    expect(post(JSON.stringify({ id: water }))).toMatchObject({ ok: true, mud: 2 });
  }
  reopen();
  const wet = snapshot();
  expect(wet.save.tiles.filter(({ id }) => id === target.id || id === neighbor.id)).toEqual(
    [neighbor, target].map(({ id }) => expect.objectContaining({
      id, itemId: 'CROP_01', watered: true, mudApplied: false, isGolden: false,
      matureAt: expect.any(Number),
    })),
  );
  expect(garden().board.filter(({ id }) => id === target.id || id === neighbor.id).every(({ mature }) => !mature)).toBe(true);
  expect(has(work(), mudTarget)).toBe(true);
  expect(has(work(), mudNeighbor)).toBe(true);

  // Work fixture has a deterministic Hoàng Kim branch, not production odds.
  const receipt = post(cached);
  expect(receipt).toMatchObject({
    ok: true, mud: 1, gold: wet.save.gold, xp: wet.save.xp, stamina: wet.save.stamina,
    message: expect.stringContaining('ĐỘT BIẾN HOÀNG KIM'),
  });
  const after = snapshot(), treated = after.save.tiles.find(({ id }) => id === target.id);
  if (!treated) throw new Error('Không thấy ô đã bón.');
  expect(treated).toMatchObject({ itemId: 'CROP_01', watered: true, mudApplied: true, isGolden: true });
  expect(treated.matureAt).not.toBeNull();
  expect(treated.matureAt).toBeLessThanOrEqual(wet.now);
  expect(after).toStrictEqual({
    ...wet, save: {
      ...wet.save,
      tiles: wet.save.tiles.map((tile) => tile.id === target.id
        ? { ...tile, mudApplied: true, isGolden: true, matureAt: treated.matureAt } : tile),
      inventory: { ...wet.save.inventory, [MUD_ITEM_ID]: 1 },
      counters: { ...wet.save.counters, APPLY_MUD: (wet.save.counters?.APPLY_MUD ?? 0) + 1 },
    },
  });
  const refuseRetarget = () => {
    const before = session.serialize(), view = work();
    expect(has(view, mudTarget)).toBe(false);
    expect(has(view, mudNeighbor)).toBe(true);
    expect(view.mud).toBe(1);
    expect(garden().board).toEqual([
      expect.objectContaining({ id: neighbor.id, stocked: true, mature: false }),
      expect.objectContaining({ id: target.id, stocked: true, mature: true }),
    ]);
    expect(inventory()).toMatchObject({ rice: 3, mudBuckets: 1, wallet: wet.save.gold, stamina: wet.save.stamina });
    expect(post(cached)).toMatchObject({ ...view, ok: false, message: expect.stringContaining('Việc đã đổi') });
    expect(session.serialize()).toBe(before);
  };
  refuseRetarget();
  reopen();
  refuseRetarget();
});
