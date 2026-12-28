// An OK that gave no answer in its time: nobody knows whether the plan is approved until what was saved of it is found, so
// it is told neither as refused nor as approved, and what the person sent meanwhile waits for that, their words but a while.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { approveArgs, isUnsure, lostOf } from '../../hooks/band/frameloop'
import { EMPTY, isWriting, pickerLine, pickerTold, step, stepOf } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import { paneScreen } from '../../hooks/band/view'
import type { Picker, Place } from '../../types'
import { ELSEWHERE, PIECES_FILE, proposed, QUIET_FILE, run, THIRD } from './fixtures'

const ID = QUIET_FILE.id, WORDS = 'Newest first.', UNTIL = 60000
const OK = { type: 'approve' } as const, AGAIN = { type: 'again' } as const, NO = { type: 'no' } as const, TOLD = { type: 'told' } as const
const WAITS: Event = { type: 'waits', id: ID }
const LATE: Event = { type: 'late', id: ID, until: UNTIL }
const NOTICE = 'frame-loop: approve · no answer within 90 seconds'
const UNSETTLED: Event = { type: 'unsettled', id: ID, until: UNTIL, said: NOTICE }
const NOTHING = 'frame-loop: approve · nothing written · timed out'
const UNWRITTEN: Event = { type: 'unwritten', id: ID, text: NOTHING }
const APPROVED = 'I approved the plan.'
const WRITTEN: Event = { type: 'written', id: ID, said: APPROVED, closing: 'approved' }
const at = (state: Picker, ...events: Event[]) => run(events, state)
const kinds = (effects: { kind: string }[]) => effects.map(fx => fx.kind).filter(kind => kind !== 'focus')
const begun = (s: Picker, until = UNTIL): Event => ({ type: 'begun', id: s.open!.id, args: approveArgs(s.open!), until, ...(s.open!.again ? { again: true as const } : {}) })
const drawn = (s: Picker): string => paneScreen(s.open!, 100, 40, 'notes', '', false, true).lines.map(line => line.segs.map(seg => seg.text).join('')).join('\n')

const pressed = at(EMPTY, proposed(QUIET_FILE), proposed(ELSEWHERE), OK).state
const first = at(pressed, begun(pressed), LATE).state // at their OK
const out = at(pressed, WAITS, { type: 'resume' }, AGAIN).state
const kept = at(out, begun(out), LATE).state // at one that waited, tried again with the plan on screen
const NOES: Event[] = [{ type: 'group', to: 'work' }, { type: 'focus', stop: 'c1' }, NO, OK]
const SENDS: Event[] = [{ type: 'group', to: 'work' }, { type: 'press', stop: 'c0' }, { type: 'typed', text: WORDS }, { type: 'submit', text: WORDS }]
const ROW = `${LABELS.change} ${ID}, ${LABELS.row} “1  ${QUIET_FILE.items[0]!.words}”`

test('a run that left no answer of its own leaves nobody knowing, and one that never started wrote nothing', () => {
  const ran = (stdout: string, exitCode: number, stderr = '') => ({ stdout, exitCode, stderr })
  const unknown = [
    lostOf(new Error('aborted: still running after 60000ms'), 60000, 60000), ran('', 0), ran('{"written": [', 0), ran('', 137), ran('', 1, 'Killed: 9'),
    ran('{"said": "frame-loop: command · KeyError", "broke": true}', 1),
  ]
  const known = [
    lostOf(new Error('spawn ENOENT'), 12, 60000), ran('', 1), ran('{"written": [], "approved": 0, "said": "changed after shown"}', 1),
    ran('{"written": [], "approved": 0, "said": "a Bash call is out", "busy": true}', 1), ran('{"written": [".frame/frame.json"], "approved": 2, "said": "I approved."}', 0), ran('{"said": "git failed"}', 1),
  ]
  assert.deepEqual([unknown.map(isUnsure), known.map(isUnsure)], [unknown.map(() => true), known.map(() => false)])
})

test('the time an OK has is one on both sides', () => {
  const band = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8')
  const writer = readFileSync(new URL('../../frameloop/proposal.py', import.meta.url), 'utf-8')
  assert.equal(Number(/^const OK_MS = (\d+)$/m.exec(band)![1]) / 1000, Number(/^OK_SECONDS = (\d+)/m.exec(writer)![1]))
})

test('the writer begins on an OK that stands alone, and on none while an earlier one is not settled', () => {
  assert.deepEqual(at(pressed, begun(pressed)).state.open!.tried, { until: UNTIL, args: approveArgs(pressed.open!) })
  const back = at(out, { type: 'group', to: 'work' }, NO).state
  for (const s of [back, first, kept]) assert.equal(at(s, begun(s, 99)).state, s)
  assert.deepEqual(at(first, { type: 'unsent', id: ID }), { state: first, effects: [] }) // the end of such a one is none of the earlier
})

test('until it is known OK says it is being written, builds nothing more, and nothing asks for it again', () => {
  for (const s of [first, kept]) {
    assert.equal(isWriting(s.open!), true)
    assert.equal(drawn(s).includes(LABELS.writing), true)
    for (const never of [LABELS.okGiven, LABELS.ok, NOTHING]) assert.equal(drawn(s).includes(never), false, never)
    assert.deepEqual([kinds(at(s, OK).effects), kinds(at(s, AGAIN).effects)], [[], []])
  }
})

test('an OK pressed again while the first was out is that same one, given still', () => {
  const two = at(out, begun(out), { type: 'group', to: 'work' }, NO, { type: 'yes' }, OK)
  assert.deepEqual(kinds(two.effects), ['approve'])
  const s = at(two.state, LATE).state
  assert.deepEqual([s.open!.writing, s.open!.given, isWriting(s.open!)], [false, true, true])
  assert.equal(at(s, UNWRITTEN).state.open!.failed, NOTHING)
})

test('found written, it is told as approved, and a no sent meanwhile never goes', () => {
  for (const s of [first, kept]) {
    const sent = at(s, ...NOES)
    assert.deepEqual([kinds(sent.effects), sent.state.open!.sends], [[], 'noes'])
    assert.equal(drawn(sent.state).includes(LABELS.writing), true)
    const done = at(sent.state, WRITTEN)
    assert.deepEqual([kinds(done.effects), done.state.open], [['load', 'submit'], null])
    assert.equal((done.effects.at(-1) as { text: string }).text.split('\n')[0], APPROVED)
  }
})

test('found not written, the no goes then, once', () => {
  for (const s of [first, kept]) {
    const done = at(at(s, ...NOES).state, UNWRITTEN)
    assert.deepEqual([kinds(done.effects), isWriting(done.state.open!), done.state.open!.tried], [['decline'], false, undefined])
    assert.deepEqual(at(done.state, UNWRITTEN, LATE, UNSETTLED).effects, [])
  }
})

test('found not written with nothing sent, the picker says so under OK, and no message goes', () => {
  for (const s of [first, kept]) {
    const done = at(s, UNWRITTEN)
    assert.deepEqual([kinds(done.effects), done.state.open!.failed, !!done.state.open!.given, done.state.open!.aside], [[], NOTHING, false, false])
    assert.equal(drawn(done.state).includes(LABELS.ok), true)
  }
})

test('unknown for longer, the session is told that alone, once, with no approval and no no', () => {
  for (const s of [first, kept, at(first, ...NOES).state]) {
    const told = at(s, UNSETTLED)
    assert.deepEqual(told.effects, [{ kind: 'submit', text: NOTICE }])
    assert.deepEqual(at(told.state, UNSETTLED).effects, [])
    assert.equal(isWriting(told.state.open!), true)
    assert.deepEqual(pickerTold(told.state), [`${LABELS.pickerNow} ${LABELS.pickerHolds} ${ID} · ${LABELS.writing} · ${LABELS.pickerWaiting} ${ELSEWHERE.id}`, LABELS.unknownTold])
  }
})

test('known after all, the session is told it: approved, not written, or their no', () => {
  const told = at(first, UNSETTLED, TOLD).state
  assert.equal(told.open!.follows, true)
  assert.deepEqual(kinds(at(told, WRITTEN).effects), ['load', 'submit'])
  const not = at(told, UNWRITTEN)
  assert.deepEqual(not.effects, [{ kind: 'submit', text: NOTHING }])
  assert.deepEqual(pickerTold(not.state).slice(-1), [LABELS.unapprovedTold])
  assert.deepEqual(at(not.state, TOLD, UNWRITTEN).effects, []) // once
  const declined = at(told, ...NOES, UNWRITTEN)
  assert.deepEqual(kinds(declined.effects), ['decline'])
})

test('one told by a message of theirs meanwhile that the result follows is told no second time that nobody knows, and the result', () => {
  const asked = at(first, TOLD).state
  assert.deepEqual(at(asked, UNSETTLED).effects, [])
  assert.deepEqual(at(asked, UNSETTLED, UNWRITTEN).effects, [{ kind: 'submit', text: NOTHING }])
  const refused = at(at(out, begun(out), TOLD).state, { type: 'unwritten', id: ID, text: 'changed after shown' }) // an ordinary refusal too
  assert.deepEqual(refused.effects, [{ kind: 'submit', text: 'changed after shown' }])
  const waits = at(at(out, begun(out), TOLD).state, WAITS) // asked for again soon, so it follows still
  assert.deepEqual([waits.effects, waits.state.open!.follows], [[], true])
})

test('where the plan as it stands comes right after, the result is told with that, once', () => {
  const told = at(first, UNSETTLED, TOLD).state
  const moved = at(told, { ...UNWRITTEN, moved: true } as Event)
  assert.deepEqual(moved.effects, [])
  assert.deepEqual(kinds(at(moved.state, { ...proposed({ ...QUIET_FILE, id: 'p8' }), was: ID } as Event).effects), ['replaced', 'submit'])
  assert.deepEqual(kinds(at(moved.state, { type: 'lost', id: ID, why: 'nothing left' }).effects), ['load', 'submit'])
  assert.deepEqual(kinds(at(moved.state, proposed(THIRD)).effects), []) // another plan's coming is no end of it
})

test('words under a row wait for the result, and go whole with the note once nobody knows for longer', () => {
  const sent = at(kept, ...SENDS)
  assert.deepEqual([kinds(sent.effects), sent.state.open!.sends], [[], { text: WORDS, told: [ROW, LABELS.changeTold] }])
  const told = at(sent.state, UNSETTLED)
  assert.deepEqual(told.effects, [{ kind: 'words', text: WORDS, told: [ROW] }]) // and not that it is open to a change
  assert.deepEqual([told.state.open!.sends, told.state.open!.changed], [undefined, WORDS])
  const later = at(told.state, TOLD, { type: 'turned' }, ...SENDS)
  assert.deepEqual(later.effects.filter(fx => fx.kind !== 'focus'), [{ kind: 'words', text: WORDS, told: [ROW] }]) // and later ones at once
  assert.deepEqual(kinds(at(later.state, WRITTEN).effects), ['load', 'submit']) // which never go twice
  assert.deepEqual(at(later.state, UNWRITTEN).effects, [{ kind: 'submit', text: NOTHING }])
})

test('words whose result is known before that go as after any write', () => {
  const sent = at(kept, ...SENDS).state
  assert.deepEqual(kinds(at(sent, WRITTEN).effects), ['load', 'submit', 'follow'])
  assert.deepEqual(at(sent, UNWRITTEN).effects, [{ kind: 'words', text: WORDS, told: [ROW, LABELS.changeTold] }])
})

test('a plan they asked to drop meanwhile is closed only once the result is known, and not where it is approved', () => {
  const asked = at(first, { type: 'spoke', mark: 'm' }, { type: 'withdrawn', id: ID, mark: 'm' })
  assert.deepEqual(kinds(asked.effects), ['dropping'])
  const unknown = at(asked.state, UNSETTLED, TOLD)
  assert.equal(unknown.state.open!.id, ID)
  const dropped = at(unknown.state, UNWRITTEN)
  assert.deepEqual([kinds(dropped.effects), dropped.state.open], [['withdrawn', 'load', 'submit'], null])
  assert.deepEqual(kinds(at(unknown.state, WRITTEN).effects), ['undropped', 'load', 'submit'])
})

test('steps asked about are never told as unknown, as the session knows nothing of them before', () => {
  const ask = { ...PIECES_FILE, id: 'p6', kind: 'settle', holds: [], items: PIECES_FILE.items.slice(4), asks: [{ plan: 'a', step: 'b', state: 'unread', why: null, address: null, told: ['failed · It keeps no order.'] }] }
  const shown = run([proposed(ask), { type: 'yes' }, OK]).state
  const s = at(shown, begun(shown), { type: 'late', id: 'p6', until: UNTIL })
  const told = at(s.state, { ...UNSETTLED, id: 'p6' } as Event, TOLD)
  assert.deepEqual([kinds(told.effects), pickerTold(told.state), !!told.state.open!.follows], [[], [], false])
  assert.equal(at(told.state, { ...UNWRITTEN, id: 'p6' } as Event).state.open!.failed, NOTHING)
})

test('what is told of another plan, another try or another project moves nothing', () => {
  for (const other of [{ ...LATE, until: 1 }, { ...LATE, id: 'p2' }, { ...UNSETTLED, until: 1 }, { ...UNSETTLED, id: 'p2' }] as Event[])
    assert.deepEqual(step(first, other), { state: first, effects: [] }, JSON.stringify(other))
  assert.deepEqual(step(pressed, UNSETTLED), { state: pressed, effects: [] }) // nor of one that did answer
  const here: Place = { folder: '/m/a', root: '/a', name: 'a' }, there: Place = { folder: '/m/b', root: '/b', name: 'b' }
  const one = at(EMPTY, { type: 'arrived', at: here }, proposed(QUIET_FILE), OK).state
  const both = at(at(one, begun(one), LATE).state, { type: 'arrived', at: there }, proposed(QUIET_FILE)).state
  const ended = stepOf(both, WRITTEN, here)
  assert.deepEqual([ended.state.open, kinds(ended.effects)], [both.open, ['submit']])
})

test('beside any message the picker is told as being written while it is, and as open once it is not', () => {
  assert.equal(pickerLine(pressed).startsWith(`${LABELS.pickerHolds} ${ID} · ${LABELS.writing}`), true)
  assert.deepEqual(pickerTold(pressed).slice(-1), [LABELS.unknownTold])
  assert.deepEqual(pickerTold(at(pressed, WAITS).state).slice(-1), [LABELS.unapprovedTold])
})
