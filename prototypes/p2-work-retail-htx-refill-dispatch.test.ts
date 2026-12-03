import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Order = { id: number; reward: number; xp: number; lines: { itemId: string; qty: number; have: number }[] };
type Htx = { board: (Order | null)[]; wallet: number; rice: number; level: number; xp: number; stamina: number };
type Delivery = Htx & { ok: boolean; action?: string; slot?: number; from?: number; to?: number; gold?: number; message: string };
type Work = { gold: number; xp: number; groups: { jobs: { id: string; label: string }[] }[] };
type WorkReceipt = Work & { ok: boolean };
type Garden = { at: number; after: number; board: { id: string; stocked: boolean; mature: boolean }[] };
type Harvest = Garden & { before: number; targetIds: string[]; results: boolean[]; qty: number };
type Inventory = { rice: number; fish: number; eggs: number; wallet: number; stamina: number };
const rice = 'CROP_01';

it('GP-40/KT-14 qua dispatcher: bán lẻ làm thiếu lúa của cùng phiếu, thu hoạch rồi giao được đúng một lần', () => {
  const opts = { workFixture: true, fullStamina: true };
  let session = createFarmSession(opts);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const seed = snapshot();
  seed.save = {
    ...seed.save, level: 4, xp: 0, staminaUpdatedAt: seed.now,
    inventory: { ...seed.save.inventory, [rice]: 3, AQUA_01: 4, ANI_01: 3 },
  };
  session = createFarmSession({ ...opts, persisted: seed });
  const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
    const response = session.dispatch(method, path, raw);
    expect(response.status).toBe(200);
    return response.payload as T;
  };
  const board = () => call<Htx>('GET', '/htx/board');
  const work = () => call<Work>('GET', '/work');
  const inventory = () => call<Inventory>('GET', '/inventory');
  const garden = () => call<Garden>('GET', '/garden');
  const reopen = () => {
    const raw = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
    expect(session.serialize()).toBe(raw);
  };

  const initialBoard = board();
  const slot = initialBoard.board.findIndex((row) => row?.lines.length === 1 && row.lines[0].itemId === rice);
  const order = initialBoard.board[slot];
  if (!order) throw new Error('Hồ sơ thử thiếu phiếu lúa hợp lệ.');
  const siblingOrders = initialBoard.board.filter((_, index) => index !== slot);
  expect(siblingOrders).toHaveLength(2);
  expect(siblingOrders.every((sibling) => sibling && sibling.lines.every(({ itemId }) => itemId !== rice))).toBe(true);
  // Independent KT-14 one-line example for ordinary CROP_01: 3 rice, 14 gold, 4 XP.
  expect(order).toMatchObject({ lines: [{ itemId: rice, qty: 3, have: 3 }], reward: 14, xp: 4 });
  const selected = (view: Htx, have: number) => {
    expect(view.board[slot]).toStrictEqual({ ...order, lines: [{ ...order.lines[0], have }] });
    expect(view.board.filter((_, index) => index !== slot)).toStrictEqual(siblingOrders);
  };
  const cached = JSON.stringify({ slot, id: order.id });
  const deliver = () => call<Delivery>('POST', '/htx/deliver', cached);

  const beforeSale = snapshot();
  const sellId = `sell:${rice}`;
  expect(work().groups.flatMap(({ jobs }) => jobs).find(({ id }) => id === sellId)?.label).toContain('4 vàng');
  expect(call<WorkReceipt>('POST', '/work/run', JSON.stringify({ id: sellId }))).toMatchObject({
    ok: true, gold: beforeSale.save.gold + 4, xp: 0,
  });
  const paidSale = beforeSale.save.gold + 4;
  expect(snapshot()).toStrictEqual({
    ...beforeSale, save: { ...beforeSale.save, gold: paidSale, inventory: { ...beforeSale.save.inventory, [rice]: 2 } },
  });
  selected(board(), 2);
  expect(inventory()).toMatchObject({ rice: 2, fish: 4, eggs: 3, wallet: paidSale });
  const refuseShortage = () => {
    const before = session.serialize(), current = board();
    selected(current, 2);
    expect(deliver()).toMatchObject({
      ...current, ok: false, action: 'DELIVER_ORDER', slot, from: order.id, to: order.id, gold: 0,
      message: expect.stringContaining('Còn thiếu'),
    });
    expect(session.serialize()).toBe(before);
    expect(board()).toStrictEqual(current);
  };
  refuseShortage();
  reopen();
  refuseShortage();

  const plot = garden().board.find(({ stocked, mature }) => stocked && mature);
  if (!plot) throw new Error('Hồ sơ thử thiếu ô lúa đã chín.');
  expect(call<Harvest>('POST', '/garden/harvest', JSON.stringify({ id: plot.id }))).toMatchObject({
    at: seed.now, targetIds: [plot.id], results: [true], before: 2, qty: 2, after: 4,
  });
  selected(board(), 4);
  expect(inventory()).toMatchObject({ rice: 4, wallet: paidSale });
  const funded = snapshot(), beforeDelivery = board();
  const delivered = deliver();
  const replacement = board().board[slot];
  if (!replacement) throw new Error('Phiếu thay thế phải có ngay ở đúng ô.');
  expect(replacement.id).not.toBe(order.id);
  expect(delivered).toMatchObject({
    ok: true, action: 'DELIVER_ORDER', slot, from: order.id, to: replacement.id, gold: 14,
    wallet: paidSale + 14, xp: beforeDelivery.xp + 4, level: beforeDelivery.level, stamina: beforeDelivery.stamina, rice: 1,
  });
  expect(delivered.board).toStrictEqual(board().board);
  expect(delivered.board.filter((_, index) => index !== slot)).toStrictEqual(siblingOrders);
  const after = snapshot();
  // Order identity can change only for the delivered slot. Everything except
  // inventory, the stated reward and that tracked order state must be identical.
  expect(after).toStrictEqual({
    ...funded, save: {
      ...funded.save, gold: paidSale + 14, xp: funded.save.xp + 4,
      inventory: { ...funded.save.inventory, [rice]: 1 }, orders: after.save.orders,
    },
  });
  expect(after.save.orders?.slots.filter((_, index) => index !== slot))
    .toStrictEqual(funded.save.orders?.slots.filter((_, index) => index !== slot));
  expect(after.save.orders?.readyAt).toStrictEqual(funded.save.orders?.readyAt);
  expect(inventory()).toMatchObject({ rice: 1, fish: 4, eggs: 3, wallet: paidSale + 14 });
  const refusePaidReplay = () => {
    const before = session.serialize();
    expect(deliver()).toMatchObject({ ...board(), ok: false, message: expect.stringContaining('Phiếu đã đổi') });
    expect(session.serialize()).toBe(before);
  };
  refusePaidReplay();
  reopen();
  refusePaidReplay();
});
