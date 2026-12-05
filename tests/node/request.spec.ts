import assert from 'node:assert/strict'
import { test } from 'node:test'

import { folded, requestOf, REQUEST_BYTES } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'

const bytes = (text: string) => new TextEncoder().encode(text).length
const leftOut = (n: number) => `(${n} ${n === 1 ? LABELS.earlierLeftOut[0] : LABELS.earlierLeftOut[1]})`

test('a many-message request keeps a whole newest suffix inside its byte bound', () => {
  const lines = Array.from({ length: 30 }, (_, n) => `${n}:${'x'.repeat(310)}`)
  const got = requestOf(lines.join('\n'))
  assert.ok(bytes(got) <= REQUEST_BYTES)
  const [head, ...kept] = got.split('\n')
  assert.equal(head, leftOut(lines.length - kept.length))
  assert.deepEqual(kept, lines.slice(-kept.length))
  const older = lines[lines.length - kept.length - 1]
  assert.ok(bytes([leftOut(lines.length - kept.length - 1), older, ...kept].join('\n')) > REQUEST_BYTES)
})

test('a newest message larger than the request bound is kept whole, the person\'s own words never cut', () => {
  const one = '漢'.repeat(1400)
  assert.equal(requestOf(folded(one)), one) // their one message: a request, never the marker alone
  const after = requestOf(`older words\n${one}`)
  assert.equal(after, `${leftOut(1)}\n${one}`) // the earlier one left out and said, the newest whole
})

test('the left-out marker counts toward the request byte bound', () => {
  const a = 'a'.repeat(2000)
  const b = 'b'.repeat(2080)
  const got = requestOf(`${"o".repeat(20)}\n${a}\n${b}`) // the newest two fit alone, but not with the marker for the oldest
  assert.equal(got, `${leftOut(2)}\n${b}`)
  assert.ok(bytes(got) <= REQUEST_BYTES)
})
