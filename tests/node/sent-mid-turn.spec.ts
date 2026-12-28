// What the person does in the picker while a turn runs: it enters that turn, never waiting under the prompt for its end.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import { sentNow } from '../../hooks/band/frameloop'

const band = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8')
const lines = band.split('\n')
const submits = lines.filter(line => line.includes('submitted($, ')) // the one way a message leaves the picker

test('an approval enters the running turn, as the plugin’s own message', () => {
  assert.deepEqual(sentNow('I approved the plan: 1 task.'), { text: 'I approved the plan: 1 task.', wait: false })
  assert.equal(submits.filter(line => line.includes('sentNow(text), wrote)')).length, 1)
})

test('a change typed under a row and a no enter it too, read as the person’s own words', () => {
  assert.deepEqual(sentNow('Newest first.', true), { text: 'Newest first.', wait: false, asUser: true })
  assert.deepEqual(['sentNow(text, true)', 'sentNow(fx.text, true)'].map(said => submits.filter(line => line.includes(said)).length), [2, 1])
})

test('no other message is sent, as after a check, whose agent the host wakes', () => {
  assert.deepEqual(submits.filter(line => !line.includes('sentNow(')), [])
  assert.deepEqual(lines.filter(line => line.includes('$.prompt.submit(')).map(line => line.trim()), ['return entered(await $.prompt.submit(message))'])
})
