// The picker in a small window and over questions in the same words: the line being typed stays in view, an answer kept
// from an older plan is one row's alone, and a no gives the agent its row's words whole.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { EMPTY, declineText, step } from '../../hooks/band/picker'
import { fit, paneScreen, rowsOf, screen } from '../../hooks/band/view'
import { PIECES_FILE, proposed, run } from './fixtures'

type Raw = typeof PIECES_FILE & { items: any[]; holds: any[] }
const PLAN = { ...PIECES_FILE, id: '4' } as Raw
const SAME = 'Is this the way you want it?'
const ASKED = { how: 'person', words: SAME }
const copy = (): Raw => JSON.parse(JSON.stringify(PLAN))

test('the line being typed stays in view where its row, details open, is taller than the window', () => {
  const long = 'a change in words of the person that goes on for more than one line of a narrow pane, to its very end'
  const typing = run([{ type: 'group', to: 'work' }, { type: 'focus', stop: 'w2' }, { type: 'details' }, { type: 'press', stop: 'w2' },
    { type: 'typed', text: long }], run([proposed(PLAN, 'off')]).state).state.open!
  assert.equal(typing.changing, 'w2')
  const block = screen(typing, 50, 'notes', '', false, true).lines.filter(l => l.stop === 'w2').length
  let taller = 0
  for (let rows = 5; rows <= 30; rows++) {
    for (const top of [0, 7, 99]) {
      const win = fit(paneScreen(typing, 50, rows, 'notes', '', false, true), rows, top)
      assert.ok(win.lines.some(l => l.kind === 'input'), `the field is out of view in ${rows} rows from ${top}`)
      if (win.lines.filter(l => l.stop === 'w2').length < block) taller += 1
    }
  }
  assert.ok(taller > 0) // some of the windows were too small for the whole row
  const still = { ...typing, changing: '', typed: '' } // with no line open the row itself leads, as before
  assert.equal(fit(paneScreen(still, 50, 6, 'notes', '', false, true), 6, 0).lines.find(l => l.stop === 'w2')?.kind, 'row')
})

// Two questions in the same words, each of another row of the work.
const alike = (words: [string, string]): Raw => {
  const raw = copy()
  for (const [n, said] of [[2, words[0]], [3, words[1]]] as const) Object.assign(raw.items[n].ledger.parts[0], { ask: SAME, words: said, check: ASKED })
  return raw
}
const asked = (o: ReturnType<typeof rowsOf>) => o.filter(r => r.text.includes(SAME)).map(r => r.status)

test('an answer kept from the plan before is one question’s alone, though another stands in the same words', () => {
  for (const [key, kept] of [['yes', 'Yes'], ['no', 'No']] as const) {
    const was = run([proposed(alike(['The first block.', 'The second block.']), 'off')]).state
    const [, second] = rowsOf(was.open!).filter(r => r.text.includes(SAME))
    const answered = run([{ type: 'go', stop: second!.id }, { type: key }], was).state
    const next = (raw: Raw) => asked(rowsOf(run([proposed({ ...raw, id: '5' }, 'off')], answered).state.open!))
    assert.deepEqual(next(alike(['The first block.', 'The second block.'])), ['Review', kept])
    assert.deepEqual(next(alike(['The second block.', 'The first block.'])), [kept, 'Review']) // it goes with its row
    assert.deepEqual(next(alike(['The first block.', 'Another block.'])), ['Review', 'Review'])
  }
})

test('where the rows themselves say the same, an answer stays in its place, and none is kept where one came or went', () => {
  const twice = alike(['One block.', 'One block.'])
  const was = run([proposed(twice, 'off')]).state
  const [, second] = rowsOf(was.open!).filter(r => r.text.includes(SAME))
  const answered = run([{ type: 'go', stop: second!.id }, { type: 'yes' }], was).state
  const next = (raw: Raw) => asked(rowsOf(run([proposed({ ...raw, id: '5' }, 'off')], answered).state.open!))
  assert.deepEqual(next(twice), ['Review', 'Yes'])
  const alone = copy()
  Object.assign(alone.items[2].ledger.parts[0], { ask: SAME, words: 'One block.', check: ASKED })
  assert.deepEqual(next(alone), ['Review']) // which of the two is left, nobody can tell
})

test('an answer that stood in no plan since stays gone, a yes as a no', () => {
  const alone = (n: number, id: string): Raw => {
    const raw = { ...copy(), id }
    Object.assign(raw.items[n].ledger.parts[0], { ask: SAME, words: 'One block.', check: ASKED })
    return raw
  }
  for (const key of ['yes', 'no'] as const) {
    const was = run([proposed(alone(2, '4'), 'off')]).state
    const answered = run([{ type: 'go', stop: rowsOf(was.open!).find(r => r.text.includes(SAME))!.id }, { type: key }], was).state
    const two = run([proposed({ ...alike(['One block.', 'One block.']), id: '5' }, 'off')], answered).state
    assert.deepEqual(asked(rowsOf(two.open!)), ['Review', 'Review'])
    assert.deepEqual(asked(rowsOf(run([proposed(alone(3, '6'), 'off')], two).state.open!)), ['Review']) // never pressed
  }
})

test('a no gives the agent the words of its row whole, a number they begin with among them', () => {
  const raw = copy()
  raw.holds[0].words = '12 tests pass.'
  raw.items[2].ledger.parts[0].ask = '3 blocks, one a note. OK?'
  const asks = { ...proposed(raw, 'off'), beside: ['Task A.', 'Task B.', 'Task C.'] } as ReturnType<typeof proposed>
  const open = step(EMPTY, asks).state
  const check = run([{ type: 'group', to: 'checks' }, { type: 'no' }], open).state
  assert.ok(/«12 tests pass\./.test(declineText(check.open!)))
  const beside = run([{ type: 'go', stop: 'b0' }, { type: 'no' }], open).state
  assert.ok(/«3 plans are open already/.test(declineText(beside.open!)))
  const question = rowsOf(open.open!).find(r => r.text.includes('3 blocks'))!
  const no = run([{ type: 'go', stop: question.id }, { type: 'no' }], open).state
  assert.ok(/«3 blocks, one a note\. OK\?»/.test(declineText(no.open!))) // the picker's own number alone is left out
})
