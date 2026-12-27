// A risk no task needs, as «this Mac cannot show it on Linux»: the picker asks about it once, under the risks alone, and
// never as work beside the request.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { answersTold } from '../../hooks/band/picker'
import { groupRows, rowsOf } from '../../hooks/band/view'
import { opened, run } from './fixtures'

const labels = (id: string, role: string, provenance: string) => ({ id, layer: 'uncertainty', role, provenance, status: 'unknown', rests: [] })
const RISK = 'The export may fail to build on Linux.'
const risk = (id: string, words = RISK) => ({ ...labels(id, 'unknown', 'unverified'), words, check: null, ask: 'risk' })
const step = (words: string, rests: string[], parts: object[] = []) => ({ words, owner: 'work', narrows: null, step: null, predicts: 'fulfilled',
  ...(rests.length ? {} : { ask: 'extra' }), ledger: { step: 1, rests: rests.map(id => ({ kind: 'item', id })), parts } })
const TASK = { words: 'A scene is saved as a file.', owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: labels('T1', 'commitment', 'declared') }
const plan = (steps: object[], holds: object[] = []) => ({ id: 'p9', kind: 'piece', place: '', title: 'export', found: [], holds, ledger: { asked: 'save the scene', items: [] }, items: [TASK, step('The scene is written.', ['T1']), ...steps] })
const asked = (raw: ReturnType<typeof plan>) => rowsOf(opened(raw)).filter(r => r.id !== 'c0' && /^c/.test(r.id)).map(r => r.text)

test('a risk no task needs is one row, with the number of its own and no «Extra:»', () => {
  assert.deepEqual(asked(plan([step(RISK, [], [risk('R1')])])), [`2  ${RISK} OK?`])
})

test('it stands under the risks, and Work holds no row for it', () => {
  const o = opened(plan([step(RISK, [], [risk('R1')])]))
  assert.equal(rowsOf(o).find(r => r.text.includes(RISK))!.risk, true)
  assert.ok(!groupRows(o, 'work').some(r => r.text.includes(RISK)))
})

test('two risks of one step are told apart by a letter each', () => {
  assert.deepEqual(asked(plan([step('What this Mac cannot show.', [], [risk('R1'), risk('R2', 'Windows may refuse the name.')])])),
    [`   2a  ${RISK} OK?`, '   2b  Windows may refuse the name. OK?'])
})

test('a step with work or a command beside the risk is still asked as extra', () => {
  const work = { ...labels('W1', 'implementation', 'proposed'), words: 'A page tells of it.', check: { how: 'seen', words: 'A page tells of it.' } }
  const both = asked(plan([step('Linux is told of.', [], [work, risk('R1')])]))
  assert.equal(both[0], `2  ${LABELS.extra}Linux is told of. ${LABELS.keepIt}`)
  const ran = asked(plan([step('Linux is told of.', [], [risk('R1')])], [{ words: 'It builds.', command: 'true', piece: 'Linux is told of.', ledger: labels('C1', 'implementation', 'proposed') }]))
  assert.equal(ran[0], `2  ${LABELS.extra}Linux is told of. ${LABELS.keepIt}`)
})

test('an extra keeps the number it is told by once approved, before the risk', () => {
  assert.deepEqual(asked(plan([step(RISK, [], [risk('R1')]), step('A page tells of it.', [])])),
    [`2  ${LABELS.extra}A page tells of it. ${LABELS.keepIt}`, `3  ${RISK} OK?`])
})

test('its yes is told once, as a risk', () => {
  const o = opened(plan([step(RISK, [], [risk('R1')])]))
  const done = run(rowsOf(o).filter(r => r.status === 'Review').flatMap(r => [{ type: 'go' as const, stop: r.id }, { type: 'yes' as const }]), { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!
  assert.deepEqual(answersTold(done, 'I approved the plan: 1 task.\n  1  A scene is saved as a file.'), [LABELS.answeredYes, `  2   Risk: ${RISK}`])
})
