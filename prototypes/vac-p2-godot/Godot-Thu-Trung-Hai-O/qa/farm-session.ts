import { ANIMAL_SLOTS, SLICE_CROPS, SLICE_KITCHEN_ID, SLOT_SPECIES, sliceUnlockLevel } from '../../../../src/data/sliceContent';
import { POT_MAX_INGREDIENTS, STARTER_RECIPE_ID } from '../../../../src/domain/cooking';
import { estateOf, OBSTACLES, plotId, reclaimCost, RECLAIM_REGIONS, REPAIRS, STRUCTURE_IDS } from '../../../../src/domain/estate';
import { EXPAND_STAMINA, findItem, growMs, isMature, MAX_POND_MUD, MUD_ITEM_ID, withRegen } from '../../../../src/domain/farm';
import { BATCH_DRAG_MAX, toolForPlot } from '../../../../src/domain/tools';
import { boardOf, makeOrder } from '../../../../src/domain/orders';
import { SEASON_EPOCH_MS } from '../../../../src/domain/season';
import { applyChapterTwoBatch, loadChapterTwoSave, serverApply } from '../../../../src/engine/sliceServer';
import { newSliceSave, reconcileSliceSave } from '../../../../src/game/slice/sliceSave';
import { performWork, SOUP_ID, workGroups, workIngredients, workState } from './farm-jobs';

import { chapterTwo } from './chapter-two';
import type { StoryPath } from '../../../../src/domain/story';

const start = SEASON_EPOCH_MS + 86_400_000;
const random = () => 0.5;
const initial = newSliceSave(start);
const idsFor = (kind: 'HEN' | 'FISH') =>
  ANIMAL_SLOTS.filter((slot) => slot.kind === kind).map(({ x, y }) => plotId(x, y));
const regions = {
  coop: { ids: idsFor('HEN').slice(0, 2), species: SLOT_SPECIES.HEN },
  pond: { ids: idsFor('FISH'), species: SLOT_SPECIES.FISH },
  garden: { ids: initial.tiles.filter((tile) => tile.zoneType === 'LAND').slice(0, 2).map((tile) => tile.id), species: 'CROP_01' },
};
const buildingRepairs = ['COOP', 'KITCHEN'] as const;
type Region = keyof typeof regions;
type FarmResponse = { status: number; payload: unknown };
type FarmSessionOptions = {
  chapter2Fixture?: boolean;
  workFixture?: boolean;
  fullStamina?: boolean;
  persisted?: { save?: unknown; now?: unknown; profile?: unknown; chapter2Choice?: unknown };
};

const reply = (status: number, payload: unknown): FarmResponse => ({ status, payload });

export function createFarmSession({ chapter2Fixture = false, workFixture = false, fullStamina = false, persisted }: FarmSessionOptions = {}) {
  workFixture = workFixture || chapter2Fixture;
  const hen = findItem(regions.coop.species);
  const fish = findItem(regions.pond.species);
  const rice = findItem(regions.garden.species);
  const dish = findItem(STARTER_RECIPE_ID);
  const riceIngredient = dish?.recipe?.find((line) => line.itemId === regions.garden.species);
  if (!hen || !fish || !rice || !dish || !riceIngredient || regions.coop.ids.length !== 2 || regions.pond.ids.length !== 3 || regions.garden.ids.length !== 2) {
    throw new Error('Thiếu dữ liệu mẫu của Vườn, Ao hoặc Chuồng.');
  }
  const riceCost = riceIngredient.qty;
  const fundedBuildings = workFixture ? STRUCTURE_IDS : buildingRepairs;
  const soup = findItem(SOUP_ID);
  const repairInventory = { ...initial.inventory };
  for (const building of fundedBuildings) {
    for (const [id, amount] of Object.entries(REPAIRS[building].mats)) {
      repairInventory[id] = (repairInventory[id] ?? 0) + amount;
    }
  }
  const repaired = serverApply({
    ...initial, level: Math.max(sliceUnlockLevel(hen), sliceUnlockLevel(fish), sliceUnlockLevel(rice), sliceUnlockLevel(dish), REPAIRS.KITCHEN.minLevel ?? 1, workFixture && soup ? sliceUnlockLevel(soup) : 1),
    gold: fundedBuildings.reduce((sum, building) => sum + REPAIRS[building].gold, 0)
      + 2 * (hen.buyCostGold + fish.buyCostGold + rice.buyCostGold)
      + (workFixture ? RECLAIM_REGIONS.reduce((sum, _, index) => sum + reclaimCost(index), 0)
        + SLICE_CROPS.reduce((sum, id) => sum + (findItem(id)?.buyCostGold ?? 0), 0) + fish.buyCostGold : 0),
    inventory: repairInventory,
  }, (workFixture ? [] : buildingRepairs).map((structureId) => ({ type: 'REPAIR', structureId })), start, random);
  const failedRepair = repaired.results.find((result) => !result.ok);
  if (failedRepair) throw new Error(failedRepair.message);

  let save = repaired.save;
  const tileFor = (id: string) => save.tiles.find((tile) => tile.id === id);
  // The first slot of each area starts ready. The second matures a minute later.
  const fixtureItems = [
    { item: hen, ids: workFixture ? [] : regions.coop.ids },
    { item: fish, ids: regions.pond.ids.slice(0, 2) },
    { item: rice, ids: regions.garden.ids },
  ];
  const firstMaturity = start + Math.max(...fixtureItems.map(({ item }) => growMs(item, initial.region)));
  const planting = fixtureItems.flatMap(({ item, ids }) => {
    const at = firstMaturity - growMs(item, initial.region);
    return ids.map((id, slot) => ({ id, species: item.id, at: at + slot * 60_000 }));
  }).sort((a, b) => a.at - b.at);
  for (const { id, species, at } of planting) {
    const out = serverApply(save, [{ type: 'PLANT', tileId: id, itemId: species }], at, random);
    if (!out.results[0].ok) throw new Error(out.results[0].message);
    save = out.save;
  }
  let now = firstMaturity;
  // Exercise eating in the local demo after a real heavy-work action. The full
  // fixture leaves stamina untouched for the refusal case.
  if (!fullStamina) {
    const stump = OBSTACLES.find((obstacle) => obstacle.kind === 'TREE');
    if (!stump) throw new Error('Thiếu gốc cây cho hồ sơ thử thể lực.');
    const cleared = serverApply(save, [{ type: 'CLEAR', obstacleId: stump.id }], now, random);
    if (!cleared.results[0].ok) throw new Error(cleared.results[0].message);
    save = cleared.save;
  }
  // Seed one fixture order per harvest area. Both the requirements and payouts
  // come from makeOrder, and the player starts without any of those goods.
  const orderFixtures = [rice, fish, hen];
  save = {
    ...save,
    orders: {
      slots: orderFixtures.map((item, index) => makeOrder([item.id], () => 0, index + 1)),
      readyAt: orderFixtures.map(() => 0),
      seq: orderFixtures.length,
    },
  };

  function inventorySnapshot() {
    return {
      rice: save.inventory[regions.garden.species] ?? 0,
      greens: save.inventory.CROP_02 ?? 0,
      corn: save.inventory.CROP_03 ?? 0,
      onion: save.inventory.CROP_04 ?? 0,
      mustard: save.inventory.CROP_05 ?? 0,
      fish: save.inventory[regions.pond.species] ?? 0,
      eggs: save.inventory[regions.coop.species] ?? 0,
      cookedRice: save.inventory[STARTER_RECIPE_ID] ?? 0,
      soup: save.inventory[SOUP_ID] ?? 0,
      mudBuckets: save.inventory[MUD_ITEM_ID] ?? 0,
      wood: save.inventory.MAT_GO ?? 0,
      stone: save.inventory.MAT_DA ?? 0,
      wallet: save.gold,
      stamina: withRegen(save, now).stamina,
      maxStamina: save.maxStamina,
    };
  }

  function kitchenSnapshot() {
    const machine = save.machines?.[SLICE_KITCHEN_ID];
    const readyAt = machine?.readyAt ?? null;
    return {
      ...inventorySnapshot(),
      riceCost,
      isSoup: machine?.craftItemId === SOUP_ID,
      dishName: machine?.craftItemId ? findItem(machine.craftItemId)?.name : null,
      at: now,
      readyAt,
      state: !machine?.craftItemId || readyAt === null ? 'idle' : now < readyAt ? 'cooking' : 'ready',
    };
  }

  function htxSnapshot() {
    return {
      ...inventorySnapshot(),
      board: boardOf(save).slots.map((order) => order && ({
        id: order.id, reward: order.gold, xp: order.xp,
        lines: order.lines.map(({ itemId, qty }) => ({
          itemId, qty, name: findItem(itemId)?.name ?? itemId, have: save.inventory[itemId] ?? 0,
        })),
      })),
      level: save.level,
      xp: save.xp,
    };
  }

  function snapshot(region: Region) {
    const { species, ids } = regions[region];
    return {
      at: now,
      after: save.inventory[species] ?? 0,
      board: ids.map((id) => {
        const tile = tileFor(id);
        return {
          id, stocked: tile?.itemId === species, mature: tile !== undefined && isMature(tile, now),
          cycles: tile?.harvestsLeft ?? 0, matureAt: tile?.matureAt ?? null,
        };
      }),
      ...(region === 'garden' ? {
        crops: save.tiles.filter(tile => tile.zoneType === 'LAND').flatMap((tile, index) =>
          tile.itemId && tile.itemId !== regions.garden.species && SLICE_CROPS.includes(tile.itemId) ? [{
            id: tile.id, number: index + 1, species: tile.itemId, stocked: true,
            mature: isMature(tile, now), matureAt: tile.matureAt,
          }] : []),
      } : {}),
      ...(region === 'pond' ? { mud: save.pondMudCounter, mudCap: MAX_POND_MUD } : {}),
    };
  }

  let choice: StoryPath | null = null;
  const profile = chapter2Fixture ? 'chapter2' : undefined;
  const matching = persisted && persisted.profile === profile;
  const storedSave = matching && reconcileSliceSave(persisted.save);
  // v1 stores the chapter choice beside the farm. Join it only on the trusted side.
  const rawSave = persisted?.save;
  const invalidSave = chapter2Fixture && matching && (
    !Number.isSafeInteger(persisted.now) || Number(persisted.now) < now ||
    !storedSave || storedSave.staminaUpdatedAt > Number(persisted.now) ||
    !rawSave || typeof rawSave !== 'object' || 'chapter2Choice' in rawSave ||
    !loadChapterTwoSave({ ...rawSave, chapter2Choice: persisted.chapter2Choice ?? undefined })
  );
  if (!invalidSave && persisted && storedSave && typeof persisted.now === 'number' &&
      Number.isFinite(persisted.now) && persisted.now >= now) {
    save = storedSave;
    now = persisted.now;
    if (chapter2Fixture && (persisted.chapter2Choice === 'EMP' || persisted.chapter2Choice === 'PRAG')) {
      choice = persisted.chapter2Choice;
    }
  }

  function boardState() {
    const board = {
      ...workState(save, now, regions.garden.ids),
      livestock: (['pond', 'coop'] as const).flatMap(region =>
        snapshot(region).board.map((row, index) => ({
          ...row, region, number: index + 1,
          price: (region === 'pond' ? fish! : hen!).buyCostGold,
          locked: region === 'coop' && !estateOf(save).repaired.includes('COOP'),
          minutes: row.matureAt === null ? null : Math.max(0, Math.ceil((row.matureAt - now) / 60000)),
        }))),
    };
    if (!chapter2Fixture) return board;
    const trial = chapterTwo(save, choice);
    const genealogy = board.groups.find(group => group.name === 'Gia Phả');
    if (genealogy) {
      for (const job of trial.jobs) genealogy.jobs.push({ ...job, confirm: undefined, pot: false });
    }
    return { ...board, chapter2: trial.state };
  }

  return {
    dispatch,
    invalidSave: Boolean(invalidSave),
    serialize: () => JSON.stringify(chapter2Fixture ? { save, now, profile, chapter2Choice: choice } : { save, now }),
  };

  function dispatch(method: string, path: string, raw: string): FarmResponse {
    if (invalidSave) return reply(409, { ok: false, message: 'Bản lưu Chương 2 không hợp lệ, đã dừng ghi.' });
    // One read-only view at the session clock. No fixture initialization or writes.
    if (method === 'GET' && path === '/land') {
      const next = estateOf(save).reclaimed;
      const region = RECLAIM_REGIONS[next];
      const fields = save.tiles.filter(tile => tile.zoneType === 'LAND');
      const left = Math.min(...fields.map(tile => tile.tileX));
      const top = Math.min(...fields.map(tile => tile.tileY));
      return reply(200, {
        expansion: region ? {
          id: `reclaim:${next}`, gold: reclaimCost(next), stamina: EXPAND_STAMINA,
          tiles: region.map(tile => ({ x: tile.x - left, z: tile.y - top })),
        } : null,
        dragLimit: BATCH_DRAG_MAX,
        riceSlots: regions.garden.ids,
        plots: fields.map(tile => ({
          tool: toolForPlot(tile, now), x: tile.tileX - left, z: tile.tileY - top,
          id: tile.id, species: tile.itemId, mature: Boolean(tile.itemId && isMature(tile, now)),
        })),
        pond: snapshot('pond').board, coop: snapshot('coop').board,
        kitchen: kitchenSnapshot(), gold: save.gold, stamina: withRegen(save, now).stamina,
      });
    }
    if (method === 'GET' && path === '/work') return reply(200, boardState());
    if (method === 'GET' && path === '/inventory') return reply(200, inventorySnapshot());
    if (method === 'GET' && path === '/htx/board') return reply(200, htxSnapshot());
    if (method === 'GET' && path === '/kitchen') return reply(200, kitchenSnapshot());
    if (method === 'POST') {
      if (path === '/inventory/eat') {
        const before = withRegen(save, now).stamina;
        const out = serverApply(save, [{ type: 'EAT', productId: STARTER_RECIPE_ID }], now, random);
        save = out.save;
        const state = inventorySnapshot();
        const { ok, message } = out.results[0];
        return reply(200, { ...state, ok, message, gained: ok ? state.stamina - before : 0 });
      }
      if (path === '/kitchen/advance') {
        const readyAt = save.machines?.[SLICE_KITCHEN_ID]?.readyAt;
        if (readyAt != null) now = Math.max(now, readyAt);
        return reply(200, kitchenSnapshot());
      }
      if (path === '/kitchen/cook' || path === '/kitchen/collect') {
        const out = serverApply(save, [path === '/kitchen/cook'
          ? { type: 'COOK', productId: STARTER_RECIPE_ID }
          : { type: 'COLLECT_DISH' }], now, random);
        save = out.save;
        return reply(200, { ...kitchenSnapshot(), ...out.results[0] });
      }
    }
    const delivery = path === '/htx/deliver';
    const work = path === '/work/run';
    const area = path.split('/')[1];
    const region: Region = area === 'garden' || area === 'pond' ? area : 'coop';
    const { species, ids } = regions[region];
    if (method === 'GET' && path === '/' + region) return reply(200, snapshot(region));
    const prefix = region === 'coop' ? '' : '/' + region;
    if (method === 'POST' && path === prefix + '/advance') {
      now = Math.max(now, ...ids.map((id) => tileFor(id)?.matureAt ?? now));
      return reply(200, snapshot(region));
    }
    if (method !== 'POST' || (!delivery && !work && path !== prefix + '/harvest')) {
      return reply(404, { message: 'Không tìm thấy thao tác.' });
    }
    const invalid = { message: 'Thao tác không hợp lệ.' };
    if (raw.length > 512) return reply(400, invalid);
    let payload: unknown;
    try {
      payload = JSON.parse(raw);
    } catch {
      return reply(400, invalid);
    }
    if (work) {
      if (!payload || typeof payload !== 'object' || !('id' in payload) || typeof payload.id !== 'string') {
        return reply(400, invalid);
      }
      const { id } = payload;
      const ingredients = 'ingredients' in payload ? payload.ingredients : [];
      if (!Array.isArray(ingredients) || ingredients.length > POT_MAX_INGREDIENTS ||
          !ingredients.every((item): item is string => typeof item === 'string' && workIngredients.includes(item))) {
        return reply(400, invalid);
      }
      if (chapter2Fixture && (id === 'chapter:2' || id.startsWith('path:2:') || id === 'dredge' || id.startsWith('mud:'))) {
        const action = id === 'chapter:2' ? { type: 'CLAIM_CHAPTER', chapterNo: 2 }
          : id === 'dredge' ? { type: 'DREDGE' }
          : id.startsWith('mud:') ? { type: 'APPLY_MUD', tileId: id.slice(4) }
          : { type: 'CHOOSE_CHAPTER_TWO', path: id.slice(7) };
        const out = applyChapterTwoBatch({ ...save, chapter2Choice: choice ?? undefined }, [action], now, () => 0);
        if (!out) return reply(400, { ...boardState(), ok: false, message: invalid.message });
        const result = out.results[0];
        if (result.ok) {
          const { chapter2Choice, ...next } = out.save;
          save = next;
          choice = chapter2Choice ?? null;
        }
        return reply(200, { ...boardState(), ok: result.ok, message: result.message });
      }
      const job = workGroups(save, now, regions.garden.ids).flatMap(({ jobs }) => jobs).find((candidate) => candidate.id === id);
      if (!job) return reply(200, { ...boardState(), ok: false, message: 'Việc đã đổi. Chọn lại từ bảng.' });
      if (job.confirm && (!('confirmed' in payload) || payload.confirmed !== true)) {
        return reply(200, { ...boardState(), ok: false, message: 'Hãy xác nhận trước khi thực hiện.' });
      }
      const out = performWork(save, now, job, ingredients, workFixture ? () => 0 : Math.random);
      save = out.save;
      now = out.now;
      return reply(200, { ...boardState(), ok: out.ok, message: out.message });
    }
    if (delivery) {
      if (!payload || typeof payload !== 'object' || !('slot' in payload) || !('id' in payload) ||
          typeof payload.slot !== 'number' || !Number.isInteger(payload.slot) ||
          typeof payload.id !== 'number' || !Number.isInteger(payload.id)) {
        return reply(400, invalid);
      }
      const { slot, id } = payload;
      const order = boardOf(save).slots[slot];
      if (!order || order.id !== id) {
        return reply(200, { ...htxSnapshot(), ok: false, message: 'Phiếu đã đổi. Hãy kiểm tra phiếu đang hiện.' });
      }
      const out = serverApply(save, [{ type: 'DELIVER_ORDER', slot }], now, () => 0);
      save = out.save;
      const result = out.results[0];
      return reply(200, {
        ...htxSnapshot(), action: 'DELIVER_ORDER', ok: result.ok, message: result.message,
        slot, from: order.id, to: boardOf(save).slots[slot]?.id ?? null,
        gold: out.ledger.find((entry) => entry.reason === 'DELIVER_ORDER')?.delta ?? 0,
      });
    }
    if (!payload || typeof payload !== 'object' || !('id' in payload) ||
        typeof payload.id !== 'string' || !ids.includes(payload.id)) {
      return reply(400, invalid);
    }
    const before = save.inventory[species] ?? 0;
    const out = serverApply(save, [{ type: 'HARVEST', tileId: payload.id }], now, random);
    save = out.save;
    const state = snapshot(region);
    return reply(200, {
      ...state, before, targetIds: [payload.id], results: out.results.map(({ ok }) => ok),
      ...(region !== 'coop' ? { qty: state.after - before } : {}),
      message: out.results[0].message,
    });
  }
}
