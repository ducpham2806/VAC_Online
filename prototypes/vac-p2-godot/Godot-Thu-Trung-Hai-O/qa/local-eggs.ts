import { createServer, type ServerResponse } from 'node:http';
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from '../../../../src/data/sliceContent';
import { plotId, REPAIRS } from '../../../../src/domain/estate';
import { findItem, growMs, isMature, MAX_POND_MUD } from '../../../../src/domain/farm';
import { boardOf, makeOrder } from '../../../../src/domain/orders';
import { SEASON_EPOCH_MS } from '../../../../src/domain/season';
import { serverApply } from '../../../../src/engine/sliceServer';
import { newSliceSave } from '../../../../src/game/slice/sliceSave';

const start = SEASON_EPOCH_MS + 86_400_000;
const random = () => 0.5;
const initial = newSliceSave(start);
const idsFor = (kind: 'HEN' | 'FISH') =>
  ANIMAL_SLOTS.filter((slot) => slot.kind === kind).map(({ x, y }) => plotId(x, y));
const regions = {
  coop: { ids: idsFor('HEN').slice(0, 2), species: SLOT_SPECIES.HEN },
  pond: { ids: idsFor('FISH'), species: SLOT_SPECIES.FISH },
  garden: { ids: initial.tiles.filter((tile) => tile.zoneType === 'LAND').slice(0, 2).map((tile) => tile.id), species: 'CROP_01' },
};
const hen = findItem(regions.coop.species);
const fish = findItem(regions.pond.species);
const rice = findItem(regions.garden.species);
if (!hen || !fish || !rice || regions.coop.ids.length !== 2 || regions.pond.ids.length !== 3 || regions.garden.ids.length !== 2) {
  throw new Error('Thiếu dữ liệu mẫu của Vườn, Ao hoặc Chuồng.');
}
const repaired = serverApply({
  ...initial, level: Math.max(sliceUnlockLevel(hen), sliceUnlockLevel(fish), sliceUnlockLevel(rice)),
  gold: REPAIRS.COOP.gold + 2 * hen.buyCostGold + 2 * fish.buyCostGold + 2 * rice.buyCostGold,
  inventory: { ...initial.inventory, ...REPAIRS.COOP.mats },
}, [{ type: 'REPAIR', structureId: 'COOP' }], start, random);
if (!repaired.results[0].ok) throw new Error(repaired.results[0].message);

let save = repaired.save;
const tileFor = (id: string) => save.tiles.find((tile) => tile.id === id);
// The first slot of each area starts ready. The second matures a minute later.
const fixtureItems = [
  { item: hen, ids: regions.coop.ids },
  { item: fish, ids: regions.pond.ids.slice(0, 2) },
  { item: rice, ids: regions.garden.ids },
];
const firstMaturity = start + Math.max(...fixtureItems.map(({ item }) => growMs(item, initial.region)));
const planting = fixtureItems.flatMap(({ item, ids }) => {
  const at = firstMaturity - growMs(item, initial.region);
  return ids.map((id, slot) => ({ id, species: item.id, at: at + slot * 60_000 }));
}).sort((a, b) => a.at - b.at);
for (const { id, species, at } of planting) {
  const out = serverApply(save, [{ type: 'PLANT', tileId: id, itemId: species }], at, random);
  if (!out.results[0].ok) throw new Error(out.results[0].message);
  save = out.save;
}
let now = firstMaturity;
// Seed one fixture order per harvest area. Both the requirements and payouts
// come from makeOrder, and the player starts without any of those goods.
const orderFixtures = [rice, fish, hen];
save = {
  ...save,
  orders: {
    slots: orderFixtures.map((item, index) => makeOrder([item.id], () => 0, index + 1)),
    readyAt: orderFixtures.map(() => 0),
    seq: orderFixtures.length,
  },
};

function inventorySnapshot() {
  return {
    rice: save.inventory[regions.garden.species] ?? 0,
    fish: save.inventory[regions.pond.species] ?? 0,
    eggs: save.inventory[regions.coop.species] ?? 0,
    wallet: save.gold,
  };
}

function htxSnapshot() {
  return {
    ...inventorySnapshot(),
    board: boardOf(save).slots.map((order) => order && ({
      id: order.id, reward: order.gold, xp: order.xp,
      lines: order.lines.map(({ itemId, qty }) => ({
        itemId, qty, name: findItem(itemId)?.name ?? itemId, have: save.inventory[itemId] ?? 0,
      })),
    })),
    greens: save.inventory.CROP_02 ?? 0,
    level: save.level,
    xp: save.xp,
  };
}

type Region = keyof typeof regions;

function snapshot(region: Region) {
  const { species, ids } = regions[region];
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
    ...(region === 'pond' ? { mud: save.pondMudCounter, mudCap: MAX_POND_MUD } : {}),
  };
}

function reply(response: ServerResponse, status: number, payload: unknown) {
  response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(payload));
}

const port = Number(process.env.VAC_P2_EGGS_PORT || 8800);
createServer(async (request, response) => {
  const path = request.url ?? '';
  if (request.method === 'GET' && path === '/inventory') return reply(response, 200, inventorySnapshot());
  if (request.method === 'GET' && path === '/htx/board') return reply(response, 200, htxSnapshot());
  const delivery = path === '/htx/deliver';
  const area = path.split('/')[1];
  const region: Region = area === 'garden' || area === 'pond' ? area : 'coop';
  const { species, ids } = regions[region];
  if (request.method === 'GET' && path === '/' + region) return reply(response, 200, snapshot(region));
  const prefix = region === 'coop' ? '' : '/' + region;
  if (request.method === 'POST' && path === prefix + '/advance') {
    now = Math.max(now, ...ids.map((id) => tileFor(id)?.matureAt ?? now));
    return reply(response, 200, snapshot(region));
  }
  if (request.method !== 'POST' || (!delivery && path !== prefix + '/harvest')) {
    return reply(response, 404, { message: 'Không tìm thấy thao tác.' });
  }
  const invalid = { message: delivery ? 'Phiếu không hợp lệ.' : 'Ô thu không hợp lệ.' };
  let raw = '';
  for await (const chunk of request) {
    raw += String(chunk);
    if (raw.length > 512) return reply(response, 400, invalid);
  }
  let payload: unknown;
  try {
    payload = JSON.parse(raw);
  } catch {
    return reply(response, 400, invalid);
  }
  if (delivery) {
    if (!payload || typeof payload !== 'object' || !('slot' in payload) || !('id' in payload) ||
        typeof payload.slot !== 'number' || !Number.isInteger(payload.slot) ||
        typeof payload.id !== 'number' || !Number.isInteger(payload.id)) {
      return reply(response, 400, invalid);
    }
    const { slot, id } = payload;
    const order = boardOf(save).slots[slot];
    if (!order || order.id !== id) {
      return reply(response, 200, { ...htxSnapshot(), ok: false, message: 'Phiếu đã đổi. Hãy kiểm tra phiếu đang hiện.' });
    }
    const out = serverApply(save, [{ type: 'DELIVER_ORDER', slot }], now, () => 0);
    save = out.save;
    const result = out.results[0];
    return reply(response, 200, {
      ...htxSnapshot(), action: 'DELIVER_ORDER', ok: result.ok, message: result.message,
      slot, from: order.id, to: boardOf(save).slots[slot]?.id ?? null,
      gold: out.ledger.find((entry) => entry.reason === 'DELIVER_ORDER')?.delta ?? 0,
    });
  }
  if (!payload || typeof payload !== 'object' || !('id' in payload) ||
      typeof payload.id !== 'string' || !ids.includes(payload.id)) {
    return reply(response, 400, invalid);
  }
  const before = save.inventory[species] ?? 0;
  const out = serverApply(save, [{ type: 'HARVEST', tileId: payload.id }], now, random);
  save = out.save;
  const state = snapshot(region);
  return reply(response, 200, {
    ...state, before, targetIds: [payload.id], results: out.results.map(({ ok }) => ok),
    ...(region !== 'coop' ? { qty: state.after - before } : {}),
    message: out.results[0].message,
  });
}).listen(port, '127.0.0.1', () => console.log(`Nông trại P2 · http://127.0.0.1:${port}`));
