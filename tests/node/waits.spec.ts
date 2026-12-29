// The person's own on, off or filters answer while a call is out: kept, asked again until it is written, the newest of
// theirs alone, and told as it lands.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { waitFor, type Ran } from '../../hooks/band/frameloop'
import { answeredBy, oneAtATime, untilWritten } from '../../hooks/band/waits'

const WAITS = 'frame-loop: switch off · waits for a Bash call to end'
const answer = (exitCode: number, said: object): Ran => ({ exitCode, stdout: JSON.stringify(said), stderr: '' })
const busy = answer(1, { switch: 'on', said: 'frame-loop: switch · refused · a Bash call is out', busy: true, waits: WAITS })
const written = answer(0, { switch: 'off', said: 'frame-loop: check off · commands still run' })
const refused = answer(1, { switch: 'on', said: 'frame-loop: switch · refused · inside a hook' })
const settle = async () => {
  for (let n = 0; n < 20; n++) await null // each step of a write under way
}

// The hand as it answers one try after another, each pause let go by the test.
const hand = (answers: Ran[]) => {
  const pauses: (() => void)[] = []
  const landed: Ran[] = []
  let tries = 0
  const go = (verb = 'switch') => untilWritten(
    verb,
    async stands => (stands() ? answers[Math.min(tries++, answers.length - 1)] ?? null : null),
    () => new Promise<void>(done => pauses.push(done)),
    ran => landed.push(ran),
  )
  const pass = async () => {
    pauses.shift()?.()
    await settle()
  }
  return { go, pass, landed, pauses, tries: () => tries }
}

test('only a call out, a check or the lock makes an answer wait, never a refusal', () => {
  assert.equal(waitFor(busy), WAITS)
  assert.equal(waitFor(written), '')
  assert.equal(waitFor(refused), '')
  assert.equal(waitFor({ exitCode: 1, stdout: '', stderr: 'no module' }), '')
})

test('an answer given while a call is out is written by itself once the call has ended, and told once', async () => {
  const h = hand([busy, busy, busy, written])
  assert.equal(await h.go(), busy) // said at once that it waits
  assert.equal(h.tries(), 1)
  await h.pass()
  await h.pass()
  assert.deepEqual(h.landed, []) // the call still runs
  await h.pass()
  assert.deepEqual(h.landed, [written])
  assert.equal(h.pauses.length, 0) // asked no more
})

test('an answer that can be written now is, and nothing is asked again', async () => {
  for (const now of [written, refused]) {
    const h = hand([now])
    assert.equal(await h.go(), now)
    await settle()
    assert.equal(h.pauses.length, 0)
    assert.deepEqual(h.landed, []) // answered already
  }
})

test('an answer refused for good after its wait is told so, never kept in silence', async () => {
  const h = hand([busy, refused])
  await h.go()
  await h.pass()
  assert.deepEqual(h.landed, [refused])
  assert.equal(h.pauses.length, 0)
})

test('a later answer by the same verb takes the place of one that waits, and another verb leaves it', async () => {
  const off = hand([busy, written]), on = hand([written]), filters = hand([busy, written])
  await off.go()
  await filters.go('filters')
  assert.equal(await on.go(), written) // the call ended, and they typed on before the off was asked again
  await off.pass()
  assert.equal(off.tries(), 1) // never written over their newer word
  assert.deepEqual(off.landed, [])
  await filters.pass()
  assert.deepEqual(filters.landed, [written])
})

test('an answer given with the plan lets go of the one that waits', async () => {
  const no = hand([busy, written])
  await no.go('filters')
  answeredBy('filters') // OK on a plan that asked of filters, with a yes
  await no.pass()
  assert.equal(no.tries(), 1)
})

test('of calls that come together one alone runs, before anything of it is awaited, and the next runs once it ended', async () => {
  const ran: string[] = []
  let release = () => {}
  const held = new Promise<void>(done => { release = done }) // what every run waits for, so none is left hanging
  const alone = oneAtATime()
  const once = (name: string) => alone(async () => {
    await null // as a read of the host's state
    ran.push(name)
    await held
    if (name === 'first') throw new Error('broke')
  })
  const calls = ['first', 'second', 'third'].map(name => once(name).then(() => '', (err: Error) => err.message)) // none has read anything yet
  for (let k = 0; k < 20; k++) await null // time enough for each that would run
  const during = [...ran]
  release()
  assert.deepEqual([during, await Promise.all(calls), ran], [['first'], ['broke', '', ''], ['first']])
  await once('after') // free again, though that one broke
  assert.deepEqual(ran, ['first', 'after'])
})
