// What an approval sends the session: each task named once, and both its lists in one column.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { answersTold, approvedText, inOneColumn } from '../../hooks/band/picker'
import { rowsOf } from '../../hooks/band/view'
import type { Open } from '../../types'
import { AMEND_FILE, opened, run } from './fixtures'

const labels = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })
const task = (n: number, more: object = {}) => ({ words: `Note ${n} keeps its date.`, owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: labels(`T${n}`), ...more })
const work = (words: string, rests: string[], parts: object[] = []) => ({ words, owner: 'work', narrows: null, step: { maker: 'ledger', lines: [] }, predicts: 'fulfilled',
  ledger: { step: 1, rests: rests.map(id => ({ kind: 'item', id })), parts } })
const risk = { ...labels('R1'), role: 'unknown', provenance: 'unverified', words: 'Old notes keep their order.', check: null, ask: 'risk' }
// Ten tasks in the session's own words, so each asks for a yes, the last with a risk, and an extra beside them.
const plan = (items: object[]) => ({ id: 'p9', kind: 'piece', place: '', title: 'shop', found: [], holds: [], ledger: { asked: 'keep the dates please', items: [] }, items })
const TEN = plan([...Array.from({ length: 10 }, (_, n) => task(n + 1)), work('The dates are kept.', ['T10'], [risk]), work('A page tells it.', [])])
// The approval's own sentence, as `words.plan_approved` lays it out (tests/test_words.py holds that form).
const SAID = ['I approved the plan: 11 tasks.', ...Array.from({ length: 10 }, (_, n) => `  ${n + 1}  Note ${n + 1} keeps its date.`), '  11  Extra: A page tells it.'].join('\n')

const answered = (o: Open): Open => run(rowsOf(o).filter(r => r.status === 'Review').flatMap(r => [{ type: 'go' as const, stop: r.id }, { type: 'yes' as const }]),
  { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!

test('a task said yes to, and an extra kept, stand in the approval’s list alone', () => {
  const o = answered(opened(TEN))
  assert.equal(rowsOf(o).filter(r => r.status === 'Yes').length, 12) // each of them asked, and the risk
  assert.deepEqual(answersTold(o, SAID), [LABELS.answeredYes, '  10a Risk: Old notes keep their order.'])
})

test('with nothing else asked, no second list is sent', () => {
  const o = answered(opened(plan([task(1), work('The date is kept.', ['T1'])])))
  assert.deepEqual(answersTold(o, 'I approved the plan: 1 task.\n  1  Note 1 keeps its date.'), [])
})

test('a task whose question is another than its words keeps its answer', () => {
  const o = answered(opened(plan([task(1, { ask: 'You said date; I take it as the day alone. OK?' }), work('The date is kept.', ['T1'])])))
  assert.deepEqual(answersTold(o, 'I approved the plan: 1 task.\n  1  Note 1 keeps its date.'), [LABELS.answeredYes, '  1   You said date; I take it as the day alone. OK?'])
})

const column = (line: string) => line.length - line.replace(/^ +(\d+[a-z]? +)?/, '').length

test('the words of both lists start in one column, past the widest number', () => {
  const sent = inOneColumn([SAID, ...answersTold(answered(opened(TEN)), SAID), '      Left out: Every note keeps its tags.'].join('\n')).split('\n')
  assert.deepEqual([sent[0], sent[1], sent[10], sent[12], sent[13]], ['I approved the plan: 11 tasks.', '  1    Note 1 keeps its date.', '  10   Note 10 keeps its date.',
    LABELS.answeredYes, '  10a  Risk: Old notes keep their order.'])
  assert.deepEqual([...new Set(sent.filter(line => line.startsWith(' ')).map(column))], [7])
})

test('a plan of a few tasks keeps two spaces after each number', () => {
  const said = 'I approved the plan: 2 tasks.\n  1  Notes keep their order.\n  2  Notes can be exported.'
  assert.equal(inOneColumn(said), said)
  assert.equal(inOneColumn(`${said}\n${LABELS.answeredYes}\n      Left out: A page.`), `${said}\n${LABELS.answeredYes}\n     Left out: A page.`)
})

test('words that begin with a number are no row of that number', () => {
  const asked = '2 plans are open already. Add this one too?'
  assert.equal(inOneColumn(`I approved the plan: 1 task.\n  1  Notes keep their order.\n${LABELS.answeredYes}\n      ${asked}`).split('\n').at(-1), `     ${asked}`)
})

test('the picker sends both as one message', () => {
  const o = { ...answered(opened(TEN)), writing: true }
  const { effects } = run([{ type: 'written', id: 'p9', said: SAID, closing: '' }], { open: o, waiting: [], told: [], ever: true, closing: '' })
  const [sent] = effects.filter(fx => fx.kind === 'submit')
  assert.equal(sent && 'text' in sent && sent.text, inOneColumn([SAID, LABELS.answeredYes, '  10a Risk: Old notes keep their order.'].join('\n')))
})

const CLOSE = { id: 'c1', kind: 'close', place: '', title: 'Close them', found: [], holds: [], reason: { words: 'They are kept by hand.', about: ['Note 1 keeps its date.'] },
  items: [1, 2].map(n => task(n, { of: `Note ${n} keeps its date.`, step: null, ask: 'Keep this row as it stands, closed by you?' })) }

test('a task the person closed is named once, with what became of it', () => {
  const said = 'I approved the plan: 2 tasks.\n  1  Note 1 keeps its date.\n  2  Note 2 keeps its date.'
  assert.equal(approvedText(answered(opened(CLOSE)), said),
    `I approved the plan: 2 tasks.\n  1  Note 1 keeps its date. · ${LABELS.counts.rest}\n  2  Note 2 keeps its date. · ${LABELS.counts.rest}`)
})

test('one check changed is told with the row it checks', () => {
  const o = answered(opened(AMEND_FILE))
  assert.equal(approvedText(o, 'I approved the plan: 1 task.\n  1  add stores the tags given.').split('\n').at(-1),
    `     add keeps every tag in order. · ${LABELS.detailCommand}grep -Fxq 'tags in order' notes.md`)
})

test('an extra with no stop of its own gets one before its question', () => {
  const of = (words: string) => rowsOf(opened(plan([work(words, [])])))[0]!.text
  assert.equal(of('Exports are written to a log'), `1  ${LABELS.extra}Exports are written to a log. ${LABELS.keepIt}`)
  assert.equal(of('The log is «kept.»'), `1  ${LABELS.extra}The log is «kept.» ${LABELS.keepIt}`)
})
