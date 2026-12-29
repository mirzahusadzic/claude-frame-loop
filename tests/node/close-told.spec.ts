// A close the person approved is told as their answer, with what became of each row, as the approval's own sentence
// says it. Nothing was planned by it, so neither that message nor the closing line says «approved».
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { approvedText } from '../../hooks/band/picker'
import { closingOf, rowsOf } from '../../hooks/band/view'
import type { Open } from '../../types'
import { opened, QUIET_FILE, run } from './fixtures'

const KEEP = 'Keep this row as it stands, closed by you?', ACCEPT = 'Accept this step as it stands, without a review?'
const task = (words: string, ask = KEEP) => ({ words, of: words, narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', ask,
  ledger: { id: 'UP1', layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] } })
const extra = (words: string, ask = KEEP) => ({ words, of: words, narrows: null, owner: 'work', step: null, predicts: 'fulfilled', ask, ledger: { step: 1, rests: [], parts: [] } })
const close = (...items: object[]) => ({ id: 'c1', kind: 'close', place: '', title: 'Close them', split: null, options: null, found: [], holds: [],
  reason: { words: 'They are kept by hand.', about: ['Notes keep their order.'] }, items })
const answered = (o: Open): Open => run(rowsOf(o).filter(r => r.status === 'Review').flatMap(r => [{ type: 'go' as const, stop: r.id }, { type: 'yes' as const }]),
  { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!
const submitted = (o: Open, said: string): string[] => run([{ type: 'written', id: o.id, said, closing: '' }],
  { open: { ...o, writing: true }, waiting: [], told: [], ever: true, closing: '' }).effects.flatMap(fx => (fx.kind === 'submit' ? [fx.text] : []))

test('a close goes to the agent as the answers it is, each row once and nothing beside them', () => {
  const o = answered(opened(close(task('Notes keep their order.'), extra('The list prints in colour.'), extra('Names are kept.', ACCEPT))))
  assert.equal(rowsOf(o).filter(r => r.status === 'Yes').length, 3) // each was asked, and is told by the sentence alone
  const said = ['I answered in the picker:', '  1  Notes keep their order. · closed', '  2  Extra: The list prints in colour. · closed',
    '  3  Names are kept. · accepted without a review'].join('\n')
  assert.deepEqual(submitted(o, said), [said])
  assert.equal(approvedText(o, said), said)
})

test('its rows stand in one column past the widest number, as the rows of an approval do', () => {
  const o = answered(opened(close(...Array.from({ length: 10 }, (_, n) => task(`Note ${n + 1} keeps its date.`)))))
  const said = ['I answered in the picker:', ...Array.from({ length: 10 }, (_, n) => `  ${n + 1}  Note ${n + 1} keeps its date. · closed`)].join('\n')
  const [sent] = submitted(o, said)
  assert.deepEqual(sent!.split('\n').slice(1, 11).map(line => line.indexOf('Note')), Array.from({ length: 10 }, () => 6))
})

test('the line above the prompt says closed after a close, and approved after a plan', () => {
  const closing = (raw: Parameters<typeof opened>[0]) => closingOf(opened(raw), 'notes', '2 tasks')
  assert.equal(closing(close(task('Notes keep their order.'))), `${LABELS.name} · closed 2 tasks ${LABELS.in} notes`)
  assert.equal(closing(QUIET_FILE), `${LABELS.name} · approved 2 tasks ${LABELS.in} notes`)
})
