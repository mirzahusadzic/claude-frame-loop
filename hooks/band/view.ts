// What the picker shows in its pane, as plain data: (open proposal, width) -> screen. The shell draws each line as one
// row, each stop's lines as one Button of the host's, which its ring walks; where the whole is taller than the pane's
// body, `fit` keeps the header and the last line and windows the rest around the cursor. Every state is told by words
// and glyphs alone; a tone only repeats them (`plain` is the screen with every tone taken away).
import type { Change, Found, Group, Hold, Item, Lens, Open, Proposal } from '../../types'
import { cells, cellsOf, chars, padTo, tailIn } from './cells'
import { DOCUMENTS, isAsk, lensesOn, plainOf, SCOPE } from './frameloop'
import { LABELS, many } from './labels'

// A text from a file, made harmless: one row whatever it holds. A line break is shown as a mark in
// the row, never as a row of its own, and a control or direction character as a replacement mark,
// so no proposal can draw a line that looks like the band's.
export const shown = (x: string) =>
  x
    .replace(/\r\n|[\n\r\u0085\u2028\u2029]/g, ' ⏎ ')
    .replace(/\t/g, ' ')
    .replace(/[\u0000-\u001f\u007f-\u009f\u00ad\u034f\u061c\u115f\u1160\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2069\u3164\ufeff\uffa0\ufff9-\ufffb\u{e0000}-\u{e007f}\u{e0100}-\u{e01ef}]|(?<![^\u0000-\u007f\ufe00-\ufe0f])[\ufe00-\ufe0f]/gu, '\ufffd')

// Text of several lines, each line made safe to draw as `shown` makes it, the lines kept apart: an alert the hooks
// wrote in lines is drawn a row a line, never run together with a mark between them.
export const shownLines = (x: string) => x.split(/\r\n|\r|\n/).map(shown).join('\n')

// Words that already ask, ending in a question mark, take no question of the picker's after them.
export const withAsk = (said: string, end: string): string => (said.trimEnd().endsWith('?') ? said : `${stopped(said)} ${end}`)
// Words with a stop at their end, as a step's or a check's may come without one and its question follows on the line.
const stopped = (said: string): string => (/[.!?:…。！？][»”"')\]]*\s*$/.test(said) ? said : `${said.trimEnd()}.`)
// A reason's words, which may hold the separator of the tool's own lines, drawn with a dash in its place.
export const unseparated = (said: string): string => said.split(' · ').join(' - ')

// accent: what needs the person (the cursor, a row under review, what is left to review); dim: a shade quieter.
export type Tone = 'accent' | 'dim' | 'bold' | 'tab' // `tab`: bold on a background, the tab shown
export type Seg = { text: string; tone?: Tone; cursor?: true }
export type LineKind =
  | 'head' | 'unapproved' | 'reason' | 'blank' | 'gap' | 'row' | 'note' | 'detail'
  | 'input' | 'typed' | 'ok' | 'writer' | 'more' | 'groups' | 'heading' | 'lens'
// A key of the last line: those with a hotkey the shell draws as the host's Buttons, the rest as text.
export type Key = { key: string; means: string; hotkey?: string }

// One row of the list: its words, its status at the right edge, its notes, and its details. `hang`, where a row's later
// lines begin under a word of its first other than its first: the cells before that word. `before`: a question the
// person already said yes to in the plan they approved, a risk they took among them, answered yes as the picker opens.
export type Status = '' | 'Review' | 'Yes' | 'No'
// `risk`: an unknown the person takes on by approving, answered yes as any question. `files`: in Found, the files an
// item rests on, drawn at the right.
export type RowView = {
  id: string; text: string; status: Status; notes: string[]; details: string[]; hang?: number; before?: boolean; risk?: true; files?: string[]
  leave?: string[] // the rows a plan leaves out, all of them behind its one question
  filters?: string[] // the Git filters behind the one question whether they may run: a no answers it, and builds
  elsewhere?: true // the question of a lens asked once in a plan approved elsewhere: a no answers it, and builds
  split?: true // the row that asks to split a step too large to review
  read?: true // work with no check, asked whether reading the change is enough for it
  later?: string // what the person asked for that nothing here is planned for, left for later at their yes
  own?: string // its own words, where the picker puts words of its own around them: what a yes or a no to it tells
  lens?: string // the lens this row ticks, by its name
  of?: string // the words of the row a question of the session's own is about: two may be asked in the same words
  told?: string[] // what keeps a step the picker asks about by itself from passing, above its question: a no answers it
  stood?: string[] // of a check an amend changes, what it gave, the command in its place and why, above its question
  atEnd?: true // a row nothing can check, asked about by itself once all else of its plan is settled
}

const LEAVES = 4 // the rows left out that stand under their question; past them, how many more
const isOn = (o: Open) => o.check === 'on'
// Whether a task's words stand whole in the person's request, compared as typed: in any case, spaces run together,
// with no stop at the end, as the ledger spares their own words (`ledger._plain`).
const quotes = (asked: string, words: string): boolean => !!plainOf(words) && plainOf(asked).includes(plainOf(words))
// Whether a thing found is the person's own words: said by them, and whole in their request where the plan keeps it.
const theirs = (p: Proposal, f: Found) => f.declared && (p.asked === undefined || quotes(p.asked, f.words))
// The rows the person said no to, with n: none in a state from before n was a key.
export const declinedOf = (o: Open): string[] => o.declined ?? []
// Those OK sends back as their change: every no but the one to Git filters or to a lens asked once in a plan approved
// elsewhere, each of which is their answer and builds the plan, or to a step the picker asks about by itself.
export const noesOf = (o: Open): string[] => (isAsk(o.proposal) ? [] : declinedOf(o).filter(id => id !== 'g0' && id !== 'e0'))
// Whether their noes leave nothing new in it, so nothing of it is left to approve: each task, step, part and check that
// the plan of the frame does not hold, and the rows it would leave out, turned down by its own row, by the step's or by
// that of each task the step is for. A risk alone builds nothing, and a new plan's path rule guards its own work alone.
// A no to what they approved before, to leaving out words of theirs or to how a row is checked is a wish, and so is a
// tick of theirs on a lens: with one of those it is never turned down whole.
export const turnedDown = (o: Open): boolean => {
  const p = o.proposal, noes = new Set(noesOf(o)), had = o.revision?.stands
  if (!noes.size || o.lensed) return false
  if (p.amend) return changesOf(p).every((_, n) => noes.has(`c${n}`))
  if (p.split) return noes.has('s0')
  const no = (n: number) => noes.has(`c${n}`) || noes.has(`w${n}`)
  // a task that stands is asked about only where the plan would close it, which is a change too
  const hasItem = (n: number) => !!had?.items.includes(n) && !(p.items[n]!.owner === 'parts' && p.items[n]!.ask)
  const hasPart = (n: number, j: number) => !!had?.parts.some(([a, b]) => a === n && b === j)
  const wish = p.found.some((_, i) => noes.has(`y${i}`)) || p.holds.some((_, i) => noes.has(`h${i}`) && !!had?.holds.includes(i))
    || p.items.some((it, n) => (no(n) && hasItem(n)) || it.parts.some((part, j) => noes.has(`c${n}p${j}`) && (part.kind === 'read' || hasPart(n, j))))
  if (wish) return false
  const tasks = new Map(p.items.flatMap((it, n) => (it.owner === 'parts' ? [[it.lid, n] as const] : [])))
  const down = p.items.map((it, n) => {
    const of = it.owner === 'parts' ? [] : it.under.flatMap(id => tasks.get(id) ?? [])
    return no(n) || (of.length > 0 && of.every(no))
  })
  const ofPart = (n: number, j: number) => down[n]! || noes.has(`c${n}p${j}`) || p.items[n]!.parts[j]!.kind === 'risk'
  const ofHold = (i: number) => noes.has(`h${i}`)
    || (p.holds[i]!.piece ? p.items.some((it, n) => down[n] && it.words === p.holds[i]!.piece) : !o.revision)
  // a step goes with its rows and checks, each new where the step is
  return p.items.every((it, n) => (it.owner !== 'parts' || hasItem(n) || down[n]!) && it.parts.every((_, j) => hasPart(n, j) || ofPart(n, j)))
    && p.holds.every((_, i) => had?.holds.includes(i) || ofHold(i))
    && (!o.leaves?.length || noes.has('l0'))
}
// The checks an amend changes: none in a state from before one could hold several, which its next look draws anew.
export const changesOf = (p: Proposal): Change[] => p.amend?.changes ?? []
// Whether a no to the row is an answer, which the approval carries out and the session is not told.
export const isAnswer = (r: RowView) => !!r.filters || !!r.elsewhere || !!r.told

// A proposal of pieces as the person reads it: each task they asked for, numbered; under it, each piece of the work
// that rests on it, in the order of work, with its parts and commands under its details,
// then each question a part of its pieces puts to them, an extra among them, on one line each, numbered after its
// task; then each piece that rests on nothing they asked for, as extra, with its own;
// and one row for every check. Every row says what it is first. Nothing here was checked before approval, so a row
// asks only its question: the pieces are read once each, as they are done.
export const rowsOf = (o: Open): RowView[] => {
  const p = o.proposal
  // a row's later lines hang under the first word after what it says it is, as a list's do under its first word
  const row = (id: string, text: string, notes: string[], details: string[], asks = false, before = false): RowView => {
    const status: Status = declinedOf(o).includes(id) ? 'No' : asks || notes.length ? (o.answered.includes(id) ? 'Yes' : 'Review') : ''
    const label = text.indexOf(': ') < 0 ? -1 : cells(text.slice(0, text.indexOf(': ')))
    const lead = cells(/^\s*(?:\d+[a-z]?\s+)?/.exec(text)?.[0] ?? '') // a row's number, or a piece's indent
    return { id, text, status, notes, details, hang: label >= 0 && label < 24 ? label + 2 : Math.max(2, lead), ...(before ? { before } : {}) }
  }
  // an amend: a row a check it changes, by the words of the row checked, and under it what that check gave, the command
  // that takes its place and why, then its own question; so anything of it changed is another answer (`answerKey`)
  if (p.amend) {
    return changesOf(p).map((c, n) => ({
      ...row(`c${n}`, `${n + 1}  ${shown(c.words)}`, [shown(c.ask)], []), own: shown(c.words),
      stood: [...c.was, `${LABELS.detailCommand}${c.command}`, c.why].map(shown),
    }))
  }
  // each part in its words, which are what its review is asked, never the ledger's labels
  const linesOf = (it: Item): string[] => [
    ...it.parts.map(part => `${LABELS.partLead}${shown(part.words)}`),
    ...p.holds.filter(h => h.byCommand && h.piece === it.words).map(h => `${LABELS.partLead}${LABELS.detailCommand}${shown(h.words)} · ${shown(h.detail)}`),
  ]
  // the steps the picker asks about by itself: each with what keeps it from passing and its one question, and under its
  // details the task it serves, its parts and its commands
  if (p.asks) {
    return p.items.map((it, n) => ({
      ...row(`c${n}`, `${n + 1}  ${shown(it.words)}`, [shown(it.ask)], [...(p.asks![n]?.of ? [shown(p.asks![n]!.of)] : []), ...linesOf(it)]),
      told: (p.asks![n]?.told ?? []).map(shown), own: shown(it.words), ...(p.asks![n]?.atEnd ? { atEnd: true as const } : {}),
    }))
  }
  const pieces: { it: Item; n: number }[] = []
  const tasks: { it: Item; n: number }[] = []
  p.items.forEach((it, n) => (it.owner === 'parts' ? tasks : pieces).push({ it, n }))
  // one line a question, its kind first: the session's own question, or the part and what is asked of it
  const said = (part: Item['parts'][number], extra = false): string =>
    part.kind === 'question' ? shown(part.ask)
      : part.kind === 'read' ? `${extra ? LABELS.extra : ''}${shown(part.words)}` // its question stands under it
      : part.kind === 'open' ? `${LABELS.atEnd}${withAsk(shown(part.words), LABELS.isOk)}`
        : part.kind === 'risk' ? withAsk(shown(part.words), LABELS.isOk) // its heading says it is one
        : `${LABELS.extra}${withAsk(shown(part.words), LABELS.keepIt)}`
  const lids = new Set(tasks.map(e => e.it.lid))
  const questions = pieces.flatMap(e => e.it.parts.flatMap((part, j) => (part.ask
    ? [{ to: lids.has(part.under) ? part.under : e.it.under.find(id => lids.has(id)) ?? '', n: e.n, j, part }]
    : [])))
  const piecesByTask = new Map<string, typeof pieces>()
  for (const e of pieces) for (const id of new Set(e.it.under)) {
    const mine = piecesByTask.get(id)
    if (mine) mine.push(e)
    else piecesByTask.set(id, [e])
  }
  const questionsByTask = new Map<string, typeof questions>()
  const questionsByPiece = new Map<number, typeof questions>()
  for (const q of questions) {
    const task = questionsByTask.get(q.to)
    if (task) task.push(q)
    else questionsByTask.set(q.to, [q])
    if (!q.to) {
      const piece = questionsByPiece.get(q.n)
      if (piece) piece.push(q)
      else questionsByPiece.set(q.n, [q])
    }
  }
  const letter = (k: number) => String.fromCharCode(97 + k)
  const rows: RowView[] = []
  let k = 0
  const under = (number: number, mine: typeof questions, alone = false) =>
    mine.map((q, i) => ({
      ...row(`c${q.n}p${q.j}`, `${alone ? number : `   ${number}${letter(i)}`}  ${said(q.part, !q.part.under && p.items[q.n]!.under.length > 0)}`, q.part.kind === 'read' ? [shown(q.part.ask)] : [], [], true,
        ['question', 'read', 'risk'].includes(q.part.kind) && (o.settled ?? []).includes(`${q.part.words}\n${q.part.ask}`)),
      ...(q.part.kind === 'risk' ? { risk: true as const } : {}),
      ...(q.part.kind === 'read' ? { read: true as const } : {}),
      ...(q.part.kind === 'question' ? { of: shown(q.part.words) } : { own: shown(q.part.words) }),
    }))
  // each piece a row of its own under the first task it rests on, in the order of work, its words indented under the
  // task's, its parts and commands under its details; a piece that rests on several tasks is drawn once
  const drawn = new Set<number>()
  for (const { it, n } of tasks) {
    k += 1
    const mine = (piecesByTask.get(it.lid) ?? []).filter(e => !drawn.has(e.n))
    piecesByTask.delete(it.lid)
    const notes = it.ask ? [shown(it.ask)] : []
    // OK alone approves a task, in whoever's words it stands, as each is on screen above it (`onward`). Only a plan that
    // answers no message of theirs asks about each, «… OK?», since none of its tasks was asked for
    const asks = p.kind === 'piece' && !notes.length && p.asked === ''
    rows.push({ ...row(`c${n}`, `${k}  ${asks ? withAsk(shown(it.words), LABELS.isOk) : shown(it.words)}`, notes, [], asks), own: shown(it.words) })
    for (const e of mine) {
      drawn.add(e.n)
      rows.push(row(`w${e.n}`, `     ${shown(e.it.words)}`, [], linesOf(e.it)))
    }
    rows.push(...under(k, questionsByTask.get(it.lid) ?? []))
  }
  // what rests on nothing they asked for; a risk alone, no work to keep or leave out, comes last with its one question
  const risky = (e: { it: Item }) => p.kind === 'piece' && e.it.parts.length > 0 && e.it.parts.every(part => part.kind === 'risk')
    && !p.holds.some(h => h.piece === e.it.words)
  const beyond = pieces.filter(e => !e.it.under.some(id => lids.has(id)))
  for (const e of [...beyond.filter(e => !risky(e)), ...beyond.filter(risky)]) {
    k += 1
    const mine = questionsByPiece.get(e.n) ?? []
    if (risky(e)) {
      rows.push(...under(k, mine, mine.length === 1))
      continue
    }
    // kept or not; in a close that names it, the close's own question under it, as a task's is
    const closing = p.kind === 'close' && e.it.ask ? [shown(e.it.ask)] : []
    // a row of a step a close names is no extra of its own, nor is a piece of a task, its task not in the close
    const mark = e.it.narrows || (p.kind === 'close' && e.it.under.length) ? '' : LABELS.extra
    const kept = p.kind === 'take' // taken on as it stands: an extra the other tool kept is asked nothing again
    const text = `${k}  ${mark}${closing.length || kept ? shown(e.it.words) : `${stopped(shown(e.it.words))} ${LABELS.keepIt}`}`
    rows.push({ ...row(`c${e.n}`, text, closing, linesOf(e.it), !closing.length && !kept), own: shown(e.it.words) })
    rows.push(...under(k, mine))
  }
  // what the session found: under the details of each row resting on it; and what the person said that became no
  // task, nothing resting on it, a row each, asking whether to leave it out. Found holds every one, and Checks every
  // check
  const byId = new Map(p.found.map(f => [f.lid, f]))
  const lineOf = (f: Found) => `${theirs(p, f) ? LABELS.yourWords : LABELS.found}${shown(f.words)}`
  for (const r of rows) {
    const it = /^[cw](\d+)$/.exec(r.id) ? p.items[Number(r.id.slice(1))] : undefined
    const on = (it?.on ?? []).map(id => byId.get(id)).filter((f): f is Found => !!f)
    if (on.length) r.details = [...r.details, ...on.map(lineOf)] // under d: Found holds each
  }
  p.found.forEach((f, i) => {
    if (f.declared && !f.rested) rows.push({ ...row(`y${i}`, `${theirs(p, f) ? LABELS.yourWords : ''}${shown(f.words)}`, [LABELS.noTask], []), later: shown(f.words) })
  })
  // a step too large to review, split into the smaller ones laid out here
  if (p.split) rows.push({ ...row('s0', LABELS.splitStep.replace('{words}', shown(p.split)), [], [], true), split: true as const })
  // the rows it leaves out, as `show` read them: one question for them all, answered yes like any the person takes on,
  // the first of them under it with how many more, which d shows under those
  const leave = (o.leaves ?? []).map(shown)
  if (leave.length) {
    const more = leave.length - LEAVES
    const text = leave.length > 1 ? LABELS.leftOutRows.replace('{n}', String(leave.length)) : leave[0]!
    const notes = leave.length > 1 ? [...leave.slice(0, LEAVES), ...(more > 0 ? [`${LABELS.cutMore}${more}`] : [])] : []
    rows.push({ ...row('l0', withAsk(text, LABELS.isOk), notes, leave.slice(LEAVES), true), leave })
  }
  // Git filters the person never answered for: whether they may run, each with what it runs under d
  const filters = (o.filters ?? []).map(shown)
  if (filters.length) rows.push({ ...row('g0', LABELS.gitFilters, [], filters, true), filters })
  // a plan approved elsewhere: whether each lens asked once a step may look here, as nobody here knows who looked there
  const looks = o.ticked?.elsewhere ? lensesOn(o.lenses).filter(l => l.once) : []
  if (looks.length) rows.push({ ...row('e0', withAsk(o.ticked!.elsewhere!.replace('{lenses}', namesOf(looks)), LABELS.isOk), [], [], true), elsewhere: true as const })
  return rows
}
// What a contract joins: its provider, then the pieces that use it.
const joined = (h: Hold) => `«${shown(h.joins!.provider)}»${LABELS.contractTo}${h.joins!.dependents.map(d => `«${shown(d)}»`).join(', ')}`
// A check as Checks compares it with the one the plan held before: what a contract joins, then its command or paths.
const checkText = (h: Hold) => (h.joins ? `${joined(h)} · ${shown(h.detail)}` : shown(h.detail))
// In a plan laid out again, a check the plan held before in the same words: kept as it was, or the check it replaces,
// the next in those words that the plan no longer runs, since two checks in the same words may each run their own.
const beforeOf = (o: Open, h: Hold): string[] => {
  const like = (a: Hold) => (b: Hold) => checkText(a) === checkText(b) && a.byCommand === b.byCommand
  const old = (o.revision?.before ?? []).filter(b => b.words === h.words)
  const now = o.proposal.holds.filter(b => b.words === h.words)
  if (old.some(like(h))) return [LABELS.revision.kept.replace(/^./, first => first.toUpperCase())]
  const gone = old.filter(b => !now.some(like(b)))[now.filter(b => !old.some(like(b))).indexOf(h)]
  return gone ? [`${LABELS.revision.replaces}${checkText(gone)}`] : []
}
// A row as an answer is kept by: its words and its one question, so a yes stands where both stand unchanged, and the
// row a question of the session's own is about; for the rows left out, the plans open already and the Git filters,
// every one of them; and for a step the picker asks about by itself, what keeps it from passing.
export const answerKey = (r: RowView) => [r.text, ...(r.told ?? r.stood ?? []), ...(r.leave ?? r.filters ?? [r.notes[0] ?? '', ...(r.of ? [r.of] : [])])].join('\n')
// A row's words as they were given, without the number the picker drew before them, as only a task, an extra and the
// questions under one have: a number the words themselves begin with stays.
export const bare = (r: RowView): string => (r.id.startsWith('c') ? r.text.replace(/^\s*\d+[a-z]?\s{2}/, '') : r.text).trim()

// The picker's groups, in their order, each shown by its digit, 1 up to the tabs shown, as a terminal's numbered tabs,
// since the host gives a pane no left or right key. Decide opens first: only what the person must answer, and what
// they take on by approving.
export const GROUPS: readonly Group[] = ['decide', 'work', 'found', 'checks', 'lenses']
// The group shown: Decide where none was chosen, or where the one chosen holds nothing now.
export const groupOf = (o: Open): Group => (o.group && o.group !== 'decide' && groupRows(o, o.group).length ? o.group : 'decide')
// The heading a row of Decide stands under: a risk they take and the rows left out each their own, which they answer yes
// as any question, and every other question the first, in this order. The steps the picker asks about by itself stand
// before the rows it asks about at the end, which failed nothing.
const DECIDE = [LABELS.decideSteps, LABELS.decideAsks, LABELS.decideRisks, LABELS.decideLeaves] as const
const headingOf = (r: RowView): string =>
  (r.risk ? LABELS.decideRisks : r.leave ? LABELS.decideLeaves : r.told && !r.atEnd ? LABELS.decideSteps : LABELS.decideAsks)
// The group a proposal opens on: Decide where there is anything to answer, Work where there is not, so no plan is
// approved without a task seen.
export const firstGroup = (o: Open): Group => (groupRows(o, 'decide').some(r => r.status === 'Review') ? 'decide' : 'work')
// The rows of a group: in Decide each that asks; in Work each task and piece; in Found each thing the session found;
// in Checks each check, its command or paths under its details; in Lenses each lens with its tick, its name and what it
// asks, in a column each.
export const groupRows = (o: Open, g: Group = groupOf(o)): RowView[] => {
  const p = o.proposal
  if ((p.amend || isAsk(p)) && g !== 'decide') return [] // an amend is its rows in Decide, and so is each step asked about
  if (g === 'decide') {
    const asks = rowsOf(o).filter(r => r.status !== '')
    return DECIDE.flatMap(heading => asks.filter(r => headingOf(r) === heading))
  }
  if (g === 'work') return rowsOf(o).filter(r => /^[cw]\d+$/.test(r.id))
  const plain = (id: string, text: string, details: string[] = []): RowView => ({ id, text, status: '', notes: [], details, hang: 2 })
  if (g === 'lenses') {
    const all = o.lenses ?? []
    const scoped = all.some(l => l.name === SCOPE && l.on) // a lens reviewed as Scope is says so only beside it
    const wide = Math.max(0, ...all.map(l => cells(nameOf(l))))
    return all.map((l, i) => ({
      ...plain(`l${i}`, `${l.on ? LABELS.ticked : LABELS.unticked} ${nameOf(l)}${padTo(nameOf(l), wide)}   ${shown(l.asks)}`),
      lens: l.name, hang: cells(LABELS.ticked) + wide + 4, notes: [(reads(o) ? l.papers : l.by) ?? l.by, l.note].filter(said => said !== undefined).map(shown),
      details: [...(l.name === SCOPE || l.apart || scoped ? l.more ?? [] : []).map(shown), ...laterOf(o, l)],
    }))
  }
  if (g === 'found') { // no kind word, as the group says it, but for what the person said; the files under d whole
    return p.found.map((f, i) => ({
      ...plain(`f${i}`, `${theirs(p, f) ? LABELS.yourWords : ''}${shown(f.words)}`, f.paths.map(shown)),
      ...(f.paths.length ? { files: f.paths.map(shown) } : {}),
    }))
  }
  // a check takes a no too, as every row the plan would build does
  return p.holds.map((h, i) => ({ ...plain(`h${i}`, shown(h.words), [h.joins ? `${LABELS.detailContract}${joined(h)} · ${shown(h.detail)}`
    : `${h.byCommand ? LABELS.detailCommand : ''}${shown(h.detail)}`]), notes: beforeOf(o, h),
  ...(declinedOf(o).includes(`h${i}`) ? { status: 'No' as const } : {}) }))
}
// The model calls a finished step takes: one for all that goes to whoever reviews the plan's rows, and one more for each
// other reviewer of a lens ticked, two where one is asked once a step of some and at every version of others.
const callsFor = (lenses: Lens[]): number => new Set(lenses.map(l => (l.apart ? `${l.who}\n${!!l.once}` : ''))).size
export const callsOf = (o: Open): number => callsFor(lensesOn(o.lenses))
// What the ticks may take past that, a line each: the call more of a step that changes documents, where a lens that goes
// with the rows reads those apart from them; the whole plan's calls, and those of a step done again, which a reviewer
// asked once a step has no part in, in both the two of a plan's end where Scope is on, about its tasks and about what
// its work added. The plan's hold the steps one laid out again keeps as they stand: each not passed yet, as those it
// lists, and of each that passed the look a reviewer asked once has not had there; and its steps in other words bring
// that reviewer a look more, told last.
export const mostOf = (o: Open): string[] => {
  const on = lensesOn(o.lenses)
  const apart = reads(o) && on.some(l => l.name === SCOPE) && on.some(l => l.name !== SCOPE && !l.apart) ? 1 : 0
  const ends = on.some(l => l.name === SCOPE) ? 2 : 0
  const again = callsFor(on.filter(l => !l.once)) + apart + ends
  const { plan, papers, again: each, kept, looks, fresh } = o.ticked ?? {}
  const steps = groupCount(o, 'work') + Number(kept ?? 0)
  const calls = (callsOf(o) + apart) * steps + callsFor(on.filter(l => l.once)) * Number(looks ?? 0)
  const whole = calls && calls + ends
  return [...(apart && papers ? [papers] : []), ...(whole && plan ? [plan.replace('{n}', String(whole))] : []),
    ...(on.some(l => l.once) ? [each?.replace('{n}', String(again)), fresh].filter(said => said !== undefined) : [])]
}
// Whether the lenses ticked read what documents changed too.
const reads = (o: Open): boolean => (o.lenses ?? []).some(l => l.name === DOCUMENTS && l.on)
const namesOf = (lenses: Lens[]): string => lenses.map(nameOf).join(', ')
// Where a lens asked once a step has a reviewer who sees each later version for others ticked all the same, that it does.
const laterOf = (o: Open, l: Lens): string[] => {
  const also = l.once ? lensesOn(o.lenses).filter(x => !x.once && x.who !== undefined && x.who === l.who) : []
  return also.length && o.ticked?.later ? [o.ticked.later.replace('{lenses}', namesOf(also))] : []
}
// A lens by its name, as the row says it.
export const nameOf = (l: { name: string }): string => shown(`${l.name.charAt(0).toUpperCase()}${l.name.slice(1)}`)
// The number the bar gives a group: Decide what is left to answer, falling as the person answers; Work its pieces, an
// extra one among them; Lenses those ticked; the others their rows.
export const groupCount = (o: Open, g: Group): number =>
  g === 'decide' ? groupRows(o, g).filter(r => r.status === 'Review').length
    : g === 'work' ? groupRows(o, g).filter(r => r.id.startsWith('w') || r.text.includes(LABELS.extra)).length
      : g === 'lenses' ? lensesOn(o.lenses).length
        : groupRows(o, g).length
// The groups the bar holds, in their one order: Decide always, as OK stands there; each other only where it holds a row.
export const groupsOf = (o: Open): Group[] => GROUPS.filter(g => g === 'decide' || groupRows(o, g).length > 0)

// A path in `width` cells: whole where it fits; else cut from the left at a slash, the longest tail that fits, so the
// file's own name stays; the bare name cut only where it alone is too long, between its characters.
export const pathIn = (path: string, width: number): string => {
  if (cells(path) <= width) return path
  const tail = [...path.matchAll(/\//g)].map(m => `${LABELS.cutLeft}${path.slice(m.index)}`).find(t => cells(t) <= width)
  return tail ?? `${LABELS.cutLeft}${tailIn(path, Math.max(1, width - cells(LABELS.cutLeft)))}`
}
// Files in `width` cells, as Found draws them at the right: all where they fit, else the first and how many more,
// since a list is counted and never cut through (rule 2).
export const filesIn = (paths: string[], width: number): string => {
  const all = paths.join(', ')
  if (cells(all) <= width || paths.length === 1) return pathIn(all, width)
  const more = ` ${LABELS.cutMore}${paths.length - 1}`
  return `${pathIn(paths[0]!, width - cells(more))}${more}`
}

// The key of the line enter opens under the stop they chose.
export const INPUT = 'input'
// The stops the cursor moves between, in order: each row of the group shown, with its notes as one, then OK where it
// stands.
export const stopsOf = (o: Open): string[] => [...groupRows(o).map(r => r.id), ...(okShown(o) ? ['ok'] : [])]
export const toReview = (o: Open) => rowsOf(o).filter(r => r.status === 'Review')
// OK is offered once nothing is left to review.
export const isOffered = (o: Open) => !o.writing && !o.sends && (noesOf(o).length > 0 || (toReview(o).length === 0 && !o.tried?.late)) // or sends the noes
// Whether OK would be refused as the plans stand: it sends their noes all the same, and is asked again where pressed.
export const isFull = (o: Open) => !!o.full && noesOf(o).length === 0
// OK stands in Decide, and under the rows of every group once nothing is left to answer, so enter builds from there.
// And while what they sent waits for a write to end, or that write gave no answer in its time, as it says so.
export const okShown = (o: Open) => groupOf(o) === 'decide' || isOffered(o) || !!o.sends || !!o.tried?.late
// Where the cursor opens in the group shown: on its first row under review, else on its first row, else on OK.
export const firstCursor = (o: Open): string => {
  const rows = groupRows(o)
  return (rows.find(r => r.status === 'Review') ?? rows[0])?.id ?? 'ok'
}
// Where a proposal opens: on its first row to answer; where it asks nothing, on OK under its tasks, so one enter
// builds, and a row above it still opens its line.
export const openCursor = (o: Open): string => (isOffered(o) ? 'ok' : firstCursor(o))

// The picker is never wider than this, at the left of its pane, so a row's status word stays next to its words.
export const MAX_WIDTH = 110
// Wide punctuation that closes what comes before it, which no line begins with.
const CLOSES = '、。，．：；！？）」』】〕〉》'
// A wide character a line may break beside, as Chinese and Japanese break between any two; Korean breaks at its
// spaces, as Latin letters do.
const ideograph = (one: string) => cellsOf(one) === 2 && !/^[\u1100-\u11ff\u3130-\u318f\ua960-\ua97f\uac00-\ud7ff]/.test(one)
// Where a line may end in a text that does not fit: after a space, which the break takes, or beside an `ideograph`;
// as [where the line ends, where the next begins], the last that fits first.
const breaks = (x: string, width: number): [number, number] => {
  const all = chars(x)
  let used = 0
  let at = 0
  let found: [number, number] = [0, 0]
  for (const [i, one] of all.entries()) {
    const after = all[i - 1]
    const may = !!after && after !== ' ' && !CLOSES.includes(one) && (ideograph(one) || ideograph(after))
    if (one === ' ' && i > 0) found = [at, at + 1]
    else if (may) found = [at, at]
    used += cellsOf(one)
    if (used > width) return found[0] > 0 ? found : [Math.max(at, all[0]!.length), Math.max(at, all[0]!.length)]
    at += one.length
  }
  return [at, at]
}
// A text in lines of at most `w` cells, and `later` cells after the first, broken where `breaks` finds, else between
// two characters where the line ends; nothing else of it changes, so their own words stay as typed. A line holds one
// character at least, though it be wider than the line.
export const wrap = (x: string, w: number, later = w): string[] => {
  let width = Math.max(1, w)
  const out: string[] = []
  let rest = x
  while (cells(rest) > width) {
    const [end, next] = breaks(rest, width)
    out.push(rest.slice(0, end))
    rest = rest.slice(next)
    width = Math.max(1, later)
  }
  return [...out, rest]
}

// The one line that tells what the person approved, with the count the approval answered, which its sentence tells the
// agent too: a plan laid out again keeps tasks it does not list. A close says closed, and an amend lays out no task, so
// its line counts none.
export const closingOf = (o: Open, project: string, counted: string): string => {
  const count = o.proposal.amend || !counted ? '' : ` ${counted}`
  const base = shown(project) + (o.proposal.place ? `${LABELS.down}${shown(o.proposal.place)}` : '')
  return `${LABELS.name} · ${o.proposal.kind === 'close' ? LABELS.closed : LABELS.approved}${count}${base ? ` ${LABELS.in} ${base}` : ''}`
}
// The header, one line: the folder, with the place, and at the right the lenses ticked, by their names, which follow each
// tick; whole on lines of their own where the first has no room for them, and none where the plan offers none. Who reviews
// each and who gets the code are for the tab Lenses to say, as each may have a reviewer of its own. What is left to answer
// is the bar's number beside Decide, so the header counts nothing. Nothing is checked before approval, so it says only
// where the check is off: or, `onNext`, that the person switched it on and their next prompt takes it, as `show` answers
// off until then.
const headOf = (o: Open, base: string, w: number, onNext: boolean): ScreenLine[] => {
  const off = isOn(o) ? '' : ` · ${onNext ? LABELS.checkNext : LABELS.checkOff}`
  const left: Seg[] = [{ text: ' ' }, { text: LABELS.name, tone: 'bold' }, ...(base ? [{ text: ` · ${base}`, tone: 'dim' as const }] : []), ...(off ? [{ text: off }] : [])]
  const on = namesOf(lensesOn(o.lenses))
  if (!on) return [{ kind: 'head', segs: left }]
  const right: Seg[] = [{ text: LABELS.lensesOn, tone: 'dim' }, { text: on }]
  const gap = w - 1 - wide(left) - wide(right)
  if (gap >= APART) return [{ kind: 'head', segs: [...left, { text: ' '.repeat(gap) }, ...right] }]
  return [{ kind: 'head', segs: left }, ...wrap(right.map(x => x.text).join(''), w - 2).map((piece): ScreenLine => ({ kind: 'head', segs: [{ text: ` ${piece}` }] }))]
}
const APART = 3 // the fewest cells between a line's left and its right
const wide = (segs: Seg[]): number => segs.reduce((n, x) => n + cells(x.text), 0)
// For a plan laid out again: the tasks and commands it adds, revises and carries, each kind once, its naughts left out.
const countsOf = (o: Open): string => {
  const c = o.revision?.counts
  if (!c) return ''
  const r = LABELS.revision
  return ([['new', r.added], ['revised', r.revised], ['carried', r.kept]] as const).map(([key, label]) => {
    const [tasks, commands] = c[key]
    const said = [...(tasks ? [many(tasks, LABELS.tasks)] : []), ...(commands ? [many(commands, LABELS.commands)] : [])]
    return said.length ? `${said.join(` ${r.and} `)} ${label}` : ''
  }).filter(Boolean).join(' · ')
}

// The keys that apply at the cursor now, as the pane holding the keyboard takes them. `paged` where the list is taller
// than the pane.
const keysAt = (o: Open, paged: boolean): Key[] => {
  const close: Key[] = [{ key: LABELS.keys.esc, means: LABELS.keys.close }]
  const page: Key[] = paged ? [{ key: LABELS.keys.page, means: LABELS.keys.pageMeans }] : []
  const shown = groupsOf(o).length // the bar's own Buttons take the digits, one a tab shown
  const groups: Key[] = shown > 1 ? [{ key: LABELS.keys.groups.replace('{n}', String(shown)), means: LABELS.keys.groupsMeans }] : []
  // tab and the arrows move as everywhere, so the line leaves them to the help list and keeps one row at 81 columns
  // steps asked about have no list of keys: it tells of a plan, and the line holds every key they take
  const help: Key[] = isAsk(o.proposal) ? [] : [{ key: LABELS.keys.help, means: LABELS.keys.helpMeans, hotkey: LABELS.keys.help }]
  const tail: Key[] = [...page, ...groups, ...help, ...close]
  if (o.writing) return close
  const offered = isOffered(o) && !o.given && !isFull(o) // an OK kept needs no second press
  // with a row marked no, OK sends it back and builds nothing; and it saves the answers on steps asked about
  const does = isAsk(o.proposal) ? LABELS.keys.confirm : noesOf(o).length ? LABELS.keys.send : LABELS.keys.build
  const build: Key[] = offered ? [{ key: 'o', means: does, hotkey: 'o' }] : []
  if (o.cursor === 'ok') return [...build, ...(offered ? [{ key: LABELS.keys.enter, means: does }] : []), ...tail]
  const enter = (means: string): Key => ({ key: LABELS.keys.enter, means })
  const row = groupRows(o).find(r => r.id === o.cursor)
  const review = row?.status === 'Review'
  const yes: Key[] = review ? [{ key: 'y', means: LABELS.yes.toLowerCase(), hotkey: 'y' }] : []
  // n says no to any row but what was found, which is read by no one; y takes a no back
  const no: Key[] = row && groupOf(o) !== 'found' && row.status !== 'No' ? [{ key: 'n', means: LABELS.no.toLowerCase(), hotkey: 'n' }] : []
  const back: Key[] = row?.status === 'No' ? [{ key: 'y', means: LABELS.yes.toLowerCase(), hotkey: 'y' }] : []
  // enter opens the row's line, where words change the row; y says yes, so the line says no more
  const change = enter(LABELS.keys.change)
  const details: Key[] = row?.details.length ? [{ key: 'd', means: LABELS.keys.d, hotkey: 'd' }] : []
  if (row?.lens) return [{ key: LABELS.keys.space, means: LABELS.keys.tick }, ...build, ...details, ...tail] // it takes no yes, no nor words
  return [...yes, ...back, ...no, ...build, change, ...details, ...tail]
}
const rowAt = (o: Open, id: string): RowView | undefined => rowsOf(o).find(r => r.id === id)
const inputHintAt = (o: Open, id: string): string => rowAt(o, id)?.status === 'Review'
  ? LABELS.inputHint : LABELS.inputHint.replace(LABELS.keys.confirm, LABELS.keys.close)
const MOVES = new Set<string>([LABELS.keys.tab, LABELS.keys.page, LABELS.keys.help, LABELS.keys.esc])
// the tabs' digits, by what they mean: their key counts the tabs shown, so its words differ by plan
const moves = (k: Key) => MOVES.has(k.key) || k.means === LABELS.keys.groupsMeans
// The last line, in every state: with their change's line open, what enter and esc do there; with the keyboard, the
// keys that apply now; without it, what a line typed in the host's prompt is and how to give the pane the keys, with
// the keys they will be. `drafted` where the host's prompt holds text.
export type Foot = { lead: string; keys: Key[] }
const footOf = (o: Open, drafted: boolean, focused: boolean, paged: boolean): Foot => {
  if (o.changing) { // in the line every letter is their words; empty enter still confirms or closes
    const means = o.typed.trim() ? LABELS.keys.send
      : rowAt(o, o.changing)?.status === 'Review' ? LABELS.keys.confirm : LABELS.keys.close
    return { lead: '', keys: [{ key: LABELS.keys.enter, means }, { key: LABELS.keys.esc, means: LABELS.keys.back }] }
  }
  if (focused) return { lead: '', keys: keysAt(o, paged) }
  const ask = isAsk(o.proposal) // a line typed at the prompt is then a message like any other, and no change
  const hint = ask ? '' : drafted ? LABELS.sendsAll : LABELS.hintAll
  if (o.writing) return { lead: hint, keys: [] }
  const keys = keysAt(o, paged).filter(k => !moves(k))
  if (ask) return { lead: LABELS.toAnswer, keys }
  return { lead: `${hint} · ${keys.length ? LABELS.toAnswer : LABELS.takeKeys}`, keys }
}
// A key as every last line writes it, `y: yes`, as the host draws a hotkey.
export const keyText = (key: string, means: string): string => `${key}: ${means}`
// The last line as text: its lead, then each key and its meaning joined by a middle dot.
export const footerText = (f: Foot) => {
  const keys = f.keys.map(k => keyText(k.key, k.means)).join(' · ')
  return f.lead && keys ? `${f.lead} ${keys}` : f.lead || keys
}

// A line of the screen: its pieces, the stop it belongs to, and whether it is the cursor's block. An `input` line is
// where the line they type their change in is drawn, under the stop they chose.
export type ScreenLine = { kind: LineKind; segs: Seg[]; stop?: string; lit?: true; groups?: GroupTab[] }
// A group in the bar: its digit; its name with its number, as the host's Button holds it; that as drawn, the digit
// before it while the pane holds the keys, as the host draws a hotkey; and whether it is the one shown.
export type GroupTab = { group: Group; hotkey: string; label: string; text: string; lit: boolean }
// A blank line that sets two parts apart, the first to go where the pane is short.
const GAP: ScreenLine = { kind: 'gap', segs: [{ text: '' }] }
const tight = (sc: Screen): Screen =>
  ({ ...sc, lines: sc.lines.filter(l => l !== GAP), head: sc.lines.slice(0, sc.head).filter(l => l !== GAP).length })
// `head` the lines the header takes, which the window always keeps; `foot` and `help` the last line; `stops` the
// stops in order, each drawn as one element of the host's; `cursor` the stop under the cursor, whose lines the window
// keeps wholly in view; `focused` whether the pane holds the keyboard; `width` the picker's. An `input` line is part of
// that stop's block, and the host draws its one text field there.
export type Screen = {
  lines: ScreenLine[]; foot: Foot; help: string[]; pages?: number; helpMore?: true; stops: string[]; head: number; cursor: string; focused: boolean; width: number
}

// The screen of the open proposal, at most MAX_WIDTH cells wide, in the folder `project`; `alert` a failure the person
// is to see whatever else is in view, under the header; `drafted` where the host's prompt holds text; `focused` where
// the pane holds the keyboard; `paged` where the whole is taller than the pane; `onNext` where the person switched the
// check on and no prompt has taken it yet.
export const screen = (o: Open, width: number, project: string, alert = '', drafted = false, focused = false, paged = false, onNext = false): Screen => {
  const p = o.proposal
  const w = Math.max(30, Math.min(width, MAX_WIDTH))
  const left = w - 10 // the list's left column: a margin, then the cells up to the rule; then `│ `, six for the status and a margin
  const base = shown(project) + (p.place ? `${LABELS.down}${shown(p.place)}` : '')
  const lines: ScreenLine[] = headOf(o, base, w, onNext)
  for (const piece of alert ? wrap(shown(alert), w - 2) : []) lines.push({ kind: 'unapproved', segs: [{ text: ` ${piece}` }] })
  // the groups in their one order, each by its digit, its name and its number, a naught left out; the one shown stands on
  // a background, and a group that holds nothing is left out, the digits counting up the tabs shown with no gap
  const shownGroup = groupOf(o)
  const shownGroups = groupsOf(o)
  const tabs: GroupTab[] = shownGroups.map((g, k) => {
    const n = groupCount(o, g)
    const hotkey = String(k + 1)
    const label = `${LABELS.groups[g]}${n ? ` ${n}` : ''}`
    return { group: g, hotkey, label, text: focused ? `${hotkey}: ${label}` : label, lit: g === shownGroup } // as the host draws a hotkey
  })
  lines.push(GAP, { kind: 'groups', groups: tabs, segs: tabs.flatMap((t): Seg[] => [{ text: ' ' }, { text: tabText(t.text), tone: t.lit ? 'tab' : 'dim' }]) }, GAP)
  const head = lines.length
  const lit = (stop: string) => o.cursor === stop
  const gutter = (stop: string): Seg[] => (lit(stop) ? [{ text: LABELS.cursor, tone: 'accent', cursor: true }, { text: ' ' }] : [{ text: '  ' }])
  const on = (stop: string) => (lit(stop) ? { stop, lit: true as const } : { stop })
  // one line of the table: a margin, the cells padded to the rule, the rule, and the status where there is one
  // Found and Checks ask nothing, so their lines have no rule and no status
  const ruled = shownGroup === 'decide' || shownGroup === 'work'
  const cell = (segs: Seg[], status = '', tone?: Tone): Seg[] => {
    // a group with no status column tells a row marked no after its words, as a state's why stands after a row's
    if (!ruled) return [{ text: ' ' }, ...segs, ...(status === LABELS.no ? [{ text: ' · ' }, { text: status }] : [])]
    const used = segs.reduce((n, x) => n + cells(x.text), 0)
    return [{ text: ' ' }, ...segs, { text: ' '.repeat(Math.max(0, left - used)) }, { text: status ? '│ ' : '│' },
      ...(status ? [{ text: status, ...(tone ? { tone } : {}) }] : [])]
  }
  // a text under its lead, wrapped inside the left column with a space before the rule, each line after the first
  // under the lead's width and `more` cells further in, though never so far in that a wide character has no room
  const wrapped = (lead: Seg[], text: string, tone?: Tone, more = 0): Seg[][] => {
    const width = lead.reduce((n, x) => n + cells(x.text), 0)
    const hang = Math.max(0, Math.min(more, left - width - 3))
    return wrap(text, left - width - 1, left - width - hang - 1)
      .map((piece, i) => [...(i ? [{ text: ' '.repeat(width + hang) }] : lead), { text: piece, ...(tone ? { tone } : {}) }])
  }
  // the line right under the stop they chose: dim while empty. The host's field splits only at a newline typed and cuts
  // a longer line, so words that outgrow it are drawn whole above it, wrapped inside the table under where they begin,
  // never cut, and the field under them stays one row for typing
  const input = (stop: string) => {
    if (o.changing !== stop) return
    const typed = shown(o.typed)
    const empty = !typed.trim()
    const pieces = wrap(empty ? inputHintAt(o, stop) : typed, left - 5)
    const whole = !empty && pieces.length > 1
    if (whole) for (const piece of pieces) lines.push({ kind: 'typed', ...on(stop), segs: cell([{ text: '    ' }, { text: piece }]) })
    lines.push({ kind: 'input', ...on(stop), segs: cell([{ text: '    ' }, { text: whole ? '' : pieces[0]!, ...(empty ? { tone: 'dim' as const } : {}) }]) })
  }
  // the parts of the list, each set apart from the one before by a blank line; the header has its own above the first
  const apart = () => { if (lines.at(-1) !== GAP) lines.push(GAP) }
  const heading = (said: string): ScreenLine => ({ kind: 'heading', segs: [{ text: ` ${said}`, tone: 'bold' }] })
  // why it is back, under its heading, with what it changed at the heading's right or, with no room there, under it
  if (p.reason && !p.amend) { // an amend says why under each check it changes
    const head = heading(p.kind === 'take' ? LABELS.takenOn : LABELS.again)
    const counts = countsOf(o)
    const gap = w - 1 - wide(head.segs) - cells(counts)
    if (counts && gap >= APART) head.segs.push({ text: ' '.repeat(gap) }, { text: counts, tone: 'dim' })
    lines.push(head)
    for (const said of [...(counts && gap < APART ? [counts] : []), unseparated(shown(p.reason.words))]) {
      for (const piece of wrap(said, w - 4)) lines.push({ kind: 'reason', segs: [{ text: `   ${piece}`, tone: 'dim' }] })
    }
    apart()
  }
  // the heading of every group but Decide, which has its own: on Work what would be built, over the column of answers; on
  // the others the group's name, so the tab shown is told by words too, never by the background it stands on alone
  if (shownGroup === 'work') lines.push({ kind: 'heading', segs: cell([{ text: LABELS.build, tone: 'bold' }], LABELS.check, 'bold') })
  else if (shownGroup !== 'decide') lines.push(heading(LABELS.groups[shownGroup]))
  // Decide holds what the person answers, the risks they take and what leaves the plan, each under its heading
  const all = groupRows(o)
  // in Decide the rows' names stand in one column, «1a», «1b» and «3» lined up, the cursor's mark left of them all; in
  // Work a task's number does, so its words stand over the next one's, each piece as far under its own task's
  const named = (r: RowView) => (shownGroup === 'work' ? /^(\d+)\s{2}(.*)$/s : /^\s*(\S+)\s{2}(.*)$/s).exec(r.text)
  const column = Math.max(0, ...all.map(r => cells(named(r)?.[1] ?? '')))
  const inColumn = (r: RowView): RowView => {
    const m = named(r)
    if (shownGroup === 'work') {
      const less = column - (m ? cells(m[1]!) : Math.min(1, column)) // a piece's own indent is for a number of one digit
      return { ...r, text: m ? `${m[1]!}${padTo(m[1]!, column)}  ${m[2]}` : `${' '.repeat(less)}${r.text}`, hang: (r.hang ?? 2) + less }
    }
    if (shownGroup !== 'decide' || !m) return r
    const text = `${m[1]!}${padTo(m[1]!, column)}  ${m[2]}`
    const label = text.indexOf(': ') < 0 ? -1 : cells(text.slice(0, text.indexOf(': ')))
    return { ...r, text, hang: label >= 0 && label < 24 + column ? label + 2 : column + 2 }
  }
  // Found's files at the right, in a column at most a third of the picker wide, by `filesIn`, and whole under d (rule 2)
  const fileCol = shownGroup === 'found' ? Math.min(Math.floor((w - 3) / 3), Math.max(0, ...all.map(r => cells((r.files ?? []).join(', '))))) : 0
  const filed = (r: RowView) => {
    const room = w - 3 - (fileCol ? fileCol + 2 : 0)
    const file = r.files?.length ? filesIn(r.files, fileCol) : ''
    wrap(r.text, room, room).forEach((piece, i) => lines.push({ kind: 'row', ...on(r.id), segs: [{ text: ' ' }, ...(i ? [{ text: '  ' }] : gutter(r.id)),
      { text: piece }, ...(i || !file ? [] : [{ text: ' '.repeat(room - cells(piece) + 2) }, { text: file, tone: 'dim' as const }])] }))
  }
  for (const [i, r] of all.map(inColumn).entries()) {
    if (shownGroup === 'decide' && (!i || headingOf(r) !== headingOf(all[i - 1]!))) {
      apart()
      lines.push(heading(headingOf(r)))
    }
    const review = r.status === 'Review'
    const word = review ? LABELS.review : r.status === 'Yes' ? LABELS.yes : r.status === 'No' ? LABELS.no : ''
    const hang = r.lens ? Math.max(2, Math.min(r.hang ?? 2, left - 14)) : r.hang ?? 2
    if (shownGroup === 'found') filed(r)
    else wrapped(gutter(r.id), r.text, undefined, hang).forEach((piece, i) =>
      lines.push({ kind: 'row', ...on(r.id), segs: i ? cell(piece) : cell(piece, word, review ? 'accent' : undefined) }))
    // of a lens, who reviews it stands under what it looks for, in that column, and the rest of it there under d
    const beneath = (said: string, kind: LineKind) => {
      for (const piece of wrap(said, left - hang - 3)) lines.push({ kind, ...on(r.id), segs: cell([{ text: ' '.repeat(hang + 2) }, { text: piece, tone: 'dim' }]) })
    }
    if (r.lens) {
      for (const said of r.notes) beneath(said, 'note')
      for (const said of o.details === r.id ? r.details : []) beneath(said, 'detail')
      continue
    }
    // what keeps a step asked about from passing, or what a check an amend changes gave, then the one question, whole, on
    // lines of its own
    for (const said of r.told ?? r.stood ?? []) {
      for (const piece of wrapped([{ text: '    ' }], said)) lines.push({ kind: 'note', ...on(r.id), segs: cell(piece) })
    }
    for (const note of r.notes) {
      for (const piece of wrapped([{ text: `    ${LABELS.note}` }], note, review ? 'accent' : undefined)) {
        lines.push({ kind: 'note', ...on(r.id), segs: cell(piece) })
      }
    }
    if (o.details === r.id) {
      for (const d of r.details) {
        // a wrapped detail line begins under its own first word, past a part's mark
        const hang = cells(/^\s*(?:· )?/.exec(d)?.[0] ?? '')
        for (const [i, piece] of wrap(d, left - 5, left - 5 - hang).entries()) {
          lines.push({ kind: 'detail', ...on(r.id), segs: cell([{ text: `    ${i ? ' '.repeat(hang) : ''}${piece}`, tone: 'dim' }]) })
        }
      }
    }
    input(r.id)
  }
  apart()
  if (shownGroup === 'lenses') { // what the ticks cost, counted as they are set, and why the last one stays
    for (const said of [many(callsOf(o), LABELS.lensCalls), ...mostOf(o)]) {
      for (const piece of wrap(said, w - 4)) lines.push({ kind: 'lens', segs: [{ text: `   ${piece}`, tone: 'dim' }] })
    }
    if (o.lastLens) lines.push({ kind: 'lens', segs: [{ text: `   ${LABELS.lastLens}` }] })
    if (okShown(o)) apart()
  }
  // dim while it builds nothing: with rows still to answer, and how many, where one given is kept, or while a plan has
  // to end first, which stands under it
  if (okShown(o)) {
    const left = toReview(o).length
    const writes = o.writing || !!o.sends || (!!o.tried?.late && !noesOf(o).length) // with no answer in its time, still
    const okText = writes ? LABELS.writing : o.given ? LABELS.okGiven : noesOf(o).length ? LABELS.okDecline
      : `${isAsk(p) ? LABELS.okSave : LABELS.ok}${left ? LABELS.okLeft.replace('{n}', String(left)) : ''}`
    const tone = writes ? undefined : isOffered(o) && !o.given && !isFull(o) ? 'bold' : 'dim'
    wrap(okText, w - 4).forEach((piece, i) =>
      lines.push({ kind: 'ok', segs: [{ text: ' ' }, ...(i ? [{ text: '  ' }] : gutter('ok')), { text: piece, ...(tone ? { tone } : {}) }], ...on('ok') }))
  }
  if (okShown(o) && isFull(o)) for (const piece of wrap(shown(o.full!), w - 4)) lines.push({ kind: 'writer', segs: [{ text: `   ${piece}`, tone: 'dim' }] })
  if (o.failed) for (const piece of wrap(shown(o.failed), w - 2)) lines.push({ kind: 'writer', segs: [{ text: ` ${piece}` }] }) // its own head
  if (lines.at(-1) === GAP) lines.pop() // nothing stands under the rows
  lines.push({ kind: 'blank', segs: [{ text: '' }] })
  return {
    lines, foot: inFewRows(footOf(o, drafted, focused, paged), w), help: focused && o.help && !o.changing ? [...LABELS.help] : [], stops: stopsOf(o), head,
    cursor: o.cursor, focused, width: w,
  }
}
// The help list, each line wrapped to the pane with every line beginning under the list's first word.
export const helpLines = (sc: Screen): string[] => sc.help.flatMap(line => wrap(line, sc.width - 1).map(piece => ` ${piece}`))
// The close line under the help list: h is the host's Button, esc the host's own close. On a page with another after it
// h turns to that one.
export const helpNext = (sc: Screen): string => (sc.helpMore ? LABELS.more : LABELS.keys.close)
const helpClose = (sc: Screen) => ` ${keyText(LABELS.keys.help, helpNext(sc))} · ${keyText(LABELS.keys.esc, LABELS.keys.close)}`
// The help list in a pane too short for it all: the page shown, and how many there are. A key's lines are kept together
// but where they alone are more than a page holds, so the line that turns the page is always in view.
const helpPaged = (sc: Screen, rows: number, at: number): Screen => {
  const room = Math.max(1, rows - headRows(sc) - 1)
  const pages: string[][] = [[]]
  const taken = (each: string) => helpLines({ ...sc, help: [each] }).length
  let used = 0
  for (const each of sc.help.flatMap(line => (taken(line) > room ? wrap(line, sc.width - 1) : [line]))) {
    const takes = taken(each)
    if (used && used + takes > room) (pages.push([]), used = 0)
    pages.at(-1)!.push(each)
    used += takes
  }
  const page = Math.min(at, pages.length - 1)
  return { ...sc, help: pages[page]!, pages: pages.length, ...(page < pages.length - 1 ? { helpMore: true as const } : {}) }
}
// The last lines as the pane draws them: the help list and its close line, or the keys that apply now.
export const footLines = (sc: Screen): string[] => (sc.help.length ? [...helpLines(sc), helpClose(sc)] : [` ${footerText(sc.foot)}`])
// The last line in the pieces the pane lays out a cell in, each going whole to the next row where the row has no room
// for it: its lead, then each key with the middle dot after it but the last.
export const footPieces = ({ foot: f }: Pick<Screen, 'foot'>): string[] => [
  ...(f.lead ? [`${f.lead}${f.keys.length ? ' ' : ''}`] : []),
  ...f.keys.map((k, i) => `${keyText(k.key, k.means)}${i < f.keys.length - 1 ? ' · ' : ''}`),
]
// The last line in the fewest rows it can take: with no room for every key, the tabs' digits, which the bar shows too,
// and then the keys that page leave it whole, only where that takes a row less. No key ever stands without what it does,
// and the help list tells each.
const inFewRows = (f: Foot, w: number): Foot => {
  const leaves = (k: Key) => (k.means === LABELS.keys.groupsMeans ? 0 : k.key === LABELS.keys.page ? 1 : 2)
  const rows = (foot: Foot) => rowsOfPieces(footPieces({ foot }), w - 1)
  return [0, 1].map(n => ({ ...f, keys: f.keys.filter(k => leaves(k) > n) })).reduce((best, less) => (rows(less) < rows(best) ? less : best), f)
}
// The rows a text takes at the picker's width.
const heightAt = (x: string, width: number) => Math.max(1, Math.ceil(cells(x) / Math.max(1, width)))
// The rows pieces take in rows of `width`, each piece whole, one wider than a row taking rows of its own.
const rowsOfPieces = (pieces: string[], width: number): number => {
  let rows = 0
  let used = width
  for (const x of pieces) {
    if (used + cells(x) <= width) used += cells(x)
    else {
      rows += heightAt(x, width)
      used = cells(x) > width ? width : cells(x)
    }
  }
  return Math.max(1, rows)
}
// The rows the last line takes: the help list a line each, wrapped; else its pieces laid out in rows.
const footRows = (sc: Screen) => {
  if (sc.help.length) return footLines(sc).reduce((n, l) => n + heightAt(l, sc.width), 0)
  return rowsOfPieces(footPieces(sc), sc.width - 1)
}
// A tab as it is drawn, a cell of its background at either side; and a bar of them in the rows it takes, a cell between
// two, broken between tabs where the pane is narrow, as the host breaks it.
const tabText = (said: string): string => ` ${said} `
export const barRows = (said: string[], width: number): string[] => {
  const rows = ['']
  for (const [i, each] of said.entries()) {
    const tab = `${tabText(each)}${i < said.length - 1 ? ' ' : ''}`
    if (rows.at(-1) && cells(rows.at(-1)! + tab) > width) rows.push(tab)
    else rows.push(rows.pop()! + tab)
  }
  return rows
}
// The rows the header takes, its lines wrapped where they are wider than the picker.
const headRows = (sc: Screen) => sc.lines.slice(0, sc.head).reduce((n, l) =>
  n + (l.groups ? barRows(l.groups.map(t => t.text), sc.width - 1).length : heightAt(l.segs.map(x => x.text).join(''), sc.width)), 0)
// The rows fit may give the body without drawing past the pane: the `more` count takes one where another row remains.
const bodyRoom = (sc: Screen, rows: number) => {
  const end = sc.lines.at(-1)?.kind === 'blank' ? -1 : undefined
  const body = sc.lines.slice(sc.head, end)
  const room = Math.max(0, rows - headRows(sc) - footRows(sc))
  return body.length > room && room > 1 ? room - 1 : room
}
// The rows the whole screen takes: what the pane asks for while seated inline.
export const heightOf = (sc: Screen) => sc.lines.length - sc.head + headRows(sc) + footRows(sc)
// The screen as the pane draws it in `rows` of its body: with no blank line between its parts where the whole is taller
// than that, and with the page keys on the last line where it still is.
export const paneScreen = (o: Open, width: number, rows: number, project: string, alert = '', drafted = false, focused = false, onNext = false): Screen => {
  const sc = screen(o, width, project, alert, drafted, focused, false, onNext)
  if (heightOf(sc) <= rows) return sc
  const near = tight(sc)
  if (sc.help.length && headRows(near) + footRows(near) > rows) return helpPaged(near, rows, o.helpAt ?? 0)
  return heightOf(near) <= rows ? near : tight(screen(o, width, project, alert, drafted, focused, true, onNext))
}

// What the pane draws of a screen taller than its body: the header always, then as many lines of the rest as fit,
// the window moved from `top` only as far as keeps the cursor's block (its row, its question, its details and their
// change's line) wholly in view, or, where it is taller than the window, its top, or the page of it they turned to
// (`paged`), and with a line open the field typed in; then, in place of the blank line, what is out of view above and below, counted; then the last line. Gives the
// lines and the window's top.
export const fit = (sc: Screen, rows: number, top: number, paged = false): { lines: ScreenLine[]; top: number } => {
  const tail = sc.lines.at(-1)?.kind === 'blank' ? 1 : 0
  const head = sc.lines.slice(0, sc.head)
  const body = sc.lines.slice(sc.head, sc.lines.length - tail)
  if (heightOf(sc) <= rows) return { lines: sc.lines, top: 0 }
  // The header and footer take their wrapped rows before the body. A `more` line takes one body row, so where only one
  // remains the cursor comes first and the counts wait for a taller pane.
  const room = Math.max(0, rows - headRows(sc) - footRows(sc))
  const size = bodyRoom(sc, rows)
  const more = size < room
  const most = body.length - size
  const block = body.flatMap((line, i) => (sc.cursor && line.stop === sc.cursor ? [i] : []))
  let at = Math.min(Math.max(0, top), most)
  if (block.length && size > 0) {
    const first = block[0]!
    const last = block[block.length - 1]!
    if (sc.cursor === sc.stops[0] && last < size) at = 0 // on the first stop, all that stands above it
    else if (last - first + 1 > size && body[last]!.kind === 'input') at = last - size + 1
    else if (last - first + 1 > size) at = paged ? Math.max(first, Math.min(at, last - size + 1)) : first
    else if (first < at) at = first
    else if (last >= at + size) at = last - size + 1
  }
  at = Math.max(0, Math.min(at, most))
  const below = body.length - at - size
  const told = more ? [...(at ? [`${LABELS.above} ${at} ${LABELS.more}`] : []), ...(below ? [`${LABELS.below} ${below} ${LABELS.more}`] : [])] : []
  const lines = [...head, ...body.slice(at, at + size)]
  if (more) lines.push({ kind: 'more', segs: [{ text: ` ${told.join(' · ')}`, tone: 'dim' }] })
  return { lines, top: at }
}
// Where page down or page up takes the cursor: to the furthest stop whose first line is within the window's room for
// the list, at least the next stop, and no further than the first or the last; and how many lines it moved. A row taller
// than that room, whose window begins at `top`, is turned a page at a time first, the cursor on it, so all of it is read.
export const pageTo = (sc: Screen, rows: number, by: 1 | -1, top = 0): { stop: string; lines: number } => {
  const room = bodyRoom(sc, rows)
  const firsts = sc.stops.map(stop => sc.lines.findIndex(l => l.stop === stop))
  const at = sc.stops.indexOf(sc.cursor)
  if (at < 0) return { stop: sc.stops[0] ?? '', lines: 0 }
  const block = sc.lines.slice(sc.head).flatMap((line, i) => (line.stop === sc.cursor ? [i] : []))
  if (block.length && block.at(-1)! - block[0]! + 1 > room) {
    const to = Math.max(block[0]!, Math.min(top + by * room, block.at(-1)! - room + 1))
    if ((to - top) * by > 0) return { stop: sc.cursor, lines: to - top }
  }
  const from = firsts[at]!
  const reach = sc.stops.map((stop, i) => ({ stop, i, line: firsts[i]! }))
    .filter(x => (by > 0 ? x.i > at && x.line - from <= room : x.i < at && from - x.line <= room))
  const to = (by > 0 ? reach.at(-1) : reach[0]) ?? { stop: sc.stops[Math.max(0, Math.min(sc.stops.length - 1, at + by))]!, line: firsts[Math.max(0, Math.min(sc.stops.length - 1, at + by))]! }
  return { stop: to.stop, lines: to.line - from }
}

// The screen with every tone and background taken away: what a person who sees no colour reads.
export const plain = (s: Screen): string[] => [...s.lines.map(l => l.segs.map(x => x.text).join('')), ...footLines(s)]
