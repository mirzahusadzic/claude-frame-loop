// The one question the picker asks for every row a plan leaves out: what it shows, what a yes and a no tell, and what
// an answer is kept by.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { LABELS } from '../../hooks/band/labels'
import { answersTold, declineText, step } from '../../hooks/band/picker'
import { answerKey, carried, isOffered, paneScreen, plain, rowsOf } from '../../hooks/band/view'
import type { Open } from '../../types'
import { opened, run } from './fixtures'

const at = (o: Open, ...events: Parameters<typeof step>[1][]) =>
  run(events, { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!

const labels = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })
const task = (words: string, id: string) => ({ words, owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: labels(id) })
const PLAN = {
  id: 'p7', kind: 'piece', place: '', title: 'shop', found: [], ledger: { items: [] }, holds: [],
  items: [
    task('Notes are listed in the order they came.', 'UP1'),
    { words: 'The list keeps notes in order.', owner: 'work', narrows: null, step: { maker: 'ledger', lines: [] }, predicts: 'fulfilled',
      ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [] } },
  ],
}
const SEVEN = ['one', 'two', 'three', 'four', 'five', 'six', 'seven'].map(n => `Note ${n} keeps its date.`)
const drawn = (o: Open) => plain(paneScreen(o, 81, 30, 'shop', '', false, true))
const leaving = (rows: string[], over: Partial<Open> = {}): Open => ({ ...opened(PLAN), leaves: rows, group: 'decide', cursor: 'l0', ...over })

test('every row a plan leaves out is asked in one question, the first four under it and all of them under d', () => {
  const o = leaving(SEVEN)
  assert.deepEqual(rowsOf(o).filter(r => r.status === 'Review').map(r => r.text), ['Left out: 7 rows you approved. OK?'])
  const said = drawn(o)
  for (const each of SEVEN.slice(0, 4)) assert.ok(said.some(line => line.includes(each)), each)
  for (const each of SEVEN.slice(4)) assert.ok(!said.some(line => line.includes(each)), each)
  assert.ok(said.some(line => line.includes('+3')), said.join('\n')) // how many more, so none is out of view unsaid
  const whole = drawn({ ...o, details: 'l0' })
  for (const each of SEVEN) assert.equal(whole.filter(line => line.includes(each)).length, 1, each) // each once
})

test('one row left out is asked in its own words, and four or fewer stand under their question whole', () => {
  assert.deepEqual(rowsOf(leaving(SEVEN.slice(0, 1))).filter(r => r.leave).map(r => [r.text, r.notes, r.details]), [[`Left out: ${SEVEN[0]} OK?`, [], []]])
  const [four] = rowsOf(leaving(SEVEN.slice(0, 4))).filter(r => r.leave)
  assert.deepEqual([four!.text, four!.notes, four!.details], ['Left out: 4 rows you approved. OK?', SEVEN.slice(0, 4), []])
})

test('one yes answers for every row left out, and the session is told each of them', () => {
  const o = leaving(SEVEN)
  assert.equal(isOffered(o), false)
  const yes = at(o, { type: 'go', stop: 'l0' }, { type: 'yes' })
  assert.equal(isOffered(yes), true)
  assert.deepEqual(answersTold(yes), [LABELS.answeredYes, ...SEVEN.map(each => `      ${LABELS.leftOut}${each}`)])
  const no = at(o, { type: 'go', stop: 'l0' }, { type: 'no' })
  assert.equal(declineText(no), [LABELS.noTo, ...SEVEN.map(each => `«${LABELS.leftOut}${each}»`)].join('\n'))
})

test('a yes to the rows left out is kept only where the same rows are left out again', () => {
  const kept = rowsOf(leaving(SEVEN)).filter(r => r.leave).map(answerKey)
  assert.deepEqual(carried(leaving(SEVEN, { kept })), ['l0'])
  assert.deepEqual(carried(leaving([...SEVEN.slice(0, 6), 'Another row goes.'], { kept })), []) // as many, the first the same
})
