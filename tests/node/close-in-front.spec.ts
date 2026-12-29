// A new plan held back while two others are open, and the close that can make room for it: that close steps in front of
// the plan, which comes back as the person left it; and all that must not change places. No host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { held, inFront, step } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { groupRows, isFull, rowsOf } from '../../hooks/band/view'
import type { Lens, Open, Picker } from '../../types'
import { AMEND_FILE, PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'
import type { Raw } from './fixtures'

const FULL = '2 plans are open · finish or close one of them first'
const FIRST = 'Notes are kept in a file.', STEP = 'The file is read at the start.', SECOND = 'Notes can be searched.' // open in the two
const lens = (name: string, on: boolean): Lens => ({ name, asks: `${name}?`, on })
const LENSES = [lens('scope', true), lens('security', false), lens('tests', false)]
const PLAN = { ...PIECES_FILE, id: 'plan' }
const BACK = { ...PIECES_FILE, id: 'back', plan: 'a'.repeat(16), reason: { words: 'The order changed.', about: 'add stores the tags given.' } }
const AMEND = { ...AMEND_FILE, id: 'amend', plan: BACK.plan }
const ASK = { ...PIECES_FILE, id: 'ask', kind: 'settle', holds: [], items: PIECES_FILE.items.slice(4),
  asks: [{ plan: 'a', step: 'b', state: 'unread', why: null, address: null, told: ['not reviewed'] }] }
const close = (id: string, ...about: string[]) => ({ ...BACK, id, kind: 'close', plan: undefined, reason: { words: 'It is done.', about } })
const CLOSE = close('close', FIRST)

// `show` of a plan while two others are open, and once there is room
const blocked = (raw: Raw, ...rows: string[]): Event => ({ ...proposed(raw), full: FULL, blocking: rows.length ? rows : [FIRST, STEP, SECOND], lenses: LENSES }) as Event
const free = (raw: Raw): Event => ({ ...proposed(raw), full: '', blocking: [], lenses: LENSES }) as Event
const shownAgain = { ...blocked({ ...QUIET_FILE, id: 'plan' }), type: 'reshown' } as Event // as it stands after a refused OK
const ids = (s: Picker) => held(s).join(' ')
// What the band does at its clock: the close that is to step in front read back, and set there in one step.
const ticked = (s: Picker, ...closes: Raw[]): Picker => {
  const raw = closes.find(each => each.id === inFront(s))
  assert.equal(inFront(s), raw?.id ?? '')
  return raw ? step(s, { ...proposed(raw), type: 'front' } as Event).state : s
}
const written = (id: string): Event => ({ type: 'written', id, said: 'Closed.', closing: '' })
// The plan open with a yes, a no to a check, and another lens ticked.
const marked = (from: Picker): Picker => {
  const [asks] = rowsOf(from.open!).filter(r => r.status === 'Review')
  return run([{ type: 'go', stop: asks!.id }, { type: 'yes' }, { type: 'group', to: 'checks' }, { type: 'no' }, { type: 'group', to: 'lenses' }, { type: 'go', stop: groupRows({ ...from.open!, group: 'lenses' })[1]!.id }, { type: 'tick' }], from).state
}
const marks = (o: Open | null) => ({ yes: o!.answered, no: o!.declined, lenses: o!.lenses!.filter(l => l.on).map(l => l.name) })

test('a close that can make room opens at once, and the plan it was behind comes back with its answers and ticks', () => {
  const plan = marked(run([blocked(PLAN)]).state)
  const had = marks(plan.open)
  assert.deepEqual([had.yes.length, had.no!.length, had.lenses], [1, 1, ['scope', 'security']])
  const now = ticked(run([proposed(CLOSE)], plan).state, CLOSE)
  assert.equal(ids(now), 'close plan')
  const done = step(now, written('close'))
  assert.deepEqual(done.effects.filter(fx => fx.kind === 'load'), [{ kind: 'load', id: 'plan' }])
  const back = run([free(PLAN)], done.state).state
  assert.deepEqual([ids(back), marks(back.open), isFull(back.open!), back.open!.blocking], ['plan', had, false, undefined])
})

test('a yes comes back only where the plan is the very one they read, and a no and the ticks all the same', () => {
  const plan = marked(run([blocked(PLAN)]).state), had = marks(plan.open)
  const done = step(ticked(run([proposed(CLOSE)], plan).state, CLOSE), written('close')).state
  const back = run([{ ...free(PLAN), shown: 'by another hand' } as Event], done).state
  assert.deepEqual(marks(back.open), { ...had, yes: [] })
})

test('a plan held back only as its OK is refused lets the close that waits behind it in front then', () => {
  const plan = run([free({ ...QUIET_FILE, id: 'plan' }), proposed(CLOSE)]).state
  assert.equal(inFront(plan), '')
  const refused = run([{ type: 'approve' }, { type: 'unwritten', id: 'plan', text: '', moved: true }], plan).state
  assert.equal(inFront(refused), '')
  assert.equal(ids(ticked(run([shownAgain], refused).state, CLOSE)), 'close plan')
})

test('the older of two closes comes first; with room after it the plan opens, and the other stays behind', () => {
  const second = close('second', SECOND)
  const now = ticked(run([blocked(PLAN), proposed(CLOSE), proposed(second)]).state, CLOSE, second)
  assert.equal(ids(now), 'close plan second')
  const back = run([written('close'), free(PLAN)], now).state
  assert.deepEqual([ids(back), inFront(back)], ['plan second', ''])
})

test('two closes that each end a part of what holds the plan back both come before it', () => {
  const second = close('second', STEP)
  const first = ticked(run([blocked(PLAN), proposed(CLOSE), proposed(second)]).state, CLOSE, second)
  const still = run([written('close'), blocked(PLAN, STEP, SECOND)], first).state
  assert.equal(ids(still), 'plan second')
  const next = ticked(still, second)
  assert.equal(ids(next), 'second plan')
  assert.equal(ids(run([written('second'), free(PLAN)], next).state), 'plan')
})

test('a close sent in answer to their noes comes in front once the turn ends, and the plan keeps each no', () => {
  const noes = run([{ type: 'approve' }], marked(run([blocked(PLAN)]).state))
  assert.deepEqual(noes.effects.map(fx => fx.kind), ['decline'])
  const sent = run([{ type: 'changed', text: 'No to a check.', noes: true }, proposed(CLOSE)], noes.state).state
  assert.deepEqual([ids(sent), inFront(sent)], ['plan close', '']) // while Claude answers them
  const had = marks(sent.open), now = ticked(run([{ type: 'turned' }], sent).state, CLOSE)
  assert.equal(ids(now), 'close plan')
  assert.deepEqual(marks(run([written('close'), free(PLAN)], now).state.open), had)
})

test('a close stays behind a plan that has room, and one that names nothing of what holds the plan back', () => {
  const roomy = marked(run([free(PLAN)]).state)
  const after = run([proposed(CLOSE)], roomy).state
  assert.deepEqual([after.open, inFront(after)], [roomy.open, ''])
  for (const about of ['A task of a finished plan.', PIECES_FILE.items[0]!.words]) assert.equal(inFront(run([blocked(PLAN), proposed(close('close', about))]).state), '')
})

test('nothing but such a close moves: a question, a changed check and a plan brought back stay in their order', () => {
  const second = close('second', SECOND)
  const others = run([blocked(PLAN), proposed(ASK), proposed(AMEND), proposed(BACK)]).state
  assert.equal(inFront(others), '')
  const now = ticked(run([blocked(PLAN), proposed(ASK), proposed(CLOSE), proposed(AMEND), proposed(second)]).state, CLOSE, second)
  assert.deepEqual([now.open!.id, ...now.waiting.map(w => w.id)], ['close', 'plan', 'ask', 'amend', 'second'])
})

test('nothing moves while anything of theirs on the plan is under way, and the close comes in front once that ended', () => {
  const plan = run([blocked({ ...QUIET_FILE, id: 'plan' }), proposed(CLOSE)]).state
  const kept: Event[] = [{ type: 'approve' }, { type: 'waits', id: 'plan' }]
  const noes: Event[] = [...kept, { type: 'resume' }, { type: 'again' }, { type: 'group', to: 'checks' }, { type: 'no' }, { type: 'approve' }]
  const under: [string, Event[], Event[]][] = [
    ['a line open', [{ type: 'group', to: 'checks' }, { type: 'press' }], [{ type: 'back' }]],
    ['a change', [{ type: 'changed', text: 'sorted by date' }], [{ type: 'turned' }]],
    ['closed by esc', [{ type: 'closed' }], [{ type: 'resume' }]],
    ['an OK being written', [{ type: 'approve' }], [{ type: 'unwritten', id: 'plan', text: FULL }]],
    ['an OK kept, the picker open again', [...kept, { type: 'resume' }], [{ type: 'unwritten', id: 'plan', text: FULL }]],
    ['an OK kept', kept, [{ type: 'unwritten', id: 'plan', text: FULL }]],
    ['an OK kept, asked for again', [...kept, { type: 'again' }], [{ type: 'unwritten', id: 'plan', text: FULL }]],
    ['noes that wait for a write', noes, [{ type: 'unwritten', id: 'plan', text: FULL }]],
    ['noes that wait for the plan shown again after it', [...noes, { type: 'unwritten', id: 'plan', text: '', moved: true }], [shownAgain]],
  ]
  for (const [name, events, ends] of under) {
    const busy = run(events, plan).state
    assert.equal(inFront(busy), '', name)
    assert.equal(ids(step(busy, { ...proposed(CLOSE), type: 'front' } as Event).state), 'plan close', name) // nor by one read back before
    assert.equal(inFront(run(ends, busy).state), 'close', name)
  }
})

test('what the session was told follows of an OK is told before the plan is put behind', () => {
  const plan = run([blocked({ ...QUIET_FILE, id: 'plan' }), proposed(CLOSE), { type: 'approve' }, { type: 'told' }]).state
  const refused = run([{ type: 'unwritten', id: 'plan', text: '', moved: true }], plan).state // shown again right after
  assert.equal(inFront(refused), '')
  assert.equal(inFront(run([shownAgain], refused).state), 'close')
})

test('a message from before the close came in front lets the session withdraw nothing after it', () => {
  const heard = run([blocked(PLAN), { type: 'spoke', mark: 'drop it' }, proposed(CLOSE)]).state
  const back = run([written('close'), free(PLAN)], ticked(heard, CLOSE)).state
  assert.equal(back.open!.said, undefined)
  assert.equal(step(back, { type: 'withdrawn', id: 'plan', mark: 'drop it' }).state, back)
})

test('another new plan that takes its place while it waits starts without its answers and ticks', () => {
  const now = ticked(run([proposed(CLOSE)], marked(run([blocked(PLAN)]).state)).state, CLOSE)
  const other = run([proposed({ ...PLAN, id: 'other' })], now).state
  assert.equal(ids(other), 'close other')
  const back = run([written('close'), free({ ...PLAN, id: 'other' })], other).state
  assert.deepEqual(marks(back.open), { yes: [], no: undefined, lenses: ['scope'] })
})

test('the steps asked about keep their answers where they are asked about anew behind a plan', () => {
  const asked = run([proposed(ASK), { type: 'yes' }]).state
  const had = asked.open!.answered
  assert.equal(had.length, 1)
  const again = run([proposed(PLAN), proposed({ ...ASK, id: 'ask-2' })], asked).state
  assert.deepEqual([again.open!.id, again.waiting.map(w => w.id)], ['plan', ['ask-2']])
  assert.deepEqual(run([written('plan'), proposed({ ...ASK, id: 'ask-2' })], again).state.open!.answered, had)
})

test('a close that came in front and is closed by esc stays there, and the plan does not come over it', () => {
  const aside = run([{ type: 'closed' }], ticked(run([blocked(PLAN), proposed(CLOSE)]).state, CLOSE)).state
  assert.deepEqual([ids(aside), aside.open!.aside, inFront(aside)], ['close plan', true, ''])
  assert.equal(ids(run([{ type: 'resume' }], aside).state), 'close plan')
})
