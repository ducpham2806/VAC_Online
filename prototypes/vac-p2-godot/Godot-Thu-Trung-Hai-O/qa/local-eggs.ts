import { createServer, type ServerResponse } from 'node:http';
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from '../../../../src/data/sliceContent';
import { plotId, REPAIRS } from '../../../../src/domain/estate';
import { findItem, isMature } from '../../../../src/domain/farm';
import { SEASON_EPOCH_MS } from '../../../../src/domain/season';
import { serverApply } from '../../../../src/engine/sliceServer';
import { newSliceSave } from '../../../../src/game/slice/sliceSave';

const species = SLOT_SPECIES.HEN;
const hen = findItem(species);
const ids = ANIMAL_SLOTS.filter((slot) => slot.kind === 'HEN').slice(0, 2).map(({ x, y }) => plotId(x, y));
if (!hen || ids.length !== 2) throw new Error('Thiếu Gà Ri hoặc hai ô chuồng mẫu.');
const start = SEASON_EPOCH_MS + 86_400_000;
const random = () => 0.5;
const initial = newSliceSave(start);
const setup = serverApply({
  ...initial, level: sliceUnlockLevel(hen),
  gold: REPAIRS.COOP.gold + 2 * hen.buyCostGold,
  inventory: { ...initial.inventory, ...REPAIRS.COOP.mats },
}, [{ type: 'REPAIR', structureId: 'COOP' }, { type: 'PLANT', tileId: ids[0], itemId: species }], start, random);
const second = serverApply(setup.save, [{ type: 'PLANT', tileId: ids[1], itemId: species }], start + 60_000, random);
if ([...setup.results, ...second.results].some((result) => !result.ok)) {
  throw new Error('Không dựng được hai ô chuồng mẫu.');
}
let save = second.save;
const tileFor = (id: string) => save.tiles.find((tile) => tile.id === id);
let now = tileFor(ids[0])?.matureAt ?? start;

function snapshot() {
  return {
    at: now,
    after: save.inventory[species] ?? 0,
    board: ids.map((id) => {
      const tile = tileFor(id);
      return {
        id, stocked: tile?.itemId === species, mature: tile !== undefined && isMature(tile, now),
        cycles: tile?.harvestsLeft ?? 0, matureAt: tile?.matureAt ?? null,
      };
    }),
  };
}

function reply(response: ServerResponse, status: number, payload: unknown) {
  response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(payload));
}

const port = Number(process.env.VAC_P2_EGGS_PORT || 8800);
createServer(async (request, response) => {
  if (request.method === 'GET' && request.url === '/coop') return reply(response, 200, snapshot());
  if (request.method === 'POST' && request.url === '/advance') {
    // A control for the fixture clock. Each occupied slot keeps its own engine deadline.
    now = Math.max(now, ...ids.map((id) => tileFor(id)?.matureAt ?? now));
    return reply(response, 200, snapshot());
  }
  if (request.method !== 'POST' || request.url !== '/harvest') {
    return reply(response, 404, { message: 'Không tìm thấy thao tác.' });
  }
  let raw = '';
  for await (const chunk of request) {
    raw += String(chunk);
    if (raw.length > 512) return reply(response, 400, { message: 'Ô chuồng không hợp lệ.' });
  }
  let payload: unknown;
  try {
    payload = JSON.parse(raw);
  } catch {
    return reply(response, 400, { message: 'Ô chuồng không hợp lệ.' });
  }
  if (!payload || typeof payload !== 'object' || !('id' in payload) ||
      typeof payload.id !== 'string' || !ids.includes(payload.id)) {
    return reply(response, 400, { message: 'Ô chuồng không hợp lệ.' });
  }
  const before = save.inventory[species] ?? 0;
  const out = serverApply(save, [{ type: 'HARVEST', tileId: payload.id }], now, random);
  save = out.save;
  return reply(response, 200, {
    ...snapshot(), before, targetIds: [payload.id], results: out.results.map(({ ok }) => ok),
    message: out.results[0].message,
  });
}).listen(port, '127.0.0.1', () => console.log(`Chuồng P2 · http://127.0.0.1:${port}`));
