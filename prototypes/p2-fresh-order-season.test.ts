import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { GAME_CATALOG } from '../src/data/masterData';
import { CROP_SEASONS } from '../src/data/seasons';
import { findItem, type FarmSave } from '../src/domain/farm';
import { boardOf, emptyBoard, makeOrder, orderPool } from '../src/domain/orders';
import { canSowInSeason, SEASON_EPOCH_MS, SEASON_LENGTH_DAYS, SEASON_ORDER, seasonAt } from '../src/domain/season';
import { parseActions, serverApply } from '../src/engine/sliceServer';
import { newSliceSave } from '../src/game/slice/sliceSave';

const summer = SEASON_EPOCH_MS + SEASON_LENGTH_DAYS * 86_400_000;
const mut = process.env.VAC_GP20_CURRENT_ONLY === '1';
const pure = <T>(s: T): T => JSON.parse(JSON.stringify(s));
function run(s: FarmSave, ...intents: unknown[]) {
  const actions = parseActions(pure(intents));
  if (!actions) throw Error('Invalid fixture actions.');
  return serverApply(pure(s), actions, summer, () => 0);
}
// Same eligibility dimensions as the read-only LT-05 preview. This does not write a game board.
function previewPool(level: number, now: number) {
  const current = seasonAt(now).season;
  const previous = SEASON_ORDER[(SEASON_ORDER.indexOf(current)+SEASON_ORDER.length-1)%SEASON_ORDER.length]!;
  return GAME_CATALOG.filter(c => c.unlockWave === 1 && c.unlockLevel <= level &&
    (c.region === 'NORTH' || c.region === 'ALL') &&
    (c.category === 'ANIMAL' || c.category === 'AQUA' ||
      (c.category === 'CROP' && (canSowInSeason(CROP_SEASONS[c.id],current) ||
        (!mut && canSowInSeason(CROP_SEASONS[c.id],previous)))))).map(c=>c.id);
}
function controlled(pool: readonly string[], itemId: string, id: number) {
  const roll = (pool.indexOf(itemId)+0.5)/pool.length;
  if (roll < 0) return null;
  const draws = [0,roll,0];
  return makeOrder(pool, () => draws.shift() ?? 0, id);
}
const sampleIds = ['CROP_03', 'CROP_04'] as const;
const empty: FarmSave = { ...newSliceSave(summer - 1), level: 3, inventory: {}, orders: emptyBoard() };
const refresh = run(empty, {type:'REFRESH_ORDERS'});
const old = boardOf(refresh.save).slots[0]!;
const oldStock = Object.fromEntries(old.lines.map(line => [line.itemId, line.qty]));
const paid = run({...refresh.save, inventory:oldStock}, {type:'DELIVER_ORDER',slot:0});
it('keeps P1 refresh and paid replacement current-season only', () => {
  expect(seasonAt(summer-1).season).toBe('XUAN');
  expect(seasonAt(summer).season).toBe('HA');
  expect(refresh.results[0]?.ok).toBe(true);
  expect(paid.results[0]?.ok).toBe(true);
  expect(paid.save.level).toBe(3);
  expect(boardOf(paid.save).slots[0]?.id).not.toBe(old.id);
  expect(paid.ledger).toHaveLength(1);
  for (const save of [refresh.save, paid.save]) {
    for (const id of sampleIds) {
      expect(orderPool(save, 'HA')).not.toContain(id);
      expect(boardOf(save).slots.flatMap(o=>o?.lines ?? []).map(l=>l.itemId)).not.toContain(id);
      expect(save.inventory[id] ?? 0).toBe(0);
    }
  }
});
it.each(sampleIds)('has stock-independent current-or-previous candidates in both preview contexts: %s', id => {
  expect(previewPool(1,summer)).not.toContain(id);
  expect(previewPool(3,summer)).toContain(id);
  expect(previewPool(paid.save.level,summer)).toContain(id);
  const locked = GAME_CATALOG.filter(c=>c.unlockWave===2 || c.region==='CENTRAL' || c.region==='SOUTH');
  expect(locked.some(c=>previewPool(3,summer).includes(c.id))).toBe(false);
  const tileId = empty.tiles.find(t=>t.zoneType==='LAND')!.id;
  const sow = run(empty,{type:'PLANT',tileId,itemId:id});
  expect(sow.results[0]?.ok).toBe(false);
  expect(sow.results[0]?.message).toMatch(/mùa/i);
  expect(sow.save.tiles).toEqual(empty.tiles);
  for (const [source, seq] of [[empty,boardOf(refresh.save).seq], [paid.save, boardOf(paid.save).seq]] as const) {
    const cand = controlled(previewPool(source.level, summer),id,seq+1);
    expect(cand?.lines.map(line=>line.itemId)).toEqual([id]);
    expect(source.inventory[id] ?? 0).toBe(0);
    const fixture = {...source, orders:{...emptyBoard(), slots:[cand,null,null],seq:seq+1}};
    const ship = run(fixture,{type:'DELIVER_ORDER',slot:0});
    expect(ship.results[0]?.ok).toBe(false);
    expect(ship.results[0]?.message).toMatch(/Còn thiếu/);
    expect(ship.ledger).toEqual([]);
    expect(ship.save.gold).toBe(source.gold);
    expect(boardOf(ship.save).slots[0]).toEqual(cand);
  }
});
it('emits separate eligibility, stock and sowing flags for both candidate contexts', () => {
  const labels = ['Làm mới chỗ trống', 'So đơn thay sau giao'];
  const rows = sampleIds.map(id=>({id,name:findItem(id)!.name,steps:[empty,paid.save].map((source,i)=>{
    const pool = previewPool(source.level,summer);
    return {label:labels[i],stock: source.inventory[id] ?? 0,
      sowable:canSowInSeason(CROP_SEASONS[id], 'HA'),
      p1:orderPool(source,'HA').includes(id),
      needed:controlled(pool,id,i+1)?.lines[0]?.qty??null, eligible:pool.includes(id)};
  })}));
  if (process.env.VAC_GP20_JSON) writeFileSync(process.env.VAC_GP20_JSON,JSON.stringify(rows,null,2)+'\n');
});
