// A no sent while the writer has the plan: it waits for that write to end, goes out only where nothing was written, and
// is never sent beside the approval of the same plan.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { EMPTY, paneKey, step, stepOf } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { LABELS } from '../../hooks/band/labels'
import { paneScreen, plain } from '../../hooks/band/view'
import type { Lens, Picker, Place } from '../../types'
import { ELSEWHERE, proposed, QUIET_FILE, read, run } from './fixtures'

const ID = QUIET_FILE.id
const OK = { type: 'approve' } as const, NO = { type: 'no' } as const, YES = { type: 'yes' } as const, AGAIN = { type: 'again' } as const
const WAITS: Event = { type: 'waits', id: ID }, UNSENT: Event = { type: 'unsent', id: ID }
const REFUSED: Event = { type: 'unwritten', id: ID, text: 'changed after shown' }
const WRITTEN: Event = { type: 'written', id: ID, said: 'I approved the plan.', closing: 'approved' }
const LENSES: Lens[] = [{ name: 'scope', asks: 'is each row so?', on: true }, { name: 'security', asks: 'is anything unsafe?', on: false }]
const at = (state: Picker, ...events: Event[]) => run(events, state)
const to = (group: 'work' | 'lenses', stop: string): Event[] => [{ type: 'group', to: group }, { type: 'focus', stop }]
const lensed = { ...proposed(QUIET_FILE), lenses: LENSES, ticked: {} } as Event
const shown = run([lensed, proposed(ELSEWHERE), ...to('work', 'c0')]).state // on a task, with another plan behind it
const kinds = (effects: { kind: string }[]) => effects.map(fx => fx.kind).filter(kind => kind !== 'focus')
const TOLD = `${LABELS.noTo}\n«${QUIET_FILE.items[0]!.words}»`
const drawn = (s: Picker) => plain(paneScreen(s.open!, 81, 40, 'notes', '', false, true)).join('\n')
// The two times a no meets a write under way: right after their OK, and as an OK that waited is asked for again.
const FIRST = at(shown, OK, NO).state
const LATER = at(shown, OK, WAITS, { type: 'resume' }, AGAIN, ...to('work', 'c0'), NO).state

for (const [name, out] of [['right after their OK', FIRST], ['as a kept OK is asked for again', LATER]] as const) {
  const sent = at(out, OK)

  test(`${name}: an OK over the no sends nothing while the plan is being written, and says so`, () => {
    assert.deepEqual([out.open!.declined, out.open!.again, kinds(sent.effects)], [['c0'], true, []])
    assert.ok(drawn(sent.state).includes(LABELS.writing) && !drawn(sent.state).includes(LABELS.okDecline))
    assert.deepEqual(at(sent.state, OK), { state: sent.state, effects: [] }) // pressed again it is the same no
    assert.deepEqual(paneKey(sent.state, 'y'), YES) // and their other keys still answer
  })

  test(`${name}: nothing written, the no goes out in the very step that ends the write`, () => {
    for (const end of [WAITS, REFUSED, UNSENT]) {
      const done = at(sent.state, end)
      assert.deepEqual(done.effects, [{ kind: 'decline', text: TOLD }], end.type)
      assert.deepEqual([done.state.open!.sends, done.state.open!.declined, !!done.state.open!.given], [undefined, ['c0'], false], end.type)
      assert.deepEqual(kinds(at(done.state, WAITS, REFUSED, UNSENT, AGAIN).effects), [], end.type) // once
    }
  })

  test(`${name}: written first, the no is never sent, and the session is told of the approval alone`, () => {
    const done = at(out, OK, WRITTEN)
    assert.deepEqual(kinds(done.effects), ['load', 'submit'])
    assert.deepEqual([done.state.open, done.state.told, done.state.closing], [null, [], 'approved'])
    const next = at(done.state, proposed(ELSEWHERE)).state // nor does the next plan take it
    assert.deepEqual([next.open!.id, next.open!.sends, next.open!.declined ?? []], ['p2', undefined, []])
    for (const late of [WAITS, REFUSED, UNSENT, WRITTEN]) assert.deepEqual(step(next, late), { state: next, effects: [] }, late.type)
  })

  test(`${name}: a newer answer ends the no that waits`, () => {
    const newer: [string, Event[]][] = [
      ['taken back', [{ type: 'focus', stop: 'c0' }, YES]],
      ['a no to another row', [{ type: 'focus', stop: 'c1' }, NO]],
      ['a lens ticked', [...to('lenses', 'l1'), { type: 'tick' }]],
      ['a line typed at the prompt', [{ type: 'changed', text: 'Use one file.' }]],
    ]
    for (const [what, events] of newer) {
      const since = at(out, OK, ...events)
      assert.deepEqual(kinds(since.effects), [], what)
      assert.equal(since.state.open!.sends, undefined, what)
      assert.deepEqual(kinds(at(since.state, REFUSED).effects), [], what)
      assert.deepEqual(kinds(at(since.state, WRITTEN).effects), ['load', 'submit'], what)
    }
    const again = at(sent.state, { type: 'focus', stop: 'c1' }, NO, OK, REFUSED) // sent anew, it holds both
    assert.deepEqual(again.effects.at(-1), { kind: 'decline', text: `${TOLD}\n«${QUIET_FILE.items[1]!.words}»` })
  })

  test(`${name}: what moves only the cursor or the view keeps it, and so does esc`, () => {
    for (const e of [{ type: 'move', by: 1 }, { type: 'group', to: 'checks' }, { type: 'help' }, { type: 'closed' }, { type: 'aside' }, { type: 'turned' }] as Event[])
      assert.deepEqual(kinds(at(sent.state, e, REFUSED).effects), ['decline'], e.type)
    const closed = at(sent.state, { type: 'closed' }, REFUSED, { type: 'changed', text: TOLD, noes: true }).state.open!
    assert.deepEqual([closed.changed, closed.aside], [TOLD, false]) // taken as their change, though they closed it since
  })
}

const sent = at(FIRST, OK).state
test('a write that ends for another plan, or one of an older try, settles nothing', () => {
  for (const other of [{ ...WAITS, id: 'p2' }, { ...REFUSED, id: 'p2' }, { ...WRITTEN, id: 'p2' }, { ...UNSENT, id: 'p2' }] as Event[])
    assert.deepEqual(at(sent, other), { state: sent, effects: [] }, other.type)
})

test('where the plan moved meanwhile, the no goes out on the plan as it now stands, and only where it still holds that row', () => {
  const moved = at(sent, { ...REFUSED, moved: true } as Event)
  assert.deepEqual([kinds(moved.effects), moved.state.open!.sends], [[], 'noes'])
  const same = { ...proposed(QUIET_FILE), type: 'reshown', shown: 'other bytes' } as Event
  assert.deepEqual(at(moved.state, same).effects.at(-1), { kind: 'decline', text: TOLD })
  const file = { ...QUIET_FILE, items: QUIET_FILE.items.map((it, n) => (n === 0 ? { ...it, words: 'add takes one --tag option.' } : it)) }
  const other = { ...proposed(QUIET_FILE), type: 'reshown', proposal: read(file), shown: 'other bytes' } as Event
  const gone = at(moved.state, other)
  assert.deepEqual([kinds(gone.effects), gone.state.open!.sends, gone.state.open!.declined], [[], undefined, []])
  const anew = at(moved.state, { ...proposed({ ...QUIET_FILE, id: 'p8' }), was: ID } as Event) // built again under an id of its own
  assert.deepEqual([anew.state.open!.id, anew.state.open!.sends, anew.effects.at(-1)], ['p8', undefined, { kind: 'decline', text: TOLD }])
})

test('a no to Git filters that waited is kept as their answer as it goes out', () => {
  const asks = { ...proposed(QUIET_FILE), filters: ['lfs: git-lfs clean'] } as Event
  const no = run([asks, YES, OK, WAITS, { type: 'resume' }, AGAIN, { type: 'group', to: 'decide' }, { type: 'focus', stop: 'g0' }, NO, ...to('work', 'c0'), NO], EMPTY)
  assert.deepEqual(no.state.open!.declined, ['g0', 'c0'])
  assert.deepEqual(kinds(at(no.state, OK).effects), [])
  const end = at(no.state, OK, WAITS)
  assert.deepEqual(kinds(end.effects), ['decline'])
  assert.deepEqual({ ...end.effects[0], text: '' }, { kind: 'decline', text: '', unfiltered: true })
})

test('a withdrawal newer than the no takes the plan, and nothing more is sent of it', () => {
  const gone = at(sent, { type: 'spoke', mark: 'drop it' }, { type: 'withdrawn', id: ID, mark: 'drop it' }, REFUSED)
  assert.deepEqual([gone.state.open, kinds(gone.effects)], [null, ['dropping', 'withdrawn', 'load']])
})

test('a plan of the same number in another project keeps its own answers', () => {
  const here: Place = { folder: '/m/a', root: '/a', name: 'a' }, there: Place = { folder: '/m/b', root: '/b', name: 'b' }
  const one = at(EMPTY, { type: 'arrived', at: here }, proposed(QUIET_FILE), ...to('work', 'c0'), OK, NO, OK).state
  const both = at(one, { type: 'arrived', at: there }, proposed(QUIET_FILE)).state
  const ended = stepOf(both, REFUSED, here)
  assert.deepEqual(ended.state.open, both.open)
  assert.deepEqual(ended.effects, [{ kind: 'decline', text: TOLD }])
  assert.deepEqual(kinds(stepOf(both, WRITTEN, here).effects), ['submit'])
})
