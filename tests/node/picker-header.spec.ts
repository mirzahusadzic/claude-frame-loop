// The picker's header: one line, the project at its left and the lenses that are on at its right, set apart from the
// tabs; and the tab shown, told by the background it stands on.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import type { Lens, Open } from '../../types'
import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import { barRows, heightOf, paneScreen, plain, screen } from '../../hooks/band/view'
import { PIECES_FILE, proposed, run } from './fixtures'

const NAMES = ['scope', 'security', 'concurrency', 'failures', 'documents']
// The lenses as a plan offers them, those of `on` ticked; the last, which is none of them, lets them read documents.
const offered = (...on: string[]): Lens[] => NAMES.map(name => ({ name, asks: `what ${name} asks`, on: on.includes(name) }))
const opened = (lenses: Lens[] = [], check: 'on' | 'off' = 'on'): Open => {
  const o = run([{ ...proposed(PIECES_FILE), check, ...(lenses.length ? { lenses } : {}) } as ReturnType<typeof proposed>]).state.open
  assert.ok(o)
  return o
}
const drawn = (o: Open, width = 110, alert = '') => screen(o, width, 'notes', alert, false, true)
const top = (o: Open, width = 110, alert = '') => plain(drawn(o, width, alert)).slice(0, drawn(o, width, alert).head)
const TWO = offered('scope', 'security')

test('the header is one line: the project at its left, the lenses that are on at its right, by their names', () => {
  const line = top(opened(TWO))[0]!
  assert.ok(line.startsWith(' frame-loop · notes  '), line)
  assert.ok(line.endsWith('  lenses · Scope, Security'), line)
  assert.equal(cells(line), 109) // up to a margin of one cell, as its left has
  assert.deepEqual(top(opened(TWO)).slice(1), ['', plain(drawn(opened(TWO)))[2], '']) // nothing else but the tabs
  assert.ok(top(opened(offered(...NAMES)))[0]!.endsWith('  lenses · Scope, Security, Concurrency, Failures')) // as the tab counts them
})

test('nothing is said there of who reviews or who gets the code, whoever each lens has', () => {
  const each = TWO.map(l => ({ ...l, who: `made-up/${l.name} high`, by: `made-up/${l.name} at high · code sent to made-up` }))
  assert.equal(top(opened(each))[0], top(opened(TWO))[0])
  assert.equal(top(opened())[0], ' frame-loop · notes') // a plan that offers none, as one check amended
})

test('the names follow each tick at once', () => {
  let s = { open: opened(TWO), waiting: [], told: [], ever: true, closing: '' } as Parameters<typeof run>[1]
  const on = () => top(s!.open!)[0]!.split('lenses · ')[1]
  s = run([{ type: 'group', to: 'lenses' }, { type: 'focus', stop: 'l3' }, { type: 'tick' }], s).state
  assert.equal(on(), 'Scope, Security, Failures')
  s = run([{ type: 'focus', stop: 'l1' }, { type: 'tick' }], s).state
  assert.equal(on(), 'Scope, Failures')
})

test('a check that is off stands after the project, in words', () => {
  assert.equal(top(opened([], 'off'))[0], ` frame-loop · notes · ${LABELS.checkOff}`)
  assert.ok(top(opened(TWO, 'off'))[0]!.includes(`notes · ${LABELS.checkOff}  `))
})

test('lenses the line has no room for go whole on lines of their own right under it', () => {
  const all = offered(...NAMES)
  for (const [lenses, width] of [[TWO, 40], [all, 60], [all, 44], [all, 30]] as const) {
    const lines = top(opened(lenses), width, 'a failure')
    const told = lines.slice(1, lines.findIndex(each => each.includes('a failure')))
    assert.equal(lines[0], ' frame-loop · notes')
    assert.equal(told.map(each => each.trim()).join(' '), `lenses · ${lenses === TWO ? 'Scope, Security' : 'Scope, Security, Concurrency, Failures'}`)
    assert.ok(lines.every(each => cells(each) <= width || each.includes('1: ')), lines.join('\n'))
  }
  assert.equal(top(opened(TWO), 47)[0], ' frame-loop · notes   lenses · Scope, Security') // three cells between
  assert.equal(top(opened(TWO), 46)[0], ' frame-loop · notes')
})

test('a blank line stands above and below the tabs, and both go first where the pane is short', () => {
  const whole = drawn(opened(TWO), 90)
  const at = whole.lines.findIndex(l => l.kind === 'groups')
  assert.deepEqual([whole.lines[at - 1]!.kind, whole.lines[at + 1]!.kind, whole.head], ['gap', 'gap', at + 2])
  const roomy = paneScreen(opened(TWO), 90, heightOf(whole), 'notes', '', false, true)
  assert.deepEqual(plain(roomy), plain(whole))
  const short = paneScreen(opened(TWO), 90, heightOf(whole) - 1, 'notes', '', false, true)
  assert.ok(!short.lines.some(l => l.kind === 'gap'))
  assert.equal(short.lines[short.head - 1]!.kind, 'groups')
  assert.ok(!short.foot.keys.some(k => k.key === LABELS.keys.page)) // with them gone it fits, so nothing is paged
})

test('the tab shown is the one that stands on a background, with no mark before it', () => {
  const bar = (o: Open) => drawn(o).lines.find(l => l.kind === 'groups')!
  const lit = (o: Open) => bar(o).segs.filter(x => x.tone === 'tab').map(x => x.text)
  assert.deepEqual(lit(opened()), [' 1: Decide 3 '])
  const work = run([{ type: 'group', to: 'work' }], { open: opened(), waiting: [], told: [], ever: true, closing: '' }).state.open!
  assert.deepEqual(lit(work), [' 2: Work 3 '])
  assert.ok(!bar(work).segs.some(x => x.text.includes(LABELS.cursor)))
  const band = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8') // as the host draws it
  assert.ok(band.includes('backgroundColor={t.lit ? TAB : undefined}'))
  assert.ok(band.includes('{t.lit ? <Text bold>{t.label}</Text> : <Text dimColor>{t.label}</Text>}'))
})

test('tabs too many for the width go on in a row of their own, each whole and starting in the same cell', () => {
  const tabs = ['1: Decide 4', '2: Work 3', '3: Found 3', '4: Checks 5', '5: Lenses 4']
  assert.deepEqual(barRows(tabs, 109), [' 1: Decide 4   2: Work 3   3: Found 3   4: Checks 5   5: Lenses 4 '])
  assert.deepEqual(barRows(tabs, 39), [' 1: Decide 4   2: Work 3   3: Found 3  ', ' 4: Checks 5   5: Lenses 4 '])
  for (let width = 14; width < 90; width++) for (const row of barRows(tabs, width)) assert.ok(cells(row) <= width + 1, `${width} ${row}`)
})
