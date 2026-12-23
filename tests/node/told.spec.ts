// The host hands the model the first 4,096 characters of a tool's description, counted as JavaScript counts them, and
// cuts the rest away with nobody told. So no text of a tool may grow past them.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { LABELS } from '../../hooks/band/labels'

const HANDED_ON = 4096

test('the host hands on each tool\'s own text whole', () => {
  for (const [name, text] of Object.entries({ propose: LABELS.tool, amend: LABELS.amendTool, withdraw: LABELS.withdrawTool }))
    assert.ok(text.length < HANDED_ON, `${name} has ${text.length} characters, and the model gets ${HANDED_ON}`)
})
