import { expect, it } from 'vitest';
import { NPCS, type NpcId } from '../src/data/npcs';
import type { FarmSave } from '../src/domain/farm';
import { emptyNpc, npcOf, vnDay } from '../src/domain/npc';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

const npc = 'BAC_BAY', other = 'CO_HUONG', rice = 'CROP_01';
const dayMs = 86_400_000, vnOffsetMs = 7 * 3_600_000;
const talkPoints = 20, likedGiftPoints = 80; // GP-50 / KT-19.
type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type WorkState = { npcPoints: Record<NpcId, number> };
type WorkReceipt = WorkState & { ok: boolean; message: string };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());

it.each([
  ['talk', 'gift'],
  ['gift', 'talk'],
] as const)('GP-50 qua dispatcher: %s và %s có lượt riêng, giữ giới hạn trong ngày khi mở lại', (first, second) => {
  expect(NPCS[npc].likes).toContain(rice);
  const options = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(options));
  seed.now = (vnDay(seed.now) + 1) * dayMs - vnOffsetMs - 1;
  seed.save.staminaUpdatedAt = seed.now;
  seed.save.inventory = { ...seed.save.inventory, [rice]: 2, CROP_02: 3 };
  let session = createFarmSession({ ...options, persisted: seed });

  const get = <T>(path: string): T => {
    const result = session.dispatch('GET', path, '');
    expect(result.status).toBe(200);
    return result.payload as T;
  };
  const post = (action: 'talk' | 'gift'): WorkReceipt => {
    const id = action === 'talk' ? `talk:${npc}` : `gift:${npc}:${rice}`;
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };

  const baseline = snapshot(session);
  expect(npcOf(baseline.save, npc)).toEqual(emptyNpc());
  expect(get<WorkState>('/work').npcPoints[npc]).toBe(0);
  expect(get<{ rice: number }>('/inventory').rice).toBe(2);
  let expectedNpc = emptyNpc();
  let expectedRice = 2;
  const expectReadouts = (receipt?: WorkReceipt) => {
    expect(get<WorkState>('/work').npcPoints).toMatchObject({ [npc]: expectedNpc.points, [other]: 0 });
    expect(get<{ rice: number }>('/inventory').rice).toBe(expectedRice);
    if (receipt) expect(receipt.npcPoints).toEqual(get<WorkState>('/work').npcPoints);
  };
  const expectRepeated = (action: 'talk' | 'gift') => {
    const unchanged = session.serialize();
    const again = post(action);
    if (action === 'talk') {
      // A repeated greeting is valid dialogue, not another award.
      expect(again).toMatchObject({ ok: true, message: expect.stringContaining(NPCS[npc].name) });
      expect(again.message).not.toContain(`+${talkPoints} ❤️`);
    } else {
      // Do not require the stale offer to be shown or its rejection to have a fixed string.
      expect(expectedRice).toBeGreaterThan(0);
      expect(again).toMatchObject({ ok: false, message: expect.stringMatching(/\S/) });
    }
    expect(session.serialize()).toBe(unchanged);
    expectReadouts(again);
  };

  const expectAccepted = (action: 'talk' | 'gift', now: number) => {
    const day = vnDay(now);
    const receipt = post(action);
    const gain = action === 'talk' ? talkPoints : likedGiftPoints;
    expect(receipt).toMatchObject({ ok: true, message: expect.stringContaining(`+${gain} ❤️`) });
    expectedNpc = action === 'talk'
      ? { ...expectedNpc, points: expectedNpc.points + gain, talkDay: day }
      : { ...expectedNpc, points: expectedNpc.points + gain, giftDay: day, knownLikes: [rice] };
    if (action === 'gift') expectedRice--;
    expect(snapshot(session)).toStrictEqual({
      ...baseline,
      now,
      save: {
        ...baseline.save,
        staminaUpdatedAt: now,
        npcs: { ...baseline.save.npcs, [npc]: expectedNpc },
        inventory: { ...baseline.save.inventory, [rice]: expectedRice },
      },
    });
    expectReadouts(receipt);
  };
  for (const action of [first, second]) {
    expectAccepted(action, baseline.now);
    expectRepeated(action);
  }

  const after = snapshot(session);
  session = createFarmSession({ ...options, persisted: after });
  expect(snapshot(session)).toStrictEqual(after);
  expectReadouts();
  expectRepeated('talk');
  expectRepeated('gift');

  if (first === 'talk') {
    // Advance the restored fixture by one millisecond, across VN but not UTC midnight.
    const midnight = after.now + 1;
    expect(vnDay(midnight)).toBe(vnDay(after.now) + 1);
    expect(Math.floor(midnight / dayMs)).toBe(Math.floor(after.now / dayMs));
    session = createFarmSession({ ...options, persisted: { ...after, now: midnight } });
    expectReadouts();
    expectAccepted('talk', midnight);
    expectAccepted('gift', midnight);
    expect(expectedNpc.points).toBe(200);
    expect(expectedRice).toBe(0);
  }
});
