// The settings pane's lenses, a tab each: who reviews each, one picked for each, what Save then writes, and what the picker tells
// of a lens with a reviewer of its own. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { shownOf, type Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { LEFT, nowOf, picked, refusedOf, savedOf, saves, settingsOf, settingsScreen } from '../../hooks/band/settings'
import { callsOf, plain, screen } from '../../hooks/band/view'
import type { Lens, Offer } from '../../types'
import { PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'
import { lineAt, on, rowAt, texts, values } from './pane'

const EFFORTS = ['low', 'medium', 'high']
const ROUTED = 'openrouter/made-up/large'
const COSTS = 'code sent to Anthropic · on your Claude sign-in'
const choice = (model: string | null, efforts = EFFORTS, costs = COSTS) => {
  const who = model ?? 'this session’s own model'
  return { model, who, costs, said: `${who} · ${costs}`, efforts }
}
const lens = (name: string, reviewer: unknown, who: string) =>
  ({ name, reviewer, who, said: `frame-loop: reviewer · ${name === 'scope' ? '' : `${name} · `}${who}` })
const AS_SCOPE = 'same as Scope'
const answer = (more: object = {}): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  reviewer: { model: 'opus', effort: 'medium' }, said: 'frame-loop: reviewer · opus at medium', router: null,
  at: '{model} at {effort}', same: { model: 'scope', who: AS_SCOPE, costs: 'reviewed together with Scope, in one call', said: 'same as Scope · reviewed together with Scope, in one call', efforts: [] },
  choices: [choice('opus'), choice('sonnet'), choice(null, []), choice(ROUTED, EFFORTS, 'code sent to made-up · billed to your router’s account')],
  lenses: [
    lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('security', 'scope', AS_SCOPE),
    lens('concurrency', { model: ROUTED, effort: null }, ROUTED), lens('failures', null, 'this session’s own model'),
  ], ...more }) })
const opened = (more: object = {}) => {
  const s = settingsOf(answer(more))
  if (!s) throw new Error('not opened')
  return s
}
const bar = (s: Offer) => settingsScreen(s).lines.find(l => l.tabs)?.text

test('the pane has a tab for each lens, a mark on one with a reviewer of its own, and opens on Scope', () => {
  const s = opened()
  assert.equal(bar(s), ` 1: Scope   2: Security   3: Concurrency ${LABELS.own}   4: Failures ${LABELS.own} `)
  assert.equal(nowOf(s), `reviewer · opus at medium · ${LABELS.here}`)
  assert.deepEqual(values(s, 'model'), ['opus', 'sonnet', 'session', ROUTED]) // Scope is never as Scope
})

test('with no lens but Scope there is no bar of one, nor a digit for it', () => {
  const s = opened({ lenses: [lens('scope', null, 'this session’s own model')] })
  assert.equal(bar(s), undefined)
  assert.equal(lineAt(s, 'keys'), 'tab: next · enter: change · esc: close')
})

test('a lens picked shows who reviews it, and may go back to Scope', () => {
  const s = picked(opened(), { of: 'security' })
  assert.equal(nowOf(s), nowOf(opened())) // the plan's rows still
  assert.deepEqual([on(s, 'model'), rowAt(s, 'effort'), lineAt(s, 'costs')], ['scope', undefined, 'Reviewed together with Scope, in one call']) // it thinks as Scope's does
  assert.deepEqual(texts(s, 'model')[0], 'same as Scope')
  assert.deepEqual(settingsScreen(s).lines.find(l => l.tabs)?.tabs?.filter(t => t.lit).map(t => t.name), ['security'])
  assert.deepEqual(saves(picked(picked(opened(), { of: 'concurrency' }), { model: 'scope' })), [{ of: 'concurrency', to: 'scope' }])
  assert.equal(picked(s, { of: 'taste' }), s)
})

test('each pick waits for Save, which writes every one of them', () => {
  let s = picked(picked(picked(opened(), { of: 'security' }), { model: ROUTED }), { effort: 'high' })
  s = picked(picked(s, { of: 'scope' }), { effort: LEFT })
  assert.deepEqual(s.lenses.slice(0, 2).map(l => l.who), ['opus at medium', AS_SCOPE]) // who reviews now is as it was
  assert.deepEqual(saves(s), [{ of: '', to: 'opus' }, { of: 'security', to: `${ROUTED} high` }])
  const refused = refusedOf(savedOf(s, '', 'opus'), 'frame-loop: reviewer · refused · lock held')
  assert.deepEqual(saves(refused), [{ of: 'security', to: `${ROUTED} high` }]) // what is written is not written again
})

test('with nothing changed there is nothing to save, whichever lens is shown', () => {
  assert.deepEqual([saves(opened()), saves(picked(opened(), { of: 'failures' }))], [[], []])
})

test('a reviewer no longer offered stays as it is and leaves the others to pick', () => {
  const s = opened({ router: 'router not installed', choices: [choice('opus'), choice(null, [])] })
  assert.ok(bar(s)?.includes(`Concurrency ${LABELS.own}`))
  const at = picked(s, { of: 'concurrency' })
  assert.deepEqual([on(at, 'model'), lineAt(at, 'save'), saves(at)], [undefined, undefined, []])
  assert.ok(lineAt(at, 'model')?.includes(ROUTED)) // who reviews it still stands in its row
  assert.deepEqual(saves(picked(at, { model: 'opus' })), [{ of: 'concurrency', to: 'opus' }])
})

const BY = `${ROUTED} at high · code sent to made-up`
const LENSES: Lens[] = [
  { name: 'scope', asks: 'Reviews each change against the plan you approved', on: true },
  { name: 'security', asks: 'Looks for unauthorized access and exposed secrets or personal data', on: true, by: BY, who: ROUTED, apart: true },
  { name: 'failures', asks: 'Looks for data loss caused by errors, interruptions or upgrades', on: false, by: BY, who: ROUTED, apart: true },
]
const tab = (lenses: Lens[], raw = QUIET_FILE) => {
  const o = run([{ ...proposed(raw), lenses } as never, { type: 'group', to: 'lenses' }]).state.open!
  return plain(screen(o, 100, '/home/a/shop', '', false, true)).map(l => l.trim())
}

test('the picker names who reviews a lens of its own, and counts the calls as they are ticked', () => {
  const lines = tab(LENSES)
  const at = lines.findIndex(l => l.includes('] Security'))
  assert.ok(lines.slice(at + 1, at + 3).join(' ').includes(BY), lines.join('\n'))
  assert.ok(lines.includes('2 model calls for each finished step'), lines.join('\n'))
  const calls = (...on: [boolean, string?][]) =>
    callsOf({ lenses: on.map(([on_, who], n) => ({ name: `${n}`, asks: '', on: on_, ...(who ? { who, apart: true } : {}) })) } as never)
  assert.equal(calls([true], [true], [false, 'a']), 1) // as Scope, in its call
  assert.equal(calls([true], [true, 'a'], [true, 'a']), 2) // one reviewer, one call
  assert.equal(calls([true], [true, 'a'], [true, 'b']), 3)
  assert.equal(calls([false], [true, 'a']), 1) // with Scope off nobody else is asked
})

test('`show` tells the picker who reviews a lens, only where it has one of its own', () => {
  const lenses = [{ name: 'scope', asks: 'a', on: true, by: null }, { name: 'security', asks: 'b', on: false, by: BY }]
  const said = { exitCode: 0, stderr: '', stdout: JSON.stringify({ proposal: PIECES_FILE, shown: 'a', check: 'on', lenses }) }
  assert.deepEqual(shownOf(said, '1')?.lenses, [{ name: 'scope', asks: 'a', on: true }, { name: 'security', asks: 'b', on: false, by: BY }])
})

const OFTEN = { asked: 'frequency', every: 'every revision', once: 'once per step' }
const oftens = (s: Offer) => texts(s, 'often')

test('how often is picked beside a reviewer of a lens’s own, and Save writes it with that reviewer', () => {
  const s = picked(opened({ often: OFTEN }), { of: 'concurrency' })
  assert.deepEqual([oftens(s), on(s, 'often'), rowAt(s, 'often')?.label], [['every revision', 'once per step'], 'every', 'Frequency'])
  const once = picked(s, { often: 'once' })
  assert.equal(rowAt(once, 'often')?.value, 'once per step')
  assert.deepEqual(saves(once), [{ of: 'concurrency', to: `${ROUTED} once` }])
  assert.deepEqual(saves(picked(once, { effort: 'high' })), [{ of: 'concurrency', to: `${ROUTED} high once` }])
  assert.equal(picked(s, { often: 'twice' }), s)
})

test('how often is offered neither for Scope nor for a lens that goes with it', () => {
  const s = opened({ often: OFTEN })
  assert.deepEqual(oftens(s), [])
  assert.equal(picked(s, { often: 'once' }), s)
  assert.deepEqual(oftens(picked(s, { of: 'security' })), [])
  const back = picked(picked(picked(s, { of: 'concurrency' }), { often: 'once' }), { model: 'scope' })
  assert.deepEqual([oftens(back), saves(back)], [[], [{ of: 'concurrency', to: 'scope' }]])
})

test('a lens asked once opens so, and is every revision again at a pick', () => {
  const asked = lens('failures', { model: null, effort: null }, 'this session’s own model · once per step')
  const s = picked(opened({ often: OFTEN, lenses: [lens('scope', 'opus', 'opus'), { ...asked, once: true }] }), { of: 'failures' })
  assert.deepEqual([on(s, 'often'), saves(s)], ['once', []])
  assert.deepEqual(saves(picked(s, { often: 'every' })), [{ of: 'failures', to: 'session' }])
})

const amounts = (...of: [string, string][]) => of.map(([value, said]) => ({ value, said, whole: `at most ${said}` }))
const LIMITS = [
  { name: 'reads', asked: 'input tokens per call', none: 'no limit', offers: amounts(['16000', '16,000'], ['32000', '32,000']) },
  { name: 'writes', asked: 'output tokens per call', none: 'no limit', offers: amounts(['8000', '8,000']) },
  { name: 'usd', asked: 'cost per plan', none: 'no limit', offers: amounts(['0.5', '$0.50'], ['5', '$5.00']) },
]
const PRICED = { often: OFTEN, limits: LIMITS, choices: [choice('opus'), choice(null, []), { ...choice(ROUTED), priced: true }] }
const lists = (s: Offer) => (rowAt(s, 'limits')?.groups ?? []).map(g => [g.head, g.rows.find(r => r.on)?.key.split('-').slice(2).join('-')])

test('each limit is picked beside a reviewer of a lens’s own, and Save writes it after its name', () => {
  const s = picked(opened(PRICED), { of: 'concurrency' })
  assert.deepEqual(lists(s), [['Input tokens per call', '-'], ['Output tokens per call', '-'], ['Cost per plan', '-']])
  assert.deepEqual(rowAt(s, 'limits')?.groups[1]?.rows.map(r => r.text), ['no limit', '8,000'])
  const held = [{ often: 'once' }, { limit: 'usd', to: '5' }, { limit: 'reads', to: '16000' }].reduce((at, to) => picked(at, to), s)
  assert.deepEqual(saves(held), [{ of: 'concurrency', to: `${ROUTED} once reads 16000 usd 5` }])
  assert.equal(rowAt(held, 'limits')?.value, 'at most 16,000 · at most $5.00')
  assert.deepEqual(saves(picked(held, { limit: 'usd', to: '-' })), [{ of: 'concurrency', to: `${ROUTED} once reads 16000` }])
  assert.equal(picked(s, { limit: 'reads', to: '17' }), s)
  assert.equal(picked(s, { limit: 'calls', to: '-' }), s)
})

test('money is offered only for a reviewer whose price bounds a call, and none of it goes to another', () => {
  const s = picked(opened(PRICED), { of: 'concurrency' })
  const held = picked(picked(s, { limit: 'usd', to: '5' }), { limit: 'writes', to: '8000' })
  const other = picked(held, { model: 'opus' })
  assert.deepEqual(lists(other), [['Input tokens per call', '-'], ['Output tokens per call', '8000']])
  assert.deepEqual(saves(other), [{ of: 'concurrency', to: 'opus writes 8000' }])
  assert.equal(picked(other, { limit: 'usd', to: '5' }), other)
  assert.deepEqual([lists(opened(PRICED)), lists(picked(held, { model: 'scope' }))], [[], []]) // the plan's rows have none
})

test('a limit set before opens so, and one of money stays where the router tells no price now', () => {
  const asked = { ...lens('failures', { model: ROUTED, effort: null }, `${ROUTED} · up to $5.00 per plan`), usd: 5, reads: 16000 }
  const choices = [choice('opus'), choice(ROUTED)]
  const s = picked(opened({ ...PRICED, choices, lenses: [lens('scope', 'opus', 'opus'), asked] }), { of: 'failures' })
  assert.deepEqual(lists(s), [['Input tokens per call', '16000'], ['Output tokens per call', '-'], ['Cost per plan', '5']])
  assert.deepEqual(saves(s), [])
  assert.deepEqual(saves(picked(s, { often: 'once' })), [{ of: 'failures', to: `${ROUTED} once reads 16000 usd 5` }])
})
