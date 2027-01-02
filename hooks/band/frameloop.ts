// The Python side as the band speaks to it: the command line of each verb, and what its answers
// and stored files mean. Plain functions; the shell runs the commands and reads the files.
import type { Hold, Item, Lens, Open, Proposal, Revision, Sent } from '../../types'
import { LABELS, many } from './labels'
import type { Event } from './picker'

// What a run answered; `late` where it was cut at its time, as on a computer too busy to start it, and `unstarted` where
// the system could not start it.
export type Ran = { exitCode: number; stdout: string; stderr: string; late?: true; unstarted?: true }
// A run that gave no answer: one cut at its time says so in plain words, any other what the system said of it.
export const lostOf = (err: unknown, took: number, limit: number): Ran =>
  took < limit
    ? { exitCode: 1, stdout: '', stderr: String(err), unstarted: true }
    : { exitCode: 1, stdout: '', stderr: LABELS.noAnswer.replace('{n}', String(limit / 1000)), late: true }

// Whether an approval's run leaves nobody knowing if it wrote: one cut at its time, one that broke on its way, or one that
// ended with no answer of its own. One that never started wrote nothing: the system names why, or, with no Python, nothing
// is said at all.
export const isUnsure = (ran: Ran): boolean => {
  const out = parsed(ran)
  return ran.late === true || (out ? out.broke === true : !ran.unstarted && (ran.exitCode !== 1 || ran.stderr.trim() !== '' || ran.stdout.trim() !== ''))
}

// A path the host can hand to either system: one separator, no doubled slash, and a Windows drive kept. A Unix name
// may hold a backslash, so only a drive or UNC path is rewritten.
const windowsPath = (path: string) => /^[A-Za-z]:[\\/]|^\\\\/.test(path)
export const pathOf = (root: string, ...parts: string[]) => {
  const windows = windowsPath(root)
  const first = (windows ? root.replace(/\\/g, '/') : root).replace(/\/+$/, '')
  const rest = parts.map(part => (windows ? part.replace(/\\/g, '/') : part).replace(/^\/+|\/+$/g, ''))
  const found = [first, ...rest].filter(Boolean)
  return found.length ? found.join('/') : '/'
}
// Windows has no shebang in a native spawn: the host's Git Bash runs the same launcher there.
export const windowsNow = () => (globalThis as { process?: { platform?: string } }).process?.platform === 'win32'

// Every verb through the plugin's one launcher for the person's own hand: Python isolated, the plugin's root put on
// its path by hand, so a project's own frameloop/ or json.py never stands in for the writer.
// The switch as the hand's answer says it stands.
export const switchOf = (ran: Ran): string => str(parsed(ran)?.switch)
// What the person's answer waits for, as the hand says it, where only a call out or the lock kept it from being
// written; '' where it is written, or refused for good.
export const waitFor = (ran: Ran): string => (ran.exitCode === 1 && parsed(ran)?.busy === true ? str(parsed(ran)?.waits) : '')
export const argvOf = (root: string, verb: string, args: readonly string[] = [], windows = windowsNow()) =>
  [...(windows ? ['bash'] : []), pathOf(root, 'hooks', 'hand.sh'), verb, ...args]

// approve <id> --ticked 0,1,2: the plan approved whole, every item, as shown.
// The person's approval as `approve` takes it: every row ticked, the bytes shown, and where it asked of Git filters, the
// very ones they let run, or `off`
export const approveArgs = (o: Open): string[] =>
  [o.id, '--ticked', o.proposal.items.map((_, i) => String(i)).filter(i => !isAsk(o.proposal) || !o.declined?.includes(`c${i}`)).join(','), '--shown', o.shown,
    ...(o.filters?.length ? ['--filters', o.declined?.includes('g0') ? 'off' : JSON.stringify(o.filters)] : []),
    ...(o.lenses?.length ? ['--lenses', ticksOf(o).join(',')] : [])]
// Whether a proposal is what the picker asks by itself: no plan, but the steps nobody but the person can settle, each
// answered by itself, a yes ticked and a no left open.
export const isAsk = (of: { kind: string }): boolean => of.kind === 'settle'
// The ticks the approval keeps: those on screen, less each lens asked once a step where the person said no to that for a
// plan approved elsewhere; Scope where that leaves none.
const ticksOf = (o: Open): string[] => {
  const on = o.lenses!.filter(l => l.on && !(l.once && o.declined?.includes('e0')))
  return [...(lensesOn(on).length ? [] : [SCOPE]), ...on.map(l => l.name)]
}

// A proposal as `show` answers it, with the digest it was shown by, the switch of the check as it read it, and each
// question of a plan the person already said yes to, by its part's words and the question; null where it was not.
// `revision`: for a plan laid out again, the checks its plan held before, read as a proposal's are, and the tasks and
// commands it adds, revises and carries, each as [tasks, commands], and what of it that plan holds already; `full`: why
// it cannot be approved while as many plans are open as there may be, '' where it can; `blocking`: then each row still
// open in those plans, by which a close can make room; `filters`: each Git filter they never answered for;
// `lenses`: what its reviews may look for, each ticked or not, with who reviews it; none where the plan offers none;
// `ticked`: what the picker says of the calls those take; `sieve`: the request it answers with the sieve under it, which
// a change to it is sent with, '' for a proposal no sieve sorted
export type Shown = { id: string; proposal: Proposal; shown: string; check: 'on' | 'off'; settled: string[]; leaves: string[]; full: string; blocking: string[]; filters: string[]; lenses: Lens[]; ticked: Record<string, string>; sieve: string; revision?: Revision }
const count = (x: unknown) => (typeof x === 'number' && Number.isFinite(x) && x > 0 ? Math.floor(x) : 0)
const pair = (x: unknown): [number, number] => [count(list(x)[0]), count(list(x)[1])]
export const revisionOf = (x: unknown): Revision | undefined => {
  if (x === null || typeof x !== 'object' || Array.isArray(x)) return undefined
  const v = x as Record<string, unknown>
  const c = obj(v.counts), s = v.stands === undefined ? undefined : obj(v.stands)
  return { before: list(v.before).map(holdOf), counts: { new: pair(c.new), revised: pair(c.revised), carried: pair(c.carried) },
    ...(s ? { stands: { items: list(s.items).map(count), parts: list(s.parts).map(pair), holds: list(s.holds).map(count) } } : {}) }
}
export const settledOf = (x: unknown): string[] =>
  list(x).filter((pair): pair is [string, string] => Array.isArray(pair) && pair.length === 2 && pair.every(each => typeof each === 'string'))
    .map(([words, question]) => `${words}\n${question}`)
export const wordsOf = (x: unknown): string[] => list(x).filter((each): each is string => typeof each === 'string')
const lensesOf = (x: unknown): Lens[] => list(x).map(obj).filter(l => typeof l.name === 'string' && typeof l.asks === 'string')
  .map(l => ({ name: l.name as string, asks: l.asks as string, on: l.on === true, ...(typeof l.by === 'string' ? { by: l.by } : {}),
    ...(typeof l.papers === 'string' ? { papers: l.papers } : {}), ...(typeof l.who === 'string' ? { who: l.who } : {}), ...(l.once === true ? { once: true as const } : {}),
    ...(l.apart === true ? { apart: true as const } : {}), ...(wordsOf(l.more).length ? { more: wordsOf(l.more) } : {}), ...(typeof l.note === 'string' ? { note: l.note } : {}) }))
// The tick that lets the lenses read documents too: it stands with them, and is none of them.
export const DOCUMENTS = 'documents'
export const SCOPE = 'scope' // the lens whose rows are the plan's own
export const lensesOn = (lenses: Lens[] = []): Lens[] => lenses.filter(l => l.on && l.name !== DOCUMENTS)
const tickedOf = (x: unknown): Record<string, string> =>
  Object.fromEntries(Object.entries(obj(x)).filter((each): each is [string, string] => typeof each[1] === 'string'))
export const shownOf = (ran: Ran, id: string): Shown | null => {
  const out = parsed(ran)
  const now = str(obj(out?.proposal).id) || id // another than the one asked for, where it was built again
  const proposal = ran.exitCode === 0 ? proposalOf(out?.proposal, now) : null
  return proposal && typeof out?.shown === 'string'
    ? { id: now, proposal, shown: out.shown, check: out.check === 'on' ? 'on' : 'off', settled: settledOf(out.settled), leaves: wordsOf(out.leaves), full: str(out.full), blocking: wordsOf(out.blocking), filters: wordsOf(out.filters),
      lenses: lensesOf(out.lenses), ticked: tickedOf(out.ticked), sieve: str(out.sieve), ...(revisionOf(out.revision) ? { revision: revisionOf(out.revision) } : {}) }
    : null
}
// Why a proposal can be approved no more, as one whose every row left the plan since; '' for any other answer.
export const goneOf = (ran: Ran): string => (ran.exitCode === 1 ? str(parsed(ran)?.gone) : '')
// The digest a proposal would be shown by now, from its text: the band reads it each second and asks `show` again
// only where this is not the one it showed.
export const shownNow = async (proposal: string) =>
  [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(proposal)))].map(b => b.toString(16).padStart(2, '0')).join('')

export const parsed = (ran: Ran): Record<string, unknown> | null => {
  try {
    const v: unknown = JSON.parse(ran.stdout)
    return v !== null && typeof v === 'object' && !Array.isArray(v) ? (v as Record<string, unknown>) : null
  } catch {
    return null
  }
}
// Why a call did not do its work: the sentence it refused with, where it answered one; else what it printed.
export const failure = (ran: Ran) => {
  const said = parsed(ran)?.said
  return typeof said === 'string' && said.trim() ? said : ran.stderr.trim() || ran.stdout.trim() || LABELS.ended
}

export const whereOf = (ran: Ran): string => {
  const f = parsed(ran)?.folder
  if (ran.exitCode !== 0 || typeof f !== 'string' || !f.trim() || /[\u0000-\u001f]/.test(f)) return ''
  return (windowsPath(f) ? f.replace(/\\/g, '/') : f).replace(/\/+$/, '')
}

// `lay` where nothing was kept and the answer is the prompt that lays the person's request out, with its digest.
// `refused` where the command ran and said why it keeps nothing: its sentence alone, as any refusal is an answer.
export type Proposed =
  | { kind: 'faults' | 'failed' | 'refused'; text: string }
  | { kind: 'stored'; id: string; said: string; laid?: string }
  | { kind: 'lay'; lay: string; laid: string; said: string }
export const proposedOf = (ran: Ran): Proposed => {
  const out = parsed(ran)
  const faults = Array.isArray(out?.faults) ? out.faults.map(str) : []
  if (out && ran.exitCode === 0 && typeof out.lay === 'string' && out.lay && typeof out.laid === 'string' && out.laid) {
    return { kind: 'lay', lay: out.lay, laid: out.laid, said: str(out.said) }
  }
  if (out && faults.length) return { kind: 'faults', text: [str(out.said), ...faults].filter(Boolean).join('\n') }
  if (out && ran.exitCode === 0 && typeof out.id === 'string' && out.id) {
    return { kind: 'stored', id: out.id, said: str(out.said), ...(typeof out.laid === 'string' && out.laid ? { laid: out.laid } : {}) }
  }
  if (out && ran.exitCode !== 0 && typeof out.said === 'string' && out.said.trim()) {
    return { kind: 'refused', text: out.said }
  }
  return { kind: 'failed', text: failure(ran) }
}

// What an approval answers for the band's closing line, each as the answer words it and '' for none: the tasks it
// counts, as its sentence tells the agent, and how many finished plans it retired.
const toldOf = (ran: Ran, key: 'counted' | 'retired'): string => {
  const said = parsed(ran)?.[key]
  return ran.exitCode === 0 && typeof said === 'string' ? said : ''
}
export const countedOf = (ran: Ran): string => toldOf(ran, 'counted')
export const retiredOf = (ran: Ran): string => toldOf(ran, 'retired')

// The id an amend is kept under now, where its plan moved and OK built it again rather than write it; '' for none.
export const againOf = (ran: Ran): string => (ran.exitCode === 1 ? str(parsed(ran)?.id) : '')
// Why it was built again, where its rows look the same, for the picker to say under OK.
export const whyOf = (ran: Ran): string => str(parsed(ran)?.why)

export const writtenOf = (id: string, ran: Ran): Event => {
  const said = parsed(ran)?.said
  if (ran.exitCode === 1 && parsed(ran)?.busy === true) return { type: 'waits', id } // a call out: OK waits for it
  return ran.exitCode === 0 && typeof said === 'string' ? { type: 'written', id, said, closing: '' } : { type: 'unwritten', id, text: failure(ran) }
}
// The person's word: approved.json's text and the switch's as the band's own writes left them, each or null. The band
// keeps it in the host's store, written only at the person's press or command, and sends it with each look; the
// files on the machine are copies the hooks read, and the look puts back what the word does not hold.
export type Word = { 'approved.json': string | null; switch: string | null }
export const NOTHING: Word = { 'approved.json': null, switch: null }
const textOrNull = (x: unknown) => x === null || typeof x === 'string'
export const isWord = (x: unknown): x is Word =>
  x !== null && typeof x === 'object' && !Array.isArray(x) && Object.keys(x).sort().join() === 'approved.json,switch' &&
  textOrNull((x as Word)['approved.json']) && textOrNull((x as Word).switch)
// the word a write of the person's own hand answers, or the copies a look with nothing sent reads back
export const wordOf = (ran: Ran, key: 'word' | 'copies' = 'word'): Word | null => {
  const w = parsed(ran)?.[key]
  return ran.exitCode === 0 && isWord(w) ? w : null
}
// The sentence of a look that set the word sent aside, as one an older release kept; '' where it did not.
export const droppedOf = (ran: Ran): string => {
  const out = parsed(ran)
  return ran.exitCode === 0 && out?.dropped === true ? str(out.said) : ''
}
// What a look put back, as the sentence it said; '' where nothing was put back. A look that could not run says why.
export const restoredOf = (ran: Ran): string => {
  const out = parsed(ran)
  if (ran.exitCode === 0 && Array.isArray(out?.restored)) return out.restored.length ? str(out.said) : ''
  return `${LABELS.cannotLook} · ${unnamed(failure(ran))}` // the tool named once: a fault inside it loses its name
}
// A fault's reason alone, its leading «frame-loop: <thing>» and the mark after it taken off, so one fault quoted
// inside another names the tool once; any other text as it is.
export const unnamed = (said: string): string => said.replace(new RegExp(`^${LABELS.name}: [^:·]+?(?:: | · )`), '')
// Whether a look was refused as a hook held the watch's lock for a moment: asked again, never told for that alone.
export const lockedOf = (ran: Ran): boolean => ran.exitCode === 1 && parsed(ran)?.locked === true
// Whether a look is let be with nothing told: the lock was held at every try, or it was cut at its time. The next
// look, at the next prompt or turn's end, puts back what this one would.
export const letBe = (ran: Ran): boolean => lockedOf(ran) || ran.late === true
// The digests a look with nothing sent answers, held to those the band's first witness kept, which it read once to
// take its word from the copies its own writes left.
export type Digests = Record<string, string | null>
export const digestsOf = (ran: Ran): Digests | null => {
  const d = parsed(ran)?.digests
  if (ran.exitCode !== 0 || d === null || typeof d !== 'object' || Array.isArray(d)) return null
  const held = Object.entries(d as Record<string, unknown>)
  return held.every(([, v]) => v === null || typeof v === 'string') ? (Object.fromEntries(held) as Digests) : null
}
export const sameDigests = (a: unknown, b: Digests) =>
  a !== null && typeof a === 'object' && !Array.isArray(a) &&
  JSON.stringify(Object.entries(a as Record<string, unknown>).sort()) === JSON.stringify(Object.entries(b).sort())

// The line `line` answers, as the text the band draws from: the hooks' sentence, tension, flags, alert, what runs
// now, work done while a proposal waited, the check where there is no row, and what the picker is to ask by itself,
// where the watch recorded their write; and nothing where it did not.
export const lineOfRan = (ran: Ran): string => {
  const out = parsed(ran)
  return ran.exitCode === 0 && typeof out?.line === 'string' && out.tension !== null && typeof out?.tension === 'object'
    ? JSON.stringify({ line: out.line, tension: out.tension, flags: out.flags ?? {}, alert: out.alert ?? null, now: out.now ?? null, spent: out.spent ?? '',
      units: out.units ?? null, unapproved: out.unapproved ?? null, parts: out.parts ?? null, faults: out.faults ?? [],
      tasks: out.tasks ?? [], added: out.added ?? [], ...(out.left === true ? { left: true } : {}), check: typeof out.check === 'boolean' ? out.check : null, reviewers: out.reviewers ?? [], asks: out.asks ?? null,
      reports: out.reports ?? [] })
    : ''
}

// When a message's hook left the request that a line about a finished plan be kept in Crossings, as the live file's
// text has it; naught where it left none.
export const keepsAt = (text: string): number => {
  const held = parsed({ exitCode: 0, stdout: text, stderr: '' })
  return typeof held?.keeps === 'string' && typeof held.at === 'number' ? held.at : 0
}

// A line of the band's in the one shape of a fault: frame-loop, the thing it is about, and the reason.
export const faultLine = (thing: string, reason: string) => `${LABELS.name}: ${thing} · ${reason}` // one colon a line
// A verb's own sentence, as the switch's or the one it refused with, already in its shape; or that it could not run.
export const saidOf = (ran: Ran, verb: string): string => {
  const said = parsed(ran)?.said
  return typeof said === 'string' && said.trim() ? said : faultLine(verb, `${LABELS.cannotRun} · ${unnamed(failure(ran))}`)
}

// What the person did in the picker, as it goes to the session: into the turn that runs, at its next step, or as a turn
// of its own where none does. Left to wait for the turn's end it stood queued under the prompt all through a long one,
// though the approval counted already. Their own words are read bare, as if typed.
export const sentNow = (text: string, own = false) => ({ text, wait: false, ...(own ? { asUser: true as const } : {}) })

// The person's request as the band gathers it, a line for each message of theirs since the last plan finished. A
// message of more than PASTE_LINES lines is a paste, kept as one line: its first, and how many lines it held. The
// request sent is its newest whole messages, REQUEST_LINES or REQUEST_BYTES at most with how many earlier lines were
// left out said first. A cut of the person's own words against the first rule of lengths, by their own choice in
// design call 6, named in AGENTS.md's list of lengths and cuts.
export const PASTE_LINES = 10
export const REQUEST_LINES = 20
export const REQUEST_BYTES = 4096
const linesOf = (text: string) => text.split('\n').map(line => line.trim()).filter(Boolean)
const isPasted = (text: string) => linesOf(text).length > PASTE_LINES
// Words as two texts of them are held to each other: without case, spaces or the dot at their end.
export const plainOf = (x: string) => x.toLowerCase().split(/\s+/).filter(Boolean).join(' ').replace(/\.$/, '')
// A message of the person's as the picker keeps it, and as the session gives it back whole to drop a plan at it: by a
// digest alone, so none of their words is kept. '' for one that holds a paste, which drops nothing.
export const markOf = async (text: string) =>
  isPasted(text) || text.includes('<pasted_content') || !plainOf(text) ? '' : shownNow(plainOf(text))
export const folded = (text: string): string => {
  const lines = linesOf(text)
  if (!isPasted(text)) return lines.join(' ')
  return `${lines[0]} … (${lines.length} ${LABELS.pastedLines})`
}
// What they sent, one message more, held to the bounds of a request: the newest whole, and of the rest how many there were.
export const sentMore = (before: Sent | undefined, text: string, on: string): Sent => {
  const n = (before?.n ?? 0) + 1
  const sent = [...(before?.sent ?? []), { said: folded(text), on, n }].slice(-REQUEST_LINES)
  while (sent.length > 1 && new TextEncoder().encode(sent.map(each => each.said).join('\n')).length > REQUEST_BYTES) sent.shift()
  return { ...before, n, sent, approved: before?.approved ?? {} }
}
// An OK pressed, and the plan it approved once it is written: what they sent up to the press was there to be sorted, and
// what they sent since then, also while that OK waited, was not.
export const okPressed = (before: Sent | undefined, id: string): Sent => {
  const had = before ?? { n: 0, sent: [], approved: {} }
  return { ...had, ok: { id, n: had.n } }
}
export const okWritten = (before: Sent | undefined, id: string, plan: string): Sent => {
  const { ok, ...had } = before ?? { n: 0, sent: [], approved: {} }
  return { ...had, approved: { ...had.approved, [plan]: ok?.id === id ? ok.n : had.n } }
}
export const requestOf = (gathered: string): string => {
  const lines = gathered.split('\n').filter(line => line.trim())
  const newest = lines.slice(-REQUEST_LINES)
  const sizeOf = (text: string) => new TextEncoder().encode(text).length
  const leftOut = (n: number) => `(${many(n, LABELS.earlierLeftOut)})`
  for (let kept = newest.length; kept >= 1; kept--) {
    const left = lines.length - kept
    const held = newest.slice(-kept)
    const said = [...(left ? [leftOut(left)] : []), ...held].join('\n')
    if (sizeOf(said) <= REQUEST_BYTES) return said
  }
  // the newest message alone passes the bound: it is kept whole, as the person's own words are never cut, and the
  // earlier ones are said left out
  const left = lines.length - 1
  return lines.length ? [...(left ? [leftOut(left)] : []), lines[lines.length - 1]!].join('\n') : ''
}

// A stored file read back: whatever its shape, every text a string and every list a list.
export const str = (x: unknown): string =>
  typeof x === 'string' ? x : typeof x === 'number' || typeof x === 'boolean' ? String(x) : x == null ? '' : JSON.stringify(x)
export const list = (x: unknown): unknown[] => (Array.isArray(x) ? x : [])
export const obj = (x: unknown): Record<string, unknown> => (x !== null && typeof x === 'object' && !Array.isArray(x) ? (x as Record<string, unknown>) : {})
// The ledger a plan was built from, each item by its id.
type Ledger = Map<string, Record<string, unknown>>
// What a row of a plan is: its words, whose it is, the session's own question, and what it is in the build.
// No layer, role, provenance or status of the ledger is kept here: the picker shows none of them.
const itemOf = (x: unknown, items: Ledger, above: Set<string>, resolved: Map<string, string>, resting: (x: unknown) => string[]): Item => {
  const i = obj(x)
  const l = obj(i.ledger)
  const on = [...new Set([...resting(l.rests), ...list(l.parts).flatMap(part => resting(obj(part).rests))])]
  const narrows = i.narrows !== null && i.narrows !== undefined // a row of a step, as a close names one
  return { words: str(i.words), owner: str(i.owner), ask: str(i.ask), ...pieceOf(x, items, above, resolved), on, ...(narrows ? { narrows } : {}) }
}
// The first of the rows above that an item rests on, through what it rests on in the ledger, nearest first; '' for none.
const restingOn = (rests: unknown, items: Ledger, above: Set<string>, resolved: Map<string, string>): string => {
  const queue = list(rests).map(obj).filter(r => r.kind === 'item').map(r => str(r.id))
  const follows = (at: string) => list(items.get(at)?.rests).map(obj).filter(r => r.kind === 'item').map(r => str(r.id))
  const settle = (path: string[], result: string) => {
    for (const at of path) resolved.set(at, result)
    return result
  }
  // A part often rests on the next in a long chain. Resolve a chain once, and let every later part begin at what it found.
  const single = (start: string): string | undefined => {
    const path: string[] = []
    const seen = new Set<string>()
    let at = start
    while (true) {
      if (above.has(at)) return settle(path, at)
      if (resolved.has(at)) return settle(path, resolved.get(at)!)
      if (seen.has(at)) return settle(path, '')
      seen.add(at)
      path.push(at)
      const next = follows(at)
      if (next.length === 0) return settle(path, '')
      if (next.length !== 1) return undefined
      at = next[0]!
    }
  }
  const one = queue.length === 1 ? single(queue[0]!) : undefined
  if (one !== undefined) return one
  const seen = new Set<string>()
  for (let at = 0; at < queue.length; at += 1) {
    const id = queue[at]!
    if (above.has(id)) return id
    if (seen.has(id)) continue
    seen.add(id)
    queue.push(...follows(id))
  }
  return ''
}
// What a row of a plan is in the build: its item's id, the ids a piece's own row rests on, its parts, each with the row
// above its question belongs under.
const pieceOf = (x: unknown, items: Ledger, above: Set<string>, resolved: Map<string, string>) => {
  const l = obj(obj(x).ledger)
  return {
    lid: str(l.id),
    under: typeof l.step === 'number' ? list(l.rests).map(obj).map(r => str(r.id)) : [],
    parts: list(l.parts).map(obj).map(part => ({
      words: str(part.words), ask: str(part.ask), under: restingOn(part.rests, items, above, resolved),
      kind: !str(part.ask) ? ('' as const)
        : obj(part.check).how === 'person' ? ('question' as const)
          : obj(part.check).words === part.ask ? ('read' as const) // whether reading the change is enough for it
          : items.get(str(part.id))?.opening === true ? ('open' as const)
            : part.role === 'unknown' ? ('risk' as const) : ('extra' as const),
    })),
  }
}
const holdOf = (h: unknown): Hold => {
  const command = str(obj(h).command)
  return {
    words: str(obj(h).words), detail: command || list(obj(h).untouched).map(str).join(' '), byCommand: command !== '',
    piece: str(obj(h).piece),
    ...(obj(h).contract ? { joins: { provider: str(obj(obj(h).contract).provider), dependents: list(obj(obj(h).contract).dependents).map(str) } } : {}),
  }
}

export const proposalOf = (raw: unknown, id: string): Proposal | null => {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return null
  const p = obj(raw)
  const ledger: Ledger = new Map(list(obj(p.ledger).items).map(obj).map(each => [str(each.id), each]))
  const above = new Set(list(p.items).map(obj).filter(each => str(each.owner) === 'parts').map(each => str(obj(each.ledger).id)))
  const resolved = new Map<string, string>()
  const r = p.reason === null || typeof p.reason !== 'object' ? null : obj(p.reason)
  const about = r ? (Array.isArray(r.about) ? list(r.about).map(str) : str(r.about)) : ''
  const found = list(p.found).map(obj)
  const ids = new Set(found.map(each => str(each.id)))
  const resting = (x: unknown) => list(x).map(obj).filter(r => r.kind === 'item' && ids.has(str(r.id))).map(r => str(r.id))
  // each found item a row, part or check of the plan rests on, through what else was found too: a thing found about it
  // is no work for it (`ledger.put_off`)
  const a = p.amend === null || typeof p.amend !== 'object' ? null : obj(p.amend)
  const rested = new Set([...list(p.items).map(obj).flatMap(i => [...resting(obj(i.ledger).rests), ...list(obj(i.ledger).parts).flatMap(part => resting(obj(part).rests))]),
    ...list(p.holds).flatMap(h => resting(obj(obj(h).ledger).rests))])
  const under = new Map(found.map(f => [str(f.id), resting(f.rests)]))
  for (const at of rested) for (const each of under.get(at) ?? []) rested.add(each) // a set walks what is added to it too
  return {
    id, kind: str(p.kind), place: str(p.place), ...(str(p.plan) ? { plan: str(p.plan) } : {}), items: list(p.items).map(each => itemOf(each, ledger, above, resolved, resting)),
    // the person's request, '' where no message of theirs stands: no row is then their words, and each task asks them
    ...(typeof obj(p.ledger).asked === 'string' ? { asked: str(obj(p.ledger).asked) } : {}),
    ...(typeof p.split === 'string' && p.split ? { split: p.split } : {}),
    holds: list(p.holds).map(holdOf), reason: r && { words: str(r.words), about },
    found: found.map(f => ({
      lid: str(f.id), words: str(f.words), declared: f.provenance === 'declared', rested: rested.has(str(f.id)),
      // the files it rests on, by the lines of them it names
      paths: [...new Set(list(f.rests).map(obj).filter(r => r.kind === 'lines').map(r => str(r.path)))],
    })),
    ...(isAsk({ kind: str(p.kind) }) ? { asks: list(p.items).map((each, n) => ({ told: list(obj(list(p.asks)[n]).told).map(str), of: str(obj(each).of), ...(obj(each).narrows ? { atEnd: true as const } : {}) })) } : {}),
    // each check changed, its row and its new command those of the item that takes its place
    ...(a ? { amend: { base: str(a.base), changes: list(a.changes).map(obj).map(c => ({
      target: str(c.target), replaces: str(c.replaces), piece: str(c.piece), words: str(ledger.get(str(c.by))?.words),
      was: list(c.was).map(str), command: str(obj(ledger.get(str(c.by))?.check).command), why: str(c.why), ask: str(c.ask),
    })) } } : {}),
  }
}
