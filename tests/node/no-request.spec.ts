// A plan with no request of the person's: no row of it counts as their words, so the picker asks each task.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { rowsOf } from '../../hooks/band/view'
import { LABELS } from '../../hooks/band/labels'
import { opened } from './fixtures'

const TASK = 'Notes are listed in the order they came.'
const plan = (asked: string) => opened({
  id: 'p1', kind: 'piece', place: '', title: 'Notes', holds: [], reason: null, found: [],
  items: [{ words: TASK, of: TASK, owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: { id: 'T1', rests: [] } }],
  ledger: { asked, laid: '', items: [{ id: 'T1', words: TASK, rests: [], check: null }], order: [] },
} as unknown as Parameters<typeof opened>[0])

test('a plan with no request asks its task; one that answers a request does not, whoever words the task', () => {
  const [bare, quoted] = [plan(''), plan(`Please: ${TASK}`)].map(o => rowsOf(o).find(row => row.id === 'c0')!)
  assert.deepEqual([bare!.status, bare!.text.endsWith(LABELS.isOk)], ['Review', true])
  assert.deepEqual([quoted!.status, quoted!.text.endsWith(LABELS.isOk)], ['', false])
})
