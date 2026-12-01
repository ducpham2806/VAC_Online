import { expect, it } from 'vitest';
import { estateOf, plotId, reclaimCost, RECLAIM_REGIONS } from '../src/domain/estate';
import { EXPAND_FENG_SHUI, EXPAND_STAMINA, EXPAND_XP, type FarmSave } from '../src/domain/farm';
import { applyXp } from '../src/domain/progression';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type WorkView = {
  fields: number;
  reclaimed: number;
  gold: number;
  stamina: number;
  groups: { jobs: { id: string; confirm?: string }[] }[];
};
type WorkReceipt = WorkView & { ok: boolean; message: string };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());
const withTilesById = (state: Snapshot): Snapshot => ({
  ...state, save: { ...state.save, tiles: [...state.save.tiles].sort((a, b) => a.id.localeCompare(b.id)) },
});
const reclaimId = (region: number) => `reclaim:${region}`;
const offers = (view: WorkView) => view.groups.flatMap(({ jobs }) => jobs).filter(({ id }) => id.startsWith('reclaim:'));

it('GP-14 qua dispatcher: mở vùng đúng thứ tự, thiếu một vàng không đổi bản lưu, đủ đúng giá chỉ mở một lần', () => {
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  seed.save.staminaUpdatedAt = seed.now;
  seed.save.gold = reclaimCost(0) + reclaimCost(1) - 1;
  let session = createFarmSession({ ...opts, persisted: seed });

  const get = (): WorkView => {
    const result = session.dispatch('GET', '/work', '');
    expect(result.status).toBe(200);
    return result.payload as WorkView;
  };
  const post = (region: number): WorkReceipt => {
    const result = session.dispatch('POST', '/work/run', JSON.stringify({ id: reclaimId(region), confirmed: true }));
    expect(result.status).toBe(200);
    return result.payload as WorkReceipt;
  };
  const expectOffer = (region: number) => {
    expect(offers(get())).toMatchObject([{ id: reclaimId(region), confirm: expect.stringContaining('Chi phí') }]);
  };
  const expectNeutral = (region: number, reason: string, allowTileReordering = false) => {
    const starting = session.serialize();
    const board = get();
    expect(post(region)).toMatchObject({ ...board, ok: false, message: expect.stringContaining(reason) });
    if (allowTileReordering) {
      // serverApply reconciles newly appended LAND before animal slots; no record may change.
      expect(withTilesById(snapshot(session))).toStrictEqual(withTilesById(JSON.parse(starting)));
    } else {
      expect(session.serialize()).toBe(starting);
    }
    expect(get()).toEqual(board);
  };
  const accept = (index: number) => {
    const { save: before, now } = snapshot(session);
    const view = get();
    const region = RECLAIM_REGIONS[index];
    const newIds = region.map(({ x, y }) => plotId(x, y)).sort();
    const gold = before.gold - reclaimCost(index);
    const stamina = before.stamina - EXPAND_STAMINA;
    const progress = applyXp(before.level, before.xp, EXPAND_XP);
    const receipt = post(index);
    expect(receipt).toMatchObject({
      ok: true, reclaimed: index + 1, fields: view.fields + newIds.length,
      gold, stamina, message: expect.stringContaining(`Khai hoang xong vùng ${index + 1}`),
    });
    expect(get()).toMatchObject({ reclaimed: receipt.reclaimed, fields: receipt.fields, gold, stamina });
    const after = snapshot(session);
    expect(after.now).toBe(now);
    expect(after.save).toMatchObject({
      gold, stamina, level: progress.level, xp: progress.xp,
      fengShuiScore: before.fengShuiScore + EXPAND_FENG_SHUI,
      estate: { ...estateOf(before), reclaimed: index + 1 },
    });
    expect(after.save.inventory).toStrictEqual(before.inventory);
    const existingIds = new Set(before.tiles.map(({ id }) => id));
    const added = after.save.tiles.filter(({ id }) => !existingIds.has(id));
    expect(after.save.tiles.filter(({ id }) => existingIds.has(id))).toStrictEqual(before.tiles);
    expect(added.map(({ id }) => id).sort()).toEqual(newIds);
    for (const tile of added) {
      expect(tile).toMatchObject({
        id: plotId(tile.tileX, tile.tileY), zoneType: 'LAND', itemId: null,
        plantedAt: null, matureAt: null, watered: false, mudApplied: false,
        isGolden: false, totalYield: 0, remainingYield: 0,
      });
    }
  };

  expectOffer(0);
  expectNeutral(1, 'Việc đã đổi');
  accept(0);
  expectNeutral(0, 'Việc đã đổi');

  expectOffer(1);
  expect(get().gold).toBe(reclaimCost(1) - 1);
  expectNeutral(1, `cần ${reclaimCost(1)}`, true);
  const short = snapshot(session);
  session = createFarmSession({ ...opts, persisted: short });
  expect(snapshot(session)).toStrictEqual(short);
  expectNeutral(1, `cần ${reclaimCost(1)}`);

  // Restore the same fictitious farm with one more gold; only the boundary changes.
  const exact = snapshot(session);
  exact.save.gold = reclaimCost(1);
  session = createFarmSession({ ...opts, persisted: exact });
  expect(snapshot(session)).toStrictEqual(exact);
  expectNeutral(0, 'Việc đã đổi');
  expectOffer(1);
  accept(1);
  expect(get().gold).toBe(0);
  expect(offers(get())).toEqual([]);
  expectNeutral(1, 'Việc đã đổi');
});
