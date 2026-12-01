import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { boardOf, ORDER_SKIP_COOLDOWN_MS } from '../src/domain/orders';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type Job = { id: string };
type WorkView = { groups: { jobs: Job[] }[] };
type WorkReceipt = WorkView & { ok: boolean; message: string };
type HtxView = { board: ({ id: number } | null)[] };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());
const hasJob = (view: WorkView, id: string) => view.groups.some(({ jobs }) => jobs.some((job) => job.id === id));
const ids = (view: HtxView) => view.board.map((order) => order?.id ?? null);

it('GP-40 qua dispatcher: hai hạn bỏ phiếu độc lập, chỉ nhận lệnh bỏ mã phiếu hiện tại', () => {
  const opts = { workFixture: true, fullStamina: true };
  let session = createFarmSession(opts);
  const get = <View>(path: string): View => {
    const result = session.dispatch('GET', path, '');
    expect(result.status).toBe(200);
    return result.payload as View;
  };
  const work = () => get<WorkView>('/work');
  const htx = () => get<HtxView>('/htx/board');
  const post = (id: string): WorkReceipt => {
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };
  const coldAt = (time: number) => {
    const state = snapshot(session);
    // Warm the full-stamina timestamp at the restored time to isolate HTX writes.
    state.now = time;
    state.save.staminaUpdatedAt = time;
    session = createFarmSession({ ...opts, persisted: state });
    expect(snapshot(session)).toStrictEqual(state);
  };
  const expectNeutral = (id: string, message: string) => {
    const before = session.serialize();
    expect(post(id)).toMatchObject({ ok: false, message: expect.stringContaining(message) });
    expect(session.serialize()).toBe(before);
  };
  const expectSkip = (slot: number, id: number) => {
    const job = `skip:${slot}:${id}`;
    const before = snapshot(session);
    const board = boardOf(before.save);
    expect(ids(htx())[slot]).toBe(id);
    expect(hasJob(work(), job)).toBe(true);
    const receipt = post(job);
    expect(receipt).toMatchObject({ ok: true, message: expect.stringContaining('Đã bỏ đơn') });
    expect(hasJob(receipt, job)).toBe(false);
    expect(snapshot(session)).toStrictEqual({ ...before, save: {
      ...before.save,
      orders: { ...board,
        slots: board.slots.map((order, index) => index === slot ? null : order),
        readyAt: board.readyAt.map((time, index) => index === slot ? before.now + ORDER_SKIP_COOLDOWN_MS : time),
      },
    } });
    expect(ids(htx())[slot]).toBeNull();
    return job;
  };

  const forwardExactly = (time: number) => {
    expect(hasJob(work(), 'clock')).toBe(true);
    expect(post('clock').ok).toBe(true);
    expect(snapshot(session).now).toBe(time);
  };
  const expectRefresh = (slot: number) => {
    const before = snapshot(session);
    const original = boardOf(before.save);
    expect(original.slots[slot]).toBeNull();
    expect(original.readyAt[slot]).toBe(before.now);
    expect(hasJob(work(), 'refresh')).toBe(true);
    expect(post('refresh').ok).toBe(true);
    const after = snapshot(session);
    const updated = boardOf(after.save);
    const replacement = updated.slots[slot];
    if (!replacement) throw new Error(`Thiếu phiếu HTX mới ở ô ${slot}.`);
    expect(replacement.id).toBe(original.seq + 1);
    expect(ids(htx())[slot]).toBe(replacement.id);
    expect(hasJob(work(), `skip:${slot}:${replacement.id}`)).toBe(true);
    expect(after).toStrictEqual({ ...before, save: {
      ...before.save, staminaUpdatedAt: before.now, orders: {
        seq: replacement.id,
        slots: original.slots.map((order, index) => index === slot ? replacement : order),
        readyAt: original.readyAt.map((time, index) => index === slot ? 0 : time),
      },
    } });
    return replacement.id;
  };

  const start = snapshot(session).now;
  coldAt(start);
  const [first, , second] = ids(htx());
  if (typeof first !== 'number' || typeof second !== 'number') throw new Error('Thiếu hai phiếu HTX mẫu.');
  const firstDue = start + ORDER_SKIP_COOLDOWN_MS;
  const offset = 37;
  const secondDue = firstDue + offset;
  const stale = expectSkip(0, first);
  coldAt(start + offset);
  expectSkip(2, second);
  expect(boardOf(snapshot(session).save).readyAt).toEqual([firstDue, 0, secondDue]);

  coldAt(firstDue - 1);
  const waiting = htx();
  expectNeutral('refresh', 'Chưa có đơn mới');
  expect(htx()).toEqual(waiting);
  forwardExactly(firstDue);
  const active = expectRefresh(0);
  expect(active).not.toBe(first);
  expectNeutral(stale, 'Việc đã đổi');

  forwardExactly(secondDue);
  expectRefresh(2);
  // A fresh command for the exact same slot works; its old ID is what made the replay stale.
  expectSkip(0, active);
});
