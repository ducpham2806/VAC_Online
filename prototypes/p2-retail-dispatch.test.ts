import { expect, it } from 'vitest';
import { findItem, type FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type WorkState = {
  gold: number;
  groups: { jobs: { id: string; label: string }[] }[];
};

type WorkReceipt = WorkState & { ok: boolean; message: string };
type Session = ReturnType<typeof createFarmSession>;
type Persisted = { save: FarmSave; now: number };
const snapshot = (session: Session): Persisted => JSON.parse(session.serialize());
const offer = (work: WorkState, id: string) =>
  work.groups.flatMap(({ jobs }) => jobs).find((job) => job.id === id);

it('bán lẻ P2: bán từng đơn vị theo giá hiện tại, từ chối việc cũ khi hết kho và giữ kết quả qua mở lại', () => {
  const rice = findItem('CROP_01');
  if (!rice || rice.baseSellGold <= 0) throw new Error('Thiếu giá bán lúa trong danh mục.');
  const id = `sell:${rice.id}`;
  const label = `Bán 1 ${rice.name} · ${rice.baseSellGold} vàng`;
  const opts = { workFixture: true, fullStamina: true };
  const starting = snapshot(createFarmSession(opts));
  starting.save.inventory = { ...starting.save.inventory, [rice.id]: 2, CROP_02: 1 };
  // Isolate sale effects from lazy stamina regeneration.
  starting.save.staminaUpdatedAt = starting.now;
  let session = createFarmSession({ ...opts, persisted: starting });
  const before = snapshot(session);
  expect(before.save.inventory[rice.id]).toBe(2);
  const getWork = () => {
    const result = session.dispatch('GET', '/work', '');
    expect(result.status).toBe(200);
    return result.payload as WorkState;
  };
  const getInventory = () => {
    const result = session.dispatch('GET', '/inventory', '');
    expect(result.status).toBe(200);
    return result.payload as { rice: number; wallet: number };
  };
  const sell = () => {
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };

  expect(offer(getWork(), id)).toMatchObject({ label });
  expect(getInventory()).toMatchObject({ rice: 2, wallet: before.save.gold });
  for (const remaining of [1, 0]) {
    const gold = before.save.gold + (2 - remaining) * rice.baseSellGold;
    const receipt = sell();
    expect(receipt).toMatchObject({
      ok: true,
      gold,
      message: expect.stringContaining(`+${rice.baseSellGold} 🪙`),
    });
    if (remaining > 0) expect(offer(receipt, id)).toMatchObject({ label });
    else expect(offer(receipt, id)).toBeUndefined();
    expect(getInventory()).toMatchObject({ rice: remaining, wallet: gold });
    expect(snapshot(session)).toStrictEqual({
      ...before,
      save: { ...before.save, gold, inventory: { ...before.save.inventory, [rice.id]: remaining } },
    });
  }

  const expectStaleOfferToBeNeutral = () => {
    const saved = session.serialize();
    const receipt = sell();
    expect(receipt).toMatchObject({
      ok: false,
      gold: before.save.gold + 2 * rice.baseSellGold,
      message: expect.stringContaining('Việc đã đổi'),
    });
    expect(offer(receipt, id)).toBeUndefined();
    expect(session.serialize()).toBe(saved);
  };
  expectStaleOfferToBeNeutral();

  const after = snapshot(session);
  session = createFarmSession({ ...opts, persisted: after });
  expect(snapshot(session)).toStrictEqual(after);
  expect(offer(getWork(), id)).toBeUndefined();
  expect(getInventory()).toMatchObject({ rice: 0, wallet: after.save.gold });
  expectStaleOfferToBeNeutral();
});
