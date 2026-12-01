import { expect, it } from "vitest";
import { createFarmSession } from "./vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session";

it("restores a rice batch one millisecond before and exactly at its collection deadline", () => {
  let farm = createFarmSession();

  function request(method: "GET" | "POST", path: string, body: object = {}) {
    const response = farm.dispatch(method, path, JSON.stringify(body));
    expect(response.status, path).toBe(200);
    return response.payload;
  }

  // Reconcile the actual serialized save; only the fixture clock advances.
  function reopen(now?: number) {
    const persisted: { save: unknown; now: number } = JSON.parse(farm.serialize());
    if (now !== undefined) persisted.now = now;
    farm = createFarmSession({ persisted });
  }

  const plots = request("POST", "/garden/advance") as { board: { id: string }[] };
  for (const { id } of plots.board) {
    expect(request("POST", "/garden/harvest", { id })).toMatchObject({ results: [true] });
  }
  expect(request("GET", "/inventory")).toMatchObject({ rice: 4, cookedRice: 0 });
  const started = request("POST", "/kitchen/cook") as { at: number; readyAt: number };
  expect(started).toMatchObject({ ok: true, state: "cooking", rice: 1, cookedRice: 0 });
  expect(started.readyAt).toBeGreaterThan(started.at);
  const deadline = started.readyAt;

  reopen(deadline - 1);
  const pending = { at: deadline - 1, readyAt: deadline, state: "cooking", rice: 1, cookedRice: 0 };
  expect(request("GET", "/kitchen")).toMatchObject(pending);
  const earlyStock = request("GET", "/inventory");
  expect(request("POST", "/kitchen/collect")).toMatchObject({ ...pending, ok: false });
  expect(request("GET", "/inventory")).toEqual(earlyStock);

  reopen(deadline);
  const ready = { ...pending, at: deadline, state: "ready" };
  expect(request("GET", "/kitchen")).toMatchObject(ready);
  const stockAtDeadline = request("GET", "/inventory") as Record<string, number>;
  expect(stockAtDeadline).toMatchObject({ rice: 1, cookedRice: 0 });
  expect(request("POST", "/kitchen/cook")).toMatchObject({ ...ready, ok: false });
  expect(request("GET", "/inventory")).toEqual(stockAtDeadline);
  const collected = { at: deadline, readyAt: null, state: "idle", rice: 1, cookedRice: 1 };
  expect(request("POST", "/kitchen/collect")).toMatchObject({ ...collected, ok: true });
  const creditedStock = request("GET", "/inventory");
  expect(creditedStock).toEqual({ ...stockAtDeadline, cookedRice: 1 });

  reopen();
  expect(request("GET", "/kitchen")).toMatchObject(collected);
  expect(request("POST", "/kitchen/collect")).toMatchObject({ ...collected, ok: false });
  expect(request("GET", "/inventory")).toEqual(creditedStock);
});
