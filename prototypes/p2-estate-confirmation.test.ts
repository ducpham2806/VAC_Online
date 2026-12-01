import { describe, expect, it } from 'vitest';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

const cases = [
  { id: 'repair:WELL', gold: 300, stamina: 0, stone: 4, fields: 0, reclaimed: 0, fengShui: 20 },
  { id: 'reclaim:0', gold: 500, stamina: 5, stone: 0, fields: 8, reclaimed: 1, fengShui: 25 },
];

describe('Xác nhận trước khi chi phí điền trang (GP-14)', () => {
  it.each(cases)('$id: chỉ confirmed=true mới áp dụng chi phí một lần', (action) => {
    const opts = { workFixture: true, fullStamina: true };
    let session = createFarmSession(opts);
    const state = () => JSON.parse(session.serialize());
    const seed = state();
    seed.save.staminaUpdatedAt = seed.now;
    session = createFarmSession({ ...opts, persisted: seed });
    const baseline = session.serialize();
    const view = () => session.dispatch('GET', '/work', '').payload as {
      fields: number;
      reclaimed: number;
      groups: { jobs: { id: string; confirm?: string }[] }[];
    };
    const run = (data: object) => {
      const result = session.dispatch('POST', '/work/run', JSON.stringify({ id: action.id, ...data }));
      expect(result.status).toBe(200);
      return result.payload as { ok: boolean; message: string };
    };
    const before = state().save;
    const beforeView = view();
    expect(beforeView.groups.flatMap((g) => g.jobs).find((job) => job.id === action.id)?.confirm).toContain('Chi phí');
    for (const flags of [{}, { confirmed: false }, { confirmed: null }, { confirmed: 'true' }, { confirmed: 1 }]) {
      expect(run(flags)).toMatchObject({ ok: false, message: expect.stringContaining('xác nhận') });
      expect(session.serialize()).toBe(baseline);
    }

    expect(run({ confirmed: true }).ok).toBe(true);
    const after = state().save;
    expect(before.gold - after.gold).toBe(action.gold);
    expect(before.stamina - after.stamina).toBe(action.stamina);
    expect(before.inventory.MAT_DA - after.inventory.MAT_DA).toBe(action.stone);
    expect(after.fengShuiScore - before.fengShuiScore).toBe(action.fengShui);
    expect(view().fields - beforeView.fields).toBe(action.fields);
    expect(view().reclaimed - beforeView.reclaimed).toBe(action.reclaimed);
    const accepted = session.serialize();
    expect(run({ confirmed: true }).ok).toBe(false);
    expect(session.serialize()).toBe(accepted);
    session = createFarmSession({ ...opts, persisted: JSON.parse(accepted) });
    expect(state().save).toMatchObject({ gold: after.gold, stamina: after.stamina, inventory: after.inventory, estate: after.estate });
    expect(view().fields).toBe(beforeView.fields + action.fields);
    const reopened = session.serialize();
    expect(run({ confirmed: true }).ok).toBe(false);
    expect(session.serialize()).toBe(reopened);
  });
});
