// Display only. Eligibility and payment are checked by the shared engine.
import { QUEST_BRANCH_REWARDS, QUEST_XP_REWARD } from '../../../../src/data/quests';
import type { FarmSave } from '../../../../src/domain/farm';
import { chapterQuest, chapterTwoProgress, storyOf, type StoryPath } from '../../../../src/domain/story';

const quest = chapterQuest(2);
if (!quest?.objectives?.length) throw new Error('Thiếu mục tiêu Q_CH2');
const { rewardGold, rewardGems, choiceEmpLabel, choicePragLabel } = quest;

export function chapterTwo(save: FarmSave, choice: StoryPath | null) {
  const story = storyOf(save);
  const { claimed, goals, done, lock, minLevel } = chapterTwoProgress(save);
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
