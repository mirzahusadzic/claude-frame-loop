// An OK given while a command runs waits for that command, and is for the very plan it was pressed on: a plan, a
// command or a step asked about that changed meanwhile opens the picker again and is approved by a new OK alone.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { paneKey, stands } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { plain, screen } from '../../hooks/band/view'
import type { Picker } from '../../types'
import { proposed, QUIET_FILE, run } from './fixtures'

const OK = { type: 'approve' } as const, AGAIN = { type: 'again' } as const, YES = { type: 'yes' } as const
const WHY = 'frame-loop: approve · nothing written · proposal p3 changed after shown · shown again'
const at = (state: Picker, ...events: Event[]) => run(events, state)
const asShown = (file: { id: string }, shown = `shown-${file.id}`) => ({ ...proposed(file), type: 'reshown', shown }) as Event
// The digests each approval asked for names, in order.
const askedFor = (effects: ReturnType<typeof run>['effects']) =>
  effects.flatMap(fx => (fx.kind === 'approve' ? [fx.args[fx.args.indexOf('--shown') + 1]] : []))
const waiting = (file: { id: string }, ...yes: Event[]) => at(run([proposed(file)]).state, ...yes, OK, { type: 'waits', id: file.id }).state
const kept = waiting(QUIET_FILE)

const command = (to: string) => ({ ...QUIET_FILE, holds: QUIET_FILE.holds.map((h, n) => (n ? h : { ...h, command: to })) })
const OTHER = command('rm -r notes')

test('an OK that waits is kept with the plan it was pressed on', () => {
  assert.deepEqual([kept.open?.given, kept.open?.aside, kept.open?.shown], [true, true, 'shown-p3'])
  assert.deepEqual(askedFor(at(kept, AGAIN).effects), ['shown-p3'])
})

test('a plan whose command changed under the same number is never asked for by that OK', () => {
  assert.ok(!askedFor(at(kept, asShown(OTHER, 'other'), AGAIN).effects).includes('other'))
  const seen = at(kept, asShown(OTHER, 'other'))
  assert.deepEqual(askedFor(seen.effects), ['shown-p3']) // the writer is asked at once, and refuses what is there now
  assert.deepEqual(askedFor(at(seen.state, { type: 'waits', id: 'p3' }, AGAIN).effects), ['shown-p3'])
})

test('it opens again with why, shows the plan as it is now, and only a new OK builds that', () => {
  const back = at(kept, asShown(OTHER, 'other'), { type: 'unwritten', id: 'p3', text: WHY }).state
  assert.deepEqual([back.open?.given, back.open?.aside, back.open?.failed], [false, false, WHY])
  const now = at(back, asShown(OTHER, 'other')).state
  assert.deepEqual([now.open?.given, now.open?.aside, now.open?.shown, now.open?.failed], [false, false, 'other', WHY])
  assert.deepEqual(at(now, AGAIN, AGAIN).effects, [])
  assert.deepEqual(askedFor(at(now, OK).effects), ['other'])
})

test('one that changed while it was being written opens again the same way', () => {
  const during = at(kept, AGAIN).state
  assert.deepEqual(at(during, asShown(OTHER, 'other')), { state: during, effects: [] }) // one write at a time
  const back = at(during, { type: 'unwritten', id: 'p3', text: WHY }, asShown(OTHER, 'other')).state
  assert.deepEqual([back.open?.given, back.open?.aside, at(back, AGAIN).effects], [false, false, []])
})

test('while it is asked for again, each key of theirs is taken, and a no then takes it back for good', () => {
  const open = at(kept, { type: 'resume' }).state, asked = at(open, AGAIN).state // the writer has it, for as long as it takes
  const drawn = (s: Picker) => plain(screen(s.open!, 78, 'notes', '', false, true)).join('\n')
  assert.equal(drawn(asked), drawn(open)) // nothing on screen moves with each try
  for (const [key, event] of [['2', { type: 'group', to: 'work' }], ['n', { type: 'no' }]] as const) assert.deepEqual(paneKey(asked, key), event)
  const no = at(asked, { type: 'group', to: 'work' }, { type: 'go', stop: 'c0' }, { type: 'no' }).state
  assert.deepEqual([no.open?.given, no.open?.declined], [false, ['c0']])
  for (const answer of [{ type: 'waits', id: 'p3' }, { type: 'unwritten', id: 'p3', text: WHY }] as Event[]) {
    const back = at(no, answer).state // what was asked before the no answers nothing any more
    assert.deepEqual([back.open?.given, back.open?.declined, back.open?.failed, back.open?.aside], [false, ['c0'], '', false])
    assert.deepEqual(at(back, AGAIN).effects, [])
  }
  const said = at(asked, { type: 'changed', text: 'Keep the notes by day.' }, { type: 'waits', id: 'p3' }).state // nor does it outlive a change
  assert.deepEqual([said.open?.given, said.open?.changed], [false, 'Keep the notes by day.'])
  const anew = at(no, { type: 'yes' }, OK) // a new OK while the old one is still out is an OK of its own
  assert.deepEqual([askedFor(anew.effects), anew.state.open?.writing], [['shown-p3'], true])
  const late = at(anew.state, { type: 'waits', id: 'p3' }).state
  assert.deepEqual([late.open?.writing, late.open?.given], [true, false])
  assert.deepEqual([at(late, { type: 'waits', id: 'p3' }).state.open?.given], [true])
})

test('an attempt goes to the writer only while the OK it was made for stands', () => {
  const open = at(kept, { type: 'resume' }).state, tried = at(open, AGAIN), late = { id: 'p3', again: true } as const
  assert.deepEqual(tried.effects.map(fx => fx.kind === 'approve' && fx.again), [true])
  assert.equal(stands(tried.state.open, late), true)
  const no = at(tried.state, { type: 'group', to: 'work' }, { type: 'go', stop: 'c0' }, { type: 'no' }).state
  assert.equal(stands(no.open, late), false)
  const anew = at(no, { type: 'yes' }, OK) // their new OK is an attempt of its own, and brings the old one back to nothing
  assert.deepEqual([stands(anew.state.open, late), stands(anew.state.open, { id: 'p3' }), stands(null, late)], [false, true, false])
  const after = at(anew.state, { type: 'unsent', id: 'p3' }).state
  assert.deepEqual([after.open?.writing, after.open?.given], [true, false])
  assert.deepEqual(at(no, { type: 'unsent', id: 'p3' }).state.open?.given, false)
})

test('a plan shown again as it was keeps the OK, however often it is asked for', () => {
  const same = at(kept, asShown(QUIET_FILE), asShown(QUIET_FILE))
  assert.deepEqual([same.state.open?.given, same.effects], [true, []])
  assert.deepEqual(askedFor(at(same.state, AGAIN, { type: 'waits', id: 'p3' }, AGAIN).effects), ['shown-p3', 'shown-p3'])
})

test('another plan in its place takes no OK from it', () => {
  const next = at(kept, proposed({ ...QUIET_FILE, id: 'p9' })).state
  assert.deepEqual([next.open?.id, next.open?.given ?? false, next.open?.aside], ['p9', false, false])
  assert.deepEqual(at(next, AGAIN).effects, [])
})

const step = {
  words: 'Notes keep their order as they come.', of: 'Notes stay in order.', narrows: null, owner: 'work', predicts: 'fulfilled',
  step: { maker: 'ledger', lines: ['Notes keep their order as they come.'] }, ledger: { step: 1, rests: [], parts: [] },
  ask: 'Keep this row as it stands, closed by you?',
}
// The same step asked about at another state of its work, under a number of its own as each new ask has: the person
// reads the same row.
const ask = (id: string, address: string) => ({
  id, kind: 'settle', place: '', title: 'settle', reason: null, items: [step], holds: [],
  asks: [{ plan: 'a', step: 'b', state: 'failed', why: null, address, told: ['failed · It keeps their order.'] }],
})

test('a step asked about again in another state takes a new OK, with the answer still there', () => {
  const before = waiting(ask('4', 'a1'), YES)
  assert.deepEqual([before.open?.given, before.open?.answered.length], [true, 1])
  const now = at(before, proposed(ask('5', 'a2'))).state
  assert.deepEqual([now.open?.id, now.open?.given ?? false, now.open?.aside, now.open?.answered.length], ['5', false, false, 1])
  assert.deepEqual(at(now, AGAIN).effects, [])
  assert.deepEqual(askedFor(at(now, OK).effects), ['shown-5'])
})

test('one closed by esc with no OK stays closed where it asks nothing they had not seen', () => {
  const closed = at(run([proposed(ask('4', 'a1'))]).state, YES, { type: 'closed' }).state
  assert.equal(at(closed, proposed(ask('5', 'a2'))).state.open?.aside, true)
})
