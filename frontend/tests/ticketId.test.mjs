import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ticketId, parseTicketJSON } from '../src/services/ticketId.ts';

test('baseline Number conversion rounds a valid backend ID', () => {
  assert.equal(String(Number('9007199254740993')), '9007199254740992');
});
test('preserves signed-64 numeric IDs, array IDs and adjacent records', () => {
  const data = parseTicketJSON('[{"id":9007199254740992},{"id":9007199254740993},{"id":9223372036854775807}]');
  assert.deepEqual(data.map(t => t.id), ['9007199254740992', '9007199254740993', '9223372036854775807']);
});
test('validates routes without Number coercion', () => {
  assert.equal(ticketId('0001'), '1');
  assert.equal(ticketId('9223372036854775807'), '9223372036854775807');
  for (const value of ['0', '-1', '1.1', '1e3', '9223372036854775808', 'abc', '1/other']) assert.throws(() => ticketId(value));
});
test('rejects invalid wire IDs and does not alter text containing fake IDs', () => {
  for (const id of ['0', '-1', '1.2', '1e3', '9223372036854775808', '"123"', 'null']) assert.throws(() => parseTicketJSON(`{"id":${id}}`));
  assert.equal(parseTicketJSON('{"id":1,"title":"id:9007199254740993"}').title, 'id:9007199254740993');
});
test('older JSON parsers accept safe IDs and fail closed for unsafe IDs', () => {
  const native = JSON.parse;
  try {
    JSON.parse = (text, reviver) => native(text, (key, value) => reviver(key, value));
    assert.equal(parseTicketJSON('{"id":1}').id, '1');
    assert.throws(() => parseTicketJSON('{"id":9007199254740993}'), /browser/);
  } finally { JSON.parse = native; }
});
