// What OK alone approves, where the person meets it, and what of theirs drops a plan: the picker asks only what is a
// choice of theirs, and one OK stands under the tasks.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { approveArgs, markOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { closedTold, EMPTY, step, stepOf, withdrawable } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { fit, groupRows, isOffered, noesOf, pageTo, paneScreen, plain, rowsOf, screen, toReview } from '../../hooks/band/view'
import type { Open, Picker, Place } from '../../types'
import { dropped, ELSEWHERE, opened, PIECES_FILE, proposed, QUIET_FILE, run, UNASKED_FILE, WORDED_FILE } from './fixtures'

const at = (s: Picker, ...events: Event[]): Picker => run(events, s).state
const drawn = (o: Open, width = 81) => plain(screen(o, width, 'notes', '', false, true)).join('\n')

test('a task in Claude’s words asks nothing: the plan opens on its tasks, and one enter builds it', () => {
  const s = run([proposed(WORDED_FILE)]).state, o = s.open!
  assert.deepEqual([toReview(o), o.group, o.cursor, isOffered(o)], [[], 'work', 'ok', true])
  for (const item of WORDED_FILE.items) if (item.owner === 'parts') assert.ok(drawn(o).includes(item.words), item.words) // each on screen
  assert.deepEqual(step(s, { type: 'press', stop: 'ok' }).effects, [{ kind: 'approve', id: o.id, args: approveArgs(o) }])
  assert.equal(rowsOf(run([proposed(UNASKED_FILE)]).state.open!).filter(r => r.status === 'Review').length, 2) // no message asked for these
})

test('what is a choice of theirs still asks, and OK then stands under the tasks', () => {
  const s = run([proposed(PIECES_FILE)]).state
  assert.deepEqual([s.open!.group, isOffered(s.open!)], ['decide', false])
  const asks = toReview(s.open!).length
  assert.ok(asks > 1)
  const last = at(s, ...Array.from({ length: asks - 1 }, (): Event => ({ type: 'yes' })))
  assert.deepEqual([last.open!.group, toReview(last.open!).length], ['decide', 1])
  const done = at(last, { type: 'yes' }).open!
  assert.deepEqual([done.group, done.cursor, isOffered(done)], ['work', 'ok', true]) // each task on screen above OK
  for (const row of groupRows(done, 'work').filter(r => /^c/.test(r.id))) assert.ok(drawn(done).includes(row.own!), row.own)
  const no = at(last, { type: 'no' }).open!
  assert.deepEqual([no.group, noesOf(no).length], ['decide', 1]) // a row marked no goes back from where it stands
})

test('a task of any length is whole on screen, at any width', () => {
  const long = `Notes are kept ${'in the order they came and '.repeat(20)}never lost.`
  const o = opened({ ...WORDED_FILE, items: WORDED_FILE.items.map((item, n) => (n ? item : { ...item, words: long })) })
  for (const width of [40, 81, 120]) {
    const text = drawn(o, width).split('\n').map(line => line.split('│')[0]!.trim()).join(' ').replace(/\s+/g, ' ') // less the column of checks
    assert.ok(text.includes(long), String(width))
    assert.ok(!text.includes('…'), String(width))
  }
})

test('a task taller than the pane is read whole a page at a time, down and up again', () => {
  const words = Array.from({ length: 120 }, (_, k) => `word${k}`), rows = 10
  const file = { ...WORDED_FILE, items: WORDED_FILE.items.map((item, n) => (n ? item : { ...item, words: words.join(' ') })) }
  const s = run([proposed(file)]).state, row = groupRows(s.open!, 'work')[0]!.id
  const sc = paneScreen(at(s, { type: 'go', stop: row }).open!, 81, rows, 'notes', '', false, true)
  const seen = new Set<string>(), tops: number[] = []
  const see = (top: number, paged: boolean) => {
    const win = fit(sc, rows, top, paged)
    assert.ok(win.lines.length + 1 <= rows)
    for (const line of win.lines) for (const x of line.segs) for (const word of x.text.match(/word\d+/g) ?? []) seen.add(word)
    return tops.push(win.top), win.top
  }
  let top = see(0, false)
  assert.ok(seen.size < words.length) // the pane holds no more than its beginning
  for (let to = pageTo(sc, rows, 1, top); to.stop === row; to = pageTo(sc, rows, 1, top)) top = see(top + to.lines, true)
  assert.deepEqual(words.filter(word => !seen.has(word)), [])
  assert.ok(tops.length > 2)
  for (let to = pageTo(sc, rows, -1, top); to.stop === row && to.lines; to = pageTo(sc, rows, -1, top)) top = see(top + to.lines, true)
  assert.equal(top, tops[0])
  assert.equal(fit(sc, rows, 5, false).top, tops[0]) // a move to it from elsewhere shows its beginning
})

test('a plan is dropped at the newest message of theirs alone, whole', async () => {
  const s = run([proposed(PIECES_FILE), proposed(ELSEWHERE)]).state, id = s.open!.id
  const drops = async (said: string, words = said) => withdrawable(at(s, { type: 'spoke', mark: await markOf(said) }).open!, await markOf(words))
  assert.equal(withdrawable(s.open!, 'drop it'), false) // no message of theirs
  assert.equal(withdrawable(s.open!, ''), false)
  assert.equal(await drops('Drop  it.', 'drop it'), true) // compared as typed, but for case, spaces and the last stop
  assert.equal(await drops('don’t drop it', 'drop it'), false) // a part of what they said is not what they said
  assert.equal(await drops('Drop it once the tests pass', 'Drop it'), false)
  const kept = at(s, { type: 'spoke', mark: 'drop it' }, { type: 'spoke', mark: 'No, keep it.' })
  assert.equal(withdrawable(kept.open!, 'drop it'), false) // an older one is no leave any more
  const pasted = `drop it\n${'a line of a log\n'.repeat(40)}`
  for (const paste of [pasted, 'see <pasted_content id="7">\ndrop it\n</pasted_content id="7">', '  ']) {
    assert.equal(await markOf(paste), '') // never a paste given back whole: they are asked for a line
    assert.equal(await drops(paste), false)
  }
  assert.ok(/^[0-9a-f]{64}$/.test(await markOf('drop it'))) // and none of their words is kept
  const gone = run(dropped(id), s)
  assert.deepEqual([gone.state.told, gone.effects], [[closedTold(id)], [{ kind: 'withdrawn', id }, { kind: 'load', id: 'p2' }]])
})

test('a withdrawal that comes late takes nothing: another plan, a newer message or an answer came before it', () => {
  const s = run([proposed(PIECES_FILE), proposed(ELSEWHERE)]).state, id = s.open!.id
  const said = at(s, { type: 'spoke', mark: 'drop it' }), late: Event = { type: 'withdrawn', id, mark: 'drop it' }
  const next = at(said, late, proposed(ELSEWHERE), { type: 'spoke', mark: 'drop it' }) // it left already, and p2 is open
  const newer: Event[] = [{ type: 'spoke', mark: 'keep it' }, { type: 'changed', text: 'keep it' }, { type: 'yes' }]
  for (const now of [next, ...newer.map(e => at(said, e))]) {
    const { state, effects } = step(now, late)
    assert.deepEqual([state.open?.id, state.told, effects], [now.open?.id, now.told, []])
  }
})

test('a withdrawal asked in one project takes nothing of another, whose plan has the same number and the same message', () => {
  const here: Place = { folder: '/m/a', root: '/a', name: 'a' }, there: Place = { folder: '/m/b', root: '/b', name: 'b' }
  const said: Event = { type: 'spoke', mark: 'drop it' }
  const one = at(EMPTY, { type: 'arrived', at: here }, proposed(PIECES_FILE), said)
  const both = at(one, { type: 'arrived', at: there }, proposed(PIECES_FILE), said)
  const late = stepOf(both, { type: 'withdrawn', id: both.open!.id, mark: 'drop it' }, here)
  assert.deepEqual(late.state.open, both.open) // the plan of the project they are in now
  assert.equal(late.state.away?.['/m/a']?.open, null)
  assert.deepEqual(late.effects, [{ kind: 'withdrawn', id: both.open!.id }])
})

test('it is dropped at that message closed by esc too, in a later turn, and from the line under a row', () => {
  const s = run([proposed(PIECES_FILE)]).state
  const aside = at(s, { type: 'aside' }, { type: 'spoke', mark: 'forget that plan' })
  assert.equal(aside.open!.aside, true) // their message alone changes nothing: the plan waits
  assert.equal(at(aside, { type: 'withdrawn', id: aside.open!.id, mark: 'forget that plan' }).open, null)
  const later = at(s, { type: 'changed', text: 'drop it' }, { type: 'spoke', mark: 'drop it' }, { type: 'turned' })
  assert.equal(at(later, { type: 'withdrawn', id: later.open!.id, mark: 'drop it' }).open, null)
  const row = at(s, { type: 'press' }, { type: 'submit', text: 'drop all of it' }, { type: 'spoke', mark: 'drop all of it' })
  assert.equal(at(row, { type: 'withdrawn', id: row.open!.id, mark: 'drop all of it' }).open, null)
})

test('whatever they do in the picker after that message keeps the plan', () => {
  const s = run([proposed(PIECES_FILE)]).state
  const said = at(s, { type: 'spoke', mark: 'drop it' })
  assert.equal(withdrawable(said.open!, 'drop it'), true)
  for (const act of [{ type: 'yes' }, { type: 'no' }, { type: 'resume' }, { type: 'submit', text: '' }] as Event[]) {
    const later = at(said, act)
    assert.equal(at(later, { type: 'withdrawn', id: later.open!.id, mark: 'drop it' }).open!.id, s.open!.id, act.type)
  }
  const quiet = run([proposed(QUIET_FILE)]).state // an OK that waits for a call to end is the newer word
  const waits = at(quiet, { type: 'spoke', mark: 'drop it' }, { type: 'approve' }, { type: 'waits', id: quiet.open!.id })
  assert.equal(waits.open!.given, true)
  assert.equal(at(waits, { type: 'withdrawn', id: waits.open!.id, mark: 'drop it' }).open!.given, true)
  const then = at(waits, { type: 'spoke', mark: 'No, drop it.' }) // until they say so again
  assert.equal(at(then, { type: 'withdrawn', id: then.open!.id, mark: 'No, drop it.' }).open, null)
})
