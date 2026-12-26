// The recipes of the settings pane: each fills in who reviews on screen alone, one whose reviewer is not there says so,
// and Save writes what stands in the pane then. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { nowOf, picked, recipesOf, saves, settingsOf, settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'
import { lineAt } from './pane'

const EFFORTS = ['low', 'medium', 'high']
const ROUTED = 'openrouter/made-up/large'
const choice = (model: string, priced = false) => ({ model, who: model, said: `${model} · made up`, efforts: EFFORTS, priced })
const lens = (name: string, reviewer: unknown, who: string) => ({ name, reviewer, who, said: `frame-loop: reviewer · ${who}` })
const AS_SCOPE = 'same as Scope'
const filledIn = (s: Offer) => recipesOf(s)[0]?.rows.find(r => r.on)?.key.replace('recipe-', '')
const amounts = (value: string) => [{ value, said: value, whole: `at most ${value}` }]
const LIMITS = ['reads', 'writes', 'usd'].map(name => ({ name, asked: name, none: 'no limit', offers: amounts(name === 'usd' ? '5' : '16000') }))
const NONE = { once: false, reads: null, writes: null, usd: null }
const PLAIN = { name: 'plain', said: 'plain · one reviews all', needs: '', sets: [{ name: 'scope', model: ROUTED, effort: 'medium', ...NONE }] }
const APART = { name: 'apart', said: 'apart · one looks at two lenses once', needs: '', sets: [
  { name: 'scope', model: 'opus', effort: 'medium', ...NONE },
  { name: 'security', model: ROUTED, effort: null, once: true, reads: 16000, writes: null, usd: 5 },
  { name: 'failures', model: ROUTED, effort: null, once: true, reads: 16000, writes: null, usd: 5 },
] }
const LACKS = { name: 'lacks', said: 'lacks · no Made-up at your router', needs: 'no Made-up at your router', sets: [] }
const opened = (more: object = {}): Offer => settingsOf({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'made up', router: null, at: '{model} at {effort}', same: { ...choice('scope'), who: AS_SCOPE, efforts: [] },
  thinks: 'effort', often: { asked: 'frequency', every: 'every revision', once: 'once per step' }, limits: LIMITS, recipe: 'recipes', recipes: [PLAIN, APART, LACKS],
  choices: [choice('opus'), choice(ROUTED, true)],
  lenses: [
    lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('security', 'scope', AS_SCOPE),
    { ...lens('concurrency', { model: ROUTED, effort: 'high' }, `${ROUTED} at high`), once: true, usd: 5 }, lens('failures', 'scope', AS_SCOPE),
  ], ...more }) })!

test('a recipe fills in every check on screen, and nothing is written before Save', () => {
  const s = opened()
  const next = picked(s, { recipe: 'apart' })
  assert.deepEqual(saves(next), [
    { of: 'security', to: `${ROUTED} once reads 16000 usd 5` }, { of: 'concurrency', to: 'scope' }, { of: 'failures', to: `${ROUTED} once reads 16000 usd 5` },
  ])
  assert.deepEqual(next.lenses.map(l => l.was), s.lenses.map(l => l.was)) // who reviews now stands as it was
  assert.equal(nowOf(next), `reviewer · opus at medium · ${LABELS.here}`)
  assert.equal(next.of, s.of)
})

test('a recipe can be changed after it is filled in, and is then none', () => {
  const s = picked(opened(), { recipe: 'plain' })
  assert.equal(filledIn(s), 'plain')
  assert.deepEqual(saves(s), [{ of: '', to: `${ROUTED} medium` }, { of: 'concurrency', to: 'scope' }])
  const mine = picked(picked(s, { of: 'security' }), { model: 'opus' })
  assert.equal(filledIn(mine), undefined)
  assert.deepEqual(saves(mine).map(each => each.of), ['', 'security', 'concurrency'])
})

test('one whose reviewer is not there says so, and changes nothing', () => {
  const s = opened()
  const next = picked(s, { recipe: 'lacks' })
  assert.deepEqual(next.lenses, s.lenses)
  assert.equal(lineAt(next, 'refused'), 'Lacks · no Made-up at your router')
  assert.equal(lineAt(picked(next, { recipe: 'plain' }), 'refused'), undefined)
  assert.equal(picked(s, { recipe: 'none such' }), s)
})

test('the pane lists the recipes with what each does, and none where the answer holds none', () => {
  const s = opened()
  assert.deepEqual(recipesOf(s).flatMap(g => g.rows).map(r => `${r.lead?.trim()} · ${r.text}`), [PLAIN.said, APART.said, LACKS.said])
  assert.equal(filledIn(s), undefined) // who reviews now is no recipe's
  assert.ok(!settingsScreen(opened({ recipes: undefined })).lines[0]?.text.includes('Recipes'))
})
