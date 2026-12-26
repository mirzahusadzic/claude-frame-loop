// Each lens in the two places a person meets it, the settings pane and the picker's Lenses tab: the same sentence in both,
// and the one the Python side tells. Plain data: no host.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import type { Event } from '../../hooks/band/picker'
import { pressed, settingsOf, settingsScreen } from '../../hooks/band/settings'
import { plain, screen } from '../../hooks/band/view'
import { proposed, QUIET_FILE, run } from './fixtures'

const TOLD = readFileSync(new URL('../../docs/told.md', import.meta.url), 'utf-8').split('\n')
const SAID = {
  scope: 'Reviews each change against the plan you approved',
  security: 'Looks for unauthorized access and exposed secrets or personal data',
  performance: 'Looks for repeated work and unnecessary slow or paid calls',
  concurrency: 'Looks for simultaneous operations that interfere with each other',
  failures: 'Looks for data loss caused by errors, interruptions or upgrades',
}
const LENSES = Object.entries(SAID).map(([name, asks]) => ({ name, asks }))
const named = (name: string) => name[0]!.toUpperCase() + name.slice(1)

const inSettings = (name: string): string[] => {
  const answer: Ran = { exitCode: 0, stderr: '', stdout: JSON.stringify({
    said: 'frame-loop: reviewer · opus', router: null, at: '{model} at {effort}', choices: [{ model: 'opus', who: 'opus', costs: 'a', said: 'opus · a', efforts: [], priced: false }],
    same: { model: 'scope', who: 'same as Scope', costs: 'b', said: 'same as Scope · b', efforts: [] }, thinks: 'effort',
    often: { asked: 'frequency', every: 'every revision', once: 'once per step' }, limited: 'limits', recipe: 'recipes', recipes: [], limits: [],
    lenses: LENSES.map(l => ({ ...l, reviewer: l.name === 'scope' ? { model: 'opus', effort: null } : 'scope', who: 'opus', said: 'frame-loop: reviewer · opus' })) }) }
  return settingsScreen(pressed(settingsOf(answer)!, { of: name }), 108, 60).lines.map(l => l.text)
}
const inPicker = (): string[] => {
  const plan = { ...proposed(QUIET_FILE), lenses: LENSES.map(l => ({ ...l, on: l.name === 'scope' })) } as Event
  return plain(screen(run([plan, { type: 'group', to: 'lenses' }]).state.open!, 108, '/home/a/shop', '', false, true))
}

test('the settings pane and the Lenses tab show the same sentence for each lens, whole and on one row', () => {
  const tab = inPicker()
  for (const { name, asks } of LENSES) {
    assert.ok(TOLD.includes(asks), `not told: ${asks}`)
    assert.deepEqual(inSettings(name).filter(l => l === asks), [asks], `${name} in the settings pane`)
    assert.equal(tab.filter(l => l.includes(`] ${named(name)} `) && l.trimEnd().endsWith(asks)).length, 1, `${name} in the Lenses tab\n${tab.join('\n')}`)
  }
})

test('no lens shows the sentence of another, in either place', () => {
  const rows = inPicker().filter(l => l.includes('['))
  assert.equal(rows.length, LENSES.length)
  for (const { name, asks } of LENSES) {
    const others = LENSES.filter(l => l.name !== name).map(l => l.asks)
    assert.ok(!inSettings(name).some(l => others.includes(l)), name)
    assert.ok(!rows.filter(l => l.includes(` ${named(name)} `)).some(l => others.some(o => l.includes(o))), name)
    assert.ok(rows.some(l => l.includes(` ${named(name)} `) && l.includes(asks)), name)
  }
})
