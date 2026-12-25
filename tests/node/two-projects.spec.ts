// A session that moves between two projects, as plain data: each has a picker of its own, as each numbers its
// proposals from 1.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { elsewhere, EMPTY, held, pickerOf, pickerTold, stepOf } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import type { Picker, Place } from '../../types'
import { PIECES_FILE, proposed, QUIET_FILE } from './fixtures'

const NOTES: Place = { folder: '/machine/notes-1', root: '/work/notes', name: 'notes' }
const SHOP: Place = { folder: '/machine/shop-2', root: '/work/shop', name: 'shop' }
const NOWHERE: Place = { folder: '', root: '/work', name: 'work' }
const PLAN = { ...PIECES_FILE, id: '1' } // three questions under review
const OTHER = { ...QUIET_FILE, id: '1' } // the other project's first plan, with the same number

const go = (at: Place): Event => ({ type: 'arrived', at })
const after = (events: Event[], from: Picker = EMPTY): Picker => events.reduce((s, e) => stepOf(s, e).state, from)
const inNotes = after([go(NOTES), proposed(PLAN), { type: 'yes' }])

test('a plan that waits in one project is neither held nor told in another, and the line names where it waits', () => {
  assert.deepEqual(held(inNotes), ['1'])
  assert.equal(elsewhere(inNotes), '')
  const moved = after([go(SHOP)], inNotes)
  assert.equal(moved.open, null)
  assert.deepEqual(held(moved), [])
  assert.deepEqual(pickerTold(moved), [])
  assert.equal(elsewhere(moved), `${LABELS.name} · ${LABELS.waiting} ${LABELS.in} notes`)
})

test('back in its project the plan stands as it was left, with its answers', () => {
  const back = after([go(SHOP), go(NOTES)], inNotes)
  assert.deepEqual(back.open, inNotes.open)
  assert.equal(back.open?.answered.length, 1)
  assert.equal(elsewhere(back), '')
})

test('two plans of the same number in two projects stay two', () => {
  const both = after([go(SHOP), proposed(OTHER, 'off')], inNotes)
  assert.deepEqual(both.open?.answered, []) // no yes of the other project's comes with it
  assert.equal(both.open?.check, 'off')
  assert.equal(elsewhere(both), `${LABELS.name} · ${LABELS.waiting} ${LABELS.in} notes`)
  const back = after([go(NOTES)], both)
  assert.deepEqual(back.open, inNotes.open)
  assert.equal(elsewhere(back), `${LABELS.name} · ${LABELS.waiting} ${LABELS.in} shop`)
})

test('what was begun in a project the session has left ends there, and moves nothing here', () => {
  const pressed = after([go(NOTES), proposed({ ...OTHER, id: '7' }), proposed(OTHER), { type: 'approve' }])
  assert.ok(pressed.open?.writing)
  const away = after([go(SHOP), proposed(OTHER)], pressed)
  const done = stepOf(away, { type: 'written', id: pressed.open!.id, said: 'I approved it.', closing: 'approved' }, NOTES)
  assert.deepEqual(done.state.open, away.open) // the plan of the same number here
  assert.equal(done.state.closing, '')
  assert.equal(pickerOf(done.state, NOTES).open, null)
  assert.ok(done.effects.some(fx => fx.kind === 'submit' && fx.text.startsWith('I approved it.'))) // still told
  assert.ok(!done.effects.some(fx => fx.kind === 'focus' || fx.kind === 'regain')) // no pane of this project moves
})

test('a plan kept for a project the session has just left waits there, though none waited there before', () => {
  const kept = stepOf(after([go(NOTES), go(SHOP)]), proposed(PLAN), NOTES).state
  assert.equal(kept.open, null)
  assert.equal(elsewhere(kept), `${LABELS.name} · ${LABELS.waiting} ${LABELS.in} notes`)
  assert.equal(after([go(NOTES)], kept).open?.id, '1')
})

test('a change the session never answered before it left opens its plan again', () => {
  const changed = after([{ type: 'changed', text: 'shorter' }], inNotes)
  assert.equal(changed.open?.changed, 'shorter')
  const back = after([go(SHOP), { type: 'turned' }, go(NOTES)], changed)
  assert.equal(back.open?.changed, '')
})

test('a folder of the same project moves nothing, and outside any repository nothing waits', () => {
  const deeper = after([go({ ...NOTES, root: '/work/notes/src', name: 'src' })], inNotes)
  assert.deepEqual(deeper.open, inNotes.open)
  assert.deepEqual(deeper.away, undefined)
  const out = after([go(NOWHERE)], inNotes)
  assert.deepEqual(held(out), [])
  assert.deepEqual(Object.keys(after([go(NOTES)], out).away ?? {}), []) // and it is no project to come back to
})
