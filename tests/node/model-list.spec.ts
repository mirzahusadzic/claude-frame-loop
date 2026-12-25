// The settings pane's list of models: every one at once where the pane has the rows, in groups by who gets the code and
// who pays, and the host's own list where it has not. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { listed, picked, saves, settingsOf, settingsRows, settingsScreen } from '../../hooks/band/settings'

const OWN = 'code to Anthropic · on your Claude sign-in'
const MADE = 'code to made-up · billed to your router’s account'
const OTHER = 'code to another · billed to your router’s account'
const choice = (model: string | null, costs: string, efforts = ['low', 'medium']) => {
  const who = model ?? 'this session’s own model'
  return { model, who, costs, said: `${who} · ${costs}`, efforts }
}
const MANY = Array.from({ length: 12 }, (_, n) => choice(`made-up/model-${n + 1}`, n % 2 ? OTHER : MADE))
const CHOICES = [choice('opus', OWN), choice('sonnet', OWN), choice(null, OWN, []), ...MANY]
const lens = (name: string, reviewer: unknown, who: string) => ({ name, reviewer, who, said: `frame-loop: reviewer · ${who}` })
const answer: Ran = { exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus at medium', router: null, at: '{model} at {effort}', choices: CHOICES,
  same: { model: 'scope', who: 'as Scope', costs: 'no call of its own', said: 'as Scope · no call of its own', efforts: [] },
  lenses: [lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('security', 'scope', 'as Scope')] }) }
const opened = () => settingsOf(answer)!
const names = (at: ReturnType<typeof settingsScreen>) => at.groups.flatMap(g => g.rows.map(r => r.text.slice(2)))

test('an open list has a row for each model, none left out, under who gets the code and who pays', () => {
  const at = settingsScreen(listed(opened(), true), 100, 60)
  assert.deepEqual(at.groups.map(g => [g.head, g.rows.length]), [[OWN, 3], [MADE, 6], [OTHER, 6]])
  assert.deepEqual(names(at).sort(), CHOICES.map(c => c.who).sort())
  assert.deepEqual(at.groups.flatMap(g => g.rows).filter(r => r.on).map(r => r.text), [`${LABELS.cursor} opus`])
  assert.deepEqual(at.groups[0]!.rows.map(r => r.value), ['opus', 'sonnet', 'session'])
})

test('a closed list is one row that says who is picked, who gets the code and who pays', () => {
  const at = settingsScreen(opened(), 100, 60)
  assert.deepEqual([at.full, at.groups], [true, []])
  assert.equal(at.reviewer, `${LABELS.reviewer}: opus · ${OWN} ${LABELS.unfolds}`)
  assert.equal(settingsScreen(listed(opened(), true), 100, 60).reviewer, `${LABELS.reviewer}: opus · ${OWN} ${LABELS.folds}`)
})

test('a pick closes the list and is on screen alone, and so does another lens', () => {
  const s = listed(opened(), true)
  const then = picked(s, { model: 'made-up/model-12' })
  const at = settingsScreen(then, 100, 60)
  assert.deepEqual([at.groups, at.model], [[], 'made-up/model-12'])
  assert.deepEqual(saves(then), [{ of: '', to: 'made-up/model-12 medium' }])
  assert.deepEqual(settingsScreen(picked(s, { of: 'security' }), 100, 60).groups, [])
  assert.deepEqual(settingsScreen(listed(s, false), 100, 60), settingsScreen(opened(), 100, 60)) // closed with nothing picked
})

test('a lens may go with the rows, which heads its list', () => {
  const at = settingsScreen(listed(picked(opened(), { of: 'security' }), true), 100, 60)
  assert.deepEqual(at.groups[0], { head: 'no call of its own', rows: [{ value: 'scope', text: `${LABELS.cursor} as Scope`, on: true }] })
})

test('a pane too short for every model keeps the host’s own list, which scrolls', () => {
  const s = listed(opened(), true)
  const least = settingsRows(opened(), 100)
  assert.equal(settingsScreen(s, 100, least).full, true)
  const at = settingsScreen(s, 100, least - 1)
  assert.deepEqual([at.full, at.groups, at.models.length], [false, [], CHOICES.length])
})

test('the rows counted are the rows drawn, the longest names and heads wrapped', () => {
  for (const width of [100, 40, 24]) {
    for (const s of [opened(), listed(opened(), true)]) {
      const at = settingsScreen(s, width, 500)
      const texts = [at.now, ...at.lenses.map(l => l.text), at.reviewer, ...at.groups.flatMap(g => [g.head, ...g.rows.map(r => r.text)])]
      const drawn = texts.flatMap(x => x.split('\n')).reduce((n, x) => n + Math.max(1, Math.ceil(x.length / (width - 1))), 0)
      assert.ok(drawn + 1 <= settingsRows(s, width), `${width}: ${drawn} drawn`)
    }
  }
})
