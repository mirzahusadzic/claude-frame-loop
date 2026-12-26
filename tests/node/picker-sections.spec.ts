// The list of Decide, in parts that each stand under a heading of their own: why the plan is back, what is to answer, the
// risks they take and what leaves the plan; then OK, which says how many rows are left. And the blank lines between
// them, the first to go where the pane is short.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Open } from '../../types'
import { changeTold } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import { cells } from '../../hooks/band/cells'
import { fit, groupRows, heightOf, paneScreen, plain, screen } from '../../hooks/band/view'
import { PIECES_FILE, opened, run } from './fixtures'

const WHY = 'A step marker given from another folder still gets its answer, and the row now says so. The code stays as it is.'
const COUNTS = { before: [], counts: { new: [0, 0], revised: [3, 4], carried: [0, 0] } } as unknown as Open['revision']
const risky = (part: object, j: number) => (j === 1 ? { ...part, role: 'unknown', check: null, ask: 'Nothing here can settle this. OK?' } : part)
const RAW = {
  ...PIECES_FILE, reason: { words: WHY, about: 'x' },
  items: PIECES_FILE.items.map((it: any, n: number) => (n === 2 ? { ...it, ledger: { ...it.ledger, parts: it.ledger.parts.map(risky) } } : it)),
}
// A plan laid out again that asks of every kind: questions, a risk, a step to split, a plan past two, filters, a row left out.
const full = (more: Partial<Open> = {}): Open => ({
  ...opened(RAW as unknown as typeof PIECES_FILE), revision: COUNTS, leaves: ['Notes carry a time.'], beside: ['Task A.', 'Task B.'],
  filters: ['lfs · git-lfs clean'], ...more,
})
const at = (o: Open, ...events: Parameters<typeof run>[0]) => run(events, { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!
const drawn = (o: Open, width = 100) => screen(o, width, 'notes', '', false, true)
const text = (o: Open, width = 100) => plain(drawn(o, width))
const under = (o: Open, heading: string) => { // the lines between a heading and the blank line after its part
  const lines = text(o)
  const from = lines.findIndex(l => l === ` ${heading}` || l.startsWith(` ${heading}  `))
  assert.ok(from >= 0, `${heading}\n${lines.join('\n')}`)
  return lines.slice(from + 1, lines.indexOf('', from))
}

test('why it is back is a heading, what was revised at its right and the reason under it, in quieter words', () => {
  const o = full()
  const line = drawn(o).lines.find(l => l.segs[0]?.text === ` ${LABELS.again}`)!
  assert.deepEqual([line.segs[0]!.tone, line.segs.at(-1)], ['bold', { text: '3 tasks and 4 commands revised', tone: 'dim' }])
  assert.equal(cells(line.segs.map(x => x.text).join('')), 99)
  assert.equal(under(o, LABELS.again).map(l => l.trim()).join(' '), WHY)
  assert.ok(drawn(o).lines.filter(l => l.kind === 'reason').every(l => l.segs.every(x => x.tone === 'dim')))
  assert.ok(!text(opened(PIECES_FILE)).some(l => l.includes(LABELS.again))) // a first plan has none
  const take = { ...full({ revision: undefined }), proposal: { ...full().proposal, kind: 'take' as const } }
  assert.ok(text(take).includes(` ${LABELS.takenOn}`)) // nor a plan approved elsewhere
})

test('what a plan adds and keeps stands with what it revises, and under the heading where it has no room beside it', () => {
  const all = full({ revision: { before: [], counts: { new: [1, 0], revised: [3, 4], carried: [2, 1] } } })
  const said = '1 task added · 3 tasks and 4 commands revised · 2 tasks and 1 command kept'
  assert.ok(text(all).some(l => l.startsWith(` ${LABELS.again}  `) && l.endsWith(`  ${said}`)))
  const narrow = text(all, 60)
  const from = narrow.indexOf(` ${LABELS.again}`)
  assert.ok(from > 0 && narrow.slice(from + 1).join(' ').replace(/\s+/g, ' ').startsWith(` ${said} A step marker`), narrow.join('\n'))
})

test('a risk and a row that leaves stand under headings that say so, every other question under «To answer»', () => {
  const o = full()
  assert.deepEqual(under(o, LABELS.decideRisks).map(l => l.trim().replace(/\s+│.*/, '')), ['1b  add keeps every tag in order. OK?'])
  assert.deepEqual(under(o, LABELS.decideLeaves).map(l => l.trim().replace(/\s+│.*/, '')), ['Notes carry a time. OK?'])
  const asked = under(o, LABELS.decideAsks).join('\n')
  for (const said of ['Tags match exactly. OK?', '2 plans are open already.', 'Let them run?']) assert.ok(asked.includes(said), asked)
  const heads = drawn(o).lines.filter(l => l.kind === 'heading').map(l => l.segs[0]!.text.trim())
  assert.deepEqual(heads, [LABELS.again, LABELS.decideAsks, LABELS.decideRisks, LABELS.decideLeaves]) // each once, in this order
  assert.doesNotMatch(text(o).join('\n'), /Risk: |Left out: /)
  assert.deepEqual(groupRows(o).map(r => r.id), drawn(o).stops.filter(stop => stop !== 'ok')) // the cursor walks them as drawn
})

test('the session sees no heading, so its line of a change says what the row is', () => {
  const told = (stop: string) => changeTold(at(full(), { type: 'press', stop }))[0]!
  assert.ok(told('l0').includes('“Left out: Notes carry a time. OK?”'), told('l0'))
  assert.ok(told('c2p1').includes('1b  Risk: add keeps every tag in order. OK?”'), told('c2p1'))
  assert.ok(told('c2p0').includes('1a  Tags match exactly. OK?”'), told('c2p0'))
})

test('no row is dimmed for being away from the cursor', () => {
  for (const group of ['decide', 'work', 'checks'] as const) {
    const rows = drawn(at(full(), { type: 'group', to: group })).lines.filter(l => l.kind === 'row' || l.kind === 'note')
    assert.ok(rows.length > 1 && rows.every(l => l.segs.every(x => x.tone !== 'dim')), group)
  }
})

test('OK is dim and says how many are left, and bold once it builds or sends back a no', () => {
  const ok = (o: Open) => drawn(o).lines.find(l => l.kind === 'ok')!.segs.at(-1)!
  const o = opened(PIECES_FILE)
  assert.deepEqual(ok(o), { text: 'OK, build it · 3 left to answer', tone: 'dim' })
  assert.deepEqual(ok(at(o, { type: 'yes' }, { type: 'yes' })), { text: 'OK, build it · 1 left to answer', tone: 'dim' })
  assert.deepEqual(ok(at(o, { type: 'yes' }, { type: 'yes' }, { type: 'yes' })), { text: LABELS.ok, tone: 'bold' })
  assert.deepEqual(ok(at(o, { type: 'no' })), { text: LABELS.okDecline, tone: 'bold' })
  assert.equal(ok({ ...at(o, { type: 'yes' }, { type: 'yes' }, { type: 'yes' }), waits: true }).tone, 'dim')
})

test('a short pane loses the blank lines first, and only then windows the list', () => {
  const o = full()
  const whole = drawn(o)
  const blanks = whole.lines.filter(l => l.kind === 'gap').length
  assert.equal(blanks, 6) // about the tabs, and before each part but the first, and OK
  const pane = (rows: number) => paneScreen(o, 100, rows, 'notes', '', false, true)
  const gaps = (rows: number) => pane(rows).lines.filter(l => l.kind === 'gap').length
  const full_ = heightOf(whole)
  assert.deepEqual([gaps(full_), gaps(full_ - 1), gaps(full_ - blanks)], [blanks, 0, 0])
  for (const rows of [full_, full_ - 1, full_ - blanks]) { // every line of words still in view
    const lines = fit(pane(rows), rows, 0).lines.map(l => l.segs.map(x => x.text).join(''))
    for (const line of whole.lines.filter(l => l.kind !== 'gap')) assert.ok(lines.includes(line.segs.map(x => x.text).join('')))
  }
  const short = fit(pane(full_ - blanks - 2), full_ - blanks - 2, 0).lines // one less takes the blank line above the keys
  assert.equal(short.filter(l => l.kind === 'more').length, 1)
})
