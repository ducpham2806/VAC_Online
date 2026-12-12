import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { GAME_CATALOG } from '../src/data/masterData';
import { CROP_SEASONS } from '../src/data/seasons';
import { parseData } from './catalogData';

const catalog = readFileSync('data/catalog.csv', 'utf8');
const recipes = readFileSync('data/recipes.csv', 'utf8');
const first = catalog.split(/\r?\n/)[1];

describe('ADR-003 · CSV là nguồn catalog', () => {
  it('khớp toàn bộ trường, thứ tự, mùa và công thức, kể cả BOM/CRLF', () => {
    const result = parseData('\uFEFF' + catalog.replace(/\r?\n/g, '\r\n'), recipes);
    expect(result.items).toStrictEqual(GAME_CATALOG);
    expect(result.seasons).toStrictEqual(CROP_SEASONS);
  });
  it('đọc dấu phẩy và nháy kép, giữ nguyên số 0 và trường tùy chọn', () => {
    const { items } = parseData(catalog.replace('Lúa Nước (Tẻ Thơm)', '"Lúa, ""tẻ"""'), recipes);
    expect(items[0].name).toBe('Lúa, "tẻ"');
    expect(items[0].staminaDelta).toBe(0);
    expect(items.find(i => i.id === 'BM_HOME_01')).not.toHaveProperty('maxMarketGold');
  });
  it('từ chối ID trùng, số sai, tiêu đề thiếu và mùa lạ', () => {
    expect(() => parseData(catalog + '\n' + first, recipes)).toThrow(/trùng/);
    expect(() => parseData(catalog.replace(',All,1,', ',All,-1,'), recipes)).toThrow(/Unlock_Level/);
    expect(() => parseData(catalog.replace('Name_VN', 'ID'), recipes)).toThrow(/tiêu đề/);
    expect(() => parseData(catalog.replace('XUAN|', 'SPRING|'), recipes)).toThrow(/mùa/);
  });
  it('từ chối liên kết máy, mã, lượng và dòng nguyên liệu sai', () => {
    expect(() => parseData(catalog.replace(',MAC_02,0,', ',CROP_01,0,'), recipes)).toThrow(/máy/);
    expect(() => parseData(catalog, recipes.replace('CROP_01', 'MISSING'))).toThrow(/nguyên liệu/);
    expect(() => parseData(catalog, recipes.replace('CROP_01,3', 'CROP_01,0'))).toThrow(/Qty/);
    expect(() => parseData(catalog, recipes + '\nPROD_01,CROP_01,3')).toThrow(/trùng/);
  });
});
