// The tabs of the settings pane: one for each lens and one for the recipes, by their digits, one shown at a time, with a
// dot on each whose lens has a reviewer of its own. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { nowOf, pressed, settingsOf, settingsRows, settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'

const ROUTED = 'openrouter/made-up/large'
const choice = (model: string, costs: string) => ({ model, who: model, costs, said: `${model} · ${costs}`, efforts: ['low', 'medium'], priced: true })
const lens = (name: string, asks: string, reviewer: unknown, who: string) => ({ name, asks, reviewer, who, said: `frame-loop: reviewer · ${who}` })
const LENSES = [
  lens('scope', 'Reviews each change against the plan you approved', { model: 'opus', effort: 'medium' }, 'opus at medium'),
  lens('security', 'Looks for unauthorized access and exposed secrets or personal data', 'scope', 'same as Scope'),
  lens('failures', 'Looks for data loss caused by errors, interruptions or upgrades', { model: ROUTED, effort: null }, ROUTED),
]
const RECIPES = [
  { name: 'plain', said: 'plain · one reviews all', needs: '', sets: [{ name: 'scope', model: ROUTED, effort: 'low' }] },
  { name: 'apart', said: 'apart · one looks at failures', needs: '', sets: [{ name: 'scope', model: 'opus', effort: 'medium' }, { name: 'failures', model: ROUTED, effort: 'low' }] },
]
const answer = (more: object = {}): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus at medium', router: null, at: '{model} at {effort}', choices: [choice('opus', 'code sent to A'), choice(ROUTED, 'code sent to B')],
  same: { model: 'scope', who: 'same as Scope', costs: 'reviewed together with Scope, in one call', said: 'same as Scope · reviewed together with Scope, in one call', efforts: [] },
  thinks: 'effort', often: { asked: 'frequency', every: 'every revision', once: 'once per step' }, limited: 'limits', recipe: 'recipes', recipes: RECIPES,
  limits: [{ name: 'reads', asked: 'input tokens per call', none: 'no limit', offers: [{ value: '16', said: '16', whole: 'at most 16' }] }],
  lenses: LENSES, ...more }) })
const opened = (more: object = {}) => settingsOf(answer(more))!
const at = (s: Offer, width = 100, rows = 60) => settingsScreen(s, width, rows)
const text = (s: Offer, width = 100, rows = 60) => at(s, width, rows).lines.map(l => l.text)
const tabs = (s: Offer) => at(s).lines.find(l => l.tabs)!.tabs!

test('the bar has a tab for each lens and one for the recipes, by the digit that opens each', () => {
  assert.deepEqual(tabs(opened()).map(t => [t.hotkey, t.name, t.lit]), [['1', 'scope', true], ['2', 'security', false], ['3', 'failures', false], ['4', 'recipes', false]])
  assert.deepEqual(tabs(opened()).map(t => t.label), ['Scope', 'Security', `Failures ${LABELS.own}`, 'Recipes'])
})

test('the bar stands first in every state, so its digits act whichever row or list holds the keys', () => {
  for (const { name } of tabs(opened())) {
    const s = pressed(opened(), { of: name })
    const lists = ['', ...at(s).rows.map(r => r.key)]
    for (const list of lists) {
      for (const [width, rows] of [[100, 60], [60, 8], [40, 8]] as const) {
        const { lines } = at(list ? pressed(s, { list }) : s, width, rows)
        const first = lines.findIndex(l => l.text.trim())
        assert.ok(first <= 1) // under a blank line at most, which sets it apart from the pane's title
        assert.equal(lines[first]?.tabs?.length, 4, `${name} ${list} ${width}x${rows}`)
      }
    }
  }
})

test('a tab shows its own lens and no other: its question, its reviewer and its lists', () => {
  const shows = (of: string) => text(pressed(opened(), { of })).join('\n')
  assert.ok(shows('scope').includes('Reviews each change against the plan you approved') && shows('scope').includes('Code sent to A'))
  assert.ok(shows('security').includes('Looks for unauthorized access and exposed secrets or personal data') && shows('security').includes('same as Scope'))
  assert.ok(shows('failures').includes('Looks for data loss caused by errors, interruptions or upgrades') && shows('failures').includes(`${ROUTED} ${LABELS.unfolds}`))
  for (const each of ['scope', 'security', 'failures']) {
    for (const other of LENSES.filter(l => l.name !== each)) assert.ok(!shows(each).includes(other.asks), `${each}: ${other.asks}`)
    assert.ok(!shows(each).includes('one reviews all')) // the recipes have their own
  }
  assert.deepEqual(at(pressed(opened(), { of: 'security' })).rows.map(r => r.key), ['model'])
  assert.deepEqual(at(pressed(opened(), { of: 'failures' })).rows.map(r => r.key), ['model', 'effort', 'often', 'limits'])
})

test('the dot follows what is picked, before it is saved', () => {
  const dotted = (s: Offer) => tabs(s).filter(t => t.label.includes(LABELS.own)).map(t => t.name)
  assert.deepEqual(dotted(opened()), ['failures'])
  const both = pressed(pressed(opened(), { of: 'security' }), { model: 'opus' })
  assert.deepEqual(dotted(both), ['security', 'failures'])
  assert.deepEqual(dotted(pressed(pressed(both, { of: 'failures' }), { model: 'scope' })), ['security'])
  const gone = opened({ choices: [choice('opus', 'code sent to A')] }) // a reviewer not offered now is its own all the same
  assert.deepEqual(dotted(gone), ['failures'])
})

test('no line names who reviews and for where: the tab says the one, the pane’s title the other', () => {
  assert.ok(!text(opened()).some(line => line.includes(LABELS.here) || line.startsWith(`${LABELS.reviewer} · `)))
  assert.equal(nowOf(opened()), `reviewer · opus at medium · ${LABELS.here}`) // as the command answers in the transcript
})

test('the tab of the recipes lists each, and picks one for all the lenses', () => {
  const s = pressed(opened(), { of: 'recipes' })
  assert.deepEqual(at(s).lines.filter(l => l.key.startsWith('recipe-')).length, 2)
  const filled = pressed(s, { recipe: 'apart' })
  assert.equal(filled.of, 'recipes') // the tab stays
  assert.ok(at(filled).lines.find(l => l.key === 'recipe-apart')?.text.includes(LABELS.cursor))
  assert.equal(at(filled).first, 'recipe-apart')
  assert.deepEqual(tabs(opened({ recipes: [] })).map(t => t.name), ['scope', 'security', 'failures']) // with none there is no tab of them
  assert.equal(pressed(opened({ recipes: [] }), { of: 'recipes' }).of, 'scope')
})

test('a pane with room sets its parts apart by blank lines, and a short one gives those up first', () => {
  const blank = (rows: number) => at(pressed(opened(), { of: 'failures' }), 100, rows).lines.filter(l => !l.text.trim()).length
  assert.ok(blank(60) >= 3)
  assert.equal(blank(9), 0)
  const least = at(pressed(opened(), { of: 'failures' }), 100, 7).lines.map(l => l.key)
  assert.ok(!least.includes('asks') && least.includes('limits') && least.at(-1) === 'keys')
})

test('the bar breaks between tabs in a narrow pane, and is counted as it is drawn', () => {
  const bar = at(opened(), 30).lines.find(l => l.tabs)!
  assert.ok(bar.text.split('\n').length > 1 && bar.text.split('\n').every(x => x.length < 30), bar.text)
  const { lines } = at(opened(), 30, settingsRows(opened(), 30))
  assert.ok(!lines.some(l => l.key === 'more'))
})
