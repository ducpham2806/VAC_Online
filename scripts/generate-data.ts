import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { parseData } from './catalogData';
import { buildCatalogSeedSql, buildRecipeSeedSql, CATALOG_SEED_PATH, RECIPE_SEED_PATH } from './catalogSeedCore';

const args = process.argv.slice(2);
if (args.some(arg => arg !== '--check')) throw new Error('Chỉ hỗ trợ --check');
const read = (path: string) => readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
const { items, seasons } = parseData(read('data/catalog.csv'), read('data/recipes.csv'));
const banner = 'SINH TỰ ĐỘNG — không sửa tay. data/catalog.csv + data/recipes.csv · npm run data:gen';
const ts = [
  '// ' + banner,
  "import type { CatalogItem, Season } from '../types';",
  '',
  'export const GAME_CATALOG: CatalogItem[] = [',
  ...items.map(item => '  ' + JSON.stringify(item) + ','),
  '];',
  '',
  'export const CROP_SEASONS: Readonly<Record<string, readonly Season[]>> = ' + JSON.stringify(seasons, null, 2) + ';',
  '',
].join('\n');
const summary = [
  '<!-- ' + banner + ' -->', '', '# Danh mục VAC', '',
  '| ID | Tên | Đợt | Cấp | Phút | Mua | Bán gốc | XP | Máy |',
  '|---|---|---:|---:|---:|---:|---:|---:|---|',
  ...items.map(i => '| ' + [i.id, i.name.replaceAll('|', '\\|'), i.unlockWave ?? '—', i.unlockLevel,
    i.growOrCraftMinutes, i.buyCostGold, i.baseSellGold, i.xpReward, i.machineId ?? '—'].join(' | ') + ' |'),
  '',
].join('\n');

const outputs = new Map([
  ['src/data/generated/catalog.ts', ts], ['docs/generated/catalog.md', summary],
  [CATALOG_SEED_PATH, buildCatalogSeedSql(items)], [RECIPE_SEED_PATH, buildRecipeSeedSql(items)],
]);
const check = args.includes('--check');
for (const [path, contents] of outputs) {
  if (existsSync(path) && read(path) === contents) continue;
  if (check) {
    console.error('Cần chạy npm run data:gen · ' + path);
    process.exitCode = 1;
  } else {
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, contents, 'utf8');
    console.log(path);
  }
}
console.log(items.length + ' thực thể · ' + Object.keys(seasons).length + ' cây · ' +
  items.filter(i => i.recipe).length + ' công thức');
