// A no to all that is new in a proposal: nothing of it is left to approve, so it leaves the picker where an addition is
// to settle, with the no or once a check finds the first. Left there, it would count as waiting for the person, and that
// addition would be kept back for it.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { closedTold, EMPTY, held, pickerLine, pickerTold, refusedIn, step } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import { rowsOf, turnedDown } from '../../hooks/band/view'
import type { Event } from '../../hooks/band/picker'
import type { Lens, Open, Stands } from '../../types'
import { AMEND_FILE, AMEND_TWO, ELSEWHERE, opened, PIECES_FILE, proposed, QUIET_FILE, read, run, THIRD } from './fixtures'

const COUNTS = { new: [0, 0], revised: [0, 0], carried: [0, 0] } as { new: [number, number]; revised: [number, number]; carried: [number, number] }
const WHOLE: Stands = { items: [0, 1, 2, 3, 4], parts: [[2, 0], [2, 1], [2, 2], [3, 0], [4, 0]], holds: [0, 1] }
const less = (gone: Partial<Stands>): Stands => ({
  items: WHOLE.items.filter(n => !gone.items?.includes(n)), holds: WHOLE.holds.filter(n => !gone.holds?.includes(n)),
  parts: WHOLE.parts.filter(([n, j]) => !gone.parts?.some(([a, b]) => a === n && b === j)),
})
// The plan laid out again, all of it in the frame but what is named as new, with the noes the person gave.
const again = (fresh: Partial<Stands>, declined: string[], more: Partial<Open> = {}): Open =>
  ({ ...opened(PIECES_FILE), revision: { before: [], counts: COUNTS, stands: less(fresh) }, declined, ...more })
const as = (raw: typeof PIECES_FILE, declined: string[], more: Partial<Open> = {}): Open => ({ ...opened(raw), declined, ...more })

test('a plan laid out again is turned down by a no to its one new question, and by none of its other rows', () => {
  const question = { parts: [[2, 0]] } as Partial<Stands>
  assert.equal(turnedDown(again(question, ['c2p0'])), true)
  assert.equal(turnedDown(again(question, [])), false) // no no of theirs
  assert.equal(turnedDown(again(question, ['c2p2'])), false) // to a row that stands already
  for (const other of [{ items: [3], parts: [[3, 0]] }, { parts: [[3, 0]] }, { holds: [0] }, { holds: [1] }] as Partial<Stands>[])
    assert.equal(turnedDown(again({ ...other, parts: [[2, 0], ...(other.parts ?? [])] }, ['c2p0'])), false, JSON.stringify(other))
})

test('a new step goes with the no to all it holds, to itself, or to the task it is for', () => {
  const step3 = { items: [3], parts: [[3, 0]] } as Partial<Stands>
  for (const no of ['c3p0', 'w3']) assert.equal(turnedDown(again(step3, [no])), true, no)
  assert.equal(turnedDown(again(step3, ['c1'])), false) // a no to a task they approved before is a wish about that one
  const task1 = { items: [1, 3], parts: [[3, 0]] } as Partial<Stands>
  assert.deepEqual([['c1'], ['c3p0']].map(declined => turnedDown(again(task1, declined))), [true, false])
  const step2 = { items: [2], parts: [[2, 0], [2, 1], [2, 2]], holds: [0] } as Partial<Stands>
  assert.equal(turnedDown(again(step2, ['c2p0', 'c2p2'])), false) // what nobody asked them about is left of it, and its command
  assert.equal(turnedDown(again(step2, ['c2p0', 'c2p1', 'c2p2'])), false)
  assert.equal(turnedDown(again(step2, ['c2p0', 'c2p1', 'c2p2', 'h0'])), true)
  assert.equal(turnedDown(again(step2, ['w2'])), true) // its command goes with it
})

test('a step for two tasks goes with a no to both alone', () => {
  const both = again({ items: [0, 1, 3], parts: [[3, 0]] }, [])
  both.proposal.items[3]!.under = ['UP1', 'UP2']
  assert.deepEqual([['c0', 'c3p0'], ['c0'], ['c1'], ['c0', 'c1']].map(declined => turnedDown({ ...both, declined })), [false, false, false, true])
  const kept = again({ items: [0, 3], parts: [[3, 0]] }, ['c0']) // one of the two tasks stands, and the step is for it too
  kept.proposal.items[3]!.under = ['UP1', 'UP2']
  assert.equal(turnedDown(kept), false)
})

test('a changed check and the rows a plan would leave out are new in it too', () => {
  assert.deepEqual([['h0'], ['h1']].map(declined => turnedDown(again({ holds: [0] }, declined))), [true, false])
  assert.equal(turnedDown(again({ holds: [1] }, ['h1'])), true) // a path rule
  const leaves = { leaves: ['Notes carry a time.'] }
  assert.equal(turnedDown(again({ parts: [[2, 0]] }, ['c2p0'], leaves)), false)
  assert.equal(turnedDown(again({ parts: [[2, 0]] }, ['c2p0', 'l0'], leaves)), true)
})

test('a task the plan would close as it stands is a change as well, until they say no to that too', () => {
  const closing = again({ parts: [[2, 0]] }, [])
  closing.proposal.items[0]!.ask = 'Keep this row as it stands, closed by you?'
  closing.proposal.items[4]!.ask = 'Nothing you asked for rests under this row, so it is extra. Keep it?' // one they kept before
  assert.deepEqual([['c2p0'], ['c2p0', 'c0']].map(declined => turnedDown({ ...closing, declined })), [false, true])
})

test('a new plan is turned down by a no to each task and extra, whatever path rule it has', () => {
  assert.equal(turnedDown(as(PIECES_FILE, ['c0', 'c1', 'c4'])), true)
  for (const left of [['c0', 'c1'], ['c0', 'c4'], ['c1', 'c4']]) assert.equal(turnedDown(as(PIECES_FILE, left)), false, left.join())
  assert.equal(turnedDown(as(PIECES_FILE, ['w2', 'w3', 'c4'])), false) // the tasks stand, as the person keeps them
})

test('a risk alone keeps none, and words of theirs no task does keep it', () => {
  const risky = as(PIECES_FILE, ['c0', 'c1'])
  risky.proposal.items[4]!.parts[0]!.kind = 'risk'
  assert.equal(turnedDown(risky), true)
  const wish = again({ parts: [[2, 0]] }, ['c2p0'])
  wish.proposal.found = [{ lid: 'F1', words: 'Let me rename a tag.', declared: true, rested: false, paths: [] }]
  assert.deepEqual([wish, { ...wish, declined: ['c2p0', 'y0'] }].map(turnedDown), [true, false])
})

test('a no to what they approved before, or to how a row is checked, keeps it, and so does a tick of theirs on a lens', () => {
  const question = { parts: [[2, 0]] } as Partial<Stands>
  for (const wish of ['c0', 'c4', 'w2', 'c2p2', 'h0', 'h1']) assert.equal(turnedDown(again(question, ['c2p0', wish])), false, wish)
  const read_ = again(question, ['c2p0'])
  read_.proposal.items[2]!.parts[0]!.kind = 'read'
  assert.equal(turnedDown(read_), false)
  assert.equal(turnedDown(again(question, ['c2p0'], { lensed: true })), false)
})

test('a split, a changed check by an amend and a close are turned down by their own rows, and steps asked about never', () => {
  const split = as(PIECES_FILE, ['s0'])
  split.proposal = { ...split.proposal, split: 'The list and its viewer.' }
  assert.deepEqual([split, { ...split, declined: ['c0', 'c1', 'c4'] }].map(turnedDown), [true, false])
  const amend = (raw: unknown, declined: string[]) => turnedDown(as(raw as typeof PIECES_FILE, declined))
  assert.deepEqual([amend(AMEND_FILE, ['c0']), amend(AMEND_TWO, ['c0']), amend(AMEND_TWO, ['c0', 'c1'])], [true, false, true])
  const close = { ...read(QUIET_FILE), kind: 'close' }
  close.items = close.items.slice(0, 2)
  const closing = (declined: string[]) => turnedDown({ ...opened(QUIET_FILE), proposal: { ...close, holds: [] }, declined })
  assert.deepEqual([closing(['c0']), closing(['c0', 'c1'])], [false, true])
  assert.equal(turnedDown({ ...as(PIECES_FILE, ['c0', 'c1', 'c4']), proposal: { ...read(PIECES_FILE), kind: 'settle', asks: [] } as never }), false)
})

test('a plan whose look before this release said nothing of what stands is kept', () => {
  assert.equal(turnedDown({ ...again({}, ['c2p0']), revision: { before: [], counts: COUNTS } }), false)
})

const OPEN = run([proposed(PIECES_FILE), proposed(ELSEWHERE), proposed(THIRD)]).state
const ALL = ['c0', 'c1', 'c4'], AGAIN = { ...PIECES_FILE, id: 'p10' }
const LENSES: Lens[] = [{ name: 'scope', asks: 'is each row so?', on: true }, { name: 'security', asks: 'is anything unsafe?', on: false }]
const marked = (declined: string[], more: Partial<Open> = {}) => ({ ...OPEN, open: { ...OPEN.open!, declined, ...more } })
// Their noes on the way to Claude: with them where an addition is to settle as they go out, else once those are out.
const noes = (declined: string[], over?: true) => step(marked(declined), { type: 'changed', text: 'No to these rows:', noes: true, ...(over ? { over } : {}) }).state
const out = (declined: string[]) => step(noes(declined), { type: 'over', id: 'p9' }).state

test('beside an addition to settle it counts as held no more from the no on, and leaves once that is out', () => {
  const sent = noes(ALL, true)
  assert.deepEqual([sent.open!.over, held(sent), pickerLine(sent)], [true, ['p2', 'p4'], `${LABELS.pickerHolds} p2 · ${LABELS.counts.open} · ${LABELS.pickerWaiting} p4`])
  const gone = step(sent, { type: 'over', id: 'p9' })
  assert.deepEqual([gone.state.open, held(gone.state), gone.state.told, gone.effects], [null, ['p2', 'p4'], [], [{ kind: 'load', id: 'p2' }]])
  assert.deepEqual(step(sent, { type: 'over', id: 'p2' }), { state: sent, effects: [] }) // of no other plan
  const alone = step({ ...EMPTY, open: { ...opened(PIECES_FILE), declined: ALL }, ever: true }, { type: 'changed', text: 'No', noes: true, over: true }).state
  assert.deepEqual([held(alone), pickerTold(alone)], [[], []]) // and nothing says that the picker holds it
})

test('with none to settle it opens again as the turn ends, known as turned down, and leaves once a check found one', () => {
  const sent = out(ALL)
  assert.deepEqual([held(sent), refusedIn(sent)], [['p9', 'p2', 'p4'], 'p9']) // the look of that turn's end names it so
  assert.deepEqual(step(sent, { type: 'over', id: 'p9', left: true }), { state: sent, effects: [] }) // not while that turn runs
  const back = step(sent, { type: 'turned' }).state
  assert.deepEqual([back.open!.changed, held(back), refusedIn(back)], ['', ['p9', 'p2', 'p4'], 'p9'])
  const gone = step(back, { type: 'over', id: 'p9', left: true })
  assert.deepEqual([gone.state.open, gone.state.told, gone.effects], [null, [closedTold('p9')], [{ kind: 'load', id: 'p2' }]]) // Claude is told with the next message
})

test('a turn that ends before the no is out opens it again, and it is known as turned down once that is', () => {
  for (const type of ['turned', 'reopen'] as const) {
    const back = step(noes(ALL, true), { type }).state
    assert.deepEqual([back.open!.changed, back.open!.over, held(back), refusedIn(back)], ['', undefined, ['p9', 'p2', 'p4'], ''], type)
    assert.equal(refusedIn(step(back, { type: 'over', id: 'p9' }).state), 'p9', type)
  }
})

test('with a row left, after a typed change, and once they answer in it anew, it stays as it was', () => {
  const mixed = noes(['c0', 'c1'])
  assert.deepEqual(step(mixed, { type: 'over', id: 'p9' }), { state: mixed, effects: [] })
  const back = step(out(ALL), { type: 'turned' }).state
  const typed = step(back, { type: 'changed', text: 'Do it otherwise.' }).state
  const lensed = step({ ...back, open: { ...back.open!, group: 'lenses', cursor: 'l1', lenses: LENSES } }, { type: 'tick' }).state
  const other = step({ ...back, open: { ...back.open!, group: 'work', cursor: 'c0' } }, { type: 'yes' }).state
  const line = step({ ...back, open: { ...back.open!, group: 'work', cursor: 'c0' } }, { type: 'press' }).state
  for (const [name, one] of Object.entries({ typed, lensed, other, line })) {
    assert.equal(refusedIn(one), '', name)
    assert.deepEqual(step(one, { type: 'over', id: 'p9', left: true }), { state: one, effects: [] }, name)
  }
  assert.equal(refusedIn(step(line, { type: 'back' }).state), 'p9') // the line closed with nothing written
  const anew = step(back, { ...proposed(PIECES_FILE), type: 'reshown', shown: 'other bytes' } as Event).state
  assert.equal(refusedIn(anew), '') // other bytes under the same noes
  const taken = step({ ...lensed, open: { ...lensed.open!, declined: [] } }, proposed(AGAIN)).state
  assert.deepEqual([taken.open!.id, taken.open!.lensed], [AGAIN.id, true])
})

test('a row they said no to is asked anew where a plan brings it back once that one left', () => {
  const gone = step(step({ ...EMPTY, open: { ...opened(PIECES_FILE), declined: ALL, answered: [] } }, { type: 'changed', text: 'No', noes: true, over: true }).state, { type: 'over', id: 'p9' }).state
  const next = step(gone, proposed(AGAIN)).state.open!
  assert.deepEqual([next.id, next.declined ?? [], next.answered], [AGAIN.id, [], []])
  assert.ok(rowsOf(next).some(row => row.status === 'Review'))
})
