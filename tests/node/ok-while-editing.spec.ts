// An OK that waits while they write under a row: it is not asked for again until that line closes, as what they send may
// be a change to the very plan.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { approveArgs } from '../../hooks/band/frameloop'
import { pickerOf, stands, step } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import type { Picker, Place } from '../../types'
import { proposed, QUIET_FILE, run } from './fixtures'

const ID = QUIET_FILE.id
const OK = { type: 'approve' } as const, AGAIN = { type: 'again' } as const
const WAITS: Event = { type: 'waits', id: ID }, UNSENT: Event = { type: 'unsent', id: ID }
const WRITTEN: Event = { type: 'written', id: ID, said: 'I approved the plan.', closing: 'approved' }
const at = (state: Picker, ...events: Event[]) => run(events, state)
const NOTES: Place = { folder: '/m/notes', root: '/p/notes', name: 'notes' }, SHOP: Place = { folder: '/m/shop', root: '/p/shop', name: 'shop' }
const kinds = (effects: { kind: string }[]) => effects.map(fx => fx.kind).filter(kind => kind !== 'focus' && kind !== 'regain')
// An OK that waits, the picker opened again and a line open under the first task.
const kept = run([{ type: 'arrived', at: NOTES }, proposed(QUIET_FILE), OK, WAITS, { type: 'resume' }, { type: 'group', to: 'work' }, { type: 'focus', stop: 'c0' }]).state
const LINE: Event = { type: 'press', stop: 'c0' }
const open = at(kept, LINE).state
const asked = (s: Picker) => ({ id: ID, args: approveArgs(s.open!), again: true as const })

test('while a line is open under a row, a kept OK is asked for not once more, however often its time comes', () => {
  assert.deepEqual([open.open!.changing, open.open!.given], ['c0', true])
  assert.deepEqual(at(open, AGAIN, AGAIN, AGAIN), { state: open, effects: [] })
  const typed = at(open, { type: 'typed', text: 'Newest' }).state
  assert.deepEqual(at(typed, AGAIN), { state: typed, effects: [] }) // and what they typed stays as it is
})

test('an attempt under way as the line opens does not begin to write, and the OK stays kept', () => {
  const out = at(kept, AGAIN)
  assert.deepEqual(kinds(out.effects), ['approve'])
  const line = at(out.state, LINE).state
  assert.deepEqual([stands(out.state.open, asked(out.state)), stands(line.open, asked(line))], [true, false])
  assert.deepEqual(at(line, { type: 'begun', ...asked(line), until: 60000 }), { state: line, effects: [] })
  const let_go = at(line, UNSENT).state
  assert.deepEqual([let_go.open!.given, let_go.open!.again, let_go.open!.changing, let_go.open!.aside], [true, undefined, 'c0', false])
  assert.deepEqual(at(let_go, AGAIN), { state: let_go, effects: [] })
})

test('closed with nothing sent, the OK is asked for again as it was given', () => {
  const closings: [string, Event[]][] = [
    ['esc in the line', [{ type: 'closed' }]],
    ['back to the row', [{ type: 'back' }]],
    ['enter with nothing in it', [{ type: 'typed', text: '' }, { type: 'submit', text: '' }]],
    ['the keys gone to the prompt', [{ type: 'blurred' }]],
    ['another row', [{ type: 'focus', stop: 'c1' }]],
    ['the pane closed', [{ type: 'aside' }]],
  ]
  for (const [name, events] of closings) {
    const closed = at(open, { type: 'typed', text: 'Newest' }, ...events).state
    assert.deepEqual([closed.open!.changing, closed.open!.given], ['', true], name)
    const again = at(closed, AGAIN)
    assert.deepEqual(again.effects, [{ kind: 'approve', ...asked(closed) }], name)
    assert.ok(stands(again.state.open, asked(again.state)), name)
  }
})

test('words sent from that line take the OK back: they go as the change, and nothing is written', () => {
  const sent = at(open, { type: 'typed', text: 'Newest first.' }, { type: 'submit', text: 'Newest first.' })
  assert.ok(!sent.state.open!.given && sent.state.open!.changed === 'Newest first.')
  assert.deepEqual(kinds(at(sent.state, AGAIN, AGAIN).effects), [])
  assert.ok(!kinds(sent.effects).includes('approve'))
})

test('a write already begun as the line opens ends as it ends: approved, the plan is told once and the line goes', () => {
  const out = at(kept, AGAIN).state
  const begun = at(out, { type: 'begun', ...asked(out), until: 60000 }, LINE).state
  const done = step(begun, WRITTEN)
  assert.deepEqual([done.state.open, kinds(done.effects)], [null, ['submit']])
  const typed = step(at(begun, { type: 'typed', text: 'Newest fi' }).state, WRITTEN) // what they had not sent goes to the prompt
  assert.deepEqual(typed.effects.map(fx => [fx.kind, 'text' in fx && fx.text === 'Newest fi']), [['unsent', true], ['submit', false]])
  const refused = step(begun, WAITS).state // or not written: kept still, and held back by the line
  assert.deepEqual([refused.open!.given, refused.open!.changing, kinds(step(refused, AGAIN).effects)], [true, 'c0', []])
})

test('an empty line left open in a project the session has left holds no OK back there', () => {
  const left = at(open, { type: 'arrived', at: SHOP }).state
  assert.deepEqual([pickerOf(left, NOTES).open!.changing, pickerOf(left, NOTES).open!.given], ['', true])
  const typed = at(open, { type: 'typed', text: 'Newest' }, { type: 'arrived', at: SHOP }).state
  assert.deepEqual([pickerOf(typed, NOTES).open!.changing, pickerOf(typed, NOTES).open!.typed], ['c0', 'Newest']) // words in it are there as they come back
})
