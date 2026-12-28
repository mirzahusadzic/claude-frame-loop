// The picker loses nothing it holds: each plan that waits stays until one about the same plan takes its place, a line of
// the person's can drop one they had closed, and no key of the picker's falls through to the host's prompt. No host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { closedTold, EMPTY, held, paneKey, pickerTold, step, TYPING_MS } from '../../hooks/band/picker'
import { groupRows, groupsOf, paneScreen, rowsOf } from '../../hooks/band/view'
import type { Picker } from '../../types'
import { AMEND_FILE, opened, PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'

// A new plan, two plans of the frame brought back, an amend of the first, and a close that names rows.
const NEW = { ...PIECES_FILE, id: '1' }
const BACK = { ...PIECES_FILE, id: '2', plan: 'a'.repeat(16), reason: { words: 'The order changed.', about: 'add stores the tags given.' } }
const OTHER = { ...BACK, id: '3', plan: 'b'.repeat(16) }
const AMEND = { ...AMEND_FILE, id: '4', plan: BACK.plan }
const CLOSE = { ...BACK, id: '5', kind: 'close', plan: undefined, reason: { words: 'It is done.', about: ['A task.', 'A second.'] } }
const ids = (s: Picker) => held(s).join(' ')
const replaced = (effects: ReturnType<typeof run>['effects']) => effects.flatMap(e => (e.kind === 'replaced' ? [`${e.id} by ${e.by}`] : []))

test('a plan brought back never drops another plan that waits', () => {
  const { state, effects } = run([proposed(NEW), proposed(BACK), proposed(OTHER), proposed(AMEND), proposed(CLOSE)])
  assert.equal(ids(state), '1 2 3 4 5') // each stays, the first still open
  assert.deepEqual(replaced(effects), [])
  assert.equal(ids(run([proposed(BACK), proposed(NEW)]).state), '2 1') // nor does a new plan drop one brought back
})

test('a plan sent again takes the place of the one about the same plan, open or waiting', () => {
  const { state } = run([proposed(NEW), proposed(BACK), proposed(OTHER), proposed(AMEND)])
  const again = run([proposed({ ...BACK, id: '6' })], state)
  assert.equal(ids(again.state), '1 6 3') // in the place of its own plan, and of the amend made of that plan
  assert.deepEqual(replaced(again.effects), ['2 by 6', '4 by 6'])
  assert.equal(ids(run([proposed({ ...NEW, id: '7' })], state).state), '7 2 3 4') // a new plan, that of the new one
  const open = run([proposed(BACK), proposed(OTHER), proposed({ ...BACK, id: '8' })])
  assert.deepEqual([ids(open.state), replaced(open.effects)], ['8 3', ['2 by 8']])
})

test('an amend takes the place of one whose every check it changes, and a close that of one that names a row it names', () => {
  const by = 'IM2.amend1'
  const other = { ...AMEND.amend.changes[0]!, replaces: 'IM2', by }
  const second = { ...AMEND, id: '6', amend: { ...AMEND.amend, changes: [other] }, ledger: { items: [{ ...AMEND.ledger.items[0]!, id: by }] } }
  const { state } = run([proposed(NEW), proposed(BACK), proposed(AMEND), proposed(second), proposed(CLOSE)])
  assert.equal(ids(state), '1 2 4 6 5')
  assert.equal(ids(run([proposed({ ...AMEND, id: '7' })], state).state), '1 2 7 6 5')
  // one of both takes the place of either; and one of the first alone never that of both, or the second would be lost
  const both = { ...second, id: '8', amend: { ...AMEND.amend, changes: [AMEND.amend.changes[0]!, other] } }
  const now = run([proposed(both)], state).state
  assert.equal(ids(now), '1 2 8 5')
  assert.equal(ids(run([proposed({ ...AMEND, id: '9' })], now).state), '1 2 8 5 9')
  const close = (about: string | string[]) => proposed({ ...CLOSE, id: '8', reason: { words: 'It is done.', about } })
  assert.equal(ids(run([close('A second.')], state).state), '1 2 4 6 8')
  assert.equal(ids(run([close('A third.')], state).state), '1 2 4 6 5 8')
})

test('the answer to a change of one plan is never another plan, which waits behind it with the change still standing', () => {
  const changed = run([proposed(BACK), { type: 'changed', text: 'keep the order' }]).state
  const other = run([proposed(OTHER)], changed)
  assert.deepEqual([ids(other.state), other.state.open?.changed, replaced(other.effects)], ['2 3', 'keep the order', []])
  const answer = run([proposed({ ...BACK, id: '6' })], other.state)
  assert.deepEqual([ids(answer.state), answer.state.open?.changed], ['6 3', ''])
  assert.equal(ids(run([proposed(CLOSE)], changed).state), '5') // closed instead, as an answer may be
})

test('a plan the person drops by typing it is dropped with the picker closed too, in that turn alone', () => {
  const closed = run([proposed(NEW), proposed(BACK), { type: 'aside' }]).state
  assert.deepEqual(step(closed, { type: 'withdrawn' }), { state: closed, effects: [] }) // no word of theirs, no drop
  const spoke = step(closed, { type: 'spoke' }).state
  assert.equal(spoke.open?.aside, true) // their line changes nothing by itself: the plan waits with its answers
  const gone = step(spoke, { type: 'withdrawn' })
  assert.deepEqual([ids(gone.state), gone.state.told, gone.effects], ['2', [closedTold('1')], [{ kind: 'load', id: '2' }]])
  const later = step(spoke, { type: 'turned' }).state
  assert.equal(ids(step(later, { type: 'withdrawn' }).state), '1 2') // the turn of their line is over
  const drawn = run([proposed(NEW)]).state
  assert.deepEqual(step(drawn, { type: 'spoke' }).state, drawn) // open, their line is a change of its own
  assert.ok(pickerTold(closed).at(-1)?.includes('withdraw it')) // and the session is told the way
  assert.ok(LABELS.withdrawTool.includes('with the picker closed'))
})

test('no key of the picker falls through to the prompt, drawn there or not', () => {
  const quiet = run([proposed(QUIET_FILE)]).state // nothing to answer: no y is drawn, and none on OK
  const foot = paneScreen(quiet.open!, 81, 40, 'notes', '', false, true).foot.keys.flatMap(k => k.hotkey ?? [])
  assert.ok(!foot.includes('y') && !foot.includes('d'))
  for (const key of ['y', 'n', 'd', 'h', 'o', '1', '2', '3', '4', 'Y', 'N', 'D', 'H', 'O']) assert.ok(paneKey(quiet, key), key)
  const y = step(quiet, paneKey(quiet, 'y')!)
  assert.deepEqual([y.state, y.effects], [quiet, []]) // taken, and nothing to do
  const shown = groupsOf(quiet.open!).length
  assert.ok(shown < 4) // a digit of no group in the bar does nothing either
  assert.deepEqual([1, 2, 3, 4].map(n => paneKey(quiet, String(n))?.type), [1, 2, 3, 4].map(n => (n <= shown ? 'group' : 'none')))
  assert.equal(paneKey(quiet, 'x'), null) // any other key starts a line at the prompt, as ever
})

test('under the list of keys only h acts, and while the plan is written nothing does', () => {
  const quiet = run([proposed(QUIET_FILE)]).state
  const help = step(quiet, { type: 'help' }).state
  assert.deepEqual(['y', 'n', 'd', 'o', '1', 'h'].map(key => paneKey(help, key)?.type), ['none', 'none', 'none', 'none', 'none', 'help'])
  const writing = step(quiet, { type: 'approve' }).state
  assert.equal(writing.open?.writing, true)
  assert.deepEqual(['y', 'h', 'o', '1'].map(key => paneKey(writing, key)?.type), ['none', 'none', 'none', 'none'])
})

test('each key is a letter of the person’s own in a line of theirs, and the prompt’s where the picker is closed', () => {
  const plan = run([proposed(NEW)]).state
  const line = run([{ type: 'press', stop: plan.open!.cursor }], plan).state
  const away = [line, step(plan, { type: 'aside' }).state, step(plan, { type: 'changed', text: 'x' }).state, EMPTY]
  for (const s of away) for (const key of ['y', 'n', 'd', 'h', 'o', '1']) assert.equal(paneKey(s, key), null, key)
})

test('a word typed into the picker by mistake never approves the plan by its o', () => {
  const quiet = run([proposed(QUIET_FILE)]).state
  assert.equal(rowsOf(opened(QUIET_FILE)).some(r => r.status === 'Review'), false) // OK is offered
  assert.equal(paneKey(quiet, 'o', TYPING_MS - 1)?.type, 'none') // «you»: the o a moment after the y
  assert.equal(paneKey(quiet, 'o', TYPING_MS)?.type, 'approve')
  assert.equal(paneKey(quiet, 'o')?.type, 'approve') // the first key they press
  assert.equal(paneKey(quiet, 'y', 0)?.type, 'yes') // every other key acts at once
})

test('a line typed while a plan was closed drops it no more once the person has it open again', () => {
  const spoke = run([proposed(NEW), proposed(BACK), { type: 'aside' }, { type: 'spoke' }, { type: 'resume' }]).state
  assert.deepEqual(step(spoke, { type: 'withdrawn' }), { state: spoke, effects: [] }) // they are answering it now
  const closed = step(spoke, { type: 'aside' }).state
  assert.deepEqual(step(closed, { type: 'withdrawn' }), { state: closed, effects: [] }) // nor by that same line later
})

test('a no stands on the plan that comes back, on each row in the same words, until the person takes it back', () => {
  const first = run([proposed(NEW)]).state
  const piece = rowsOf(first.open!).find(r => r.id.startsWith('w')) // it asks nothing, so nothing else would say the no
  const check = groupRows(first.open!, 'checks')[0]!
  const said = run([{ type: 'group', to: 'work' }, { type: 'go', stop: piece!.id }, { type: 'no' }, { type: 'group', to: 'checks' }, { type: 'go', stop: check.id }, { type: 'no' }], first).state
  const noes = (s: Picker) => [...rowsOf(s.open!), ...groupRows(s.open!, 'checks')].filter(r => r.status === 'No').map(r => r.text)
  assert.deepEqual(noes(said), [piece!.text, check.text])
  const changed = step(said, { type: 'changed', text: 'print the number too' }).state
  const back = run([proposed({ ...NEW, id: '6' })], changed).state
  assert.deepEqual([back.open!.id, noes(back)], ['6', [piece!.text, check.text]])
  assert.equal(step(back, { type: 'approve' }).effects[0]?.kind, 'decline') // so OK sends them, and builds nothing
  const reworded = { ...NEW, id: '7', items: NEW.items.map(each => ({ ...each, words: `${each.words} Again.` })), holds: [] }
  assert.deepEqual(noes(run([proposed(reworded)], changed).state), []) // other words are another row
  const shown = step(back, { type: 'reshown', id: '6', proposal: back.open!.proposal, shown: 'other bytes', check: 'on' }).state
  assert.deepEqual(noes(shown), [piece!.text, check.text])
})
