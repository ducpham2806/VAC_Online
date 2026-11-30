import { writeFileSync } from "node:fs";
import { expect, it } from "vitest";
import { ANIMAL_SLOTS, SLOT_SPECIES, sliceUnlockLevel } from "../src/data/sliceContent";
import { plotId, REPAIRS } from "../src/domain/estate";
import { findItem, growMs, harvestCycles, isMature, type FarmSave } from "../src/domain/farm";
import { COUNTER } from "../src/domain/quests";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { parseActions, serverApply } from "../src/engine/sliceServer";
import { newSliceSave, reconcileSliceSave } from "../src/game/slice/sliceSave";

const startAt = SEASON_EPOCH_MS + 86_400_000;
const species = SLOT_SPECIES.HEN;
function reopened(s: FarmSave) {
  const open = reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if (!open) throw Error("Không mở được ảnh mẫu.");
  return open;
}

it("pairs ordered dispatcher receipts with the addressed hens after reopening", () => {
  const hen = findItem(species);
  const ids = ANIMAL_SLOTS.filter(x => x.kind === "HEN").slice(0,2).map(p => plotId(p.x,p.y));
  if (!hen || ids.length !== 2) throw Error("Thiếu ô chuồng hoặc Gà Ri.");
  const scenarios = ([0,1] as const).map(first => {
    const other = 1-first;
    const seed = newSliceSave(startAt);
    const cycles = harvestCycles(hen), duration = growMs(hen, seed.region);
    expect(cycles).toBeGreaterThan(2);
    let save = reopened({...seed, level: sliceUnlockLevel(hen), gold: seed.gold + REPAIRS.COOP.gold + 2*hen.buyCostGold,
      inventory: {...seed.inventory, ...REPAIRS.COOP.mats}});
    function send(at: number, ...intents: unknown[]) {
      const actions = parseActions(JSON.parse(JSON.stringify(intents)));
      if (!actions || actions.length !== intents.length) throw Error("Không đọc được lô.");
      const response = serverApply(save, actions, startAt+at, () => .5);
      save = reopened(response.save);
      return response;
    }
    const stock = (i: number) => ({type:"PLANT",tileId:ids[i],itemId:species});
    expect(send(0,{type:"REPAIR",structureId:"COOP"},stock(first)).results.map(r=>r.ok)).toEqual([true,true]);
    expect(send(1,stock(other)).results[0].ok).toBe(true);
    const gold = save.gold, baseline = save.counters?.[COUNTER.harvest(species)] ?? 0;
    function row(key: string, at: number, order: number[], flags: boolean[], used: number[]) {
      const before = save.inventory[species] ?? 0;
      const response = order.length ? send(at,...order.map(i=>({type:"HARVEST",tileId:ids[i]}))) : null;
      if (!response) save = reopened(save);
      const oks = response?.results.map(r=>r.ok) ?? [];
      const after = save.inventory[species] ?? 0;
      expect(oks).toEqual(flags);
      expect(after-before).toBe(flags.filter(Boolean).length);
      expect((save.counters?.[COUNTER.harvest(species)] ?? 0)-baseline).toBe(after);
      expect(response?.ledger ?? []).toEqual([]);
      expect(save.gold).toBe(gold);
      const board = ids.map((id,i) => {
        const tile = save.tiles.find(t=>t.id===id);
        if (!tile) throw Error("Thiếu trạng thái ô chuồng mẫu.");
        expect(tile.harvestsLeft).toBe(cycles-used[i]);
        expect(tile.itemId).toBe(species);
        return {id, stocked:true, mature:isMature(tile,startAt+at), cycles:tile.harvestsLeft, due:tile.matureAt! - startAt};
      });
      return {key, at, board, before, after, targetIds:order.map(i=>ids[i]), results:oks};
    }
    const a = [0,0], b = [0,0], c = [1,1]; b[first]=1; c[first]=2;
    const rows = [
      row("opening",duration,[],[],a),
      row("mixed",duration,[first,other,first],[true,false,false],b),
      row("mixed_reload",duration,[],[],b),
      row("dual",duration*2,[other,first,other],[true,true,false],c),
      row("dual_reload",duration*2,[],[],c),
      row("retry",duration*2,[first,other],[false,false],c),
    ];
    expect(rows[0].board.map(t=>t.mature)).toEqual(ids.map((_,i)=>i===first));
    expect(rows[1].board[first].due).toBe(duration*2);
    expect(rows[1].board[other].due).toBe(duration+1);
    expect(rows[3].board.map(t=>t.due)).toEqual([duration*3,duration*3]);
    return {first, rows};
  });
  if (process.env.VAC_HEN_JSON) writeFileSync(process.env.VAC_HEN_JSON,JSON.stringify(scenarios,null,2)+"\n");
});
