// What the picker tells of a reviewer asked once a step before the plan is approved: who gets what and how often, right
// above OK; the most calls a step and the plan can take; and a question where the plan was approved elsewhere. Plain
// data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { approveArgs, shownOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { answersTold } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { fit, groupOf, groupRows, noesOf, plain, screen } from '../../hooks/band/view'
import type { Lens, Open } from '../../types'
import { PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'

const TICKED = {
  plan: 'up to {n} for the plan', again: '{n} for each later revision of a step', papers: 'one more for documents',
  later: 'the same reviewer also sees later revisions for {lenses}',
}
const ONCE = 'made-up/large at medium · once per step · up to $2.00 per plan'
const own = (name: string, on: boolean, more: object = {}): Lens => ({
  name, asks: 'made up', on, who: 'made-up/large medium', once: true, by: `${ONCE} · code sent to Made-up`, papers: `${ONCE} · code and documents sent to Made-up`, ...more })
const scope = (on = true): Lens => ({ name: 'scope', asks: 'made up', on, who: 'opus medium' })
const beside = (name: string, on = true): Lens => ({ name, asks: 'made up', on, who: 'opus medium' })
const papers = (on: boolean): Lens => ({ name: 'documents', asks: 'documents too', on, note: 'made up' })
const open = (lenses: Lens[], raw = QUIET_FILE, ticked: object = TICKED, events: Event[] = []): Open =>
  run([{ ...proposed(raw), lenses, ticked } as Event, ...events]).state.open!
const drawn = (o: Open, width = 200) => plain(screen(o, width, '/home/a/shop', '', false, true)).map(l => l.trim())
const flat = (o: Open) => drawn(o, 70).join(' ').replace(/\s+/g, ' ')
const inLenses: Event = { type: 'group', to: 'lenses' }

test('whoever is asked once is named right above OK, in Decide and wherever OK stands', () => {
  const o = open([scope(), own('security', true), own('failures', false)])
  const line = `Security · ${ONCE} · code sent to Made-up`
  assert.equal(groupOf(o), 'work') // nothing to answer: the plan opens on its work, one enter from approval
  assert.ok(flat(o).includes(`${line} ${LABELS.cursor} ${LABELS.ok}`), flat(o))
  assert.ok(flat({ ...o, group: 'decide' }).includes(line))
  const asking = open([scope(), own('security', true)], PIECES_FILE)
  assert.ok(flat({ ...asking, group: 'decide' }).includes(line)) // before each question is answered too
})

test('where the list is taller than the pane, they stay in view above OK', () => {
  const o = open([scope(), own('security', true)])
  const sc = screen(o, 100, '/home/a/shop', '', false, true, true)
  const seen = fit(sc, sc.head + 6, 0).lines
  assert.ok(seen.length < sc.lines.length)
  assert.ok(plain({ ...sc, lines: seen }).join(' ').includes('Security · made-up/large'))
})

test('one who is not ticked, or is asked at every version, is not told there', () => {
  assert.ok(!flat(open([scope(), own('security', false)])).includes('Made-up'))
  assert.ok(!flat(open([scope(), own('security', true, { once: undefined })])).includes('Made-up'))
})

test('two lenses of one reviewer stand on one line, and take one call', () => {
  const o = open([scope(), own('security', true), own('failures', true)])
  assert.ok(flat(o).includes(`Security, Failures · ${ONCE}`), flat(o))
  assert.ok(drawn({ ...o, group: 'lenses' }).includes('2 model calls for each finished step'))
})

test('what is sent changes at once with the tick for documents', () => {
  const o = open([scope(), own('security', true), papers(false)], QUIET_FILE, TICKED, [inLenses, { type: 'press', stop: 'l2' }])
  assert.ok(flat({ ...o, group: 'decide' }).includes('code and documents sent to Made-up'), flat(o))
  assert.ok(flat(o).includes('code and documents sent to Made-up'))
})

test('a reviewer who sees each later version all the same is told, with what for', () => {
  const o = open([scope(), own('security', true, { who: 'opus medium' }), beside('failures')])
  assert.ok(flat(o).includes('the same reviewer also sees later revisions for Scope, Failures'), flat(o))
  assert.ok(!flat(open([scope(), own('security', true)])).includes('later revisions'))
})

test('the tab counts the most calls a step, the plan and a step done again can take', () => {
  const steps = groupRows(open([scope()]), 'work').filter(r => r.id.startsWith('w')).length
  assert.ok(steps > 1)
  const tab = (...lenses: Lens[]) => {
    const lines = drawn(open(lenses, QUIET_FILE, TICKED, [inLenses]))
    return lines.slice(lines.findIndex(l => l.includes('for each finished step'))).slice(0, 4)
  }
  assert.deepEqual(tab(scope()).slice(0, 2), ['1 model call for each finished step', `up to ${steps} for the plan`])
  assert.deepEqual(tab(scope(), own('security', true)).slice(0, 3),
    ['2 model calls for each finished step', `up to ${2 * steps} for the plan`, '1 for each later revision of a step'])
  assert.deepEqual(tab(scope(), beside('failures'), own('security', true), papers(true)), // the lens that goes with the rows apart from them
    ['2 model calls for each finished step', 'one more for documents', `up to ${3 * steps} for the plan`, '2 for each later revision of a step'])
  assert.deepEqual(tab(scope(false), beside('failures'), papers(true)).slice(0, 2), // with Scope off that is its one call
    ['1 model call for each finished step', `up to ${steps} for the plan`])
  assert.ok(tab(scope(false), own('security', true)).includes('0 for each later revision of a step'))
})

test('steps in other words are told only where a reviewer asked once is ticked', () => {
  const fresh = { ...TICKED, fresh: 'new or reworded steps · 2' }
  assert.ok(flat(open([scope(), own('security', true)], QUIET_FILE, fresh)).includes('reworded steps · 2'))
  assert.ok(!flat(open([scope(), own('security', false)], QUIET_FILE, fresh)).includes('reworded'))
})

const ELSEWHERE = { ...TICKED, elsewhere: '{lenses} · one look here too.' }
const TAKEN = { ...QUIET_FILE, kind: 'take', plan: 'made-up' }

test('a plan approved elsewhere asks before the first call of a reviewer asked once', () => {
  const o = open([scope(), own('security', true)], TAKEN, ELSEWHERE)
  const asks = groupRows(o, 'decide')
  assert.deepEqual([groupOf(o), asks.map(r => [r.text, r.status])], ['decide', [[`Security · one look here too. ${LABELS.isOk}`, 'Review']]])
  assert.ok(!run([{ type: 'approve' }], { ...run([]).state, open: o }).effects.some(fx => fx.kind === 'approve')) // OK waits for it
  assert.deepEqual(groupRows(open([scope(), own('security', false)], TAKEN, ELSEWHERE), 'decide'), []) // nobody is asked once
})

test('a yes there lets it look, and a no leaves it out and builds all the same', () => {
  const from = { ...run([]).state, open: open([scope(), own('security', true), beside('failures')], TAKEN, ELSEWHERE) }
  const ticks = (type: 'yes' | 'no') => {
    const done = run([{ type } as Event], from).state
    assert.deepEqual([noesOf(done.open!), answersTold(done.open!)], [[], []]) // the approval carries it out: nothing is told
    const [fx] = run([{ type: 'approve' }], done).effects.filter(each => each.kind === 'approve')
    const args = approveArgs(done.open!)
    assert.ok(fx)
    return args[args.indexOf('--lenses') + 1]
  }
  assert.equal(ticks('yes'), 'scope,security,failures')
  assert.equal(ticks('no'), 'scope,failures')
  const alone = run([{ type: 'no' }], { ...from, open: open([scope(false), own('security', true)], TAKEN, ELSEWHERE) }).state.open!
  assert.equal(approveArgs(alone).at(-1), 'scope') // a plan is never left with nothing to look for
})

test('`show` gives the picker who is asked once, with what, and the words of the calls', () => {
  const lens = { name: 'security', asks: 'b', on: true, by: 'x', papers: 'y', who: 'z', once: true }
  const said = { exitCode: 0, stderr: '', stdout: JSON.stringify({ proposal: QUIET_FILE, shown: 'a', check: 'on', lenses: [lens], ticked: { ...TICKED, odd: 1 } }) }
  assert.deepEqual([shownOf(said, '1')?.lenses, shownOf(said, '1')?.ticked], [[lens], TICKED])
})
