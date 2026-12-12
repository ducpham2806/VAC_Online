import { GAME_CATALOG } from '../src/data/masterData';
import * as seed from './catalogSeedCore';

export { CATALOG_SEED_PATH, RECIPE_SEED_PATH } from './catalogSeedCore';
export const buildCatalogSeedSql = (items = GAME_CATALOG) => seed.buildCatalogSeedSql(items);
export const buildRecipeSeedSql = (items = GAME_CATALOG) => seed.buildRecipeSeedSql(items);
