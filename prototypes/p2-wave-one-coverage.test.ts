import { describe, expect, it } from 'vitest';
import { BATCH_DRAG_MAX } from '../src/domain/tools';
import { GAME_CATALOG } from '../src/data/masterData';
import { CROP_SEASONS } from '../src/data/seasons';
import { SEASON_EPOCH_MS, SEASON_ORDER, seasonAt } from '../src/domain/season';
import { chapterQuest } from '../src/domain/story';
import { questProgress } from '../src/domain/quests';
import type { FarmSave } from '../src/domain/farm';
import { applyActions } from '../src/engine/applyActions';
import { serverApply } from '../src/engine/sliceServer';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';
import { workGroups } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-jobs';

const wave = GAME_CATALOG.filter(i => i.unlockWave === 1 && /^(CROP|ANI|AQUA)_/.test(i.id));
// Preview coverage at ADR-003. Change this expectation only when the release scope changes.
const board = ['CROP_01', 'CROP_02', 'CROP_03', 'CROP_04', 'CROP_05', 'ANI_01', 'AQUA_01'];
const rng = () => 0.5;
type Session = ReturnType<typeof createFarmSession>;
const snapshot = (s: Session): {save: FarmSave; now: number} => JSON.parse(s.serialize());

describe('LT-05 · Đợt 1 trong engine chung, server bản thử và bảng Việc', () => {
  it('23 loài, 21 phù hợp miền Bắc', () => {
    expect(wave).toHaveLength(23);
    expect(wave.filter(i => ['NORTH', 'ALL'].includes(i.region))).toHaveLength(21);
  });

  it.each(wave)('$id · gieo/thả, thu lứa đầu, giới hạn bản thử', item => {
    const {save} = snapshot(createFarmSession({fullStamina: true}));
    save.level = 8;
    save.gold = 10000;
    // Use a vacant slot in the right zone. The general engine does not assign species to slots.
    const tileId = item.id === 'ANI_03' ? 'P24_6' : item.id.startsWith('ANI_') ? 'P20_14'
      : item.id.startsWith('AQUA_') ? 'P27_8' : 'P7_7';
    const plant = {type: 'PLANT' as const, tileId, itemId: item.id};
    const times = [SEASON_EPOCH_MS];
    for (let i = 1; i < SEASON_ORDER.length; i++) times.push(seasonAt(times[i - 1]).nextSeasonAt);
    const now = times.find(t => CROP_SEASONS[item.id]?.includes(seasonAt(t).season) ?? true);
    if (now === undefined) throw new Error(item.id + ' thiếu mùa gieo');
    const ctx = {gameStage: 1, now, rng};
    if (item.region === 'CENTRAL' || item.region === 'SOUTH') {
      expect(applyActions(save, [plant], ctx).results[0].ok).toBe(false);
    }
    const region = item.region === 'ALL' ? 'NORTH' : item.region;
    const planted = applyActions({...save, region}, [plant], ctx);
    expect(planted.results[0].ok).toBe(true);
    expect(planted.save.gold).toBe(save.gold - item.buyCostGold);
    const mature = planted.save.tiles.find(t => t.id === tileId)?.matureAt;
    if (!mature || mature <= now) throw new Error(item.id);
    const harvest = {type: 'HARVEST' as const, tileId};
    const result = applyActions(planted.save, [harvest], {...ctx, now: mature});
    expect(result.results[0].ok).toBe(true);
    expect(result.save.inventory[item.id]).toBeGreaterThan(save.inventory[item.id] ?? 0);
    expect(applyActions(result.save, [harvest], {...ctx, now: mature}).results[0].ok).toBe(false);

    const allowed = board.includes(item.id) || item.id === 'ANI_03';
    const preview = serverApply(save, [plant], now, rng);
    expect(preview.results[0].ok).toBe(allowed);
    if (allowed) {
      const at = preview.save.tiles.find(t => t.id === tileId)!.matureAt!;
      const picked = serverApply(preview.save, [harvest], at, rng);
      expect(picked.results[0].ok).toBe(true);
      expect(picked.save.inventory[item.id]).toBeGreaterThan(0);
    } else {
      expect(preview.results[0].message).toContain('chưa có trong bản thử');
    }
    for (const time of times) {
      const season = seasonAt(time).season;
      const jobs = workGroups(save, time, ['P5_7', 'P6_7']).flatMap(g => g.jobs);
      const listed = jobs.some(({action}) => action.type === 'PLANT' && action.itemId === item.id);
      const inSeason = CROP_SEASONS[item.id]?.includes(season) ?? true;
      expect(listed, season).toBe(board.includes(item.id) && inSeason);
    }
  });
});

it('TG-30 · hoàn thành hai mục tiêu bằng Việc, tải lại vẫn khóa nhận Chương 2', () => {
  const options = {workFixture: true, fullStamina: true};
  let session = createFarmSession(options);
  const run = (id: string) => session.dispatch('POST', '/work/run', JSON.stringify({id, confirmed: true})).payload;
  const goals = chapterQuest(2)!.objectives!;
  const progress = () => questProgress(goals, snapshot(session).save.counters).map(g => g.done);
  for (const id of ['repair:HOUSE', 'path:EMP', 'water:P6_7', 'harvest:P5_7', 'chapter:1', 'plant:P7_7:CROP_01']) {
    expect(run(id), id).toMatchObject({ok: true});
  }
  expect(progress()).toEqual([false, false]);
  expect(run('dredge')).toMatchObject({ok: true});
  expect(progress()).toEqual([true, false]);
  expect(run('mud:P7_7')).toMatchObject({ok: true});
  const saved = session.serialize();
  session = createFarmSession({...options, persisted: snapshot(session)});
  expect(progress()).toEqual([true, true]);
  expect(run('chapter:2')).toMatchObject({ok: false, claimed: [1]});
  expect(session.serialize()).toBe(saved);
});

it.each(board)('Bảng Việc · %s giữ đúng tồn kho qua hai lần mở lại', id => {
  const options = {workFixture: true, fullStamina: true};
  let session = createFarmSession(options);
  const run = (job: string) => session.dispatch('POST', '/work/run', JSON.stringify({id: job, confirmed: true})).payload;
  const tileId = id === 'ANI_01' ? 'P20_13' : id === 'AQUA_01' ? 'P27_8' : 'P7_7';
  if (id === 'ANI_01') expect(run('repair:COOP')).toMatchObject({ok: true});
  const job = 'plant:' + tileId + (id.startsWith('CROP_') ? ':' + id : '');
  expect(run(job)).toMatchObject({ok: true});
  const planted = snapshot(session);
  const garden = () => session.dispatch('GET', '/garden', '').payload;
  const modeled = ['CROP_02', 'CROP_03', 'CROP_04', 'CROP_05'].includes(id);
  const number = planted.save.tiles.filter(t => t.zoneType === 'LAND').findIndex(t => t.id === tileId) + 1;
  const crops = modeled ? [{id: tileId, number, species: id, stocked: true, mature: false}] : [];
  expect(garden()).toMatchObject({crops});
  const tile = planted.save.tiles.find(t => t.id === tileId);
  expect(tile?.itemId).toBe(id);
  if (!tile?.matureAt) throw new Error(id);
  session = createFarmSession({...options, persisted: planted});
  const collect = 'harvest:' + tileId;
  expect(run(collect)).toMatchObject({ok: false});
  // Each clock job advances to the earliest future tile, machine or order deadline.
  while (snapshot(session).now < tile.matureAt) {
    const before = snapshot(session).now;
    expect(run('clock')).toMatchObject({ok: true});
    expect(snapshot(session).now).toBeGreaterThan(before);
  }
  expect(garden()).toMatchObject({crops: crops.map(row => ({...row, mature: true}))});
  expect(run(collect)).toMatchObject({ok: true});
  expect(garden()).toMatchObject({crops: []});
  const stock = snapshot(session).save.inventory[id];
  expect(stock).toBeGreaterThan(planted.save.inventory[id] ?? 0);
  session = createFarmSession({...options, persisted: snapshot(session)});
  expect(run(collect)).toMatchObject({ok: false});
  expect(snapshot(session).save.inventory[id]).toBe(stock);
  const field: Record<string, string> = {
    CROP_01: 'rice', CROP_02: 'greens', CROP_03: 'corn', CROP_04: 'onion',
    CROP_05: 'mustard', ANI_01: 'eggs', AQUA_01: 'fish',
  };
  expect(session.dispatch('GET', '/inventory', '').payload).toMatchObject({[field[id]]: stock});
});

it('Kho và HTX cùng đọc tồn rau củ từ bản lưu', () => {
  const persisted = snapshot(createFarmSession());
  Object.assign(persisted.save.inventory, {CROP_02: 7, CROP_03: 3, CROP_04: 2, CROP_05: 9});
  const session = createFarmSession({persisted});
  const counts = {greens: 7, corn: 3, onion: 2, mustard: 9};
  expect(session.dispatch('GET', '/inventory', '').payload).toMatchObject(counts);
  expect(session.dispatch('GET', '/htx/board', '').payload).toMatchObject(counts);
});

it('chạm ô chỉ đọc giá giống và thời gian chín của đúng ô trong phiên', () => {
  const session = createFarmSession({ workFixture: true, chapter2Fixture: true });
  const work = () => session.dispatch('GET', '/work', '').payload;
  const before = session.serialize();
  const seed = GAME_CATALOG.find(item => item.id === 'CROP_02')!;
  expect(work()).toMatchObject({
    seedPrices: { CROP_02: seed.buyCostGold },
    plots: expect.arrayContaining([{ id: 'P7_7', number: 3, crop: null, mature: false, minutes: null }]),
  });
  expect(session.serialize()).toBe(before);
  const initial = snapshot(session);
  const plant = () => session.dispatch('POST', '/work/run', JSON.stringify({ id: 'plant:P7_7:CROP_02' })).payload;
  expect(plant()).toMatchObject({ ok: true, gold: initial.save.gold - seed.buyCostGold });
  const planted = snapshot(session);
  const tile = planted.save.tiles.find(t => t.id === 'P7_7')!;
  expect(work()).toMatchObject({
    plots: expect.arrayContaining([{ id: tile.id, number: 3, crop: seed.name, mature: false,
      minutes: Math.ceil((tile.matureAt! - planted.now) / 60_000) }]),
  });
  expect(plant()).toMatchObject({ ok: false, gold: planted.save.gold });
});

it('Ao và Chuồng · chọn đúng ô, xác nhận sửa, chống thả trùng và mở lại', () => {
  const options = {workFixture: true, chapter2Fixture: true, fullStamina: true};
  let session = createFarmSession(options);
  const read = () => session.dispatch('GET', '/work', '').payload;
  const run = (id: string, confirmed = false) =>
    session.dispatch('POST', '/work/run', JSON.stringify({id, confirmed})).payload;
  expect(read()).toMatchObject({livestock: [
    {id: 'P25_8', mature: true}, {id: 'P26_8', mature: false}, {id: 'P27_8', stocked: false},
    {id: 'P20_13', locked: true}, {id: 'P21_13', locked: true},
  ]});
  expect(run('repair:COOP')).toMatchObject({ok: false});
  for (const id of ['harvest:P25_8', 'plant:P27_8', 'repair:COOP', 'plant:P20_13']) {
    expect(run(id, true)).toMatchObject({ok: true});
  }
  const saved = session.serialize();
  expect(run('plant:P20_13')).toMatchObject({ok: false});
  expect(session.serialize()).toBe(saved);
  const state = read();
  expect(state).toMatchObject({livestock: [
    {mature: false}, {}, {stocked: true}, {locked: false, stocked: true}, {stocked: false},
  ]});
  session = createFarmSession({...options, persisted: snapshot(session)});
  expect(read()).toEqual(state);
});

it('Kéo theo luống · công cụ cập nhật theo từng lệnh đã lưu', () => {
  const options = {workFixture: true};
  let session = createFarmSession(options);
  const land = () => session.dispatch('GET', '/land', '').payload;
  const run = (id: string) => session.dispatch('POST', '/work/run', JSON.stringify({id})).payload;
  expect(land()).toMatchObject({dragLimit: BATCH_DRAG_MAX, plots: [
    {tool: 'SICKLE'}, {}, {tool: 'SEED'}, {}, {}, {},
  ]});
  expect(run('plant:P7_7:CROP_02')).toMatchObject({ok: true});
  session = createFarmSession({...options, persisted: snapshot(session)});
  expect(land()).toMatchObject({plots: [{}, {}, {tool: 'WATER'}, {tool: 'SEED'}, {}, {}]});
  expect(run('water:P7_7')).toMatchObject({ok: true});
  expect(land()).toMatchObject({plots: [{}, {}, {tool: 'NONE'}, {tool: 'SEED'}, {}, {}]});
});
