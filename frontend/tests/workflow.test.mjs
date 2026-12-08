import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { build } from 'vite';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { workflowPolicy } from '../src/services/workflowPolicy.ts';

const ticket = { owner_id: '9007199254740993', assignee_id: null, status: 'OPEN' };
test('customer replies only on own unresolved ticket, never manages assignment', () => {
  assert.deepEqual(workflowPolicy('CUSTOMER', ticket.owner_id, ticket), { manage: false, assign: false, claim: false, reply: true });
  assert.equal(workflowPolicy('CUSTOMER', '2', ticket).reply, false);
  assert.equal(workflowPolicy('CUSTOMER', ticket.owner_id, { ...ticket, status: 'RESOLVED' }).reply, false);
});
test('unassigned staff can claim but cannot process, classify or reply', () => {
  assert.deepEqual(workflowPolicy('STAFF', '3', ticket), { manage: false, assign: false, claim: true, reply: false });
});
test('assigned staff match canonical string identity without Number rounding', () => {
  const assigned = { ...ticket, assignee_id: '9007199254740993' };
  assert.equal(workflowPolicy('STAFF', '9007199254740992', assigned).manage, false);
  assert.equal(workflowPolicy('STAFF', assigned.assignee_id, assigned).manage, true);
  assert.equal(workflowPolicy('STAFF', assigned.assignee_id, { ...assigned, status: 'RESOLVED' }).reply, false);
});
test('admin may assign/manage all; resolved conversation still cannot send', () => {
  assert.deepEqual(workflowPolicy('ADMIN', '4', ticket), { manage: true, assign: true, claim: false, reply: true });
  assert.equal(workflowPolicy('ADMIN', '4', { ...ticket, status: 'RESOLVED' }).reply, false);
});
test('missing/unknown identity or ticket fails UI policy closed', () => {
  assert.equal(workflowPolicy('STAFF', undefined, { ...ticket, assignee_id: '3' }).manage, false);
  assert.equal(workflowPolicy('OWNER', '1', ticket).reply, false);
  assert.equal(workflowPolicy('ADMIN', '1', null).manage, false);
});
const require = createRequire(import.meta.url);
// Compile the actual JSX with the already-pinned Vite toolchain; no env files,
// browser, new dependency or on-disk build output is needed for this render test.
const bundled = await build({ configFile: false, envDir: false, logLevel: 'silent', build: {
  write: false, ssr: fileURLToPath(new URL('../src/components/tickets/ConversationMessages.tsx', import.meta.url)),
  rolldownOptions: { external: ['react', 'react/jsx-runtime'], output: { format: 'cjs' } },
} });
const compiled = (Array.isArray(bundled) ? bundled[0] : bundled).output.find(item => item.type === 'chunk').code;
const module = { exports: {} };
new Function('require', 'module', 'exports', compiled)(require, module, module.exports);
const { ConversationMessages } = module.exports;
test('actual conversation JSX renders message and sender as escaped text, not HTML', () => {
  const html = renderToStaticMarkup(React.createElement(ConversationMessages, { items: [{
    id: '1', ticket_id: '2', sender: { id: '3', display_name: '<img src=x onerror=alert(1)>' },
    body: '<script>alert(1)</script>\n& plain text', created_at: '2026-12-08T10:00:00Z',
  }] }));
  assert(!html.includes('<script>') && !html.includes('<img'));
  assert(html.includes('&lt;script&gt;') && html.includes('&lt;img') && html.includes('&amp; plain text'));
  assert(html.includes('dateTime="2026-12-08T10:00:00Z"'));
});
test('empty conversation renderer has accessible list and no invented messages', () => {
  const html = renderToStaticMarkup(React.createElement(ConversationMessages, { items: [] }));
  assert(html.includes('aria-label="Ticket conversation"') && !html.includes('<li'));
});
