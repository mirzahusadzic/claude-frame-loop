// The person's answers about the steps the picker asks about by itself: sent to the session the moment they are saved,
// as an approval is, each step under its number with what became of it, and told nowhere else again.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { held, pickerTold } from '../../hooks/band/picker'
import type { Picker } from '../../types'
import { PIECES_FILE, proposed, run } from './fixtures'

const step = (words: string) => ({
  words, of: 'Notes stay in order.', narrows: null, owner: 'work', step: { maker: 'ledger', lines: [words] }, predicts: 'fulfilled',
  ask: 'Keep this row as it stands, closed by you?', ledger: { step: 1, rests: [], parts: [] },
})
const ask = (id: string, ...steps: string[]) => ({
  id, kind: 'settle', place: '', title: 'settle', reason: null, items: steps.map(step), holds: [],
  asks: steps.map(() => ({ plan: 'a', step: 'b', state: 'unread', why: null, address: null, told: ['failed · It keeps their order.'] })),
})
const KEEPS = 'Notes keep their order as they come.'
const YES = { type: 'yes' } as const, NAY = { type: 'no' } as const, OK = { type: 'approve' } as const
const at = (state: Picker, ...events: Parameters<typeof run>[0]) => run(events, state)
const saved = (id: string, said: string) => ({ type: 'written', id, said, closing: '' }) as const
const SAID = `I answered in the picker:\n  1  ${KEEPS} · closed`

test('a closed step is sent to the session at once, and to nobody again later', () => {
  const pressed = at(run([proposed(ask('4', KEEPS))]).state, YES, OK)
  assert.deepEqual(pressed.effects.filter(fx => fx.kind === 'approve').length, 1)
  const done = at(pressed.state, saved('4', SAID))
  assert.deepEqual(done.effects, [{ kind: 'submit', text: SAID }])
  assert.equal(done.state.open, null)
  assert.deepEqual(pickerTold(done.state), []) // the next message carries nothing of it
})

test('a step left open is sent as well, since a no is an answer', () => {
  const said = `I answered in the picker:\n  1  ${KEEPS} · left open`
  const done = at(run([proposed(ask('4', KEEPS))]).state, NAY, OK, saved('4', said))
  assert.deepEqual(done.effects.filter(fx => fx.kind === 'submit'), [{ kind: 'submit', text: said }])
})

test('it is no approval: the line above the prompt says nothing of a plan', () => {
  assert.equal(at(run([proposed(ask('4', KEEPS))]).state, YES, OK, saved('4', SAID)).state.closing, '')
})

test('ten steps and more start their words in one column', () => {
  const steps = Array.from({ length: 10 }, (_, n) => `Step ${n + 1} keeps its notes.`)
  const said = ['I answered in the picker:', ...steps.map((words, n) => `  ${n + 1}  ${words} · closed`)].join('\n')
  const done = at(run([proposed(ask('4', ...steps))]).state, ...steps.map(() => YES), OK, saved('4', said))
  const [sent] = done.effects.filter(fx => fx.kind === 'submit')
  const rows = (sent && 'text' in sent ? sent.text : '').split('\n').slice(1)
  assert.deepEqual([...new Set(rows.map(line => line.indexOf('Step')))], [6])
})

test('a plan that came in front opens alone, and the answers wait for no plan behind them', () => {
  const front = at(run([proposed(ask('4', KEEPS))]).state, YES, proposed({ ...PIECES_FILE, id: '6' }))
  assert.deepEqual(held(front.state), ['6'])
  const back = at(front.state, { type: 'changed', text: 'drop it' }, { type: 'withdrawn' }, proposed(ask('4', KEEPS)), OK, saved('4', SAID))
  assert.deepEqual(back.effects.at(-1), { kind: 'submit', text: SAID })
})
