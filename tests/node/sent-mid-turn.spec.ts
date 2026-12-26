// What the person does in the picker while a turn runs: it enters that turn, never waiting under the prompt for its end.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import { sentNow } from '../../hooks/band/frameloop'

const band = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8')
const submits = band.split('\n').filter(line => line.includes('$.prompt.submit('))

test('an approval enters the running turn, as the plugin’s own message', () => {
  assert.deepEqual(sentNow('I approved the plan: 1 task.'), { text: 'I approved the plan: 1 task.', wait: false })
  assert.equal(submits.filter(line => line.includes("sentNow([fx.text, ...told].join('\\n'))")).length, 1)
})

test('a change typed under a row and a no enter it too, read as the person’s own words', () => {
  assert.deepEqual(sentNow('Newest first.', true), { text: 'Newest first.', wait: false, asUser: true })
  assert.deepEqual(['sentNow(typed, true)', 'sentNow(text, true)'].map(said => submits.filter(line => line.includes(said)).length), [1, 1])
})

test('the one message that waits is the way on, which goes out only where no turn runs', () => {
  assert.deepEqual(submits.filter(line => !line.includes('sentNow(')).map(line => line.slice(line.indexOf('$.prompt')).split(')')[0]), ['$.prompt.submit({ text: last }'])
})
