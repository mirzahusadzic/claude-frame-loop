// The picker opened by itself, to ask about each step nobody but the person can settle: a question a step with what
// keeps it from passing above it, a yes or a no each, and one OK that saves them. It is no plan: nothing is built, a plan
// comes in front of it, and the session is told of it only what the person answered (told-at-once.spec.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { approveArgs, lineOfRan, proposalOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { lineOf } from '../../hooks/band/line'
import { askHeld, changeTold, elsewhere, held, paneKey, pickerLine, pickerTold, withdrawable } from '../../hooks/band/picker'
import { footPieces, groupsOf, paneScreen, plain, rowsOf } from '../../hooks/band/view'
import type { Open, Picker } from '../../types'
import { dropped, opened, PIECES_FILE, proposed, run } from './fixtures'

const ACCEPT = 'Accept this step as it stands, without a review?'
const CLOSE = 'Keep this row as it stands, closed by you?'
const step = (words: string, ask: string, part: string) => ({
  words, of: 'Notes stay in order.', narrows: null, owner: 'work', step: { maker: 'ledger', lines: [part] }, predicts: 'fulfilled', ask,
  ledger: { step: 1, rests: [{ kind: 'item', id: 'T1' }], parts: [{ id: 'R1', words: part, check: { how: 'seen', words: part }, rests: [] }] },
})
const how = (told: string[]) => ({ plan: 'a', step: 'b', state: 'unreviewed', why: null, address: null, told })
const KEEPS = step('Notes keep their order as they come.', ACCEPT, 'A new note goes after the last one.')
const FINDS = step('A note is found by its words.', CLOSE, 'Search reads every note.')
const HELD = 'not reviewed · line held back (an AWS key) · keep.py:1'
const NO = ['failed · Search reads every note.', 'It reads the first note alone.']
const ask = (id: string, ...steps: [ReturnType<typeof step>, string[]][]) => ({
  id, kind: 'settle', place: '', title: 'settle', reason: null, items: steps.map(([it]) => it), asks: steps.map(([, told]) => how(told)),
  holds: [{ words: 'The tests pass.', command: 'python3 -m unittest', piece: KEEPS.words, ledger: { id: 'C1' } }],
})
const BOTH = ask('4', [KEEPS, [HELD]], [FINDS, NO])
const ONE = ask('5', [KEEPS, [HELD]])
const PLAN = { ...PIECES_FILE, id: '6' }

const YES = { type: 'yes' } as const, NAY = { type: 'no' } as const
const screen = (o: Open, focused = true, drafted = false) => paneScreen(o, 81, 30, 'shop', '', drafted, focused)
const lines = (o: Open) => plain(screen(o)).map(l => l.replace(/ *│.*$/, '').trimEnd())
const foot = (o: Open, focused = true, drafted = false) => footPieces(screen(o, focused, drafted)).join('')
const at = (state: Picker, ...events: Parameters<typeof run>[0]) => run(events, state)

test('each step is asked about under what keeps it from passing, with its question and nothing of a plan', () => {
  const o = opened(BOTH)
  const said = lines(o)
  const from = said.findIndex(l => l.trim() === LABELS.decideSteps)
  assert.deepEqual(said.slice(from + 1, from + 8), [
    ' ❯ 1  Notes keep their order as they come.', `     ${HELD}`, `     ↳ ${ACCEPT}`,
    '   2  A note is found by its words.', `     ${NO[0]}`, `     ${NO[1]}`, `     ↳ ${CLOSE}`,
  ])
  assert.ok(said.some(l => l.includes(`${LABELS.okSave}${LABELS.okLeft.replace('{n}', '2')}`)))
  assert.deepEqual(groupsOf(o), ['decide'])
  assert.ok(!said.some(l => l.includes(LABELS.ok) || l.includes(LABELS.lensesOn)))
})

test('a row nothing can check is asked under a heading of its own, as it failed nothing', () => {
  const row = { ...KEEPS, words: 'An old list opens the same.', narrows: { place: '', words: KEEPS.words }, step: null, ask: CLOSE, ledger: { id: 'L' } }
  const told = `asked at the end · ${KEEPS.words}`
  const said = lines(opened(ask('7', [FINDS, NO], [row as unknown as typeof KEEPS, [told]])))
  const from = said.findIndex(l => l.trim() === LABELS.decideSteps)
  assert.deepEqual(said.slice(from + 1, from + 9).filter(l => l.trim()), [
    ' ❯ 1  A note is found by its words.', `     ${NO[0]}`, `     ${NO[1]}`, `     ↳ ${CLOSE}`,
    ` ${LABELS.decideAsks}`, '   2  An old list opens the same.', `     ${told}`,
  ])
  assert.ok(!lines(opened(ask('8', [row as unknown as typeof KEEPS, [told]]))).some(l => l.includes(LABELS.decideSteps)))
})

test('the last line holds each key such a step takes, and OK confirms: it builds nothing', () => {
  const o = opened(ONE)
  assert.equal(foot(o), 'y: yes · n: no · enter: change · d: details · esc: close')
  const done = at({ ...run([proposed(ONE)]).state }, YES).state.open!
  assert.equal(done.cursor, 'ok')
  assert.equal(foot(done), 'o: confirm · enter: confirm · esc: close')
  assert.equal(foot(o, false), `${LABELS.toAnswer} y: yes · n: no · enter: change · d: details`) // the prompt has the keys
  assert.equal(foot(o, false, true), foot(o, false)) // and a line typed there is a message like any other
  assert.equal(at(run([proposed(ONE)]).state, { type: 'help' }).state.open!.help, false)
  assert.deepEqual(paneKey(run([proposed(ONE)]).state, 'h'), { type: 'help' }) // taken all the same, never the prompt's
})

test('its details hold the task it serves, its parts and its commands', () => {
  const o = at(run([proposed(ONE)]).state, { type: 'details' }).state.open!
  assert.deepEqual(rowsOf(o)[0]!.details, ['Notes stay in order.', '  · A new note goes after the last one.', '  · command: The tests pass. · python3 -m unittest'])
  assert.ok(lines(o).includes('     Notes stay in order.'))
})

test('OK takes the yeses as ticked, and waits for an answer to each', () => {
  const open = run([proposed(BOTH)]).state
  assert.deepEqual(at(open, YES, { type: 'approve' }).effects.filter(fx => fx.kind !== 'focus'), []) // one left to answer
  const all = at(open, YES, NAY, { type: 'approve' })
  assert.deepEqual(all.effects.filter(fx => fx.kind !== 'focus'), [{ kind: 'approve', id: '4', args: ['4', '--ticked', '0', '--shown', 'shown-4'] }])
  const none = at(open, NAY, NAY).state.open!
  assert.deepEqual(approveArgs(none), ['4', '--ticked', '', '--shown', 'shown-4']) // a no is an answer, never a change
})

test('while it is open the session is told of no plan, and can withdraw none', () => {
  const s = run([proposed(ONE)]).state
  assert.deepEqual([held(s), askHeld(s), pickerLine(s), pickerTold(s)], [[], '5', '', []])
  const spoken = at(s, { type: 'closed' }, { type: 'spoke', mark: 'drop it' }).state
  assert.equal(spoken.open!.aside, true)
  assert.equal(withdrawable(spoken.open!, 'drop it'), false)
  assert.equal(at(spoken, { type: 'withdrawn', id: spoken.open!.id, mark: 'drop it' }).state.open!.id, '5')
})

test('words typed under a step go with that step and what keeps it from passing, and it stays closed until the check', () => {
  const s = at(run([proposed(ONE)]).state, { type: 'press', stop: 'c0' }).state
  assert.deepEqual(changeTold(s.open!), [`${LABELS.pickerNow} ${LABELS.row} “Notes keep their order as they come.” · ${HELD}`])
  const sent = at(s, { type: 'submit', text: 'read it from the environment' }).state
  assert.equal(sent.open!.changed, 'read it from the environment')
  const turned = at(sent, { type: 'turned' }).state
  assert.ok(turned.open!.changed) // the turn ended, its check not yet: it may leave nothing to ask
  assert.equal(at(turned, { type: 'checked' }).state.open!.changed, '')
  assert.equal(at(turned, { type: 'unasked', id: '5' }).state.open, null)
})

test('a plan comes in front of it, and it waits behind with the answers given', () => {
  const s = at(run([proposed(BOTH)]).state, YES).state
  const front = at(s, proposed(PLAN))
  assert.equal(front.state.open!.id, '6')
  assert.deepEqual(front.effects, [{ kind: 'focus' }]) // nothing of the session's was replaced
  assert.deepEqual([held(front.state), askHeld(front.state)], [['6'], '4'])
  assert.equal(pickerLine(front.state), `${LABELS.pickerHolds} 6 · ${LABELS.counts.open}`)
  const withdrawn = at(front.state, ...dropped('6'))
  assert.deepEqual(withdrawn.effects.at(-1), { kind: 'load', id: '4' })
  const back = at(withdrawn.state, proposed(BOTH)).state.open!
  assert.deepEqual([back.id, back.answered, back.cursor], ['4', ['c0'], 'c1'])
})

test('one that comes while a plan is open waits behind it, and is never the answer to a change of that plan', () => {
  const s = at(run([proposed(PLAN)]).state, { type: 'changed', text: 'start at 0' }, proposed(ONE)).state
  assert.deepEqual([s.open!.id, s.open!.changed, askHeld(s)], ['6', 'start at 0', '5'])
})

test('what a later check asks takes its place, each answer kept where the step stands as it did', () => {
  const s = at(run([proposed(BOTH)]).state, YES).state
  const moved = ask('7', [KEEPS, [HELD]], [FINDS, ['failed · Search reads every note.', 'It reads two notes.']])
  const next = at(s, proposed(moved)).state.open!
  assert.deepEqual([next.id, next.answered], ['7', ['c0']])
  const changed = ask('8', [KEEPS, ['not reviewed · line held back (an AWS key) · keep.py:9']])
  assert.deepEqual(at(s, proposed(changed)).state.open!.answered, []) // held back elsewhere now: another question
})

test('closed for now, it opens again by itself only for a step the person has not seen', () => {
  const s = at(run([proposed(BOTH)]).state, { type: 'closed' }).state
  assert.equal(at(s, proposed(ONE)).state.open!.aside, true) // one of the two left: nothing new
  const more = ask('9', [KEEPS, [HELD]], [FINDS, ['command failed · The tests pass.']])
  assert.equal(at(s, proposed(more)).state.open!.aside, false)
})

test('the line names it by its id, none where there is nothing to ask', () => {
  const answer = (asks: unknown) => ({ exitCode: 0, stderr: '', stdout: JSON.stringify({ line: '', tension: { open: 1 }, asks }) })
  assert.equal(lineOf(lineOfRan(answer('12'))).asks, '12')
  assert.equal(lineOf(lineOfRan(answer(null))).asks, '')
  assert.equal(lineOf(lineOfRan(answer('../12'))).asks, '')
  assert.deepEqual(proposalOf(ONE, '5')!.asks, [{ told: [HELD], of: 'Notes stay in order.' }])
})

test('left in another project, the line above the prompt says a question waits there, not a plan', () => {
  const place = (name: string) => ({ folder: `/m/${name}`, root: `/p/${name}`, name })
  const s = run([{ type: 'arrived', at: place('shop') }, proposed(ONE), { type: 'arrived', at: place('notes') }]).state
  assert.equal(elsewhere(s), `${LABELS.name} · ${LABELS.asks} ${LABELS.in} shop`)
})
