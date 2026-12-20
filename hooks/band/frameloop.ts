// The Python side as the band speaks to it: the command line of each verb, and what its answers
// and stored files mean. Plain functions; the shell runs the commands and reads the files.
import type { Hold, Item, Open, Proposal, Revision } from '../../types'
import { LABELS } from './labels'
import type { Event } from './picker'

export type Ran = { exitCode: number; stdout: string; stderr: string }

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
// Whether `line` found a prompt of the session waiting in its own hook for the check that runs behind the prompt.
export const waitsOf = (ran: Ran): boolean => {
  try {
    return (JSON.parse(ran.stdout) as { waits?: unknown }).waits === true
  } catch {
    return false
  }
}
export const argvOf = (root: string, verb: string, args: readonly string[] = [], windows = windowsNow()) =>
  [...(windows ? ['bash'] : []), pathOf(root, 'hooks', 'hand.sh'), verb, ...args]

// approve <id> --ticked 0,1,2: the plan approved whole, every item, as shown.
// The person's approval as `approve` takes it: every row ticked, the bytes shown, and each open plan they said yes to
// closing as it stands, to make room for this one
export const approveArgs = (o: Open): string[] => {
  const closes = (o.proposal.closes ?? []).filter((_, i) => o.answered.includes(`x${i}`)).map(c => c.plan)
  return [o.id, '--ticked', o.proposal.items.map((_, i) => String(i)).join(','), '--shown', o.shown, ...(closes.length ? ['--closes', closes.join(',')] : [])]
}

// A proposal as `show` answers it, with the digest it was shown by, the switch of the check as it read it, and each
// question of a plan the person already said yes to, by its part's words and the question; null where it was not.
// `reads`: for a plan, how many parts and tasks its check reads, and about how many reader calls, as `show` counts them
export type Reads = { parts: number; tasks: number; calls: number }
// `revision`: for a plan laid out again, the checks its plan held before, read as a proposal's are, and the tasks and
// commands it adds, revises and carries, each as [tasks, commands]
export type Shown = { proposal: Proposal; shown: string; check: 'on' | 'off'; settled: string[]; leaves: string[]; reads?: Reads; revision?: Revision }
const count = (x: unknown) => (typeof x === 'number' && Number.isFinite(x) && x > 0 ? Math.floor(x) : 0)
export const readsOf = (x: unknown): Reads | undefined => {
  if (x === null || typeof x !== 'object' || Array.isArray(x)) return undefined
  const v = x as Record<string, unknown>
  const reads = { parts: count(v.parts), tasks: count(v.tasks), calls: count(v.calls) }
  return reads.parts || reads.tasks || reads.calls ? reads : undefined
}
const pair = (x: unknown): [number, number] => [count(list(x)[0]), count(list(x)[1])]
export const revisionOf = (x: unknown): Revision | undefined => {
  if (x === null || typeof x !== 'object' || Array.isArray(x)) return undefined
  const v = x as Record<string, unknown>
  const c = obj(v.counts)
  return { before: list(v.before).map(holdOf), counts: { new: pair(c.new), revised: pair(c.revised), carried: pair(c.carried) } }
}
export const settledOf = (x: unknown): string[] =>
  list(x).filter((pair): pair is [string, string] => Array.isArray(pair) && pair.length === 2 && pair.every(each => typeof each === 'string'))
    .map(([words, question]) => `${words}\n${question}`)
export const leavesOf = (x: unknown): string[] => list(x).filter((each): each is string => typeof each === 'string')
export const shownOf = (ran: Ran, id: string): Shown | null => {
  const out = parsed(ran)
  const proposal = ran.exitCode === 0 ? proposalOf(out?.proposal, id) : null
  return proposal && typeof out?.shown === 'string'
    ? { proposal, shown: out.shown, check: out.check === 'on' ? 'on' : 'off', settled: settledOf(out.settled), leaves: leavesOf(out.leaves), ...(readsOf(out.reads) ? { reads: readsOf(out.reads) } : {}),
      ...(revisionOf(out.revision) ? { revision: revisionOf(out.revision) } : {}) }
    : null
}
// The digest a proposal would be shown by now, from its text: the band reads it each second and asks `show` again
// only where this is not the one it showed.
export const shownNow = async (proposal: string) =>
  [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(proposal)))].map(b => b.toString(16).padStart(2, '0')).join('')

const parsed = (ran: Ran): Record<string, unknown> | null => {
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
  return typeof said === 'string' && said.trim() ? said : ran.stderr.trim() || ran.stdout.trim() || `${LABELS.exitCode} ${ran.exitCode}`
}

// The rules a ledger is held to, as `where` answers them for the propose tool's description; none where it refused.
export const rulesOf = (ran: Ran): string => {
  const r = parsed(ran)?.rules
  return ran.exitCode === 0 && typeof r === 'string' ? r : ''
}

export const whereOf = (ran: Ran): string => {
  const f = parsed(ran)?.folder
  if (ran.exitCode !== 0 || typeof f !== 'string' || !f.trim() || /[\u0000-\u001f]/.test(f)) return ''
  return (windowsPath(f) ? f.replace(/\\/g, '/') : f).replace(/\/+$/, '')
}

// `several` where the faults are rows that look like several claims, which the same proposal sent again keeps.
// `lay` where nothing was kept and the answer is the prompt that lays the person's request out, with its digest.
// `refused` where the command ran and said why it keeps nothing: its sentence alone, as any refusal is an answer, and
// `afresh` where no message of the person's held the request, so their next line is taken as the request.
export type Proposed =
  | { kind: 'faults' | 'failed' | 'refused'; text: string; several?: true; afresh?: true; rules?: string; laid?: string }
  | { kind: 'stored'; id: string; said: string }
  | { kind: 'lay'; lay: string; laid: string; said: string }
export const proposedOf = (ran: Ran): Proposed => {
  const out = parsed(ran)
  const faults = Array.isArray(out?.faults) ? out.faults.map(str) : []
  if (out && ran.exitCode === 0 && typeof out.lay === 'string' && out.lay && typeof out.laid === 'string' && out.laid) {
    return { kind: 'lay', lay: out.lay, laid: out.laid, said: str(out.said) }
  }
  if (out && faults.length) {
    // a whole answer sent in one call with no prompt seen for its request: the prompt and its digest come beside it
    const rules = typeof out.rules === 'string' && out.rules && typeof out.laid === 'string' && out.laid ? { rules: out.rules, laid: out.laid } : {}
    return { kind: 'faults', text: [str(out.said), ...faults].filter(Boolean).join('\n'), ...(out.several === true ? { several: true as const } : {}), ...rules }
  }
  if (out && ran.exitCode === 0 && typeof out.id === 'string' && out.id) return { kind: 'stored', id: out.id, said: str(out.said) }
  if (out && ran.exitCode !== 0 && typeof out.said === 'string' && out.said.trim()) {
    return { kind: 'refused', text: out.said, ...(out.afresh === true ? { afresh: true as const } : {}) }
  }
  return { kind: 'failed', text: failure(ran) }
}

// A proposal's fields as one text whatever the order of their keys, so the same proposal sent again is known.
export const fieldsText = (x: unknown): string => JSON.stringify(x, (_, v) =>
  v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v)

// How many finished plans an approval retired, as the answer words it, for the band's closing line; '' for none.
export const retiredOf = (ran: Ran): string => {
  const retired = parsed(ran)?.retired
  return ran.exitCode === 0 && typeof retired === 'string' ? retired : ''
}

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
// now, work done while a proposal waited, and the check where there is no row, where the watch recorded their
// write; and nothing where it did not.
export const lineOfRan = (ran: Ran): string => {
  const out = parsed(ran)
  return ran.exitCode === 0 && typeof out?.line === 'string' && out.tension !== null && typeof out?.tension === 'object'
    ? JSON.stringify({ line: out.line, tension: out.tension, flags: out.flags ?? {}, alert: out.alert ?? null, now: out.now ?? null, spent: out.spent ?? '',
      units: out.units ?? null, unapproved: out.unapproved ?? null, parts: out.parts ?? null, faults: out.faults ?? [],
      tasks: out.tasks ?? [], check: typeof out.check === 'boolean' ? out.check : null })
    : ''
}

// A line of the band's in the one shape of a fault: frame-loop, the thing it is about, and the reason.
export const faultLine = (thing: string, reason: string) => `${LABELS.name}: ${thing} · ${reason}` // one colon a line
// A verb's own sentence, as the switch's or the one it refused with, already in its shape; or that it could not run.
export const saidOf = (ran: Ran, verb: string): string => {
  const said = parsed(ran)?.said
  return typeof said === 'string' && said.trim() ? said : faultLine(verb, `${LABELS.cannotRun} · ${unnamed(failure(ran))}`)
}

// The person's request as the band gathers it, a line for each message of theirs since the last plan finished. A
// message of more than PASTE_LINES lines is a paste, kept as one line: its first, and how many lines it held. The
// request sent is its newest whole messages, REQUEST_LINES or REQUEST_BYTES at most with how many earlier lines were
// left out said first. A cut of the person's own words against the first rule of lengths, by their own choice in
// design call 6, named in AGENTS.md's list of lengths and cuts.
export const PASTE_LINES = 10
export const REQUEST_LINES = 20
export const REQUEST_BYTES = 4096
export const folded = (text: string): string => {
  const lines = text.split('\n').map(line => line.trim()).filter(Boolean)
  if (lines.length <= PASTE_LINES) return lines.join(' ')
  return `${lines[0]} … (${lines.length} ${LABELS.pastedLines})`
}
export const requestOf = (gathered: string): string => {
  const lines = gathered.split('\n').filter(line => line.trim())
  const newest = lines.slice(-REQUEST_LINES)
  const sizeOf = (text: string) => new TextEncoder().encode(text).length
  const leftOut = (n: number) => `(${n} ${n === 1 ? LABELS.earlierLeftOut[0] : LABELS.earlierLeftOut[1]})`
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
const str = (x: unknown): string =>
  typeof x === 'string' ? x : typeof x === 'number' || typeof x === 'boolean' ? String(x) : x == null ? '' : JSON.stringify(x)
const list = (x: unknown): unknown[] => (Array.isArray(x) ? x : [])
const obj = (x: unknown): Record<string, unknown> => (x !== null && typeof x === 'object' && !Array.isArray(x) ? (x as Record<string, unknown>) : {})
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
// The open plans a plan past the two may close, each by its plan and the words of its first task
const closesOf = (x: unknown): { plan: string; words: string }[] =>
  list(x).map(obj).map(c => ({ plan: str(c.plan), words: str(c.words) })).filter(c => c.plan && c.words)
const pieceOf = (x: unknown, items: Ledger, above: Set<string>, resolved: Map<string, string>) => {
  const l = obj(obj(x).ledger)
  return {
    lid: str(l.id),
    under: typeof l.step === 'number' ? list(l.rests).map(obj).map(r => str(r.id)) : [],
    parts: list(l.parts).map(obj).map(part => ({
      words: str(part.words), ask: str(part.ask), under: restingOn(part.rests, items, above, resolved),
      read: ['seen', 'person'].includes(str(obj(part.check).how)), // as `reading.cost` counts a piece's parts
      checked: obj(part.check).how === 'seen' ? str(obj(part.check).words) : '', // as `reading.part_claims` reads it
      kind: !str(part.ask) ? ('' as const)
        : obj(part.check).how === 'person' ? ('question' as const)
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
  // what rests on each found item: any row, part, check or other found item of the plan
  const a = p.amend === null || typeof p.amend !== 'object' ? null : obj(p.amend)
  const by = a ? ledger.get(str(a.by)) : undefined // the new command's item, which names the reading it replaces
  const rested = new Set([...list(p.items).map(obj).flatMap(i => [...resting(obj(i.ledger).rests), ...list(obj(i.ledger).parts).flatMap(part => resting(obj(part).rests))]),
    ...list(p.holds).flatMap(h => resting(obj(obj(h).ledger).rests)), ...found.flatMap(f => resting(f.rests))])
  return {
    id, kind: str(p.kind), place: str(p.place), items: list(p.items).map(each => itemOf(each, ledger, above, resolved, resting)),
    ...(str(obj(p.ledger).asked) ? { asked: str(obj(p.ledger).asked) } : {}),
    ...(closesOf(p.closes).length ? { closes: closesOf(p.closes) } : {}),
    holds: list(p.holds).map(holdOf), reason: r && { words: str(r.words), about },
    found: found.map(f => ({
      lid: str(f.id), words: str(f.words), declared: f.provenance === 'declared', rested: rested.has(str(f.id)),
      // the files it rests on, by the lines of them it names
      paths: [...new Set(list(f.rests).map(obj).filter(r => r.kind === 'lines').map(r => str(r.path)))],
    })),
    ...(a && by ? { amend: {
      target: str(a.target), base: str(a.base), replaces: str(a.replaces), piece: str(a.piece),
      words: str(by.words), reads: str(obj(by.check).words), command: str(obj(by.check).command),
    } } : {}),
  }
}
