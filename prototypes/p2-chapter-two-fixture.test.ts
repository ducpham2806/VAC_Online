import { expect, it } from 'vitest';
import { applyXp, xpToNext } from '../src/domain/progression';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

const trial = { chapter2Fixture: true };
const opening = ['repair:HOUSE', 'path:EMP', 'water:P6_7', 'harvest:P5_7', 'chapter:1'];
const mud = ['plant:P7_7:CROP_01', 'dredge', 'mud:P7_7'];
function setup() {
  let farm = createFarmSession(trial);
  const saved = () => JSON.parse(farm.serialize());
  const reopen = (persisted = saved()) => { farm = createFarmSession({ ...trial, persisted }); };
  const run = (id: string) => farm.dispatch('POST', '/work/run', JSON.stringify({ id, confirmed: true })).payload;
  const accept = (ids: string[]) => ids.forEach(id => expect(run(id), id).toMatchObject({ ok: true }));
  const deny = (id: string) => {
    const before = farm.serialize();
    expect(run(id), id).toMatchObject({ ok: false });
    expect(farm.serialize()).toBe(before);
  };
  return { saved, reopen, run, accept, deny };
}

it('Gia Phả · đếm theo hành động thành công, giới hạn 1 mỗi mục và giữ qua mở lại', () => {
  const { accept, run, reopen, deny } = setup();
  accept(opening);
  expect(run(mud[0])).toMatchObject({ chapter2: { done: 0 } });
  deny('chapter:2');
  expect(run(mud[1])).toMatchObject({ chapter2: { done: 1, goals: [{ have: 1 }, { have: 0 }] } });
  reopen();
  deny('path:2:EMP');
  expect(run(mud[2])).toMatchObject({ chapter2: { done: 2, goals: [{ have: 1 }, { have: 1 }] } });
  deny('mud:P7_7');
  deny('chapter:2');
  deny('path:2:INVALID');
});

it('Đủ hai mục tiêu trước Chương 1 vẫn khóa, sau nhận kiểm cấp và kiểm lại lúc trả thưởng', () => {
  const { accept, saved, reopen, deny, run } = setup();
  accept(mud);
  deny('path:2:EMP');
  deny('chapter:2');
  accept(opening);
  const data = saved();
  data.save.level = 2;
  reopen(data);
  deny('path:2:PRAG');
  deny('chapter:2');
  data.save.level = 3;
  reopen(data);
  expect(run('path:2:PRAG')).toMatchObject({ ok: true, chapter2: { done: 2 } });
  const chosen = saved();
  chosen.save.level = 2;
  reopen(chosen);
  deny('chapter:2');
  chosen.save.level = 3;
  chosen.save.counters.APPLY_MUD = 0;
  reopen(chosen);
  deny('chapter:2');
  chosen.save.counters.APPLY_MUD = 2;
  chosen.save.story.claimed = [];
  reopen(chosen);
  deny('chapter:2');
});

it.each([['EMP', 900, 30, 3], ['PRAG', 1250, 10, 1]] as const)(
  'Chương 2 · %s trả đúng một lần kể cả qua mốc lên cấp', (choice, gold, feng, neighbor) => {
    const { saved, reopen, accept, deny, run } = setup();
    accept([...opening, ...mud]);
    const data = saved();
    data.save.level = 3;
    data.save.xp = xpToNext(3) - 1;
    reopen(data);
    const before = saved().save;
    accept(['path:2:' + choice]);
    expect(saved().save).toEqual(before);
    reopen();
    deny('path:2:EMP');
    deny('path:2:PRAG');
    expect(run('chapter:2')).toMatchObject({ ok: true, chapter2: { choice, claimed: true } });
    const { level, xp } = applyXp(3, before.xp, 100);
    expect(saved().save).toEqual({ ...before, level, xp, gold: before.gold + gold, gems: before.gems + 20,
      fengShuiScore: before.fengShuiScore + feng,
      story: { ...before.story, path: 'EMP', claimed: [1, 2], neighbor: before.story.neighbor + neighbor } });
    deny('chapter:2');
    reopen();
    deny('chapter:2');
    deny('path:2:EMP');
    deny('chapter:3');
  });

it('Hai hồ sơ từ chối bản lưu của nhau, dữ liệu POST không bật được chế độ thử', () => {
  const { saved, accept } = setup();
  accept([...opening, ...mud, 'path:2:EMP', 'chapter:2']);
  const regular = createFarmSession({ workFixture: true, persisted: saved() });
  expect(regular.serialize()).toBe(createFarmSession({ workFixture: true }).serialize());
  for (const id of ['path:2:EMP', 'chapter:2']) {
    expect(regular.dispatch('POST', '/work/run', JSON.stringify({ id, chapter2Fixture: true })).payload)
      .toMatchObject({ ok: false, claimed: [] });
  }
  regular.dispatch('POST', '/work/run', JSON.stringify({ id: 'path:PRAG' }));
  expect(createFarmSession({ ...trial, persisted: JSON.parse(regular.serialize()) }).serialize())
    .toBe(createFarmSession(trial).serialize());
});
