import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';

const required = [
  'index.apple-touch-icon.png',
  'index.audio.position.worklet.js',
  'index.audio.worklet.js',
  'index.html',
  'index.icon.png',
  'index.js',
  'index.pck',
  'index.png',
  'index.wasm',
  'p2-engine.js',
  'vercel.json',
];

async function referenceHashes(path) {
  if (path === undefined) return null;
  const hashes = new Map();
  for (const line of (await readFile(path, 'utf8')).trim().split(/\r?\n/)) {
    const entry = /^([a-f0-9]{64}) [ *]([a-z0-9.-]+)$/i.exec(line);
    assert(entry && required.includes(entry[2]) && !hashes.has(entry[2]), 'Invalid manifest entry: ' + line);
    hashes.set(entry[2], entry[1].toLowerCase());
  }
  assert.equal(hashes.size, required.length, 'Manifest must cover every export file');
  return hashes;
}

async function readOverLoopback(directory) {
  const server = createServer(async (request, response) => {
    const name = request.url?.slice(1);
    if (request.method !== 'GET' || !required.includes(name)) {
      response.writeHead(404).end();
      return;
    }
    try {
      const data = await readFile(join(directory, name));
      response.writeHead(200, { 'Content-Length': data.length }).end(data);
    } catch {
      response.writeHead(404).end();
    }
  });
  const started = once(server, 'listening');
  server.listen(0, '127.0.0.1');
  await started;
  try {
    const { port } = server.address();
    return await Promise.all(required.map(async (name) => {
      const response = await fetch('http://127.0.0.1:' + port + '/' + name);
      assert.equal(response.status, 200, name);
      const bytes = Buffer.from(await response.arrayBuffer());
      assert(bytes.length > 0, name + ' is empty');
      return [name, bytes];
    }));
  } finally {
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  }
}

function checkKitchenBridge(bundle) {
  const saved = new Map();
  function reopen() {
    const window = { addEventListener() {} };
    const localStorage = {
      getItem: (key) => saved.get(key) ?? null,
      setItem: (key, value) => saved.set(key, value),
    };
    runInNewContext(bundle, { window, localStorage }, { timeout: 5000 });
    return (method, path, body = {}) => {
      const reply = JSON.parse(window.vacP2Request(method, path, JSON.stringify(body)));
      assert.equal(reply.status, 200, path);
      return reply.payload;
    };
  }

  let call = reopen();
  const initial = call('GET', '/land');
  assert.equal(call('POST', '/work/run', { id: 'reclaim:1', confirmed: true }).ok, false);
  assert.deepEqual(call('GET', '/land'), initial);
  for (const count of [14, 28]) {
    const before = call('GET', '/land');
    const { id, gold, stamina, tiles } = before.expansion;
    assert.equal(call('POST', '/work/run', { id }).ok, false);
    assert.deepEqual(call('GET', '/land'), before);
    assert.equal(call('POST', '/work/run', { id, confirmed: true }).ok, true);
    call = reopen();
    const after = call('GET', '/land');
    assert.equal(after.plots.length, count);
    assert.equal(after.gold, before.gold - gold);
    assert.equal(after.stamina, before.stamina - stamina);
    assert.deepEqual(after.plots.slice(0, before.plots.length), before.plots);
    assert.deepEqual(after.plots.slice(before.plots.length).map(({ x, z }) => ({ x, z })), tiles);
    assert.equal(call('POST', '/work/run', { id, confirmed: true }).ok, false);
    assert.deepEqual(call('GET', '/land'), after);
  }
  assert.equal(call('GET', '/land').expansion, null);
  saved.clear();
  call = reopen();
  assert.equal(call('POST', '/work/run', { id: 'repair:KITCHEN', confirmed: true }).ok, true);
  const land = call('GET', '/land');
  assert.equal(new Set(land.plots.map(plot => plot.x + ',' + plot.z)).size, land.plots.length);
  assert.deepEqual(land.pond, call('GET', '/pond').board);
  assert.deepEqual(land.coop, call('GET', '/coop').board);
  assert.deepEqual(land.kitchen, call('GET', '/kitchen'));
  assert.deepEqual(call('GET', '/land'), land);
  const { board } = call('POST', '/garden/advance');
  for (const { id } of board) {
    assert.equal(call('GET', '/land').plots.find(plot => plot.id === id).mature, true);
    assert.deepEqual(call('POST', '/garden/harvest', { id }).results, [true]);
    assert.equal(call('GET', '/land').plots.find(plot => plot.id === id).species, null);
  }
  const before = call('GET', '/inventory');
  const cooking = call('POST', '/kitchen/cook');
  assert.equal(cooking.ok, true);
  assert.equal(cooking.rice, before.rice - cooking.riceCost);
  assert.equal(call('POST', '/kitchen/collect').ok, false);
  call = reopen();
  assert.equal(call('GET', '/kitchen').readyAt, cooking.readyAt);
  assert.equal(call('POST', '/kitchen/advance').state, 'ready');
  const readyStock = call('GET', '/inventory');
  assert.equal(readyStock.cookedRice, before.cookedRice);
  assert.equal(call('POST', '/kitchen/collect').ok, true);
  call = reopen();
  assert.equal(call('POST', '/kitchen/collect').ok, false);
  assert.deepEqual(call('GET', '/inventory'), {
    ...readyStock,
    rice: before.rice - cooking.riceCost,
    cookedRice: readyStock.cookedRice + 1,
  });
}

function checkTrialStorage(bundle) {
  const key = 'vac_p2_chapter2_fixture_v1';
  let stored = null;
  let writeError = false;
  const localStorage = {
    getItem: name => name === key ? stored : null,
    setItem(name, value) {
      assert.equal(name, key);
      if (writeError) throw new Error('Quota exceeded');
      stored = value;
    },
  };
  function open() {
    const window = { addEventListener() {} }; // Deliberately delay storage events.
    runInNewContext(bundle, { window, localStorage }, { timeout: 5000 });
    return id => JSON.parse(window.vacP2Request(id ? 'POST' : 'GET', id ? '/work/run' : '/work',
      JSON.stringify({ id, confirmed: true })));
  }
  const first = open();
  if (!first().payload.chapter2) {
    assert.equal(first('chapter:2').payload.ok, false);
    return;
  }
  for (const id of ['repair:HOUSE', 'path:EMP', 'water:P6_7', 'harvest:P5_7', 'chapter:1',
    'plant:P7_7:CROP_01', 'dredge', 'mud:P7_7', 'path:2:PRAG']) {
    assert.equal(first(id).payload.ok, true, id);
  }
  const before = stored;
  const stale = open();
  writeError = true;
  assert.equal(first('chapter:2').status, 409);
  assert.equal(stored, before);
  assert.deepEqual(first().payload.claimed, [1]);
  writeError = false;
  assert.equal(first('chapter:2').payload.ok, true);
  const paid = stored;
  assert.equal(stale('chapter:2').payload.ok, false);
  assert.equal(stored, paid);
  const damaged = JSON.parse(paid);
  damaged.save.story.claimed = [1];
  for (const invalid of ['{', JSON.stringify(damaged), JSON.stringify({ profile: 'wrong' })]) {
    stored = invalid;
    assert.equal(open()('chapter:2').status, 409);
    assert.equal(stored, invalid);
  }
  console.log('PASS Chapter 2: write failure, stale tab, duplicate claim and damaged saves');
}

async function main() {
  const [directory, option, manifest, ...extra] = process.argv.slice(2);
  assert(directory && (option === undefined || option === '--manifest' && manifest) && extra.length === 0,
    'Usage: node check-web-export.mjs EXPORT_DIR [--manifest SHA256SUMS]');
  const reference = await referenceHashes(manifest);
  const files = new Map(await readOverLoopback(directory));
  for (const [name, bytes] of files) {
    const digest = createHash('sha256').update(bytes).digest('hex');
    if (reference) assert.equal(digest, reference.get(name), 'SHA-256 mismatch: ' + name);
    console.log(digest + '  ' + name);
  }
  checkTrialStorage(files.get('p2-engine.js').toString('utf8'));
  checkKitchenBridge(files.get('p2-engine.js').toString('utf8'));
  console.log('PASS Web export ' + files.size + '/' + required.length + ' files; Kitchen/Inventory bridge (Node VM)');
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
