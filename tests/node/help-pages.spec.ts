// The list of keys in a pane too short for it all: a page at a time, each with its way out, and none of it lost.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { LABELS } from '../../hooks/band/labels'
import { heightOf, paneScreen, plain } from '../../hooks/band/view'
import type { Open } from '../../types'
import { proposed, QUIET_FILE, run } from './fixtures'

const first = run([proposed(QUIET_FILE)]).state
const drawn = (o: Open, rows: number, width = 86) => paneScreen(o, width, rows, 'notes', '', false, true)
const said = (lines: readonly string[]) => lines.join(' ').replace(/\s+/g, ' ').trim()

test('h turns the pages of the list, then closes it, and each page fits with its way out', () => {
  for (const rows of [8, 12]) {
    let s = run([{ type: 'help' }], first).state
    const pages = drawn(s.open!, rows).pages!
    assert.ok(pages > 1, String(rows))
    const seen: string[] = []
    for (let page = 0; page < pages; page++) {
      const sc = drawn(s.open!, rows)
      assert.ok(heightOf({ ...sc, lines: sc.lines.slice(0, sc.head) }) <= rows, `${rows}: ${page}`)
      const next = page < pages - 1 ? LABELS.more : LABELS.keys.close
      assert.equal(plain(sc).at(-1), ` h: ${next} · esc: ${LABELS.keys.close}`)
      seen.push(...sc.help)
      s = run([{ type: 'help', pages }], s).state
    }
    assert.deepEqual([s.open!.help, seen], [false, [...LABELS.help]]) // every key once, whole
    assert.equal(said(plain(drawn(run([{ type: 'help' }], s).state.open!, rows))).includes(LABELS.help[0]!.slice(0, 12)), true) // from the first again
  }
})

test('in a pane of a few rows no page is taller than it, and the way out stands on each', () => {
  for (const [rows, width] of [[5, 98], [6, 98], [6, 60], [7, 60]] as const) {
    const sc = (at: number) => drawn({ ...run([{ type: 'help' }], first).state.open!, helpAt: at }, rows, width)
    const pages = sc(0).pages!
    const seen: string[] = []
    for (let page = 0; page < pages; page++) {
      const takes = heightOf({ ...sc(page), lines: sc(page).lines.slice(0, sc(page).head) })
      assert.ok(takes <= rows, `${rows} rows, ${width} wide: page ${page + 1} takes ${takes}`)
      assert.equal(plain(sc(page)).at(-1), ` h: ${page < pages - 1 ? LABELS.more : LABELS.keys.close} · esc: ${LABELS.keys.close}`)
      seen.push(...sc(page).help)
    }
    assert.equal(said(seen), said(LABELS.help)) // none of it lost where a key's lines are parted
  }
})

test('where the whole list fits, h closes it at once', () => {
  const s = run([{ type: 'help' }], first).state
  const sc = drawn(s.open!, 60)
  assert.deepEqual([sc.pages, sc.help.length], [undefined, LABELS.help.length])
  assert.equal(run([{ type: 'help', pages: 1 }], s).state.open!.help, false)
})
