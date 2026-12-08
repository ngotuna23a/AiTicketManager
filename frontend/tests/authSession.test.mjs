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

const secondUser = { ...user, id: '2', email: 'second@synthetic.invalid' };
const accessFor = identity => ({ ...access(), user: identity, access_token: identity.id === '2' ? 'synthetic-second-token' : 'synthetic-first-token' });

test('R3 refresh cannot switch an existing identity and requires explicit login afterward', async () => {
  let refreshes = 0;
  const session = new AuthSession('http://localhost:8000', async url => {
    if (url.endsWith('/login')) return response(accessFor(user));
    refreshes++; return response(accessFor(secondUser));
  }, () => 'csrf_token=shared-cookie-B');
  await session.login(user.email, 'synthetic test password');
  assert.equal(await session.refresh(), false);
  assert.equal(session.user, null); assert.match(session.notice, /Account changed/);
  assert.equal(await session.refresh(), false);
  await assert.rejects(session.request('/api/v2/tickets'), /Sign in/);
  assert.equal(refreshes, 1);
});

for (const [method, expired] of [['GET', true], ['POST', true], ['GET', false]]) {
  test(`R3 ${method} ${expired ? 'expiry' : '401 retry'} never continues under shared-cookie account B`, async () => {
    let now = 0; const resources = [];
    const session = new AuthSession('http://localhost:8000', async (url, init) => {
      if (url.endsWith('/login')) return response(accessFor(user));
      if (url.endsWith('/refresh')) return response(accessFor(secondUser));
      resources.push(init.headers.Authorization); return response({ message: 'Expired' }, 401);
    }, () => 'csrf_token=shared-cookie-B', () => now);
    await session.login(user.email, 'synthetic test password');
    if (expired) now = 900000;
    await assert.rejects(session.request('/api/v2/tickets', { method }), /Sign in|Session changed/);
    assert.deepEqual(resources, expired ? [] : ['Bearer synthetic-first-token']);
    assert.equal(session.user, null);
  });
}

test('R3 fresh-page restoration and same-account renewal remain legitimate', async () => {
  let calls = 0;
  const session = new AuthSession('http://localhost:8000', async () => { calls++; return response(accessFor(user)); }, () => 'csrf_token=existing-cookie');
  assert.equal(await session.refresh(), true); assert.equal(session.user.id, user.id);
  assert.equal(await session.refresh(), true); assert.equal(session.user.id, user.id);
  assert.equal(calls, 2);
});

test('R3 cross-tab clear cannot bootstrap from delayed shared cookies; explicit login can recover', async () => {
  let refreshes = 0;
  const session = new AuthSession('http://localhost:8000', async url => {
    if (url.endsWith('/login')) return response(accessFor(secondUser));
    refreshes++; return response(accessFor(secondUser));
  }, () => 'csrf_token=shared-cookie-B');
  session.clear('Authentication changed in another tab.');
  assert.equal(await session.refresh(), false); assert.equal(refreshes, 0);
  await session.login(secondUser.email, 'synthetic test password');
  assert.equal(await session.refresh(), true); assert.equal(session.user.id, '2');
});

test('R3 old refresh does not join or overwrite a new explicit login and late cookie identity fails closed', async () => {
  let finishOld; let current = user; let refreshes = 0;
  const session = new AuthSession('http://localhost:8000', async url => {
    if (url.endsWith('/login')) return response(accessFor(current));
    if (++refreshes === 1) return new Promise(resolve => { finishOld = resolve; });
    return response(accessFor(current));
  }, () => 'csrf_token=synthetic');
  await session.login(user.email, 'synthetic test password');
  const old = session.refresh(); current = secondUser;
  await session.login(secondUser.email, 'synthetic test password');
  assert.equal(await session.refresh(), true);
  finishOld(response(accessFor(user))); assert.equal(await old, false);
  assert.equal(session.user.id, '2');
  current = user; // Simulate an old HTTP response overwriting shared cookies after login B.
  assert.equal(await session.refresh(), false); assert.equal(session.user, null);
  assert.equal(await session.refresh(), false); assert.equal(refreshes, 3);
});

test('R3 delayed logout response cannot clear a new explicit login', async () => {
  let finishLogout; let current = user;
  const session = new AuthSession('http://localhost:8000', async url => {
    if (url.endsWith('/logout')) return new Promise(resolve => { finishLogout = resolve; });
    return response(accessFor(current));
  }, () => 'csrf_token=synthetic');
  await session.login(user.email, 'synthetic test password');
  const old = session.logout(); assert.equal(session.user, null);
  current = secondUser; await session.login(secondUser.email, 'synthetic test password');
  finishLogout(response(null, 204)); await assert.rejects(old, /Session changed/);
  assert.equal(session.user.id, '2');
});

test('R3 delayed login response cannot replace a newer login or authorize via stale cookies', async () => {
  let finishOld; let logins = 0;
  const session = new AuthSession('http://localhost:8000', async url => {
    if (url.endsWith('/login') && ++logins === 1) return new Promise(resolve => { finishOld = resolve; });
    return response(accessFor(url.endsWith('/login') ? secondUser : user));
  }, () => 'csrf_token=synthetic');
  const old = session.login(user.email, 'synthetic test password');
  await session.login(secondUser.email, 'synthetic test password');
  finishOld(response(accessFor(user))); await assert.rejects(old, /Session changed/);
  assert.equal(session.user.id, '2');
  assert.equal(await session.refresh(), false); assert.equal(session.user, null);
});

test('R3 failed logout clears private memory and cannot silently restore cookies', async () => {
  let refreshes = 0;
  const session = new AuthSession('http://localhost:8000', async url => {
    if (url.endsWith('/login')) return response(accessFor(user));
    if (url.endsWith('/logout')) throw new Error('synthetic network failure');
    refreshes++; return response(accessFor(secondUser));
  }, () => 'csrf_token=synthetic');
  await session.login(user.email, 'synthetic test password');
  await assert.rejects(session.logout(), /Cannot reach/);
  assert.equal(session.user, null); assert.equal(await session.refresh(), false); assert.equal(refreshes, 0);
});

test('R3 reload pin rejects shared-cookie identity after a missed cross-tab broadcast', async () => {
  const reloaded = new AuthSession('http://localhost:8000', async () => response(accessFor(secondUser)), () => 'csrf_token=cookie-B');
  assert.equal(await reloaded.restore(user.id), false);
  assert.equal(reloaded.user, null); assert.match(reloaded.notice, /Account changed/);
  assert.equal(await reloaded.restore(null), false);
});

test('R3 same-account reload pin and truly new-tab restoration both remain valid', async () => {
  const reloaded = new AuthSession('http://localhost:8000', async () => response(accessFor(user)), () => 'csrf_token=cookie-A');
  assert.equal(await reloaded.restore(user.id), true); assert.equal(reloaded.user.id, user.id);
  const newTab = new AuthSession('http://localhost:8000', async () => response(accessFor(secondUser)), () => 'csrf_token=cookie-B');
  assert.equal(await newTab.restore(), true); assert.equal(newTab.user.id, '2');
});

test('R3 invalid reload pins fail closed before fetch and cannot override active identity', async () => {
  let calls = 0;
  const session = new AuthSession('http://localhost:8000', async () => { calls++; return response(accessFor(user)); }, () => 'csrf_token=synthetic');
  assert.equal(await session.restore('01'), false); assert.equal(calls, 0);
  await session.login(user.email, 'synthetic test password');
  assert.equal(await session.restore(secondUser.id), true); assert.equal(session.user.id, user.id);
});

test('R3 reload pin attaches even when cold refresh is already pending', async () => {
  let finish;
  const session = new AuthSession('http://localhost:8000', async () => new Promise(resolve => { finish = resolve; }), () => 'csrf_token=cookie-B');
  const cold = session.refresh(); const pinned = session.restore(user.id);
  finish(response(accessFor(secondUser)));
  assert.equal(await cold, false); assert.equal(await pinned, false); assert.equal(session.user, null);
});

test('R3 pending cold restoration cannot be unpinned or rebound', async () => {
  let finish;
  const session = new AuthSession('http://localhost:8000', async () => new Promise(resolve => { finish = resolve; }), () => 'csrf_token=synthetic');
  const cold = session.refresh(); const pinned = session.restore(user.id); const plain = session.restore();
  assert.equal(await session.restore(secondUser.id), false);
  finish(response(accessFor(secondUser)));
  assert.deepEqual(await Promise.all([cold,pinned,plain]), [false,false,false]); assert.equal(session.user, null);
});
