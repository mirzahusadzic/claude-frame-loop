// Words the person sends while the writer has the plan: they wait for that write to end, and go out as a change of the
// plan only where it was not written, else as a message like any other after the approval.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { approveArgs } from '../../hooks/band/frameloop'
import { changeTold, EMPTY, step, stepOf } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import type { Picker, Place } from '../../types'
import { ELSEWHERE, PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'

const ID = QUIET_FILE.id, WORDS = 'Newest first.'
const OK = { type: 'approve' } as const, AGAIN = { type: 'again' } as const, NO = { type: 'no' } as const, YES = { type: 'yes' } as const
const WAITS: Event = { type: 'waits', id: ID }, UNSENT: Event = { type: 'unsent', id: ID }
const REFUSED: Event = { type: 'unwritten', id: ID, text: 'changed after shown' }
const WRITTEN: Event = { type: 'written', id: ID, said: 'I approved the plan.', closing: 'approved' }
const at = (state: Picker, ...events: Event[]) => run(events, state)
const kinds = (effects: { kind: string }[]) => effects.map(fx => fx.kind).filter(kind => kind !== 'focus')
const SENDS: Event[] = [{ type: 'group', to: 'work' }, { type: 'press', stop: 'c0' }, { type: 'typed', text: WORDS }, { type: 'submit', text: WORDS }]
// An OK that waited is asked for again while the plan is on screen: the time a line can be sent with the writer at work.
const out = at(EMPTY, proposed(QUIET_FILE), proposed(ELSEWHERE), OK, WAITS, { type: 'resume' }, AGAIN).state
const sent = at(out, ...SENDS)
const TOLD = [`${LABELS.change} ${ID}, ${LABELS.row} “1  ${QUIET_FILE.items[0]!.words}”`, LABELS.changeTold]

test('words sent under a row wait for the write, and the picker closes on them as on any change', () => {
  assert.deepEqual(kinds(sent.effects), [])
  assert.deepEqual([sent.state.open!.sends, sent.state.open!.changed, sent.state.open!.given], [{ text: WORDS, told: TOLD }, WORDS, false])
  assert.deepEqual(at(sent.state, NO, OK, { type: 'tick' }, { type: 'move', by: 1 }), { state: sent.state, effects: [] }) // nothing newer takes their place
})

test('with nothing being written they go out at once, as they did', () => {
  const now = at(EMPTY, proposed(QUIET_FILE), ...SENDS)
  assert.deepEqual(now.effects.at(-1), { kind: 'words', text: WORDS, told: TOLD })
  assert.deepEqual([now.state.open!.sends, now.state.open!.changed], [undefined, WORDS])
})

test('nothing written, they go out as the change of that row in the very step that ends the write', () => {
  for (const end of [WAITS, REFUSED, UNSENT]) {
    const done = at(sent.state, end)
    assert.deepEqual(done.effects, [{ kind: 'words', text: WORDS, told: TOLD }], end.type)
    assert.deepEqual([done.state.open!.changed, done.state.open!.sends, !!done.state.open!.given], [WORDS, undefined, false], end.type)
    assert.deepEqual(at(done.state, WAITS, REFUSED, UNSENT, AGAIN).effects, [], end.type) // once
  }
})

// All that ends or replaces a change once it reached the session, each before these words did.
const MEANWHILE: [string, Event[]][] = [
  ['a turn of the session ends', [{ type: 'turned' }]],
  ['a line typed at the prompt never enters', [{ type: 'reopen' }]],
  ['a check ends', [{ type: 'checked' }]],
  ['a turn ends, then a no and an OK over it', [{ type: 'turned' }, { type: 'focus', stop: 'c1' }, NO, OK]],
  ['a turn ends, then more words under a row', [{ type: 'turned' }, { type: 'press', stop: 'c1' }, { type: 'typed', text: 'And export.' }, { type: 'submit', text: 'And export.' }]],
  ['a turn ends, then a line at the prompt', [{ type: 'turned' }, { type: 'changed', text: 'And export.' }]],
  ['a line at the prompt', [{ type: 'changed', text: 'And export.' }]],
]
for (const [name, events] of MEANWHILE)
  for (const [writer, from] of [['before the writer starts', sent.state], ['as it writes', at(out, { type: 'begun', id: ID, args: approveArgs(out.open!), again: true, until: 60000 }, ...SENDS).state]] as const) {
    test(`${name}, ${writer}: the words that wait stay as they were sent, and go out once however the write ends`, () => {
      const later = at(from, ...events)
      assert.deepEqual(later, { state: from, effects: [] }) // closed on them still, so nothing is asked of them meanwhile
      const refused = at(later.state, REFUSED), written = at(later.state, WRITTEN)
      assert.deepEqual(refused.effects, [{ kind: 'words', text: WORDS, told: TOLD }])
      assert.deepEqual(written.effects.at(-1), { kind: 'follow', text: WORDS })
      assert.deepEqual([refused.state.open!.changed, at(refused.state, { type: 'turned' }).state.open!.changed], [WORDS, '']) // delivered, the picker opens again as after any change
    })
  }

test('under a step asked about they wait through its check too, and the picker opens again after the one that follows them', () => {
  const ask = { ...PIECES_FILE, id: 'p6', kind: 'settle', holds: [], items: PIECES_FILE.items.slice(4), asks: [{ plan: 'a', step: 'b', state: 'unread', why: null, address: null, told: ['failed · It keeps no order.'] }] }
  const shown = run([proposed(ask)]).state, stop = shown.open!.cursor, asked = { type: 'waits', id: 'p6' } as Event
  const writing = at(at(shown, YES, OK, asked, { type: 'resume' }, AGAIN).state, { type: 'press', stop }, { type: 'submit', text: WORDS })
  assert.deepEqual([kinds(writing.effects), writing.state.open!.changed], [[], WORDS])
  const checked = at(writing.state, { type: 'turned' }, { type: 'checked' })
  assert.deepEqual(checked, { state: writing.state, effects: [] })
  const ended = at(checked.state, { type: 'unwritten', id: 'p6', text: 'changed after shown' })
  assert.deepEqual([kinds(ended.effects), ended.state.open!.changed, at(ended.state, { type: 'checked' }).state.open!.changed], [['words'], WORDS, ''])
})

test('written first, they follow the approval whole, as no change of anything', () => {
  const done = at(sent.state, WRITTEN)
  assert.deepEqual(kinds(done.effects), ['load', 'submit', 'follow'])
  assert.deepEqual(done.effects.at(-1), { kind: 'follow', text: WORDS })
  const next = at(done.state, proposed(ELSEWHERE)).state
  assert.deepEqual([next.open!.id, next.open!.sends, next.open!.changed], ['p2', undefined, '']) // no change of the plan behind it
  for (const late of [WAITS, REFUSED, UNSENT, WRITTEN]) assert.deepEqual(step(next, late), { state: next, effects: [] }, late.type)
})

test('they take the place of a no that waited, as the newest', () => {
  const both = at(out, { type: 'group', to: 'work' }, { type: 'focus', stop: 'c1' }, NO, OK, { type: 'press', stop: 'c0' }, { type: 'submit', text: WORDS })
  assert.deepEqual([kinds(both.effects), kinds(at(both.state, REFUSED).effects), kinds(at(both.state, WRITTEN).effects)], [[], ['words'], ['load', 'submit', 'follow']])
})

test('where the plan was built again, or has nothing left to approve, their words still go out', () => {
  const moved = at(sent.state, { ...REFUSED, moved: true } as Event)
  assert.deepEqual(moved.effects, [])
  const anew = at(moved.state, { ...proposed({ ...QUIET_FILE, id: 'p8' }), was: ID } as Event)
  assert.deepEqual([anew.state.open!.id, anew.state.open!.changed, anew.effects.at(-1)], ['p8', WORDS, { kind: 'words', text: WORDS, told: TOLD }])
  const gone = at(moved.state, { type: 'lost', id: ID, why: 'nothing left' })
  assert.deepEqual([gone.state.open, gone.effects.at(-1)], [null, { kind: 'follow', text: WORDS }])
})

test('a write that ends for another plan moves none of them, nor one of the same number in another project', () => {
  for (const other of [{ ...WAITS, id: 'p2' }, { ...REFUSED, id: 'p2' }, { ...WRITTEN, id: 'p2' }] as Event[])
    assert.deepEqual(at(sent.state, other), { state: sent.state, effects: [] }, other.type)
  const here: Place = { folder: '/m/a', root: '/a', name: 'a' }, there: Place = { folder: '/m/b', root: '/b', name: 'b' }
  const one = at(EMPTY, { type: 'arrived', at: here }, proposed(QUIET_FILE), OK, WAITS, { type: 'resume' }, AGAIN, ...SENDS).state
  const both = at(one, { type: 'arrived', at: there }, proposed(QUIET_FILE)).state
  const ended = stepOf(both, WRITTEN, here)
  assert.deepEqual([ended.state.open, kinds(ended.effects)], [both.open, ['submit', 'follow']])
})

test('under a step asked about they go to the session as a message, with that step', () => {
  const ask = { ...PIECES_FILE, id: 'p6', kind: 'settle', holds: [], items: PIECES_FILE.items.slice(4), asks: [{ plan: 'a', step: 'b', state: 'unread', why: null, address: null, told: ['failed · It keeps no order.'] }] }
  const shown = run([proposed(ask)]).state, stop = shown.open!.cursor
  const now = at(shown, { type: 'press', stop }, { type: 'submit', text: WORDS })
  const told = changeTold({ ...shown.open!, changing: stop })
  assert.deepEqual(now.effects.at(-1), { kind: 'words', text: WORDS, told, asks: true })
})
