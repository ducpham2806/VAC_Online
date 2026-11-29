/** P2-only offline candidate, GP-12. Not wired into P1/server/production. */
import { applyMud, findItem, isMature, MUD_ITEM_ID, type FarmResult, type FarmSave } from "../src/domain/farm";

type Block = "UNKNOWN_PLOT" | "NOT_CROP" | "INVALID_CROP" | "READY_TO_HARVEST" | "ALREADY_APPLIED" | "NEED_WATER" | "NO_MUD" | "STALE_CROP" | "ENGINE_REJECTED";
export interface MudIntent {
  readonly tileId: string;
  readonly itemId: string;
  readonly plantedAt: number;
}
type Rejection = { ok: false; reason: Block; message: string };
const msg: Record<Block,string> = {
  UNKNOWN_PLOT: "Không tìm thấy ô đã chọn.",
  NOT_CROP: "Chỉ bón bùn cho cây trên ô ruộng.",
  INVALID_CROP: "Không đọc được vụ cây trên ô đã chọn.",
  READY_TO_HARVEST: "Cây đã chín, hãy thu hoạch.",
  ALREADY_APPLIED: "Ô này đã bón bùn rồi.",
  NEED_WATER: "Hãy tưới ô này trước khi bón bùn.",
  NO_MUD: "Trong kho không còn bùn phù sa.",
  STALE_CROP: "Vụ cây đã đổi. Chọn lại ô trước khi bón.",
  ENGINE_REJECTED: "Chưa thể bón bùn cho ô này.",
};
const reject = (reason: Block): Rejection => ({ok:false,reason,message:msg[reason]});
type Permit = {ok:true; intent:MudIntent};

export function prepareP2Mud(save: FarmSave,tileId: string,now: number): Permit | Rejection {
  const t = save.tiles.find(tile=>tile.id===tileId);
  if (!t) return reject("UNKNOWN_PLOT");
  if (t.zoneType!=="LAND" || !t.itemId || findItem(t.itemId)?.category!=="CROP") return reject("NOT_CROP");
  if (!Number.isFinite(now) || typeof t.plantedAt!=="number" || !Number.isFinite(t.plantedAt)
     || typeof t.matureAt!=="number" || !Number.isFinite(t.matureAt) || t.plantedAt>now) return reject("INVALID_CROP");
  if (t.mudApplied) return reject("ALREADY_APPLIED");
  if (isMature(t,now)) return reject("READY_TO_HARVEST");
  if (t.watered!==true) return reject("NEED_WATER");
  const available=save.inventory[MUD_ITEM_ID]??0;
  if (!Number.isSafeInteger(available) || available<1) return reject("NO_MUD");
  return {ok:true,intent:{tileId:t.id,itemId:t.itemId,plantedAt:t.plantedAt}};
}

export function applyP2Mud(save: FarmSave,intent: MudIntent,now: number,rng:()=>number):
  Extract<FarmResult,{ok:true}> | Rejection {
  // Recheck when the selected plot is reached; never substitute the latest selected tile.
  const next=prepareP2Mud(save,intent.tileId,now);
  if (!next.ok) return next;
  if (next.intent.itemId!==intent.itemId || next.intent.plantedAt!==intent.plantedAt) return reject("STALE_CROP");
  const result=applyMud(save,intent.tileId,now,rng);
  return result.ok ? result : {...reject("ENGINE_REJECTED"),message:result.message};
}
