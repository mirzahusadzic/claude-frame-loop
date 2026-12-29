// A plan built again with free ids, as one approved in another window took them: the same rows under another number, so
// all the person answered, ticked and wrote in it stays, and only a new OK builds it. No host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { whyOf } from '../../hooks/band/frameloop'
import { held, inFront, replacedTold, step } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { groupRows, plain, rowsOf, screen } from '../../hooks/band/view'
import type { Lens, Open, Picker } from '../../types'
import { AMEND_FILE, PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'
import type { Raw } from './fixtures'

const WHY = 'frame-loop: approve · nothing written · a plan was approved or changed meanwhile · press OK again'
const OK = { type: 'approve' } as const, YES = { type: 'yes' } as const, NO = { type: 'no' } as const, AGAIN = { type: 'again' } as const
const lens = (name: string, on: boolean): Lens => ({ name, asks: `${name}?`, on })
const LENSES = [lens('scope', true), lens('security', false)]
const at = (from: Picker, ...events: Event[]) => run(events, from)
const kept = (raw: Raw, more = {}): Event => ({ ...proposed(raw), lenses: LENSES, ...more }) as Event
const again = (raw: Raw, was: string, more = {}): Event => ({ ...kept(raw, more), was }) as Event
const PLAN = { ...PIECES_FILE, id: 'b' }, FREE = { ...PIECES_FILE, id: 'b2' }, QUIET = { ...QUIET_FILE, id: 'b' }, QUIET_FREE = { ...QUIET_FILE, id: 'b2' }
const asking = (s: Picker) => rowsOf(s.open!).filter(r => r.status === 'Review').map(r => r.id)
const drawn = (o: Open) => plain(screen(o, 78, 'notes', '', false, true)).join('\n')
// What the person did in it: a yes, a no to a check, and another lens ticked.
const marked = (s: Picker): Picker => at(s, { type: 'go', stop: asking(s)[0]! }, YES, { type: 'group', to: 'checks' }, NO, { type: 'group', to: 'lenses' },
  { type: 'go', stop: groupRows({ ...s.open!, group: 'lenses' })[1]!.id }, { type: 'tick' }).state

test('all they answered and ticked stays, on the screen they were on', () => {
  const was = marked(run([kept(PLAN)]).state), now = at(was, again(FREE, 'b'))
  assert.deepEqual([was.open!.answered.length, was.open!.declined?.length], [1, 1])
  assert.deepEqual([now.state.open!.id, now.state.open!.shown], ['b2', 'shown-b2'])
  assert.equal(drawn(now.state.open!), drawn(was.open!))
  assert.deepEqual(now.state.open!.lenses?.map(l => l.on), [true, true])
  assert.deepEqual(now.effects, [{ kind: 'replaced', id: 'b', by: 'b2' }])
  assert.equal(held(now.state).join(' '), 'b2')
})

test('words they are writing under a row stay, and one closed by esc stays closed', () => {
  const writing = at(run([kept(PLAN)]).state, { type: 'press', stop: 'c0' }, { type: 'typed', text: 'Keep the tags sor' }).state
  const now = at(writing, again(FREE, 'b')).state.open!
  assert.ok(writing.open!.changing)
  assert.deepEqual([now.id, now.changing, now.typed, now.cursor], ['b2', writing.open!.changing, 'Keep the tags sor', writing.open!.cursor])
  const aside = at(run([kept(QUIET)]).state, { type: 'aside' }, again(QUIET_FREE, 'b')).state
  assert.deepEqual([aside.open!.id, aside.open!.aside], ['b2', true])
})

test('a refused OK is told with why, and the next one is for the plan shown now', () => {
  const back = at(run([kept(QUIET)]).state, OK, { type: 'unwritten', id: 'b', text: '', moved: true }, again(QUIET_FREE, 'b', { why: WHY })).state
  assert.deepEqual([back.open!.failed, back.open!.writing], [WHY, false])
  assert.ok(drawn(back.open!).includes('press OK again'))
  const next = at(back, OK)
  assert.deepEqual(next.effects.flatMap(fx => (fx.kind === 'approve' ? [fx.id, fx.args[fx.args.indexOf('--shown') + 1]] : [])), ['b2', 'shown-b2'])
  assert.equal(next.state.open!.failed, '')
  assert.equal(whyOf({ exitCode: 1, stdout: JSON.stringify({ id: 'b2', why: WHY }), stderr: '' }), WHY)
  assert.equal(whyOf({ exitCode: 1, stdout: JSON.stringify({ id: 'b2' }), stderr: '' }), '')
})

test('an OK that waits never moves to the plan with other ids', () => {
  const waits = at(run([kept(QUIET)]).state, OK, { type: 'waits', id: 'b' }).state
  const seen = at(waits, again(QUIET_FREE, 'b'))
  assert.deepEqual([seen.state.open!.id, seen.effects.map(fx => fx.kind === 'approve' && fx.id)], ['b', ['b']]) // the writer is asked by the old one
  const back = at(seen.state, { type: 'unwritten', id: 'b', text: '', moved: true }, again(QUIET_FREE, 'b', { why: WHY })).state
  assert.deepEqual([back.open!.id, back.open!.given, back.open!.aside, back.open!.failed], ['b2', false, false, WHY])
  assert.deepEqual(at(back, AGAIN).effects, [])
})

test('a row that asks now and did not before is shown, with its yes still to give', () => {
  const now = at(run([kept(QUIET)]).state, again(QUIET_FREE, 'b', { filters: ['filter.a.clean one'] })).state.open!
  assert.deepEqual([now.group, asking({ ...run([]).state, open: now })], ['decide', ['g0']])
})

test('behind a close it keeps all they did in it, though its ids were made free as it came back', () => {
  const close = { ...PIECES_FILE, id: 'close', kind: 'close', reason: { words: 'It is done.', about: ['Notes are kept in a file.'] } }
  const full = { full: '2 plans are open', blocking: ['Notes are kept in a file.'] }
  const was = marked(at(run([kept(PLAN, full)]).state, proposed(close)).state)
  assert.equal(inFront(was), 'close')
  const front = step(was, { ...proposed(close), type: 'front' } as Event).state
  const loads = at({ ...front, open: { ...front.open!, writing: true } }, { type: 'written', id: 'close', said: 'Closed.', closing: '' })
  assert.deepEqual(loads.effects[0], { kind: 'load', id: 'b' })
  const back = at(loads.state, again(FREE, 'b')).state
  assert.deepEqual([back.open!.id, back.open!.answered, back.open!.declined], ['b2', was.open!.answered, was.open!.declined])
  assert.deepEqual(back.open!.lenses?.map(l => l.on), [true, true])
  assert.deepEqual([held(back).join(' '), back.told], ['b2', [replacedTold('b')]])
  const other = at(loads.state, kept({ ...FREE, id: 'b' }, { shown: 'other' })).state // and one another hand changed keeps no yes
  assert.deepEqual(other.open!.answered, [])
})

test('a check changed for a command asks anew, as its plan moved', () => {
  const amend = { ...AMEND_FILE, id: 'a' }
  const open = run([proposed(amend)]).state, asks = asking(open)
  const yes = at(open, { type: 'go', stop: asks[0]! }, YES).state
  assert.equal(yes.open!.answered.length, 1)
  const now = at(yes, again({ ...amend, id: 'a2', amend: { ...AMEND_FILE.amend, base: 'c'.repeat(64) } }, 'a')).state
  assert.deepEqual([now.open!.id, now.open!.answered], ['a2', []])
  const aside = at(yes, { type: 'aside' }, again({ ...amend, id: 'a2' }, 'a')).state // built again, it may stand otherwise: shown
  assert.deepEqual([aside.open!.id, aside.open!.aside ?? false], ['a2', false])
})
