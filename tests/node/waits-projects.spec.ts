// The person's answers that wait in more than one project: each kept by the project it was typed in, so only a newer
// one there takes its place.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import type { Answer } from '../../types'
import { answeredBy, keyOf, untilWritten, verbOf, without } from '../../hooks/band/waits'

const answer = (to: string, name: string, folder = `/m/${name}`): Answer => ({ to, at: 1, root: `/w/${name}`, folder })
const HERE = answer('off', 'here'), THERE = answer('on', 'there')
const ran = (exitCode: number, said: object): Ran => ({ exitCode, stdout: JSON.stringify(said), stderr: '' })
const busy = ran(1, { said: 'refused', busy: true, waits: 'waits' }), written = ran(0, { said: 'written' })
const settle = async () => {
  for (let n = 0; n < 20; n++) await null // each step of a write under way
}

// One answer in one project, waiting for a call that ends as the test lets its pause go.
const waiting = async (verb: string, of: Answer) => {
  const landed: Ran[] = [], pauses: (() => void)[] = []
  let tries = 0
  await untilWritten(
    keyOf(verb, of),
    async stands => (stands() ? (tries++ ? written : busy) : null),
    () => new Promise<void>(done => pauses.push(done)),
    late => landed.push(late),
  )
  return async () => {
    pauses.shift()?.()
    await settle()
    return landed.length
  }
}

test('an answer typed in another project leaves the one that waits here', async () => {
  const here = await waiting('switch', HERE), there = await waiting('switch', THERE)
  assert.deepEqual([await here(), await there()], [1, 1]) // each written, neither let go
})

test('a newer answer of the same project takes the place of the one that waits there, and of no other', async () => {
  const older = await waiting('switch', HERE), there = await waiting('switch', THERE)
  const newer = await waiting('switch', { ...HERE, to: 'on' })
  assert.deepEqual([await older(), await newer(), await there()], [0, 1, 1])
})

test('filters answered with a plan let go of the one that waits in the plan’s own project alone', async () => {
  const here = await waiting('filters', HERE), there = await waiting('filters', THERE)
  answeredBy(keyOf('filters', HERE))
  assert.deepEqual([await here(), await there()], [0, 1])
})

test('what is kept of an answer goes by its verb and its project, one of a release before among them', () => {
  const kept = { [keyOf('switch', HERE)]: HERE, [keyOf('switch', THERE)]: THERE, [keyOf('reviewer security', HERE)]: HERE }
  assert.deepEqual(Object.keys(without(kept, 'switch', HERE)), [keyOf('switch', THERE), keyOf('reviewer security', HERE)])
  assert.deepEqual(Object.keys(kept).map(verbOf), ['switch', 'switch', 'reviewer security'])
  assert.deepEqual([verbOf('switch'), without({ switch: HERE }, 'switch', HERE)], ['switch', {}]) // kept by its verb alone then
  assert.deepEqual(without({ switch: HERE }, 'switch', THERE), { switch: HERE })
})

test('two answers typed where no folder is known are told apart by where they were typed', () => {
  assert.notEqual(keyOf('switch', answer('on', 'here', '')), keyOf('switch', answer('on', 'there', '')))
})
