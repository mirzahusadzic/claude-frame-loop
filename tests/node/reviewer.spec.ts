// Who reviews, where the person chose one: named by /frame-loop, with who gets the code and who is billed, as `line`
// answers it. The default is never named there; the picker names who reviews in its tab Lenses (lenses-tab.spec.ts).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { lineOfRan } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { commandText, lineOf, usageRows, usageText } from '../../hooks/band/line'

const WHO = 'openrouter/made-up/large at high · code sent to made-up · billed to your router’s account'
const answer = (out: object): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify(out) })
test('what line answers is read back, made safe to draw', () => {
  const line = (reviewer?: unknown) => lineOf(lineOfRan(answer({ line: '', tension: {}, reviewer }))).reviewer
  assert.deepEqual([line(WHO), line(null), line(), line(7)], [WHO, '', '', ''])
  assert.ok(!line('a\u001b[31mb').includes('\u001b'))
})

test('/frame-loop tells the one they chose last, with a plan, with none and with one in the picker', () => {
  const told = `${LABELS.reviewer} · ${WHO}`
  const text = (more: object, held = false) => commandText(lineOf(JSON.stringify({ line: '', tension: {}, ...more })), 0, held).split('\n')
  assert.deepEqual(text({ reviewer: WHO }).slice(1), [...usageRows.split('\n'), told])
  assert.deepEqual(text({ reviewer: WHO }, true), [...usageText.split('\n'), told])
  const plan = text({ reviewer: WHO, tension: { open: 2 }, parts: {} })
  assert.deepEqual([plan.length, plan.at(-1)], [2, told])
  assert.ok(!text({}).join('\n').includes(`${LABELS.reviewer} ·`))
})
