// The lists of the settings pane, each the pane's own: opened under its row, closed by a pick or by esc, the limits in
// one, and one too long for the pane a page at a time. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import type { Ran } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { listed, picked, pressed, saves, settingsOf, settingsRows, settingsScreen } from '../../hooks/band/settings'
import type { Line } from '../../hooks/band/settings'
import type { Offer } from '../../types'
import { begun, on, rowAt, rowsShown, values } from './pane'

const OWN = 'code sent to Anthropic · on your Claude sign-in'
const MADE = 'code sent to made-up · billed to your router’s account'
const OTHER = 'code to another · billed to your router’s account'
const choice = (model: string | null, costs: string, efforts = ['low', 'medium']) => {
  const who = model ?? 'this session’s own model'
  return { model, who, costs, said: `${who} · ${costs}`, efforts, priced: true }
}
const MANY = Array.from({ length: 12 }, (_, n) => choice(`made-up/model-${n + 1}`, n % 2 ? OTHER : MADE))
const CHOICES = [choice('opus', OWN), choice('sonnet', OWN), choice(null, OWN, []), ...MANY]
const lens = (name: string, reviewer: unknown, who: string) => ({ name, reviewer, who, said: `frame-loop: reviewer · ${who}` })
const amounts = (...of: string[]) => of.map(value => ({ value, said: `${value} at most`, whole: `at most ${value}` }))
const LIMITS = [
  { name: 'reads', asked: 'input tokens per call', none: 'no limit', offers: amounts('16', '32') },
  { name: 'writes', asked: 'output tokens per call', none: 'no limit', offers: amounts('8') },
  { name: 'usd', asked: 'cost per plan', none: 'no limit', offers: amounts('5') },
]
const answer: Ran = { exitCode: 0, stderr: '', stdout: JSON.stringify({
  said: 'frame-loop: reviewer · opus at medium', router: null, at: '{model} at {effort}', choices: CHOICES, limits: LIMITS, limited: 'limits',
  thinks: 'effort', often: { asked: 'frequency', every: 'every revision', once: 'once per step' },
  same: { model: 'scope', who: 'same as Scope', costs: 'reviewed together with Scope, in one call', said: 'same as Scope · reviewed together with Scope, in one call', efforts: [] },
  lenses: [
    lens('scope', { model: 'opus', effort: 'medium' }, 'opus at medium'), lens('security', 'scope', 'same as Scope'),
    lens('failures', { model: 'made-up/model-1', effort: null }, 'made-up/model-1'),
  ] }) }
const opened = () => settingsOf(answer)!
const failures = () => picked(opened(), { of: 'failures' })
const list = (s: Offer, width = 100, rows = 60) => {
  const { lines } = settingsScreen(s, width, rows)
  return lines.slice(lines.findIndex(l => l.key === s.list) + 1, -1).filter(l => l.text.trim())
}
const height = (lines: Line[], width: number) =>
  lines.reduce((n, l) => n + rowsShown(l, width).length, 0)
const drawn = (s: Offer) => list(s).flatMap(l => rowsShown(l, 100))

test('each list opens under its own row, with the rows after it out of the way', () => {
  const s = failures()
  for (const [at, row] of ['model', 'effort', 'often', 'limits'].entries()) {
    const { lines } = settingsScreen(pressed(s, { list: row }), 100, 60)
    const rows = lines.map(l => l.key).filter(key => ['model', 'effort', 'often', 'limits'].includes(key))
    assert.deepEqual(rows, ['model', 'effort', 'often', 'limits'].slice(0, at + 1))
    assert.ok(lines.find(l => l.key === row)?.text.endsWith(LABELS.folds))
    assert.ok(lines.findIndex(l => l.key.startsWith(`${row === 'limits' ? 'limit' : row}-`)) > lines.findIndex(l => l.key === row))
    assert.equal(lines.at(-1)?.key, 'keys') // the way out is in view
    assert.ok(!lines.some(l => l.key === 'save'))
  }
})

test('a list says what is picked in words and by a mark, and its row says it closed', () => {
  const s = failures()
  assert.equal(settingsScreen(s, 100, 60).lines.find(l => l.key === 'model')?.text, `Reviewer    made-up/model-1 ${LABELS.unfolds}`)
  assert.deepEqual(drawn(pressed(s, { list: 'effort' })), [`      ${LABELS.cursor} model default`, '        low', '        medium'])
  assert.deepEqual(drawn(pressed(s, { list: 'often' })), [`      ${LABELS.cursor} every revision`, '        once per step'])
})

test('a pick closes its list and is on screen alone, and so does the row pressed again, with nothing picked', () => {
  const s = pressed(opened(), { list: 'model' })
  const then = pressed(s, { model: 'made-up/model-12' })
  assert.deepEqual([then.list, on(then, 'model')], ['', 'made-up/model-12'])
  assert.deepEqual(saves(then), [{ of: '', to: 'made-up/model-12 medium' }])
  assert.equal(pressed(s, { of: 'security' }).list, '')
  const back = pressed(s, { list: 'model' })
  assert.deepEqual(settingsScreen(back, 100, 60), settingsScreen(opened(), 100, 60))
  assert.deepEqual(settingsScreen(listed(s, ''), 100, 60), settingsScreen(opened(), 100, 60)) // as esc does
})

test('the keys go to what is picked in the list that opens, and back to its row as it closes', () => {
  const s = pressed(failures(), { list: 'effort' })
  assert.equal(settingsScreen(s, 100, 60).first, 'effort--')
  assert.equal(settingsScreen(pressed(s, { effort: 'low' }), 100, 60).first, 'effort')
  assert.equal(settingsScreen(pressed(pressed(s, { list: 'effort' }), { of: 'scope' }), 100, 60).first, 'model') // another lens begins at its reviewer
})

test('the list of models has a row for each, none left out, under who gets the code and who is billed', () => {
  const lines = list(pressed(opened(), { list: 'model' }))
  assert.deepEqual(lines.filter(l => !l.to).map(l => [l.text, l.tone]), [OWN, MADE, OTHER].map(head => [begun(head), 'dim']))
  assert.deepEqual(lines.filter(l => l.to).map(l => l.text.trim().replace(`${LABELS.cursor} `, '')).sort(), CHOICES.map(c => c.who).sort())
  assert.deepEqual(rowAt(opened(), 'model')?.groups.map(g => g.rows.length), [3, 6, 6])
})

test('a lens may go with the rows, which heads its list', () => {
  const [head, first] = drawn(pressed(picked(opened(), { of: 'security' }), { list: 'model' }))
  assert.deepEqual([head, first], ['      Reviewed together with Scope, in one call', `      ${LABELS.cursor} same as Scope`])
})

test('the limits are one row, whose list has each limit under what it is of, and closes at a pick as every list does', () => {
  let s = pressed(failures(), { list: 'limits' })
  assert.equal(rowAt(s, 'limits')?.value, 'no limit')
  assert.deepEqual(list(s).filter(l => !l.to).map(l => l.text), ['Input tokens per call', 'Output tokens per call', 'Cost per plan'])
  s = pressed(s, { limit: 'reads', to: '16' })
  assert.deepEqual([s.list, settingsScreen(s, 100, 60).first], ['', 'limits']) // the keys on its row, for the next
  s = pressed(pressed(pressed(s, { list: 'limits' }), { limit: 'usd', to: '5' }), { list: 'limits' })
  assert.deepEqual(list(s).filter(l => l.text.includes(LABELS.cursor)).map(l => l.key), ['limit-reads-16', 'limit-writes--', 'limit-usd-5'])
  assert.deepEqual(saves(s), [{ of: 'failures', to: 'made-up/model-1 reads 16 usd 5' }])
  const closed = pressed(s, { list: 'limits' })
  assert.equal(settingsScreen(closed, 100, 60).lines.find(l => l.key === 'limits')?.text, `Limits      at most 16 · at most 5 ${LABELS.unfolds}`)
})

test('a list too long for the pane shows a page at a time, never one row more than the pane has', () => {
  for (const [width, rows] of [[100, 9], [100, 14], [60, 9], [44, 12]] as const) {
    let s = pressed(opened(), { list: 'model' })
    const seen: string[] = []
    for (let k = 0; k < 40; k++) {
      const { lines } = settingsScreen(s, width, rows)
      assert.ok(height(lines, width) <= rows, `${width}x${rows}: ${height(lines, width)}`)
      assert.equal(lines.at(-1)?.key, 'keys')
      const page = lines.filter(l => l.key.startsWith('model-')).map(l => l.key)
      assert.ok(page.length > 0)
      const more = lines.find(l => l.key === 'more')!
      const [above, below] = [seen.length, CHOICES.length - seen.length - page.length]
      assert.equal(more.text.trim(), [above && `${LABELS.above} ${above} more`, below && `${LABELS.below} ${below} more`].filter(Boolean).join(' · '))
      seen.push(...page)
      if (!below) break
      s = pressed(s, more.to!)
    }
    assert.deepEqual([...seen].sort(), values(opened(), 'model').map(v => `model-${v}`).sort()) // each once, none left out
  }
})

test('it opens at the page of what is picked, goes on from the last to the first, and says so', () => {
  const s = pressed(picked(opened(), { model: 'made-up/model-12' }), { list: 'model' })
  const at = settingsScreen(s, 100, 9)
  assert.ok(at.lines.some(l => l.key === 'model-made-up/model-12' && l.text.includes(LABELS.cursor)))
  assert.equal(at.first, 'model-made-up/model-12')
  const more = at.lines.find(l => l.key === 'more')!
  assert.ok(more.text.includes(LABELS.above) && !more.text.includes(LABELS.below))
  const first = settingsScreen(pressed(s, more.to!), 100, 9)
  assert.ok(first.lines.some(l => l.key === 'model-opus'))
  assert.equal(first.first, 'model-opus') // the keys go on to the page shown
  assert.deepEqual(first.lines.filter(l => l.key.startsWith('head-')).length > 0, true)
})

test('a short pane keeps the row of the open list and gives the list the rest; a tall one keeps all above it', () => {
  const s = pressed(failures(), { list: 'limits' })
  const short = settingsScreen(s, 100, 10).lines.map(l => l.key)
  assert.deepEqual(short.slice(0, 3), ['tabs', 'name', 'limits']) // and the tabs, whose digits act in every state, and whose list it is
  assert.ok(settingsScreen(s, 100, 60).lines.some(l => l.key === 'model'))
})

test('the rows asked of the host hold the longest list whole', () => {
  for (const width of [100, 40, 24]) {
    const rows = settingsRows(opened(), width)
    const { lines } = settingsScreen(pressed(opened(), { list: 'model' }), width, rows)
    assert.ok(!lines.some(l => l.key === 'more'), `${width}`)
    assert.ok(height(lines, width) <= rows)
  }
})
