import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { createFarmSession } from './farm-session';

const chapter2Fixture = process.env.VAC_P2_WORK_FIXTURE === 'chapter2';
const file = chapter2Fixture ? process.env.VAC_P2_CHAPTER2_SAVE : undefined;
const options = {
  chapter2Fixture,
  workFixture: process.env.VAC_P2_WORK_FIXTURE === 'estate',
  fullStamina: process.env.VAC_P2_EAT_FIXTURE === 'full',
};

// One local dispatcher owns this optional file. Never accept a filename or a save from HTTP.
const readDisk = () => file && existsSync(file) ? readFileSync(file, 'utf8') : null;
let disk = readDisk();
function restore() {
  const persisted = disk === null ? undefined : JSON.parse(disk);
  if (disk !== null && persisted?.profile !== 'chapter2') throw new Error('Sai hồ sơ Chương 2');
  const session = createFarmSession({ ...options, persisted });
  if (session.invalidSave) throw new Error('Bản lưu Chương 2 không hợp lệ, dừng ghi');
  return session;
}
let farm = restore();

function dispatch(method: string, path: string, body: string) {
  const result = farm.dispatch(method, path, body);
  if (file && method === 'POST' && result.status === 200) {
    try {
      const next = farm.serialize();
      if (readDisk() !== disk) throw new Error('Bản lưu đã thay đổi');
      if (next !== disk) {
        const temporary = file + '.' + process.pid + '.tmp';
        writeFileSync(temporary, next, { flag: 'wx', mode: 0o600 });
        renameSync(temporary, file);
        disk = next;
      }
    } catch {
      farm = restore();
      return { status: 409, payload: { ok: false, message: 'Không ghi được bản lưu Chương 2' } };
    }
  }
  return result;
}

const port = Number(process.env.VAC_P2_EGGS_PORT || 8800);
createServer(async (request, response) => {
  let body = '';
  if (request.method === 'POST') {
    for await (const chunk of request) {
      body += String(chunk);
      if (body.length > 512) break;
    }
  }
  const { status, payload } = body.length > 512
    ? { status: 400, payload: { message: 'Thao tác không hợp lệ.' } }
    : dispatch(request.method ?? '', request.url ?? '', body);
  response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(payload));
}).listen(port, '127.0.0.1', () => console.log(`Nông trại P2 · http://127.0.0.1:${port}`));
