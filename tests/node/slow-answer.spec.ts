// A command cut at its time, as on a computer too busy to start it: no raw error, and a look let be for the next one.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import { failure, letBe, lostOf, proposedOf, saidOf } from '../../hooks/band/frameloop'

// The host's own error where a command still runs at its time, which held a path of the tool's and milliseconds.
const CUT = new Error('frame-loop: $.process.run(/the/plugin/hooks/hand.sh) aborted: still running after 15000ms')
const band = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8')

test('a command cut at its time says how long it was given, with no word of the host’s error', () => {
  const late = lostOf(CUT, 15004, 15000)
  assert.equal(saidOf(late, 'switch'), 'frame-loop: switch · could not run · no answer within 15 seconds')
  assert.equal(failure(lostOf(CUT, 60000, 60000)), 'no answer within 60 seconds')
  assert.deepEqual(proposedOf(late), { kind: 'failed', text: 'no answer within 15 seconds' })
})

test('one that failed before its time says what the system said', () => {
  const failed = lostOf(new Error('spawn ENOENT'), 12, 15000)
  assert.equal(saidOf(failed, 'switch'), 'frame-loop: switch · could not run · Error: spawn ENOENT')
  assert.equal(letBe(failed), false)
})

test('a look cut at its time is let be, as one the lock refused is, and any other failure is told', () => {
  assert.equal(letBe(lostOf(CUT, 5001, 5000)), true)
  assert.equal(letBe({ exitCode: 1, stdout: '{"locked": true}', stderr: '' }), true)
  assert.equal(letBe({ exitCode: 1, stdout: '', stderr: 'no module named frameloop' }), false)
})

test('a message waits five seconds at most for a look, whichever look it is', () => {
  assert.ok(band.includes('const LOOK_MS = 5000 '))
  const looks = band.split('\n').filter(line => line.includes("run($, 'look'"))
  assert.deepEqual(looks.map(line => line.includes('LOOK_MS')), [true, true])
})
