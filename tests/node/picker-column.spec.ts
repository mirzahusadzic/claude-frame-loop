// What stays as it was in the picker: each row's answer in a column of its own at the right, and the keys alone on the
// last line.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Open } from '../../types'
import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import { footerText, plain, screen } from '../../hooks/band/view'
import { PIECES_FILE, opened, run } from './fixtures'

const at = (o: Open, ...events: Parameters<typeof run>[0]) => run(events, { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!
const drawn = (o: Open, width = 100) => screen(o, width, 'notes', '', false, true)

test('each row’s answer stands after one rule at the right edge: Review, Yes or No, Review alone in a colour', () => {
  const o = at(opened(PIECES_FILE), { type: 'yes' }, { type: 'no' })
  const rows = drawn(o).lines.filter(l => l.kind === 'row')
  assert.deepEqual(rows.map(l => l.segs.at(-1)), [{ text: LABELS.yes }, { text: LABELS.no }, { text: LABELS.review, tone: 'accent' }])
  for (const line of rows) {
    const text = line.segs.map(x => x.text).join('')
    assert.deepEqual([cells(text.slice(0, text.indexOf('│'))), text.split('│').length], [91, 2])
  }
})

test('the column ends where the header does, a cell before the edge, in every width', () => {
  for (const width of [60, 78, 81, 100]) {
    const lines = drawn({ ...opened(PIECES_FILE), lenses: [{ name: 'scope', asks: 'a', on: true }] }, width).lines
    const end = (l: { segs: { text: string }[] }) => cells(l.segs.map(x => x.text).join(''))
    assert.equal(end(lines.find(l => l.kind === 'head' && l.segs.some(x => x.text.includes('Scope')))!), width - 1)
    assert.equal(end(lines.find(l => l.kind === 'row' && l.segs.at(-1)!.text === LABELS.review)!), width - 1)
  }
})

test('Work keeps its column too, and a row that asks nothing says nothing there', () => {
  const lines = plain(drawn(at(opened(PIECES_FILE), { type: 'group', to: 'work' })))
  assert.ok(lines.some(l => l.endsWith(`│ ${LABELS.check}`)))
  assert.ok(lines.some(l => l.endsWith('│')) && lines.some(l => l.endsWith(`│ ${LABELS.review}`)))
})

test('in Work the words of ten tasks and more stand in one column, and each piece’s in one under them', () => {
  const said = (n: number) => `Notes keep their field number ${n} through every change that is made to them later on.`
  const all = Array.from({ length: 11 }, (_, i) => i + 1)
  const [task, , piece_] = PIECES_FILE.items
  const file = { ...PIECES_FILE, holds: [], items: [
    ...all.map(n => ({ ...task!, words: said(n), ledger: { ...task!.ledger, id: `T${n}` } })),
    ...all.map(n => ({ ...piece_!, words: `Field ${n} is kept`, ledger: { step: n, rests: [{ kind: 'item', id: `T${n}` }], parts: [] } })),
  ] }
  const lines = plain(drawn(at(opened(file), { type: 'group', to: 'work' }), 72)).map(l => l.slice(1))
  const starts = (of: RegExp) => new Set(lines.filter(l => of.test(l)).map(l => l.search(of)))
  assert.deepEqual([starts(/Notes keep/), starts(/Field \d+ is kept/)].map(at => at.size), [1, 1])
  const [first, piece] = [[...starts(/Notes keep/)][0]!, [...starts(/Field \d+ is kept/)][0]!]
  assert.equal(piece - first, 2) // as far under its task's words as with nine tasks and fewer
  const wrapped = lines.filter(l => /^ +(?:made|change|that|to|later)\b/.test(l)).map(l => l.search(/\S/))
  assert.deepEqual([...new Set(wrapped)], [first]) // a row's later lines under its first word
})

test('the last line holds the keys that act and nothing else', () => {
  const foot = drawn(opened(PIECES_FILE)).foot
  assert.equal(foot.lead, '')
  assert.equal(footerText(foot), 'y: yes · n: no · enter: change · 1–3: tabs · h: help · esc: close')
  assert.deepEqual(plain(drawn(opened(PIECES_FILE))).slice(-2), ['', ` ${footerText(foot)}`]) // a blank line above it
})
