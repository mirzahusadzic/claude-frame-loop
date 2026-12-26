// Who reviews, where the person chose one: named by /frame-loop, each reviewer by the lenses it has, as `line` answers
// them. Where nobody chose one none is named; the picker names them in its tab Lenses (lenses-tab.spec.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { lineOfRan } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { commandText, lineOf, usageRows, usageText } from '../../hooks/band/line'

const WHO = 'openrouter/made-up/large at high · code sent to made-up · billed to your router’s account'
const answer = (out: object): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify(out) })
test('what line answers is read back, made safe to draw', () => {
  const line = (reviewers?: unknown) => lineOf(lineOfRan(answer({ line: '', tension: {}, reviewers }))).reviewers
  assert.deepEqual([line([{ lenses: [], said: WHO }]), line([{ said: WHO }]), line([]), line(null), line(), line(7), line([null, 'x', {}])],
    [[WHO], [WHO], [], [], [], [], []])
  assert.ok(!line([{ lenses: ['a\u001b[31mb'], said: 'a\u001b[31mb' }])[0]!.includes('\u001b'))
})

test('/frame-loop tells the one they chose last, with a plan, with none and with one in the picker', () => {
  const told = `${LABELS.reviewer} · ${WHO}`
  const text = (more: object, held = false) => commandText(lineOf(JSON.stringify({ line: '', tension: {}, ...more })), 0, held).split('\n')
  const reviewers = [{ lenses: [], said: WHO }]
  assert.deepEqual(text({ reviewers }).slice(1), [...usageRows.split('\n'), told])
  assert.deepEqual(text({ reviewers }, true), [...usageText.split('\n'), told])
  const plan = text({ reviewers, tension: { open: 2 }, parts: {} })
  assert.deepEqual([plan.length, plan.at(-1)], [2, told])
  assert.ok(!text({}).join('\n').includes(`${LABELS.reviewer} ·`))
})

test('with lenses that have a reviewer of their own, each reviewer is told by the lenses it has', () => {
  const reviewers = [{ lenses: ['scope', 'concurrency'], said: 'opus at medium · code sent to Anthropic' }, { lenses: ['security'], said: WHO }]
  const told = commandText(lineOf(JSON.stringify({ line: '', tension: { open: 1 }, parts: {}, reviewers })), 0).split('\n')
  assert.deepEqual(told.slice(1), [
    `${LABELS.reviewer} · Scope, Concurrency · opus at medium · code sent to Anthropic`, `${LABELS.reviewer} · Security · ${WHO}`])
})
