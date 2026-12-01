import { expect, it } from 'vitest';
import { MUD_ITEM_ID, type FarmSave } from '../src/domain/farm';
import { COUNTER } from '../src/domain/quests';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type WorkView = { mud: number; gold: number; stamina: number; xp: number; groups: { jobs: { id: string }[] }[] };
type WorkReceipt = WorkView & { ok: boolean; message: string };
type PondView = { mud: number; mudCap: number; after: number };
type Inventory = { mudBuckets: number; fish: number; wallet: number; stamina: number };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());

it('KT-12 qua dispatcher: ao đầy đòi đúng 3 thể lực, cộng 3 Bùn và 20 XP chỉ một lượt ở thời điểm thử', () => {
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  seed.save = {
    ...seed.save,
    level: 4, xp: 470, // 480 XP to reach level 5: +20 should cross with 10 XP left.
    stamina: 2, staminaUpdatedAt: seed.now, pondMudCounter: 10,
    inventory: { ...seed.save.inventory, AQUA_01: 5, [MUD_ITEM_ID]: 2 },
    counters: { ...seed.save.counters, [COUNTER.DREDGE]: 2 },
  };
  let session = createFarmSession({ ...opts, persisted: seed });

  const get = <View>(path: string): View => {
    const result = session.dispatch('GET', path, '');
    expect(result.status).toBe(200);
    return result.payload as View;
  };
  const work = () => get<WorkView>('/work');
  const pond = () => get<PondView>('/pond');
  const inventory = () => get<Inventory>('/inventory');
  const dredge = () => {
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id: 'dredge' }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };
  const expectDenied = () => {
    const before = session.serialize();
    const workBefore = work(), pondBefore = pond(), inventoryBefore = inventory();
    expect(dredge()).toMatchObject({
      ...workBefore, ok: false, message: expect.stringContaining('Cần 3 Năng lượng'),
    });
    expect(session.serialize()).toBe(before);
    expect(work()).toEqual(workBefore);
    expect(pond()).toEqual(pondBefore);
    expect(inventory()).toEqual(inventoryBefore);
  };

  expect(work().groups.flatMap(({ jobs }) => jobs).some(({ id }) => id === 'dredge')).toBe(true);
  expect(work()).toMatchObject({ mud: 2, stamina: 2, xp: 470 });
  expect(pond()).toMatchObject({ mud: 10, mudCap: 10, after: 5 });
  expect(inventory()).toMatchObject({ mudBuckets: 2, fish: 5, stamina: 2 });
  expectDenied();

  // Restore the same fictitious state with only one additional stamina.
  const funded = snapshot(session);
  funded.save.stamina = 3;
  session = createFarmSession({ ...opts, persisted: funded });
  expect(snapshot(session)).toStrictEqual(funded);
  const before = snapshot(session);
  const fullPond = pond();
  const receipt = dredge();
  expect(receipt).toMatchObject({ ok: true, mud: 5, stamina: 0, gold: before.save.gold, xp: 10 });
  expect(receipt.message).toContain('-3 ⚡');
  expect(receipt.message).toContain('+3 Xô Bùn Phù Sa');
  expect(receipt.message).toContain('+20 XP');
  expect(pond()).toEqual({ ...fullPond, mud: 0 });
  expect(inventory()).toMatchObject({ mudBuckets: 5, fish: 5, wallet: before.save.gold, stamina: 0 });
  expect(snapshot(session)).toStrictEqual({
    ...before, save: {
      ...before.save,
      level: 5, xp: 10, stamina: 0, pondMudCounter: 0,
      inventory: { ...before.save.inventory, [MUD_ITEM_ID]: 5 },
      counters: { ...before.save.counters, [COUNTER.DREDGE]: 3 },
    },
  });

  // The reason is exhausted stamina, not a new rule about an empty mud pool.
  expectDenied();
  const accepted = session.serialize();
  session = createFarmSession({ ...opts, persisted: JSON.parse(accepted) });
  expect(session.serialize()).toBe(accepted);
  expectDenied();
});
