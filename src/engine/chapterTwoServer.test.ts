import { expect, it } from 'vitest';
import { createFarmSession } from '../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';
import { applyChapterTwoBatch, loadChapterTwoSave, parseActions, serverApply } from './sliceServer';
import type { FarmSave } from '../domain/farm';

function start() {
  const session = createFarmSession({ chapter2Fixture: true });
  for (const id of ['repair:HOUSE', 'path:EMP', 'water:P6_7', 'harvest:P5_7', 'chapter:1', 'plant:P7_7:CROP_01']) {
    expect(session.dispatch('POST', '/work/run', JSON.stringify({ id, confirmed: true })).payload).toMatchObject({ ok: true });
  }
  return JSON.parse(session.serialize()) as { save: FarmSave; now: number };
}
const mud = [{ type: 'DREDGE' }, { type: 'APPLY_MUD', tileId: 'P7_7' }];
const choose = { type: 'CHOOSE_CHAPTER_TWO', path: 'PRAG' } as const;
const claim = { type: 'CLAIM_CHAPTER', chapterNo: 2 } as const;

it('P1 ignores client profile flags and cannot run trial actions', () => {
  const { save, now } = start();
  expect(parseActions(mud)).toBeNull();
  expect(parseActions([choose])).toBeNull();
  const actions = parseActions([{ ...claim, chapter2Trial: true, gold: 9999, path: 'EMP' }])!;
  expect(actions).toEqual([claim]);
  const ready = applyChapterTwoBatch(save, [...mud, choose], now, () => 0)!.save;
  const out = serverApply(ready, actions, now, () => 0);
  expect(out.results[0].ok).toBe(false);
  expect(out.ledger).toEqual([]);
  expect(out.save).toEqual(ready);
});

it.each([0, 0.99])('P2 uses server counters and ledger once, rng %s', rng => {
  const { save, now } = start();
  const out = applyChapterTwoBatch(save, [
    choose, claim, ...mud, claim, choose, { ...claim, path: 'EMP', gold: 1, gems: 1 }, claim,
  ], now, () => rng)!;
  expect(out.results.map(r => r.ok)).toEqual([false, false, true, true, false, true, true, false]);
  expect(out.save.story).toMatchObject({ path: 'EMP', claimed: [1, 2], neighbor: 4 });
  expect(out.save.chapter2Choice).toBe('PRAG');
  expect(out.save.tiles.find(t => t.id === 'P7_7')?.isGolden).toBe(rng === 0);
  expect(out.ledger).toEqual([
    { currency: 'STAMINA', delta: -3, balance_after: save.stamina - 3, reason: 'DREDGE', ref: 'POND' },
    { currency: 'GOLD', delta: 1250, balance_after: save.gold + 1250, reason: 'CLAIM_CHAPTER', ref: 'CH2' },
    { currency: 'GEM', delta: 20, balance_after: save.gems + 20, reason: 'CLAIM_CHAPTER', ref: 'CH2' },
  ]);
  const stored = JSON.parse(JSON.stringify(out.save));
  const replay = applyChapterTwoBatch(stored, [claim, choose], now, () => 0)!;
  expect(replay.save).toEqual(stored);
  expect(replay.ledger).toEqual([]);
  expect(replay.results.every(r => !r.ok)).toBe(true);
});

it('Malformed actions, missing goals and non-land tiles cannot advance the trial', () => {
  const { save, now } = start();
  for (const bad of [{ ...choose, path: 'other' }, { type: 'APPLY_MUD' }, { type: 'APPLY_MUD', tileId: 1 }]) {
    expect(applyChapterTwoBatch(save, [mud[0], bad], now, Math.random)).toBeNull();
  }
  const out = applyChapterTwoBatch(save, [mud[0], { type: 'APPLY_MUD', tileId: 'P25_8' }, choose, claim], now, () => 0)!;
  expect(out.results.map(r => r.ok)).toEqual([true, false, false, false]);
  expect(out.save.counters?.APPLY_MUD).toBeUndefined();
});

it('Corrupt saves cannot be silently normalized into an eligible farm', () => {
  const { save, now } = start();
  const paid = applyChapterTwoBatch(save, [...mud, choose, claim], now, () => 0)!.save;
  for (const patch of [
    { gold: -1 }, { gems: 1.5 }, { xp: NaN }, { inventory: { CROP_01: -3 } },
    { tiles: [...paid.tiles, paid.tiles[0]] }, { tiles: [] }, { chapter2Choice: undefined },
    { chapter2Choice: 'EMP' }, { counters: { ...paid.counters, DREDGE: '1' } },
    { counters: { ...paid.counters, APPLY_MUD: 0 } }, { level: 2 },
    ...[[2], [2, 1], [1, 2, 2], [1]].map(claimed => ({ story: { ...paid.story, claimed } })),
  ]) {
    const broken = { ...paid, ...patch };
    expect(loadChapterTwoSave(broken)).toBeNull();
    expect(applyChapterTwoBatch(broken, [claim], now, () => 0)).toBeNull();
  }
});
