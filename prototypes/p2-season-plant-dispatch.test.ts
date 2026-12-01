import { expect, it } from 'vitest';
import type { FarmSave } from '../src/domain/farm';
import { COUNTER } from '../src/domain/quests';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Session = ReturnType<typeof createFarmSession>;
type Snapshot = { save: FarmSave; now: number };
type Job = { id: string; label: string };
type WorkView = { gold: number; stamina: number; xp: number; groups: { jobs: Job[] }[] };
type WorkReceipt = WorkView & { ok: boolean; message: string };
const snapshot = (session: Session): Snapshot => JSON.parse(session.serialize());

it('GP-20 qua dispatcher: nút gieo Ngô đã cũ ở đầu Hạ bị từ chối, cây gieo cuối Xuân vẫn thu đúng lúc', () => {
  const corn = 'CROP_03', summerControl = 'CROP_02';
  // GP-20: following the 5 January season anchor, the first Ha starts on
  // Monday 12 January 2026 at 00:00 VN (UTC+07).
  const summer = Date.UTC(2026, 0, 11, 17), lastSpringMs = summer - 1;
  const opts = { workFixture: true, fullStamina: true };
  const seed = snapshot(createFarmSession(opts));
  const [plantedPlot, heldPlot] = seed.save.tiles.filter((tile) => tile.zoneType === 'LAND' && tile.itemId === null);
  if (!plantedPlot || !heldPlot || seed.save.region !== 'NORTH') throw new Error('Thiếu hai ô trống ở Bắc Bộ.');
  seed.now = lastSpringMs;
  seed.save.gold = 20;
  seed.save.xp = 0;
  seed.save.staminaUpdatedAt = seed.now;
  seed.save.inventory[corn] = 3; // Harvested produce, not a stock of seeds.
  let session = createFarmSession({ ...opts, persisted: seed });

  const work = (): WorkView => {
    const res = session.dispatch('GET', '/work', '');
    expect(res.status).toBe(200);
    return res.payload as WorkView;
  };
  const job = (id: string) => work().groups.flatMap(({ jobs }) => jobs).find((offer) => offer.id === id);
  const post = (id: string): WorkReceipt => {
    const res = session.dispatch('POST', '/work/run', JSON.stringify({ id }));
    expect(res.status).toBe(200);
    return res.payload as WorkReceipt;
  };
  const getTile = (id: string, state = snapshot(session)) => {
    const plot = state.save.tiles.find((entry) => entry.id === id);
    if (!plot) throw new Error(`Không thấy ô ${id}.`);
    return plot;
  };
  const expectNeutral = (id: string, text: string) => {
    const before = session.serialize();
    const view = work();
    expect(post(id)).toMatchObject({ ...view, ok: false, message: expect.stringContaining(text) });
    expect(session.serialize()).toBe(before);
    expect(work()).toEqual(view);
  };
  const reopenAt = (now: number) => {
    const persisted = snapshot(session);
    persisted.now = now;
    persisted.save.staminaUpdatedAt = now;
    session = createFarmSession({ ...opts, persisted });
    expect(snapshot(session)).toStrictEqual(persisted);
  };

  const valid = job(`plant:${plantedPlot.id}:${corn}`);
  const held = job(`plant:${heldPlot.id}:${corn}`);
  if (!valid || !held) throw new Error('Thiếu lệnh gieo Ngô do Bảng Việc trả về cuối Xuân.');
  const beforePlant = snapshot(session);
  expect(post(valid.id)).toMatchObject({ ok: true, gold: 16, stamina: beforePlant.save.stamina });
  const planted = snapshot(session);
  // CROP_03 is 7 minutes and KT-11/50 gives Bắc Bộ factor 0.9.
  const due = lastSpringMs + 378_000;
  expect(due).toBeGreaterThan(summer);
  expect(getTile(plantedPlot.id, planted)).toMatchObject({ itemId: corn, plantedAt: lastSpringMs, matureAt: due, watered: false });
  expect(getTile(heldPlot.id, planted)).toStrictEqual(getTile(heldPlot.id, beforePlant));
  expect(planted.save.inventory).toStrictEqual(beforePlant.save.inventory);

  reopenAt(summer);
  expect(job(held.id)).toBeUndefined();
  expect(job(`plant:${heldPlot.id}:${summerControl}`)).toBeDefined();
  expectNeutral(held.id, 'Việc đã đổi');
  expect(getTile(heldPlot.id).itemId).toBeNull();
  expect(getTile(plantedPlot.id)).toStrictEqual(getTile(plantedPlot.id, planted));

  reopenAt(due - 1);
  const harvestId = `harvest:${plantedPlot.id}`;
  expectNeutral(harvestId, 'Chưa chín');
  expect(job('clock')).toBeDefined();
  expect(post('clock').ok).toBe(true);
  expect(snapshot(session).now).toBe(due);
  expect(job(harvestId)).toBeDefined();

  const beforeHarvest = snapshot(session);
  const receipt = post(harvestId);
  expect(receipt).toMatchObject({
    ok: true, gold: 16, stamina: beforeHarvest.save.stamina, xp: 2,
    message: expect.stringContaining('+2 vào Kho, +2 XP'),
  });
  const harvested = snapshot(session);
  expect(harvested.save.inventory).toStrictEqual({ ...beforeHarvest.save.inventory, [corn]: 5 });
  const counter = COUNTER.harvest(corn);
  expect(harvested.save.counters?.[counter]).toBe((beforeHarvest.save.counters?.[counter] ?? 0) + 1);
  expect(getTile(plantedPlot.id, harvested)).toMatchObject({ itemId: null, plantedAt: null, matureAt: null });
  expect(harvested.save.tiles.filter(({ id }) => id !== plantedPlot.id))
    .toStrictEqual(beforeHarvest.save.tiles.filter(({ id }) => id !== plantedPlot.id));
  expectNeutral(harvestId, 'Việc đã đổi');
});
