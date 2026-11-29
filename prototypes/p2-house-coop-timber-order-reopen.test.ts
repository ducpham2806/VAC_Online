import { expect,it,vi } from "vitest";
import { ANIMAL_SLOTS } from "../src/data/sliceContent";
import { CLEAR_RULES,estateOf,isRepaired,MAT_DA,MAT_GO,OBSTACLES,plotId,REPAIRS } from "../src/domain/estate";
import type { FarmSave } from "../src/domain/farm";
import { SEASON_EPOCH_MS } from "../src/domain/season";
import { chapterGoals } from "../src/domain/story";
import { applyActions,type Action } from "../src/engine/applyActions";
import { newSliceSave,reconcileSliceSave } from "../src/game/slice/sliceSave";

const time=SEASON_EPOCH_MS+86_400_000;
const ids=["HOUSE","COOP"] as const;
type Repair=typeof ids[number];
const repair=(structureId:Repair):Action=>({type:"REPAIR",structureId});
const clear=(obstacleId:string):Action=>({type:"CLEAR",obstacleId});
function reopen(s:FarmSave):FarmSave {
  const save=reconcileSliceSave(JSON.parse(JSON.stringify(s)));
  if(!save) throw Error("Không mở lại được điền trang đang sửa.");
  return save;
}
function declaredHouseGoal(s:FarmSave) {
  const house=chapterGoals(s,1).find(g=>g.label.includes("Sửa Nhà chính"));
  if(!house) throw Error("Thiếu mục sửa Nhà trong Gia Phả.");
  return house.done;
}

it.each([["HOUSE","COOP"],["COOP","HOUSE"]] as const)(
  "reserves shared estate timber for one repair and never grants the other prematurely (%s before %s)", (first,second)=>{
    const rng=vi.fn(()=>.5);
    const apply=(s:FarmSave,t:number,...actions:Action[])=>applyActions(s,actions,{
      now:t,season:"XUAN",gameStage:1,slice:false,rng,
    });
    const trees=OBSTACLES.filter(o=>o.kind==="TREE").slice(0,3);
    const stone=OBSTACLES.find(o=>o.kind==="ROCK");
    const wooden=CLEAR_RULES.TREE, rocky=CLEAR_RULES.ROCK;
    const price=REPAIRS.HOUSE.gold+REPAIRS.COOP.gold;
    const stock={...newSliceSave(time),gold:price};
    const pen=ANIMAL_SLOTS.filter(p=>p.kind==="HEN").map(p=>plotId(p.x,p.y)).sort();
    if(trees.length!==3||!stone||!pen.length) throw Error("Thiếu chướng ngại hoặc sân chuồng gốc.");
    expect(new Set(trees.map(t=>t.id)).size).toBe(3);
    const wood1=REPAIRS[first].mats[MAT_GO]??0, wood2=REPAIRS[second].mats[MAT_GO]??0;
    const stonesForHouse=REPAIRS.HOUSE.mats[MAT_DA]??0;
    expect(wood1).toBeGreaterThan(0);
    expect(wood2).toBeGreaterThan(0);
    expect(2*wooden.qty).toBeGreaterThanOrEqual(Math.max(wood1,wood2));
    expect(2*wooden.qty).toBeLessThan(wood1+wood2);
    expect(3*wooden.qty).toBeGreaterThanOrEqual(wood1+wood2);
    expect(stock.tiles.filter(t=>t.zoneType==="COOP")).toEqual([]);
    expect(declaredHouseGoal(stock)).toBe(false);

    const gather=apply(stock,time,clear(trees[0].id),clear(trees[1].id),clear(stone.id));
    expect(gather.results.map(r=>r.ok)).toEqual([true,true,true]);
    const initial=reopen(gather.save);
    const payStamina=(id:string,qty:number,after:number)=>({currency:"STAMINA",delta:-qty,balance_after:after,reason:"CLEAR",ref:id});
    expect(gather.ledger).toEqual([
      payStamina(trees[0].id,wooden.stamina,stock.stamina-wooden.stamina),
      payStamina(trees[1].id,wooden.stamina,stock.stamina-2*wooden.stamina),
      payStamina(stone.id,rocky.stamina,stock.stamina-2*wooden.stamina-rocky.stamina),
    ]);
    expect(initial.inventory).toMatchObject({[MAT_GO]:2*wooden.qty,[MAT_DA]:rocky.qty});
    const a=apply(initial,time,repair(first),repair(second),repair(first));
    expect(a.results.map(r=>r.ok)).toEqual([true,false,false]);
    expect(a.results[1]?.message).toContain("cần");
    const firstCost=REPAIRS[first].gold,secondCost=REPAIRS[second].gold;
    expect(a.ledger).toEqual([{currency:"GOLD",delta:-firstCost,balance_after:secondCost,reason:"REPAIR",ref:first}]);
    expect(a.save.tiles.filter(t=>t.zoneType==="COOP").map(t=>t.id).sort()).toEqual(first==="COOP"?pen:[]);
    const one=reopen(a.save);
    expect(estateOf(one).repaired).toEqual([first]);
    expect(isRepaired(one,second)).toBe(false);
    expect(declaredHouseGoal(one)).toBe(first==="HOUSE");
    expect(one.tiles.filter(t=>t.zoneType==="COOP").map(t=>t.id).sort()).toEqual(first==="COOP"?pen:[]);
    expect(one.inventory).toMatchObject({[MAT_GO]:2*wooden.qty-wood1,[MAT_DA]:rocky.qty-(first==="HOUSE"?stonesForHouse:0)});
    expect(one.fengShuiScore).toBe(initial.fengShuiScore+REPAIRS[first].fengShui);
    expect(one.stamina).toBe(initial.stamina);

    const b=apply(one,time+1,repair(second),clear(trees[2].id),clear(trees[2].id));
    expect(b.results.map(r=>r.ok)).toEqual([false,true,false]);
    expect(b.ledger).toEqual([payStamina(trees[2].id,wooden.stamina,one.stamina-wooden.stamina)]);
    const prepared=reopen(b.save);
    expect(isRepaired(prepared,second)).toBe(false);
    expect(prepared.gold).toBe(secondCost);
    expect(prepared.tiles).toEqual(one.tiles);
    expect(prepared.inventory[MAT_GO]).toBe(3*wooden.qty-wood1);
    const finish=apply(prepared,time+1,repair(first),repair(second),repair(second));
    expect(finish.results.map(r=>r.ok)).toEqual([false,true,false]);
    expect(finish.ledger).toEqual([{currency:"GOLD",delta:-secondCost,balance_after:0,reason:"REPAIR",ref:second}]);
    const done=reopen(finish.save);
    expect(estateOf(done).repaired.sort()).toEqual([...ids].sort());
    expect(estateOf(done).cleared.sort()).toEqual([...trees.map(t=>t.id),stone.id].sort());
    expect(declaredHouseGoal(done)).toBe(true);
    expect(done.inventory).toMatchObject({[MAT_GO]:3*wooden.qty-wood1-wood2,[MAT_DA]:rocky.qty-stonesForHouse});
    expect(done.tiles.filter(t=>t.zoneType==="COOP").map(t=>t.id).sort()).toEqual(pen);
    expect(done.tiles.filter(t=>t.zoneType!=="COOP")).toEqual(initial.tiles);
    expect(done.fengShuiScore).toBe(initial.fengShuiScore+REPAIRS.HOUSE.fengShui+REPAIRS.COOP.fengShui);
    expect([done.stamina,done.gems,done.level,done.xp]).toEqual([prepared.stamina,initial.gems,initial.level,initial.xp]);
    expect(rng).not.toHaveBeenCalled();
  },
);
