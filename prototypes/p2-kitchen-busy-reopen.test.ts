import { expect, it } from "vitest";
import type { FarmSave } from "../src/domain/farm";
import { createFarmSession } from "./vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session";

it("refuses a second rice batch after JSON reopen even with enough rice left", () => {
  let farm = createFarmSession();
  function request(method: "GET" | "POST", path: string) {
    const reply = farm.dispatch(method, path, "{}");
    expect(reply.status, path).toBe(200);
    return reply.payload;
  }

  const { riceCost } = request("GET", "/kitchen") as { riceCost: number };
  expect(riceCost).toBeGreaterThan(0);
  const fixture: { save: FarmSave; now: number } = JSON.parse(farm.serialize());
  fixture.save.inventory.CROP_01 = 2 * riceCost;
  farm = createFarmSession({ persisted: fixture });
  expect(request("POST", "/kitchen/cook")).toMatchObject({
    ok: true, state: "cooking", rice: riceCost, cookedRice: 0,
  });
  const pending = request("GET", "/kitchen");
  const inventory = request("GET", "/inventory");
  expect(pending).toMatchObject({ at: fixture.now, readyAt: expect.any(Number), state: "cooking" });
  expect(inventory).toMatchObject({ rice: riceCost, cookedRice: 0 });

  farm = createFarmSession({ persisted: JSON.parse(farm.serialize()) });
  expect(request("GET", "/kitchen")).toEqual(pending);
  const before = JSON.parse(farm.serialize());
  expect(request("POST", "/kitchen/cook")).toMatchObject({
    ok: false, message: expect.stringContaining("đang nấu"),
  });
  expect(request("GET", "/inventory")).toEqual(inventory);
  expect(request("GET", "/kitchen")).toEqual(pending);
  expect(JSON.parse(farm.serialize())).toEqual(before);

  farm = createFarmSession({ persisted: JSON.parse(farm.serialize()) });
  expect(request("GET", "/inventory")).toEqual(inventory);
  expect(request("GET", "/kitchen")).toEqual(pending);
});
