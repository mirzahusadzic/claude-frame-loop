// An n pressed right after OK, while the plan is being written: a no to the row they stood on as they pressed OK, which
// takes that OK back. The write may have started by then, and what it writes stands.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { paneKey, stands, step } from '../../hooks/band/picker'
import type { Effect, Event } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import { noesOf, paneScreen, plain, stopsOf } from '../../hooks/band/view'
import type { Lens, Picker } from '../../types'
import { ELSEWHERE, PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'

const ID = QUIET_FILE.id
const OK = { type: 'approve' } as const, NO = { type: 'no' } as const, YES = { type: 'yes' } as const, AGAIN = { type: 'again' } as const
const WAITS: Event = { type: 'waits', id: ID }, UNSENT: Event = { type: 'unsent', id: ID }
const REFUSED: Event = { type: 'unwritten', id: ID, text: 'changed after shown' }
const WRITTEN: Event = { type: 'written', id: ID, said: 'I approved the plan.', closing: 'approved' }
const LENSES: Lens[] = [{ name: 'scope', asks: 'is each row so?', on: true }, { name: 'security', asks: 'is anything unsafe?', on: false }]
const SEEN = { id: 'F1', words: 'Notes are kept in a file.', labels: { layer: 'implementation', role: 'evidence', provenance: 'source_supported', status: 'observed', rests: [] } }
const at = (state: Picker, ...events: Event[]) => run(events, state)
const inWork = (stop: string): Event[] => [{ type: 'group', to: 'work' }, { type: 'focus', stop }]
const lensed = { ...proposed(QUIET_FILE), lenses: LENSES, ticked: {} } as Event
const shown = run([lensed, proposed(ELSEWHERE), ...inWork('c0')]).state // on a task, with another plan behind it
const out = at(shown, OK).state
const args = (effects: Effect[]) => effects.flatMap(fx => (fx.kind === 'approve' ? [fx.args] : []))
const [FIRST] = args(at(shown, OK).effects)
const attempt = { id: ID, args: FIRST! }

test('an n while the plan is being written marks the row they stood on, on the tab they were on, and takes the OK back', () => {
  assert.deepEqual([out.open!.writing, out.open!.group, out.open!.cursor], [true, 'decide', 'ok'])
  const no = at(out, NO)
  assert.deepEqual([no.state.open!.declined, no.state.open!.group, no.state.open!.cursor], [['c0'], 'work', 'c0'])
  assert.deepEqual([no.state.open!.writing, no.effects], [false, [{ kind: 'focus' }]])
  assert.equal(stands(out.open, attempt), true)
  assert.equal(stands(no.state.open, attempt), false) // so a writer not started yet never starts
  assert.ok(plain(paneScreen(no.state.open!, 81, 40, 'notes', '', false, true)).join('\n').includes(LABELS.okDecline))
})

test('it is one key of the picker’s then, and no other of its keys acts', () => {
  for (const key of ['n', 'N']) assert.deepEqual(paneKey(out, key), NO)
  for (const key of ['y', 'd', 'h', 'o', '1', '2']) assert.deepEqual(paneKey(out, key), { type: 'none' }, key)
  for (const e of [YES, OK, { type: 'move', by: 1 }, { type: 'tick' }, { type: 'group', to: 'work' }] as Event[]) assert.deepEqual(at(out, e).state.open, out.open, e.type)
})

test('however that write ends unwritten, the plan stays open with the no, and its OK is asked for no more', () => {
  const no = at(out, NO).state
  for (const end of [WAITS, REFUSED, UNSENT]) {
    const back = at(no, end)
    assert.deepEqual([back.state.open!.declined, !!back.state.open!.given, back.state.open!.writing, !!back.state.open!.again], [['c0'], false, false, false], end.type)
    assert.deepEqual([back.state.open!.failed, back.state.open!.aside, back.effects], ['', false, []], end.type) // on screen as they left it
    assert.deepEqual(at(back.state, AGAIN).effects, [], end.type)
    assert.deepEqual(at(back.state, OK).effects.map(fx => fx.kind), ['decline'], end.type) // OK sends the no back now
  }
})

test('a write that came first stands: the plan is told as approved, and the next one takes nothing of the no', () => {
  const plainly = at(out, WRITTEN), late = at(out, NO, WRITTEN)
  assert.deepEqual(late.effects.slice(1), plainly.effects) // after the focus of the no, the very same
  assert.deepEqual([late.state.open, late.state.closing, late.state.told], [null, 'approved', []])
  const next = at(late.state, proposed(ELSEWHERE)).state
  assert.deepEqual([next.open!.id, noesOf(next.open!)], ['p2', []])
})

test('where no row was under the cursor, or n marks none there, the OK stands', () => {
  const lenses = at(shown, { type: 'group', to: 'lenses' }).state
  const onOk = at(shown, { type: 'focus', stop: 'ok' }).state
  const seen = run([proposed({ ...QUIET_FILE, found: [SEEN] } as typeof QUIET_FILE), { type: 'group', to: 'found' }]).state
  assert.deepEqual([lenses, onOk, seen].map(s => [s.open!.group, s.open!.cursor === 'ok']), [['lenses', false], ['work', true], ['found', false]])
  for (const s of [lenses, onOk, seen]) {
    const writing = at(s, OK).state
    assert.deepEqual(at(writing, NO), { state: writing, effects: [] }, s.open!.group)
    assert.equal(at(writing, NO, WAITS).state.open!.given, true)
  }
})

test('a row that asked keeps their yes until the n, which stands in its place as any no does', () => {
  const asks = run([proposed(PIECES_FILE)]).state
  let s = asks
  while (stopsOf(s.open!).some(id => id !== 'ok') && s.open!.group === 'decide' && s.open!.cursor !== 'ok') s = step(s, YES).state
  const row = s.open!.answered[0]!
  const no = at(s, { type: 'group', to: 'decide' }, { type: 'focus', stop: row }, OK, NO).state.open!
  assert.deepEqual([no.declined, no.writing], [[row], false])
})

test('a new OK after such a no is written by its own attempt, and never with what the first was given', () => {
  const again = at(out, NO, YES, OK) // the no taken back, and OK anew
  assert.deepEqual([again.state.open!.writing, args(again.effects)], [true, [FIRST]])
  assert.deepEqual(at(again.state, WAITS, WAITS).state.open!.given, true) // the first ends, then its own
  assert.equal(at(again.state, WAITS).state.open!.writing, true)
  const ticked = at(out, NO, YES, { type: 'group', to: 'lenses' }, { type: 'focus', stop: 'l1' }, { type: 'tick' }, OK)
  const [other] = args(ticked.effects)
  assert.notEqual(other!.join(' '), FIRST!.join(' '))
  assert.deepEqual([stands(ticked.state.open, attempt), stands(ticked.state.open, { id: ID, args: other! })], [false, true])
  assert.equal(at(ticked.state, UNSENT).state.open!.writing, true) // the first let go: its own is still to come
})

test('an attempt that ends once a second OK was taken back too brings neither back', () => {
  const both = at(out, NO, YES, OK, NO, WAITS, WAITS).state.open!
  assert.deepEqual([both.declined, !!both.given, both.writing, !!both.again], [['c0'], false, false, false])
  assert.equal(at(out, NO, YES, OK, NO, WAITS, REFUSED).state.open!.failed, '')
})
