import { createServer } from 'node:http';
import { createFarmSession } from './farm-session';

const farm = createFarmSession({
  chapter2Fixture: process.env.VAC_P2_WORK_FIXTURE === 'chapter2',
  workFixture: process.env.VAC_P2_WORK_FIXTURE === 'estate',
  fullStamina: process.env.VAC_P2_EAT_FIXTURE === 'full',
});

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
    : farm.dispatch(request.method ?? '', request.url ?? '', body);
  response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(payload));
}).listen(port, '127.0.0.1', () => console.log(`Nông trại P2 · http://127.0.0.1:${port}`));
