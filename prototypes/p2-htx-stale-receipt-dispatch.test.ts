import { expect, it } from 'vitest';
import { SLICE_AQUA, SLICE_CROPS, SLICE_LIVESTOCK, SLICE_RECIPES } from '../src/data/sliceContent';
import type { FarmSave } from '../src/domain/farm';
import { boardOf } from '../src/domain/orders';
import { applyXp } from '../src/domain/progression';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type OrderView = {
  id: number;
  reward: number;
  xp: number;
  lines: { itemId: string; qty: number; have: number }[];
};
type BoardView = {
  board: (OrderView | null)[];
  wallet: number;
  level: number;
  xp: number;
};
type DeliveryReceipt = BoardView & {
  ok: boolean;
  message: string;
  action?: string;
  slot?: number;
  from?: number;
  to?: number | null;
  gold?: number;
};
type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());

it('GP-40 qua dispatcher HTX: phiếu cũ không giao nhầm phiếu mới đã đủ hàng, kể cả sau mở lại', () => {
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  seed.save.staminaUpdatedAt = seed.now;
  // Stock the fixture for both successive orders; neither rejection can hide
  // behind a stock shortage on the replacement.
  for (const id of [...SLICE_CROPS, ...SLICE_AQUA, ...SLICE_LIVESTOCK, ...SLICE_RECIPES]) {
    seed.save.inventory[id] = 24;
  }
  let session = createFarmSession({ ...opts, persisted: seed });
  const get = (): BoardView => {
    const res = session.dispatch('GET', '/htx/board', '');
    expect(res.status).toBe(200);
    return res.payload as BoardView;
  };
  const post = (slot: number, id: number): DeliveryReceipt => {
    const res = session.dispatch('POST', '/htx/deliver', JSON.stringify({ slot, id }));
    expect(res.status).toBe(200);
    return res.payload as DeliveryReceipt;
  };
  const selectOrder = (view: BoardView, slot: number) => {
    const order = view.board[slot];
    if (!order) throw new Error(`Thiếu phiếu ở ô HTX ${slot}.`);
    expect(order.lines.length).toBeGreaterThan(0);
    for (const line of order.lines) expect(line.have).toBeGreaterThanOrEqual(line.qty);
    return order;
  };

  const slot = 0;
  const expectAccepted = (order: OrderView) => {
    const before = snapshot(session);
    const receipt = post(slot, order.id);
    const after = snapshot(session);
    const current = get();
    const next = current.board[slot];
    if (!next) throw new Error('Phiếu thay thế phải hiện trong đúng ô.');
    expect(next.id).toBeGreaterThan(order.id);
    expect(receipt).toMatchObject({
      ok: true, action: 'DELIVER_ORDER', slot, from: order.id, to: next.id, gold: order.reward,
      message: expect.stringContaining(`+${order.reward} 🪙, +${order.xp} XP`),
    });
    expect(receipt.board).toEqual(current.board);
    expect(after.save.gold - before.save.gold).toBe(order.reward);
    expect(receipt.wallet).toBe(after.save.gold);
    const progression = applyXp(before.save.level, before.save.xp, order.xp);
    expect(after.save).toMatchObject({ xp: progression.xp, level: progression.level });
    expect(receipt).toMatchObject({ xp: progression.xp, level: progression.level });

    const remaining = { ...before.save.inventory };
    for (const { itemId, qty } of order.lines) remaining[itemId] -= qty;
    expect(after.save.inventory).toStrictEqual(remaining);
    expect(boardOf(after.save).slots.filter((_, index) => index !== slot))
      .toEqual(boardOf(before.save).slots.filter((_, index) => index !== slot));
    return current;
  };

  const first = selectOrder(get(), slot);
  const replacement = selectOrder(expectAccepted(first), slot);
  const accepted = session.serialize();
  const expectStaleRejected = () => {
    const board = get();
    expect(selectOrder(board, slot)).toEqual(replacement);
    expect(post(slot, first.id)).toMatchObject({ ...board, ok: false, message: expect.stringContaining('Phiếu đã đổi') });
    expect(session.serialize()).toBe(accepted);
    expect(get()).toEqual(board);
  };

  expectStaleRejected();
  session = createFarmSession({ ...opts, persisted: JSON.parse(accepted) });
  expect(session.serialize()).toBe(accepted);
  expectStaleRejected();

  // Stock and the same slot really were deliverable; only the outdated ID was invalid.
  expectAccepted(replacement);
});
