// What the settings pane says: the names of its rows, its limits, its recipes and who is billed, in standard terms, each
// line of its own begun with a capital. The words are those the Python side tells, read from the page made of them.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { nowOf, pressed, settingsOf, settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'
import { rowsShown } from './pane'

const TOLD = readFileSync(new URL('../../docs/told.md', import.meta.url), 'utf-8').split('\n')
// A sentence of the page, whole: one that is not there is no word of the tool's.
const told = (said: string, fill: Record<string, string> = {}): string => {
  assert.ok(TOLD.includes(said), `not told: ${said}`)
  return Object.entries(fill).reduce((x, [name, value]) => x.replace(`{${name}}`, value), said)
}
const AT = '{model} at {effort}'
const AS_SCOPE = told('same as Scope')
const TOGETHER = told('reviewed together with Scope, in one call')
const ONCE = told('once per step')
const own = told('{what} sent to Anthropic · on your Claude sign-in', { what: told('code') })
const routed = told("{what} sent to {who} · billed to your router's account", { what: 'code', who: 'Made-up' })
const RECIPES = [
  'Everyday · Astra reviews every revision, with all lenses in one call',
  'Sensitive data · Opus reviews every revision; Astra reviews security once per step',
  'Infrastructure · Astra reviews every revision; Opus reviews concurrency and failures once per step',
  'Economy · Flash reviews every revision, with all lenses in one call',
  'Pre-release · Astra reviews every revision; Opus reviews security and failures once per step',
]
const choice = (model: string, costs: string) => ({ model, who: model, costs, said: `${model} · ${costs}`, efforts: ['low', 'medium'], priced: true })
const lens = (name: string, reviewer: unknown, who: string) => ({ name, asks: 'Looks for something made up', reviewer, who, said: `frame-loop: reviewer · ${who}` })
const limit = (name: string, asked: string, whole: string, n: string) =>
  ({ name, asked: told(asked), none: told('no limit'), offers: [{ value: '16', said: n, whole: told(whole, { n }) }] })
const answer: Ran = { exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus at medium', router: null, at: told(AT), thinks: told('effort'),
  choices: [choice('opus', own), choice('made-up/large', routed)],
  same: { model: 'scope', who: AS_SCOPE, costs: TOGETHER, said: AS_SCOPE, efforts: [] },
  often: { asked: told('frequency'), every: told('every revision'), once: ONCE }, limited: told('limits'), recipe: told('recipes'),
  recipes: RECIPES.map(said => ({ name: said.split(' · ')[0], said: said.split(' · ').map(x => told(x)).join(' · '), needs: '', sets: [] })),
  limits: [limit('reads', 'input tokens per call', 'up to {n} input tokens', '16,000'), limit('writes', 'output tokens per call', 'up to {n} output tokens', '8,000'),
    limit('usd', 'cost per plan', 'up to {n} per plan', '$2.00')],
  lenses: [lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('failures', 'scope', AS_SCOPE)] }) }
const opened = (): Offer => settingsOf(answer)!
const apart = (): Offer => pressed(pressed(opened(), { of: 'failures' }), { model: 'made-up/large' })
const drawn = (s: Offer) => settingsScreen(s, 108, 60).lines.filter(l => !l.tabs && l.text.trim()).flatMap(l => rowsShown(l, 108)).map(l => l.trim())

test('the rows are Reviewer, Effort, Frequency and Limits, each with what is set', () => {
  assert.deepEqual(drawn(apart()).slice(1, 5), [
    `Reviewer    made-up/large ${LABELS.unfolds}`,
    `Effort      model default ${LABELS.unfolds}`,
    `Frequency   every revision ${LABELS.unfolds}`,
    `Limits      no limit ${LABELS.unfolds}`,
  ])
})

test('a limit is told as input tokens, output tokens and cost per plan, in its list and in its row', () => {
  const heads = settingsScreen(pressed(apart(), { list: 'limits' }), 108, 60).lines.filter(l => l.key.startsWith('head-')).map(l => l.text)
  assert.deepEqual(heads, ['Input tokens per call', 'Output tokens per call', 'Cost per plan'])
  const held = ['reads', 'writes', 'usd'].reduce((s, name) => pressed(s, { limit: name, to: '16' }), apart())
  assert.ok(drawn(held).includes(`Limits      up to 16,000 input tokens · up to 8,000 output tokens · up to $2.00 per plan ${LABELS.unfolds}`), drawn(held).join('\n'))
})

test('who gets the code and who is billed is a line of its own, and a lens that goes with Scope says it is one call', () => {
  assert.ok(drawn(opened()).includes('Code sent to Anthropic · on your Claude sign-in'))
  assert.ok(drawn(apart()).includes("Code sent to Made-up · billed to your router's account"))
  assert.ok(drawn(pressed(opened(), { of: 'failures' })).includes('Reviewed together with Scope, in one call'))
  assert.ok(drawn(pressed(opened(), { of: 'failures' })).includes(`Reviewer   same as Scope ${LABELS.unfolds}`))
  const heads = settingsScreen(pressed(apart(), { list: 'model' }), 108, 60).lines.filter(l => l.key.startsWith('head-')).map(l => l.text)
  assert.deepEqual(heads, ['Reviewed together with Scope, in one call', 'Code sent to Anthropic · on your Claude sign-in', "Code sent to Made-up · billed to your router's account"])
})

test('each recipe says who reviews what, and how often, on one row of a pane of 108 columns', () => {
  const rows = settingsScreen(pressed(opened(), { of: 'recipes' }), 108, 60).lines.filter(l => l.key.startsWith('recipe-'))
  assert.deepEqual(rows.map(l => rowsShown(l, 108).length), [1, 1, 1, 1, 1])
  assert.deepEqual(rows.map(l => l.text.trim().replace(/ {3,}/, ' · ')), RECIPES)
})

test('every line of its own begins with a capital, in each tab, and so does Save', () => {
  for (const s of [opened(), apart(), pressed(apart(), { of: 'recipes' })]) {
    for (const line of drawn(s).slice(0, -1)) assert.ok(/^[A-Z]/.test(line), line)
  }
  assert.ok(drawn(apart()).includes('Save 1 change'))
  assert.equal(nowOf(opened()), 'reviewer · opus at medium · this project only') // a line of the transcript, as each there
})
