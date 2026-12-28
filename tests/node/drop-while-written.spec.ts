// A plan the person asks to drop while the writer has it: the write ends first, and what became of it settles the drop
// in the same step, so no new attempt and no other plan comes between.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { approvedTold, closedTold, EMPTY, stands, step, stepOf } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import type { Picker, Place } from '../../types'
import { ELSEWHERE, proposed, QUIET_FILE, run } from './fixtures'

const ID = QUIET_FILE.id, MARK = 'drop it'
const OK = { type: 'approve' } as const, AGAIN = { type: 'again' } as const, WAITS: Event = { type: 'waits', id: ID }
const SAID: Event = { type: 'spoke', mark: MARK }, DROP: Event = { type: 'withdrawn', id: ID, mark: MARK }
const WRITTEN: Event = { type: 'written', id: ID, said: 'I approved the plan.', closing: 'approved' }
const at = (state: Picker, ...events: Event[]) => run(events, state)
const shown = run([proposed(QUIET_FILE), proposed(ELSEWHERE)]).state // and another plan waits behind it
// The two times the writer has the plan: as they press OK, and as an OK that waited is asked for again.
const FIRST = at(shown, OK).state, LATER = at(shown, OK, WAITS, AGAIN).state
const TRIES = [['their OK', FIRST, { id: ID }], ['an OK asked for again', LATER, { id: ID, again: true }]] as const
const kinds = (effects: { kind: string }[]) => effects.map(fx => fx.kind)

for (const [name, out, attempt] of TRIES) {
  test(`${name}: the drop waits for the write, and the plan stays as it was on screen`, () => {
    const s = at(out, SAID), waits = at(s.state, DROP)
    assert.deepEqual(waits.effects, [{ kind: 'dropping', id: ID }])
    const { drop, ...open } = waits.state.open!
    assert.deepEqual([drop, open, waits.state.told], [MARK, s.state.open, []])
  })

  test(`${name}: not written, the plan is closed in that very step, before its OK is asked for again`, () => {
    for (const end of [WAITS, { type: 'unwritten', id: ID, text: 'changed after shown' }, { type: 'unsent', id: ID }] as Event[]) {
      const gone = at(out, SAID, DROP, end)
      assert.deepEqual([gone.state.open, gone.state.told], [null, [closedTold(ID)]], end.type)
      assert.deepEqual(gone.effects.slice(-2), [{ kind: 'withdrawn', id: ID }, { kind: 'load', id: 'p2' }])
      assert.deepEqual(at(gone.state, AGAIN), { state: gone.state, effects: [] })
    }
  })

  test(`${name}: written first, it is told as approved and never as closed`, () => {
    const done = at(out, SAID, DROP, WRITTEN)
    assert.deepEqual([done.state.open, done.state.told, done.state.closing], [null, [], 'approved'])
    assert.deepEqual(kinds(done.effects), ['dropping', 'undropped', 'load', 'submit'])
    assert.deepEqual(done.effects[1], { kind: 'undropped', id: ID })
  })

  test(`${name}: a drop that comes before the writer starts keeps it from starting, and a newer message lets it start`, () => {
    const s = at(out, SAID).state
    assert.equal(stands(s.open, attempt), true)
    const dropping = at(s, DROP).state
    assert.equal(stands(dropping.open, attempt), false)
    assert.equal(stands(at(dropping, { type: 'spoke', mark: 'No, keep it.' }).state.open, attempt), true)
  })

  test(`${name}: a newer message ends the drop, and the plan stays with its OK`, () => {
    const kept = at(out, SAID, DROP, { type: 'spoke', mark: 'No, keep it.' }, WAITS)
    assert.deepEqual([kept.state.open?.id, kept.state.open?.given, kept.state.open?.drop, kept.state.told], [ID, true, undefined, []])
    assert.deepEqual(kinds(kept.effects), ['dropping', 'undropped'])
    assert.equal(at(kept.state, AGAIN).effects.length, 1) // and is asked for again
  })
}

test('an answer of theirs in the picker ends the drop too', () => {
  const kept = at(LATER, SAID, DROP, { type: 'resume' }, { type: 'group', to: 'work' }, { type: 'go', stop: 'c0' }, { type: 'no' }, WAITS)
  assert.deepEqual([kept.state.open?.declined, kept.state.open?.given, kept.state.told], [['c0'], false, []])
  assert.ok(kinds(kept.effects).includes('undropped'))
})

test('an old id, an older message or a second drop changes nothing of what is under way', () => {
  const s = at(LATER, SAID).state
  for (const late of [{ ...DROP, id: 'p2' }, { ...DROP, id: 'p7' }, { ...DROP, mark: 'forget it' }] as Event[])
    assert.deepEqual(at(s, late), { state: s, effects: [] })
  const twice = at(s, DROP, DROP)
  assert.deepEqual([twice.state.open?.drop, kinds(twice.effects)], [MARK, ['dropping', 'dropping']]) // each call is told
})

test('the plan after it takes nothing of the drop, nor of the write that ends once it is open', () => {
  const next = at(LATER, SAID, DROP, WAITS, proposed(ELSEWHERE)).state
  assert.deepEqual([next.open?.id, next.open?.given, next.open?.drop, next.open?.said], ['p2', undefined, undefined, undefined])
  for (const late of [DROP, WAITS, WRITTEN, { type: 'unwritten', id: ID, text: 'why' }, { type: 'unsent', id: ID }, AGAIN] as Event[])
    assert.deepEqual(step(next, late), { state: next, effects: [] }, late.type)
})

test('a plan of the same number in another project is left as it is', () => {
  const here: Place = { folder: '/m/a', root: '/a', name: 'a' }, there: Place = { folder: '/m/b', root: '/b', name: 'b' }
  const one = at(EMPTY, { type: 'arrived', at: here }, proposed(QUIET_FILE), OK, WAITS, AGAIN, SAID, DROP).state
  const both = at(one, { type: 'arrived', at: there }, proposed(QUIET_FILE), OK, SAID).state
  const ended = stepOf(both, WAITS, here)
  assert.deepEqual(ended.state.open, both.open) // the one of the project they are in, its own OK still being written
  assert.equal(ended.state.away?.['/m/a']?.open, null)
  assert.deepEqual(ended.effects, [{ kind: 'withdrawn', id: ID }])
})

test('the session is told in the words of the picker which of the two it was', () => {
  assert.equal(approvedTold(ID), `frame-loop · proposal ${ID}: ${LABELS.approved}`)
  assert.equal(closedTold(ID), `frame-loop · proposal ${ID}: closed · nothing written`)
})
