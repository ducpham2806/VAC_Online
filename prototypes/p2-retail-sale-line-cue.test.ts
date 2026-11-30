import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { findItem, type FarmSave } from "../src/domain/farm";
import { applyActions } from "../src/engine/applyActions";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const RICE = "CROP_01", GREENS = "CROP_02", now = Date.UTC(2026, 10, 29);
function reopen(s: FarmSave): FarmSave {
  const n = reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if (!n) throw Error("Fixture save không hợp lệ.");
  return n;
}
function run(region: FarmSave["region"]) {
  const seed = newSliceSave(now);
  const begin: FarmSave = { ...seed, region, gold: 17, inventory: { [RICE]: 3, [GREENS]: 1 } };
  let state = begin;
  const operations = [
    { id: "rice-two", item: RICE, qty: 2 },
    { id: "rice-short", item: RICE, qty: 2 },
    { id: "greens-one", item: GREENS, qty: 1 },
    { id: "greens-repeat", item: GREENS, qty: 1 },
    { id: "rice-last", item: RICE, qty: 1 },
  ] as const;
  const steps = operations.map((op, i) => {
    const before = state;
    const r = applyActions(before, [{ type: "SELL", itemId: op.item, qty: op.qty }],
      { now: now + i, season: "XUAN", gameStage: 1, slice: true, rng: () => 0.5 });
    state = reopen(r.save);
    const ok = i !== 1 && i !== 3;
    const unit = findItem(op.item)?.baseSellGold;
    if (!unit) throw Error("Thiếu giá danh mục có sẵn.");
    const earned = ok ? unit * op.qty : 0;
    expect(r.results[0].ok).toBe(ok);
    expect(r.ledger).toEqual(ok ?
      [{ currency: "GOLD", reason: "SELL", ref: op.item, delta: earned, balance_after: before.gold + earned }] : []);
    expect(state.gold).toBe(before.gold + earned);
    expect(state.inventory[op.item]).toBe(before.inventory[op.item] - (ok ? op.qty : 0));
    const other = op.item === RICE ? GREENS : RICE;
    expect(state.inventory[other]).toBe(before.inventory[other]);
    expect(state.stamina).toBe(before.stamina);
    expect(state.xp).toBe(before.xp);
    return { ...op, ok: r.results[0].ok, ledger: r.ledger,
      store: { gold: state.gold, rice: state.inventory[RICE], greens: state.inventory[GREENS] } };
  });
  return { begin: { gold: begin.gold, rice: 3, greens: 1 }, steps };
}

it.each(["NORTH", "CENTRAL"] as const)("pins exact direct sale receipts in %s", region => {
  expect(run(region).steps.map(x => x.ok)).toEqual([true, false, true, false, true]);
});

it("exports deterministic detached Godot QA input", () => {
  const north = run("NORTH");
  expect(run("CENTRAL")).toEqual(north);
  if (process.env.VAC_RETAIL_JSON) writeFileSync(process.env.VAC_RETAIL_JSON, JSON.stringify(north, null, 2) + "\n");
});
