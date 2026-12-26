// Who reviews, where the person chose one: named under the picker's header and by /frame-loop, with who gets the code
// and who is billed, read as `show` and `line` answer it. The default is never named.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { lineOfRan, shownOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { commandText, lineOf, usageRows, usageText } from '../../hooks/band/line'
import { cells } from '../../hooks/band/cells'
import { heightOf, plain, screen } from '../../hooks/band/view'
import { PIECES_FILE, proposed, read, run } from './fixtures'

const WHO = 'openrouter/made-up/large at high · code sent to made-up · billed to your router’s account'
const answer = (out: object): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify(out) })
const showing = (reviewer?: string) => {
  const o = run([{ ...proposed(PIECES_FILE), ...(reviewer ? { reviewer } : {}) } as ReturnType<typeof proposed>]).state.open
  if (!o) throw new Error('not opened')
  return o
}
const at = (o: ReturnType<typeof showing>, width: number, alert = '') => screen(o, width, 'notes', alert, false, true)

test('the picker names the one they chose under its header, with who gets the code and who is billed', () => {
  const [head, line] = plain(at(showing(WHO), 110))
  assert.ok(head?.includes(LABELS.pick))
  assert.equal(line?.trim(), `${LABELS.reviewer} · ${WHO}`)
  assert.ok(!plain(at(showing(), 90)).some(each => each.includes(LABELS.reviewer))) // the default is never named
})

test('a long name wraps whole under the header, always in view', () => {
  const sc = at(showing(WHO), 40, 'a failure')
  const top = plain(sc).slice(0, sc.head)
  const told = top.slice(top.findIndex(each => each.includes(LABELS.reviewer)), top.findIndex(each => each.includes('a failure')))
  assert.ok(told.length > 1 && told.every(each => cells(each) <= 40))
  assert.equal(told.map(each => each.trim()).join(' '), `${LABELS.reviewer} · ${WHO}`)
  assert.ok(heightOf(sc) >= sc.lines.length)
})

test('a plan shown again names the one chosen since, and none once the default is back', () => {
  const seen = { id: PIECES_FILE.id, proposal: read(PIECES_FILE), shown: `shown-${PIECES_FILE.id}`, check: 'on' as const }
  const later = run([{ type: 'reshown', ...seen, reviewer: WHO }], run([proposed(PIECES_FILE)]).state)
  assert.equal(later.state.open?.reviewer, WHO)
  const back = run([{ type: 'reshown', ...seen, reviewer: '' }], later.state)
  assert.ok(back.state.open && !plain(at(back.state.open, 90)).some(each => each.includes(LABELS.reviewer)))
})

test('what show and line answer is read back, made safe to draw', () => {
  const of = (reviewer?: unknown) => shownOf(answer({ proposal: PIECES_FILE, shown: 'd', check: 'on', reviewer }), PIECES_FILE.id)?.reviewer
  assert.deepEqual([of(WHO), of(null), of(), of(7)], [WHO, '', '', ''])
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
