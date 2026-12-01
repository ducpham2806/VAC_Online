import { expect, it } from 'vitest';
import { QUEST_BRANCH_REWARDS, QUEST_XP_REWARD } from '../src/data/quests';
import { estateOf } from '../src/domain/estate';
import type { FarmSave } from '../src/domain/farm';
import { applyXp } from '../src/domain/progression';
import { chapterQuest, storyOf } from '../src/domain/story';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type WorkView = {
  claimed: number[];
  gold: number;
  gems: number;
  xp: number;
  groups: { name: string; jobs: { id: string; label: string }[] }[];
};
type WorkReceipt = WorkView & { ok: boolean; message: string };
const pathId = (path: 'EMP' | 'PRAG') => `path:${path}`;
const claimId = 'chapter:1';
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());

it.each([
  ['EMP', 'PRAG'],
  ['PRAG', 'EMP'],
] as const)('TG-30 qua dispatcher: khóa nhánh %s và chỉ trả thưởng Chương 1 một lần', (path, other) => {
  const quest = chapterQuest(1);
  if (!quest?.objectives?.length) throw new Error('Thiếu dữ liệu mục tiêu Gia Phả Chương 1.');
  const goalCount = 2 + quest.objectives.length; // Chọn hướng, mục tiêu dữ liệu, sửa nhà.
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  seed.save.staminaUpdatedAt = seed.now;
  let session = createFarmSession({ ...opts, persisted: seed });

  const get = (): WorkView => {
    const out = session.dispatch('GET', '/work', '');
    expect(out.status).toBe(200);
    return out.payload as WorkView;
  };
  const post = (id: string): WorkReceipt => {
    const out = session.dispatch('POST', '/work/run', JSON.stringify({ id }));
    expect(out.status).toBe(200);
    return out.payload as WorkReceipt;
  };
  const chapterOneIds = new Set([pathId('EMP'), pathId('PRAG'), claimId]);
  const jobs = (view: WorkView) =>
    (view.groups.find(({ name }) => name === 'Gia Phả')?.jobs ?? []).filter(({ id }) => chapterOneIds.has(id));
  const expectNeutral = (id: string, reason: string) => {
    const original = session.serialize();
    const view = get();
    expect(post(id)).toMatchObject({ ...view, ok: false, message: expect.stringContaining(reason) });
    expect(session.serialize()).toBe(original);
    expect(get()).toEqual(view);
  };
  const reopen = () => {
    const original = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(original) });
    expect(session.serialize()).toBe(original);
  };

  expect(jobs(get()).map(({ id }) => id)).toEqual([pathId('EMP'), pathId('PRAG'), claimId]);
  expect(jobs(get()).find(({ id }) => id === claimId)?.label).toContain(`0/${goalCount} mục tiêu`);
  expectNeutral(claimId, 'Chưa xong');

  const beforeChoice = snapshot(session);
  const choice = post(pathId(path));
  expect(choice).toMatchObject({ ok: true, gold: beforeChoice.save.gold, claimed: [] });
  expect(jobs(choice).map(({ id }) => id)).toEqual([claimId]);
  expect(jobs(choice)[0].label).toContain(`1/${goalCount} mục tiêu`);
  expect(jobs(get())).toEqual(jobs(choice));
  expect(snapshot(session)).toStrictEqual({
    ...beforeChoice,
    save: { ...beforeChoice.save, story: { ...storyOf(beforeChoice.save), path } },
  });

  const expectStaleChoices = () => {
    expectNeutral(pathId(path), 'Việc đã đổi');
    expectNeutral(pathId(other), 'Việc đã đổi');
  };
  expectStaleChoices();
  expectNeutral(claimId, 'Chưa xong');
  reopen();
  expectStaleChoices();

  // Only seed the missing objective state; the actual claim still crosses /work/run.
  const ready = snapshot(session);
  const estate = estateOf(ready.save);
  ready.save.estate = { ...estate, repaired: [...estate.repaired, 'HOUSE'] };
  ready.save.counters = { ...ready.save.counters,
    ...Object.fromEntries(quest.objectives.map(({ counter, target }) => [counter, target])),
  };
  session = createFarmSession({ ...opts, persisted: ready });
  expect(jobs(get()).find(({ id }) => id === claimId)?.label).toContain(`${goalCount}/${goalCount} mục tiêu`);

  const before = snapshot(session);
  const branch = QUEST_BRANCH_REWARDS[path];
  const gold = before.save.gold + quest.rewardGold + branch.gold;
  const gems = before.save.gems + quest.rewardGems;
  const progress = applyXp(before.save.level, before.save.xp, QUEST_XP_REWARD);
  const receipt = post(claimId);
  expect(receipt).toMatchObject({
    ok: true, gold, gems, xp: progress.xp, claimed: [1], message: expect.stringContaining('Xong Chương 1'),
  });
  expect(jobs(receipt)).toEqual([]);
  expect(jobs(get())).toEqual(jobs(receipt));
  expect(get()).toMatchObject({ gold, gems, xp: progress.xp, claimed: [1] });
  expect(snapshot(session)).toStrictEqual({
    ...before,
    save: {
      ...before.save, gold, gems, level: progress.level, xp: progress.xp,
      fengShuiScore: before.save.fengShuiScore + branch.fengShui,
      story: { path, claimed: [1], neighbor: storyOf(before.save).neighbor + branch.neighbor },
    },
  });

  expectNeutral(claimId, 'Việc đã đổi');
  reopen();
  expectStaleChoices();
  expectNeutral(claimId, 'Việc đã đổi');
});
