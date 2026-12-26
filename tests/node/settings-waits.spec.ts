// The settings pane while a reviewer the person saved waits to be written, as a command of the session runs: what they
// saved is picked there, with what it waits for, and never who reviews until then alone.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { listed, nowOf, picked, renewed, saves, settingsOf, settingsRows, settingsScreen, waited } from '../../hooks/band/settings'
import { keyOf } from '../../hooks/band/waits'
import type { Answer, Offer, Place } from '../../types'

const NOTES: Place = { folder: '/machine/notes-1', root: '/work/notes', name: 'notes' }
const QUEUE: Place = { folder: '/machine/queue-1', root: '/work/queue', name: 'queue' }
const LARGE = 'openrouter/made-up/large'
const own = (model: string, priced = false) => ({ model, efforts: ['low', 'medium'], who: model, costs: 'billed', said: model, priced })
const LIMITS = [
  { name: 'reads', asked: 'reads', none: 'no limit', offers: [{ value: '50000', said: '50k', whole: 'reads 50k' }] },
  { name: 'usd', asked: 'money', none: 'no limit', offers: [{ value: '1', said: '$1', whole: 'up to $1' }] },
]
const asked = (scope: string, security: unknown = 'scope'): Ran => ({
  exitCode: 0, stderr: '',
  stdout: JSON.stringify({
    reviewer: { model: scope, effort: 'medium' }, said: 'reviewer', router: null, at: '{model} at {effort}', thinks: 'effort',
    often: { asked: 'reviews', every: 'every version', once: 'once per step' }, limits: LIMITS, limited: 'limits',
    choices: [own('opus'), own('sonnet'), own(LARGE, true)], same: own('scope'),
    lenses: [
      { name: 'scope', asks: 'reviews the plan', reviewer: { model: scope, effort: 'medium' }, who: `${scope} at medium`, said: `frame-loop: reviewer · ${scope} at medium` },
      { name: 'security', asks: 'reviews for harm', reviewer: security, who: 'as Scope', said: 'frame-loop: reviewer security · as Scope' },
    ],
    recipe: 'recipes', recipes: [{ name: 'two', said: 'Two · a second look', needs: '', sets: [{ name: 'security', model: LARGE, effort: 'low' }] }],
  }),
})
const WAITS = 'frame-loop: reviewer sonnet at medium · waits for a Bash call to end'
const waiting = (verb: string, to: string, at = NOTES, waits = WAITS): Record<string, Answer> => {
  const mine = { to, at: 1, root: at.root, folder: at.folder, waits }
  return { [keyOf(verb, mine)]: mine }
}
const opened = (all: Record<string, Answer>, ran = asked('opus')): Offer => waited(settingsOf(ran, NOTES)!, all)
const drawn = (s: Offer, width = 70, rows = 40): string[] => settingsScreen(s, width, rows).lines.map(l => l.text)

test('opened again, the pane picks what was saved and says what it waits for, with nothing to save', () => {
  const s = opened(waiting('reviewer', 'sonnet medium'))
  const said = drawn(s)
  assert.ok(said.some(line => /^Reviewer +sonnet /.test(line)), said.join('\n'))
  assert.ok(said.includes('Waits for a Bash call to end'), said.join('\n'))
  assert.deepEqual(saves(s), [])
  assert.ok(!said.some(line => line.includes('Save')))
})

test('with nothing that waits the pane is as it was', () => {
  const s = settingsOf(asked('opus'), NOTES)!
  assert.deepEqual(drawn(waited(s, {})), drawn(s))
  assert.ok(!drawn(s).some(line => line.startsWith('Waits')))
})

test('the reviewer from before can be picked and saved again while the new one waits', () => {
  const s = picked(opened(waiting('reviewer', 'sonnet medium')), { model: 'opus' })
  assert.deepEqual(saves(s), [{ of: '', to: 'opus medium' }])
  assert.ok(drawn(s).some(line => line.includes('Save')))
})

test("a lens's own reviewer that waits is picked with how often it reviews and its limits, on its tab alone", () => {
  const s = opened(waiting('reviewer security', `${LARGE} low once reads 50000 usd 1`))
  const security = s.lenses.find(l => l.name === 'security')!
  assert.deepEqual([security.model, security.effort, security.often, security.limits], [LARGE, 'low', 'once', { reads: '50000', usd: '1' }])
  assert.deepEqual(saves(s), [])
  assert.ok(!drawn(s).some(line => line.startsWith('Waits'))) // Scope's tab: nothing of it waits
  assert.ok(drawn(picked(s, { of: 'security' })).includes('Waits for a Bash call to end'))
})

test('a lens given back to who reviews the rows, and an effort left to the model, are read as saved', () => {
  const s = opened(waiting('reviewer security', 'scope'), asked('opus', { model: LARGE, effort: 'low' }))
  assert.equal(s.lenses.find(l => l.name === 'security')!.model, 'scope')
  assert.deepEqual(saves(s), [])
  const left = opened(waiting('reviewer', 'sonnet'))
  assert.equal(left.lenses[0]!.effort, '-')
  assert.deepEqual(saves(left), [])
})

test("the recipes' tab says who reviews now, who was saved in their place and what that waits for", () => {
  const said = drawn(picked(opened(waiting('reviewer', 'sonnet medium')), { of: 'recipes' }), 100)
  const scope = said.find(line => line.startsWith('Scope'))
  assert.ok(scope?.endsWith('opus at medium → sonnet at medium · waits for a Bash call to end'), scope)
})

test('what waits in another project, or is no reviewer, changes nothing here', () => {
  for (const all of [waiting('reviewer', 'sonnet medium', QUEUE), waiting('switch', 'on'), waiting('again', 'yes')])
    assert.deepEqual(drawn(opened(all)), drawn(settingsOf(asked('opus'), NOTES)!))
})

test('one that is offered no more stands as who reviews now, with what waits beside it', () => {
  const s = opened(waiting('reviewer', 'openrouter/made-up/gone medium'))
  assert.equal(s.lenses[0]!.model, 'opus')
  assert.deepEqual(saves(s), [])
  assert.ok(drawn(s).includes('Waits for a Bash call to end'))
})

test('the answer of the command says who reviews now, then what waits', () => {
  assert.equal(nowOf(opened({})).split('\n').length, 1)
  const [now, waits, ...more] = nowOf(opened(waiting('reviewer', 'sonnet medium'))).split('\n')
  assert.ok(now!.startsWith('reviewer · opus at medium · '), now)
  assert.equal(waits, 'reviewer sonnet at medium · waits for a Bash call to end')
  assert.deepEqual(more, [])
})

test('once it is written the pane says so, and keeps what was picked since and not saved', () => {
  const s = picked(picked(opened(waiting('reviewer', 'sonnet medium')), { of: 'security' }), { model: LARGE })
  const after = waited(renewed(listed(s, 'effort'), settingsOf(asked('sonnet'), NOTES)!), {})
  assert.deepEqual([after.of, after.list], ['security', 'effort']) // where they are in the pane stays
  assert.deepEqual(saves(after), [{ of: 'security', to: LARGE }])
  assert.equal(after.lenses[0]!.who, 'sonnet at medium')
  const scope = picked(after, { of: 'scope' })
  assert.ok(!drawn(scope).some(line => line.startsWith('Waits')))
})

test('one written otherwise, as by a newer answer in another window, is shown as it now stands', () => {
  const after = waited(renewed(opened(waiting('reviewer', 'sonnet medium')), settingsOf(asked('opus'), NOTES)!), {})
  assert.equal(after.lenses[0]!.model, 'opus')
  assert.deepEqual(saves(after), [])
})

test('the line of what waits takes its row where the pane is measured, and leaves no short pane without its keys', () => {
  const [plain, held] = [opened({}), opened(waiting('reviewer', 'sonnet medium'))]
  assert.ok(settingsRows(held, 70) >= settingsRows(plain, 70))
  const short = settingsScreen(held, 70, 9).lines
  assert.equal(short.at(-1)!.key, 'keys')
  assert.ok(short.some(l => l.key === 'waits'))
})
