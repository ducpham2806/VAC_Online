import { expect, it } from 'vitest';
import { MUD_ITEM_ID, type FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Pond = { at: number; mud: number; mudCap: number; after: number; board: {
  id: string; stocked: boolean; mature: boolean; cycles: number; matureAt: number | null;
}[] };
type Receipt = Pond & { before: number; targetIds: string[]; qty: number; results: boolean[]; message: string };
type Work = { gold: number; mud: number; xp: number; stamina: number; groups: { jobs: { id: string }[] }[] };
type Inventory = { fish: number; rice: number; mudBuckets: number; wallet: number; stamina: number };
const fish = 'AQUA_01';
const harvestCounter = `HARVEST:${fish}`;

it.each([0, 1] as const)(
  'GP-12/13 qua dispatcher: thu cá ô %i khi ao đầy, vét một lần rồi bắt đầu tích bùn lại',
  (index) => {
    const opts = { workFixture: true, fullStamina: true };
    let session = createFarmSession(opts);
    const snapshot = (): Snapshot => JSON.parse(session.serialize());
    const seed = snapshot();
    seed.save = {
      ...seed.save, pondMudCounter: 10, stamina: 3, staminaUpdatedAt: seed.now, level: 4, xp: 0,
      inventory: { ...seed.save.inventory, [fish]: 5, CROP_01: 3, [MUD_ITEM_ID]: 2 },
    };
    session = createFarmSession({ ...opts, persisted: seed });

    const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
      const res = session.dispatch(method, path, raw);
      expect(res.status).toBe(200);
      return res.payload as T;
    };
    const pond = () => call<Pond>('GET', '/pond');
    const work = () => call<Work>('GET', '/work');
    const inventory = () => call<Inventory>('GET', '/inventory');
    const pick = (raw: string) => call<Receipt>('POST', '/pond/harvest', raw);
    const reopen = () => {
      const raw = session.serialize();
      session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
      expect(session.serialize()).toBe(raw);
    };

    const ongoing = pond();
    expect(ongoing).toMatchObject({ mud: 10, mudCap: 10, after: 5 });
    const ready = call<Pond>('POST', '/pond/advance');
    const stocked = ready.board.filter(({ stocked }) => stocked);
    expect(stocked).toHaveLength(2);
    const target = stocked[index], neighbor = stocked[1 - index];
    expect(target.id).not.toBe(neighbor.id);
    expect(ready.at).toBeGreaterThan(ongoing.at);
    expect(ready.at).toBe(Math.max(...stocked.map(({ matureAt }) => matureAt ?? 0)));
    for (const row of stocked) expect(row).toMatchObject({ mature: true, cycles: 3 });
    const targetBody = JSON.stringify({ id: target.id });
    const neighborBody = JSON.stringify({ id: neighbor.id });

    const accept = (plot: (typeof stocked)[number], raw: string, mud: number) => {
      const before = snapshot(), oldFish = before.save.inventory[fish];
      const receipt = pick(raw);
      expect(receipt).toMatchObject({
        at: ready.at, targetIds: [plot.id], results: [true], before: oldFish, qty: 1, after: oldFish + 1,
        mud, mudCap: 10,
      });
      expect(receipt.board.find(({ id }) => id === plot.id)).toMatchObject({
        stocked: true, mature: false, cycles: 2,
      });
      expect(pond()).toMatchObject({ mud, after: oldFish + 1, board: receipt.board });
      const after = snapshot();
      expect(after.save.tiles.filter(({ id }) => id !== plot.id))
        .toStrictEqual(before.save.tiles.filter(({ id }) => id !== plot.id));
      expect(after.save.inventory).toStrictEqual({ ...before.save.inventory, [fish]: oldFish + 1 });
      expect(after.save.counters).toStrictEqual({
        ...before.save.counters, [harvestCounter]: (before.save.counters?.[harvestCounter] ?? 0) + 1,
      });
      expect(after.save).toMatchObject({
        pondMudCounter: mud, gold: before.save.gold, stamina: before.save.stamina, xp: before.save.xp + 5,
      });
      expect(work()).toMatchObject({ gold: before.save.gold, stamina: before.save.stamina, xp: before.save.xp + 5 });
      expect(inventory()).toMatchObject({ fish: oldFish + 1, rice: 3, wallet: before.save.gold });
    };
    const refuse = (plotId: string, raw: string) => {
      const before = session.serialize(), view = pond(), stock = inventory(), jobs = work();
      expect(pick(raw)).toMatchObject({
        ...view, targetIds: [plotId], results: [false], before: view.after, qty: 0,
        message: expect.stringContaining('Chưa chín'),
      });
      expect(session.serialize()).toBe(before);
      expect(pond()).toStrictEqual(view);
      expect(inventory()).toStrictEqual(stock);
      expect(work()).toStrictEqual(jobs);
    };
    const neighborStillRipe = () => expect(pond().board.find(({ id }) => id === neighbor.id)).toStrictEqual(neighbor);

    accept(target, targetBody, 10); // Full mud is not a gate for receiving the fish.
    refuse(target.id, targetBody);
    neighborStillRipe();
    reopen();
    expect(pond()).toMatchObject({ mud: 10, after: 6 });
    refuse(target.id, targetBody);
    neighborStillRipe();

    const beforeDredge = snapshot(), fullPond = pond(), fullStock = inventory();
    expect(work().groups.some(({ jobs }) => jobs.some(({ id }) => id === 'dredge'))).toBe(true);
    const dredged = call<Work & { ok: boolean; message: string }>(
      'POST', '/work/run', JSON.stringify({ id: 'dredge' }),
    );
    expect(dredged).toMatchObject({ ok: true, gold: seed.save.gold, mud: 5, stamina: 0, xp: 25 });
    expect(pond()).toStrictEqual({ ...fullPond, mud: 0 });
    expect(inventory()).toStrictEqual({ ...fullStock, mudBuckets: 5, stamina: 0 });
    expect(snapshot()).toStrictEqual({
      ...beforeDredge, save: {
        ...beforeDredge.save, pondMudCounter: 0, stamina: 0, xp: 25,
        inventory: { ...beforeDredge.save.inventory, [MUD_ITEM_ID]: 5 },
        counters: { ...beforeDredge.save.counters, DREDGE: (beforeDredge.save.counters?.DREDGE ?? 0) + 1 },
      },
    });
    reopen();
    expect(pond()).toMatchObject({ mud: 0, after: 6 });
    refuse(target.id, targetBody);
    neighborStillRipe();

    // Only this separately addressed harvest starts accumulating mud again.
    accept(neighbor, neighborBody, 1);
    expect(inventory()).toMatchObject({ fish: 7, mudBuckets: 5, stamina: 0, wallet: seed.save.gold });
    reopen();
    expect(pond()).toMatchObject({ mud: 1, after: 7 });
    refuse(neighbor.id, neighborBody);
  },
);
