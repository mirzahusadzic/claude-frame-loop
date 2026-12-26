// The picker's other tabs and the settings pane in the look of the first tab: the bar of tabs, a heading for what the
// tab shown holds, blank lines between its parts, the row pressed marked from edge to edge, and every key that acts
// written «y: yes» on the last line, all in one colour.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import type { Group, Offer, Open } from '../../types'
import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import { across, pressed, settingsOf, settingsRows, settingsScreen } from '../../hooks/band/settings'
import { barRows, footLines, footPieces, groupsOf, plain, screen } from '../../hooks/band/view'
import { PIECES_FILE, opened, run } from './fixtures'

const lab = (id: string) => ({ id, layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed' })
const FOUND = { ...PIECES_FILE, found: [{ ...lab('F1'), words: 'The store is one JSON file.', rests: [] }] }
const LENSES = [{ name: 'scope', asks: 'reviews each change', on: true }, { name: 'security', asks: 'looks for exposed secrets', on: false }]
const plan = (): Open => ({ ...opened(FOUND as unknown as typeof PIECES_FILE), lenses: LENSES as Open['lenses'] })
const shown = (group: Group) =>
  screen(run([{ type: 'group', to: group }], { open: plan(), waiting: [], told: [], ever: true, closing: '' }).state.open!, 100, 'notes', '', false, true)

const HELD = { model: 'opus', effort: null }
const settings = (): Offer => settingsOf({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  reviewer: HELD, said: 'frame-loop: reviewer · opus', router: null, at: '{model} at {effort}', limited: 'limits', limits: [], often: [],
  same: { model: 'scope', who: 'same as Scope', costs: 'reviewed together with Scope, in one call', said: '', efforts: [] },
  choices: [{ model: 'opus', who: 'opus', costs: 'code sent to Anthropic', said: '', efforts: ['low'] }],
  lenses: ['scope', 'security'].map(name => ({ name, asks: `what ${name} asks`, reviewer: name === 'scope' ? HELD : 'scope', who: 'opus', said: `frame-loop: reviewer · ${name}` })),
  recipe: 'recipes', recipes: [{ name: 'plain', says: 'one reviewer for all', sets: [] }],
}) })!

test('each tab opens on a heading in bold, a blank line under the bar', () => {
  assert.deepEqual(groupsOf(plan()), ['decide', 'work', 'found', 'checks', 'lenses'])
  const heading = { work: LABELS.build, found: LABELS.groups.found, checks: LABELS.groups.checks, lenses: LABELS.groups.lenses } as const
  for (const [group, said] of Object.entries(heading) as [Group, string][]) {
    const { lines, head } = shown(group)
    assert.deepEqual([lines[head - 2]!.kind, lines[head - 1]!.kind], ['groups', 'gap'], group)
    const first = lines[head]!.segs.find(x => x.text.trim())!
    assert.deepEqual([first.text.trim(), first.tone], [said, 'bold'], group)
  }
})

test('no line is ruled under a heading, and only what asks for an answer stands beside one', () => {
  for (const group of ['work', 'found', 'checks', 'lenses'] as const) assert.doesNotMatch(plain(shown(group)).join('\n'), /[─┼]/)
  for (const group of ['found', 'checks', 'lenses'] as const) assert.doesNotMatch(plain(shown(group)).join('\n'), /│/)
})

test('the settings have the picker’s bar: the same text, the tab shown on its background and no mark before it', () => {
  const on = (s: Offer) => settingsScreen(s, 100).lines.find(l => l.tabs)!
  assert.equal(on(settings()).text, barRows(['1: Scope', '2: Security', '3: Recipes'], 99).join('\n'))
  assert.deepEqual(on(pressed(settings(), { of: 'security' })).tabs!.filter(t => t.lit).map(t => t.name), ['security'])
  assert.ok(!on(settings()).text.includes(LABELS.cursor))
  const band = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8') // one drawing of the bar for both
  assert.equal(band.split('backgroundColor={t.lit ? TAB').length, 2)
})

test('each tab of the settings opens on its name in bold, so that no colour alone tells it, a short pane too', () => {
  for (const [of, said] of [['scope', 'Scope'], ['security', 'Security'], ['recipes', 'Recipes']] as const) {
    const s = pressed(settings(), { of })
    for (const rows of [Infinity, settingsRows(s, 100) - 1, 9]) {
      const [bar, ...rest] = settingsScreen(s, 100, rows).lines.filter(l => l.text.trim())
      assert.ok(bar!.tabs)
      assert.deepEqual([rest[0]!.text, rest[0]!.tone], [said, 'bold'], `${of} in ${rows}`)
    }
  }
})

const BAND = readFileSync(new URL('../../hooks/band.tsx', import.meta.url), 'utf-8')
const KEYED = /^\S+(?: pgdn)?: [a-z ,]+$/ // a key, a colon and what it does

test('every key of a last line is written alike, one the host draws and one it does not, in the settings too', () => {
  for (const group of groupsOf(plan())) {
    const sc = shown(group)
    const keys = footPieces(sc).map(piece => piece.replace(/ · $/, ''))
    assert.ok(keys.length > 3)
    for (const key of keys) assert.ok(KEYED.test(key), `${group}: ${key}`)
    assert.equal(footLines(sc)[0], ` ${keys.join(' · ')}`) // what is measured is what is drawn
  }
  const last = settingsScreen(settings(), 100).lines.at(-1)!
  assert.equal(last.text, '1–3: tabs · tab: next · enter: change · esc: close')
  assert.equal(last.keys!.map(key => key.join(': ')).join(' · '), last.text)
})

test('the help list closes with its keys written so too', () => {
  const o = run([{ type: 'help' }], { open: plan(), waiting: [], told: [], ever: true, closing: '' }).state.open!
  assert.equal(footLines(screen(o, 100, 'notes', '', false, true)).at(-1), ' h: close · esc: close')
})

test('the band draws each key by one function, in the colour of the host’s own, and no key bold', () => {
  assert.ok(BAND.includes("const KEY = 'suggestion'"))
  assert.equal(BAND.split('color={KEY}').length, 2)
  assert.equal(BAND.split('{keyDrawn(Text, ').length + BAND.split(' keyDrawn(Text, ').length - 2, 3) // the picker's, its help list's and the settings'
  assert.doesNotMatch(BAND, /<Text bold>\{k/)
})

test('a row that can be pressed runs across the whole pane, so its mark does, each line of a long one too', () => {
  const long = { key: 'a', text: 'who reviews\nits second line', indent: 4, to: { list: 'a' } }
  assert.deepEqual(across(long, 30), ['    who reviews'.padEnd(30), '    its second line'.padEnd(30)])
  for (const tab of ['scope', 'security', 'recipes']) {
    for (const l of settingsScreen(pressed(settings(), { of: tab }), 60).lines.filter(x => x.to)) {
      for (const line of across(l, 60)) assert.equal(cells(line), 60, line)
    }
  }
  assert.ok(BAND.includes('across(l, width - 1)')) // the host keeps a column at the left of each
  assert.ok(BAND.includes('pieces(els, inset(b), k * 100 + i, sc.width - 1)')) // the picker's own rows, padded so in every tab
  assert.equal(BAND.split('backgroundColor={lit ? ROW').length, 2) // one drawing of a row for both
})
