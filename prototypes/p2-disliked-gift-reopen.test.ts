import { expect, it } from 'vitest';
import { MAT_DA, OBSTACLES } from '../src/domain/estate';
import { emptyNpc, GIFT_POINTS, npcOf, vnDay } from '../src/domain/npc';
import type { FarmSave } from '../src/domain/farm';
import type { Action } from '../src/engine/applyActions';
import { serverApply } from '../src/engine/sliceServer';
import { newSliceSave } from '../src/game/slice/sliceSave';

const midnight = Date.parse('2026-11-30T00:00:00+07:00');
const yesterday = midnight - 86_400_001;
const before = midnight - 1;
const stoneGift: Action = { type: 'GIFT', npcId: 'CO_HUONG', itemId: MAT_DA };
const likedCrop = 'CROP_02';

function reopenAndAct(save: FarmSave, now: number, ...actions: Action[]) {
  return serverApply(JSON.parse(JSON.stringify(save)), actions, now, () => 0.5);
}

it.each([false, true])('remembers a disliked gift across local midnight (previous liked gift: %s)', likedBefore => {
  const rock = OBSTACLES.find(obstacle => obstacle.kind === 'ROCK');
  if (!rock) throw Error('Thiếu tảng đá trên điền trang.');
  const start = { ...newSliceSave(yesterday), inventory: { [likedCrop]: 1 } };
  const setup: Action[] = [{ type: 'CLEAR', obstacleId: rock.id }];
  if (likedBefore) setup.push({ ...stoneGift, itemId: likedCrop });
  const prepared = reopenAndAct(start, yesterday, ...setup);
  expect(prepared.results.map(result => result.ok)).toEqual(setup.map(() => true));
  const stones = prepared.save.inventory[MAT_DA];
  expect(stones).toBeGreaterThanOrEqual(2);
  const initialPoints = likedBefore ? GIFT_POINTS.LIKED : 0;
  const initialNpc = npcOf(prepared.save, 'CO_HUONG');
  expect(initialNpc).toMatchObject({ points: initialPoints, knownLikes: likedBefore ? [likedCrop] : [], knownDislikes: [] });

  const first = reopenAndAct(prepared.save, before, stoneGift);
  expect(first.results[0].ok).toBe(true);
  expect(first.ledger).toEqual([]);
  const points = Math.max(0, initialPoints + GIFT_POINTS.DISLIKED);
  const expectedNpc = { ...initialNpc, points, giftDay: vnDay(before), knownDislikes: [MAT_DA] };
  expect(npcOf(first.save, 'CO_HUONG')).toEqual(expectedNpc);
  expect(first.save.inventory[MAT_DA]).toBe(stones - 1);

  const retry = reopenAndAct(first.save, before, stoneGift);
  expect(retry.results[0].ok).toBe(false);
  expect(retry.save).toEqual(first.save);
  expect(retry.ledger).toEqual([]);

  const nextDay = reopenAndAct(retry.save, midnight, stoneGift);
  expect(nextDay.results[0].ok).toBe(true);
  expect(nextDay.ledger).toEqual([]);
  const restored = reopenAndAct(nextDay.save, midnight).save;
  expect(npcOf(restored, 'CO_HUONG')).toEqual({
    ...expectedNpc, points: Math.max(0, points + GIFT_POINTS.DISLIKED), giftDay: expectedNpc.giftDay + 1,
  });
  expect(restored.inventory[MAT_DA]).toBe(stones - 2);
  expect(npcOf(restored, 'BAC_BAY')).toEqual(emptyNpc());
});
