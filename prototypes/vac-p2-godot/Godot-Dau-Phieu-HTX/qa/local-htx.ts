import { createServer, type ServerResponse } from 'node:http';
import { boardOf, makeOrder } from '../../../../src/domain/orders';
import { SEASON_EPOCH_MS } from '../../../../src/domain/season';
import { applyActions } from '../../../../src/engine/applyActions';
import { newSliceSave } from '../../../../src/game/slice/sliceSave';

// A disposable P2 session. The fixture gives the player enough rice for one
// delivery, but no greens. All prices and rewards come from the shared engine.
const rice = 'CROP_01';
const greens = 'CROP_02';
const now = SEASON_EPOCH_MS + 2 * 86_400_000;
const context = { now, rng: () => 0, gameStage: 1, season: 'XUAN', slice: false } as const;
const first = makeOrder([rice], context.rng, 1);
const farm = {
  ...newSliceSave(now),
  inventory: { [rice]: first.lines[0].qty },
  orders: {
    slots: [first, makeOrder([greens], context.rng, 2), makeOrder([rice], context.rng, 3)],
    readyAt: [0, 0, 0],
    seq: 3,
  },
} satisfies ReturnType<typeof newSliceSave>;
let state: ReturnType<typeof newSliceSave> = farm;

function snapshot() {
  return {
    board: boardOf(state).slots.map((order) => order && {
      id: order.id, item: order.lines[0].itemId, qty: order.lines[0].qty, reward: order.gold,
    }),
    rice: state.inventory[rice] ?? 0,
    greens: state.inventory[greens] ?? 0,
    wallet: state.gold,
  };
}

function reply(response: ServerResponse, status: number, payload: unknown) {
  response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(payload));
}

const port = Number(process.env.VAC_P2_HTX_PORT || 8799);
createServer(async (request, response) => {
  if (request.method === 'GET' && request.url === '/board') {
    return reply(response, 200, snapshot());
  }
  if (request.method !== 'POST' || request.url !== '/deliver') {
    return reply(response, 404, { message: 'Không tìm thấy thao tác.' });
  }
  let body = '';
  for await (const chunk of request) {
    body += String(chunk);
    if (body.length > 512) return reply(response, 400, { message: 'Thao tác không hợp lệ.' });
  }
  let payload: unknown;
  try {
    payload = JSON.parse(body);
  } catch {
    return reply(response, 400, { message: 'Thao tác không hợp lệ.' });
  }
  if (!payload || typeof payload !== 'object' || !('slot' in payload) || !('id' in payload) ||
      typeof payload.slot !== 'number' || !Number.isInteger(payload.slot)) {
    return reply(response, 400, { message: 'Thao tác không hợp lệ.' });
  }
  const { slot, id } = payload;
  const previous = boardOf(state).slots[slot];
  // A delayed click must not deliver the next order that appeared in this slot.
  if (!previous || previous.id !== id) {
    return reply(response, 200, {
      ...snapshot(), ok: false, message: 'Phiếu đã đổi. Hãy kiểm tra phiếu đang hiện.',
    });
  }
  const result = applyActions(state, [{ type: 'DELIVER_ORDER', slot }], context);
  state = result.save;
  const action = result.results[0];
  const gold = result.ledger.find((entry) => entry.reason === 'DELIVER_ORDER')?.delta ?? 0;
  return reply(response, 200, {
    ...snapshot(), action: 'DELIVER_ORDER', ok: action.ok, message: action.message,
    slot, from: previous.id, to: boardOf(state).slots[slot]?.id ?? null, gold,
  });
}).listen(port, '127.0.0.1', () => console.log(`HTX P2 · http://127.0.0.1:${port}`));
