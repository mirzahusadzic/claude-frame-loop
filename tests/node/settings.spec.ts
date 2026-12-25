// The settings pane with no host: who reviews now, what it offers and in which order, what a pick changes on screen
// alone, and the words Save gives the person's own hand.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { commandOf } from '../../hooks/band/line'
import { LEFT, picked, refusedOf, saves, settingsOf, settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'

const CLAUDE = ['low', 'medium', 'high', 'xhigh', 'max']
const own = (model: string | null, efforts = CLAUDE) =>
  ({ model, efforts, who: model ?? 'this session\'s own model', said: `${model ?? 'this session\'s own model'} · code to Anthropic · on your Claude sign-in` })
const ROUTED = 'openrouter/made-up/large'
const OWN = [own('opus'), own('sonnet'), own('fable'), own(null, [])]
const SERVED = [{ model: ROUTED, who: ROUTED, efforts: ['none', ...CLAUDE], said: `${ROUTED} · code to made-up · billed to your router’s account` }]
const answer = (more: { reviewer?: unknown; said?: string } & Record<string, unknown> = {}, exitCode = 0): Ran => {
  const said = { reviewer: { model: 'opus', effort: 'medium' }, said: 'frame-loop: reviewer · opus at medium', router: null, ...more }
  const lenses = [{ name: 'scope', reviewer: said.reviewer, who: '', said: said.said }]
  return { exitCode, stderr: '', stdout: JSON.stringify({ choices: [...OWN, ...SERVED], lenses, ...said }) }
}
// What Save gives the hand for the plan's rows, the one lens here; '' where it gives nothing.
const saved = (s: Offer) => saves(s).map(({ of, to }) => `${of}${to}`).join()
const opened = (more: Record<string, unknown> = {}) => {
  const s = settingsOf(answer(more))
  if (!s) throw new Error('not opened')
  return s
}

test('/frame-loop settings opens the pane, for the person alone', () => {
  assert.deepEqual(commandOf('settings', true), { kind: 'settings' })
  assert.deepEqual(commandOf(' Settings ', true), { kind: 'settings' })
  assert.deepEqual(commandOf('settings', false), { kind: 'say', text: LABELS.personOnly })
  assert.ok(LABELS.usage.includes('/frame-loop settings'))
})

test('it says who reviews now, and that the choice counts in this project alone', () => {
  assert.equal(settingsScreen(opened()).now, `reviewer · opus at medium · ${LABELS.here}`)
  assert.ok(LABELS.here.includes('this project alone'))
  assert.equal(settingsScreen(opened()).keys, 'tab next · enter change · esc close') // no letter: a list takes them all
})

test('their own Claude models stand first, then their router’s, each with who pays and who gets the code', () => {
  const screen = settingsScreen(opened())
  assert.deepEqual(screen.models.map(o => o.value), ['opus', 'sonnet', 'fable', 'session', ROUTED])
  assert.deepEqual(screen.models.map(o => o.label), [...OWN, ...SERVED].map(c => c.said))
  assert.deepEqual([screen.model, screen.effort, screen.router], ['opus', 'medium', ''])
})

test('how hard the model thinks is picked from what it takes, or left to it', () => {
  const s = opened()
  assert.deepEqual(settingsScreen(s).efforts.map(o => o.value), [LEFT, ...CLAUDE])
  assert.equal(settingsScreen(s).efforts[0]?.label, LABELS.left)
  assert.equal(saved(picked(s, { effort: 'max' })), 'opus max')
  assert.equal(saved(picked(s, { effort: LEFT })), 'opus')
  const routed = picked(picked(s, { model: ROUTED }), { effort: 'none' })
  assert.equal(saved(routed), `${ROUTED} none`)
  assert.equal(saved(picked(routed, { model: 'sonnet' })), 'sonnet') // one it does not take is not carried over
  assert.equal(saved(picked(s, { model: 'sonnet' })), 'sonnet medium') // and one it takes is
  const session = picked(s, { model: 'session' })
  assert.deepEqual([settingsScreen(session).efforts, saved(session)], [[], 'session']) // it thinks as the session does
})

test('a pick changes what is drawn and nothing else, and one that was never offered nothing at all', () => {
  const s = opened()
  const before = JSON.stringify(s)
  assert.equal(settingsScreen(picked(s, { model: 'fable' })).model, 'fable')
  assert.equal(settingsScreen(picked(s, { model: 'fable' })).now, settingsScreen(s).now) // the one that reviews still
  assert.equal(JSON.stringify(s), before)
  assert.deepEqual([picked(s, { model: 'made-up' }), picked(s, { effort: 'made-up' })], [s, s])
})

test('with no router it says so, offers their Claude models alone, and shows a choice that is not offered now', () => {
  const s = opened({ router: 'router not installed', choices: OWN, reviewer: { model: ROUTED, effort: 'high' },
    said: `frame-loop: reviewer · ${ROUTED} at high · code to made-up · billed to your router’s account` })
  const screen = settingsScreen(s)
  assert.equal(screen.router, 'router not installed')
  assert.deepEqual(screen.models.map(o => o.value), ['opus', 'sonnet', 'fable', 'session'])
  assert.ok(screen.now.includes(`${ROUTED} at high`))
  assert.deepEqual([screen.model, screen.efforts, saved(s)], [undefined, [], '']) // nothing picked, so nothing to save
  assert.equal(saved(picked(s, { model: 'opus' })), 'opus')
})

test('a refusal stands in the pane until the next pick, and an answer with no choices opens none', () => {
  const s = refusedOf(opened(), 'frame-loop: reviewer · refused · lock held')
  assert.equal(settingsScreen(s).refused, 'reviewer · refused · lock held')
  assert.equal(settingsScreen(picked(s, { model: 'fable' })).refused, '')
  for (const ran of [answer({}, 1), answer({ choices: [] }), answer({ choices: 'none' }), { exitCode: 0, stdout: 'no JSON', stderr: '' }]) {
    assert.equal(settingsOf(ran), null)
  }
  assert.equal(settingsScreen(opened({ reviewer: null })).model, 'session')
  assert.deepEqual(settingsScreen(opened({ choices: [...OWN, { model: 3 }, null, OWN[0]] })).models.length, 4) // each once
})

test('where the list has to cut the model picked, its line stands whole under it, with who gets the code and who pays', () => {
  const s = picked(opened(), { model: ROUTED })
  const said = `${ROUTED} · code to made-up · billed to your router’s account`
  assert.deepEqual([settingsScreen(s, 60).whole, settingsScreen(s, 96).whole], [said, ''])
  assert.deepEqual([settingsScreen(opened(), 60).whole, settingsScreen(opened(), 96).whole], [OWN[0]?.said, ''])
  assert.equal(settingsScreen({ ...s, lenses: [] }, 60).whole, '') // nothing picked, nothing to tell
})
