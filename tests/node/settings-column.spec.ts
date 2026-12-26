// One column for the settings pane: whatever a tab holds starts where the recipes' names start, a list that opens stands
// two cells further in, and what wraps goes on under itself. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { pressed, refusedOf, settingsOf, settingsScreen, type Line } from '../../hooks/band/settings'
import { cells } from '../../hooks/band/cells'
import type { Offer } from '../../types'
import { rowsShown } from './pane'

const COLUMN = 4 // where the names of the recipes start, past the mark of the one picked
const ROUTED = 'openrouter/made-up/large-with-a-long-name'
const choice = (model: string, costs: string) => ({ model, who: model, costs, said: `${model} · ${costs}`, efforts: ['low', 'medium'], priced: true })
const lens = (name: string, reviewer: unknown, who: string) => ({ name, asks: `Looks for what a made-up lens named ${name} looks for`, reviewer, who, said: `frame-loop: reviewer · ${who}` })
const RECIPES = [
  { name: 'plain', said: 'plain · one reviews all', needs: '', sets: [{ name: 'scope', model: 'opus', effort: 'medium' }] },
  { name: 'apart', said: 'set apart · one reviews, and another reviews failures once per step, with limits', needs: '', sets: [{ name: 'failures', model: ROUTED, effort: 'low' }] },
]
const answer: Ran = { exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus at medium', router: 'made up: the router is away', at: '{model} at {effort}', choices: [choice('opus', 'code sent to A'), choice(ROUTED, 'code sent to B')],
  same: { model: 'scope', who: 'same as Scope', costs: 'one call', said: 'same as Scope', efforts: [] },
  thinks: 'effort', often: { asked: 'often', every: 'every revision', once: 'once per step' }, limited: 'limits', recipe: 'recipes', recipes: RECIPES,
  limits: [{ name: 'reads', asked: 'input tokens per call', none: 'no limit', offers: [{ value: '16', said: '16', whole: 'at most 16' }] }],
  lenses: [lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('failures', { model: ROUTED, effort: null }, ROUTED)] }) }
const opened = (): Offer => pressed(pressed(refusedOf(settingsOf(answer)!, 'frame-loop: reviewer · made up'), { of: 'failures' }), { effort: 'low' })
const SIZES = [[108, 60], [76, 60], [60, 14], [44, 60], [44, 9]] as const
// Every state of the pane: each tab, and each of its lists open, at each size.
const states = function* (): Generator<{ named: string; s: Offer; width: number; lines: Line[] }> {
  for (const tab of ['scope', 'failures', 'recipes']) {
    const s = refusedOf(pressed(opened(), { of: tab }), 'frame-loop: reviewer · made up')
    for (const list of ['', ...settingsScreen(s).rows.map(r => r.key)]) {
      const shown = list ? pressed(s, { list }) : s
      for (const [width, rows] of SIZES) yield { named: `${tab} ${list} ${width}x${rows}`, s: shown, width, lines: settingsScreen(shown, width, rows).lines }
    }
  }
}
const startOf = (row: string) => row.length - row.trimStart().length
const marked = (row: string) => row.trimStart().replace(new RegExp(`^${LABELS.cursor} `), '')
// Where the words of a line start, past the mark of what is picked.
const wordsAt = (row: string) => startOf(row) + (marked(row) === row.trimStart() ? 0 : 2)
const apart = (l: Line) => l.tabs || l.key === 'keys' || l.key.startsWith('blank-')

test('whatever a tab holds starts in the column of the recipes\' names', () => {
  const seen = new Set<string>()
  for (const { named, s, width, lines } of states()) {
    for (const l of lines.filter(each => !apart(each) && !offeredIn(s, each))) {
      seen.add(l.key.replace(/-.*/, ''))
      assert.equal(wordsAt(rowsShown(l, width)[0]!), COLUMN, `${named}: ${l.key}`)
    }
  }
  for (const key of ['name', 'asks', 'router', 'model', 'effort', 'often', 'limits', 'costs', 'refused', 'save', 'recipe', 'who']) assert.ok(seen.has(key), key)
})
// Whether a line is of the list that is open under a row.
const offeredIn = (s: Offer, l: Line) => !!s.list && !['name', 'asks', 'router', 'refused', 'save'].includes(l.key) && !settingsScreen(s).rows.some(r => r.key === l.key)

test('a list that opens stands two cells further in than its row, the heads over what they are of', () => {
  let heads = 0
  for (const { named, s, width, lines } of states()) {
    if (!s.list) continue
    const under = lines.filter(l => !apart(l) && offeredIn(s, l))
    assert.ok(under.length, named)
    for (const l of under) {
      const row = rowsShown(l, width)[0]!
      const head = l.key.startsWith('head-')
      heads += Number(head)
      assert.equal(wordsAt(row), head ? COLUMN + 2 : COLUMN + 4, `${named}: ${row}`)
      if (marked(row) !== row.trimStart()) assert.equal(startOf(row), COLUMN + 2, `${named}: ${row}`)
    }
  }
  assert.ok(heads)
})

test('what wraps goes on in the column it began in, and nothing runs past the pane', () => {
  let wrapped = 0
  for (const { named, width, lines } of states()) {
    for (const l of lines.filter(each => !each.tabs)) {
      const rows = rowsShown(l, width)
      assert.ok(rows.every(row => cells(row) < width), `${named}: ${rows.join('|')}`)
      if (l.key === 'keys') continue
      for (const row of rows.slice(1)) {
        wrapped++
        assert.ok(startOf(row) >= wordsAt(rows[0]!), `${named}: ${rows.join('|')}`)
      }
    }
  }
  assert.ok(wrapped)
})

test('the bar and the keys frame the pane, further out than what stands between them', () => {
  for (const { named, lines: all } of states()) {
    const lines = all.filter(l => l.text.trim())
    assert.deepEqual([lines[0]!.key, lines.at(-1)!.key], ['tabs', 'keys'], named)
    for (const l of [lines[0]!, lines.at(-1)!]) assert.equal(l.indent ?? 0, 0, named)
  }
})
