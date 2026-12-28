// Every path of the picker, as plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { answersTold, changeTold, closedTold, declineText, EMPTY, held, INPUT, paneKey, pickerLine, pickerTold, replacedTold, step } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { groupRows, groupsOf, isOffered, plain, rowsOf, screen, stopsOf } from '../../hooks/band/view'
import type { Picker } from '../../types'
import { AMEND_FILE, AMEND_TWO, ELSEWHERE, ENDS, PIECES_FILE, proposed, QUIET_FILE, read, run, SWAPS, THIRD, WORDED_FILE } from './fixtures'

// The plan with its three questions under review: 1a, 1b and 3, as c2p0, c2p2 and c4.
const PLAN = { ...PIECES_FILE, id: '4' }
const ready = run([proposed(PLAN)]).state
const EVERY = '0,1,2,3,4' // the plan is approved whole

test('OK sends the rows marked no back as a change, and builds nothing', () => {
  const { state } = run([proposed(QUIET_FILE, 'off')])
  const stops = stopsOf(state.open!)
  const marked = run([{ type: 'move', by: -1 }, { type: 'no' }, { type: 'move', by: -1 }, { type: 'no' }], state).state
  const noes = rowsOf(marked.open!).filter(r => r.status === 'No')
  assert.deepEqual(new Set(noes.map(r => r.id)), new Set([stops.at(-2), stops.at(-3)])) // the two rows above OK
  const sent = run([{ type: 'approve' }], marked)
  assert.deepEqual(sent.effects, [{ kind: 'decline', text: declineText(marked.open!) }]) // no approve among them
  assert.ok(declineText(marked.open!).startsWith(`${LABELS.noTo}\n«`))
  assert.equal(declineText(marked.open!).split('\n').length, 3) // the lead, and each row marked no on a line
  const found = run([{ type: 'group', to: 'found' }, { type: 'no' }], state).state.open!
  assert.deepEqual(found.declined ?? [], []) // what was found takes no no
  const check = run([{ type: 'group', to: 'checks' }, { type: 'no' }], ready).state
  assert.equal(check.open?.declined?.length, 1) // a check takes a no, and goes back with the rest
  const back = run([{ type: 'approve' }], check).effects
  assert.equal(back[0]?.kind, 'decline')
  assert.ok(back[0]?.kind === 'decline' && back[0].text.includes(groupRows(check.open!, 'checks')[0]!.text))
})

test('OK waits for every task the session worded, then builds', () => {
  const { state } = run([proposed(WORDED_FILE, 'off')])
  assert.deepEqual(run([{ type: 'approve' }], state).effects.map(e => e.kind), []) // two tasks still to answer
  const one = run([{ type: 'yes' }], state).state
  assert.deepEqual(run([{ type: 'approve' }], one).effects.map(e => e.kind), [])
  const both = run([{ type: 'yes' }], one).state
  assert.deepEqual(run([{ type: 'approve' }], both).effects.map(e => e.kind), ['approve'])
})

test('y takes a no back, and OK builds again', () => {
  const { state } = run([proposed(QUIET_FILE, 'off')])
  const marked = run([{ type: 'move', by: -1 }, { type: 'no' }], state).state
  const back = run([{ type: 'yes' }], marked).state
  assert.deepEqual(rowsOf(back.open!).filter(r => r.status === 'No'), [])
  assert.deepEqual(run([{ type: 'approve' }], back).effects.map(e => e.kind), ['approve'])
})

test('y on a question marked No answers it in one press', () => {
  const { state } = run([proposed(PLAN)])
  const asked = state.open!.cursor
  const marked = run([{ type: 'no' }, { type: 'go', stop: asked }], state).state
  assert.equal(rowsOf(marked.open!).find(r => r.id === asked)?.status, 'No')
  const yes = run([{ type: 'yes' }], marked).state.open!
  assert.equal(rowsOf(yes).find(r => r.id === asked)?.status, 'Yes')
  assert.notEqual(yes.cursor, asked) // and moves on, as any yes does
})

test('a plan opens with its rows at once, the check on or off: nothing is checked before approval', () => {
  for (const check of ['on', 'off'] as const) {
    const { state, effects } = run([proposed(PLAN, check)])
    assert.deepEqual(effects, [], check)
    assert.equal(state.open?.cursor, 'c2p0', check) // the first row under review
    assert.ok(stopsOf(state.open!).includes('ok'), check)
  }
})

test('a plan that asks nothing opens on Work with the cursor on OK under its tasks: one enter builds, a row still opens its line', () => {
  const { state, effects } = run([proposed(QUIET_FILE, 'off')])
  assert.deepEqual([effects, state.open?.group, state.open?.cursor], [[], 'work', 'ok'])
  const approve = [{ kind: 'approve', id: 'p3', args: ['p3', '--ticked', EVERY, '--shown', 'shown-p3'] }]
  assert.deepEqual(run([{ type: 'press' }], state).effects, approve) // one enter, on OK under the tasks
  assert.deepEqual(run([{ type: 'approve' }], state).effects, approve) // o, as everywhere it is offered
  const stops = stopsOf(state.open!)
  assert.equal(stops.at(-1), 'ok') // OK under every row of Work
  const up = run([{ type: 'move', by: -1 }, { type: 'press' }], state).state.open!
  assert.deepEqual([up.cursor, up.changing], [stops.at(-2), stops.at(-2)]) // moved up to a row, enter opens its line
  const decide = run([{ type: 'group', to: 'decide' }], state).state
  assert.equal(decide.open?.cursor, 'ok') // Decide holds OK alone
  assert.deepEqual(run([{ type: 'press' }], decide).effects, approve)
  assert.deepEqual([ready.open?.group, ready.open?.cursor], ['decide', 'c2p0']) // a plan that asks opens on Decide
})

test('with the switch turned on, the same proposal shown again is checked by nothing: the picker only says the switch', () => {
  const off = run([proposed(PLAN, 'off')]).state
  const again = run([{ type: 'reshown', id: '4', proposal: read(PLAN), shown: 'shown-4', check: 'on' }], off)
  assert.deepEqual([again.state.open?.check, again.state.open?.cursor, again.effects], ['on', off.open?.cursor, []])
})

test('the arrows move between each row with its question and OK; a detail is never a stop', () => {
  assert.deepEqual(stopsOf(ready.open!), ['c2p0', 'c2p2', 'c4', 'ok']) // Decide opens first: each row that asks, then OK
  assert.equal(ready.open?.cursor, 'c2p0')
  assert.equal(run([{ type: 'move', by: 1 }], ready).state.open?.cursor, 'c2p2')
  assert.equal(run([{ type: 'move', by: -1 }], ready).state.open?.cursor, 'ok') // round at either end
  assert.equal(run([...Array(4)].map(() => ({ type: 'move', by: 1 }) as Event), ready).state.open?.cursor, 'c2p0') // round again
  const work = run([{ type: 'group', to: 'work' }], ready).state.open!
  assert.deepEqual(stopsOf(work), ['c0', 'w2', 'c1', 'w3', 'c4']) // each task and piece a row; OK is Decide's alone
  assert.deepEqual(stopsOf(run([{ type: 'group', to: 'checks' }], ready).state.open!), ['h0', 'h1']) // each check
})

test('y answers the row under the cursor and goes to the next under review; after the last it lands on OK', () => {
  const one = run([{ type: 'yes' }], ready).state
  assert.deepEqual([one.open?.answered, one.open?.cursor], [['c2p0'], 'c2p2'])
  const two = run([{ type: 'yes' }], one).state
  assert.deepEqual([two.open?.answered, two.open?.cursor], [['c2p0', 'c2p2'], 'c4'])
  const all = run([{ type: 'yes' }], two).state
  assert.deepEqual([all.open?.answered, all.open?.cursor], [['c2p0', 'c2p2', 'c4'], 'ok'])
  assert.deepEqual(run([{ type: 'group', to: 'work' }, { type: 'focus', stop: 'c0' }, { type: 'yes' }], ready).state.open?.answered, []) // a task asks nothing
})

test('o approves the whole, offered only when nothing is left to review; enter on OK approves too', () => {
  assert.deepEqual(run([{ type: 'approve' }], ready).effects, []) // three rows still under review
  const all = run([{ type: 'yes' }, { type: 'yes' }, { type: 'yes' }], ready).state
  const args = ['4', '--ticked', EVERY, '--shown', 'shown-4']
  assert.deepEqual(run([{ type: 'approve' }], all).effects, [{ kind: 'approve', id: '4', args }])
  assert.deepEqual(run([{ type: 'press' }], all).effects, [{ kind: 'approve', id: '4', args }])
  const writing = run([{ type: 'approve' }, { type: 'move', by: 1 }, { type: 'approve' }], all)
  assert.equal(writing.effects.length, 1) // nothing changes under the writer
  const p = read(PLAN)
  const switched = run([{ type: 'reshown', id: '4', proposal: p, shown: 'other', check: 'off' }], writing.state)
  assert.deepEqual([switched.state.open?.answered, switched.effects], [all.open?.answered, []]) // their yes kept for the write
})

test('a proposal changed under the open picker shows as it now stands, its answers gone', () => {
  const answered = run([{ type: 'yes' }], ready).state
  const p = read(PLAN)
  const reworded = { ...p, items: p.items.map((it, i) => (i === 0 ? { ...it, words: 'add takes one --tag option.' } : it)) }
  const again = run([{ type: 'reshown', id: '4', proposal: reworded, shown: 'other', check: 'on' }], answered)
  assert.deepEqual([again.state.open?.answered, again.state.open?.cursor, again.effects], [[], 'c2p0', [{ kind: 'focus' }]])
  assert.equal(rowsOf(again.state.open!)[0]?.text, `1  add takes one --tag option.`)
  const same = run([{ type: 'reshown', id: '4', proposal: p, shown: 'shown-4', check: 'on' }], answered)
  assert.deepEqual([same.state.open?.answered, same.effects], [['c2p0'], []]) // the same bytes: nothing changes
})

test('the writer done: the picker is gone, one closing line kept, its sentence the next prompt, the next one opened', () => {
  const all = run([{ type: 'yes' }, { type: 'yes' }, { type: 'yes' }, { type: 'approve' }, proposed(ELSEWHERE, 'off')], ready).state
  const done = run([{ type: 'written', id: '4', said: 'I approved 3 tasks.', closing: 'frame-loop · approved 3 tasks in notes' }], all)
  assert.equal(done.state.closing, 'frame-loop · approved 3 tasks in notes')
  const told = answersTold(all.open!) // each question they said yes to goes to the session with what they approved
  assert.equal(told[0], LABELS.answeredYes)
  assert.equal(told.length, 4)
  assert.deepEqual(done.effects, [{ kind: 'load', id: 'p2' }, { kind: 'submit', text: ['I approved 3 tasks.', ...told].join('\n') }])
  assert.equal(run([{ type: 'prompted' }], done.state).state.closing, '')
  const failed = run([{ type: 'unwritten', id: '4', text: 'disk full' }], all).state
  assert.deepEqual([failed.open?.writing, failed.open?.failed], [false, 'disk full'])
})

test('a plan sent again takes the open one’s place, and never queues', () => {
  const again = { ...PLAN, id: '5' }
  const { state, effects } = run([proposed(again)], ready)
  assert.deepEqual([state.open?.id, state.waiting], ['5', []])
  assert.deepEqual(effects, [{ kind: 'replaced', id: '4', by: '5' }, { kind: 'focus' }])
  assert.ok(replacedTold('4').includes('4'))
  const behind = run([proposed(ELSEWHERE), proposed({ ...ELSEWHERE, id: 'p6' })], ready)
  assert.deepEqual([behind.state.waiting.map(w => w.id), behind.effects], [['p6'], [{ kind: 'replaced', id: 'p2', by: 'p6' }]])
})

test('with no picker open, a key does nothing', () => {
  for (const type of ['approve', 'yes', 'press', 'help', 'details', 'close', 'aside'] as const) assert.deepEqual(step(EMPTY, { type } as Event), { state: EMPTY, effects: [] })
})

test('every move of the cursor brings the pane’s ring with it; the ring landing on a stop moves the cursor alone', () => {
  for (const e of [{ type: 'move', by: 1 }, { type: 'move', by: -1 }, { type: 'go', stop: 'c2p2' }, { type: 'yes' }] as Event[]) {
    assert.deepEqual(run([e], ready).effects, [{ kind: 'focus' }], e.type)
  }
  assert.equal(run([{ type: 'go', stop: 'ok' }], ready).state.open?.cursor, 'ok') // page down, to a stop a page away
  assert.deepEqual(run([{ type: 'go', stop: 'nowhere' }], ready).state, ready)
  const landed = run([{ type: 'focus', stop: 'c2p2' }], ready)
  assert.deepEqual([landed.state.open?.cursor, landed.effects], ['c2p2', []]) // the ring is already there
})

test('esc closes the picker for now, the proposal waiting with its answers; /frame-loop reopens it as they left it', () => {
  const answered = run([{ type: 'yes' }], ready).state
  const aside = run([{ type: 'aside' }], answered).state
  assert.deepEqual([aside.open?.aside, aside.open?.answered], [true, ['c2p0']])
  assert.equal(pickerLine(aside), `${LABELS.pickerHolds} 4 · ${LABELS.pickerAside}`)
  const back = run([{ type: 'resume' }], aside)
  assert.deepEqual([back.state.open?.aside, back.state.open?.answered, back.state.open?.cursor, back.effects], [false, ['c2p0'], 'c2p2', [{ kind: 'focus' }]])
})

test('the person’s close: on the list the proposal waits; in their change’s line that line alone closes, the pane taken back', () => {
  const closed = run([{ type: 'closed' }], ready)
  assert.deepEqual([closed.state.open?.aside, closed.effects], [true, []])
  assert.deepEqual(run([{ type: 'closed' }], closed.state).state, closed.state) // closed already: nothing more
  const typing = run([{ type: 'yes' }, { type: 'press' }], ready).state
  const back = run([{ type: 'closed' }], typing)
  assert.deepEqual([back.state.open?.aside, back.state.open?.changing, back.state.open?.answered, back.effects], [false, '', ['c2p0'], [{ kind: 'regain' }]])
  const changed = run([{ type: 'changed', text: 'x' }], ready).state // the session answers their change: the pane was closed by the band
  assert.deepEqual(run([{ type: 'closed' }], changed).state, changed)
})

test('nothing but OK, a change or esc closes it: no x, and tab and the arrows go round, however often pressed', () => {
  assert.deepEqual(step(ready, { type: 'close' } as unknown as Event), { state: ready, effects: [] }) // there is no x
  let s = ready
  const stops = stopsOf(s.open!)
  for (let k = 0; k < 20; k++) s = run([{ type: 'move', by: 1 }], s).state
  assert.equal(s.open?.cursor, stops[(stops.indexOf('c2p0') + 20) % stops.length])
  for (let k = 0; k < 20; k++) s = run([{ type: 'move', by: -1 }], s).state
  assert.deepEqual([s.open?.cursor, s.open?.aside], ['c2p0', false])
  assert.equal(run([{ type: 'prompted' }], s).state.open, s.open) // a prompt with no picker to change leaves it as it is
})

test('enter on a row opens one line under it with the keyboard in it; esc, or the ring off it, goes back, nothing sent', () => {
  const pressed = run([{ type: 'press' }], ready)
  assert.deepEqual([pressed.state.open?.changing, pressed.state.open?.cursor, pressed.state.open?.typed, pressed.effects], ['c2p0', 'c2p0', '', [{ kind: 'focus', key: INPUT }]]) // nothing submitted
  assert.deepEqual(stopsOf(pressed.state.open!), ['c2p0', 'c2p2', 'c4', 'ok']) // the line adds no stop of its own
  const back = run([{ type: 'back' }], pressed.state)
  assert.deepEqual([back.state.open?.changing, back.state.open?.cursor, back.effects], ['', 'c2p0', [{ kind: 'focus' }]]) // the ring back on the row
  const typing = run([{ type: 'typed', text: 'match case' }], pressed.state).state
  assert.deepEqual([typing.open?.cursor, typing.open?.changing, typing.open?.typed], ['c2p0', 'c2p0', 'match case'])
  const unsent = run([{ type: 'yes' }, { type: 'yes' }, { type: 'yes' }, { type: 'focus', stop: 'c2p0' }, { type: 'press' },
    { type: 'typed', text: 'one more' }], ready).state
  assert.deepEqual([unsent.open?.changing, unsent.open?.typed], ['c2p0', 'one more'])
  assert.deepEqual(run([{ type: 'approve' }], unsent).effects, []) // every row answered, and never over unsent words
  for (const off of [{ type: 'focus', stop: 'c2p2' }, { type: 'move', by: -1 }] as Event[]) { // off the line: closed, nothing answered
    const gone = run([off], pressed.state).state.open
    assert.deepEqual([gone?.changing, gone?.answered], ['', []])
  }
  assert.equal(run([{ type: 'move', by: 1 }], typing).state.open?.changing, '') // tab away, the line closes
  const clicked = run([{ type: 'press', stop: 'c2p2' }], ready).state // a press on another row: that row
  assert.deepEqual([clicked.open?.cursor, clicked.open?.changing], ['c2p2', 'c2p2'])
  const task = run([{ type: 'group', to: 'work' }, { type: 'press', stop: 'c0' }], ready).state // a task's own row: its line too
  assert.equal(task.open?.changing, 'c0')
  assert.deepEqual(changeTold(pressed.state.open!), [`${LABELS.change} 4, ${LABELS.row} “   1a  Tags match exactly. OK?”`, LABELS.changeTold])
  assert.deepEqual(changeTold(ready.open!), [`${LABELS.change} 4`, LABELS.changeTold]) // typed with no row chosen
  assert.deepEqual(changeTold(pressed.state.open!, true), [`${LABELS.change} 4`, LABELS.changeTold]) // a line at the host's prompt
  assert.equal(run([{ type: 'typed', text: 'match case' }], typing).state.open?.typed, 'match case')
  assert.equal(run([{ type: 'typed', text: 'x' }], ready).state.open?.typed, '') // no line open: nothing kept
})

test('enter in the empty line answers a row under review yes, as y does, and closes it; elsewhere it closes it, nothing sent', () => {
  const pressed = run([{ type: 'press' }], ready).state
  const yes = run([{ type: 'submit', text: '' }], pressed)
  assert.deepEqual([yes.state.open?.answered, yes.state.open?.changing, yes.state.open?.cursor], [['c2p0'], '', 'c2p2']) // the next under review
  assert.deepEqual(yes.state.open, run([{ type: 'yes' }], ready).state.open) // exactly as y
  const spaces = run([{ type: 'submit', text: '  ' }], pressed).state.open
  assert.deepEqual([spaces?.answered, spaces?.changing], [['c2p0'], ''])
  const task = run([{ type: 'group', to: 'work' }, { type: 'press', stop: 'c0' }, { type: 'submit', text: '' }], ready).state.open // a row not under review
  assert.deepEqual([task?.answered, task?.changing, task?.cursor], [[], '', 'c0'])
  const last = run([{ type: 'yes' }, { type: 'yes' }, { type: 'press' }, { type: 'submit', text: '' }], ready).state.open // the last under review
  assert.deepEqual([last?.answered, last?.cursor], [['c2p0', 'c2p2', 'c4'], 'ok']) // one press, one row
  const words = run([{ type: 'submit', text: 'match case' }], pressed).state.open
  assert.deepEqual([words?.changed, words?.changing, words?.typed], ['match case', '', ''])
})

test('d on a row shows its details, and again hides them', () => {
  const on = run([{ type: 'group', to: 'work' }, { type: 'focus', stop: 'c0' }, { type: 'details' }], ready).state
  assert.equal(on.open?.details, 'c0')
  assert.equal(run([{ type: 'details' }], on).state.open?.details, '')
})

test('escape backs out the typed line before the details beneath it', () => {
  const both = run([{ type: 'group', to: 'work' }, { type: 'focus', stop: 'c0' }, { type: 'details' }, { type: 'press', stop: 'c0' }], ready).state
  assert.deepEqual([both.open?.changing, both.open?.details], ['c0', 'c0'])
  assert.deepEqual(screen(both.open!, 78, 'notes', '', false, true).foot.keys.find(k => k.key === LABELS.keys.esc),
    { key: LABELS.keys.esc, means: LABELS.keys.back })
  const escaped = run([{ type: 'closed' }], both)
  assert.deepEqual([escaped.state.open?.changing, escaped.state.open?.details, escaped.state.open?.aside], ['', 'c0', false])
  assert.deepEqual(escaped.effects, [{ kind: 'regain' }])
})

test('h and d each ask for the ring after the drawing they make; h or esc closes one layer alone', () => {
  const help = run([{ type: 'help' }], ready)
  assert.deepEqual([help.state.open?.help, help.effects], [true, [{ kind: 'focus' }]])
  const shut = run([{ type: 'help' }], help.state)
  assert.deepEqual([shut.state.open?.help, shut.effects], [false, [{ kind: 'focus' }]])
  const details = run([{ type: 'details' }], ready)
  assert.deepEqual([details.state.open?.details, details.effects], ['c2p0', [{ kind: 'focus' }]])
  const hidden = run([{ type: 'details' }], details.state)
  assert.deepEqual([hidden.state.open?.details, hidden.effects], ['', [{ kind: 'focus' }]])
  for (const done of [run([{ type: 'closed' }], help.state), run([{ type: 'closed' }], details.state)]) {
    assert.equal(done.state.open?.aside, false)
    assert.deepEqual(done.effects, [{ kind: 'regain' }]) // the host's esc took the keys: the pane takes them back
  }
  assert.deepEqual([run([{ type: 'closed' }], help.state).state.open?.help, run([{ type: 'closed' }], details.state).state.open?.details],
    [false, ''])
})

test('their change closes the picker while the session answers; with no new proposal it opens again, their answers kept', () => {
  const answered = run([{ type: 'yes' }, { type: 'press' }], ready).state // c2p2 chosen for change
  const changed = run([{ type: 'changed', text: 'print the tags in the order given' }], answered).state
  assert.deepEqual([changed.open?.changed, changed.open?.changing], ['print the tags in the order given', ''])
  assert.equal(pickerLine(changed), `${LABELS.pickerHolds} 4 · ${LABELS.pickerChanged}`)
  assert.deepEqual(held(changed), ['4']) // still held, none of it approved
  for (const e of [{ type: 'yes' }, { type: 'approve' }, { type: 'press' }] as Event[]) assert.equal(run([e], changed).state.open?.answered.length, 1)
  const turned = run([{ type: 'turned' }], changed).state
  assert.deepEqual([turned.open?.changed, turned.open?.answered, turned.open?.id], ['', ['c2p0'], '4'])
  assert.equal(run([{ type: 'reopen' }], changed).state.open?.changed, '') // their line never entered: no answer comes
  assert.equal(run([{ type: 'changed', text: 'x' }], run([{ type: 'aside' }], ready).state).state.open?.changed, '') // closed by esc: no change
})

test('the session’s answer to their change takes the place of the one changed, whatever its place and kind', () => {
  const changed = run([{ type: 'changed', text: 'put it under web' }], ready).state
  const again = run([proposed(ELSEWHERE, 'off')], changed)
  assert.deepEqual([again.state.open?.id, again.state.waiting, again.effects], ['p2', [], [{ kind: 'replaced', id: '4', by: 'p2' }, { kind: 'focus' }]])
  const unchanged = run([proposed(ELSEWHERE, 'off')], ready) // with no change of theirs, it waits behind
  assert.deepEqual([unchanged.state.open?.id, unchanged.state.waiting.map(w => w.id)], ['4', ['p2']])
})

test('the session withdraws the open proposal only while their change to it stands, and so it closes with nothing written', () => {
  assert.deepEqual(step(ready, { type: 'withdrawn' }), { state: ready, effects: [] })
  const waiting = run([proposed(ELSEWHERE, 'off'), { type: 'changed', text: 'drop it' }], ready).state
  const gone = run([{ type: 'withdrawn' }], waiting)
  assert.deepEqual([gone.state.open, gone.state.told, gone.effects], [null, [closedTold('4')], [{ kind: 'load', id: 'p2' }]])
})

test('answers survive a new proposal: a row whose words and question stand unchanged keeps their yes', () => {
  const answered = run([{ type: 'yes' }, { type: 'yes' }], ready).state // c2p0 and c2p2 answered
  const raw = JSON.parse(JSON.stringify({ ...PLAN, id: '5' }))
  raw.items[2].ledger.parts[2].words = 'add prints each tag it kept, once.'
  const next = { id: '5', proposal: read(raw), shown: 'shown-5', check: 'on' as const }
  const done = run([{ type: 'changed', text: 'print them once' }, { type: 'proposed', ...next }], answered).state
  assert.equal(done.open?.id, '5')
  assert.deepEqual(done.open?.answered, ['c2p0']) // c2p2's words changed: asked again
  assert.equal(done.open?.cursor, 'c2p2')
  assert.deepEqual(rowsOf(done.open!).map(r => r.status), ['', '', 'Yes', 'Review', '', '', 'Review'])
})

test('an answer survives renumbering when its words and question stand', () => {
  const answered = run([{ type: 'go', stop: 'c2p2' }, { type: 'yes' }], ready).state
  const raw = JSON.parse(JSON.stringify({ ...PLAN, id: '5' }))
  raw.items[2].ledger.parts.splice(0, 1) // removing 1a moves the answered extra from 1b to 1a
  const done = run([{ type: 'changed', text: 'drop the first question' }, proposed(raw)], answered).state
  const row = rowsOf(done.open!).find(r => r.text.includes('add prints the tags it kept.'))
  assert.equal(done.open?.id, '5')
  assert.equal(row?.id, 'c2p1')
  assert.ok(/^   1a  Extra:/.test(row?.text ?? ''), row?.text)
  assert.equal(row?.status, 'Yes')
  assert.deepEqual(done.open?.answered, ['c2p1'])
  assert.equal(done.open?.cursor, 'c4')
})

test('a main turn ended: the line that told what they approved gives way to the band at rest', () => {
  const s = { ...EMPTY, ever: true, closing: 'frame-loop · approved 3 tasks in notes' }
  assert.equal(run([{ type: 'turned' }], s).state.closing, '')
  assert.equal(run([{ type: 'prompted' }], s).state.closing, '')
})

test('a second proposal waits, never takes the open one’s place, and opens when it closes', () => {
  const waiting = run([proposed(ELSEWHERE, 'off'), proposed(THIRD, 'off')], ready)
  assert.deepEqual([waiting.state.open?.id, waiting.state.waiting.map(w => w.id), waiting.effects], ['4', ['p2', 'p4'], []])
  const closed = run([{ type: 'changed', text: 'drop it' }, { type: 'withdrawn' }], waiting.state)
  assert.deepEqual(closed.effects, [{ kind: 'load', id: 'p2' }])
  const next = run([proposed(ELSEWHERE, 'off')], closed.state)
  assert.deepEqual([next.state.open?.id, next.state.waiting.map(w => w.id)], ['p2', ['p4']])
  const lost = run([{ type: 'lost', id: 'p2' }], closed.state)
  assert.deepEqual([lost.state.waiting.map(w => w.id), lost.effects], [['p4'], [{ kind: 'load', id: 'p4' }]])
})

test('the session is told at its next prompt how the picker stands, and each proposal closed with nothing written', () => {
  assert.deepEqual(pickerTold(EMPTY), []) // a session that never proposed is told nothing
  assert.equal(pickerLine(run([proposed(PLAN)]).state), `${LABELS.pickerHolds} 4 · ${LABELS.counts.open}`)
  const waiting: Picker = run([proposed(ELSEWHERE), proposed(THIRD)], ready).state
  assert.equal(pickerLine(waiting), `${LABELS.pickerHolds} 4 · ${LABELS.counts.open} · ${LABELS.pickerWaiting} p2, p4`)
  const closed = run([{ type: 'changed', text: 'drop it' }, { type: 'withdrawn' }, { ...proposed(ELSEWHERE, 'off') }], waiting).state
  assert.deepEqual(pickerTold(closed), [closedTold('4'), `${LABELS.pickerNow} ${LABELS.pickerHolds} p2 · ${LABELS.counts.open} · ${LABELS.pickerWaiting} p4`,
    LABELS.unapprovedTold]) // while it holds one: nothing of it approved, build nothing, an answer means propose again
  assert.deepEqual(held(closed), ['p2', 'p4'])
  const empty = run([{ type: 'changed', text: 'no' }, { type: 'withdrawn' }], run([proposed(PLAN, 'off')]).state).state
  assert.deepEqual(pickerTold(empty), [closedTold('4')]) // none held: no line of the picker at all
  assert.equal(pickerLine(empty), '')
  assert.deepEqual(run([{ type: 'told' }], closed).state.told, [])
})

test('a re-proposal in the open one’s place puts the ring on its cursor', () => {
  const off = run([proposed(PLAN, 'off')]).state
  assert.deepEqual(run([proposed({ ...PLAN, id: '5' }, 'off')], off).effects, [{ kind: 'replaced', id: '4', by: '5' }, { kind: 'focus' }])
  assert.deepEqual(run([proposed({ ...PLAN, id: '5' })], ready).effects, [{ kind: 'replaced', id: '4', by: '5' }, { kind: 'focus' }])
})

test('the keyboard gone from the pane with a line open closes the line, nothing sent, and asks no focus back', () => {
  const open = run([proposed(PLAN, 'off')]).state.open!
  const pressed = step({ open, waiting: [], told: [], ever: true, closing: '' }, { type: 'press' })
  assert.ok(pressed.state.open?.changing)
  const typed = step(pressed.state, { type: 'typed', text: 'half a change' })
  const gone = step(typed.state, { type: 'blurred' })
  assert.equal(gone.state.open?.changing, '')
  assert.equal(gone.state.open?.typed, '')
  assert.deepEqual(gone.effects, []) // no focus asked: the person's keys are where they chose
  assert.deepEqual(step(gone.state, { type: 'blurred' }).state, gone.state) // with no line open, nothing changes
})

test('pieces approved: the approval is told the session, and nothing is asked of a maker', () => {
  const pieces = run([proposed({ ...PIECES_FILE, id: '7' }, 'off')]).state
  const shown = run([{ type: 'approve' }], pieces).state
  const done = run([{ type: 'written', id: '7', said: 'I approved 6 rows.', closing: 'x' }], { ...shown, open: { ...shown.open!, answered: [] } })
  assert.equal(done.effects.at(-1)?.kind, 'submit')
  assert.deepEqual(done.effects.map(fx => fx.kind).filter(kind => !['submit', 'close', 'focus'].includes(kind)), [])
})

test('1 to 4 show a group: its rows the stops, the cursor on its first row to answer, else its first row', () => {
  const work = run([{ type: 'group', to: 'work' }], ready)
  assert.deepEqual([work.state.open?.group, work.state.open?.cursor, work.effects], ['work', 'c4', [{ kind: 'focus' }]]) // c4 asks
  const found = run([{ type: 'group', to: 'found' }], ready) // nothing found in this plan: out of the bar, its digit idle
  assert.deepEqual([found.state, found.effects], [ready, []])
  const checks = run([{ type: 'group', to: 'checks' }], ready).state.open
  assert.deepEqual([checks?.cursor, run([{ type: 'details' }], { ...ready, open: checks! }).state.open?.details], ['h0', 'h0'])
  const back = run([{ type: 'group', to: 'decide' }], { ...ready, open: checks! }).state.open // the answers stay, in every group
  assert.deepEqual([back?.cursor, back?.answered], ['c2p0', []])
  const answered = run([{ type: 'yes' }, { type: 'group', to: 'work' }, { type: 'group', to: 'decide' }], ready).state.open
  assert.deepEqual([answered?.answered, answered?.cursor], [['c2p0'], 'c2p2'])
})

test('the digits are the groups alone: the number of a row is a name, never a key', () => {
  for (const g of ['decide', 'work', 'found', 'checks'] as const) {
    const o = run([{ type: 'group', to: g }], ready).state.open!
    const sc = screen(o, 100, 'notes', '', false, true)
    const bar = sc.lines.find(l => l.kind === 'groups')!
    assert.deepEqual(bar.groups!.map(t => t.hotkey), ['1', '2', '3']) // counted up as shown: Found holds nothing here
    assert.ok(sc.foot.keys.every(k => !k.hotkey || !/^\d$/.test(k.hotkey)), JSON.stringify(sc.foot.keys)) // no row is a digit's
  }
})

test('in Work the last yes stays on its row, as OK is drawn in Decide alone; o builds from any group and shows Decide', () => {
  const work = run([{ type: 'group', to: 'work' }], ready).state
  const yes = run([{ type: 'yes' }], work).state.open // c4, the last to answer in Work
  assert.deepEqual([yes?.answered, yes?.cursor], [['c4'], 'c4'])
  const all = run([{ type: 'group', to: 'decide' }, { type: 'yes' }, { type: 'yes' }, { type: 'group', to: 'checks' }], { ...ready, open: yes! })
  const built = run([{ type: 'approve' }], all.state)
  assert.deepEqual([built.state.open?.group, built.state.open?.cursor, built.state.open?.writing, built.effects[0]?.kind],
    ['decide', 'ok', true, 'approve'])
})

// While a tool call or a check's command is out the person's hand may not write. An OK given then is kept: the picker
// closes, no refusal is drawn, and it is asked for again until it is written, with no second press.
const answeredAll = run([{ type: 'yes' }, { type: 'yes' }, { type: 'yes' }], ready).state
const APPROVE = [{ kind: 'approve', id: '4', args: ['4', '--ticked', EVERY, '--shown', 'shown-4'] }]
const kept = run([{ type: 'approve' }, { type: 'waits', id: '4' }], answeredAll).state

test('an OK the hand refused as a command ran is kept, and the picker closes', () => {
  assert.deepEqual([kept.open?.given, kept.open?.writing, kept.open?.failed, kept.open?.aside], [true, false, '', true])
  assert.deepEqual(kept.open?.answered, answeredAll.open?.answered)
  assert.deepEqual(run([{ type: 'changed', text: 'And one more thing.' }], kept).state, kept) // a line typed now is a message, no change
  assert.deepEqual(run([{ type: 'waits', id: '3' }], answeredAll).state, answeredAll) // of another plan
})

test('it is asked for again until it is written, by no press', () => {
  const again = run([{ type: 'again' }], kept)
  assert.deepEqual(again.effects, APPROVE.map(fx => ({ ...fx, again: true })))
  assert.deepEqual(run([{ type: 'again' }], again.state).effects, []) // one write at a time
  const refused = run([{ type: 'waits', id: '4' }], again.state).state
  assert.deepEqual(refused, kept)
  assert.equal(run([{ type: 'written', id: '4', said: 'I approved it.', closing: '' }], again.state).state.open, null)
  assert.deepEqual(run([{ type: 'again' }], answeredAll).effects, []) // with none given, nothing is approved
  assert.deepEqual(run([{ type: 'again' }], EMPTY).effects, [])
})

test('an approval written tells what the writer was given, not what they changed after', () => {
  const tried = run([{ type: 'resume' }, { type: 'again' }], kept).state
  const told = (state: Picker, sent?: typeof tried.open) =>
    run([{ type: 'written', id: '4', said: 'I approved it.', closing: '', ...(sent ? { sent } : {}) }], state).effects
  const no = run([{ type: 'go', stop: tried.open!.answered[0]! }, { type: 'no' }], tried).state
  assert.deepEqual(no.open?.given, false)
  assert.deepEqual(told(no, tried.open), told(tried))
  assert.notEqual(JSON.stringify(told(no)), JSON.stringify(told(tried))) // as it stands now the picker would say less than was approved
})

test('opened again it says the OK is given, and a second press does nothing', () => {
  const back = run([{ type: 'resume' }], kept).state
  assert.deepEqual([back.open?.aside, back.open?.given], [false, true])
  const sc = screen(back.open!, 78, 'notes', '', false, true)
  assert.ok(sc.lines.find(line => line.kind === 'ok')!.segs.some(seg => seg.text === LABELS.okGiven && seg.tone === 'dim'))
  assert.ok(!sc.foot.keys.some(key => key.key === 'o'))
  for (const press of [{ type: 'approve' }, { type: 'press', stop: 'ok' }] as const) assert.deepEqual(run([press], back).effects, [])
  const during = run([{ type: 'again' }], back).state // no flicker as it is asked for again
  assert.ok(plain(screen(during.open!, 78, 'notes', '', false, true)).some(line => line.includes(LABELS.okGiven)))
  assert.equal(run([{ type: 'waits', id: '4' }], during).state.open?.aside, false) // and it stays open
})

test('a no, words of theirs and a change take a kept OK back', () => {
  const back = run([{ type: 'resume' }], kept).state
  const row = back.open!.answered[0]!
  const takes: Event[][] = [
    [{ type: 'go', stop: row }, { type: 'no' }],
    [{ type: 'press', stop: row }, { type: 'submit', text: 'Sort them by their time.' }],
    [{ type: 'changed', text: 'Sort them by their time.' }],
  ]
  for (const events of takes) {
    const next = run(events, back).state
    assert.equal(next.open?.given, false)
    assert.deepEqual(run([{ type: 'again' }], next).effects, [])
  }
  assert.equal(run([{ type: 'move', by: 1 }, { type: 'details' }, { type: 'help' }], back).state.open?.given, true) // a look does not
})

test('one that cannot be written, or that asks something new, opens the picker again', () => {
  const failed = run([{ type: 'again' }, { type: 'unwritten', id: '4', text: 'frame-loop: approve · why' }], kept).state
  assert.deepEqual([failed.open?.given, failed.open?.aside, failed.open?.failed], [false, false, 'frame-loop: approve · why'])
  const asks = { ...kept, open: { ...kept.open!, answered: kept.open!.answered.slice(1) } }
  const opened = run([{ type: 'again' }], asks)
  assert.deepEqual([opened.effects, opened.state.open?.given, opened.state.open?.aside], [[], false, false])
})

test('an amend is a row in Decide: what is lost, its command and why under it, OK once it is answered', () => {
  const o = run([proposed(AMEND_FILE)]).state.open!
  assert.deepEqual(groupsOf(o), ['decide']) // nothing else of the plan changes, so nothing else is shown
  const rows = groupRows(o, 'decide')
  assert.equal(rows.length, 1)
  assert.equal(rows[0]!.status, 'Review')
  assert.equal(rows[0]!.text, '1  add keeps every tag in order.')
  assert.deepEqual(rows[0]!.stood, ['now read by the review · failed · «The tags are sorted.»',
    `${LABELS.detailCommand}grep -Fxq 'tags in order' notes.md`, 'why: The page now states it - a line check shows it.'])
  assert.deepEqual(rows[0]!.notes, [ENDS])
  assert.equal(o.cursor, 'c0')
  const yes = run([{ type: 'yes' }], run([proposed(AMEND_FILE)]).state)
  assert.ok(stopsOf(yes.state.open!).includes('ok'))
  assert.deepEqual(run([{ type: 'approve' }], yes.state).effects.map(e => e.kind), ['approve'])
})

test('an amend of two checks asks each by itself, and a no to one builds neither and names it', () => {
  const both = run([proposed(AMEND_TWO)]).state
  assert.deepEqual(groupRows(both.open!, 'decide').map(r => [r.text, r.notes[0]]),
    [['1  add keeps every tag in order.', ENDS], ['2  The tests of the tags pass.', SWAPS]])
  const half = run([{ type: 'yes' }, { type: 'approve' }], both)
  assert.deepEqual([half.effects.filter(e => e.kind === 'approve'), isOffered(half.state.open!)], [[], false]) // one yes is no yes to both
  const no = run([{ type: 'yes' }, { type: 'focus', stop: 'c1' }, { type: 'no' }, { type: 'approve' }], both).effects
  assert.deepEqual(no.filter(e => e.kind === 'approve'), [])
  assert.deepEqual(no.flatMap(e => (e.kind === 'decline' ? [e.text] : [])), [`${LABELS.noTo}\n«The tests of the tags pass.»`])
  const yes = run([{ type: 'yes' }, { type: 'yes' }, { type: 'approve' }], both).effects
  assert.equal(yes.filter(e => e.kind === 'approve').length, 1)
})

test('a check that answered since asks for a fresh yes, with what it gave now', () => {
  const yes = run([proposed(AMEND_TWO), { type: 'yes' }, { type: 'yes' }]).state
  const raw = structuredClone({ ...AMEND_TWO, id: 'a5' })
  raw.amend.changes[1]!.was = ['now checked by npm test tags · passed']
  const now = run([{ ...proposed(raw), was: 'a2' } as Event], yes).state.open!
  assert.deepEqual([now.id, now.answered, rowsOf(now).map(r => r.status)], ['a5', [], ['Review', 'Review']])
  assert.equal(rowsOf(now)[1]!.stood![0], 'now checked by npm test tags · passed')
})

test('a changed command in an amend asks a fresh yes, though the row reads the same', () => {
  const yes = run([proposed(AMEND_FILE), { type: 'yes' }]).state
  const same = run([proposed({ ...AMEND_FILE, id: 'a2' })], yes).state.open!
  assert.deepEqual([same.id, rowsOf(same)[0]!.status], ['a2', 'Yes']) // the same command: its yes stands
  const raw = JSON.parse(JSON.stringify({ ...AMEND_FILE, id: 'a3' }))
  raw.ledger.items[0].check.command = 'true'
  const other = run([proposed(raw)], yes).state.open!
  assert.deepEqual([other.id, rowsOf(other)[0]!.status, other.answered], ['a3', 'Review', []])
  const early = run([{ type: 'approve' }], run([proposed(raw)], yes).state).effects
  assert.deepEqual(early.filter(e => e.kind === 'approve'), []) // OK before the fresh yes approves nothing
})

test('an amend keeps yes only from the immediately preceding identical check', () => {
  const yes = run([proposed(AMEND_FILE), { type: 'yes' }]).state
  const another = (key: string, value: string) => ({
    ...AMEND_FILE, id: 'b', amend: { ...AMEND_FILE.amend, changes: [{ ...AMEND_FILE.amend.changes[0]!, [key]: value }] },
  })
  const changed = structuredClone({ ...AMEND_FILE, id: 'b' })
  changed.ledger.items[0]!.check.command = 'test -s notes.md'
  const original = proposed(AMEND_FILE)
  for (const events of [
    [proposed(changed), original],
    [proposed(another('target', 'fedcba'))],
    [proposed({ ...AMEND_FILE, id: 'b', amend: { ...AMEND_FILE.amend, base: 'c'.repeat(64) } })],
    [proposed(another('ask', SWAPS))],
    [proposed(another('piece', 'A different piece.'))],
    [proposed(PIECES_FILE), original],
  ]) {
    const next = run(events, yes).state
    assert.deepEqual(next.open!.answered, [])
    assert.deepEqual(run([{ type: 'approve' }], next).effects.filter(e => e.kind === 'approve'), [])
  }
  const beside = run([proposed(another('replaces', 'IM9'))], yes).state // of another check: it waits, and the yes stands
  assert.deepEqual([held(beside), beside.open!.answered], [['a1', 'b'], ['c0']])
  const same = run([proposed({ ...AMEND_FILE, id: 'a2' })], yes).state
  assert.deepEqual(same.open!.answered, ['c0'])
  const refreshed = run([{ type: 'reshown', id: 'a2', proposal: same.open!.proposal, shown: 'changed', check: 'on' }], same).state
  assert.deepEqual(refreshed.open!.answered, [])
})

test('o is a key whenever the picker holds the keys: early it builds nothing, offered it builds, in the line a letter', () => {
  assert.deepEqual(paneKey(ready, 'o'), { type: 'approve' })
  assert.deepEqual(paneKey(ready, 'O'), { type: 'approve' }) // shift as the host's hotkeys read it
  const early = step(ready, paneKey(ready, 'o')!)
  assert.deepEqual(early.effects, []) // rows still wait: nothing is built
  assert.deepEqual(early.state, ready) // and nothing moves: OK itself says how many are left
  assert.equal(step(answeredAll, paneKey(answeredAll, 'o')!).effects[0]?.kind, 'approve')
  const typing = run([{ type: 'press', stop: ready.open!.cursor }], ready).state // the change line open under a row
  assert.ok(typing.open?.changing)
  assert.equal(paneKey(typing, 'o'), null) // a letter of their words
  assert.deepEqual(paneKey(ready, 'y'), { type: 'yes' }) // as every other key of the picker's is taken
  assert.equal(paneKey(EMPTY, 'o'), null) // no picker, no key
})

test('a row goes back in its own words at a yes and at a no, with none the picker puts around it', () => {
  const row = (id: string, words: string, more = {}) => ({ ...PLAN.items[0]!, words, ledger: { ...PLAN.items[0]!.ledger, id }, ...more })
  const file = { ...PLAN, ledger: { asked: 'Something else.' }, items: [row('U1', 'Tags match exactly.'), row('U2', 'Say when it is OK?'),
    { ...PLAN.items.at(-1)!, words: 'The README names every command.' }] }
  const { state } = run([proposed(file)])
  const sent = (id: string) => declineText(run([{ type: 'go', stop: id }, { type: 'no' }], state).state.open!).split('\n').at(-1)
  assert.deepEqual(rowsOf(state.open!).map(r => r.text.trim()), ['1  Tags match exactly. OK?', '2  Say when it is OK?', '3  Extra: The README names every command. Keep it?'])
  assert.deepEqual(rowsOf(state.open!).map(r => sent(r.id)), ['«Tags match exactly.»', '«Say when it is OK?»', '«The README names every command.»'])
  const yes = rowsOf(state.open!).flatMap(r => [{ type: 'go' as const, stop: r.id }, { type: 'yes' as const }])
  assert.deepEqual(answersTold(run(yes, state).state.open!).slice(1), ['  1   Tags match exactly.', '  2   Say when it is OK?', '  3   The README names every command.'])
})

test('a split of a step too large to review asks as one row among what is to answer, and no sends it back', () => {
  const said = 'Notes keep their order as they come.'
  const row = LABELS.splitStep.replace('{words}', said)
  const { state } = run([proposed({ ...PLAN, split: said })])
  assert.deepEqual(rowsOf(state.open!).filter(r => r.split).map(r => [r.text, r.status]), [[row, 'Review']])
  const drawn = plain(screen(state.open!, 78, 'notes', '', false, true)).join('\n')
  assert.ok(drawn.includes(LABELS.decideAsks) && drawn.indexOf(LABELS.decideAsks) < drawn.indexOf('Split «'), drawn)
  assert.deepEqual(run([{ type: 'approve' }], state).effects, []) // nothing built before it is answered
  const no = run([{ type: 'go', stop: 's0' }, { type: 'no' }], state).state
  assert.ok(declineText(no.open!).includes('Split «Notes keep their order'))
  assert.deepEqual(rowsOf(run([proposed(PLAN)]).state.open!).filter(r => r.split), [])
})

test('a step accepted without a review is told as not reviewed, never as closed', () => {
  const close = (ask: string) => ({
    id: '9', kind: 'close', place: '', holds: [], reason: { words: 'It is a lockfile.', about: 'Names are kept.' },
    items: [{ words: 'Names are kept.', owner: 'work', of: 'Every name is kept.', narrows: null, ask, ledger: { rests: [], parts: [] } }],
  })
  const told = (ask: string) => {
    const { state } = run([proposed(close(ask))])
    return answersTold(run([{ type: 'yes' }], state).state.open!).at(-1)
  }
  assert.ok(told('Accept this step as it stands, without a review?')?.endsWith(`Names are kept. · ${LABELS.counts.unreviewed}`))
  assert.ok(told('Keep this row as it stands, closed by you?')?.endsWith(`Names are kept. · ${LABELS.counts.rest}`))
})
