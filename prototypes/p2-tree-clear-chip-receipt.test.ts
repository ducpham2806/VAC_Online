import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { CLEAR_RULES, MAT_GO, OBSTACLES, estateOf } from "../src/domain/estate";
import type { FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { STAMINA_REGEN_MS } from "../src/domain/stamina";
import { applyActions } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const now = SEASON_EPOCH_MS + 86_400_000;
const trees = OBSTACLES.filter(({ kind }) => kind === "TREE");
const rock = OBSTACLES.find(({ kind }) => kind === "ROCK")!;
const treeRule = CLEAR_RULES.TREE;
const target = trees[0], neighbor = trees[1];
function reopen(save: FarmSave): FarmSave {
  const resumed = reconcileSliceSave(JSON.parse(JSON.stringify(save)));
  if (!resumed) throw Error("Không mở lại được bản lưu mẫu.");
  return resumed;
}
function verifyRoute(reverse: boolean) {
  const primary = reverse ? neighbor : target;
  const second = reverse ? target : neighbor;
  const secondReady = now + STAMINA_REGEN_MS;
  let save = reopen({ ...newSliceSave(now), stamina: treeRule.stamina - 1 });
  const actions = [
    { obstacle: primary, at: now, ok: false },
    { obstacle: primary, at: secondReady, ok: true },
    { obstacle: primary, at: secondReady + 1, ok: false },
    { obstacle: rock, at: secondReady + STAMINA_REGEN_MS * CLEAR_RULES.ROCK.stamina, ok: true },
    { obstacle: second, at: secondReady + STAMINA_REGEN_MS * (CLEAR_RULES.ROCK.stamina + treeRule.stamina), ok: true },
  ];
  const receipts = actions.map(({ obstacle, at, ok }, index) => {
    const before = save;
    const out = applyActions(before, [{ type: "CLEAR", obstacleId: obstacle.id }], {
      now: at, season: "XUAN", gameStage: 1, slice: true, rng: () => 0.5,
    });
    save = reopen(out.save);
    const accepted = out.results[0]?.ok;
    expect(accepted).toBe(ok);
    expect(estateOf(save).cleared).toEqual([
      ...estateOf(before).cleared, ...(accepted ? [obstacle.id] : []),
    ]);
    expect((save.inventory[MAT_GO] ?? 0) - (before.inventory[MAT_GO] ?? 0)).toBe(accepted && obstacle.kind === "TREE" ? treeRule.qty : 0);
    if (accepted) {
      expect(out.ledger).toEqual([{
        currency: "STAMINA", delta: -CLEAR_RULES[obstacle.kind].stamina, balance_after: save.stamina,
        reason: "CLEAR", ref: obstacle.id,
      }]);
    } else {
      expect(out.ledger).toEqual([]);
      expect(save).toEqual(before);
    }
    expect([save.gold, save.gems, save.xp, save.tiles]).toEqual([before.gold, before.gems, before.xp, before.tiles]);
    return { serial: index + 1, action: "CLEAR", obstacleId: obstacle.id, kind: obstacle.kind,
      accepted, cleared: estateOf(save).cleared.includes(obstacle.id) };
  });
  expect(estateOf(save).cleared.filter(id => id.startsWith("T_"))).toEqual([primary.id, second.id]);
  expect(save.inventory[MAT_GO]).toBe(treeRule.qty * 2);
  return { primary: primary.id, neighbor: second.id, receipts, savedCleared: estateOf(save).cleared };
}
it.each([false, true])("dispatcher accepts only distinct tree clears after energy regeneration, reverse=%s", reverse => {
  const result = verifyRoute(reverse);
  expect(result.receipts.filter(r => r.kind === "TREE" && r.accepted).map(r => r.serial)).toEqual([2, 5]);
  expect(result.receipts[3].kind).toBe("ROCK");
});
it("optionally emits exact native presentation fixture", () => {
  const rows = [verifyRoute(false), verifyRoute(true)];
  if (process.env.VAC_TREE_CHIPS_JSON) writeFileSync(process.env.VAC_TREE_CHIPS_JSON, JSON.stringify(rows, null, 2) + "\n");
  expect(rows[0].primary).toBe(rows[1].neighbor);
});
