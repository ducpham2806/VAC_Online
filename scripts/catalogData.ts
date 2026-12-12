import type { CatalogItem, EntityCategory, Season, UnlockWave } from '../src/data/types';

const categories = [
  'CROP', 'TREE', 'MUTANT_CROP', 'ANIMAL', 'PET', 'AQUA', 'MACHINE', 'RECIPE',
  'CRAFT_GEAR', 'FASHION', 'WORKER', 'BENCHMARK_FEATURE', 'DEFENSE', 'IAP',
] as const satisfies readonly EntityCategory[];
const columns = ('Category ID Entity_Category Name_VN Region Unlock_Level Unlock_Wave Seasons Time_Minutes ' +
  'Seed_Or_Buy_Cost_Gold Input_Ingredients Yield_Count Base_Sell_Gold Max_Market_Gold_2x XP_Reward ' +
  'Energy_Restore_Or_Cost Emoji Tags Notes Machine_ID Stealable_Max_Per_Batch Design_Notes Effect_Notes').split(' ');

function check(ok: unknown, message: string): asserts ok {
  if (!ok) throw new Error(message);
}

// One record per physical line, with Excel-style double quotes and doubled escapes.
function rows(text: string, fields: string[], file: string) {
  const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).filter(line => line.trim());
  function cells(line: string, index: number) {
    const result: string[] = [];
    const cell = /(?:"((?:[^"]|"")*)"|([^",]*)),/gy;
    const input = line + ',';
    while (cell.lastIndex < input.length) {
      const m = cell.exec(input);
      check(m, file + ' · sai dấu nháy dòng ' + (index + 1));
      result.push(m[1] === undefined ? m[2] : m[1].replace(/""/g, '"'));
    }
    check(result.length === fields.length, file + ' · sai số cột dòng ' + (index + 1));
    return result;
  }
  const [header, ...body] = lines.map(cells);
  check(header && fields.every(name => header.includes(name)), file + ' · sai tiêu đề');
  check(body.length, file + ' · không có dữ liệu');
  return body.map(values => Object.fromEntries(header.map((key, i) => [key, values[i]])));
}

function integer(raw: string, label: string, min = 0, max = 2147483647) {
  const n = Number(raw);
  check(/^[+-]?\d+$/.test(raw) && n >= min && n <= max, label + ' · số không hợp lệ ' + raw);
  return n;
}

function list(raw: string, label: string) {
  const parts = raw.split('|');
  check(parts.every(v => v && v === v.trim()) && new Set(parts).size === parts.length, label + ' · danh sách lỗi');
  return parts;
}

export function parseData(catalog: string, recipes: string) {
  const byId = new Map<string, CatalogItem>();
  const seasons: Record<string, Season[]> = {};
  for (const row of rows(catalog, columns, 'catalog.csv')) {
    const id = row.ID;
    check(/^[A-Z][A-Z0-9_]+$/.test(id) && !byId.has(id), 'ID trùng hoặc sai ' + id);
    const category = categories.find(v => v === row.Entity_Category);
    const region = row.Region.toUpperCase().replace(/_(CROSS|HYBRID|RECIPE)$/, '');
    check(category && ['ALL', 'NORTH', 'CENTRAL', 'SOUTH'].includes(region), id + ' · loại hoặc miền sai');
    for (const field of ['Name_VN', 'Category', 'Emoji', 'Notes']) check(row[field].trim(), id + ' · thiếu ' + field);
    const num = (key: string, min = 0) => integer(row[key], id + ' · ' + key, min);
    if (row.Stealable_Max_Per_Batch) num('Stealable_Max_Per_Batch');
    const crop = ['CROP', 'TREE', 'MUTANT_CROP'].includes(category);
    check(crop === id.startsWith('CROP_') && crop === Boolean(row.Seasons), id + ' · mùa gieo không khớp');
    if (crop) {
      const values = list(row.Seasons, id);
      check(values.every(v => ['XUAN', 'HA', 'THU', 'DONG'].includes(v)), id + ' · sai mùa');
      seasons[id] = values as Season[];
    }
    if (/^(CROP|ANI|AQUA)_/.test(id)) check(row.Unlock_Wave, id + ' · thiếu Đợt');
    const item: CatalogItem = {
      id, category, subGroup: row.Category, name: row.Name_VN, region: region as CatalogItem['region'],
      unlockLevel: num('Unlock_Level', 1),
      ...(row.Unlock_Wave && { unlockWave: integer(row.Unlock_Wave, id + ' · Đợt', 1, 5) as UnlockWave }),
      buyCostGold: num('Seed_Or_Buy_Cost_Gold'), baseSellGold: num('Base_Sell_Gold'),
      ...(row.Max_Market_Gold_2x && { maxMarketGold: num('Max_Market_Gold_2x') }),
      growOrCraftMinutes: num('Time_Minutes'),
      ...(row.Yield_Count && { yieldCount: num('Yield_Count', 1) }),
      ...(row.Input_Ingredients && { inputIngredients: row.Input_Ingredients }),
      ...(row.Machine_ID && { machineId: row.Machine_ID, recipe: [] }),
      xpReward: num('XP_Reward'), staminaDelta: num('Energy_Restore_Or_Cost', -2147483648),
      emoji: row.Emoji, tags: list(row.Tags, id), description: row.Notes,
    };
    check(item.baseSellGold * 2 <= 2147483647, id + ' · trần giá vượt giới hạn SQL');
    if (item.maxMarketGold !== undefined) check(item.maxMarketGold === item.baseSellGold * 2, id + ' · trần giá khác 2×');
    byId.set(id, item);
  }
  for (const { Product_ID: id, Item_ID: itemId, Qty } of rows(recipes, ['Product_ID', 'Item_ID', 'Qty'], 'recipes.csv')) {
    const product = byId.get(id);
    check(product?.recipe && byId.has(itemId) && id !== itemId, id + ' · sai sản phẩm hoặc nguyên liệu ' + itemId);
    check(!product.recipe.some(line => line.itemId === itemId), id + ' · trùng nguyên liệu ' + itemId);
    product.recipe.push({ itemId, qty: integer(Qty, id + ' · Qty', 1) });
  }
  for (const item of byId.values()) {
    if (item.machineId) check(byId.get(item.machineId)?.category === 'MACHINE' && item.recipe?.length,
      item.id + ' · sai máy hoặc thiếu nguyên liệu');
  }
  return { items: [...byId.values()], seasons };
}
