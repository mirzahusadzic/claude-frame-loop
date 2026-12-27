// A proposal whose rows moved while it waited: the one built again of what is left takes its place, one with nothing
// left is let go with why, and the next opens either way. No host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { goneOf, shownOf } from '../../hooks/band/frameloop'
import { closedTold, EMPTY, held, replacedTold, step } from '../../hooks/band/picker'
import type { Picker } from '../../types'
import { PIECES_FILE, proposed, run } from './fixtures'

const WHY = 'what it names is no longer in the plan'
const PLAN = { ...PIECES_FILE, id: '1' }
const CLOSE = { ...PIECES_FILE, id: '2', kind: 'close', reason: { words: 'It is done.', about: ['A task.', 'A second.'] } }
const LEFT = { ...CLOSE, id: '4', reason: { ...CLOSE.reason, about: ['A second.'] } }
const NEXT = { ...PIECES_FILE, id: '3', plan: 'b'.repeat(16) }
const ids = (s: Picker) => held(s).join(' ')
const written = (s: Picker, id: string) => step({ ...s, open: { ...s.open!, writing: true } }, { type: 'written', id, said: 'I approved it.', closing: '' })

test('a close built again as it opens takes the place of the one kept, and what waits behind it stays', () => {
  const queue = run([proposed(PLAN), proposed(CLOSE), proposed(NEXT)])
  const opens = written(queue.state, '1')
  assert.deepEqual(opens.effects[0], { kind: 'load', id: '2' })
  const { state } = step(opens.state, { ...proposed(LEFT), was: '2' } as Parameters<typeof step>[1])
  assert.equal(ids(state), '4 3') // the old one waits no more
  assert.deepEqual(state.open?.proposal.reason?.about, ['A second.'])
  assert.deepEqual(state.told, [replacedTold('2')]) // the session is told at its next prompt
})

test('one with nothing left is let go with why, open or waiting, and the next opens', () => {
  const queue = run([proposed(PLAN), proposed(CLOSE), proposed(NEXT)])
  const waiting = step(written(queue.state, '1').state, { type: 'lost', id: '2', why: WHY })
  assert.deepEqual([waiting.state.told, waiting.effects], [[closedTold('2', WHY)], [{ kind: 'load', id: '3' }]])
  const open = run([proposed(CLOSE), proposed(NEXT)]).state
  const gone = step(open, { type: 'lost', id: '2', why: WHY })
  assert.deepEqual([gone.state.open, gone.state.told, gone.effects], [null, [closedTold('2', WHY)], [{ kind: 'load', id: '3' }]])
  assert.equal(closedTold('2', WHY), 'frame-loop · proposal 2: closed · nothing written · what it names is no longer in the plan')
  const writing = { ...open, open: { ...open.open!, writing: true } }
  assert.equal(step(writing, { type: 'lost', id: '2', why: WHY }).state, writing) // under the writer nothing changes
})

test('why it is gone is read of a refusal alone, and the id it is kept under now of the proposal itself', () => {
  const ran = (out: unknown, exitCode: number) => ({ exitCode, stdout: JSON.stringify(out), stderr: '' })
  assert.equal(goneOf(ran({ proposal: null, gone: WHY }, 1)), WHY)
  for (const other of [ran({ proposal: null, said: 'no proposal 2' }, 1), ran({ gone: WHY }, 0)]) assert.equal(goneOf(other), '')
  assert.equal(shownOf(ran({ proposal: LEFT, shown: 'a'.repeat(64), check: 'on' }, 0), '2')?.id, '4')
  assert.equal(EMPTY.open, null)
})
