import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { build } from 'vite';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

const require = createRequire(import.meta.url);
async function compile(entry, extra = {}) {
  const result = await build({ configFile: false, envDir: false, logLevel: 'silent', ...extra, build: {
    write: false, ssr: entry, rolldownOptions: { external: ['react', 'react/jsx-runtime'], output: { format: 'cjs' } },
  } });
  const code = (Array.isArray(result) ? result[0] : result).output.find(item => item.type === 'chunk').code;
  const module = { exports: {} };
  new Function('require', 'module', 'exports', code)(require, module, module.exports);
  return module.exports;
}
const { AccountRow } = await compile(fileURLToPath(new URL('../src/components/accounts/AccountRow.tsx', import.meta.url)));
const account = { id: '9007199254740993', display_name: '<script>alert(1)</script>', email: '<img src=x>', role: 'STAFF', is_active: true, version: 1 };
test('account JSX escapes names/email and exposes labeled controls without credentials', () => {
  const html = renderToStaticMarkup(React.createElement(AccountRow, { user: account, busy: false, onSave() {} }));
  assert(html.includes('&lt;script&gt;') && html.includes('&lt;img'));
  assert(!html.includes('<script>') && !html.includes('<img') && !html.includes('password'));
  assert(html.includes('<label>') && html.includes('type="checkbox"') && html.includes('Save changes'));
  assert(html.includes('disabled=""')); // An unchanged row cannot be saved.
});
test('busy account row disables role, active and save controls', () => {
  const html = renderToStaticMarkup(React.createElement(AccountRow, { user: account, busy: true, onSave() {} }));
  assert.equal((html.match(/disabled=""/g) || []).length, 3);
});

const accountsPath = fileURLToPath(new URL('../src/services/accounts.ts', import.meta.url)).replaceAll('\\', '/');
const { accounts, session } = await compile(accountsPath, {
  define: { 'import.meta.env': '{}' },
  plugins: [{ name: 'test-entry', transform(code, id) {
    if (id.replaceAll('\\', '/') === accountsPath) return code + '\nexport { session };';
  } }],
});
const originalFetch = globalThis.fetch;
const user = { ...account, id: '4', display_name: 'Synthetic Admin', email: 'admin@synthetic.invalid', role: 'ADMIN' };
async function withTransport(handler, work) {
  const calls = [];
  globalThis.fetch = async (url, init) => {
    calls.push({ url, init });
    if (url.endsWith('/auth/login')) return Response.json({ access_token: 'synthetic-access', expires_in: 900, user });
    return handler(url, init);
  };
  try { await session.login(user.email, 'synthetic-only-password'); await work(calls); }
  finally { session.clear(); globalThis.fetch = originalFetch; }
}
test('account update preserves canonical signed64 ID and expected version; no mutation retry', async () => {
  await withTransport((url, init) => {
    assert(url.endsWith('/admin/users/9007199254740993'));
    assert.deepEqual(JSON.parse(init.body), { role: 'CUSTOMER', is_active: false, expected_version: 1 });
    return Response.json({ ...account, role: 'CUSTOMER', is_active: false, version: 2 });
  }, async calls => {
    await accounts.update(account, 'CUSTOMER', false);
    assert.equal(calls.filter(call => call.init.method === 'PATCH').length, 1);
    assert.equal(session.user.id, '4');
  });
});
test('self permission change clears local session and prevents silent restore', async () => {
  await withTransport(() => Response.json({ ...user, role: 'CUSTOMER', version: 2 }), async () => {
    await accounts.update(user, 'CUSTOMER', true);
    assert.equal(session.user, null);
    assert.equal(await session.refresh(), false);
    assert(session.notice.includes('Sign in again'));
  });
});
test('no-op self update preserves session', async () => {
  await withTransport(() => Response.json(user), async () => {
    await accounts.update(user, 'ADMIN', true);
    assert.equal(session.user.id, user.id);
  });
});
test('stale account mutation remains a single send and retains safe error', async () => {
  await withTransport(() => Response.json({ message: 'Account changed. Reload before saving.' }, { status: 409 }), async calls => {
    await assert.rejects(accounts.update(account, 'CUSTOMER', false), /Reload/);
    assert.equal(calls.filter(call => call.init.method === 'PATCH').length, 1);
  });
});
test('invalid version fails before dispatch', async () => {
  await withTransport(() => { throw new Error('Unexpected dispatch'); }, async calls => {
    await assert.rejects(accounts.update({ ...account, version: 9007199254740992 }, 'CUSTOMER', false), /Invalid account/);
    assert.equal(calls.length, 1);
  });
});
test('creating STAFF sends explicit password once and returns account data', async () => {
  await withTransport((url, init) => {
    const body = JSON.parse(init.body);
    assert.equal(body.password, 'synthetic-only-password');
    assert.equal(body.role, undefined);
    return Response.json(account, { status: 201 });
  }, async calls => {
    assert.equal((await accounts.create('staff@synthetic.invalid', 'Staff', 'synthetic-only-password')).role, 'STAFF');
    assert.equal(calls.filter(call => call.url.endsWith('/admin/users')).length, 1);
  });
});
