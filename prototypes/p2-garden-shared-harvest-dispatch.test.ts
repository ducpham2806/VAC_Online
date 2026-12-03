import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Garden = { at: number; after: number; board: { id: string; stocked: boolean; mature: boolean; matureAt: number | null }[] };
type GardenReceipt = Garden & { before: number; targetIds: string[]; results: boolean[]; qty: number; message: string };
type Work = {
  gold: number; xp: number; stamina: number;
  ingredients: { id: string; have: number }[];
  groups: { jobs: { id: string }[] }[];
};
type WorkReceipt = Work & { ok: boolean; message: string };
type Route = 'work' | 'garden';
const rice = 'CROP_01';
const harvestCounter = `HARVEST:${rice}`;

it.each([['work', 'garden', 0], ['work', 'garden', 1], ['garden', 'work', 0], ['garden', 'work', 1]] as const)(
  'GP-11 qua dispatcher: gặt ở %s rồi %s, chọn ô đích ban đầu %i',
  (first, second, firstIndex) => {
    const opts = { workFixture: true, fullStamina: true };
    let session = createFarmSession(opts);
    const snapshot = (): Snapshot => JSON.parse(session.serialize());
    const seed = snapshot();
    seed.save = {
      ...seed.save, level: 4, xp: 0, staminaUpdatedAt: seed.now,
      inventory: { ...seed.save.inventory, [rice]: 3, AQUA_01: 4 },
    };
    session = createFarmSession({ ...opts, persisted: seed });

    const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
      const result = session.dispatch(method, path, raw);
      expect(result.status).toBe(200);
      return result.payload as T;
    };
    const garden = () => call<Garden>('GET', '/garden');
    const work = () => call<Work>('GET', '/work');
    const inventory = () => call<{ rice: number; fish: number; wallet: number; stamina: number }>('GET', '/inventory');
    const jobId = (tileId: string) => `harvest:${tileId}`;
    const offers = (view: Work, tileId: string) =>
      view.groups.some(({ jobs }) => jobs.some(({ id }) => id === jobId(tileId)));
    const workRice = (view: Work) => view.ingredients.find(({ id }) => id === rice)?.have;
    const gardenPost = (raw: string) => call<GardenReceipt>('POST', '/garden/harvest', raw);
    const workPost = (raw: string) => call<WorkReceipt>('POST', '/work/run', raw);
    const bodies = (tileId: string) => ({
      garden: JSON.stringify({ id: tileId }),
      work: JSON.stringify({ id: jobId(tileId) }),
    });
    const reopen = () => {
      const raw = session.serialize();
      session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
      expect(session.serialize()).toBe(raw);
    };

    const initial = garden();
    expect(initial.board).toHaveLength(2);
    expect(initial.board.filter(({ stocked, mature }) => stocked && !mature)).toHaveLength(1);
    const ready = call<Garden>('POST', '/garden/advance');
    const a = ready.board[firstIndex], b = ready.board[1 - firstIndex];
    expect(a.id).not.toBe(b.id);
    expect(ready.at).toBeGreaterThan(initial.at);
    expect(ready.at).toBe(Math.max(...ready.board.map(({ matureAt }) => matureAt ?? 0)));
    for (const plot of [a, b]) {
      expect(plot).toMatchObject({ stocked: true, mature: true });
      expect(offers(work(), plot.id)).toBe(true);
      const tile = snapshot().save.tiles.find(({ id }) => id === plot.id);
      expect(tile).toMatchObject({ zoneType: 'LAND', itemId: rice, isGolden: false });
    }
    expect(garden().after).toBe(3);
    expect(workRice(work())).toBe(3);
    expect(inventory().rice).toBe(3);
    const cachedA = bodies(a.id), cachedB = bodies(b.id);

    const accept = (route: Route, target: string, raw: { work: string; garden: string }) => {
      const before = snapshot(), oldRice = before.save.inventory[rice];
      // Ordinary CROP_01 is +2 rice and +1 XP; harvesting does not pay gold.
      if (route === 'work') {
        const receipt = workPost(raw.work);
        expect(receipt).toMatchObject({ ok: true, xp: before.save.xp + 1, gold: before.save.gold });
        expect(receipt.message).toContain('+2 vào Kho');
        expect(offers(receipt, target)).toBe(false);
        expect(workRice(receipt)).toBe(oldRice + 2);
      } else {
        expect(gardenPost(raw.garden)).toMatchObject({
          targetIds: [target], results: [true], qty: 2, before: oldRice, after: oldRice + 2,
        });
      }
      const { save, now } = snapshot();
      expect(now).toBe(before.now);
      expect(save.inventory).toStrictEqual({ ...before.save.inventory, [rice]: oldRice + 2 });
      expect(save.counters).toStrictEqual({
        ...before.save.counters, [harvestCounter]: (before.save.counters?.[harvestCounter] ?? 0) + 1,
      });
      expect(save.tiles.filter(({ id }) => id !== target)).toStrictEqual(before.save.tiles.filter(({ id }) => id !== target));
      expect(garden().board.find(({ id }) => id === target)).toMatchObject({ stocked: false, mature: false, matureAt: null });
      expect(save).toMatchObject({ gold: before.save.gold, xp: before.save.xp + 1, stamina: before.save.stamina });
      expect(garden().after).toBe(oldRice + 2);
      expect(workRice(work())).toBe(oldRice + 2);
      expect(inventory()).toMatchObject({ rice: oldRice + 2, fish: 4, wallet: before.save.gold });
      expect(offers(work(), target)).toBe(false);
    };
    const stale = (target: string, cached: { work: string; garden: string }) => {
      const raw = session.serialize(), originalGarden = garden(), originalInventory = inventory(), originalWork = work();
      expect(gardenPost(cached.garden)).toMatchObject({
        ...originalGarden, targetIds: [target], results: [false], qty: 0, before: originalGarden.after,
        message: expect.stringContaining('Ô này đang trống'),
      });
      expect(session.serialize()).toBe(raw);
      expect(workPost(cached.work)).toMatchObject({
        ...originalWork, ok: false, message: expect.stringContaining('Việc đã đổi'),
      });
      expect(session.serialize()).toBe(raw);
      expect(garden()).toStrictEqual(originalGarden);
      expect(work()).toStrictEqual(originalWork);
      expect(inventory()).toStrictEqual(originalInventory);
    };

    accept(first, a.id, cachedA);
    expect(garden().board.find(({ id }) => id === b.id)).toStrictEqual(b);
    expect(offers(work(), b.id)).toBe(true);
    stale(a.id, cachedA);
    reopen();
    expect(garden().board.find(({ id }) => id === b.id)).toStrictEqual(b);
    stale(a.id, cachedA);

    accept(second, b.id, cachedB);
    expect(garden().after).toBe(7);
    stale(b.id, cachedB);
    reopen();
    expect(inventory().rice).toBe(7);
    stale(b.id, cachedB);
  },
);
