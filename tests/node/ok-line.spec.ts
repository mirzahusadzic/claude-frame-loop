// What the picker's last line says OK does: with a row marked no it sends the person's change and builds nothing, and
// the line says so at every row and in every tab, as the row of OK does. Said as «build», it promised a plan that the
// very same key sent back.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { LABELS } from '../../hooks/band/labels'
import { step } from '../../hooks/band/picker'
import { footPieces, paneScreen, plain } from '../../hooks/band/view'
import type { Open } from '../../types'
import { opened, run } from './fixtures'

const labels = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })
const task = (words: string, id: string) => ({ words, owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: labels(id) })
const PLAN = {
  id: 'p7', kind: 'piece', place: '', title: 'shop', found: [], ledger: { items: [] }, holds: [],
  items: [
    task('Notes are listed in the order they came.', 'UP1'),
    task('The page says how many notes there are.', 'UP2'),
    { words: 'The list keeps notes in order.', owner: 'work', narrows: null, step: { maker: 'ledger', lines: [] }, predicts: 'fulfilled',
      ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [] } },
  ],
}
const LENSES = [
  { name: 'scope', asks: 'reviews the plan', by: 'Opus', on: true, more: [], who: 'a' },
  { name: 'security', asks: 'reviews for harm', by: 'Opus', on: false, more: ['what it takes'], who: 'a' },
]
const plan = (over: Partial<Open> = {}): Open => ({ ...opened(PLAN), lenses: LENSES, ...over }) as Open
const at = (o: Open, ...events: Parameters<typeof step>[1][]) =>
  run(events, { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!
const screen = (o: Open, width = 81) => paneScreen(o, width, 30, 'shop', '', false, true)
const last = (o: Open, width = 81) => footPieces(screen(o, width)).join('')
const [NO, YES] = [{ type: 'no' }, { type: 'yes' }] as const
const marked = () => at(plan(), { type: 'group', to: 'work' }, NO)
const SENDS = 'o: send your change'

test('with nothing marked no, OK builds, and the last line says so', () => {
  const o = at(plan(), { type: 'go', stop: 'ok' })
  assert.ok(last(o).startsWith('o: build · enter: build · '))
  assert.ok(plain(screen(o)).some(l => l.includes(LABELS.ok)))
})

test('with a row marked no, the last line says at every row and in every tab that OK sends the change', () => {
  const o = marked()
  for (const to of ['decide', 'work', 'lenses'] as const) {
    const there = at(o, { type: 'group', to })
    for (const stop of [...screen(there).stops]) {
      const said = last(at(there, { type: 'focus', stop }))
      assert.ok(said.includes(SENDS), `${to} ${stop}: ${said}`)
      assert.ok(!said.includes(LABELS.keys.build), `${to} ${stop}: ${said}`)
    }
  }
})

test('on the row of OK enter says the same as o, and both as the row does', () => {
  const o = at(marked(), { type: 'go', stop: 'ok' })
  assert.ok(last(o).startsWith('o: send your change · enter: send your change · '))
  assert.ok(plain(screen(o)).some(l => l.includes(LABELS.okDecline)))
  const [sent] = step({ open: o, waiting: [], told: [], ever: true, closing: '' }, { type: 'approve' }).effects
  assert.equal(sent!.kind, 'decline') // as the line says: a change, never a plan
})

test('a no taken back brings «build» back', () => {
  const back = at(marked(), { type: 'go', stop: '0' }, YES)
  assert.ok(last(at(back, { type: 'go', stop: 'ok' })).startsWith('o: build · enter: build'))
})

test('with rows still to answer, a row marked no is enough to send, and the line says so', () => {
  const asks = plan({ leaves: ['Notes keep their date.'], group: 'decide', cursor: 'l0' })
  assert.ok(!/\bo: /.test(last(asks))) // nothing to build yet
  assert.ok(last(at(asks, { type: 'group', to: 'work' }, NO)).includes(SENDS))
})

test('a no to Git filters is an answer, so OK still builds', () => {
  const o = at(plan({ filters: ['filter.lfs.clean git-lfs clean'], group: 'decide', cursor: 'g0' }), NO)
  assert.equal(o.cursor, 'ok')
  assert.ok(last(o).startsWith('o: build · enter: build'))
})

test('while a call is out OK does neither, and the line offers neither', () => {
  const o = { ...at(marked(), { type: 'go', stop: 'ok' }), waits: true } as Open
  assert.ok(!last(o).includes(LABELS.keys.send) && !last(o).includes(LABELS.keys.build))
})

test('the line stays one row of 81 columns with the words of a change', () => {
  const o = marked()
  for (const stop of screen(o).stops) assert.ok(last(at(o, { type: 'focus', stop })).length <= 80, stop)
})
