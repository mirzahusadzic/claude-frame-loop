// The picker as plain data: (state, event) -> (state, effects). One proposal is open at a time; one
// stored while it is open waits its turn and never takes its place, unless it is about the same plan,
// or the session's answer to the person's change of it, which takes the older one's place. A plan
// asks no model before approval, so it opens with its rows at once. The picker closes three ways only: OK, a change
// of the person's, and esc, which leaves the proposal waiting with its answers until /frame-loop. A change closes it
// only while the session answers: after its turn the picker is open again, on the new proposal or on the same one.
// One that waits steps in front of the open one in one case, `inFront`.
// Effects are data the shell carries out: run the writer, read a waiting proposal back, submit the approval's
// sentence, bring the pane's ring to the cursor or its open line, or tell the session one proposal took another's
// place. Enter on a row opens one line under it with the keyboard in it.
// It also opens by itself to ask about steps nobody but the person can settle: such an ask is no plan, so the session is
// told nothing of it but the answers, at once as an approval is, a plan always comes in front of it, and it goes once
// there is nothing to ask.
// Each project has a picker of its own, as its proposals are numbered on their own: the one of the project the session is
// in is in hand, and those of the projects it left are put away as they stood, to be taken up as it comes back.
import type { About, Group, Lens, Open, Picker, Place, Proposal } from '../../types'
import { approveArgs, isAsk, lensesOn } from './frameloop'
import { LABELS } from './labels'
import { answerKey, bare, changesOf, declinedOf, firstCursor, firstGroup, groupOf, groupRows, groupsOf, INPUT, isAnswer, isOffered, noesOf, openCursor, rowsOf, shown, stopsOf, toReview, turnedDown } from './view'
import type { RowView } from './view'

type Shown = { id: string; proposal: Proposal; shown: string; check: 'on' | 'off'; settled?: string[]; leaves?: string[]; full?: string; blocking?: string[]; filters?: string[]; lenses?: Lens[]; ticked?: Open['ticked']; sieve?: string; revision?: Open['revision'] }
export type Event =
  | ({ type: 'proposed'; was?: string; why?: string } & Shown) // stored, read back; `was`, the one it was built again from, and `why`, said under its OK
  | ({ type: 'front' } & Shown) // a close that waits, read back to step in front of a plan held back (`inFront`)
  | { type: 'lost'; id: string; why?: string } // one that could not be read back, or can be approved no more, and why
  | ({ type: 'reshown' } & Shown) // changed under it, or the switch with it
  | { type: 'move'; by: 1 | -1 } // the cursor on to the next stop, or back, the ring with it
  | { type: 'go'; stop: string } // the cursor to a stop a page away, the ring with it
  | { type: 'focus'; stop: string } // the ring is on a stop of its own
  | { type: 'yes' } // y: the row under the cursor answered yes
  | { type: 'press'; stop?: string } // enter on a row: its line opens with the keyboard in it
  | { type: 'back' } // esc in the line, or the ring moved off it: back to the stop, nothing sent
  | { type: 'blurred' } // the keyboard left the pane with the line open: the line closes, nothing sent, the keys left be
  | { type: 'typed'; text: string } // their words in the line as they type them, as the host tells each change
  | { type: 'submit'; text: string } // enter in the line: empty confirms or closes; words are their change
  | { type: 'changed'; text: string; noes?: true; over?: true } // a line they sent at the host's prompt while the picker was
  // open: their change; `noes`, those an OK sent, which count too where they closed the picker since; `over`, where it
  // is let go as those go out
  | { type: 'over'; id: string; left?: true } // those noes reached the session; `left`, an addition is to settle since
  | { type: 'reopen' } // the session's turn after their change ended with no new proposal, or their line never entered
  | { type: 'withdrawn'; id: string; mark: string } // the session withdraws this one, at the message it gives back (`markOf`)
  | { type: 'none' } // a key of the picker's that does nothing as it stands
  | { type: 'spoke'; mark: string } // the message they sent, by its digest: no change of it by itself, but their word; '' for one that never entered
  | { type: 'turned' } // a main turn ended
  | { type: 'group'; to: Group } // a tab's digit: the group shown, the cursor on its first row to answer, else its first
  | { type: 'details' }
  | { type: 'help'; pages?: number } // how many pages the pane as it stands breaks the list of keys into
  | { type: 'approve' } // o, or enter on OK
  | { type: 'no' } // n: no to the row under the cursor
  | { type: 'tick' } // space, or enter: the lens under the cursor ticked, or no more
  | { type: 'aside' } // the pane gone: closed for now, the proposal waiting with its answers
  | { type: 'closed' } // the person's close of the pane, by esc, its mark or its key
  | { type: 'resume' } // /frame-loop: the picker again
  | { type: 'unasked'; id: string } // nothing is left to ask of the steps it asked about
  | { type: 'checked' } // the check of the turn that took their words on such a step has ended
  | { type: 'written'; id: string; said: string; closing: string; sent?: Open } // `sent` the plan as the writer was given it
  | { type: 'unwritten'; id: string; text: string; moved?: true } // `moved`, where the plan as it now stands comes right after
  | { type: 'unsent'; id: string } // a try of an OK they took back before the writer started: nothing was asked of it
  | { type: 'begun'; id: string; args: string[]; again?: true; until: number } // the writer is about to start: it writes by `until`, or never
  | { type: 'late'; id: string; until: number } // it gave no answer in that time: nobody knows whether it wrote
  | { type: 'unsettled'; id: string; until: number; said: string } // and nobody could tell since, which the session is told
  | { type: 'prompted' } // the person sent a prompt of their own with no picker open
  | { type: 'faded'; closing: string } // an approval's confirmation drawn its time: gone, where it is still the one drawn
  | { type: 'waits'; id: string } // a call was out as OK was to be written: the OK is kept, and the picker closed
  | { type: 'again' } // the OK kept is asked for once more, until it is written
  | { type: 'told' } // the session was told what the picker kept for it
  | { type: 'arrived'; at: Place } // the session is in this project now

export type Effect =
  | { kind: 'approve'; id: string; args: string[]; again?: true } // `again` where an OK that waits is asked for again
  | { kind: 'withdrawn'; id: string } // it left at their word: told, and their next line starts afresh
  | { kind: 'dropping'; id: string } // its withdrawal waits for the write under way
  | { kind: 'undropped'; id: string } // which kept it: written by then, or their message asks for it no more
  | { kind: 'load'; id: string }
  | { kind: 'submit'; text: string }
  | { kind: 'words'; text: string; told: string[]; asks?: true } // their words under a row, with what they change; `asks` on a
  // step asked about, which no plan answers
  | { kind: 'follow'; text: string } // such words where the plan was written first: a message of theirs like any other
  | { kind: 'unsent'; text: string } // what stood in a line as its plan was written under it: theirs to send or drop, at the prompt
  | { kind: 'decline'; text: string; unfiltered?: true } // OK with rows marked no: they go back as the person's change, nothing
  // built; `unfiltered`, a no to Git filters beside them, which is kept as their answer
  | { kind: 'focus'; key?: string } // the pane's ring onto the cursor's stop, or onto the element keyed `key`
  | { kind: 'regain' } // the pane opened again over its close, so it takes the keys back
  | { kind: 'replaced'; id: string; by: string }

export const EMPTY: Picker = { open: null, waiting: [], told: [], ever: false, closing: '' }
// The key of the line under the stop they chose.
export { INPUT }

type Step = { state: Picker; effects: Effect[] }

// A closed proposal, as the session is told at its next prompt.
export const closedTold = (id: string, why = '') =>
  [`${LABELS.name} · ${LABELS.pickerHolds} ${id}: ${LABELS.closedUnwritten}`, why].filter(Boolean).join(' · ')
// One written before it could be withdrawn, as the session's call is told.
export const approvedTold = (id: string) => `${LABELS.name} · ${LABELS.pickerHolds} ${id}: ${LABELS.approved}`
// The one a re-proposal took the place of, as the tool's answer and the session's next prompt say it.
export const replacedTold = (id: string) => LABELS.replaced.replace('{id}', id)

// The open one is done with: the next that waits is read back; one closed with nothing written is told.
const after = (s: Picker, effects: Effect[], unwritten: boolean, why = ''): Step => {
  const next = s.waiting[0]
  const told = unwritten && s.open ? [...s.told, closedTold(s.open.id, why)] : s.told
  return { state: { ...s, open: null, told }, effects: next ? [...effects, { kind: 'load', id: next.id }] : effects }
}
// What a proposal is about, kept of one that waits.
const aboutOf = (p: Proposal): About => ({
  kind: p.kind, place: p.place, ...(p.plan ? { plan: p.plan } : {}), ...(p.amend ? { checks: changesOf(p).map(c => c.replaces) } : {}),
  ...(p.kind === 'close' ? { rows: named(p) } : {}),
})
// Whether a proposal takes the place of an older one: of its kind and place, about the same plan of the frame, or a new
// plan as it is. An amend takes only one each of whose checks it changes too, and a close one each of whose rows it names
// too, or a change or a row of that one would be lost without a word; any other stays, so a plan brought back never
// drops one that waits beside it.
const takes = (now: About, was: About): boolean =>
  now.kind === was.kind && now.place === was.place && (now.plan ?? '') === (was.plan ?? '') &&
  (now.checks === undefined || (!!was.checks && was.checks.every(id => now.checks!.includes(id)))) && (now.rows === undefined || (!!was.rows && was.rows.every(row => now.rows!.includes(row))))
// The rows a proposal's reason names; and the tasks and steps of a plan of the frame, the one its reason is about among
// them, as the plan may word that one anew. A row under a step is none, as another plan may have its words too, and a new
// plan has none, as a close names only what the frame holds.
const named = (p: Proposal): string[] => [p.reason?.about ?? []].flat()
const rowsIn = (p: Proposal): string[] => {
  const under = new Set(p.items.flatMap(i => i.parts.map(part => part.words)))
  return p.plan ? [...p.items.map(i => i.words), ...named(p).filter(words => !under.has(words))] : []
}
// Whether a proposal is the session's answer to the person's change of another: about the same plan, or a new plan as it
// is; a close, about a row the other close names too, or a task or a step of the other's plan. Any other waits behind it.
const answers = (now: Proposal, was: Proposal): boolean => {
  if (now.kind !== 'close' && was.kind !== 'close') return (now.plan ?? '') === (was.plan ?? '')
  const [close, other] = now.kind === 'close' ? [now, was] : [was, now]
  return (other.kind === 'close' ? named(other) : rowsIn(other)).some(row => named(close).includes(row))
}
// The close that steps in front of the open plan, by its id: where two other plans are open and hold that one back, the
// oldest that waits and names a row of theirs still open, as it can make room. '' where none does, and while anything of
// the person's on the plan is under way, which it would take from them: a change or a line, an OK, or what waits for one
// to end; nor one they closed by esc.
export const inFront = ({ open: o, waiting }: Picker): string => {
  if (!o?.blocking || o.aside || o.changed || o.changing || o.given || isWriting(o) || o.sends || o.follows) return ''
  return waiting.find(w => w.rows?.some(row => o.blocking!.includes(row)))?.id ?? ''
}
// The lenses offered now, each ticked as the person left it on screen: the ticks are theirs, whatever plan comes in the
// place of the one they were looking at.
const ticksKept = (now: Lens[], was: Lens[] = []): Lens[] => {
  const next = now.map(l => ({ ...l, on: was.find(w => w.name === l.name)?.on ?? l.on }))
  return lensesOn(next).length ? next : now
}
// A proposal opened: its rows as they stand, each answered before answered yes, the cursor on the first left.
const opened = (e: Shown, previous?: Open): Open => {
  // a yes to close a row was given under the reason that stood over it
  const anew = !!e.proposal.amend || (e.proposal.kind === 'close' && e.proposal.reason?.words !== previous?.proposal.reason?.words)
  const kept = previous && !previous.proposal.amend && !anew ? keptOf(previous) : []
  const o: Open = {
    id: e.id, proposal: e.proposal, shown: e.shown, check: e.check, settled: e.settled ?? [], leaves: e.leaves ?? [], ...(e.full ? { full: e.full, blocking: e.blocking ?? [] } : {}), ...(e.filters?.length ? { filters: e.filters } : {}), ...(e.lenses?.length ? { lenses: ticksKept(e.lenses, previous?.lenses), ticked: e.ticked ?? {} } : {}), ...(e.revision ? { revision: e.revision } : {}), ...(e.sieve ? { sieve: e.sieve } : {}), cursor: '', answered: [], kept,
    changing: '', typed: '', changed: '', details: '', help: false, aside: false, writing: false, failed: '',
  }
  const answered = previous && sameAmend(previous.proposal, o.proposal) ? previous.answered : keptAnswers(o)
  const said = { ...o, answered, ...(previous ? { declined: keptNoes(previous, o) } : {}), ...(previous?.sends ? { sends: previous.sends } : {}),
    ...(previous?.follows ? { follows: previous.follows } : {}), ...(previous?.lensed ? { lensed: true as const } : {}) }
  const group = firstGroup(said)
  return { ...said, group, cursor: openCursor({ ...said, group }) }
}
// A plan a close stepped in front of, open again with what they answered and ticked in it; its yeses only where it is
// the very one they read, or that one built again with other ids alone.
const back = (e: Shown & { was?: string }, was: Open): Open => opened(e, e.shown === was.shown || e.was === was.id ? was : { ...was, answered: [] })
// The steps asked about anew in the place of those the person was asked about: closed as they left it where it asks
// nothing they had not seen. An OK that waited was for how those steps stood then, so it opens for a new one.
const askedAnew = (e: Shown, was: Open): Open => {
  const next = opened(e, was), seen = new Set(rowsOf(was).map(told))
  return rowsOf(next).every(r => seen.has(told(r))) ? { ...next, aside: was.aside && !was.given, changed: was.changed } : next
}
const told = (r: RowView): string => answerKey({ ...r, text: bare(r) })
// Only the immediately previous amend can supply a yes. A command restored after an intervening change
// needs a fresh answer too. Compare the original values, never the text laid out for the terminal: every check it
// changes, in every field, so one that asks anything new asks all of it anew.
const sameAmend = (from: Proposal, to: Proposal): boolean =>
  changesOf(from).length > 0 && !!from.amend!.base && JSON.stringify(from.amend) === JSON.stringify(to.amend)
// Each row as a kept answer is known, by its id: its words and its question, without the picker's number; and where
// several say the same, its place among them and how many they are, so an answer is one row's alone, and none is kept
// where one of them came or went.
const keptKeys = (rows: RowView[]): Map<string, string> => {
  const alike = new Map<string, string[]>()
  for (const r of rows) {
    const key = answerKey({ ...r, text: bare(r) })
    const ids = alike.get(key)
    if (ids) ids.push(r.id)
    else alike.set(key, [r.id])
  }
  return new Map([...alike].flatMap(([key, ids]) =>
    ids.map((id, i): [string, string] => [id, ids.length > 1 ? `${key}\n${i + 1}/${ids.length}` : key])))
}
// Each row this proposal keeps answered yes by the one it takes the place of, or by the plan the person approved.
export const keptAnswers = (o: Open): string[] => {
  const rows = rowsOf({ ...o, answered: [] }), keys = keptKeys(rows)
  return rows.filter(r => r.status === 'Review' && (o.kept.includes(keys.get(r.id)!) || r.before)).map(r => r.id)
}
// Each row of `to` the person said no to in `from`, whose place it takes or which it is as it stands now, by its words
// and question, a check's among them: a no stands until they take it back, or the row is another. An amend's stands on
// the same amend alone.
const keptNoes = (from: Open, to: Open): string[] => {
  if ((from.proposal.amend || to.proposal.amend) && !sameAmend(from.proposal, to.proposal)) return []
  const all = (o: Open) => [...rowsOf(o), ...groupRows(o, 'checks')]
  const was = all(from), now = all({ ...to, declined: [] }), keys = keptKeys(was), next = keptKeys(now)
  const noes = new Set(was.filter(r => r.status === 'No').map(r => keys.get(r.id)))
  return now.filter(r => noes.has(next.get(r.id))).map(r => r.id)
}
// What a proposal that takes another's place keeps of it: each row that stands answered yes in it, by its unnumbered
// words and question, and nothing of one before it, so no yes comes back on a row it was never pressed for.
const keptOf = (o: Open): string[] => {
  const rows = rowsOf(o), keys = keptKeys(rows)
  return rows.filter(r => r.status === 'Yes' && o.answered.includes(r.id)).map(r => keys.get(r.id)!)
}

// The picker of the project the session came to, as it was left, and the one before it put away, where it ever held a
// proposal. A root moved inside one project moves nothing else.
const arrived = (s: Picker, at: Place): Picker => {
  if (!s.at || s.at.folder === at.folder) return { ...s, at }
  const { away = {}, ...rest } = s, o = rest.open
  const left = o?.changing && !o.typed.trim() ? { ...rest, open: { ...o, ...shut(o) } } : rest // an empty line would hold a kept OK back unseen
  const { [at.folder]: back = EMPTY, ...others } = away
  return { ...back, at, away: left.ever ? { ...others, [s.at.folder]: left } : others }
}
// Words of theirs that wait for a write to end: until they went out no turn answers them, so the picker stays closed on
// them, and nothing sent after them takes their place.
const wordsWait = (o: Open): boolean => !!o.sends && o.sends !== 'noes'
// A main turn ended: the change the session was to answer stands no more, in any project; but their words on a step asked
// about, which its check answers.
const reopened = ({ over: _, ...o }: Open): Open => ({ ...o, changed: '' })
// The open proposal the person turned down whole, by its id: their noes went out, and they answered nothing in it anew.
// It opens again like any other, and is let go once an addition is to settle, which it would keep back.
export const refusedIn = ({ open: o }: Picker): string =>
  o?.refused && !o.changing && String(o.refused) === String(declinedOf(o)) && turnedDown(o) ? o.id : ''
const turned = (s: Picker): Picker => {
  const away = s.away && { away: Object.fromEntries(Object.entries(s.away).map(([folder, one]) => [folder, turned(one)])) }
  return { ...s, ...away, closing: '', open: s.open && (isAsk(s.open.proposal) || wordsWait(s.open) ? s.open : reopened(s.open)) }
}
// The picker of one project, in hand or put away.
export const pickerOf = (s: Picker, at?: Place): Picker =>
  !at || !s.at || s.at.folder === at.folder ? s : s.away?.[at.folder] ?? { ...EMPTY, at }
// An event of the picker of project `at`, as what was begun there may end once the session has left it: of one put away,
// nothing is drawn, so its effects on the pane are let go.
export const stepOf = (s: Picker, e: Event, at?: Place): Step => {
  const one = pickerOf(s, at)
  if (one === s || !at) return step(s, e)
  const next = step(one, e)
  return { state: { ...s, away: { ...s.away, [at.folder]: next.state } }, effects: next.effects.filter(fx => fx.kind !== 'focus' && fx.kind !== 'regain') }
}
// Where plans wait while the session is in another project, in one line above the prompt; '' where none does.
export const elsewhere = (s: Picker): string => {
  const all = Object.values(s.away ?? {}).filter(one => one.open)
  const names = all.map(one => shown(one.at?.name ?? '')), plans = all.some(one => held(one).length)
  return names.length ? `${LABELS.name} · ${plans ? LABELS.waiting : LABELS.asks} ${LABELS.in} ${names.join(', ')}` : ''
}

// The line closed, nothing sent: the cursor back on the stop it opened under.
const shut = (o: Open): Partial<Open> => ({ changing: '', typed: '', cursor: o.changing || o.cursor })

// Whether the writer has the plan: at their OK, or at one kept that is asked again, which takes none of their keys. It has
// it still where it gave no answer in its time, until what was saved of that try is found.
export const isWriting = (o: Open): boolean => o.writing || !!o.again
const askedOnce = ({ again: _, tried: __, ...o }: Open): Open => o // that try answered
// The plan of the session's whose OK is being written: whether it is approved is not known yet; '' for none.
const underWriter = ({ open: o }: Picker): string => (o && isWriting(o) && !isAsk(o.proposal) ? o.id : '')
// Whether the OK an approval was sent for stands as the writer is about to start: a try of one kept only while that OK is
// kept, so one taken back meanwhile writes nothing, whatever new OK follows it. Nor does one while a line is open under a
// row, of a plan withdrawn since, or one whose ticks and answers are others by now.
export const stands = (o: Open | null, fx: { id: string; args?: string[]; again?: true }): o is Open =>
  o?.id === fx.id && (fx.again ? !!o.given && !!o.again && !o.changing : o.writing) && !(o.drop && withdrawable(o, o.drop)) &&
  (!fx.args || fx.args.join('\n') === approveArgs(o).join('\n'))
// The writer asked at their OK, and where they stood as they pressed it.
const writing = (o: Open): Partial<Open> => ({ writing: true, from: { group: groupOf(o), cursor: o.cursor } })

// What they do in the picker is newer than a message they sent before it, which is leave to withdraw nothing then.
const ACTS = ['yes', 'no', 'tick', 'approve', 'resume', 'submit', 'changed'] // a line of theirs too, until its `spoke`
export const step = (s: Picker, e: Event): Step =>
  followed(s.open, sent(s.open, dropped(stepped(ACTS.includes(e.type) && s.open?.said ? { ...s, open: { ...s.open, said: '' } } : s, e)), e), e)
// A withdrawal that came while the writer had the plan, settled in the very step that ends the write, so no new attempt
// comes between: the plan leaves unwritten where their newest message still asks for it, else it stays.
const dropped = (now: Step): Step => {
  const o = now.state.open
  if (!o?.drop || isWriting(o)) return now
  const { drop, ...open } = o, state = { ...now.state, open }
  if (!withdrawable(open, drop)) return { state, effects: [...now.effects, { kind: 'undropped', id: o.id }] }
  return after(state, [...now.effects, { kind: 'withdrawn', id: o.id }], true)
}
// What they sent while the writer had the plan, settled in that same step too: where nothing was written it goes out, of
// their noes those the plan still holds as it stands by then. Where it was written first the noes are never sent, as the
// session is told that it is approved, and their words follow that as a message like any other. A newer answer of theirs
// ends the noes before that, and what they send next stands in their place; words of theirs go out whatever comes after.
const sent = (was: Open | null, now: Step, e: Event): Step => {
  const o = now.state.open, left = was?.sends
  if (left && left !== 'noes' && o?.id !== was.id && !o?.sends) return { ...now, effects: [...now.effects, { kind: 'follow', text: left.text }] }
  if (!o?.sends) return now
  if (was && !wordsWait(o) && ANSWERS.includes(e.type) && (o.declined !== was.declined || o.answered !== was.answered || o.lenses !== was.lenses))
    return { ...now, state: { ...now.state, open: unsent(o) } }
  if (isWriting(o) || (e.type === 'unwritten' && e.moved)) return now
  const open = unsent(o)
  if (o.sends !== 'noes') return { state: { ...now.state, open: { ...open, changed: o.sends.text } }, effects: [...now.effects, saying(o, o.sends)] }
  return { state: { ...now.state, open }, effects: noesOf(open).length ? [...now.effects, declining(open)] : now.effects }
}
// Where the session was told that what becomes of an OK follows, it does as that write ends: how the plan stands then,
// where nothing else that goes to it now tells that.
const followed = (was: Open | null, now: Step, e: Event): Step => {
  const o = now.state.open
  if (!was?.follows || !endsOf(was, e) || (o && (isWriting(o) || o.given)) || (e.type === 'unwritten' && e.moved)) return now
  const state = o ? { ...now.state, open: known(o) } : now.state
  if (now.effects.some(fx => fx.kind === 'submit' || fx.kind === 'words' || fx.kind === 'decline')) return { ...now, state }
  return { state, effects: [...now.effects, { kind: 'submit', text: e.type === 'unwritten' ? e.text : o?.failed ?? '' }] }
}
const ENDS = ['waits', 'unwritten', 'unsent', 'reshown', 'lost']
const endsOf = (was: Open, e: Event) => (e.type === 'proposed' ? e.was === was.id : ENDS.includes(e.type) && 'id' in e && e.id === was.id)
const known = ({ follows: _, ...o }: Open): Open => o
const ANSWERS = ['yes', 'no', 'tick']
const unsent = ({ sends: _, ...o }: Open): Open => o
// Their words with what they are about alone, while nobody knows whether that is approved.
const unsure = (words: { text: string; told: string[] }) => ({ ...words, told: words.told.slice(0, 1) })
const saying = (o: Open, words: { text: string; told: string[] }): Effect => ({ kind: 'words', ...words, ...(isAsk(o.proposal) ? { asks: true as const } : {}) })
const declining = (o: Open): Effect =>
  ({ kind: 'decline', text: declineText(o), ...(o.filters?.length && declinedOf(o).includes('g0') ? { unfiltered: true as const } : {}) })
// A plan of work, which built again has other ids alone; not an amend, whose changes may stand otherwise by then.
const isPlan = (p: Proposal): boolean => p.kind === 'piece' && !p.amend
// The open plan built again with free ids, as another plan took one of its own: the same rows under another number, so
// all they answered, ticked and wrote stays, and one closed by esc stays closed. An OK that waited was for the plan
// before it, so the writer is asked by that one, and says why it is shown again.
const renamed = (s: Picker, o: Open, e: { was?: string; why?: string } & Shown): Step => {
  if (o.given) return stepped(s, { ...e, type: 'reshown', id: o.id })
  const now = stepped({ ...s, open: { ...o, id: e.id, shown: e.shown, failed: e.why ?? '' } }, { ...e, type: 'reshown' })
  return { state: now.state, effects: [{ kind: 'replaced', id: o.id, by: e.id }, ...now.effects] }
}
const stepped = (s: Picker, e: Event): Step => {
  const same_: Step = { state: s, effects: [] }
  const o = s.open
  if (e.type === 'proposed') {
    if (o?.id === e.id || (o && s.waiting.some(w => w.id === e.id))) return same_
    const about = aboutOf(e.proposal), asks = isAsk(about), over = !!o && isAsk(o.proposal)
    if (o && over && !asks && !isWriting(o) && !o.given) { // a plan comes in front of the steps asked about, which wait with their answers
      const waiting = [{ id: o.id, ...aboutOf(o.proposal), was: { ...o, changed: '' } }, ...s.waiting]
      return { state: { ...s, open: opened(e), waiting, ever: true, closing: '' }, effects: [{ kind: 'focus' }] }
    }
    if (o && over && asks && !isWriting(o)) return { state: { ...s, open: askedAnew(e, o) }, effects: [{ kind: 'focus' }] }
    if (o && !isWriting(o) && e.was === o.id && isPlan(e.proposal)) return renamed(s, o, e)
    if (o && !asks && !isWriting(o) && (e.was === o.id || (o.changed ? answers(e.proposal, o.proposal) : takes(about, aboutOf(o.proposal))))) {
      // one built again of it, one about the same plan, or the session's answer to their change, takes the open one's
      // place, which is dropped unwritten; a row whose words and question stand unchanged keeps their yes
      return { state: { ...s, open: opened(e, o), ever: true, closing: '' }, effects: [{ kind: 'replaced', id: o.id, by: e.id }, { kind: 'focus' }] }
    }
    const waited = s.waiting.filter(w => w.id === e.was || takes(about, w))
    const was = asks ? waited.find(w => w.was)?.was : undefined // a plan's answers are that plan's alone
    const entry = { id: e.id, ...about, ...(was ? { was } : {}) }
    if (o && waited.length) { // in the place of the first, and of any other about the same plan, as its amends
      const waiting = s.waiting.flatMap(w => (w === waited[0] ? [entry] : waited.includes(w) ? [] : [w]))
      return { state: { ...s, waiting }, effects: asks ? [] : waited.map(w => ({ kind: 'replaced' as const, id: w.id, by: e.id })) }
    }
    if (o) return { state: { ...s, waiting: [...s.waiting, entry] }, effects: [] }
    const left = s.waiting.find(w => w.id === e.id || w.id === e.was)?.was // as they left it when a plan or a close came in front
    const told = e.was ? [...s.told, replacedTold(e.was)] : s.told // built again before it was ever shown
    const waiting = s.waiting.filter(w => w.id !== e.id && w.id !== e.was)
    return { state: { ...s, open: !left ? opened(e) : asks ? askedAnew(e, left) : back(e, left), waiting, told, ever: true, closing: '' }, effects: [] }
  }
  if (e.type === 'front') { // asked again as it changes places, as they may have acted since; the plan is the next after it
    if (!o || inFront(s) !== e.id) return same_
    const waiting = [{ id: o.id, ...aboutOf(o.proposal), was: o }, ...s.waiting.filter(w => w.id !== e.id)]
    return { state: { ...s, open: opened(e), waiting, closing: '' }, effects: [{ kind: 'focus' }] }
  }
  // closed the first time, so a line they type next is a message, no change; open again, it stays as they have it
  // an OK asked again that they took back meanwhile stays taken back
  if (e.type === 'waits') {
    if (o?.id !== e.id) return same_
    if (o.again) return { state: { ...s, open: askedOnce(o) }, effects: [] }
    if (!o.writing) return same_ // of an OK they took back since
    return { state: { ...s, open: { ...askedOnce(o), writing: false, failed: '', given: true, aside: o.aside || !o.given } }, effects: [] }
  }
  if (e.type === 'again') {
    if (!o?.given || isWriting(o) || o.changing) return same_ // nor while they write under a row: what they send may be a change
    if (!isOffered(o) || noesOf(o).length) return { state: { ...s, open: { ...o, given: false, aside: false } }, effects: [] } // it asks something new
    return { state: { ...s, open: { ...o, again: true } }, effects: [{ kind: 'approve', id: o.id, args: approveArgs(o), again: true }] }
  }
  // one refused as an earlier try is not settled yet ends nothing of that one
  if (e.type === 'unsent') return o?.id === e.id && isWriting(o) && !o.tried ? { state: { ...s, open: o.again ? askedOnce(o) : { ...o, writing: false } }, effects: [] } : same_
  // told with it that the result of an OK being written follows, or how the plan stands
  if (e.type === 'told') return { state: { ...s, told: [], open: o && (underWriter(s) ? { ...o, follows: true } : known(o)) }, effects: [] }
  if (e.type === 'prompted') return { state: { ...s, closing: '' }, effects: [] }
  if (e.type === 'faded') return { state: s.closing === e.closing ? { ...s, closing: '' } : s, effects: [] }
  if (e.type === 'turned') return { state: turned(s), effects: [] }
  if (e.type === 'arrived') return { state: arrived(s, e.at), effects: [] }
  if (e.type === 'lost') { // told as one closed with nothing written, never dropped in silence
    if (o?.id === e.id) return isWriting(o) ? same_ : after(s, [], true, e.why)
    const asks = s.waiting.some(w => w.id === e.id && isAsk(w)) // no proposal of the session's
    const left = { ...s, waiting: s.waiting.filter(w => w.id !== e.id), told: asks ? s.told : [...s.told, closedTold(e.id, e.why)] }
    return o ? { state: left, effects: [] } : after(left, [], false)
  }
  if (e.type === 'unasked') {
    if (o?.id === e.id) return isWriting(o) ? same_ : after(s, [], false)
    return { state: { ...s, waiting: s.waiting.filter(w => w.id !== e.id) }, effects: [] }
  }
  if (!o) return same_
  const set = (change: Partial<Open>, effects: Effect[] = []): Step => ({ state: { ...s, open: { ...o, ...change } }, effects })
  const cursorIn = (x: Open, at: string) => (stopsOf(x).includes(at) ? at : firstCursor(x))
  switch (e.type) {
    case 'reshown': {
      if (e.id !== o.id || isWriting(o)) return same_ // under the writer nothing changes: the write tells what it found
      const other = e.shown !== o.shown || ((!!o.proposal.amend || !!e.proposal.amend) && !sameAmend(o.proposal, e.proposal))
      // an OK that waits is for the bytes it was pressed on: asked for by those alone, the writer refuses it and says why
      if (o.given && other) return set(writing(o), [{ kind: 'approve', id: o.id, args: approveArgs(o) }])
      // `show` answers what the plan revises, so none given is none: what was shown before is dropped, never kept stale
      const next: Open = { ...o, proposal: e.proposal, shown: e.shown, check: e.check, settled: e.settled ?? o.settled, leaves: e.leaves ?? o.leaves, full: e.full ?? o.full, blocking: e.blocking ?? o.blocking, filters: e.filters ?? o.filters, lenses: e.lenses ? ticksKept(e.lenses, o.lenses) : o.lenses, ticked: e.ticked ?? o.ticked, sieve: e.sieve ?? o.sieve, revision: e.revision }
      if (other) {
        const fresh = { ...next, kept: next.proposal.amend || o.proposal.amend ? [] : next.kept, declined: keptNoes(o, next), refused: [], answered: [], changing: '', typed: '', details: '' }
        const answered = keptAnswers(fresh)
        const group = firstGroup({ ...fresh, answered })
        return set({ ...fresh, answered, group, cursor: openCursor({ ...fresh, answered, group }) }, [{ kind: 'focus' }])
      }
      // the same plan over a frame that moved: a yes stands only on the row as it was answered, and a row that asks now
      // and did not then takes the cursor, so no OK stands over a question unseen
      const was = new Map(rowsOf(o).map(r => [r.id, answerKey(r)])), now = rowsOf(next)
      const answered = o.answered.filter(id => now.some(r => r.id === id && answerKey(r) === was.get(id)))
      const held = { ...next, answered, declined: keptNoes(o, next), ...(stopsOf(next).includes(o.changing) ? {} : { changing: '', typed: '' }) }
      const asks = toReview(held).find(r => !toReview(o).some(before => before.id === r.id))
      if (asks) return set({ ...held, group: 'decide', cursor: asks.id, details: '', changing: '', typed: '' }, [{ kind: 'focus' }])
      return set({ ...held, cursor: cursorIn(held, o.cursor) })
    }
    case 'begun':
      return stands(o, e) && !o.tried ? set({ tried: { until: e.until, args: e.args } }) : same_
    case 'late': // their keys act again, so a no can be sent; an OK pressed again meanwhile is this same one, given still
      if (e.id !== o.id || o.tried?.until !== e.until) return same_
      return set({ tried: { ...o.tried, late: true }, ...(o.writing ? { writing: false, again: true, given: true } : {}) })
    case 'unsettled': { // their words go now, as nobody can say how long it takes; a no waits on
      if (e.id !== o.id || !o.tried?.late || o.tried.until !== e.until || o.tried.told) return same_
      const open = { ...o, tried: { ...o.tried, told: true as const } }
      if (o.sends && o.sends !== 'noes') return { state: { ...s, open: unsent(open) }, effects: [saying(o, unsure(o.sends))] }
      return { state: { ...s, open }, effects: o.follows || isAsk(o.proposal) ? [] : [{ kind: 'submit', text: e.said }] }
    }
    case 'written':
      if (e.id !== o.id) return same_
      { // the next that waits opens first, so the sentence submitted carries the picker as it then stands
        const done = after({ ...s, closing: e.closing }, [], false)
        const text = approvedText(e.sent ?? o, e.said)
        const late: Effect[] = o.drop ? [{ kind: 'undropped', id: o.id }] : []
        if (o.changing && o.typed.trim()) late.push({ kind: 'unsent', text: o.typed }) // before the next plan takes the keys
        return { state: done.state, effects: [...late, ...done.effects, { kind: 'submit', text }] }
      }
    case 'unwritten':
      if (e.id !== o.id) return same_
      if (o.again && !o.given) return { state: { ...s, open: { ...askedOnce(o), ...(o.tried?.late ? { failed: e.text } : {}) } }, effects: [] } // of an OK they took back meanwhile
      if (!isWriting(o) && !o.given) return same_ // or before the one that ended last
      return { state: { ...s, open: { ...askedOnce(o), writing: false, failed: e.text, ...(o.given ? { given: false, aside: false } : {}) } }, effects: [] } // an OK kept opens it again
    case 'aside':
      return set({ aside: true, changing: '', typed: '' })
    case 'closed': // esc backs out one thing: the line, the key list, the details, then the pane itself
      // esc is the host's close, and it takes the keys with it: the pane the band keeps open takes them back
      if (o.changing) return set(shut(o), [{ kind: 'regain' }])
      if (o.help) return set({ help: false }, [{ kind: 'regain' }])
      if (o.details) return set({ details: '' }, [{ kind: 'regain' }])
      return o.aside || o.changed ? same_ : set({ aside: true })
    case 'resume':
      return { state: { ...s, open: { ...o, aside: false } }, effects: [{ kind: 'focus' }] }
    case 'back':
      return o.changing ? set(shut(o), [{ kind: 'focus' }]) : same_
    case 'blurred': // no focus asked: the person's keys are elsewhere now, as they chose
      return o.changing ? set(shut(o)) : same_
    case 'typed':
      return o.changing ? set({ typed: e.text }) : same_
    case 'submit':
      if (!o.changing) return same_
      if (e.text.trim()) {
        const words = { text: e.text, told: changeTold(o) }, change = { changed: e.text, changing: '', typed: '', help: false, given: false }
        if (o.tried?.told) return set(change, [saying(o, unsure(words))])
        return isWriting(o) ? set({ ...change, sends: words }) : set(change, [saying(o, words)])
      }
      { // an empty line confirms a row under review as y does; elsewhere it closes, nothing sent
        const row = rowsOf(o).find(r => r.id === o.changing)
        if (row?.status === 'Review') return step(s, { type: 'yes' })
        return set(shut(o), [{ kind: 'focus' }])
      }
    case 'changed': // their change, to the row they chose or to the whole: closed while the session answers it
      if (e.noes) return o.changed ? same_ : set({ changed: e.text, changing: '', typed: '', help: false, given: false, aside: false, ...(e.over ? { over: true as const } : {}) })
      return o.aside || o.writing || wordsWait(o) ? same_ : { state: { ...s, open: { ...unsent(o), changed: e.text, changing: '', typed: '', help: false, given: false, refused: [] } }, effects: [] }
    case 'over':
      if (e.id !== o.id || !turnedDown(o)) return same_
      if (o.over) return after(s, [], false) // told with the noes themselves, so the session is told no more of it
      if (!e.left) return set({ refused: declinedOf(o) })
      return refusedIn(s) && !o.changed ? after(s, [], true) : same_
    case 'reopen':
      return o.changed && !wordsWait(o) ? { state: { ...s, open: reopened(o) }, effects: [] } : same_
    case 'checked':
      return o.changed && isAsk(o.proposal) && !wordsWait(o) ? set({ changed: '' }) : same_
    case 'spoke':
      return isAsk(o.proposal) ? same_ : set({ said: e.mark })
    case 'withdrawn':
      if (e.id !== o.id || !withdrawable(o, e.mark)) return same_
      return isWriting(o) ? set({ drop: e.mark }, [{ kind: 'dropping', id: o.id }]) : after(s, [{ kind: 'withdrawn', id: o.id }], true)
  }
  if (o.writing && e.type === 'no' && !o.changed) { // right after their OK: a no where they stood, and that OK taken back
    const back = stepped({ ...s, open: { ...o, ...o.from, writing: false, again: true } }, e)
    return back.effects.length ? back : same_
  }
  if (o.writing || o.changed) return same_ // nothing else changes under the writer or their change
  const stops = stopsOf(o)
  const rows = rowsOf(o)
  const row = rows.find(r => r.id === o.cursor) ?? groupRows(o).find(r => r.id === o.cursor) // a check's row too
  const ring: Effect[] = [{ kind: 'focus' }]
  // a row answered: the cursor to the next under review after it in the group's own order, else to OK in Decide, else
  // it stays
  const onward = (answer: Partial<Open>, from: string): Step => {
    const next = { ...o, ...answer, changing: '', typed: '' }
    const later = stopsOf(next).slice(stopsOf(next).indexOf(from) + 1)
    const review = new Set(toReview(next).map(r => r.id))
    // the last question answered: OK is under the plan's tasks, so none is approved that was not on screen
    if (!review.size && !noesOf(next).length && groupOf(next) === 'decide' && groupRows(next, 'work').length)
      return set({ ...answer, changing: '', typed: '', group: 'work', cursor: 'ok', details: '' }, ring)
    return set({ ...answer, changing: '', typed: '', cursor: later.find(id => review.has(id)) ?? (later.includes('ok') ? 'ok' : from), details: '' }, ring)
  }
  switch (e.type) {
    case 'move': { // round again at either end, so no move takes the keyboard out of the picker
      const at = Math.max(0, stops.indexOf(o.cursor))
      return set({ cursor: stops[(at + e.by + stops.length) % stops.length] ?? o.cursor, changing: '', typed: '', lastLens: false }, ring)
    }
    case 'go':
      return stops.includes(e.stop) ? set({ cursor: e.stop, changing: '', typed: '', lastLens: false }, ring) : same_
    case 'focus': // the ring moved to a stop of its own; off the line, it closes, nothing sent
      return stops.includes(e.stop) ? set({ cursor: e.stop, changing: '', typed: '', lastLens: !!o.lastLens && e.stop === o.cursor }) : same_
    case 'yes': {
      if (!row) return same_
      const declined = declinedOf(o).filter(id => id !== row.id) // a no is taken back, and where the row asks, y answers it
      const asks = rowsOf({ ...o, declined }).some(r => r.id === row.id && r.status === 'Review')
      if (asks) return onward({ declined, answered: [...o.answered, row.id] }, row.id)
      return row.status === 'No' ? set({ declined }, ring) : same_
    }
    case 'press': { // on a row: its line opens under it, with the keyboard in it
      const at = e.stop && stops.includes(e.stop) ? e.stop : o.cursor
      if (at === 'ok') return isOffered(o) ? step(s, { type: 'approve' }) : same_ // with rows still to answer, it says how many
      if (!stops.includes(at)) return same_
      if (groupOf(o) === 'lenses') return step({ ...s, open: { ...o, cursor: at } }, { type: 'tick' })
      return set({ cursor: at, changing: at, typed: '', help: false }, [{ kind: 'focus', key: INPUT }])
    }
    case 'group': { // the group shown, the cursor on its first row to answer, else its first row, else OK; a group
      // that holds nothing is not in the bar, and its digit does nothing
      if (!groupsOf(o).includes(e.to)) return same_
      const shown = { ...o, group: e.to }
      return set({ group: e.to, cursor: firstCursor(shown), details: '', changing: '', typed: '', lastLens: false }, ring)
    }
    case 'details': // a row's details
      return stops.includes(o.cursor) && o.cursor !== 'ok' ? set({ details: o.details === o.cursor ? '' : o.cursor }, ring) : same_
    case 'help': { // none for steps asked about: it tells of a plan, and the last line holds each key they take
      if (isAsk(o.proposal)) return same_
      // in a short pane h turns to the next page of it, and closes it after the last
      const next = o.help ? (o.helpAt ?? 0) + 1 : 0
      return set(o.help && next < (e.pages ?? 1) ? { helpAt: next } : { help: !o.help, helpAt: 0 }, ring)
    }
    case 'tick': { // the last one ticked stays, as a plan with none would read as one with nothing to look for
      const lens = groupOf(o) === 'lenses' ? row?.lens : undefined
      const lenses = (o.lenses ?? []).map(l => (l.name === lens ? { ...l, on: !l.on } : l))
      if (!lens) return same_
      return lensesOn(lenses).length ? set({ lenses, lensed: true, lastLens: false, given: false }, ring) : set({ lastLens: true }, ring)
    }
    case 'no': { // n: no to the row under the cursor, any but what was found; OK then sends the noes back, and one kept is taken back
      if (!row || row.lens || groupOf(o) === 'found' || row.status === 'No') return same_
      const declined = [...declinedOf(o), row.id]
      return isAnswer(row) ? onward({ declined, given: false }, row.id) : set({ declined, given: false }, ring) // a no there is an answer too
    }
    case 'approve':
      // from any group: Decide is shown, its OK saying the plan is being written, and any refusal under it; never
      // while their change line holds words, which they have not sent
      if (o.changing && o.typed.trim()) return same_
      if (o.given) return same_ // given already, and asked again until it is written
      if (noesOf(o).length) return o.sends ? same_ : isWriting(o) ? set({ sends: 'noes' }) : { state: s, effects: [declining(o)] } // nothing built
      return isOffered(o) ? { state: { ...s, open: { ...o, ...writing(o), failed: '', group: 'decide', cursor: 'ok', details: '', changing: '', typed: '' } }, effects: [{ kind: 'approve', id: o.id, args: approveArgs(o) }] } : same_
  }
  return same_
}

// Whether the session may withdraw the open one: where it gives, whole, the newest message the person sent since it
// opened, and they did nothing in it since. So no part of a message is leave to drop it, nor one from before another of
// theirs, their OK or an answer; and never the steps asked about, which are no plan of its own. What the message means
// no code can tell: that it asks for this is the session's own word (`asks_to_drop`).
export const withdrawable = (o: Open, mark: string): boolean => !isAsk(o.proposal) && !!o.said && o.said === mark

// The event a key typed in the pane is, heard before any Button: each key of the picker's is taken wherever it holds
// the keys, also where it does nothing, so none falls through to the host's prompt, every key after it with
// it. In the change line each is a letter of their words, and a key that is none of the picker's starts a line at the
// prompt: null. An o straight after another key is a word they type, as «you», and never their OK, less than
// TYPING_MS since the last key.
export const TYPING_MS = 400
const KEYS: Record<string, Event> = { y: { type: 'yes' }, n: { type: 'no' }, d: { type: 'details' }, h: { type: 'help' }, o: { type: 'approve' } }
export const paneKey = (s: Picker, key: string, since = Infinity): Event | null => {
  const o = s.open, k = key.toLowerCase()
  if (!o || o.aside || o.changed || o.changing) return null
  const digit = /^[1-5]$/.test(k)
  const at = digit ? groupsOf(o)[Number(k) - 1] : undefined
  const space = (k === ' ' || k === 'space') && groupOf(o) === 'lenses' // elsewhere it starts a line at the prompt
  if (!(k in KEYS) && !digit && !space) return null
  if ((o.writing && k !== 'n') || (o.help && k !== 'h') || (k === 'o' && since < TYPING_MS)) return { type: 'none' }
  return KEYS[k] ?? (space ? { type: 'tick' } : at ? { type: 'group', to: at } : { type: 'none' })
}

// What the session is told beside the person's approval, in their voice: each question they said yes to, under its
// number in the picker, without the picker's own words around it, as their plan numbers their rows. A yes to Git
// filters, or to a lens asked once in a plan approved elsewhere, is not among them: the approval carries it out. Nor is
// a row whose line the approval's own sentence, `said`, holds: it is told once.
export const answersTold = (o: Open, said = ''): string[] => {
  const above = new Set(said.split('\n').map(numbered))
  const yes = yesLines(o).filter(line => !above.has(numbered(line)) && !above.has(numbered(line).replace(/^\d+ /, number => number + LABELS.extra)))
  return yes.length ? [LABELS.answeredYes, ...yes] : []
}
const numbered = (line: string) => line.replace(/^ {2}(\d+[a-z]?) +/, '$1 ')
const yesLines = (o: Open): string[] => {
  return rowsOf(o).filter(r => r.status === 'Yes' && !isAnswer(r))
    .flatMap(r => (r.leave ? r.leave.map(each => `      ${LABELS.leftOut}${each}`) : [r.stood ? amendedYes(o, r) : numberedYes(r)]))
}
// A check changed: the row it checks, then the command that checks it now.
const amendedYes = (o: Open, r: RowView): string =>
  `      ${r.own} · ${LABELS.detailCommand}${shown(changesOf(o.proposal)[Number(r.id.slice(1))]!.command)}`
// What an approval sends: its own sentence, then each other thing they said yes to. An ask and a close go as the answers
// they are, which that sentence holds whole.
export const approvedText = (o: Open, said: string): string =>
  inOneColumn(isAsk(o.proposal) || o.proposal.kind === 'close' ? said : [said, ...answersTold(o, said)].join('\n'))
// An approval's lists as one: the words of every line start past the widest number of the message, as 10 or 1a, and so
// do the lines with no number, whose words may begin with one.
const LISTED = /^(?: {2}(\d+[a-z]?) +| {6})(?=\S)/
export const inOneColumn = (text: string): string => {
  const lines = text.split('\n')
  const width = Math.max(...lines.map(line => LISTED.exec(line)?.[1]?.length ?? 0))
  return lines.map(line => line.replace(LISTED, (_, number: string = '') => `  ${number.padEnd(width)}  `)).join('\n')
}
// A row's words with the question under them, where one says nothing alone.
const whole = (r: RowView): string => `${bare(r)} ${r.notes[0]}`
const NUMBERED = /^\s*(\d+[a-z]?)\s+([\s\S]*)$/
const numberedYes = (r: RowView): string => {
  if (r.later) return `      ${LABELS.leftOut}${r.later}` // nothing planned for it, left for later
  const [, number, text] = (r.id.startsWith('c') && NUMBERED.exec(r.text)) || ['', '', r.text]
  // work with no check with its question, a row by its question where it has one, and a risk in their voice
  const said = r.read ? `${r.own} ${r.notes[0]}` : r.notes[0] ?? `${r.risk ? LABELS.risk : ''}${r.own ?? text}`
  return `  ${number.padEnd(4)}${said.trim()}`
}

// The picker as it stands, in one line: the proposal it holds, whether it is set aside or closed while the session
// answers their change, and those waiting behind it; nothing where it holds none.
export const pickerLine = (s: Picker): string => {
  const [first, ...rest] = held(s)
  if (!s.open || !first) return ''
  const behind = rest.length ? ` · ${LABELS.pickerWaiting} ${rest.join(', ')}` : ''
  const how = underWriter(s) ? LABELS.writing : s.open.over ? LABELS.counts.open : s.open.changed ? LABELS.pickerChanged : s.open.aside ? LABELS.pickerAside : LABELS.counts.open
  return `${LABELS.pickerHolds} ${first} · ${how}${behind}`
}
// The proposals the picker holds, open or waiting: none of them is approved. The steps it asks about by itself are none,
// nor is one whose every new row they turned down, which leaves as their noes go out.
export const held = (s: Picker): string[] => [...(s.open && !isAsk(s.open.proposal) && !s.open.over ? [s.open.id] : []), ...s.waiting.filter(w => !isAsk(w)).map(w => w.id)]
// The ask the picker holds, open or waiting; '' where it holds none.
export const askHeld = (s: Picker): string => (s.open && isAsk(s.open.proposal) ? s.open.id : s.waiting.find(isAsk)?.id ?? '')
// What the session is told at its next prompt: each proposal closed with nothing written or dropped since, and how
// the picker stands; while it holds one, that nothing of it is approved, what to build toward it (nothing), and
// what a message of the person's that answers it means; or, while their OK is being written, that nobody knows yet. Nothing where this session's picker never held a proposal,
// and of the picker itself nothing where it holds none.
// `theirs`, beside a message of the person's own: a plan closed by esc is then told with what a change is sorted by, as
// their message may be one; beside any other message, as a notice of the host's, it would be read for nothing.
export const pickerTold = (s: Picker, theirs = false): string[] =>
  s.ever ? [...s.told, ...(held(s).length ? [`${LABELS.pickerNow} ${pickerLine(s)}`, underWriter(s) ? LABELS.unknownTold : LABELS.unapprovedTold] : []),
    ...(theirs && s.open?.aside && !underWriter(s) ? sortedAgain(s.open) : [])] : []
// What the session is told beside their change: to the row they chose in the pane or to the whole proposal, and what to do
// with it. A line they send at the host's prompt is a change to the whole, `whole`.
// The change OK sends where rows are marked no: the lead, then each row they said no to, quoted, in their order.
export const declineText = (o: Open): string =>
  [LABELS.noTo, ...[...rowsOf(o), ...groupRows(o, 'checks')].filter(r => r.status === 'No' && !isAnswer(r))
    .flatMap(r => (r.leave ? r.leave.map(each => `${LABELS.leftOut}${each}`) : [r.later || r.read ? whole(r) : r.own ?? bare(r)])).map(each => `«${each}»`)].join('\n')
export const changeTold = (o: Open, whole = false): string[] => {
  const row = whole ? undefined : groupRows(o).find(r => r.id === o.changing)
  // on a step asked about: which one, and what keeps it from passing
  if (row?.told) return [`${LABELS.pickerNow} ${LABELS.row} “${bare(row)}” · ${row.told.join(' · ')}`]
  // what its heading says of it in the picker goes with its words, as the session sees no heading
  const kind = row?.risk ? LABELS.risk : row?.leave ? LABELS.leftOut : ''
  const to = row ? `${o.id}, ${LABELS.row} “${row.text.replace(/^\s*(?:\d+[a-z]?\s+)?/, lead => `${lead}${kind}`)}”` : o.id
  return [`${LABELS.change} ${to}`, LABELS.changeTold, ...sortedAgain(o)]
}
// What a change to a plan is sorted by, as its request was before it: the request again with the sieve under it, sent
// beside the message itself, so the agent need not ask for it by a call of its own.
const sortedAgain = (o: Open): string[] => (o.sieve ? [o.sieve] : [])
