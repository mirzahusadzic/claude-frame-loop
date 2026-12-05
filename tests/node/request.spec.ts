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

test('a message larger than the request bound is left out whole', () => {
  const one = '漢'.repeat(1400)
  const got = requestOf(folded(one))
  assert.equal(got, leftOut(1))
  assert.ok(bytes(got) <= REQUEST_BYTES)
})

test('the left-out marker counts toward the request byte bound', () => {
  const got = requestOf(`${'older '.repeat(10)}\n${'x'.repeat(REQUEST_BYTES - 16)}`)
  assert.equal(got, leftOut(2))
  assert.ok(bytes(got) <= REQUEST_BYTES)
})
