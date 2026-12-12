// Local P2 experiment only. Neither SLICE_CHAPTERS nor serverApply is extended.
import { QUEST_BRANCH_REWARDS, QUEST_XP_REWARD } from '../../../../src/data/quests';
import type { FarmSave } from '../../../../src/domain/farm';
import { applyXp } from '../../../../src/domain/progression';
import { questProgress } from '../../../../src/domain/quests';
import { chapterQuest, storyOf, type StoryPath } from '../../../../src/domain/story';

const quest = chapterQuest(2);
if (!quest?.objectives?.length) throw new Error('Thiếu mục tiêu Q_CH2');
const { objectives, minLevel, rewardGold, rewardGems, choiceEmpLabel, choicePragLabel } = quest;

export function chapterTwo(save: FarmSave, choice: StoryPath | null) {
  const story = storyOf(save);
  const claimed = story.claimed.includes(2);
  const goals = questProgress(objectives, save.counters);
  const done = goals.filter(goal => goal.done).length;
  const lock = !story.claimed.includes(1) ? 'Cần nhận Chương 1'
    : save.level < minLevel ? 'Cần đạt cấp ' + minLevel
    : done < goals.length ? 'Chưa đủ mục tiêu' : '';
  const state = { level: save.level, minLevel, choice, claimed, goals, done, lock,
    neighbor: story.neighbor, fengShui: save.fengShuiScore };
  const jobs: {id: string; label: string}[] = [];
  if (!claimed && !lock) {
    if (!choice) {
      jobs.push({ id: 'path:2:EMP', label: choiceEmpLabel }, { id: 'path:2:PRAG', label: choicePragLabel });
    } else {
      const gold = rewardGold + QUEST_BRANCH_REWARDS[choice].gold;
      jobs.push({ id: 'chapter:2', label: `Nhận Chương 2 · ${gold} vàng · ${rewardGems} ngọc · ${QUEST_XP_REWARD} XP` });
    }
  }
  return { state, jobs };
}

export function runChapterTwo(save: FarmSave, choice: StoryPath | null, id: string) {
  const { state, jobs } = chapterTwo(save, choice);
  if (!jobs.some(job => job.id === id)) {
    const reason = state.claimed ? 'Đã nhận Chương 2' : state.lock ||
      (choice ? 'Đã chọn hướng Chương 2' : 'Cần chọn hướng Chương 2');
    return { ok: false, save, choice, message: reason };
  }
  if (id !== 'chapter:2') {
    const path: StoryPath = id === 'path:2:EMP' ? 'EMP' : 'PRAG';
    return { ok: true, save, choice: path, message: 'Đã chọn hướng Chương 2. Có thể nhận thưởng.' };
  }
  if (!choice) throw new Error('Thiếu lựa chọn Chương 2');
  const branch = QUEST_BRANCH_REWARDS[choice];
  const story = storyOf(save);
  const { level, xp } = applyXp(save.level, save.xp, QUEST_XP_REWARD);
  const gold = rewardGold + branch.gold;
  return {
    ok: true, choice,
    save: { ...save, level, xp, gold: save.gold + gold, gems: save.gems + rewardGems,
      fengShuiScore: save.fengShuiScore + branch.fengShui,
      story: { ...story, neighbor: story.neighbor + branch.neighbor, claimed: [...story.claimed, 2] } },
    message: `Chương 2 · +${gold} vàng · +${rewardGems} ngọc · +${QUEST_XP_REWARD} XP · +${branch.fengShui} Phong Thủy · +${branch.neighbor} Nghĩa Xóm`,
  };
}
