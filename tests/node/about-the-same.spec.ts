// What takes the place of the open plan while the session answers the person's change of it: only a proposal about the
// same thing, and any other waits behind it. Beside it, what stays where no change stands. No host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { held } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { AMEND_FILE, PIECES_FILE, proposed, run } from './fixtures'
import type { Raw } from './fixtures'

const reason = { words: 'It is done.', about: ['A task.'] }
const NEW = { ...PIECES_FILE, id: 'new' }
const NEWER = { ...PIECES_FILE, id: 'newer' }
const BACK = { ...PIECES_FILE, id: 'back', plan: 'a'.repeat(16), reason: { words: 'The order changed.', about: 'add stores the tags given.' } }
const OTHER = { ...BACK, id: 'other', plan: 'b'.repeat(16) }
const AMEND = { ...AMEND_FILE, id: 'amend', plan: BACK.plan }
const CLOSE = { ...BACK, id: 'close', kind: 'close', plan: undefined, reason }
const CLOSE_ELSE = { ...CLOSE, id: 'close-else', reason: { ...reason, about: ['A second.'] } }
const TAKE = { ...PIECES_FILE, id: 'take', kind: 'take', plan: 'c'.repeat(16) }
const TAKE_ELSE = { ...TAKE, id: 'take-else', plan: 'd'.repeat(16) }
const LINE: Event = { type: 'changed', text: 'leave the search out' }

// what is open, their line or none, what comes, and what the picker holds by then, the open one first
const cases: [string, Event[], string][] = [
  ['a close waits behind a new plan', [proposed(NEW), LINE, proposed(CLOSE)], 'new close'],
  ['a take-on behind a new plan', [proposed(NEW), LINE, proposed(TAKE)], 'new take'],
  ['a close behind a plan brought back', [proposed(BACK), LINE, proposed(CLOSE)], 'back close'],
  ['a take-on behind a plan brought back', [proposed(BACK), LINE, proposed(TAKE)], 'back take'],
  ['a new plan behind a close', [proposed(CLOSE), LINE, proposed(NEW)], 'close new'],
  ['a plan brought back behind a close', [proposed(CLOSE), LINE, proposed(BACK)], 'close back'],
  ['a take-on behind a close', [proposed(CLOSE), LINE, proposed(TAKE)], 'close take'],
  ['a close behind one of another row', [proposed(CLOSE), LINE, proposed(CLOSE_ELSE)], 'close close-else'],
  ['a close behind a take-on', [proposed(TAKE), LINE, proposed(CLOSE)], 'take close'],
  ['a new plan behind a take-on', [proposed(TAKE), LINE, proposed(NEW)], 'take new'],
  ['a take-on behind another plan’s', [proposed(TAKE), LINE, proposed(TAKE_ELSE)], 'take take-else'],
  ['a close, then a take-on', [proposed(NEW), LINE, proposed(CLOSE), proposed(TAKE)], 'new close take'],
  ['a take-on, then a close', [proposed(NEW), LINE, proposed(TAKE), proposed(CLOSE)], 'new take close'],
  ['a plan brought back, then a close', [proposed(NEW), LINE, proposed(BACK), proposed(CLOSE)], 'new back close'],
  ['a take-on in front of a new plan, and a close', [proposed(TAKE), proposed(NEW), LINE, proposed(CLOSE)], 'take new close'],
  ['as before: no line of theirs', [proposed(NEW), proposed(CLOSE)], 'new close'],
  ['as before: closed by esc', [proposed(NEW), { type: 'aside' }, LINE, proposed(CLOSE)], 'new close'],
  ['as before: the turn ended first', [proposed(NEW), LINE, { type: 'turned' }, proposed(CLOSE)], 'new close'],
  ['as before: a plan brought back', [proposed(NEW), LINE, proposed(BACK)], 'new back'],
  ['as before: a changed check of an approved plan', [proposed(NEW), LINE, proposed(AMEND)], 'new amend'],
  ['as before: a new plan beside one brought back', [proposed(BACK), LINE, proposed(NEW)], 'back new'],
  ['as before: another plan brought back', [proposed(BACK), LINE, proposed(OTHER)], 'back other'],
  ['as before: a new plan for a new one', [proposed(NEW), LINE, proposed(NEWER)], 'newer'],
  ['as before: a close of the same row', [proposed(CLOSE), LINE, proposed({ ...CLOSE, id: 'close-again' })], 'close-again'],
]
for (const [name, events, holds] of cases) test(name, () => assert.equal(held(run(events).state).join(' '), holds))

const closeOf = (...about: string[]) => ({ ...CLOSE, reason: { ...reason, about } })
const TASK = 'add takes one or more --tag options.'
const STEP = 'delete removes the note --list shows as n.'
const REWORDED = { ...BACK, reason: { words: 'It is one word.', about: 'Notes take a tag.' } } // the task as the frame has it

test('a close of a task or a step of the plan being changed is the answer, and so is that plan in answer to the close', () => {
  const after = (first: Raw, then: Raw) => held(run([proposed(first), LINE, proposed(then)]).state).join(' ')
  for (const about of [TASK, STEP]) {
    assert.equal(after(BACK, closeOf('A task.', about)), 'close', about)
    assert.equal(after(TAKE, closeOf(about)), 'close', about)
    assert.equal(after(closeOf(about), BACK), 'back', about)
  }
  assert.equal(after(REWORDED, closeOf('Notes take a tag.')), 'close') // a task it words anew, by the words it had
})

test('a close is about no plan by a row under a step, whose words another plan may have, nor ever about a new one', () => {
  const after = (first: Raw, about: string) => held(run([proposed(first), LINE, proposed(closeOf(about))]).state).join(' ')
  const PART = 'add keeps every tag in order.'
  assert.equal(after(BACK, PART), 'back close')
  assert.equal(after({ ...BACK, reason: { words: 'It is sorted now.', about: PART } }, PART), 'back close') // named by its reason too
  for (const about of [TASK, STEP]) assert.equal(after(NEW, about), 'new close', about)
})

test('the plan that stays is back once the turn ends, its answers and its change as they were till then', () => {
  const asked = run([proposed(NEW), { type: 'yes' }]).state, answered = asked.open!.answered
  assert.equal(answered.length, 1)
  const waits = run([LINE, proposed(CLOSE)], asked)
  assert.deepEqual([waits.state.open!.changed, waits.effects.some(fx => fx.kind === 'replaced')], [LINE.text, false])
  const back = run([{ type: 'turned' }], waits.state).state
  assert.deepEqual([held(back).join(' '), back.open!.changed, back.open!.answered], ['new close', '', answered])
  const next = run([{ type: 'written', id: 'new', said: 'I approved the plan.', closing: '' }], back) // and the close comes after it
  assert.deepEqual([next.state.open, next.effects.filter(fx => fx.kind === 'load')], [null, [{ kind: 'load', id: 'close' }]])
})
