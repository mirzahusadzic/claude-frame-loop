// The rows of Work, Found, Checks and Lenses are set out one way: under their heading, each with the cursor's mark in
// one column and its words after it, a line that goes on under them, and what stands beside a row at the right.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Group, Open } from '../../types'
import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import { plain, screen } from '../../hooks/band/view'
import { PIECES_FILE, opened, run } from './fixtures'

const LONG = 'A row in words enough that a pane of sixty columns has to set the rest of them on a line of its own.'
const lab = (id: string) => ({ id, layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed' })
const FILE = {
  ...PIECES_FILE,
  items: PIECES_FILE.items.map((item, i) => (i ? item : { ...item, words: LONG })),
  holds: PIECES_FILE.holds.map((hold, i) => (i ? hold : { ...hold, words: LONG })),
  found: [{ ...lab('F1'), words: LONG, rests: [] }, { ...lab('F2'), words: 'The store is one JSON file.', rests: [] }],
}
const LENSES = [{ name: 'scope', asks: LONG, on: true, by: 'opus · code sent to Anthropic' }, { name: 'security', asks: 'looks for exposed secrets', on: false }]
const REST = ['work', 'found', 'checks', 'lenses'] as const
const shown = (group: Group, width: number) => {
  const open: Open = { ...opened(FILE as unknown as typeof PIECES_FILE), lenses: LENSES as Open['lenses'] }
  return screen(run([{ type: 'group', to: group }], { open, waiting: [], told: [], ever: true, closing: '' }).state.open!, width, 'notes', '', false, true)
}
// The lines of each row of a tab, by the stop they belong to, OK left out.
const rowsIn = (group: Group, width: number) => {
  const sc = shown(group, width)
  const text = plain(sc)
  const by = new Map<string, string[]>()
  sc.lines.forEach((l, i) => { if (l.kind === 'row' && l.stop) by.set(l.stop, [...(by.get(l.stop) ?? []), text[i]!]) })
  return { rows: [...by.values()], cursor: [...by.keys()].indexOf(sc.cursor), sc, text }
}

test('each row begins in one column, the cursor’s mark before its words, in each of the four tabs', () => {
  for (const group of REST) {
    const { rows, cursor } = rowsIn(group, 82)
    assert.ok(rows.length > 1 && cursor >= 0, group)
    rows.forEach(([first], i) => assert.equal(first!.slice(0, 3), i === cursor ? ` ${LABELS.cursor} ` : '   ', `${group}: ${first}`))
  }
})

test('a row that goes on does so under its own words, never under the mark, in each of the four tabs', () => {
  for (const group of REST) {
    const long = rowsIn(group, 60).rows.filter(lines => lines.length > 1)
    assert.ok(long.length, group)
    for (const lines of long) for (const line of lines.slice(1)) assert.ok(line.startsWith('   '), `${group}: ${line}`)
    for (const line of long.flat()) assert.ok(cells(line) <= 60, `${group}: ${line}`)
  }
})

test('the first row stands right under its heading and none is ruled apart from the next, in each of the four tabs', () => {
  for (const group of REST) {
    const { sc, text } = rowsIn(group, 82)
    const at = sc.lines.findIndex(l => l.kind === 'heading')
    assert.equal(sc.lines[at + 1]!.kind, 'row', group)
    assert.ok(!/[─┼]/.test(text.join('\n')), group)
  }
})
