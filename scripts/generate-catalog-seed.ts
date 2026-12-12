import './generate-data';
import { writeFileSync } from 'node:fs';
import { QUEST_SEED_PATH, buildQuestSeedSql } from './questSeed';

writeFileSync(QUEST_SEED_PATH, buildQuestSeedSql(), 'utf-8');
console.log('Đã ghi ' + QUEST_SEED_PATH);
