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
  assert.equal(call('POST', '/work/run', { id: 'repair:KITCHEN', confirmed: true }).ok, true);
  const { board } = call('POST', '/garden/advance');
  for (const { id } of board) {
    assert.deepEqual(call('POST', '/garden/harvest', { id }).results, [true]);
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
  checkKitchenBridge(files.get('p2-engine.js').toString('utf8'));
  console.log('PASS Web export ' + files.size + '/' + required.length + ' files; Kitchen/Inventory bridge (Node VM)');
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
