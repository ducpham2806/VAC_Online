import { NPC_IDS, NPCS } from '../../../../src/data/npcs';
import { SLOT_SPECIES, slotAt } from '../../../../src/data/sliceContent';
import { POT_MAX_INGREDIENTS } from '../../../../src/domain/cooking';
import { CLEAR_RULES, estateOf, OBSTACLES, plotId, reclaimCost, RECLAIM_REGIONS, REPAIRS, repairCostText, STRUCTURE_IDS } from '../../../../src/domain/estate';
import { applyMud, dredgePond, EXPAND_STAMINA, findItem, isMature, MUD_ITEM_ID, withRegen, type FarmSave } from '../../../../src/domain/farm';
import { npcOf } from '../../../../src/domain/npc';
import { chapterGoals, chapterQuest, SLICE_CHAPTERS, storyOf } from '../../../../src/domain/story';
import { boardOf } from '../../../../src/domain/orders';
import { seasonAt } from '../../../../src/domain/season';
import { MAX_ACTIONS_PER_BATCH, type Action } from '../../../../src/engine/applyActions';
import { serverApply } from '../../../../src/engine/sliceServer';
import { sowableSeeds } from '../../../../src/game/slice/sliceSave';

export const SOUP_ID = 'PROD_03';
const RICE_ID = 'CROP_01';

type WorkAction = Action | { type: 'DREDGE' } | { type: 'MUD'; tileId: string }
  | { type: 'POT' } | { type: 'CLOCK'; at: number } | { type: 'BATCH'; actions: Action[] };

interface Job {
  id: string;
  label: string;
  action: WorkAction;
  confirm?: string;
}

interface Group {
  name: string;
  jobs: Job[];
}

const nameOf = (id: string) => findItem(id)?.name ?? id;

export function workGroups(save: FarmSave, now: number, ricePlots: readonly string[]): Group[] {
  const garden: Job[] = [];
  const animals: Job[] = [{ id: 'dredge', label: 'Vét bùn đáy ao', action: { type: 'DREDGE' } }];
  const estate = estateOf(save);
  const fields = save.tiles.filter((tile) => tile.zoneType === 'LAND');
  const regionTiles = new Map(RECLAIM_REGIONS.flatMap((tiles, index) =>
    tiles.map((tile) => [plotId(tile.x, tile.y), index + 1] as const)));
  const seeds = sowableSeeds(save, seasonAt(now).season);
  fields.forEach((tile, index) => {
    const region = regionTiles.get(tile.id);
    const label = `Ô ${index + 1}${region ? ` · Vùng ${region}` : ''}`;
    if (!tile.itemId) {
      for (const item of seeds) {
        if (ricePlots.includes(tile.id) && item.id !== RICE_ID) continue;
        garden.push({
          id: `plant:${tile.id}:${item.id}`, label: `Gieo ${item.name} · ${label}`,
          action: { type: 'PLANT', tileId: tile.id, itemId: item.id },
        });
      }
      return;
    }
    const name = nameOf(tile.itemId);
    garden.push({ id: `harvest:${tile.id}`, label: `Thu ${name} · ${label}`, action: { type: 'HARVEST', tileId: tile.id } });
    if (!isMature(tile, now)) {
      if (!tile.watered) garden.push({ id: `water:${tile.id}`, label: `Tưới ${label}`, action: { type: 'WATER', tileId: tile.id } });
      if (!tile.mudApplied) garden.push({ id: `mud:${tile.id}`, label: `Bón bùn · ${label}`, action: { type: 'MUD', tileId: tile.id } });
    }
  });
  const dry = garden.flatMap(({ action }) => action.type === 'WATER' ? [action] : []).slice(0, MAX_ACTIONS_PER_BATCH);
  if (estate.repaired.includes('WELL') && dry.length > 1) {
    garden.unshift({ id: 'water-all', label: `Tưới loạt ${dry.length} ô từ Giếng`, action: { type: 'BATCH', actions: dry } });
  }

  for (const tile of save.tiles) {
    if (tile.zoneType === 'LAND') continue;
    const slot = slotAt(tile.tileX, tile.tileY);
    if (!slot || slot.kind === 'DUCK') continue;
    const species = SLOT_SPECIES[slot.kind];
    const label = `${nameOf(species)} · ${tile.id}`;
    animals.push(tile.itemId
      ? { id: `harvest:${tile.id}`, label: `Thu ${label}`, action: { type: 'HARVEST', tileId: tile.id } }
      : { id: `plant:${tile.id}`, label: `Thả ${label}`, action: { type: 'PLANT', tileId: tile.id, itemId: species } });
  }
  const properties: Job[] = OBSTACLES.filter(({ id }) => !estate.cleared.includes(id)).map(({ id, kind }) => ({
    id: `clear:${id}`,
    label: `Dọn ${CLEAR_RULES[kind].name} · ${id} · ${CLEAR_RULES[kind].stamina} thể lực`,
    action: { type: 'CLEAR', obstacleId: id },
  }));
  for (const structureId of STRUCTURE_IDS) {
    if (estate.repaired.includes(structureId)) continue;
    properties.push({
      id: `repair:${structureId}`, label: `Sửa ${REPAIRS[structureId].name}`,
      confirm: `Chi phí ${repairCostText(structureId)}. ${REPAIRS[structureId].unlocks}.`,
      action: { type: 'REPAIR', structureId },
    });
  }
  if (estate.reclaimed < RECLAIM_REGIONS.length) {
    const index = estate.reclaimed;
    properties.push({
      id: `reclaim:${index}`, label: `Khai hoang vùng ${index + 1}`,
      confirm: `Chi phí ${reclaimCost(index)} vàng và ${EXPAND_STAMINA} thể lực. Mở ${RECLAIM_REGIONS[index].length} ô đất.`,
      action: { type: 'RECLAIM', regionIndex: index },
    });
  }
  const board = boardOf(save);
  const htx: Job[] = board.slots.flatMap((order, slot) => order ? [{
    id: `skip:${slot}:${order.id}`, label: `Bỏ phiếu #${order.id} · Ô ${slot + 1}`,
    action: { type: 'SKIP_ORDER', slot },
  }] : []);
  htx.push({ id: 'refresh', label: 'Xin phiếu mới ở ô trống', action: { type: 'REFRESH_ORDERS' } });
  for (const [itemId, count] of Object.entries(save.inventory)) {
    const item = findItem(itemId);
    if (count > 0 && item && item.baseSellGold > 0 && ['CROP', 'ANIMAL', 'AQUA', 'RECIPE'].includes(item.category)) {
      htx.push({ id: `sell:${itemId}`, label: `Bán 1 ${item.name} · ${item.baseSellGold} vàng`, action: { type: 'SELL', itemId, qty: 1 } });
    }
  }
  const kitchen: Job[] = [
    { id: 'pot', label: 'Thử phối nguyên liệu trong Nồi Đất', action: { type: 'POT' } },
    { id: 'soup', label: 'Nấu Canh Cải Cá Rô Đồng', action: { type: 'COOK', productId: SOUP_ID } },
    { id: 'collect', label: 'Nhận món đã chín', action: { type: 'COLLECT_DISH' } },
  ];
  if (save.inventory[SOUP_ID] > 0) {
    kitchen.push({ id: 'eat-soup', label: 'Ăn Canh Cải Cá Rô Đồng', action: { type: 'EAT', productId: SOUP_ID } });
  }
  const people: Job[] = [];
  for (const npcId of NPC_IDS) {
    const name = NPCS[npcId].name;
    people.push({ id: `talk:${npcId}`, label: `Chào ${name} · ${npcOf(save, npcId).points} điểm tình cảm`, action: { type: 'TALK', npcId } });
    for (const itemId of [RICE_ID, SLOT_SPECIES.HEN, SLOT_SPECIES.FISH, 'PROD_01', SOUP_ID]) {
      if (save.inventory[itemId] > 0) {
        people.push({ id: `gift:${npcId}:${itemId}`, label: `Tặng ${name} · ${nameOf(itemId)}`, action: { type: 'GIFT', npcId, itemId } });
      }
    }
  }
  const story = storyOf(save);
  const genealogy: Job[] = [];
  for (const chapterNo of SLICE_CHAPTERS) {
    const chapter = chapterQuest(chapterNo);
    if (!chapter || story.claimed.includes(chapterNo)) continue;
    if (!story.path && chapterNo === 1) {
      genealogy.push(
        { id: 'path:EMP', label: chapter.choiceEmpLabel ?? 'Giữ đất tổ tiên', action: { type: 'CHOOSE_PATH', path: 'EMP' } },
        { id: 'path:PRAG', label: chapter.choicePragLabel ?? 'Hẹn mua lúa Hoàng Kim', action: { type: 'CHOOSE_PATH', path: 'PRAG' } },
      );
    }
    const goals = chapterGoals(save, chapterNo);
    genealogy.push({
      id: `chapter:${chapterNo}`,
      label: `Nhận Gia Phả chương ${chapterNo} · ${goals.filter((goal) => goal.done).length}/${goals.length} mục tiêu`,
      action: { type: 'CLAIM_CHAPTER', chapterNo },
    });
  }
  const times = [
    ...save.tiles.map((tile) => tile.matureAt),
    ...board.readyAt,
    ...Object.values(save.machines ?? {}).map((machine) => machine.readyAt),
  ].filter((at): at is number => at != null && at > now);
  const clock: Job[] = times.length ? [{
    id: 'clock', label: 'Tới mốc kế tiếp (thử)', action: { type: 'CLOCK', at: Math.min(...times) },
  }] : [];
  return [
    { name: 'Vườn', jobs: garden }, { name: 'Ao và Chuồng', jobs: animals },
    { name: 'Điền trang', jobs: properties }, { name: 'HTX', jobs: htx },
    { name: 'Bếp', jobs: kitchen }, { name: 'Dân làng', jobs: people },
    { name: 'Gia Phả', jobs: genealogy }, { name: 'Đồng hồ thử', jobs: clock },
  ];
}

export const workIngredients = [RICE_ID, SLOT_SPECIES.FISH, 'CROP_05', 'CROP_04'];

export function performWork(save: FarmSave, now: number, job: Job, ingredients: string[], random: () => number) {
  const action = job.action;
  if (action.type === 'CLOCK') return { save, now: action.at, ok: true, message: 'Đã tới mốc kế tiếp trong hồ sơ thử.' };
  if (action.type === 'DREDGE' || action.type === 'MUD') {
    const result = action.type === 'DREDGE' ? dredgePond(save, now) : applyMud(save, action.tileId, now, random);
    return { save: result.ok ? result.save : save, now, ok: result.ok, message: result.message };
  }
  if (action.type === 'BATCH') {
    const out = serverApply(save, action.actions, now, random);
    const accepted = out.results.filter(({ ok }) => ok).length;
    return { save: out.save, now, ok: accepted > 0, message: `Đã tưới ${accepted}/${action.actions.length} ô.` };
  }
  const out = serverApply(save, [action.type === 'POT' ? { type: 'DISCOVER', ingredientIds: ingredients } : action], now, random);
  return { save: out.save, now, ...out.results[0] };
}

export function workState(save: FarmSave, now: number, ricePlots: readonly string[]) {
  return {
    fields: save.tiles.filter((tile) => tile.zoneType === 'LAND').length,
    plots: save.tiles.filter(tile => tile.zoneType === 'LAND').map((tile, index) => ({
      id: tile.id, number: index + 1, crop: tile.itemId ? nameOf(tile.itemId) : null,
      mature: !!tile.itemId && isMature(tile, now),
      minutes: tile.matureAt == null ? null : Math.max(0, Math.ceil((tile.matureAt - now) / 60_000)),
    })),
    seedPrices: Object.fromEntries(sowableSeeds(save, seasonAt(now).season).map(item => [item.id, item.buyCostGold])),
    reclaimed: estateOf(save).reclaimed,
    gold: save.gold,
    wood: save.inventory.MAT_GO ?? 0,
    stone: save.inventory.MAT_DA ?? 0,
    mud: save.inventory[MUD_ITEM_ID] ?? 0,
    stamina: withRegen(save, now).stamina,
    gems: save.gems,
    xp: save.xp,
    npcPoints: Object.fromEntries(NPC_IDS.map((id) => [id, npcOf(save, id).points])),
    claimed: storyOf(save).claimed,
    potMax: POT_MAX_INGREDIENTS,
    potKnown: (save.discoveredRecipes ?? []).includes(SOUP_ID),
    ingredients: workIngredients.map((id) => ({ id, name: nameOf(id), have: save.inventory[id] ?? 0 })),
    groups: workGroups(save, now, ricePlots).map(({ name, jobs }) => ({
      name,
      jobs: jobs.map(({ id, label, confirm, action }) => ({ id, label, confirm, pot: action.type === 'POT' })),
    })),
  };
}
