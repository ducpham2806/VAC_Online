import {writeFileSync} from "node:fs";
import {expect,it} from "vitest";
import {isRepaired,MAT_DA,OBSTACLES,REPAIRS} from "../src/domain/estate";
import {type FarmSave} from "../src/domain/farm";
import {SEASON_EPOCH_MS} from "../src/domain/season";
import {applyActions,type Action} from "../src/engine/applyActions";
import {newSliceSave,reconcileSliceSave} from "../src/game/slice/sliceSave";
const now=SEASON_EPOCH_MS+86400000, rock=OBSTACLES.find(o=>o.kind==="ROCK")!, rule=REPAIRS.WELL;
const repair:Action={type:"REPAIR",structureId:"WELL"};
const stock=(s:FarmSave)=>s.inventory[MAT_DA]??0;
function reopen(s:FarmSave){
 const res=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
 if(!res)throw Error("Không đọc được bản thử.");
 return res;
}
function scenario(shortGold:boolean) {
 const mat=rule.mats[MAT_DA]!;
 let save=reopen({...newSliceSave(now),gold:rule.gold-(shortGold?1:0),inventory:{[MAT_DA]:mat-(shortGold?0:1),CROP_01:1}});
 const prepare:Action=shortGold?{type:"SELL",itemId:"CROP_01",qty:1}:{type:"CLEAR",obstacleId:rock.id};
 const steps=[repair,prepare,repair,repair];
 const checks=[false,true,true,false];
 const receipts=steps.map((a,i)=>{
  const before=save;
  const out=applyActions(before,[a],{now,gameStage:1,slice:false,rng:()=>0});
  save=reopen(out.save);
  expect(out.results[0]?.ok).toBe(checks[i]);
  expect(isRepaired(save,"WELL")).toBe(i>=2);
  if(i===0||i===3){
   expect(out.ledger).toEqual([]);
   expect(save).toEqual(before);
  }
  if(i===2){
   expect(stock(before)-stock(save)).toBe(mat);
   expect(out.ledger).toEqual([{reason:"REPAIR",currency:"GOLD",ref:"WELL",delta:-rule.gold,balance_after:save.gold}]);
   expect(save.fengShuiScore).toBe(before.fengShuiScore+rule.fengShui);
  }
  expect(save.tiles).toEqual(before.tiles);
  return {id:i+1,kind:a.type,structure:a.type==="REPAIR"?a.structureId:"",ok:out.results[0].ok,
   repaired:isRepaired(save,"WELL"),stamina:save.stamina,stones:stock(save)};
 });
 return {shortGold,receipts,restored:isRepaired(save,"WELL")};
}
it.each([false,true])("exports actual scheduler repair confirmation, shortage gold %s",b=>{
 expect(scenario(b).receipts.filter(r=>r.kind==="REPAIR"&&r.ok).map(r=>r.id)).toEqual([3]);
});
it("exports both fixture routes without a live server",()=>{
 const rows=[scenario(false),scenario(true)];
 if(process.env.VAC_WELL_DUST_JSON)writeFileSync(process.env.VAC_WELL_DUST_JSON,JSON.stringify(rows,null,2)+"\n");
 expect(rows.every(r=>r.restored)).toBe(true);
});
