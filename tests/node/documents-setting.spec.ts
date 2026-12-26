// Whether each new plan starts with the documents ticked, in the settings pane: its line on the first tab, what picking
// it does before Save, what Save writes, and how it stands while that waits. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { forms, LABELS } from '../../hooks/band/labels'
import { listed, nowOf, picked, renewed, savedOf, saves, settingsOf, settingsRows, settingsScreen, verbFor, waited } from '../../hooks/band/settings'
import { keyOf } from '../../hooks/band/waits'
import type { Answer, Offer, Place } from '../../types'
import { on, texts } from './pane'

const NOTES: Place = { folder: '/machine/notes-1', root: '/work/notes', name: 'notes' }
const DOES = 'Lets the lenses read changed documents as well'
const own = (model: string) => ({ model, efforts: ['low', 'medium'], who: model, costs: 'code sent to made-up', said: model, priced: false })
const asked = (documents: unknown): Ran => ({ exitCode: 0, stderr: '', stdout: JSON.stringify({
  reviewer: { model: 'opus', effort: 'medium' }, router: null, at: '{model} at {effort}', thinks: 'effort', often: {}, limits: [], limited: 'limits',
  choices: [own('opus'), own('sonnet')], same: own('scope'),
  lenses: [
    { name: 'scope', asks: 'reviews the plan', reviewer: { model: 'opus', effort: 'medium' }, who: 'opus at medium', said: 'frame-loop: reviewer · opus at medium' },
    { name: 'security', asks: 'reviews for harm', reviewer: 'scope', who: 'same as Scope', said: 'frame-loop: reviewer security · same as Scope' },
  ],
  recipe: 'recipes', recipes: [{ name: 'two', said: 'Two · a second look', needs: '', sets: [{ name: 'security', model: 'sonnet', effort: 'low' }] }],
  documents }) })
const kept = (ticked: boolean) => ({ name: 'documents', asks: DOES, on: ticked, said: { on: 'on in new plans', off: 'off in new plans' } })
const opened = (ticked = false, all: Record<string, Answer> = {}): Offer => waited(settingsOf(asked(kept(ticked)), NOTES)!, all)
const drawn = (s: Offer, width = 70, rows = 40): string[] => settingsScreen(s, width, rows).lines.map(l => l.text)
const has = (s: Offer, line: RegExp | string) => drawn(s).some(l => (typeof line === 'string' ? l === line : line.test(l)))

test('the first tab says how new plans start, with what the tick does under it, and no other tab does', () => {
  const s = opened()
  const at = drawn(s).findIndex(l => /^Documents +off in new plans ▾$/.test(l))
  assert.ok(at > 0, drawn(s).join('\n'))
  assert.deepEqual([drawn(s)[at - 1], drawn(s)[at + 1]], [' ', DOES]) // set apart from who reviews
  assert.ok(has(opened(true), /^Documents +on in new plans ▾$/))
  for (const tab of ['security', 'recipes']) assert.ok(!has(picked(s, { of: tab }), /^Documents/), tab)
})

test('a pick is on screen alone until Save, which writes it by its own words', () => {
  const s = listed(opened(), 'papers')
  assert.deepEqual([texts(s, 'papers'), on(s, 'papers')], [['off in new plans', 'on in new plans'], 'off'])
  const now = picked(s, { papers: 'on' })
  assert.deepEqual([now.list, now.row], ['', 'papers']) // the list closes, and the keys go back to its row
  assert.ok(has(now, /^Documents +on in new plans ▾$/))
  assert.ok(has(now, forms(LABELS.save)[0].replace('{n}', '1')), drawn(now).join('\n'))
  assert.deepEqual(saves(now), [{ of: 'documents', to: 'on' }])
  assert.equal(verbFor('documents'), 'reviewer documents')
  assert.deepEqual(saves(picked(now, { papers: 'off' })), []) // back as it was, there is nothing to save
  assert.deepEqual(saves(savedOf(now, 'documents', 'on')), [])
  assert.equal(picked(s, { papers: 'maybe' }).papers, s.papers)
})

test('saved with a reviewer both are written, and a recipe leaves it as it is', () => {
  const both = picked(picked(opened(), { papers: 'on' }), { model: 'sonnet' })
  assert.deepEqual(saves(both), [{ of: '', to: 'sonnet medium' }, { of: 'documents', to: 'on' }])
  assert.equal(picked(picked(picked(opened(true), { of: 'recipes' }), { recipe: 'two' }), { of: 'scope' }).papers!.on, 'on')
})

test('while it waits to be written it stands as picked, with what it waits for, and nothing to save', () => {
  const waits = 'frame-loop: documents on in new plans · waits for a Bash call to end'
  const mine = { to: 'on', at: 1, root: NOTES.root, folder: NOTES.folder, waits }
  const s = opened(false, { [keyOf('reviewer documents', mine)]: mine })
  assert.ok(has(s, /^Documents +on in new plans ▾$/))
  assert.ok(has(s, 'Waits for a Bash call to end'))
  assert.deepEqual(saves(s), [])
  assert.equal(nowOf(s).split('\n')[1], 'documents on in new plans · waits for a Bash call to end')
  const written = waited(renewed(s, settingsOf(asked(kept(true)), NOTES)!), {})
  assert.deepEqual([written.papers!.on, has(written, 'Waits for a Bash call to end')], ['on', false])
  const other = renewed(picked(opened(), { papers: 'on' }), settingsOf(asked(kept(false)), NOTES)!)
  assert.deepEqual(saves(other), [{ of: 'documents', to: 'on' }]) // picked and not saved, it stays as another is written
})

test('a pane too short leaves out what the tick does, and never the line nor the keys', () => {
  const lines = settingsScreen(opened(), 70, 7).lines
  assert.equal(lines.at(-1)!.key, 'keys')
  assert.deepEqual(lines.filter(l => l.key.startsWith('papers')).map(l => l.key), ['papers'])
  assert.ok(settingsRows(opened(), 70) >= drawn(opened()).length)
})

test('an answer with no word of the documents draws no such line', () => {
  for (const none of [undefined, null, {}, { name: 'documents' }]) {
    const s = settingsOf(asked(none), NOTES)!
    assert.equal(s.papers, undefined)
    assert.ok(!has(s, /^Documents/))
    assert.equal(picked(s, { papers: 'on' }).papers, undefined)
  }
})
