// What the picker tells of a reviewer asked once a step before the plan is approved: the most calls a step and the plan
// can take, and a question where the plan was approved elsewhere. Who gets what stands in the tab Lenses
// (lenses-tab.spec.ts). Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { approveArgs, shownOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { answersTold } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { groupOf, groupRows, noesOf, plain, screen } from '../../hooks/band/view'
import type { Lens, Open } from '../../types'
import { proposed, QUIET_FILE, run } from './fixtures'

const TICKED = {
  plan: 'up to {n} for the plan', again: '{n} for each later revision of a step', papers: 'one more for documents',
  later: 'the same reviewer also sees later revisions for {lenses}',
}
const ONCE = 'made-up/large at medium · once per step · up to $2.00 per plan'
const own = (name: string, on: boolean, more: object = {}): Lens => ({
  name, asks: 'made up', on, who: 'made-up/large medium', once: true, apart: true, by: `${ONCE} · code sent to Made-up`, papers: `${ONCE} · code and documents sent to Made-up`, ...more })
const scope = (on = true): Lens => ({ name: 'scope', asks: 'made up', on, who: 'opus medium' })
const beside = (name: string, on = true): Lens => ({ name, asks: 'made up', on, who: 'opus medium' })
const papers = (on: boolean): Lens => ({ name: 'documents', asks: 'documents too', on, note: 'made up' })
const open = (lenses: Lens[], raw = QUIET_FILE, ticked: object = TICKED, events: Event[] = []): Open =>
  run([{ ...proposed(raw), lenses, ticked } as Event, ...events]).state.open!
const drawn = (o: Open, width = 200) => plain(screen(o, width, '/home/a/shop', '', false, true)).map(l => l.trim())
const flat = (o: Open) => drawn(o, 70).join(' ').replace(/\s+/g, ' ')
const inLenses: Event = { type: 'group', to: 'lenses' }

test('two lenses of one reviewer take one call', () => {
  const o = open([scope(), own('security', true), own('failures', true)])
  assert.ok(drawn({ ...o, group: 'lenses' }).includes('2 model calls for each finished step'))
})

test('a reviewer who sees each later version all the same is told under d, with what for', () => {
  const told = (...lenses: Lens[]) => groupRows(open(lenses), 'lenses')[1]!.details
  assert.deepEqual(told(scope(), own('security', true, { who: 'opus medium' }), beside('failures')), ['the same reviewer also sees later revisions for Scope, Failures'])
  assert.deepEqual(told(scope(), own('security', true)), [])
})

test('the tab counts the most calls a step, the plan and a step done again can take', () => {
  const steps = groupRows(open([scope()]), 'work').filter(r => r.id.startsWith('w')).length
  assert.ok(steps > 1)
  const tab = (...lenses: Lens[]) => {
    const lines = drawn(open(lenses, QUIET_FILE, TICKED, [inLenses]))
    return lines.slice(lines.findIndex(l => l.includes('for each finished step'))).slice(0, 4)
  }
  assert.deepEqual(tab(scope()).slice(0, 2), ['1 model call for each finished step', `up to ${steps + 2} for the plan`]) // the two calls of its end among them
  assert.deepEqual(tab(scope(), own('security', true)).slice(0, 3),
    ['2 model calls for each finished step', `up to ${2 * steps + 2} for the plan`, '3 for each later revision of a step'])
  assert.deepEqual(tab(scope(), beside('failures'), own('security', true), papers(true)), // the lens that goes with the rows apart from them
    ['2 model calls for each finished step', 'one more for documents', `up to ${3 * steps + 2} for the plan`, '4 for each later revision of a step'])
  assert.deepEqual(tab(scope(false), beside('failures'), papers(true)).slice(0, 2), // with Scope off that is its one call
    ['1 model call for each finished step', `up to ${steps} for the plan`])
  assert.ok(tab(scope(false), own('security', true)).includes('0 for each later revision of a step'))
})

test('steps in other words are told only where a reviewer asked once is ticked', () => {
  const fresh = { ...TICKED, fresh: 'new or reworded steps · 2' }
  assert.ok(flat(open([scope(), own('security', true)], QUIET_FILE, fresh, [inLenses])).includes('reworded steps · 2'))
  assert.ok(!flat(open([scope(), own('security', false)], QUIET_FILE, fresh, [inLenses])).includes('reworded'))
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
  const lens = { name: 'security', asks: 'b', on: true, by: 'x', papers: 'y', who: 'z', once: true, apart: true, more: ['w'] }
  const said = { exitCode: 0, stderr: '', stdout: JSON.stringify({ proposal: QUIET_FILE, shown: 'a', check: 'on', lenses: [lens], ticked: { ...TICKED, odd: 1 } }) }
  assert.deepEqual([shownOf(said, '1')?.lenses, shownOf(said, '1')?.ticked], [[lens], TICKED])
})
