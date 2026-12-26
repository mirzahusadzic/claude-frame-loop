// The last line of the settings pane: the keys that act while the pane holds the keyboard, and while the host's prompt
// holds it how to give it to the pane, never keys that would do nothing. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { pressed, settingsOf, settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'

const choice = (model: string) => ({ model, who: model, costs: 'made up', said: model, efforts: ['low', 'medium'], priced: true })
const lens = (name: string, reviewer: unknown, who: string) => ({ name, asks: 'made up', reviewer, who, said: `frame-loop: reviewer · ${who}` })
const answer = (recipes: unknown[]): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus', router: null, at: '{model} at {effort}', thinks: 'effort', choices: [choice('opus'), choice('sonnet')],
  same: { model: 'scope', who: 'same as Scope', costs: 'one call', said: 'same as Scope', efforts: [] }, recipe: 'recipes', recipes,
  lenses: [lens('scope', { model: 'opus', effort: 'low' }, 'opus at low'), ...(recipes.length ? [lens('security', 'scope', 'same as Scope')] : [])] }) })
const RECIPES = [{ name: 'plain', said: 'Plain · one reviews all', needs: '', sets: [{ name: 'scope', model: 'sonnet', effort: 'low' }] }]
const opened = (recipes: unknown[] = RECIPES) => settingsOf(answer(recipes))!
const last = (s: Offer, focused: boolean, width = 100, rows = 60) => settingsScreen(s, width, rows, focused).lines.at(-1)!
const states = (): Offer[] => [opened(), pressed(opened(), { list: 'model' }), pressed(opened(), { of: 'recipes' }), pressed(pressed(opened(), { of: 'recipes' }), { recipe: 'plain' })]

test('with the keyboard the last line names each key that acts, the digits as tabs', () => {
  for (const s of states()) assert.equal(last(s, true).text, '1–3: tabs · tab: next · enter: change · esc: close')
  assert.equal(last(opened([]), true).text, 'tab: next · enter: change · esc: close') // one tab: no digit acts
})

test('without it the line says how to reach the pane, and names no key that would do nothing', () => {
  for (const s of [...states(), opened([])]) {
    for (const [width, rows] of [[100, 60], [40, 60], [40, 6]] as const) {
      const line = last(s, false, width, rows)
      assert.deepEqual([line.key, line.text, line.tone], ['keys', 'ctrl+x tab to use this pane', 'dim'])
      for (const key of [LABELS.keys.enter, LABELS.keys.esc, LABELS.keys.groupsMeans]) assert.ok(!line.text.includes(key), key)
    }
  }
})

test('nothing else of the pane changes with the keyboard', () => {
  for (const s of states()) {
    const [held, away] = [settingsScreen(s, 100, 60, true), settingsScreen(s, 100, 60, false)]
    assert.deepEqual(held.lines.slice(0, -1), away.lines.slice(0, -1))
    assert.equal(held.first, away.first)
  }
})

test('the picker calls its digits tabs too, one word for one thing', () => {
  assert.equal(LABELS.keys.groupsMeans, 'tabs')
})
