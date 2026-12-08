import assert from 'node:assert/strict';
import { test } from 'node:test';
import { AuthSession, canonicalId } from '../src/services/authSession.ts';

const user = { id: '9007199254740993', email: 'synthetic@example.invalid', display_name: 'Synthetic', role: 'CUSTOMER' };
const access = () => ({ access_token: 'synthetic-memory-token', expires_in: 900, user });
const response = (data, status = 200) => new Response(status === 204 ? null : JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json' } });

test('session login uses credentials and keeps token only in Authorization', async () => {
  const calls = [];
  const session = new AuthSession('http://127.0.0.1:8000', async (url, init) => {
    calls.push({ url, init });
    return response(url.endsWith('/login') ? access() : { ok: true });
  }, () => 'csrf_token=synthetic-csrf');
  await session.login('synthetic@example.invalid', 'synthetic test password');
  assert.equal(session.user.id, user.id);
  await session.request('/api/v2/tickets');
  assert.equal(calls[1].init.credentials, 'include');
  assert.equal(calls[1].init.headers.Authorization, 'Bearer synthetic-memory-token');
  assert(!calls.some(c => c.url.includes('synthetic-memory-token')));
});

test('concurrent refresh calls use one request and rotated CSRF header', async () => {
  let count = 0;
  const session = new AuthSession('http://localhost:8000', async (url, init) => {
    count++; assert.equal(init.headers['X-CSRF-Token'], 'test-csrf');
    await new Promise(resolve => setTimeout(resolve, 5)); return response(access());
  }, () => 'csrf_token=test-csrf');
  assert.deepEqual(await Promise.all([session.refresh(), session.refresh(), session.refresh()]), [true, true, true]);
  assert.equal(count, 1);
});

test('mutation401 is not retried and private session is cleared', async () => {
  let writes = 0; let refreshes = 0;
  const session = new AuthSession('http://localhost:8000', async (url, init) => {
    if (url.endsWith('/login')) return response(access());
    if (url.endsWith('/refresh')) { refreshes++; return response(access()); }
    writes++; return response({ message: 'Session expired.' }, 401);
  }, () => 'csrf_token=test-csrf');
  await session.login('synthetic@example.invalid', 'synthetic test password');
  await assert.rejects(session.request('/api/v2/tickets/1/classify', { method: 'POST', body: '{}' }), /Session expired/);
  assert.equal(writes, 1); assert.equal(refreshes, 0); assert.equal(session.user, null);
});

test('read401 refreshes once; logout clears session', async () => {
  let reads = 0; let refreshes = 0;
  const session = new AuthSession('http://localhost:8000', async (url) => {
    if (url.endsWith('/login')) return response(access());
    if (url.endsWith('/refresh')) { refreshes++; return response(access()); }
    if (url.endsWith('/logout')) return response(null, 204);
    return ++reads === 1 ? response({ message: 'Expired' }, 401) : response({ ok: true });
  }, () => 'csrf_token=test-csrf');
  await session.login('synthetic@example.invalid', 'synthetic test password');
  assert.deepEqual(await session.request('/api/v2/tickets'), { ok: true });
  assert.equal(reads, 2); assert.equal(refreshes, 1);
  await session.logout(); assert.equal(session.user, null);
});

test('logout or cross-tab clear prevents late refresh from restoring identity', async () => {
  let complete;
  const session = new AuthSession('http://localhost:8000', async () => new Promise(resolve => { complete = resolve; }), () => 'csrf_token=test');
  const pending = session.refresh(); session.clear(); complete(response(access()));
  assert.equal(await pending, false); assert.equal(session.user, null);
});

test('missing CSRF has no refresh request; identifier/role responses fail closed', async () => {
  const session = new AuthSession('http://localhost:8000', async () => { throw new Error('No network expected'); }, () => '');
  assert.equal(await session.refresh(), false);
  for (const value of [1, '0', '01', '9223372036854775808', '1e3', null]) assert.throws(() => canonicalId(value));
  assert.equal(canonicalId('9223372036854775807'), '9223372036854775807');
  assert.throws(() => new AuthSession('http://user:password@host.invalid', async () => response({}), () => ''));
  const invalid = new AuthSession('http://localhost:8000', async () => response({ ...access(), user: { ...user, role: 'OWNER' } }), () => '');
  await assert.rejects(invalid.login('synthetic@example.invalid', 'synthetic test password'), /Invalid session/);
});

for (const [method, status] of [['POST', 401], ['GET', 401], ['GET', 200]]) {
  test(`old ${method}/${status} response cannot clear, retry as, or leak into a new account`, async () => {
    let complete; let current = user; let refreshes = 0; let resourceCalls = 0;
    const session = new AuthSession('http://localhost:8000', async (url) => {
      if (url.endsWith('/login')) return response({ ...access(), user: current });
      if (url.endsWith('/logout')) return response(null, 204);
      if (url.endsWith('/refresh')) { refreshes++; return response({ ...access(), user: current }); }
      resourceCalls++; return new Promise(resolve => { complete = resolve; });
    }, () => 'csrf_token=synthetic-csrf');
    await session.login(user.email, 'synthetic test password');
    const pending = session.request('/api/v2/tickets', { method, ...(method === 'POST' ? { body: '{}' } : {}) });
    await session.logout(); current = { ...user, id: '2', email: 'second@synthetic.invalid' };
    await session.login(current.email, 'synthetic test password');
    complete(response(status === 200 ? { privatePreviousAccount: true } : { message: 'Old401' }, status));
    await assert.rejects(pending, /Session changed/);
    assert.equal(session.user.id, '2'); assert.equal(refreshes, 0); assert.equal(resourceCalls, 1);
  });
}
