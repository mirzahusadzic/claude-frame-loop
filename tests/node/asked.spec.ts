// What the picker asks where a plan was once sent back, and the one question it asks for every row a plan leaves out:
// what each shows, what a yes and a no tell, and what an answer is kept by.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { approveArgs, shownOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { answersTold, declineText, keptAnswers, step } from '../../hooks/band/picker'
import { answerKey, isOffered, paneScreen, plain, rowsOf } from '../../hooks/band/view'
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
  assert.deepEqual(keptAnswers(leaving(SEVEN, { kept })), ['l0'])
  assert.deepEqual(keptAnswers(leaving([...SEVEN.slice(0, 6), 'Another row goes.'], { kept })), []) // as many, the first the same
})

const OPEN = ['Every note keeps its tags.', 'Notes can be exported.']
const third = (beside: string[], over: Partial<Open> = {}): Open => ({ ...opened(PLAN), beside, group: 'decide', cursor: 'b0', ...over })
const asksOf = (o: Open) => rowsOf(o).filter(r => r.status === 'Review').map(r => r.text)
const again = (o: Open, beside: string[]) => at(o, { type: 'reshown', id: o.id, proposal: o.proposal, shown: o.shown, check: o.check, beside })

test('a plan past two open ones is one question, the open plans under d, and a yes sends how many it is added beside', () => {
  const o = third(OPEN)
  assert.deepEqual(asksOf(o), ['Two plans are open already. Add this as a third?'])
  assert.ok(!drawn(o).some(line => line.includes(OPEN[0]!)))
  const whole = drawn({ ...o, details: 'b0' })
  for (const each of OPEN) assert.ok(whole.some(line => line.includes(each)), each)
  assert.ok(whole.findIndex(line => line.includes(LABELS.decideTakes)) < whole.findIndex(line => line.includes('Two plans are open')))
  assert.equal(isOffered(o), false)
  const yes = at(o, { type: 'yes' })
  assert.equal(isOffered(yes), true)
  assert.deepEqual(approveArgs(yes).slice(-2), ['--beside', '2'])
  assert.ok(!approveArgs(opened(PLAN)).includes('--beside')) // nothing asked, nothing sent
  assert.deepEqual(asksOf(third([...OPEN, 'Notes can be searched.'])), ['3 plans are open already. Add this one too?'])
})

test('a no to adding a third plan builds nothing and goes back to the session as any no does', () => {
  const no = at(third(OPEN), { type: 'no' })
  const sent = step({ open: no, waiting: [], told: [], ever: true, closing: '' }, { type: 'approve' }).effects
  assert.deepEqual(sent, [{ kind: 'decline', text: [LABELS.noTo, '«Two plans are open already. Add this as a third?»'].join('\n') }])
})

test('a plan shown again with one more open drops the yes and stands on the question; as many open keep it', () => {
  const yes = at(third(OPEN), { type: 'yes' })
  assert.deepEqual([again(yes, OPEN).answered, again(yes, OPEN).cursor], [['b0'], yes.cursor])
  const more = again(yes, [...OPEN, 'Notes can be searched.'])
  assert.deepEqual([more.answered, more.cursor, more.group], [[], 'b0', 'decide'])
  const late = again(at(opened(PLAN), { type: 'group', to: 'work' }), OPEN) // two opened while it stood in the picker
  assert.deepEqual([asksOf(late).length, late.cursor, late.group], [1, 'b0', 'decide'])
  const other = at({ ...leaving(SEVEN), answered: ['l0'] }, // so too the rows it would leave out now
    { type: 'reshown', id: 'p7', proposal: leaving([]).proposal, shown: leaving([]).shown, check: 'on', leaves: SEVEN.slice(0, 3) })
  assert.deepEqual(other.answered, [])
})

test('the plans open beside it are read from `show`', () => {
  const ran = (out: object, exitCode = 0) => ({ exitCode, stdout: JSON.stringify(out), stderr: '' })
  const { proposal, shown } = opened(PLAN)
  assert.deepEqual(shownOf(ran({ proposal: PLAN, shown, check: 'on', beside: OPEN }), 'p7')?.beside, OPEN)
  assert.deepEqual(shownOf(ran({ proposal: PLAN, shown, check: 'on' }), proposal.id)?.beside, [])
})

test('what no work is planned for is asked about once: a yes leaves it for later, a no asks for its work', () => {
  const later = { ...labels('UP2'), provenance: 'declared', role: 'interpretation', words: 'Every note keeps its tags.' }
  const plan = (asked?: string) => ({ ...PLAN, found: [later], ledger: { items: [], ...(asked === undefined ? {} : { asked }) } })
  const asks = (o: Open) => rowsOf(o).filter(r => r.later).map(r => [r.text, r.notes[0], r.status])
  const ask = 'Nothing here is planned for it. Leave it for later?'
  const own = opened(plan('Notes are listed in the order they came. Tags too.')) // the session's own words for what they asked
  assert.deepEqual(asks(own), [['Every note keeps its tags.', ask, 'Review']])
  assert.deepEqual(asks(opened(plan('Every note keeps its tags.'))), [['Your words: Every note keeps its tags.', ask, 'Review']])
  assert.equal(isOffered(own), false)
  const row = rowsOf(own).find(r => r.later)!.id
  const yes = at(own, { type: 'go', stop: row }, { type: 'yes' })
  assert.ok(answersTold(yes).includes(`      ${LABELS.leftOut}Every note keeps its tags.`), answersTold(yes).join('\n'))
  const no = at(own, { type: 'go', stop: row }, { type: 'no' })
  assert.equal(declineText(no), `${LABELS.noTo}\n«Every note keeps its tags. ${ask}»`) // never read as a no to the task
  const seen = { ...labels('F1'), role: 'evidence', words: 'Tags are in tags.json.', rests: [{ kind: 'item', id: 'UP2' }] }
  const under = (rests: string[]) => opened({ ...PLAN, found: [later, seen], items: [PLAN.items[0]!,
    { ...PLAN.items[1]!, ledger: { ...(PLAN.items[1]!.ledger as object), rests: rests.map(id => ({ kind: 'item', id })) } }] })
  assert.equal(asks(under(['UP1'])).length, 1) // a thing found about it is no work
  assert.equal(asks(under(['UP1', 'F1'])).length, 0) // work that rests on it through what was found is
})

test('work with no check is asked about under its own words, and a yes and a no tell the row with the question', () => {
  const ask = 'Is reading the change enough for this row?'
  const words = 'The list shows each tag.'
  const part = (over: object) => ({ ...labels('S1'), words, rests: [{ kind: 'item', id: 'UP1' }], check: { how: 'seen', words: ask }, ...over })
  const plan = (over: object) => ({ ...PLAN, items: [PLAN.items[0]!, { ...PLAN.items[1]!, ledger: { ...(PLAN.items[1]!.ledger as object), parts: [part(over)] } }] })
  const o = opened(plan({ ask }))
  assert.deepEqual(rowsOf(o).filter(r => r.status === 'Review').map(r => [r.text.trim(), r.notes]), [[`1a  ${words}`, [ask]]])
  const at0 = { type: 'go' as const, stop: rowsOf(o).find(r => r.status === 'Review')!.id }
  assert.deepEqual(answersTold(at(o, at0, { type: 'yes' })), [LABELS.answeredYes, `  1a  ${words} ${ask}`])
  assert.equal(declineText(at(o, at0, { type: 'no' })), `${LABELS.noTo}\n«${words} ${ask}»`)
  assert.equal(rowsOf(opened(plan({ ask, rests: [] }))).find(r => r.read)?.text.trim(), `1a  ${LABELS.extra}${words}`) // serves nothing asked for
  assert.deepEqual(rowsOf(opened(plan({}))).filter(r => r.status === 'Review'), []) // a row to be read, and nothing asked
  assert.equal(rowsOf({ ...o, settled: [`${words}\n${ask}`] }).find(r => r.read)?.before, true) // said yes to before
})

const FILTERS = ['filter.lfs.clean git-lfs clean -- %f', 'filter.lfs.process git-lfs filter-process']
const filtered = (over: Partial<Open> = {}): Open => ({ ...opened(PLAN), filters: FILTERS, group: 'decide', cursor: 'g0', ...over })

test('Git filters are asked about in one question, what each runs under d, and a yes lets them run', () => {
  const o = filtered()
  assert.deepEqual(asksOf(o), [LABELS.gitFilters])
  assert.ok(!drawn(o).some(line => line.includes('git-lfs')))
  const whole = drawn({ ...o, details: 'g0' })
  for (const each of FILTERS) assert.ok(whole.some(line => line.includes(each)), each)
  assert.equal(isOffered(o), false)
  const yes = at(o, { type: 'yes' })
  assert.deepEqual([isOffered(yes), yes.cursor, approveArgs(yes).slice(-2)], [true, 'ok', ['--filters', JSON.stringify(FILTERS)]]) // to these, and no other
  assert.deepEqual(answersTold(yes), []) // done by the approval, whose own sentence says so: nothing left for the agent to do
  assert.ok(!approveArgs(opened(PLAN)).includes('--filters')) // nothing asked, nothing sent
})

test('a no to Git filters is an answer: the plan is built, they do not run, and nothing goes back', () => {
  const no = at(filtered(), { type: 'no' })
  assert.deepEqual([isOffered(no), no.cursor, rowsOf(no).find(r => r.filters)!.status], [true, 'ok', 'No'])
  assert.ok(drawn(no).some(line => line.includes(LABELS.ok))) // never «send back the rows marked no»
  const [sent] = step({ open: no, waiting: [], told: [], ever: true, closing: '' }, { type: 'approve' }).effects
  assert.equal(sent!.kind, 'approve')
  assert.deepEqual((sent as { args: string[] }).args.slice(-2), ['--filters', 'off'])
  assert.deepEqual(answersTold(no), []) // no yes to tell
  const both = at(no, { type: 'group', to: 'work' }, { type: 'no' }) // beside a no to a row, that row alone goes back
  assert.equal(declineText(both), `${LABELS.noTo}\n«Notes are listed in the order they came.»`)
  const changed = at(at(filtered(), { type: 'yes' }), { type: 'go', stop: 'g0' }, { type: 'no' }) // a yes taken back
  assert.deepEqual(approveArgs(changed).slice(-2), ['--filters', 'off'])
})

test('the Git filters to ask about are read from `show`, and one more of them asks again', () => {
  const ran = (out: object) => ({ exitCode: 0, stdout: JSON.stringify(out), stderr: '' })
  assert.deepEqual(shownOf(ran({ proposal: PLAN, shown: opened(PLAN).shown, check: 'on', filters: FILTERS }), 'p7')?.filters, FILTERS)
  const yes = at(filtered(), { type: 'yes' })
  const now = (filters: string[]) => at(yes, { type: 'reshown', id: yes.id, proposal: yes.proposal, shown: yes.shown, check: yes.check, filters })
  assert.deepEqual([now(FILTERS).answered, now([...FILTERS, 'filter.x.clean cat']).answered, asksOf(now([]))], [['g0'], [], []])
})
