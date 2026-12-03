import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import type { NpcId } from '../src/data/npcs';
import { emptyNpc, npcOf, vnDay } from '../src/domain/npc';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Work = { groups: { jobs: { id: string }[] }[]; npcPoints: Record<NpcId, number> };
type Receipt = Work & { ok: boolean; message: string };

it('GP-50 qua Bảng Việc: quà lúa dùng chung kho, mất lựa chọn khi hết và tặng được sau thu hoạch trong ngày', () => {
  const rice = 'CROP_01';
  const bacBay = 'BAC_BAY', coHuong = 'CO_HUONG';
  const bacGift = `gift:${bacBay}:${rice}`;
  const coGift = `gift:${coHuong}:${rice}`;
  const cachedCoPayload = JSON.stringify({ id: coGift });
  const options = { workFixture: true, fullStamina: true };
  let session = createFarmSession(options);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const seed = snapshot();
  const ready = seed.save.tiles.find((tile) => tile.itemId === rice && tile.matureAt === seed.now);
  if (!ready) throw new Error('Hồ sơ thử thiếu ô lúa đúng mốc chín.');
  seed.save.inventory = { ...seed.save.inventory, [rice]: 1, CROP_02: 3 };
  seed.save.staminaUpdatedAt = seed.now;
  session = createFarmSession({ ...options, persisted: seed });

  const get = <T>(path: string): T => {
    const response = session.dispatch('GET', path, '');
    expect(response.status).toBe(200);
    return response.payload as T;
  };
  const work = () => get<Work>('/work');
  const hasJob = (state: Work, id: string) => state.groups.some(({ jobs }) => jobs.some((job) => job.id === id));
  const inventory = () => get<{ rice: number }>('/inventory');
  const post = (payload: string): Receipt => {
    const response = session.dispatch('POST', '/work/run', payload);
    expect(response.status).toBe(200);
    return response.payload as Receipt;
  };
  const reopen = () => {
    const serialized = session.serialize();
    session = createFarmSession({ ...options, persisted: JSON.parse(serialized) });
    expect(session.serialize()).toBe(serialized);
  };
  const refused = (payload: string) => {
    const unchanged = session.serialize();
    const receipt = post(payload);
    expect(receipt).toMatchObject({ ok: false, message: expect.stringMatching(/\S/) });
    expect(receipt.npcPoints).toStrictEqual(work().npcPoints);
    expect(session.serialize()).toBe(unchanged);
  };
  const gift = (npc: NpcId, payload: string, points: number, knownLikes: string[]) => {
    const before = snapshot();
    const receipt = post(payload);
    expect(receipt).toMatchObject({ ok: true, message: expect.stringContaining(`+${points} ❤️`) });
    expect(snapshot()).toStrictEqual({
      ...before,
      save: {
        ...before.save,
        inventory: { ...before.save.inventory, [rice]: before.save.inventory[rice] - 1 },
        npcs: {
          ...before.save.npcs,
          [npc]: { ...emptyNpc(), points, giftDay: vnDay(seed.now), knownLikes },
        },
      },
    });
    expect(receipt.npcPoints).toStrictEqual(work().npcPoints);
    expect(receipt.npcPoints[npc]).toBe(points);
    expect(inventory().rice).toBe(before.save.inventory[rice] - 1);
    return receipt;
  };
  const expectEmpty = (state: Work) => {
    expect(hasJob(state, bacGift)).toBe(false);
    expect(hasJob(state, coGift)).toBe(false);
    expect(state.npcPoints).toStrictEqual({ [bacBay]: 80, [coHuong]: 0 });
    expect(inventory().rice).toBe(0);
    expect(npcOf(snapshot().save, coHuong).giftDay).toBe(-1);
  };

  const initial = work();
  expect(initial.npcPoints).toStrictEqual({ [bacBay]: 0, [coHuong]: 0 });
  expect(hasJob(initial, bacGift)).toBe(true);
  expect(hasJob(initial, coGift)).toBe(true);
  expect(inventory().rice).toBe(1);
  expectEmpty(gift(bacBay, JSON.stringify({ id: bacGift }), 80, [rice])); // KT-19: Bác Bảy likes rice.
  expectEmpty(work());
  refused(cachedCoPayload);
  reopen();
  expectEmpty(work());
  refused(cachedCoPayload);
  expectEmpty(work());

  const beforeHarvest = snapshot();
  const harvestId = `harvest:${ready.id}`;
  expect(hasJob(work(), harvestId)).toBe(true);
  const harvest = post(JSON.stringify({ id: harvestId }));
  expect(harvest).toMatchObject({ ok: true, message: expect.stringContaining('+2 vào Kho') });
  const refilled = snapshot();
  expect(refilled.now).toBe(seed.now);
  expect(refilled.save.inventory).toStrictEqual({ ...beforeHarvest.save.inventory, [rice]: 2 });
  expect(refilled.save.npcs).toStrictEqual(beforeHarvest.save.npcs);
  expect(refilled.save.tiles.find((tile) => tile.id === ready.id)?.itemId).toBeNull();
  expect(inventory().rice).toBe(2);
  expect(hasJob(harvest, coGift)).toBe(true);
  expect(hasJob(work(), coGift)).toBe(true);
  // Bác Bảy has already given his daily response. Do not require his offer to be visible at refill.
  gift(coHuong, cachedCoPayload, 30, []); // KT-19: neutral to Cô Hương, no discovered preference.
  expect(work().npcPoints).toStrictEqual({ [bacBay]: 80, [coHuong]: 30 });
  expect(inventory().rice).toBe(1);
  refused(cachedCoPayload);
  reopen();
  expect(work().npcPoints).toStrictEqual({ [bacBay]: 80, [coHuong]: 30 });
  expect(inventory().rice).toBe(1);
  refused(cachedCoPayload);
});
