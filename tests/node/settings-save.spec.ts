// The tab of the recipes, each recipe in columns with who reviews each lens under them, and Save, which is there only
// once something changed and says how much. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { picked, pressed, refusedOf, savedOf, saves, settingsOf, settingsRows, settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'
import { rowsShown } from './pane'

const ROUTED = 'openrouter/made-up/large'
const AS_SCOPE = 'same as Scope'
const choice = (model: string, costs: string) => ({ model, who: model, costs, said: `${model} · ${costs}`, efforts: ['low', 'medium'], priced: true })
const lens = (name: string, reviewer: unknown, who: string) => ({ name, asks: 'what it asks', reviewer, who, said: `frame-loop: reviewer · ${who}` })
const RECIPES = [
  { name: 'plain', said: 'plain · one reviews all', needs: '', sets: [{ name: 'scope', model: ROUTED, effort: 'low' }] },
  { name: 'apart', said: 'set apart · one reviews, and another looks once at failures, with limits', needs: '',
    sets: [{ name: 'scope', model: 'opus', effort: 'medium' }, { name: 'failures', model: ROUTED, effort: 'low', once: true, reads: 16 }] },
  { name: 'lacks', said: 'lacks · not available · the router does not offer Made-up', needs: 'not available · the router does not offer Made-up', sets: [] },
]
const answer = (more: object = {}): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus at medium', router: null, at: '{model} at {effort}', choices: [choice('opus', 'code sent to A'), choice(ROUTED, 'code sent to B')],
  same: { model: 'scope', who: AS_SCOPE, costs: 'reviewed together with Scope, in one call', said: `${AS_SCOPE} · reviewed together with Scope, in one call`, efforts: [] },
  thinks: 'effort', often: { asked: 'frequency', every: 'every revision', once: 'once per step' }, limited: 'limits', recipe: 'recipes', recipes: RECIPES,
  limits: [{ name: 'reads', asked: 'input tokens per call', none: 'no limit', offers: [{ value: '16', said: '16', whole: 'at most 16' }] }],
  lenses: [lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('security', 'scope', AS_SCOPE), lens('failures', 'scope', AS_SCOPE)], ...more }) })
const opened = (more: object = {}) => settingsOf(answer(more))!
const recipes = (s = opened()) => pressed(s, { of: 'recipes' })
const lines = (s: Offer, width = 100, rows = 60) => settingsScreen(s, width, rows).lines
const at = (s: Offer, key: string, width = 100, rows = 60) => lines(s, width, rows).find(l => l.key === key)
const drawnAt = (s: Offer, key: string, width = 100) => rowsShown(at(s, key, width)!, width)
const saved = (s: Offer) => at(s, 'save')?.text

test('the recipes stand in columns, each by its name and what it does, and what one lacks', () => {
  const drawn = lines(recipes()).filter(l => l.key.startsWith('recipe-')).flatMap(l => rowsShown(l, 100))
  assert.deepEqual(drawn, [
    '    plain       one reviews all',
    '    set apart   one reviews, and another looks once at failures, with limits',
    '    lacks       not available · the router does not offer Made-up',
  ])
})

test('what a recipe does goes on under itself in a narrow pane, never under the names', () => {
  const said = drawnAt(recipes(), 'recipe-apart', 44)
  assert.ok(said.length > 1 && said.every(x => x.length < 44), said.join('\n'))
  assert.ok(said.slice(1).every(x => /^ {16}\S/.test(x)), said.join('\n'))
})

test('under the recipes stands who reviews each lens, in the same columns', () => {
  const s = recipes()
  assert.deepEqual(['scope', 'security', 'failures'].flatMap(name => drawnAt(s, `who-${name}`)), [
    '    Scope       opus at medium', '    Security    same as Scope', '    Failures    same as Scope',
  ])
  const keys = lines(s).map(l => l.key)
  assert.ok(keys.indexOf('who-scope') > keys.indexOf('recipe-lacks'))
  assert.ok(lines(s).filter(l => l.key.startsWith('who-')).every(l => !l.to)) // told, not picked
  for (const tab of ['scope', 'failures']) assert.ok(!lines(pressed(s, { of: tab })).some(l => l.key.startsWith('who-')))
})

test('a recipe filled in shows beside each lens who would review it, until Save', () => {
  const s = pressed(recipes(), { recipe: 'apart' })
  assert.deepEqual(drawnAt(s, 'who-scope'), ['    Scope       opus at medium']) // as it was
  assert.deepEqual(drawnAt(s, 'who-failures'), [`    Failures    same as Scope → ${ROUTED} at low · once per step · at most 16`])
  const narrow = drawnAt(s, 'who-failures', 44)
  assert.ok(narrow.length > 1 && narrow.slice(1).every(x => /^ {16}\S/.test(x)), narrow.join('\n'))
  const mine = pressed(pressed(s, { of: 'security' }), { model: 'opus' })
  assert.deepEqual(drawnAt(recipes(mine), 'who-security'), ['    Security    same as Scope → opus']) // a pick of their own too
})

test('Save is there only once something changed, in every tab, and says how much', () => {
  const s = opened()
  for (const tab of ['scope', 'security', 'failures', 'recipes']) assert.equal(saved(pressed(s, { of: tab })), undefined, tab)
  assert.deepEqual(saves(s), [])
  const one = picked(s, { effort: 'low' })
  assert.equal(saved(one), 'Save 1 change')
  const two = pressed(pressed(one, { of: 'security' }), { model: ROUTED })
  assert.deepEqual(['scope', 'security', 'failures', 'recipes'].map(of => saved(pressed(two, { of }))), Array(4).fill('Save 2 changes'))
  assert.deepEqual(saves(two), [{ of: '', to: 'opus low' }, { of: 'security', to: ROUTED }])
  assert.equal(saved(picked(pressed(two, { of: 'scope' }), { effort: 'medium' })), 'Save 1 change') // one put back is none
  assert.equal(saved(pressed(recipes(), { recipe: 'plain' })), 'Save 1 change')
})

test('what is written is no change any more, so a Save refused midway counts the others', () => {
  const s = pressed(pressed(picked(opened(), { effort: 'low' }), { of: 'security' }), { model: ROUTED })
  const held = refusedOf(savedOf(s, '', 'opus low'), 'frame-loop: reviewer · refused · lock held')
  assert.equal(saved(held), 'Save 1 change')
  assert.equal(at(held, 'refused')?.text, 'Reviewer · refused · lock held')
})

test('a recipe whose reviewer is not there says why under the list, and leaves nothing to save', () => {
  const s = pressed(recipes(), { recipe: 'lacks' })
  assert.deepEqual([at(s, 'refused')?.text, saved(s)], ['Lacks · not available · the router does not offer Made-up', undefined])
})

test('a short pane gives up its blank lines, then goes on by pages, and leaves neither a recipe nor a lens out', () => {
  const s = pressed(recipes(), { recipe: 'apart' })
  const keys = (rows: number) => lines(s, 100, rows).map(l => l.key)
  assert.ok(keys(60).some(key => key.startsWith('blank-')))
  assert.ok(!keys(9).some(key => key.startsWith('blank-')) && keys(9).includes('who-scope'))
  assert.ok(keys(8).includes('more') && keys(8).includes('recipe-apart') && keys(5).includes('recipe-apart')) // the page of the one filled in
  for (const [width, rows] of [[100, 8], [100, 5], [60, 9], [44, 11]] as const) {
    const seen: string[] = []
    for (let at: Offer = pressed(s, { page: 0 }), k = 0; k < 12; k++) {
      const { lines: drawn, first } = settingsScreen(at, width, rows)
      const page = drawn.map(l => l.key).filter(key => /^(recipe|who)-/.test(key))
      const more = drawn.find(l => l.key === 'more')!
      assert.ok(page.length && drawn.some(l => l.key === first && l.to), `${width}x${rows}`) // the keys on a line that can be pressed
      assert.equal(more.text.includes(`${LABELS.above} ${seen.length} more`), seen.length > 0)
      seen.push(...page)
      if (!more.text.includes(LABELS.below)) break
      at = pressed(at, more.to!)
    }
    assert.deepEqual(seen, ['recipe-plain', 'recipe-apart', 'recipe-lacks', 'who-scope', 'who-security', 'who-failures'], `${width}x${rows}`)
  }
  for (const rows of [60, 9, 8, 5]) assert.deepEqual([keys(rows)[0], ...keys(rows).filter(key => !key.startsWith('blank-')).slice(-2)], ['tabs', 'save', 'keys'])
  assert.ok(!lines(s, 60, settingsRows(s, 60)).some(l => l.key === 'more'))
})
