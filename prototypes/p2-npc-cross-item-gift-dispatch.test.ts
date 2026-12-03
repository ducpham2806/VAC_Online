import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Work = { npcPoints: Record<'BAC_BAY' | 'CO_HUONG', number>; groups: { jobs: { id: string }[] }[] };
type Receipt = Work & { ok: boolean; message: string };
type Inventory = { eggs: number; rice: number; fish: number; wallet: number; stamina: number };
const npc = 'BAC_BAY', egg = 'ANI_01', rice = 'CROP_01';
const dayMs = 86_400_000, vnOffsetMs = 7 * 3_600_000;
const localDay = (now: number) => Math.floor((now + vnOffsetMs) / dayMs);

it('GP-50/KT-19 qua Bảng Việc: tặng trứng rồi không tặng được lúa cho cùng NPC trước nửa đêm Việt Nam', () => {
  const options = { workFixture: true, fullStamina: true };
  let session = createFarmSession(options);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const seed = snapshot();
  seed.now = (localDay(seed.now) + 1) * dayMs - vnOffsetMs - 1;
  seed.save.staminaUpdatedAt = seed.now;
  seed.save.inventory = { ...seed.save.inventory, [egg]: 1, [rice]: 2, AQUA_01: 3 };
  session = createFarmSession({ ...options, persisted: seed });

  const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
    const result = session.dispatch(method, path, raw);
    expect(result.status).toBe(200);
    return result.payload as T;
  };
  const work = () => call<Work>('GET', '/work');
  const inventory = () => call<Inventory>('GET', '/inventory');
  const post = (raw: string) => call<Receipt>('POST', '/work/run', raw);
  const eggId = `gift:${npc}:${egg}`, riceId = `gift:${npc}:${rice}`;
  const cached = JSON.stringify({ id: riceId });
  const has = (view: Work, id: string) => view.groups.some(({ jobs }) => jobs.some((candidate) => candidate.id === id));
  const reopen = () => {
    const raw = session.serialize();
    session = createFarmSession({ ...options, persisted: JSON.parse(raw) });
    expect(session.serialize()).toBe(raw);
  };
  const baseline = snapshot(), opening = work();
  expect(opening.npcPoints).toStrictEqual({ [npc]: 0, CO_HUONG: 0 });
  expect(has(opening, eggId)).toBe(true);
  expect(has(opening, riceId)).toBe(true);
  const openingInventory = inventory();
  expect(openingInventory).toMatchObject({ eggs: 1, rice: 2, fish: 3 });

  const neutral = { points: 30, giftDay: localDay(seed.now), talkDay: -1, knownLikes: [], knownDislikes: [], seenEvents: [] };
  expect(post(JSON.stringify({ id: eggId }))).toMatchObject({
    ok: true, message: expect.stringContaining('+30 ❤️'), npcPoints: { [npc]: 30, CO_HUONG: 0 },
  });
  expect(snapshot()).toStrictEqual({
    ...baseline, save: {
      ...baseline.save, inventory: { ...baseline.save.inventory, [egg]: 0 },
      npcs: { ...baseline.save.npcs, [npc]: neutral },
    },
  });
  expect(inventory()).toStrictEqual({ ...openingInventory, eggs: 0 });

  const refuseSameDay = () => {
    const before = session.serialize(), view = work(), stock = inventory();
    expect(stock).toMatchObject({ eggs: 0, rice: 2 });
    expect(view.npcPoints).toStrictEqual({ [npc]: 30, CO_HUONG: 0 });
    // Either current engine refusal or a future board that suppresses a capped offer.
    expect(post(cached)).toMatchObject({
      ...view, ok: false, message: expect.stringContaining(has(view, riceId) ? 'Hôm nay đã tặng' : 'Việc đã đổi'),
    });
    expect(session.serialize()).toBe(before);
    expect(inventory()).toStrictEqual(stock);
  };
  refuseSameDay();
  reopen();
  refuseSameDay();
  expect(snapshot().save.npcs?.[npc]).toStrictEqual(neutral);

  const midnight = seed.now + 1;
  expect(localDay(midnight)).toBe(localDay(seed.now) + 1);
  expect(Math.floor(midnight / dayMs)).toBe(Math.floor(seed.now / dayMs));
  const beforeNewDay = snapshot();
  session = createFarmSession({ ...options, persisted: { ...beforeNewDay, now: midnight } });
  expect(has(work(), riceId)).toBe(true);
  expect(post(cached)).toMatchObject({
    ok: true, message: expect.stringContaining('+80 ❤️'), npcPoints: { [npc]: 110, CO_HUONG: 0 },
  });
  const liked = { ...neutral, points: 110, giftDay: localDay(midnight), knownLikes: [rice] };
  expect(snapshot()).toStrictEqual({
    ...beforeNewDay, now: midnight, save: {
      ...beforeNewDay.save, staminaUpdatedAt: midnight,
      inventory: { ...beforeNewDay.save.inventory, [rice]: 1 },
      npcs: { ...beforeNewDay.save.npcs, [npc]: liked },
    },
  });
  reopen();
  expect(snapshot().save.npcs?.[npc]).toStrictEqual(liked);
  expect(work().npcPoints).toStrictEqual({ [npc]: 110, CO_HUONG: 0 });
  expect(inventory()).toStrictEqual({ ...openingInventory, eggs: 0, rice: 1 });
});
