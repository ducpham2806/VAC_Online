import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Coop = { at: number; after: number; board: {
  id: string; stocked: boolean; mature: boolean; cycles: number; matureAt: number | null;
}[] };
type Harvest = Coop & { before: number; targetIds: string[]; results: boolean[]; message: string };
type Work = { gold: number; xp: number; groups: { jobs: { id: string }[] }[] };
type WorkReceipt = Work & { ok: boolean; message: string };
type Inventory = { eggs: number; wallet: number; fish: number; rice: number; stamina: number };
const hen = 'ANI_01';
const counter = `HARVEST:${hen}`;

it.each([0, 1] as const)('GP-13/14 qua dispatcher P2: thu lứa trứng cuối chỉ trống ô đã chọn (%i), thả lại đúng một lần', (pickIndex) => {
  const opts = { fullStamina: true }; // Default session has two genuinely stocked Gà Ri slots.
  let session = createFarmSession(opts);
  const snapshot = (): Snapshot => JSON.parse(session.serialize());
  const seed = snapshot();
  seed.save = {
    ...seed.save, gold: 120, level: 4, xp: 0, staminaUpdatedAt: seed.now,
    inventory: { ...seed.save.inventory, [hen]: 3, AQUA_01: 4 },
  };
  session = createFarmSession({ ...opts, persisted: seed });
  const call = <T>(method: 'GET' | 'POST', path: string, raw = ''): T => {
    const res = session.dispatch(method, path, raw);
    expect(res.status).toBe(200);
    return res.payload as T;
  };
  const coop = () => call<Coop>('GET', '/coop');
  const work = () => call<Work>('GET', '/work');
  const inventory = () => call<Inventory>('GET', '/inventory');
  const advance = () => call<Coop>('POST', '/advance');
  const has = (view: Work, id: string) => view.groups.some(({ jobs }) => jobs.some((job) => job.id === id));
  const reopen = () => {
    const raw = session.serialize();
    session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
    expect(session.serialize()).toBe(raw);
  };

  const opening = advance();
  expect(opening.board).toHaveLength(2);
  const target = opening.board[pickIndex], neighbor = opening.board[1 - pickIndex];
  expect(target.id).not.toBe(neighbor.id);
  for (const row of [target, neighbor]) expect(row).toMatchObject({ stocked: true, mature: true, cycles: 5 });
  const targetRow = () => coop().board.find(({ id }) => id === target.id);
  const neighborRow = () => coop().board.find(({ id }) => id === neighbor.id);
  const harvestId = `harvest:${target.id}`, plantId = `plant:${target.id}`;
  const harvestBody = JSON.stringify({ id: target.id });
  const workHarvestBody = JSON.stringify({ id: harvestId });
  const plantBody = JSON.stringify({ id: plantId });
  const pick = () => call<Harvest>('POST', '/harvest', harvestBody);
  const submit = (raw: string) => call<WorkReceipt>('POST', '/work/run', raw);
  const stockAndNeighbor = (eggs: number, wallet: number) => {
    expect(coop().after).toBe(eggs);
    expect(inventory()).toMatchObject({ eggs, wallet, fish: 4 });
    expect(neighborRow()).toStrictEqual(neighbor);
    expect(has(work(), `harvest:${neighbor.id}`)).toBe(true);
  };
  const refuseHarvest = (reason: string) => {
    const before = session.serialize(), view = coop(), stock = inventory();
    expect(pick()).toMatchObject({
      ...view, targetIds: [target.id], results: [false], before: view.after,
      message: expect.stringContaining(reason),
    });
    expect(session.serialize()).toBe(before);
    expect(coop()).toStrictEqual(view);
    expect(inventory()).toStrictEqual(stock);
  };
  const refuseWork = (raw: string, reason: string) => {
    const before = session.serialize(), view = work();
    expect(submit(raw)).toMatchObject({ ...view, ok: false, message: expect.stringContaining(reason) });
    expect(session.serialize()).toBe(before);
  };

  // Play all cycles through the real coop route; never edit a cycle counter.
  for (let left = 5; left > 0; left--) {
    if (left !== 5) {
      const due = targetRow()?.matureAt;
      expect(due).toBeGreaterThan(coop().at);
      expect(advance().at).toBe(due);
    }
    expect(targetRow()).toMatchObject({ stocked: true, mature: true, cycles: left });
    expect(has(work(), harvestId)).toBe(true);
    expect(has(work(), plantId)).toBe(false);
    const before = snapshot(), eggs = before.save.inventory[hen];
    expect(pick()).toMatchObject({ targetIds: [target.id], results: [true], before: eggs, after: eggs + 1 });
    const after = snapshot();
    expect(after.save.inventory).toStrictEqual({ ...before.save.inventory, [hen]: eggs + 1 });
    expect(after.save.counters?.[counter]).toBe((before.save.counters?.[counter] ?? 0) + 1);
    expect(after.save.tiles.filter(({ id }) => id !== target.id))
      .toStrictEqual(before.save.tiles.filter(({ id }) => id !== target.id));
    expect(after.save).toMatchObject({ gold: 120, xp: before.save.xp + 4 });
    stockAndNeighbor(eggs + 1, 120);
    if (left === 5) refuseHarvest('Chưa chín');
  }

  const expectEmpty = () => {
    expect(targetRow()).toMatchObject({ stocked: false, mature: false, cycles: 0, matureAt: null });
    expect(has(work(), harvestId)).toBe(false);
    expect(has(work(), plantId)).toBe(true);
    stockAndNeighbor(8, 120);
    refuseHarvest('Ô này đang trống');
    refuseWork(workHarvestBody, 'Việc đã đổi');
  };
  expectEmpty();
  reopen();
  expectEmpty();

  const beforePlant = snapshot(), eggsBefore = inventory();
  const bought = submit(plantBody);
  expect(bought).toMatchObject({ ok: true, gold: 80, xp: 20, message: expect.stringContaining('(-40 🪙)') });
  expect(has(bought, plantId)).toBe(false);
  expect(has(bought, harvestId)).toBe(true);
  const afterPlant = snapshot();
  expect(afterPlant.now).toBe(beforePlant.now);
  expect(afterPlant.save.inventory).toStrictEqual(beforePlant.save.inventory);
  expect(afterPlant.save.counters).toStrictEqual(beforePlant.save.counters);
  expect(afterPlant.save.tiles.find(({ id }) => id === target.id)).toMatchObject({
    itemId: hen, plantedAt: afterPlant.now, matureAt: afterPlant.now + 900_000, harvestsLeft: 5,
  });
  expect(afterPlant.save.tiles.filter(({ id }) => id !== target.id))
    .toStrictEqual(beforePlant.save.tiles.filter(({ id }) => id !== target.id));
  const expectRestocked = () => {
    expect(targetRow()).toMatchObject({ stocked: true, mature: false, cycles: 5, matureAt: afterPlant.now + 900_000 });
    expect(inventory()).toStrictEqual({ ...eggsBefore, wallet: 80 });
    stockAndNeighbor(8, 80);
    refuseWork(plantBody, 'Việc đã đổi');
    refuseHarvest('Chưa chín');
    refuseWork(workHarvestBody, 'Chưa chín');
  };
  expectRestocked();
  reopen();
  expectRestocked();
});
