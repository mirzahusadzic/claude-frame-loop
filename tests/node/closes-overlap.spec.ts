// Two closes that share a row: which of them stays, and which answers go from one to the other. No host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { held } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { rowsOf } from '../../hooks/band/view'
import type { Picker } from '../../types'
import { PIECES_FILE, proposed, run } from './fixtures'

// A close as the tool builds it: a row for each it names, each asked the same question, under one reason.
const [A, B, C] = ['Notes are kept in a file.', 'Notes can be searched.', 'Notes can be exported.'] as [string, string, string]
const close = (id: string, about: string[], words = 'It is done.') => ({
  id, kind: 'close', place: '', title: 'close', holds: [], found: [], reason: { words, about, kept: true },
  items: about.map(row => ({ words: row, owner: 'parts', of: 'They asked.', narrows: null, predicts: 'fulfilled', step: null, ask: 'Keep this row as it stands, closed by you?', ledger: { rests: [], parts: [] } })),
})
const PLAN = { ...PIECES_FILE, id: 'plan' }
const LINE: Event = { type: 'changed', text: 'not the search, the export instead' }
const ids = (s: Picker) => held(s).join(' ')
const replaced = (effects: ReturnType<typeof run>['effects']) => effects.flatMap(e => (e.kind === 'replaced' ? [`${e.id} by ${e.by}`] : []))
const again = (was: string, now: ReturnType<typeof close>): Event => ({ ...proposed(now), was } as Event) // built again of the rows still open
const written = (id: string): Event => ({ type: 'written', id, said: 'Closed.', closing: '' })
// Each row that asks or was answered, by its words, with how it stands.
const stands = (s: Picker) => Object.fromEntries(rowsOf(s.open!).map(r => [r.own ?? r.text.replace(/^\s*\d+\s+/, ''), r.status]))
const say = (type: 'yes' | 'no', at: number) => (s: Picker): Picker => run([{ type: 'go', stop: rowsOf(s.open!)[at]!.id }, { type }], s).state

test('two closes that share a row both stay, open or waiting, and the second opens about what the first left', () => {
  const both = run([proposed(close('one', [A, B])), proposed(close('two', [A, C]))])
  assert.deepEqual([ids(both.state), replaced(both.effects)], ['one two', []])
  const behind = run([proposed(PLAN), proposed(close('one', [A, B])), proposed(close('two', [A, C]))])
  assert.deepEqual([ids(behind.state), replaced(behind.effects)], ['plan one two', []])
  const next = run([written('one')], both.state)
  assert.deepEqual(next.effects.filter(fx => fx.kind === 'load'), [{ kind: 'load', id: 'two' }])
  const left = run([again('two', close('three', [C]))], next.state).state
  assert.deepEqual([ids(left), stands(left)], ['three', { [C]: 'Review' }])
})

test('a newer close that names every row of an older one takes its place, open or waiting', () => {
  for (const [first, then, holds] of [[[A], [A, B], 'two'], [[A, B], [B, A], 'two'], [[A, B], [A], 'one two'], [[A], [B], 'one two']] as const) {
    assert.equal(ids(run([proposed(close('one', [...first])), proposed(close('two', [...then]))]).state), holds, `${first} · ${then}`)
    assert.equal(ids(run([proposed(PLAN), proposed(close('one', [...first])), proposed(close('two', [...then]))]).state), `plan ${holds}`, `${first} · ${then}`)
  }
})

test('as the answer to their change, one row in common is enough', () => {
  const open = run([proposed(close('one', [A, B])), LINE, proposed(close('two', [A, C]))])
  assert.deepEqual([ids(open.state), replaced(open.effects)], ['two', ['one by two']])
})

test('a yes goes over to a newer close under the very same reason alone, and a no all the same', () => {
  const from = say('no', 1)(say('yes', 0)(run([proposed(close('one', [A, B]))]).state))
  assert.deepEqual(stands(from), { [A]: 'Yes', [B]: 'No' })
  const after = (reason: string) => stands(run([proposed(close('two', [A, B, C], reason))], from).state)
  assert.deepEqual(after('It is done.'), { [A]: 'Yes', [B]: 'No', [C]: 'Review' })
  assert.deepEqual(after('Nobody needs it.'), { [A]: 'Review', [B]: 'No', [C]: 'Review' })
  const changed = run([LINE, proposed(close('two', [A, C], 'Nobody needs it.'))], from).state // in answer to their change too
  assert.deepEqual([ids(changed), stands(changed)], ['two', { [A]: 'Review', [C]: 'Review' }])
})

test('a plan brought back keeps each yes whatever its reason says now, as only a close asks under its reason', () => {
  const back = (id: string, words: string) => ({ ...PIECES_FILE, id, plan: 'a'.repeat(16), reason: { words, about: 'add stores the tags given.' } })
  const from = run([{ type: 'yes' }], run([proposed(back('one', 'The order changed.'))]).state).state
  const after = run([proposed(back('two', 'The tests failed.'))], from).state
  assert.deepEqual([ids(after), after.open!.answered], ['two', from.open!.answered])
  assert.equal(after.open!.answered.length, 1)
})

test('a close built again about fewer rows takes the place of the very one it was built from, its yes kept', () => {
  const yes = say('yes', 1)(run([proposed(close('one', [A, B]))]).state)
  const open = run([again('one', close('two', [B]))], yes)
  assert.deepEqual([ids(open.state), replaced(open.effects), stands(open.state)], ['two', ['one by two'], { [B]: 'Yes' }])
  const waits = run([proposed(PLAN), proposed(close('one', [A, B])), proposed(close('else', [C])), again('one', close('two', [B]))])
  assert.deepEqual([ids(waits.state), replaced(waits.effects)], ['plan two else', ['one by two']])
})
