import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { buildServer } from '../dist/server.js';
import { TodoStore } from '../dist/core.js';

const server = buildServer(new TodoStore());
let url;
before(async () => {
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  url = 'http://127.0.0.1:' + server.address().port;
});
after(() => new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve())));

const request = (path, method = 'GET', body) => fetch(url + path, {
  method,
  ...(body === undefined ? {} : { headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) })
});

test('health and CRUD lifecycle', async () => {
  const health = await request('/health');
  assert.equal(health.status, 200);
  const created = await request('/todos', 'POST', { title: ' CCNA ', priority: 'high' });
  assert.equal(created.status, 201);
  const item = await created.json();
  assert.equal(item.title, 'CCNA');
  assert.equal(item.done, false);
  const list = await (await request('/todos')).json();
  assert.equal(list.length, 1);
  const patched = await request('/todos/' + item.id, 'PATCH', { done: true });
  assert.equal(patched.status, 200);
  assert.equal((await patched.json()).done, true);
  assert.equal((await request('/todos/' + item.id, 'DELETE')).status, 204);
  assert.equal((await request('/todos/' + item.id)).status, 404);
});

test('invalid payload returns 400 and server stays alive', async () => {
  for (const data of [{ title: '' }, { title: 'x', priority: 'urgent' }, []]) {
    assert.equal((await request('/todos', 'POST', data)).status, 400);
  }
  assert.equal((await request('/health')).status, 200);
});

test('sort by priority without mutating external results', async () => {
  await request('/todos', 'POST', { title: 'low', priority: 'low' });
  await request('/todos', 'POST', { title: 'high', priority: 'high' });
  const data = await (await request('/todos')).json();
  assert.deepEqual(data.map(item => item.priority), ['high', 'low']);
});
