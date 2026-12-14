import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { InputError, TodoStore, parseCreate, parsePatch } from './core.js';

export const store = new TodoStore();

function json(res: ServerResponse, status: number, data: unknown): void {
  res.writeHead(status, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
  res.end(JSON.stringify(data));
}

async function readJson(req: IncomingMessage): Promise<unknown> {
  const chunks: Buffer[] = [];
  let length = 0;
  for await (const chunk of req) {
    const b = Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk as Uint8Array);
    length += b.length;
    if (length > 16_384) throw new InputError('request body too large');
    chunks.push(b);
  }
  try { return JSON.parse(Buffer.concat(chunks).toString('utf8')) as unknown; }
  catch { throw new InputError('invalid JSON'); }
}

export function buildServer(db: TodoStore = store) {
  return createServer(async (req, res) => {
    try {
      const method = req.method ?? 'GET';
      const pathname = new URL(req.url ?? '/', 'http://localhost').pathname;
      if (method === 'GET' && pathname === '/health') {
        return json(res, 200, { status: 'ok' });
      }
      if (pathname === '/todos') {
        if (method === 'GET') return json(res, 200, db.list());
        if (method === 'POST') {
          const item = db.create(parseCreate(await readJson(req)));
          res.setHeader('location', '/todos/' + item.id);
          return json(res, 201, item);
        }
        return json(res, 405, { error: 'method not allowed' });
      }
      const match = /^\/todos\/([a-f\d-]{36})$/i.exec(pathname);
      if (match) {
        const id = match[1]!;
        if (method === 'GET') {
          const item = db.get(id);
          return item ? json(res, 200, item) : json(res, 404, { error: 'not found' });
        }
        if (method === 'PATCH') {
          const patch = parsePatch(await readJson(req));
          const item = db.update(id, patch);
          return item ? json(res, 200, item) : json(res, 404, { error: 'not found' });
        }
        if (method === 'DELETE') {
          return db.delete(id) ? json(res, 204, null) : json(res, 404, { error: 'not found' });
        }
        return json(res, 405, { error: 'method not allowed' });
      }
      return json(res, 404, { error: 'not found' });
    } catch (error) {
      if (error instanceof InputError) return json(res, 400, { error: error.message });
      console.error(error);
      return json(res, 500, { error: 'internal server error' });
    }
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const port = Number(process.env.PORT ?? '3000');
  buildServer().listen(port, '127.0.0.1', () => console.log(`http://127.0.0.1:${port}`));
}
