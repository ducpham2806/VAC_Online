import { createFarmSession } from '../qa/farm-session';

const storageKey = 'vac_p2_preview_farm_v1';
type FarmOptions = NonNullable<Parameters<typeof createFarmSession>[0]>;

function loadFarm() {
  try {
    const raw = localStorage.getItem(storageKey);
    const persisted: FarmOptions['persisted'] = raw === null ? undefined : JSON.parse(raw);
    return createFarmSession({ workFixture: true, persisted });
  } catch {
    return createFarmSession({ workFixture: true });
  }
}

let farm = loadFarm();
window.addEventListener('storage', (event) => {
  if (event.key === storageKey || event.key === null) farm = loadFarm();
});

function vacP2Request(method: string, path: string, body: string) {
  const result = farm.dispatch(method, path, body);
  if (method === 'POST' && result.status === 200) {
    try {
      localStorage.setItem(storageKey, farm.serialize());
    } catch {
      // Keep the current play session usable when storage is unavailable.
    }
  }
  return JSON.stringify(result);
}

Object.assign(window, { vacP2Request });
