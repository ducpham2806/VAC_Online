"""ADR-003. Read the checked-in sources only. Never execute SQL or rewrite seeds."""
import argparse
import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Use the runtime exports. Parsing TypeScript literals would miss computed values.
EXPORT = """
import { GAME_CATALOG as items } from './src/data/masterData.ts';
import { CROP_SEASONS as seasons } from './src/data/seasons.ts';
import { buildCatalogSeedSql, buildRecipeSeedSql, CATALOG_SEED_PATH, RECIPE_SEED_PATH }
  from './scripts/catalogSeed.ts';
console.log(JSON.stringify({items, seasons, catalog: buildCatalogSeedSql(),
  recipes: buildRecipeSeedSql(), catalogPath: CATALOG_SEED_PATH, recipePath: RECIPE_SEED_PATH}));
"""
# CSV header, TypeScript property, SQL column. CSV Category is the subgroup.
FIELDS = [
    ('Category', 'subGroup', 'sub_group'),
    ('Entity_Category', 'category', 'category'),
    ('Emoji', 'emoji', 'emoji'),
    ('Name_VN', 'name', 'name_vn'),
    ('Region', 'region', 'region'),
    ('Unlock_Level', 'unlockLevel', 'unlock_level'),
    ('Time_Minutes', 'growOrCraftMinutes', 'time_minutes'),
    ('Seed_Or_Buy_Cost_Gold', 'buyCostGold', 'buy_cost_gold'),
    ('Input_Ingredients', 'inputIngredients', 'input_ingredients'),
    ('Yield_Count', 'yieldCount', 'yield_count'),
    ('Base_Sell_Gold', 'baseSellGold', 'base_sell_gold'),
    ('Max_Market_Gold_2x', 'maxMarketGold', 'max_market_gold'),
    ('XP_Reward', 'xpReward', 'xp_reward'),
    ('Energy_Restore_Or_Cost', 'staminaDelta', 'stamina_delta'),
    ('Notes', 'description', 'description'),
    ('Unlock_Wave', 'unlockWave', 'unlock_wave'),
]
TEXT = {'name', 'description', 'inputIngredients', 'category', 'emoji'}
CSV_EXTRA = {'Tags', 'Machine_ID', 'Design_Notes', 'Effect_Notes', 'Stealable_Max_Per_Batch'}


def index(rows, key, source):
    result = {}
    for row in rows:
        identity = key(row)
        if not identity or identity in result:
            raise ValueError(f'{source} · ID trống hoặc trùng {identity!r}')
        result[identity] = row
    return result


def read_csv(text):
    rows = csv.DictReader(io.StringIO(text.lstrip('\ufeff')), strict=True)
    expected = {'ID', 'Seasons', *CSV_EXTRA, *(c for c, _, _ in FIELDS)}
    names = rows.fieldnames or []
    if set(names) != expected or len(names) != len(expected):
        raise ValueError(f'CSV · kiểm tra cột trùng, thiếu hoặc mới {set(names) ^ expected}')

    def key(row):
        if None in row or None in row.values():
            raise ValueError(f'CSV · sai số cột dòng {rows.line_num}')
        if row['ID'] != row['ID'].strip():
            raise ValueError(f'CSV · ID chứa khoảng trắng dòng {rows.line_num}')
        return row['ID']
    return index(rows, key, 'CSV')


# Only accept the literal VALUES syntax emitted by scripts/catalogSeed.ts.
# Match whole quoted strings before interpreting commas, parentheses and SQL NULL.
TOKEN = re.compile(r"\s*('(?:''|[^'])*'|NULL|-?[0-9]+)\s*([,)])")


def values(block, columns, source):
    start_row, separator = re.compile(r'\s*\('), re.compile(r'\s*,')
    block = block.rstrip()
    pos = 0
    while True:
        start = start_row.match(block, pos)
        if not start:
            raise ValueError(f'{source} · thiếu bộ giá trị tại {pos}')
        pos = start.end()
        cells = []
        while True:
            match = TOKEN.match(block, pos)
            if not match:
                raise ValueError(f'{source} · không đọc được giá trị tại {pos}')
            value, end = match.groups()
            cells.append(value[1:-1].replace("''", "'") if value.startswith("'")
                         else None if value == 'NULL' else int(value))
            pos = match.end()
            if end == ')':
                break
        yield dict(zip(columns, cells, strict=True))
        if pos == len(block):
            break
        comma = separator.match(block, pos)
        if not comma:
            raise ValueError(f'{source} · thiếu dấu phân cách tại {pos}')
        pos = comma.end()


def seed_tables(catalog, recipes):
    def extract(pattern, text):
        match = re.search(pattern, text, re.S)
        if not match:
            raise ValueError('Seed · định dạng ngoài phạm vi catalogSeed.ts')
        return match.groups()

    header, body = extract(r'INSERT INTO public\.master_catalog\s*\((.*?)\)\s*VALUES\s*(.*?)\nON CONFLICT', catalog)
    columns = [c.strip() for c in header.split(',')]
    expected = {'id', 'category', 'emoji', *(s for _, _, s in FIELDS)}
    if set(columns) != expected or len(columns) != len(expected):
        raise ValueError('Seed · kiểm tra cột master_catalog')
    machines, = extract(r'FROM \(VALUES\s*(.*?)\n\) AS v\(id, machine_id\)', recipes)
    ingredients, = extract(r'INSERT INTO public\.recipe_ingredients \(product_id, item_id, qty\)\s*VALUES\s*(.*?)\nON CONFLICT', recipes)
    return {
        'master_catalog': index(values(body, columns, 'catalog'), lambda r: r['id'], 'catalog'),
        'machine_id': index(values(machines, ['id', 'machine_id'], 'machine'), lambda r: r['id'], 'machine'),
        'recipe_ingredients': index(values(ingredients, ['product_id', 'item_id', 'qty'], 'recipe'),
                                    lambda r: (r['product_id'], r['item_id']), 'recipe'),
    }


def sql_differences(expected, actual):
    for table, wanted in expected.items():
        found = actual[table]
        for key in sorted(wanted.keys() | found.keys()):
            if key not in wanted or key not in found:
                yield dict(table=table, id=key, field='ID', expected=wanted.get(key), sql=found.get(key))
                continue
            for column, value in wanted[key].items():
                if value != found[key][column]:
                    yield dict(table=table, id=key, field=column, expected=value, sql=found[key][column])


def normalize(prop, raw):
    if not raw and prop in ('inputIngredients', 'yieldCount', 'maxMarketGold'):
        return None
    if prop in TEXT or prop == 'subGroup':
        return raw
    if prop == 'region':
        return re.sub(r'_(CROSS|HYBRID|RECIPE)$', '', raw.upper())
    if prop == 'staminaDelta':
        # Do not interpret a percentage, a range, or a bundle as an energy change.
        match = re.fullmatch(r'([+-]?\d+)(?: Energy(?:[ /].*)?)?', raw)
        return int(match[1]) if match else None
    if prop == 'unlockWave' and not raw:
        return None
    if not re.fullmatch(r'[+-]?\d+', raw):
        raise ValueError(f'CSV · {prop} không phải số nguyên {raw!r}')
    return int(raw)


def audit(runtime, csv_text, catalog, recipes):
    items = index(runtime['items'], lambda r: r['id'], 'GAME_CATALOG')
    rows = read_csv(csv_text)
    expected = seed_tables(runtime['catalog'], runtime['recipes'])
    actual = seed_tables(catalog, recipes)
    sql = actual['master_catalog']
    missing, differences = [], []
    for key in sorted(items.keys() | rows.keys() | sql.keys()):
        item, row, seed = items.get(key), rows.get(key), sql.get(key)
        if item is None or row is None or seed is None:
            missing.append(dict(id=key, csv=row is not None, ts=item is not None, sql=seed is not None,
                                name=(item or {}).get('name') or (row or {}).get('Name_VN') or (seed or {}).get('name_vn')))
        if not item or not row:
            continue
        for header, prop, column in FIELDS:
            raw = row[header]
            parsed = normalize(prop, raw)
            value = item.get(prop)
            # Expose both the raw value and the seed fallback. Never infer a gameplay rule from it.
            target = expected['master_catalog'][key][column] if value is None else value
            if parsed is None and value is None:
                continue
            if prop == 'staminaDelta' and parsed is None:
                group = 'unparsed'
            elif parsed == target:
                continue
            elif prop == 'maxMarketGold':
                group = 'cap'
            elif prop in TEXT:
                group = 'text'
            else:
                group = 'direct'
            differences.append(dict(group=group, id=key, field=prop, column=header, csv=raw, ts=value,
                                    sql=seed[column] if seed else None, target=target))
        for header, prop, value in [('Tags', 'tags', '|'.join(item['tags'])),
                                    ('Machine_ID', 'machineId', item.get('machineId', ''))]:
            if row[header] != value:
                differences.append(dict(group='direct', id=key, field=prop, column=header, csv=row[header], ts=value,
                                        sql=actual['machine_id'].get(key, {}).get('machine_id') if prop == 'machineId' else None,
                                        target=value))
    seasons = {k: '|'.join(v) for k, v in runtime['seasons'].items()}
    for key in sorted(rows.keys() & items.keys()):
        raw = rows[key]['Seasons']
        if raw != seasons.get(key, ''):
            differences.append(dict(group='season', id=key, field='CROP_SEASONS', column='Seasons',
                                    csv=raw, ts=seasons.get(key), sql=None, target=seasons.get(key)))
    recipe_rows = csv.DictReader(io.StringIO(runtime['recipeCsv']), strict=True)
    quantities = index(recipe_rows, lambda r: (r['Product_ID'], r['Item_ID']), 'recipes.csv')
    wanted = expected['recipe_ingredients']
    for key in sorted(quantities.keys() | wanted.keys()):
        raw = quantities.get(key, {}).get('Qty')
        target = wanted.get(key, {}).get('qty')
        if raw != str(target):
            differences.append(dict(group='recipe', id=key[0], field='recipe.' + key[1], column='Qty',
                                    csv=raw, ts=target, sql=actual['recipe_ingredients'].get(key, {}).get('qty'),
                                    target=target))
    return dict(counts={'csv': len(rows), 'ts': len(items), 'seasons': len(seasons),
                        **{k: len(v) for k, v in actual.items()}},
                seedsMatch={'master': runtime['catalog'] == catalog, 'recipe': runtime['recipes'] == recipes},
                missing=missing, differences=differences, sqlDifferences=list(sql_differences(expected, actual)))


def load_sources():
    runtime = json.loads(subprocess.check_output(
        ['node', '--import', 'tsx', '--input-type=module', '-e', EXPORT], cwd=ROOT))
    runtime['recipeCsv'] = (ROOT / 'data/recipes.csv').read_text(encoding='utf-8-sig')
    return (runtime, *((ROOT / path).read_text(encoding='utf-8') for path in
                       ('data/catalog.csv', runtime['catalogPath'], runtime['recipePath'])))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Xuất dữ liệu đối chiếu đầy đủ')
    args = parser.parse_args()
    report = audit(*load_sources())
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(report['counts'], 'Seed khớp', report['seedsMatch'])
        print('Thiếu ID', len(report['missing']), '· Seed lệch', len(report['sqlDifferences']))
        for row in report['missing'] + report['sqlDifferences']:
            print(row)
        print('Nhóm / trường / số ô')
        for (group, field), count in sorted(Counter((r['group'], r['field']) for r in report['differences']).items()):
            print(group, field, count)
        print('Dùng --json để xem từng ID, trường và giá trị.')
    if report['missing'] or report['differences'] or not all(report['seedsMatch'].values()) or report['sqlDifferences']:
        sys.exit(1)


if __name__ == '__main__':
    main()
