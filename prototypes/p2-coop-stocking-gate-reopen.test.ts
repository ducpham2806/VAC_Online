import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type Job = { id: string; confirm?: string };
type WorkView = { fields: number; gold: number; stamina: number; groups: { jobs: Job[] }[] };
type Receipt = WorkView & { ok: boolean; message: string };
type CoopView = { board: { id: string; stocked: boolean; mature: boolean; matureAt: number | null }[] };
type InventoryView = { wallet: number; stamina: number; wood: number; eggs: number };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());
const sortedTiles = (state: Snapshot): Snapshot => ({
  ...state, save: { ...state.save, tiles: [...state.save.tiles].sort((a, b) => a.id.localeCompare(b.id)) },
});

it('GP-13/14 qua dispatcher: chỉ thả Gà Ri sau khi sửa Chuồng, mở lại hồ sơ và trả tiền đúng một lần', () => {
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  seed.save = {
    ...seed.save, gold: 500, staminaUpdatedAt: seed.now,
    inventory: { ...seed.save.inventory, MAT_GO: 8, ANI_01: 2 },
  };
  let session = createFarmSession({ ...opts, persisted: seed });

  const ids = ['P20_13', 'P21_13', 'P20_14', 'P21_14']; // The four authored KT-21 coop positions.
  const target = ids[0], stockId = `plant:${target}`;
  const stockBody = JSON.stringify({ id: stockId }); // Replay exactly the same intent on all attempts.
  const get = <View>(path: string): View => {
    const result = session.dispatch('GET', path, '');
    expect(result.status).toBe(200);
    return result.payload as View;
  };
  const work = () => get<WorkView>('/work');
  const coop = () => get<CoopView>('/coop');
  const inventory = () => get<InventoryView>('/inventory');
  const job = (id: string, view = work()) => view.groups.flatMap(({ jobs }) => jobs).find((candidate) => candidate.id === id);
  const post = (raw: string): Receipt => {
    const result = session.dispatch('POST', '/work/run', raw);
    expect(result.status).toBe(200);
    return result.payload as Receipt;
  };
  const expectRejected = () => {
    const before = session.serialize();
    const view = work(), pen = coop(), stock = inventory();
    expect(job(stockId, view)).toBeUndefined();
    expect(post(stockBody)).toMatchObject({ ...view, ok: false, message: expect.stringContaining('Việc đã đổi') });
    expect(session.serialize()).toBe(before);
    expect(coop()).toEqual(pen);
    expect(inventory()).toEqual(stock);
  };

  const before = snapshot(session);
  expect(before.save.tiles.filter(({ id }) => ids.includes(id))).toEqual([]);
  expect(inventory()).toMatchObject({ wallet: 500, wood: 8, eggs: 2 });
  expectRejected();

  expect(job('repair:COOP')?.confirm).toContain('Chi phí');
  const repaired = post(JSON.stringify({ id: 'repair:COOP', confirmed: true }));
  expect(repaired).toMatchObject({ ok: true, gold: 100, stamina: before.save.stamina });
  expect(job('repair:COOP', repaired)).toBeUndefined();
  for (const id of ids) expect(job(`plant:${id}`, repaired)).toBeDefined();
  const fixed = snapshot(session);
  expect(fixed.save).toMatchObject({
    estate: { repaired: ['COOP'] }, gold: 100,
    stamina: before.save.stamina, fengShuiScore: before.save.fengShuiScore + 30,
  });
  expect(fixed.save.inventory).toStrictEqual({ ...before.save.inventory, MAT_GO: 2 });
  const openTiles = fixed.save.tiles.filter((tile) => ids.includes(tile.id));
  expect(openTiles.map(({ id }) => id).sort()).toEqual([...ids].sort());
  for (const tile of openTiles) expect(tile).toMatchObject({ zoneType: 'COOP', itemId: null, matureAt: null });
  expect(fixed.save.tiles.filter((tile) => !ids.includes(tile.id))).toStrictEqual(before.save.tiles);

  session = createFarmSession({ ...opts, persisted: JSON.parse(session.serialize()) });
  // Save reconciliation may reorder the tile array, but not any tile contents.
  expect(sortedTiles(snapshot(session))).toStrictEqual(sortedTiles(fixed));
  expect(job(stockId)).toBeDefined();
  const available = snapshot(session);
  const bought = post(stockBody);
  expect(bought).toMatchObject({
    ok: true, gold: 60, stamina: available.save.stamina,
    message: expect.stringContaining('(-40 🪙)'),
  });
  expect(job(stockId, bought)).toBeUndefined();
  const occupied = snapshot(session);
  expect(occupied.save.tiles.find((tile) => tile.id === target)).toMatchObject({
    zoneType: 'COOP', itemId: 'ANI_01', plantedAt: occupied.now,
    matureAt: occupied.now + 900_000, harvestsLeft: 5,
  });
  expect(occupied.save.tiles.filter((tile) => tile.id !== target)).toStrictEqual(available.save.tiles.filter((tile) => tile.id !== target));
  expect(occupied.save.inventory).toStrictEqual(available.save.inventory);
  expect(coop().board.find(({ id }) => id === target)).toMatchObject({ stocked: true, mature: false });
  expect(inventory()).toMatchObject({ wallet: 60, stamina: available.save.stamina, wood: 2, eggs: 2 });

  // Still funded for another hen; the occupied target, not lack of coins, blocks this replay.
  expectRejected();
  const checkpoint = session.serialize();
  session = createFarmSession({ ...opts, persisted: JSON.parse(checkpoint) });
  expect(session.serialize()).toBe(checkpoint);
  expectRejected();
});
