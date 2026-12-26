// The tab Lenses: under what each lens looks for, who reviews it and who gets the code; the rest under d; and nothing of
// a reviewer in any other tab, nor above OK.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { shownOf } from '../../hooks/band/frameloop'
import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import type { Event } from '../../hooks/band/picker'
import { footerText, plain, screen } from '../../hooks/band/view'
import type { Group, Lens, Open } from '../../types'
import { PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'

const SAME = 'same as Scope'
const TICKED = { plan: 'up to {n} for the plan', again: '{n} for each later revision', later: 'the same reviewer also sees later revisions for {lenses}', fresh: 'new or reworded steps · 2' }
// Every lens with a reviewer of its own but one, as `show` answers them.
const LENSES = [
  { name: 'scope', asks: 'reviews each change', on: true, by: 'large · code sent to made-up', more: ['openrouter/made-up/large at high', 'billed to your router’s account'], who: 'large high' },
  { name: 'security', asks: 'looks for exposed secrets', on: true, by: SAME, papers: `${SAME} · code and documents sent to made-up`, more: ['reviewed together with Scope, in one call'], who: 'large high' },
  { name: 'concurrency', asks: 'looks for operations that interfere', on: false, by: 'opus · code sent to Anthropic', papers: 'opus · code and documents sent to Anthropic', more: ['opus at medium', 'on your Claude sign-in'], who: 'opus medium', apart: true },
  { name: 'failures', asks: 'looks for data loss', on: true, by: 'small · once per step · code sent to other', papers: 'small · once per step · code and documents sent to other',
    more: ['openrouter/other/small', 'up to 16,000 input tokens · up to $2.00 per plan', 'billed to your router’s account'], who: 'small', once: true, apart: true },
  { name: 'documents', asks: 'lets the lenses read documents', on: false, note: 'only the lenses read documents' },
] as Lens[]
const open = (events: Event[] = [], lenses: Lens[] = LENSES, raw: object = PIECES_FILE): Open =>
  run([{ ...proposed(raw as typeof PIECES_FILE), lenses, ticked: TICKED } as Event, ...events]).state.open!
const inLenses: Event = { type: 'group', to: 'lenses' }
const lines = (o: Open, width = 100) => plain(screen(o, width, 'notes', '', false, true))
const under = (o: Open, name: string, width = 100) => { // the lines of a lens after its first
  const all = lines(o, width)
  const from = all.findIndex(l => l.includes(`] ${name}`))
  const to = all.findIndex((l, n) => n > from && (l.includes('] ') || !l.trim()))
  return all.slice(from + 1, to)
}

test('each lens names under what it looks for who reviews it and who gets the code, in one column', () => {
  const o = open([inLenses])
  assert.deepEqual(['Scope', 'Security', 'Concurrency', 'Failures'].map(name => under(o, name).map(l => l.trim())),
    [['large · code sent to made-up'], [SAME], ['opus · code sent to Anthropic'], ['small · once per step · code sent to other']])
  const column = lines(o).find(l => l.includes('reviews each change'))!.indexOf('reviews each change')
  for (const l of LENSES) for (const each of under(o, `${l.name[0]!.toUpperCase()}${l.name.slice(1)}`)) assert.equal(each.search(/\S/), column, each)
  assert.ok(screen(o, 100, 'notes', '', false, true).lines.filter(l => l.kind === 'note').every(l => l.segs.at(-2)?.tone === 'dim' || l.segs.at(-1)?.tone === 'dim'))
})

test('with the documents ticked, each that reads them says that they go too, and the rows of the plan do not', () => {
  const o = open([inLenses, { type: 'press', stop: 'l4' }])
  assert.deepEqual(under(o, 'Scope').map(l => l.trim()), ['large · code sent to made-up'])
  assert.deepEqual(under(o, 'Security').map(l => l.trim()), [`${SAME} · code and documents sent to made-up`])
  assert.ok(under(o, 'Failures').join(' ').includes('code and documents sent to other'))
})

test('d gives how hard they think, what they may use and who is billed, a line each, and who sees more than once', () => {
  const at = (stop: string, lenses = LENSES) => open([inLenses, { type: 'focus', stop }, { type: 'details' }], lenses)
  assert.deepEqual(under(at('l3'), 'Failures').map(l => l.trim()).slice(1), LENSES[3]!.more)
  assert.deepEqual(under(at('l1'), 'Security').map(l => l.trim()).slice(1), LENSES[1]!.more)
  assert.ok(footerText(screen(at('l3'), 100, 'notes', '', false, true).foot).includes('d: details'))
  assert.ok(!footerText(screen(at('l4'), 100, 'notes', '', false, true).foot).includes('d: details')) // the documents have none
  const both = LENSES.map(l => (l.name === 'failures' ? { ...l, who: 'large high' } : l))
  assert.ok(under(at('l3', both), 'Failures').some(l => l.includes('also sees later revisions for Scope, Security')))
})

test('no line about a reviewer stands in any other tab, nor above OK', () => {
  for (const raw of [PIECES_FILE, QUIET_FILE]) {
    for (const to of ['decide', 'work', 'checks'] as Group[]) {
      const text = lines(open([{ type: 'group', to }], LENSES, raw)).join('\n')
      assert.doesNotMatch(text, /made-up|sent to|once per step|opus|same as Scope/)
    }
  }
  const all = lines(open([inLenses], LENSES, QUIET_FILE))
  assert.equal(all[all.findIndex(l => l.includes(LABELS.ok)) - 1], '') // a blank line alone
})

test('the calls are counted by who reviews, and the steps in other words told beside them', () => {
  const said = lines(open([inLenses])).map(l => l.trim())
  assert.ok(said.includes('2 model calls for each finished step') && said.includes('new or reworded steps · 2'))
  const every = lines(open([inLenses], LENSES.map(l => ({ ...l, once: undefined })))).map(l => l.trim())
  assert.ok(!every.includes('new or reworded steps · 2')) // told only where one is asked once
})

test('in any width a line of the tab stays in the pane, and says all it has to', () => {
  for (let width = 30; width <= 110; width++) {
    const o = open([inLenses, { type: 'focus', stop: 'l3' }, { type: 'details' }])
    for (const l of lines(o, width).slice(4, -1)) assert.ok(cells(l) <= width || l.includes('1: '), `${width}: ${l}`)
    assert.ok(under(o, 'Failures', width).join('').replace(/\s/g, '').includes(LENSES[3]!.more![1]!.replace(/\s/g, '')), `${width}`)
  }
})

test('what `show` answers of a lens is read back whole', () => {
  const answer = { proposal: PIECES_FILE, shown: 'a', check: 'on', lenses: LENSES.map(l => ({ ...l, once: !!l.once, apart: !!l.apart, papers: l.papers ?? null })), ticked: TICKED }
  assert.deepEqual(shownOf({ exitCode: 0, stderr: '', stdout: JSON.stringify(answer) }, '1')?.lenses, LENSES)
})

test('a lens reviewed as Scope is says it goes with it only while Scope is ticked', () => {
  const o = open([inLenses, { type: 'press', stop: 'l0' }, { type: 'focus', stop: 'l1' }, { type: 'details' }])
  assert.deepEqual(under(o, 'Security').map(l => l.trim()), [SAME])
  const own = open([inLenses, { type: 'press', stop: 'l0' }, { type: 'focus', stop: 'l3' }, { type: 'details' }])
  assert.deepEqual(under(own, 'Failures').map(l => l.trim()).slice(1), LENSES[3]!.more)
})
