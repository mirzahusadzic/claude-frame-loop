// Plans as the Python side stores them, read back as the band reads them, and the picker's states built from them
// with no host.
import { proposalOf } from '../../hooks/band/frameloop'
import { EMPTY, step } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import type { Open, Picker, Proposal } from '../../types'

// A proposal as stored: its id, and any other field read as the band reads it.
export type Raw = { id: string; [field: string]: unknown }
export const read = (raw: Raw): Proposal => {
  const p = proposalOf(raw, raw.id)
  if (!p) throw new Error('not a proposal')
  return p
}
// A proposal opened in the picker, as `show` would give it: its digest and the switch.
export const proposed = (raw: Raw, check: 'on' | 'off' = 'on'): Event =>
  ({ type: 'proposed', id: raw.id, proposal: read(raw), shown: `shown-${raw.id}`, check })
export const run = (events: Event[], from: Picker = EMPTY) =>
  events.reduce((at, e) => {
    const next = step(at.state, e)
    return { state: next.state, effects: [...at.effects, ...next.effects] }
  }, { state: from, effects: [] as ReturnType<typeof step>['effects'] })
export const opened = (raw: Raw, check: 'on' | 'off' = 'on'): Open => {
  const o = run([proposed(raw, check)]).state.open
  if (!o) throw new Error('not opened')
  return o
}

// A proposal of pieces as `propose` builds it from a ledger: two things the person asked for above, a piece resting on
// each, one with a question and an extra part, a piece resting on nothing they asked for, and the checks.
const labels = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })
export const PIECES_FILE = {
  id: 'p9', kind: 'piece', place: '', title: 'Tags for notes', split: null, options: null, reason: null, found: [],
  items: [
    { words: 'add takes one or more --tag options.', of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
      ledger: { ...labels('UP1'), layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established' } },
    { words: 'delete removes a note by its number.', of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
      ledger: { ...labels('UP2'), layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established' } },
    { words: 'add stores the tags given.', of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
      ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [
        { ...labels('IN1'), words: 'Tags match case and all.', check: { how: 'person', words: 'q' }, ask: 'Tags match exactly. OK?' },
        { ...labels('IM1'), words: 'add keeps every tag in order.', check: { how: 'seen', words: 'add lists the tags in the order they were given.' } },
        { ...labels('IM2'), words: 'add prints the tags it kept.', check: { how: 'seen', words: 'add prints the tags it kept.' }, ask: 'Nothing you asked for rests under this row, so it is extra. Keep it?' },
      ] } },
    { words: 'delete removes the note --list shows as n.', of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
      ledger: { step: 2, rests: [{ kind: 'item', id: 'UP2' }], parts: [{ ...labels('IM3'), words: 'The notes below move up one.', check: { how: 'seen', words: 'The notes below move up one.' } }] } },
    { words: 'The README names every command.', of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
      ask: 'Nothing you asked for rests under this row, so it is extra. Keep it?',
      ledger: { step: 3, rests: [], parts: [{ ...labels('IM4'), words: 'The README shows delete.', check: { how: 'seen', words: 'The README shows delete.' } }] } },
  ],
  holds: [
    { words: 'The tag tests pass.', command: 'python3 -m unittest test_tags', piece: 'add stores the tags given.', ledger: labels('EV1') },
    { words: '.gitignore stays as it is.', untouched: ['.gitignore'], ledger: labels('UT1') },
  ],
}

// The same plan with nothing asked of the person: no question, no extra, so OK is offered as it opens.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const quiet = (it: any) => ({ ...it, ask: undefined, ledger: { ...it.ledger, parts: (it.ledger.parts ?? []).map((part: any) => ({ ...part, ask: undefined })) } })
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const rested = (it: any) => (it.ledger.step === 3 ? { ...it, ledger: { ...it.ledger, rests: [{ kind: 'item', id: 'UP1' }] } } : it)
export const QUIET_FILE = { ...PIECES_FILE, id: 'p3', items: PIECES_FILE.items.map(quiet).map(rested) }
// The quiet plan laid out from a request that quotes neither task, each in the session's words; and the same plan with
// no message of theirs behind it, where each task asks the person.
export const WORDED_FILE = { ...QUIET_FILE, id: 'p5', ledger: { asked: 'can you add tags to notes and let me delete one?', items: [] } }
export const UNASKED_FILE = { ...QUIET_FILE, id: 'p6', ledger: { asked: '', items: [] } }
// The person asks to drop the plan, at the prompt, and the session withdraws it at that message.
export const dropped = (id = '4'): Event[] => [{ type: 'changed', text: 'drop it' }, { type: 'spoke', mark: 'drop it' }, { type: 'withdrawn', id, mark: 'drop it' }]
// The band keeps a queue by place and kind: a plan as it would be read at another place, and at a third.
export const ELSEWHERE = { ...PIECES_FILE, id: 'p2', place: 'web' }
export const THIRD = { ...PIECES_FILE, id: 'p4', place: 'docs' }

// An amend of the plan: its review of the tags' order given way to a command, as `amend` keeps it beside the plan; and
// one that changes a command that was at fault too.
export const ENDS = 'End the review of this row, and check it by the command alone?'
export const SWAPS = 'Run this command in place of the one there now?'
const AMENDED = { ...labels('IM1.amend1'), words: 'add keeps every tag in order.', check: { how: 'command', words: 'add lists the tags in the order they were given.', command: "grep -Fxq 'tags in order' notes.md" }, replaces: 'IM1' }
export const AMEND_FILE = {
  ...PIECES_FILE, id: 'a1', reason: { words: 'The page now states it · a line check shows it.', about: 'add stores the tags given.' },
  amend: { base: 'b'.repeat(64), changes: [{
    target: 'abc123', replaces: 'IM1', by: 'IM1.amend1', piece: 'add stores the tags given.', how: 'seen', now: null as string | null,
    was: ['now read by the review · failed · «The tags are sorted.»'], before: ['before, read by the review · failed · «The tags are sorted.»'],
    reason: 'The page now states it · a line check shows it.', why: 'why: The page now states it - a line check shows it.', ask: ENDS,
  }] },
  ledger: { items: [AMENDED] },
}
const RUNS = { ...labels('CM1.amend1'), words: 'The tests of the tags pass.', check: { how: 'command', words: 'The tests of the tags pass.', command: 'npm test -- tags' }, replaces: 'CM1' }
export const AMEND_TWO = {
  ...AMEND_FILE, id: 'a2', ledger: { items: [AMENDED, RUNS] },
  amend: { ...AMEND_FILE.amend, changes: [...AMEND_FILE.amend.changes, {
    target: 'def456', replaces: 'CM1', by: 'CM1.amend1', piece: 'add stores the tags given.', how: 'command', now: 'npm test tags',
    was: ['now checked by npm test tags · failed'], before: ['before, checked by npm test tags · failed'],
    reason: 'It ran no test.', why: 'why: It ran no test.', ask: SWAPS,
  }] },
}
