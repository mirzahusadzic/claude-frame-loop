// The band's closing line counts what the approval answered, the same count its sentence tells the agent: the tasks
// of the plan as it now stands, and never the rows of the proposal alone. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { countedOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { closingOf } from '../../hooks/band/view'
import { AMEND_FILE, opened, QUIET_FILE } from './fixtures'

const answered = (more: object, exitCode = 0) => ({ exitCode, stderr: '', stdout: JSON.stringify({ said: 'made up', ...more }) })

test('the closing line holds the count the approval answered, whatever the proposal lists', () => {
  const counted = countedOf(answered({ counted: '7 tasks' }))
  assert.equal(closingOf(opened(QUIET_FILE), 'notes', counted), `${LABELS.name} · ${LABELS.approved} 7 tasks ${LABELS.in} notes`)
})

test('a row of a step closed is told as a row, as the agent is told it', () => {
  const counted = countedOf(answered({ counted: '1 row' }))
  assert.equal(closingOf(opened(QUIET_FILE), '', counted), `${LABELS.name} · ${LABELS.approved} 1 row`)
})

test('an amend counts none, though its plan has tasks', () => {
  const counted = countedOf(answered({ counted: '3 tasks' }))
  assert.equal(closingOf(opened(AMEND_FILE), 'notes', counted), `${LABELS.name} · ${LABELS.approved} ${LABELS.in} notes`)
})

test('an answer that wrote nothing, or gives no count, counts nothing', () => {
  for (const ran of [answered({ counted: '2 tasks' }, 1), answered({}), answered({ counted: 2 })]) assert.equal(countedOf(ran), '')
  assert.equal(closingOf(opened(QUIET_FILE), 'notes', ''), `${LABELS.name} · ${LABELS.approved} ${LABELS.in} notes`)
})
