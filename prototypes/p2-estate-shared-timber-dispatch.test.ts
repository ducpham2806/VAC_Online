import { expect, it } from 'vitest';
import { estateOf, OBSTACLES } from '../src/domain/estate';
import type { FarmSave } from '../src/domain/farm';
import { chapterGoals } from '../src/domain/story';
import { createFarmSession } from './vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session';

type Snapshot = { save: FarmSave; now: number };
type Work = { gold: number; wood: number; stone: number; stamina: number;
  groups: { jobs: { id: string; confirm?: string }[] }[] };
type Receipt = Work & { ok: boolean; message: string };

// Independent KT-18 acceptance values, not calculated with REPAIRS or CLEAR_RULES.
const costs = {
  HOUSE: { gold: 500, wood: 6, stone: 2, fengShui: 40 },
  COOP: { gold: 400, wood: 6, stone: 0, fengShui: 30 },
} as const;
const pen = ['P20_13', 'P20_14', 'P21_13', 'P21_14'];
const byId = (tiles: FarmSave['tiles']) => [...tiles].sort((a, b) => a.id.localeCompare(b.id));
// Dispatcher reconciliation canonicalizes tile/estate ordering after a newly repaired COOP.
const canonical = ({ save, now }: Snapshot): Snapshot =>
  ({ save: { ...save, estate: estateOf(save), tiles: byId(save.tiles) }, now });
const canonicalWork = <T extends Work>(view: T): T => ({
  ...view, groups: view.groups.map((group) => ({
    ...group, jobs: [...group.jobs].sort((a, b) => a.id.localeCompare(b.id)),
  })),
});

it.each([['HOUSE', 'COOP'], ['COOP', 'HOUSE']] as const)(
  'GP-14 qua Bảng Việc: %s dùng số gỗ chung, %s chờ dọn gốc cây và chỉ sửa một lần',
  (first, second) => {
    const opts = { workFixture: true, fullStamina: true };
    let session = createFarmSession(opts);
    const snapshot = (): Snapshot => JSON.parse(session.serialize());
    const seed = snapshot();
    seed.save = {
      ...seed.save, gold: 900, staminaUpdatedAt: seed.now,
      inventory: { ...seed.save.inventory, MAT_GO: 7, MAT_DA: 2, CROP_01: 3 },
    };
    session = createFarmSession({ ...opts, persisted: seed });

    const work = (): Work => {
      const res = session.dispatch('GET', '/work', '');
      expect(res.status).toBe(200);
      return res.payload as Work;
    };
    const post = (raw: string): Receipt => {
      const res = session.dispatch('POST', '/work/run', raw);
      expect(res.status).toBe(200);
      return res.payload as Receipt;
    };
    const job = (view: Work, id: string) => view.groups.flatMap(({ jobs }) => jobs).find((j) => j.id === id);
    const refuse = (body: string, reason: string) => {
      const before = canonical(snapshot()), view = canonicalWork(work());
      const result = post(body);
      expect(canonicalWork(result)).toMatchObject({ ...view, ok: false, message: expect.stringContaining(reason) });
      expect(canonicalWork(work())).toStrictEqual(view);
      expect(canonical(snapshot())).toStrictEqual(before);
    };
    const reopen = () => {
      const raw = session.serialize(), before = canonical(snapshot());
      session = createFarmSession({ ...opts, persisted: JSON.parse(raw) });
      expect(canonical(snapshot())).toStrictEqual(before);
    };
    const properties = (repaired: (keyof typeof costs)[]) => {
      const { save } = snapshot();
      expect([...estateOf(save).repaired].sort()).toEqual([...repaired].sort());
      expect(chapterGoals(save, 1).find((g) => g.label.includes('Sửa Nhà chính'))?.done)
        .toBe(repaired.includes('HOUSE'));
      const coop = byId(save.tiles.filter((tile) => tile.zoneType === 'COOP'));
      expect(coop.map(({ id }) => id)).toEqual(repaired.includes('COOP') ? pen : []);
      expect(coop.every(({ itemId, matureAt }) => itemId === null && matureAt === null)).toBe(true);
    };
    const repair = (name: keyof typeof costs, body: string) => {
      const before = snapshot(), price = costs[name], receipt = post(body);
      expect(receipt).toMatchObject({
        ok: true, gold: before.save.gold - price.gold, wood: before.save.inventory.MAT_GO - price.wood,
        stone: before.save.inventory.MAT_DA - price.stone, stamina: before.save.stamina,
      });
      expect(job(receipt, `repair:${name}`)).toBeUndefined();
      const after = snapshot();
      expect(after.save.inventory).toStrictEqual({
        ...before.save.inventory, MAT_GO: before.save.inventory.MAT_GO - price.wood,
        MAT_DA: before.save.inventory.MAT_DA - price.stone,
      });
      expect(after.save.fengShuiScore).toBe(before.save.fengShuiScore + price.fengShui);
      expect([after.now, after.save.gems, after.save.level, after.save.xp])
        .toEqual([before.now, before.save.gems, before.save.level, before.save.xp]);
      expect(byId(after.save.tiles.filter(({ zoneType }) => zoneType !== 'COOP')))
        .toStrictEqual(byId(before.save.tiles.filter(({ zoneType }) => zoneType !== 'COOP')));
    };

    const firstId = `repair:${first}`, secondId = `repair:${second}`;
    const firstBody = JSON.stringify({ id: firstId, confirmed: true });
    const waitingBody = JSON.stringify({ id: secondId, confirmed: true });
    // A currently advertised recipe reaches cost validation. If the Board later
    // hides unfunded offers, replay must still refuse without a business write.
    const refuseShortage = () => refuse(waitingBody, job(work(), secondId) ? 'cần' : 'Việc đã đổi');
    expect(work()).toMatchObject({ gold: 900, wood: 7, stone: 2 });
    expect(job(work(), firstId)?.confirm).toContain('Chi phí');
    expect(job(work(), secondId)?.confirm).toContain('Chi phí');
    properties([]);
    refuse(JSON.stringify({ id: firstId }), 'Hãy xác nhận'); // Merely selecting the repair cannot spend the shared stock.
    repair(first, firstBody);
    properties([first]);
    expect(work()).toMatchObject({ gold: costs[second].gold, wood: 1, stone: costs[second].stone });
    refuseShortage(); // Exact gold and stone; timber alone is insufficient.
    refuse(firstBody, 'Việc đã đổi');
    reopen();
    refuseShortage();
    properties([first]);

    const beforeClear = snapshot();
    const tree = OBSTACLES.find(({ kind, id }) => kind === 'TREE' && !estateOf(beforeClear.save).cleared.includes(id));
    if (!tree) throw new Error('Hồ sơ thử không còn gốc cây để lấy gỗ.');
    const clearId = `clear:${tree.id}`, clearBody = JSON.stringify({ id: clearId });
    expect(job(work(), clearId)).toBeDefined();
    expect(post(clearBody)).toMatchObject({
      ok: true, wood: 6, gold: costs[second].gold, stone: costs[second].stone,
      stamina: beforeClear.save.stamina - 4,
    });
    expect(estateOf(snapshot().save).cleared).toEqual([...estateOf(beforeClear.save).cleared, tree.id]);
    expect(snapshot().save.inventory).toStrictEqual({ ...beforeClear.save.inventory, MAT_GO: 6 });
    expect(job(work(), clearId)).toBeUndefined();
    refuse(clearBody, 'Việc đã đổi');
    properties([first]);

    expect(job(work(), secondId)?.confirm).toContain('Chi phí');
    repair(second, waitingBody);
    expect(work()).toMatchObject({ gold: 0, wood: 0, stone: 0 });
    properties([first, second]);
    refuse(waitingBody, 'Việc đã đổi');
    reopen();
    properties([first, second]);
    refuse(waitingBody, 'Việc đã đổi');
  },
);
