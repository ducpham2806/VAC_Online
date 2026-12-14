import { installFrameMeter } from './frame-meter';
import { createFarmSession } from '../qa/farm-session';

declare const VAC_CHAPTER2_FIXTURE: boolean;
const chapter2Fixture = typeof VAC_CHAPTER2_FIXTURE !== 'undefined' && VAC_CHAPTER2_FIXTURE;
const storageKey = chapter2Fixture ? 'vac_p2_chapter2_fixture_v1' : 'vac_p2_preview_farm_v1';
type FarmOptions = NonNullable<Parameters<typeof createFarmSession>[0]>;

let lastRaw: string | null = null;

function loadFarm() {
  try {
    lastRaw = localStorage.getItem(storageKey);
    const persisted: FarmOptions['persisted'] = lastRaw === null ? undefined : JSON.parse(lastRaw);
    if (chapter2Fixture && lastRaw !== null && persisted?.profile !== 'chapter2') return null;
    const session = createFarmSession({ workFixture: true, chapter2Fixture, persisted });
    return session.invalidSave ? null : session;
  } catch {
    return chapter2Fixture ? null : createFarmSession({ workFixture: true });
  }
}

let farm = loadFarm();
window.addEventListener('storage', (event) => {
  if (event.key === storageKey || event.key === null) farm = loadFarm();
});

const conflict = JSON.stringify({ status: 409, payload: { ok: false, message: 'Không thể ghi hồ sơ Chương 2. Kiểm tra bản lưu.' } });

function vacP2Request(method: string, path: string, body: string) {
  // A storage event may not have reached this tab when the player clicks.
  if (chapter2Fixture) {
    try {
      if (localStorage.getItem(storageKey) !== lastRaw) farm = loadFarm();
    } catch {
      return conflict;
    }
  }
  if (!farm) return conflict;
  const result = farm.dispatch(method, path, body);
  if (method === 'POST' && result.status === 200) {
    try {
      const next = farm.serialize();
      if (chapter2Fixture && localStorage.getItem(storageKey) !== lastRaw) {
        farm = loadFarm();
        return conflict;
      }
      localStorage.setItem(storageKey, next);
      lastRaw = next;
    } catch {
      if (chapter2Fixture) {
        farm = loadFarm();
        return conflict;
      }
      // Regular preview keeps the in-memory session if storage is unavailable.
    }
  }
  return JSON.stringify(result);
}

Object.assign(window, { vacP2Request });

if (typeof document !== 'undefined' && new URLSearchParams(window.location.search).get('perf') === '1') {
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', installFrameMeter, { once: true });
  } else installFrameMeter();
}
