import { expect, it } from 'vitest';
import { estateOf } from '../src/domain/estate';
import type { FarmSave } from '../src/domain/farm';
import { questProgress } from '../src/domain/quests';
import { chapterQuest, storyOf } from '../src/domain/story';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Work = {
  gold: number; gems: number; xp: number; claimed: number[];
  groups: { jobs: { id: string }[] }[];
};
type Receipt = Work & { ok: boolean; message: string };

// Preview scope only: update this test when Chapter 2 is intentionally released in the P2 Board.
it('TG-30 trong preview P2: nhận Chương 1, dữ liệu Chương 2 đã đủ nhưng chưa có lượt nhận', () => {
  const first = chapterQuest(1);
  const second = chapterQuest(2);
  if (!first?.objectives?.length || !second?.objectives?.length) throw new Error('Thiếu mục tiêu Gia Phả.');
  expect(second).toMatchObject({ id: 'Q_CH2', minLevel: 3 });
  expect(second.objectives.map(({ counter, target }) => [counter, target])).toEqual([
    ['DREDGE', 1], ['APPLY_MUD', 1],
  ]);

  const opts = { workFixture: true, fullStamina: true };
  let session = createFarmSession(opts);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const fixture = snapshot();
  fixture.save.level = Math.max(fixture.save.level, 3);
  fixture.save.staminaUpdatedAt = fixture.now;
  const estate = estateOf(fixture.save);
  fixture.save.estate = { ...estate, repaired: [...new Set([...estate.repaired, 'HOUSE' as const])] };
  fixture.save.counters = {
    ...fixture.save.counters,
    ...Object.fromEntries([...first.objectives, ...second.objectives].map(({ counter, target }) => [counter, target])),
  };
  session = createFarmSession({ ...opts, persisted: fixture });

  const work = (): Work => {
    const result = session.dispatch('GET', '/work', '');
    expect(result.status).toBe(200);
    return result.payload as Work;
  };
  const post = (raw: string): Receipt => {
    const result = session.dispatch('POST', '/work/run', raw);
    expect(result.status).toBe(200);
    return result.payload as Receipt;
  };
  const ids = (view: Work) => view.groups.flatMap(({ jobs }) => jobs.map(({ id }) => id));

  expect(ids(work())).toContain('path:EMP');
  expect(post(JSON.stringify({ id: 'path:EMP' })).ok).toBe(true);
  const beforeClaim = work();
  expect(beforeClaim.claimed).toEqual([]);
  expect(ids(beforeClaim)).toContain('chapter:1');
  expect(post(JSON.stringify({ id: 'chapter:1' }))).toMatchObject({
    ok: true, claimed: [1], gold: beforeClaim.gold + first.rewardGold, gems: beforeClaim.gems + first.rewardGems,
  });

  const bookmarked = JSON.stringify({ id: 'chapter:2' });
  const expectPreviewGate = () => {
    const original = session.serialize();
    const { save } = snapshot();
    expect(save.level).toBeGreaterThanOrEqual(second.minLevel);
    expect(estateOf(save).repaired).toContain('HOUSE');
    expect(storyOf(save)).toMatchObject({ path: 'EMP', claimed: [1] });
    expect(questProgress(second.objectives!, save.counters).map(({ done }) => done)).toEqual([true, true]);
    const view = work();
    expect(view.claimed).toEqual([1]);
    expect(ids(view)).not.toContain('chapter:1');
    expect(ids(view)).not.toContain('chapter:2');
    expect(post(bookmarked)).toMatchObject({ ...view, ok: false, message: expect.stringContaining('Việc đã đổi') });
    expect(work()).toStrictEqual(view);
    expect(session.serialize()).toBe(original);
  };
  expectPreviewGate();
  const after = session.serialize();
  session = createFarmSession({ ...opts, persisted: JSON.parse(after) });
  expect(session.serialize()).toBe(after);
  expectPreviewGate();
});
