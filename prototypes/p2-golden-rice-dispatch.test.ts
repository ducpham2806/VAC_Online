import { expect, it } from 'vitest';
import { findItem, MUD_ITEM_ID, type FarmSave } from '../src/domain/farm';
import { applyXp } from '../src/domain/progression';
import { COUNTER } from '../src/domain/quests';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type WorkView = { gold: number; stamina: number; mud: number; groups: { jobs: { id: string }[] }[] };
type WorkReceipt = WorkView & { ok: boolean; message: string };
type Garden = { at: number; after: number; board: { id: string; stocked: boolean; mature: boolean }[] };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());

it('GP-12 qua dispatcher: lúa đã tưới nhận một bùn thành Hoàng Kim và chỉ thu ×3 một lần', () => {
  const rice = 'CROP_01';
  const crop = findItem(rice);
  if (!crop) throw new Error('Thiếu lúa mẫu.');
  const opts = { workFixture: true, fullStamina: true }; // The local fixture deliberately picks the golden outcome.
  const seed = snapshot(createFarmSession(opts));
  const [target, control] = seed.save.tiles.filter((tile) => tile.zoneType === 'LAND');
  if (!target || !control || target.itemId !== rice || control.itemId !== rice ||
      control.matureAt === null || control.matureAt <= seed.now) throw new Error('Thiếu hai ô lúa mẫu.');
  seed.save.tiles = seed.save.tiles.map((tile) => tile.id === target.id
    ? { ...tile, plantedAt: control.plantedAt, matureAt: control.matureAt } : tile);
  seed.save.inventory = { ...seed.save.inventory, [rice]: 0, [MUD_ITEM_ID]: 1 };
  seed.save.staminaUpdatedAt = seed.now;
  let session = createFarmSession({ ...opts, persisted: seed });
  const get = <View>(path: string): View => {
    const res = session.dispatch('GET', path, '');
    expect(res.status).toBe(200);
    return res.payload as View;
  };
  const work = () => get<WorkView>('/work');
  const garden = () => get<Garden>('/garden');
  const inventory = () => get<{ rice: number; mudBuckets: number; wallet: number; stamina: number }>('/inventory');
  const job = (id: string) => work().groups.flatMap(({ jobs }) => jobs).find((candidate) => candidate.id === id);
  const plot = (id: string) => {
    const tile = snapshot(session).save.tiles.find((value) => value.id === id);
    if (!tile) throw new Error(`Không thấy ô ${id}.`);
    return tile;
  };
  const post = (id: string): WorkReceipt => {
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };
  const rejectWithoutMutation = (id: string, message: string) => {
    const before = session.serialize();
    const view = work();
    expect(post(id)).toMatchObject({ ...view, ok: false, message: expect.stringContaining(message) });
    expect(session.serialize()).toBe(before);
  };
  const reopen = () => {
    const original = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(original) });
    expect(session.serialize()).toBe(original);
  };

  for (const { id } of [target, control]) {
    expect(job(`water:${id}`)).toBeDefined();
    expect(post(`water:${id}`).ok).toBe(true);
    expect(plot(id).watered).toBe(true);
  }
  const untreated = plot(control.id);
  const due = untreated.matureAt;
  if (due === null) throw new Error('Thiếu mốc chín đối chứng.');
  expect(due).toBeGreaterThan(seed.now + 1);
  expect(plot(target.id).matureAt).toBe(due);
  rejectWithoutMutation(`harvest:${target.id}`, 'Chưa chín');
  const beforeMud = snapshot(session);
  expect(job(`mud:${target.id}`)).toBeDefined();
  expect(post(`mud:${target.id}`)).toMatchObject({
    ok: true, mud: 0, gold: beforeMud.save.gold, stamina: beforeMud.save.stamina,
    message: expect.stringContaining('ĐỘT BIẾN HOÀNG KIM'),
  });
  expect(plot(target.id)).toMatchObject({ watered: true, mudApplied: true, isGolden: true });
  expect(garden().board).toEqual([
    expect.objectContaining({ id: target.id, stocked: true, mature: true }),
    expect.objectContaining({ id: control.id, stocked: true, mature: false }),
  ]);
  expect(inventory()).toMatchObject({ rice: 0, mudBuckets: 0, wallet: beforeMud.save.gold, stamina: beforeMud.save.stamina });
  const fertilized = snapshot(session);
  expect(fertilized.save.inventory).toStrictEqual({ ...beforeMud.save.inventory, [MUD_ITEM_ID]: 0 });
  expect(fertilized.save.counters).toMatchObject({ [COUNTER.APPLY_MUD]: (beforeMud.save.counters?.[COUNTER.APPLY_MUD] ?? 0) + 1 });
  expect(plot(control.id)).toStrictEqual(untreated);
  rejectWithoutMutation(`mud:${target.id}`, 'Việc đã đổi');
  rejectWithoutMutation(`mud:${control.id}`, 'Đã hết Bùn Phù Sa');
  reopen();

  const harvest = (id: string, qty: number, golden: boolean) => {
    const before = snapshot(session);
    expect(job(`harvest:${id}`)).toBeDefined();
    const receipt = post(`harvest:${id}`);
    expect(receipt).toMatchObject({ ok: true, gold: before.save.gold, stamina: before.save.stamina });
    expect(receipt.message).toContain(`+${qty} vào Kho, +${crop.xpReward} XP`);
    expect(receipt.message.includes('HOÀNG KIM ⭐ ×3')).toBe(golden);
    const after = snapshot(session);
    const progress = applyXp(before.save.level, before.save.xp, crop.xpReward);
    expect(after.save).toMatchObject({ gold: before.save.gold, stamina: before.save.stamina, level: progress.level, xp: progress.xp });
    expect(after.save.inventory).toStrictEqual({ ...before.save.inventory, [rice]: (before.save.inventory[rice] ?? 0) + qty });
    expect(garden().after).toBe(after.save.inventory[rice]);
    expect(inventory()).toMatchObject({ rice: after.save.inventory[rice], mudBuckets: 0, wallet: before.save.gold, stamina: before.save.stamina });
    expect(after.save.counters?.[COUNTER.harvest(rice)]).toBe((before.save.counters?.[COUNTER.harvest(rice)] ?? 0) + 1);
    expect(plot(id)).toMatchObject({ itemId: null, watered: false, mudApplied: false, isGolden: false });
    expect(after.save.tiles.filter((tile) => tile.id !== id)).toStrictEqual(before.save.tiles.filter((tile) => tile.id !== id));
  };
  // CROP_01 yields two units; KT-12 triples the golden yield, not the unit price.
  harvest(target.id, 6, true);
  rejectWithoutMutation(`harvest:${target.id}`, 'Việc đã đổi');
  expect(plot(control.id)).toStrictEqual(untreated);
  reopen();
  rejectWithoutMutation(`harvest:${target.id}`, 'Việc đã đổi');

  // Move the same fictitious save to the last millisecond before the unmodified control's due time.
  const early = snapshot(session);
  early.now = due - 1;
  early.save.staminaUpdatedAt = early.now;
  session = createFarmSession({ ...opts, persisted: early });
  rejectWithoutMutation(`harvest:${control.id}`, 'Chưa chín');
  expect(job('clock')).toBeDefined();
  expect(post('clock').ok).toBe(true);
  expect(garden().at).toBe(due);
  harvest(control.id, 2, false);
  expect(garden().after).toBe(8);
});
