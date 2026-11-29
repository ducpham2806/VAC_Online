import {expect,it,vi} from "vitest";
import {sliceUnlockLevel} from "../src/data/sliceContent";
import {plotId,reclaimCost,RECLAIM_REGIONS} from "../src/domain/estate";
import {findItem,type FarmSave} from "../src/domain/farm";
import {SEASON_EPOCH_MS,SEASON_LENGTH_DAYS,seasonAt} from "../src/domain/season";
import {parseActions,serverApply} from "../src/engine/sliceServer";
import {newSliceSave,reconcileSliceSave,sowableSeeds} from "../src/game/slice/sliceSave";

const cycle=SEASON_LENGTH_DAYS*86_400_000;
const summer=SEASON_EPOCH_MS+cycle, autumn=summer+cycle;
const rice="CROP_01";
const selected=(save:FarmSave,at:number)=>sowableSeeds(save,seasonAt(at).season).map(x=>x.id);
const json=<T>(data:T):T=>JSON.parse(JSON.stringify(data));
const sow=(tileId:string,itemId:string)=>({type:"PLANT" as const,tileId,itemId});

it.each([
 ["CROP_03",false],["CROP_03",true],
 ["CROP_04",false],["CROP_04",true],
 ["CROP_05",false],["CROP_05",true],
] as const)("revalidates queued %s at the summer boundary after reopen (reclaimed %s)",(id,reclaimed)=>{
  const seed=findItem(id), staple=findItem(rice), wild=RECLAIM_REGIONS[0]?.[0];
  const presented=newSliceSave(summer-1);
  const [plain,stable]=presented.tiles.filter(t=>t.zoneType==="LAND");
  if(!seed||!staple||!wild||!plain||!stable) throw Error("Thiếu ruộng hoặc hai giống chuẩn.");
  expect(seasonAt(summer-1).season).toBe("XUAN");
  expect(seasonAt(summer).season).toBe("HA");
  expect(seasonAt(autumn-1).season).toBe("HA");
  expect(seasonAt(autumn).season).toBe("THU");
  const reserve=seed.buyCostGold+staple.buyCostGold;
  const starting={...presented,level:sliceUnlockLevel(seed),gold:reserve+(reclaimed?reclaimCost(0):0)};
  const rng=vi.fn(()=>.5);
  const base=reclaimed?serverApply(json(starting),[{type:"RECLAIM",regionIndex:0}],summer-1,rng).save:starting;
  expect(base.gold).toBe(reserve);
  const fresh=reconcileSliceSave(json(base));
  if(!fresh) throw Error("Không mở được bản đã khai.");
  const idA=reclaimed?plotId(wild.x,wild.y):plain.id, idB=stable.id;
  expect(fresh.tiles.find(t=>t.id===idA)?.itemId).toBeNull();
  expect(selected(fresh,summer-1)).toContain(id);
  expect(selected(fresh,summer-1)).toContain(rice);
  expect(selected(fresh,summer)).not.toContain(id);
  expect(selected(fresh,summer)).toContain(rice);
  expect(selected(fresh,autumn)).toContain(id);
  const a=sow(idA,id),b=sow(idB,rice);
  const ordered=reclaimed?[b,a]:[a,b];
  const intents=parseActions(json(ordered));
  expect(intents).toEqual(ordered);
  if(!intents) throw Error("Không đọc được thao tác gieo mẫu.");
  const spring=serverApply(json(fresh),intents,summer-1,rng);
  expect(spring.results.map(r=>r.ok)).toEqual([true,true]);
  expect(spring.save.gold).toBe(0);

  const summerResult=serverApply(json(fresh),intents,summer,rng);
  expect(summerResult.results.map(r=>r.ok)).toEqual(reclaimed?[true,false]:[false,true]);
  expect(summerResult.results[reclaimed?1:0]?.message).toMatch(/không gieo được/);
  expect(summerResult.ledger).toEqual([{currency:"GOLD",delta:-staple.buyCostGold,balance_after:seed.buyCostGold,reason:"PLANT",ref:rice}]);
  const sowed=reconcileSliceSave(json(summerResult.save));
  if(!sowed) throw Error("Không mở lại sau khi gieo một phần.");
  const get=(s:FarmSave,id:string)=>s.tiles.find(t=>t.id===id);
  expect(get(sowed,idA)).toEqual(get(fresh,idA));
  expect(get(sowed,idB)).toMatchObject({itemId:rice,plantedAt:summer});
  expect(selected(sowed,autumn-1)).not.toContain(id);
  const late=serverApply(json(sowed),[a],autumn-1,rng);
  expect(late.results[0]?.ok).toBe(false);
  expect(late.ledger).toEqual([]);
  expect(get(late.save,idA)).toEqual(get(sowed,idA));
  const retry=serverApply(json(late.save),[a,a],autumn,rng);
  expect(retry.results.map(r=>r.ok)).toEqual([true,false]);
  expect(retry.ledger).toEqual([{currency:"GOLD",delta:-seed.buyCostGold,balance_after:0,reason:"PLANT",ref:id}]);
  expect(get(retry.save,idA)).toMatchObject({itemId:id,plantedAt:autumn});
  expect(get(retry.save,idB)).toEqual(get(sowed,idB));
  expect(retry.save.tiles.filter(t=>t.id!==idA)).toEqual(sowed.tiles.filter(t=>t.id!==idA));
  expect(retry.save.inventory).toEqual(sowed.inventory);
  expect(rng).not.toHaveBeenCalled();
});
