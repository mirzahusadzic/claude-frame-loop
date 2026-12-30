import assert from 'node:assert/strict'
import { test } from 'node:test'

import { folded, okPressed, okWritten, requestOf, REQUEST_BYTES, REQUEST_LINES, sentMore } from '../../hooks/band/frameloop'
import { LABELS, many } from '../../hooks/band/labels'

const bytes = (text: string) => new TextEncoder().encode(text).length
const leftOut = (n: number) => `(${many(n, LABELS.earlierLeftOut)})`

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

const said = (...texts: string[]) => texts.reduce((held, text) => sentMore(held, text, ''), undefined as ReturnType<typeof sentMore> | undefined)!

test('what they sent since an approval keeps its newest within the bounds of a request, and counts them all', () => {
  const many_ = said(...Array.from({ length: REQUEST_LINES + 5 }, (_, n) => `line ${n + 1}`))
  assert.deepEqual([many_.n, many_.sent.length, many_.sent[0]!.n, many_.sent.at(-1)!.said], [REQUEST_LINES + 5, REQUEST_LINES, 6, `line ${REQUEST_LINES + 5}`])
  const long = said('a'.repeat(3000), 'b'.repeat(3000))
  assert.deepEqual([long.n, long.sent.map(each => each.n)], [2, [2]])
  assert.deepEqual(said('c'.repeat(REQUEST_BYTES + 1)).sent.length, 1) // the newest whole, however long
  assert.equal(said('one\n two ').sent[0]!.said, 'one two') // folded as the request is, which the prompt's record is held to
})

test('an approval counts what was sent up to the press of its OK, and moves no other plan', () => {
  const first = okWritten(okPressed(said('one'), 'p1'), 'p1', 'A')
  assert.deepEqual([first.approved, first.ok], [{ A: 1 }, undefined])
  const waits = sentMore(okPressed(sentMore(first, 'two', ''), 'p2'), 'three', '') // sent while that OK waits
  assert.deepEqual(okWritten(waits, 'p2', 'B').approved, { A: 1, B: 2 })
  assert.deepEqual(okWritten(waits, 'p3', 'B').approved, { A: 1, B: 3 }) // an OK nobody noted the press of
  assert.deepEqual(okWritten(undefined, 'p1', 'A'), { n: 0, sent: [], approved: { A: 0 } })
})
