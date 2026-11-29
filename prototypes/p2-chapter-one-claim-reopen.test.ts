import { expect, it } from "vitest";
import { QUEST_BRANCH_REWARDS, QUEST_XP_REWARD } from "../src/data/quests";
import { OBSTACLES, REPAIRS, estateOf } from "../src/domain/estate";
import type { FarmSave } from "../src/domain/farm";
import { applyXp } from "../src/domain/progression";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { chapterGoals, chapterQuest, storyOf } from "../src/domain/story";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave } from "../src/game/slice/sliceSave";

const at = SEASON_EPOCH_MS + 86_400_000;
const rice = "CROP_01";
const claimOne = { type: "CLAIM_CHAPTER", chapterNo: 1 };
const claimTwo = { type: "CLAIM_CHAPTER", chapterNo: 2 };
const choose = (path: "EMP" | "PRAG") => ({ type: "CHOOSE_PATH", path });
const repair = { type: "REPAIR", structureId: "HOUSE" };

function run(save: FarmSave, now: number, ...intents: unknown[]) {
  const actions = parseActions(JSON.parse(JSON.stringify(intents)));
  if (!actions) throw Error("Lô thao tác mẫu không đọc được.");
  return serverApply(JSON.parse(JSON.stringify(save)), actions, now, () => .5);
}

it.each([
  ["EMP", "PRAG", 0],
  ["PRAG", "EMP", 1],
] as const)("keeps the %s chapter choice and awards it once across reloads", (path, other, landIndex) => {
  const start = newSliceSave(at);
  const tile = start.tiles.filter(x => x.zoneType === "LAND")[landIndex];
  const treeSources = OBSTACLES.filter(x => x.kind === "TREE").slice(0, 2);
  const rock = OBSTACLES.find(x => x.kind === "ROCK");
  const quest = chapterQuest(1), next = chapterQuest(2);
  if (!tile || !rock || treeSources.length !== 2 || !quest || !next) throw Error("Thiếu dữ liệu điền trang/Gia Phả.");

  const selected = run(start, at, claimOne, choose(path), claimOne, choose(other), claimTwo);
  expect(selected.results.map(x => x.ok)).toEqual([false, true, false, false, false]);
  expect(selected.results[0]?.message).toContain("Bá Kiến");
  expect(selected.results[2]?.message).toContain("Tưới nước Giếng Làng");
  expect(selected.results[3]?.message).toContain("Đã trả lời");
  expect(selected.results[4]?.message).toContain("Chương này chưa mở");
  expect(selected.ledger).toEqual([]);
  expect(storyOf(selected.save)).toEqual({ path, claimed: [], neighbor: 0 });

  const seeded = run(selected.save, at,
    { type: "PLANT", itemId: rice, tileId: tile.id },
    { type: "WATER", tileId: tile.id }, claimOne,
    ...[...treeSources, rock].map(x => ({ type: "CLEAR", obstacleId: x.id })),
  );
  expect(seeded.results.map(x => x.ok)).toEqual([true, true, false, true, true, true]);
  expect(seeded.results[2]?.message).toContain("Thu hoạch Lúa Nước");
  const due = seeded.save.tiles.find(x => x.id === tile.id)?.matureAt;
  if (!due || due <= at) throw Error("Thiếu mốc lúa chín.");
  const harvest = { type: "HARVEST", tileId: tile.id };
  const early = run(seeded.save, due - 1, harvest, claimOne);
  expect(early.results.map(x => x.ok)).toEqual([false, false]);
  expect(early.ledger).toEqual([]);

  const ripe = run(early.save, due, harvest, claimOne);
  expect(ripe.results.map(x => x.ok)).toEqual([true, false]);
  expect(ripe.results[1]?.message).toContain("Sửa Nhà chính");
  const afterRepair = run(ripe.save, due, repair);
  expect(afterRepair.results.map(x => x.ok)).toEqual([true]);
  expect(estateOf(afterRepair.save).repaired).toContain("HOUSE");
  expect(chapterGoals(afterRepair.save, 1).every(x => x.done)).toBe(true);
  expect(storyOf(afterRepair.save)).toEqual({ path, claimed: [], neighbor: 0 });
  expect(afterRepair.save.fengShuiScore).toBe(ripe.save.fengShuiScore + REPAIRS.HOUSE.fengShui);

  const before = afterRepair.save;
  const branch = QUEST_BRANCH_REWARDS[path];
  const gold = quest.rewardGold + branch.gold;
  const finished = run(before, due, choose(other), claimOne, claimOne, claimTwo);
  expect(finished.results.map(x => x.ok)).toEqual([false, true, false, false]);
  expect(finished.results[2]?.message).toContain("Đã nhận thưởng");
  expect(finished.results[3]?.message).toContain("Chương này chưa mở");
  expect(finished.ledger).toEqual([
    { currency: "GOLD", delta: gold, balance_after: before.gold + gold, reason: "CLAIM_CHAPTER", ref: "CH1" },
    { currency: "GEM", delta: quest.rewardGems, balance_after: before.gems + quest.rewardGems, reason: "CLAIM_CHAPTER", ref: "CH1" },
  ]);
  const progress = applyXp(before.level, before.xp, QUEST_XP_REWARD);
  expect(finished.save).toMatchObject({
    gold: before.gold + gold, gems: before.gems + quest.rewardGems, level: progress.level, xp: progress.xp,
    fengShuiScore: before.fengShuiScore + branch.fengShui,
    story: { path, claimed: [1], neighbor: branch.neighbor },
  });
  expect(finished.save.inventory).toEqual(before.inventory);
  expect(finished.save.counters).toEqual(before.counters);

  // Chương 2 prerequisites are seeded only for the negative gate control, not recorded gameplay/acceptance.
  const ch2Ready: FarmSave = { ...finished.save, level: Math.max(finished.save.level, next.minLevel),
    counters: { ...finished.save.counters, [COUNTER.DREDGE]: 1, [COUNTER.APPLY_MUD]: 1 } };
  expect(chapterGoals(ch2Ready, 2).every(x => x.done)).toBe(true);
  const afterReopen = run(ch2Ready, due, claimTwo, claimOne, choose(other));
  expect(afterReopen.results.map(x => x.ok)).toEqual([false, false, false]);
  expect(afterReopen.results.map(x => x.message)).toEqual([
    expect.stringContaining("Chương này chưa mở"),
    expect.stringContaining("Đã nhận thưởng"),
    expect.stringContaining("Đã trả lời"),
  ]);
  expect(afterReopen.save).toEqual(ch2Ready);
  expect(afterReopen.ledger).toEqual([]);
});
