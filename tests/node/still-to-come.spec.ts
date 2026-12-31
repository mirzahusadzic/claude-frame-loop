// What can still run, while a plan waits: the picker's count of the calls holds the steps the plan keeps as they stand,
// and the line above the prompt shows a check that runs beside where the plan waits. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { lineOf, STALE_SECONDS, waitingRows } from '../../hooks/band/line'
import { groupCount, mostOf } from '../../hooks/band/view'
import type { Lens, Open } from '../../types'
import { proposed, QUIET_FILE, run } from './fixtures'

const TICKED = { plan: 'up to {n} for the plan', again: '{n} for each later revision of a step' }
const scope: Lens = { name: 'scope', asks: 'made up', on: true, who: 'opus medium' }
const own = (name: string, on: boolean, who = 'made-up/large'): Lens =>
  ({ name, asks: 'made up', on, who, once: true, apart: true, by: `${who} · once per step`, papers: `${who} · once per step` })
const most = (lenses: Lens[], ticked: object): string[] =>
  mostOf(run([{ ...proposed(QUIET_FILE), lenses, ticked } as never]).state.open!)

test('the steps a plan laid out again keeps, not passed yet, count as those it lists', () => {
  const steps = groupCount(run([proposed(QUIET_FILE)]).state.open as Open, 'work')
  assert.ok(steps > 0)
  assert.deepEqual(most([scope], { ...TICKED, kept: '3' }), [`up to ${steps + 4} for the plan`])
  assert.deepEqual(most([scope, own('security', true)], { ...TICKED, kept: '3' })[0], `up to ${2 * (steps + 3) + 1} for the plan`)
  assert.deepEqual(most([scope], TICKED), [`up to ${steps + 1} for the plan`]) // none kept, none counted
})

test('a step that passed counts one look for each reviewer asked once that is ticked, and none for the rest', () => {
  const steps = groupCount(run([proposed(QUIET_FILE)]).state.open as Open, 'work')
  const left = { ...TICKED, looks: '2' }
  assert.deepEqual(most([scope, own('security', false)], left)[0], `up to ${steps + 1} for the plan`)
  assert.deepEqual(most([scope, own('security', true)], left)[0], `up to ${2 * steps + 3} for the plan`)
  assert.deepEqual(most([scope, own('security', true), own('failures', true, 'other')], left)[0], `up to ${3 * steps + 5} for the plan`)
})

const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' }
const NOW = { said: 'reviewing 1 of 2', began: 1000, at: 1040, until: 1600, spent: '2 model calls' }
const live = (now?: object) => lineOf(JSON.stringify({ line: '', tension: { open: 1 }, at: 1, units: UNITS, ...(now ? { now } : {}) }))
const WAITS = `${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`

test('a check that runs stands beside the line of the plan that waits, with what it spent', () => {
  const rows = waitingRows(live(NOW), 1047, '', WAITS)
  assert.deepEqual(rows.map(r => r.text), [`⠧ ${LABELS.name} · reviewing 1 of 2 · 2 model calls · 47 s`, WAITS])
  assert.ok(rows.every(r => !r.warns))
  assert.deepEqual(waitingRows(live(NOW), 1047, '', '').map(r => r.key), ['now']) // and alone, with the plan in front of them
  assert.deepEqual(waitingRows(live(), 1047, '', WAITS).map(r => r.text), [WAITS])
  assert.deepEqual(waitingRows(live(), 1047, '', ''), [])
})

test('what warns stands first, a row a line, and a check that ended with no word warns too', () => {
  const rows = waitingRows(live(NOW), 1047, 'One went wrong.\n\nAnd two.', WAITS)
  assert.deepEqual(rows.slice(0, 3).map(r => [r.text, r.warns]), [['One went wrong.', true], [' ', true], ['And two.', true]])
  assert.equal(new Set(rows.map(r => r.key)).size, rows.length)
  const ended = waitingRows(live(NOW), 1041 + STALE_SECONDS, '', WAITS)
  assert.deepEqual(ended.map(r => r.warns), [true, false])
  assert.ok(ended[0]?.text.endsWith(LABELS.ended))
})
