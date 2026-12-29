// A change to a plan that waits goes to the session with the plan's request and the sieve beside it, from the picker and
// after esc alike, in the one message, so it is sorted as the request was before the plan.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { LABELS } from '../../hooks/band/labels'
import { changeTold, pickerTold } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { PIECES_FILE, proposed, run } from './fixtures'

const SIEVE = 'add tags to notes\n\nLay it out on these.'
const shown = { ...proposed(PIECES_FILE), sieve: SIEVE } as Event
const open = run([shown]).state
const told = (events: Event[], from = open) => pickerTold(run(events, from).state, true)

test('a change carries the request and the sieve, to the whole plan and to a row', () => {
  assert.deepEqual(changeTold(open.open!, true), [`${LABELS.change} ${PIECES_FILE.id}`, LABELS.changeTold, SIEVE])
  const row = run([{ type: 'press' }], open).state
  assert.deepEqual(changeTold(row.open!).slice(1), [LABELS.changeTold, SIEVE])
})

test('closed by esc, a message carries them too, as it may be the change', () => {
  assert.equal(told([{ type: 'aside' }]).at(-1), SIEVE)
  assert.ok(!pickerTold(run([{ type: 'aside' }], open).state).includes(SIEVE)) // a message nobody typed is no change
  assert.ok(!told([]).includes(SIEVE)) // open: the change itself carries them
  assert.ok(!told([{ type: 'changed', text: 'by name' }]).includes(SIEVE)) // and once is enough
})

test('closed by esc while its OK is written, it carries none, as it may be approved by then', () => {
  const writing = { ...open, open: { ...open.open!, aside: true, writing: true } }
  assert.deepEqual(pickerTold(writing, true).slice(-1), [LABELS.unknownTold])
})

test('a plan shown anew is sorted by what it answers now, and a proposal no sieve sorted carries none', () => {
  const later = run([{ ...shown, type: 'reshown', shown: 'shown-later', sieve: 'later' } as Event], open).state
  assert.deepEqual(changeTold(later.open!, true).at(-1), 'later')
  const none = run([proposed(PIECES_FILE)]).state
  assert.deepEqual(changeTold(none.open!, true), [`${LABELS.change} ${PIECES_FILE.id}`, LABELS.changeTold])
  assert.ok(!told([{ type: 'aside' }], none).some(each => each === SIEVE))
})
