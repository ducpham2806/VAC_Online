import { expect, it } from 'vitest';
import { MUD_ITEM_ID, type FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Area = { at: number; after: number; board: {
  id: string; stocked: boolean; mature: boolean; cycles: number; matureAt: number | null;
}[] };
type Pond = Area & { mud: number; mudCap: number };
type Harvest<T extends Area> = T & { before: number; targetIds: string[]; qty: number; results: boolean[]; message: string };
type Inventory = { rice: number; fish: number; mudBuckets: number; wallet: number; stamina: number };
type Work = { gold: number; mud: number; xp: number; stamina: number; groups: { jobs: { id: string }[] }[] };
type WorkReceipt = Work & { ok: boolean; message: string };

it('KT-12 qua dispatcher P2: chỉ cá thu thành công tăng độ bùn; mở lại ao đầy rồi vét một lần', () => {
  const opts = { workFixture: true, fullStamina: true };
  let session = createFarmSession(opts);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const seed = snapshot();
  seed.save = {
    ...seed.save, pondMudCounter: 9, stamina: 3, staminaUpdatedAt: seed.now,
    level: 4, xp: 0,
    inventory: { ...seed.save.inventory, CROP_01: 3, AQUA_01: 5, [MUD_ITEM_ID]: 2 },
  };
  session = createFarmSession({ ...opts, persisted: seed });
  const request = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
    const result = session.dispatch(method, path, raw);
    expect(result.status).toBe(200);
    return result.payload as T;
  };
  const garden = () => request<Area>('GET', '/garden');
  const pond = () => request<Pond>('GET', '/pond');
  const inventory = () => request<Inventory>('GET', '/inventory');
  const work = () => request<Work>('GET', '/work');
  const harvest = <T extends Area>(area: 'garden' | 'pond', id: string) =>
    request<Harvest<T>>('POST', `/${area}/harvest`, JSON.stringify({ id }));
  const dredge = () => request<WorkReceipt>('POST', '/work/run', JSON.stringify({ id: 'dredge' }));
  const reopen = () => {
    const raw = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
    expect(session.serialize()).toBe(raw);
  };

  const initial = pond();
  const rice = garden().board.find(({ stocked, mature }) => stocked && mature);
  const waitingFish = initial.board.find(({ stocked, mature }) => stocked && !mature);
  if (!rice || !waitingFish || waitingFish.matureAt === null) throw new Error('Thiếu ô lúa chín và ô cá đang lớn.');
  expect(initial).toMatchObject({ mud: 9, mudCap: 10, after: 5 });
  expect(waitingFish.matureAt).toBeGreaterThan(initial.at);

  const riceHarvest = harvest<Area>('garden', rice.id);
  expect(riceHarvest).toMatchObject({ targetIds: [rice.id], results: [true], before: 3, qty: 2, after: 5 });
  expect(riceHarvest.board.find(({ id }) => id === rice.id)?.stocked).toBe(false);
  expect(pond()).toStrictEqual(initial);
  expect(inventory()).toMatchObject({ rice: 5, fish: 5, mudBuckets: 2, stamina: 3, wallet: seed.save.gold });
  expect(snapshot().save.xp).toBe(1);

  const beforeEarly = session.serialize();
  expect(harvest<Pond>('pond', waitingFish.id)).toMatchObject({
    targetIds: [waitingFish.id], results: [false], before: 5, qty: 0, after: 5, mud: 9,
  });
  expect(session.serialize()).toBe(beforeEarly);
  expect(pond()).toStrictEqual(initial);

  const due = request<Pond>('POST', '/pond/advance');
  expect(due).toMatchObject({ at: waitingFish.matureAt, mud: 9, mudCap: 10 });
  expect(due.board.find(({ id }) => id === waitingFish.id)?.mature).toBe(true);
  const net = harvest<Pond>('pond', waitingFish.id);
  expect(net).toMatchObject({
    at: waitingFish.matureAt, targetIds: [waitingFish.id], results: [true], before: 5, qty: 1, after: 6,
    mud: 10, mudCap: 10,
  });
  expect(net.board.find(({ id }) => id === waitingFish.id)).toMatchObject({
    stocked: true, mature: false, cycles: waitingFish.cycles - 1,
  });
  expect(net.board.filter(({ id }) => id !== waitingFish.id))
    .toStrictEqual(initial.board.filter(({ id }) => id !== waitingFish.id));
  expect(pond()).toMatchObject({ at: waitingFish.matureAt, after: 6, mud: 10, mudCap: 10, board: net.board });
  expect(inventory()).toMatchObject({ rice: 5, fish: 6, mudBuckets: 2, stamina: 3, wallet: seed.save.gold });
  expect(snapshot().save.xp).toBe(6);

  reopen();
  const beforeDredge = snapshot(), fullPond = pond(), fullInventory = inventory();
  expect(fullPond).toMatchObject({ mud: 10, after: 6 });
  expect(work().groups.flatMap(({ jobs }) => jobs).some(({ id }) => id === 'dredge')).toBe(true);
  const receipt = dredge();
  expect(receipt).toMatchObject({ ok: true, gold: seed.save.gold, mud: 5, stamina: 0, xp: 26 });
  expect(receipt.message).toContain('+3 Xô Bùn Phù Sa');
  expect(receipt.message).toContain('+20 XP');
  expect(pond()).toStrictEqual({ ...fullPond, mud: 0 });
  expect(inventory()).toStrictEqual({ ...fullInventory, mudBuckets: 5, stamina: 0 });
  expect(snapshot()).toStrictEqual({
    ...beforeDredge,
    save: {
      ...beforeDredge.save, pondMudCounter: 0, stamina: 0, xp: 26,
      inventory: { ...beforeDredge.save.inventory, [MUD_ITEM_ID]: 5 },
      counters: { ...beforeDredge.save.counters, DREDGE: (beforeDredge.save.counters?.DREDGE ?? 0) + 1 },
    },
  });

  // It's exhausted stamina, not an invented requirement for the pond to be full.
  const expectExhausted = () => {
    const raw = session.serialize();
    expect(dredge()).toMatchObject({ ok: false, stamina: 0, mud: 5, message: expect.stringContaining('Cần 3 Năng lượng') });
    expect(session.serialize()).toBe(raw);
  };
  expectExhausted();
  reopen();
  expectExhausted();
});
