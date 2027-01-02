// The line above the prompt and the /frame-loop command, as plain functions over the live file's text. The band
// draws only what bears value: at rest the tension of the whole tree with its total and a few counted flags; while a
// run goes on, what runs, its seconds and the counts the hooks know; a run whose hook went silent, said to have ended
// without a word; and an alert the hooks wrote, a failure or another hand's change. A naught is never drawn.
import { cells, padTo } from './cells'
import { forms, LABELS, many } from './labels'
import { nameOf, shown, shownLines } from './view'

// What runs now, as the hooks wrote it: its sentence, when it began and last wrote (seconds since the epoch), when
// its hook's limit ends it, and what it spent so far, said by `line` ('' for naught); and `ended`, where `line` found
// its process no longer runs it, why in a few words.
export type Now = { said: string; began: number; at: number; until: number; spent: string; ended?: string }
// The templates of time `line` hands from frameloop/words.py: the band counts the seconds and words none itself.
export type Units = { seconds: string; minutes: string; both: string }
// Files changed while a proposal waited in the picker and nothing of it was approved: the hooks' sentence for it,
// how many files, and the proposals that waited.
export type Unapproved = { said: string; files: number; proposals: string[] }
// counts: open, fulfilled, rest, unreviewed, skipped; `line` the last sentence the hooks wrote, for /frame-loop alone; `spent`
// what the checks of this session spent so far, tokens and model calls
// `plan`, where the root is a plan: its counts are then the person's tasks
export type Line = {
  line: string; counts: number[]; flags: number[]; alert: string; now: Now | null; spent: string; units: Units
  unapproved: Unapproved | null; plan: boolean
  check: boolean | null // whether the check is on, as `line` read the switch; null where it did not say
  faults: string[] // each standing fault's line, in the one shape, for /frame-loop while it stands
  tasks: string[] // each open task of the person's, then each addition that stands, as the block lists them, for /frame-loop
  added: string[] // how many additions stand, in the block's own words, for its first line; empty where none does
  left: boolean // whether one of them, or a look that gave no answer, is still to settle
  reports: { said: string; at: number }[] // what each check ended with, not drawn yet, and when it was told
  asks: string // the proposal the picker opens by itself to ask about, by its id; '' where there is nothing to ask
  reviewers: string[] // who the person chose to review, by the lenses each has, who gets the code and who is billed; none where the default reviews
}
const KEYS = ['open', 'fulfilled', 'rest', 'unreviewed', 'skipped'] as const
// What needs the person's eye, each counted: pieces done that wait on the switch, rows a change opened, files nobody
// asked for, and checks that did not hold.
const FLAGS = ['off', 'opened', 'outside', 'unplanned', 'failing', 'leftout', 'unlike', 'unlinked'] as const
// A run's hook writes at least every 10 seconds while it lives (frameloop/now.py, BEAT_SECONDS); one silent this
// long is taken as gone.
export const STALE_SECONDS = 45

const n = (x: unknown) => (typeof x === 'number' && Number.isFinite(x) ? Math.max(0, Math.floor(x)) : 0)
const time = (x: unknown) => (typeof x === 'number' && Number.isFinite(x) && x > 0 ? x : null)

export const nowOf = (x: unknown): Now | null => {
  if (x === null || typeof x !== 'object' || Array.isArray(x)) return null
  const v = x as Record<string, unknown>
  const began = time(v.began), at = time(v.at), until = time(v.until)
  if (typeof v.said !== 'string' || began === null || at === null || until === null) return null
  const ended = typeof v.ended === 'string' && v.ended ? { ended: shown(v.ended) } : {}
  return { said: shown(v.said), began, at, until, spent: typeof v.spent === 'string' ? shown(v.spent) : '', ...ended }
}

// No templates handed, as from no answer: a time is its bare number of seconds, never a unit of the band's own.
const BARE: Units = { seconds: '{n}', minutes: '{n}', both: '{m}:{n}' }
export const unitsOf = (x: unknown): Units => {
  const v = x !== null && typeof x === 'object' && !Array.isArray(x) ? (x as Record<string, unknown>) : {}
  const one = (k: keyof Units) => (typeof v[k] === 'string' ? shown(v[k] as string) : BARE[k])
  return { seconds: one('seconds'), minutes: one('minutes'), both: one('both') }
}
// How long a thing has run, in the templates handed: under a minute in seconds; from a minute in minutes and the
// seconds left, a whole minute in minutes alone.
export const duration = (seconds: number, units: Units): string => {
  const whole = Number.isFinite(seconds) ? Math.max(0, Math.floor(seconds)) : 0
  const filled = (template: string, slots: Record<string, number>) => template.replace(/\{(\w+)\}/g, (_, k: string) => String(slots[k] ?? ''))
  if (whole < 60) return filled(units.seconds, { n: whole })
  const minutes = Math.floor(whole / 60), left = whole % 60
  return left ? filled(units.both, { m: minutes, n: left }) : filled(units.minutes, { n: minutes })
}

export const unapprovedOf = (x: unknown): Unapproved | null => {
  if (x === null || typeof x !== 'object' || Array.isArray(x)) return null
  const v = x as Record<string, unknown>
  const ids = Array.isArray(v.proposals) ? v.proposals.filter((id): id is string => typeof id === 'string' && isPlain(id)) : []
  return typeof v.said === 'string' && v.said && n(v.files) > 0 && ids.length ? { said: shown(v.said), files: n(v.files), proposals: ids } : null
}

// One reviewer as `line` says them, after the lenses they have, where not every lens is theirs.
const whoOf = (who: { lenses?: unknown; said: string }): string =>
  [Array.isArray(who.lenses) ? who.lenses.filter((x): x is string => typeof x === 'string').map(name => nameOf({ name })).join(', ') : '', shown(who.said)].filter(Boolean).join(' · ')

export const lineOf = (text: string): Line => {
  let v: {
    line?: unknown; tension?: Record<string, unknown>; flags?: Record<string, unknown>; alert?: unknown; now?: unknown; spent?: unknown
    units?: unknown; unapproved?: unknown; parts?: Record<string, unknown>; faults?: unknown; tasks?: unknown; added?: unknown; left?: unknown; check?: unknown; reviewers?: unknown; asks?: unknown; reports?: unknown
  } = {}
  try {
    v = JSON.parse(text) ?? {}
  } catch {
    // no file, or one in mid-write: nothing to show
  }
  // never the word ready from a file: the band shows it by the counts alone, whatever a line says; a name that holds
  // it joined to another word, as get-ready, is a name and stays
  const said = typeof v.line === 'string' ? v.line.split(' · ').filter(piece => !/(^|\s)ready(?![\w-])/i.test(piece)).join(' · ') : ''
  const alert = typeof v.alert === 'string' ? shownLines(v.alert) : '' // a row a line, each made safe
  return {
    line: shown(said), counts: KEYS.map(k => n(v.tension?.[k])), flags: FLAGS.map(k => n(v.flags?.[k])), alert, now: nowOf(v.now),
    spent: typeof v.spent === 'string' ? shown(v.spent) : '', units: unitsOf(v.units), unapproved: unapprovedOf(v.unapproved),
    plan: v.parts !== null && typeof v.parts === 'object', check: typeof v.check === 'boolean' ? v.check : null,
    faults: Array.isArray(v.faults) ? v.faults.filter((x): x is string => typeof x === 'string').map(shownLines) : [], // a row a line
    tasks: Array.isArray(v.tasks) ? v.tasks.filter((x): x is string => typeof x === 'string').map(shown) : [],
    added: Array.isArray(v.added) ? v.added.filter((x): x is string => typeof x === 'string').map(shown) : [], left: v.left === true,
    reports: Array.isArray(v.reports) ? v.reports.filter(r => typeof r?.said === 'string' && Number.isFinite(r?.at)) : [],
    asks: typeof v.asks === 'string' && isPlain(v.asks) ? v.asks : '',
    reviewers: Array.isArray(v.reviewers) ? v.reviewers.filter(who => typeof who?.said === 'string').map(whoOf) : [],
  }
}

const total = (l: Line) => l.counts.reduce((a, b) => a + b, 0)
// A plan whose every task is settled, passed or closed by the person: none of it open.
const settled = (l: Line) => total(l) > 0 && (l.counts[0] ?? 0) === 0
const UNPLANNED = FLAGS.indexOf('unplanned')
const UNLINKED = FLAGS.indexOf('unlinked')
const FILES = [UNPLANNED, UNLINKED] as const // files changed while no piece was carried, each as it was first told
const literal = (text: string) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
// The notice a turn's end gives for files changed while no piece was carried, as `words.outside_plan` and
// `words.not_linked` make it.
const UNPLANNED_NOTICE = new RegExp(`^${literal(LABELS.name)} · \\d+ (?:${[...forms(LABELS.flags.unplanned), ...forms(LABELS.flags.unlinked)].map(literal).join('|')})$`)
// The alert the band draws: on a settled plan, none where it is that notice word for word, as the block told it once;
// else, where it is the notice word for word, as a first refresh carries it, the line the band draws at rest, so the
// first refresh and every later one say the same. A notice with any other detail is drawn as it came.
export const alertOf = (l: Line) => {
  if (!l.alert || !UNPLANNED_NOTICE.test(l.alert)) return l.alert
  if (settled(l)) return ''
  const notices = FILES.filter(i => l.flags[i]).map(i => `${LABELS.name} · ${many(l.flags[i] ?? 0, LABELS.flags[FLAGS[i] as 'unplanned' | 'unlinked'])}`)
  return notices.includes(l.alert) ? LABELS.name + restFlags(l) : l.alert
}
// What the band draws at rest after its name: only what asks for the person's eye, each flag counted, and never the
// tasks' counts or the spend, which /frame-loop gives; on a settled plan, not the files changed while no piece was
// carried either, as its block told them once.
export const restFlags = (l: Line) =>
  flagsText({ ...l, flags: l.flags.map((k, i) => ((FILES as readonly number[]).includes(i) && settled(l) ? 0 : k)) }).map(piece => ` · ${piece}`).join('')
// How long an approval's confirmation stands above the prompt, drawn dim, before it steps aside: the transcript keeps
// the approval, so the line needs it no longer than a glance.
export const CLOSING_SECONDS = 5
// Nothing running, no alert to draw and nothing for the person's eye: the band draws nothing, whatever the tasks
// count or the checks spent, so a plan at rest, or one settled, leaves the line above the prompt empty.
export const isQuiet = (l: Line) => l.now === null && !alertOf(l) && !restFlags(l)
// The whole tree's tension, its total said once: "1 of 6 passed", then each other state that is not naught, and the
// open ones beside them, where any are, so the line adds up; with nothing passed, no count of naught leads it, and
// the open ones are said where nothing else is. In a plan the counts are tasks, and the open ones always said: «1 of
// 3 tasks passed · 2 open», or with none passed «2 tasks open». Where the person closed any, the total leads with
// those settled, passed and closed together, then each part once: «8 of 8 tasks settled · 4 passed · 4 closed by
// you», so no one takes the closed for passed. Those not reviewed and those skipped come last, or alone where they are
// all.
export const tensionText = (l: Line): string[] => {
  const [open = 0, fulfilled = 0, rest = 0, unseen = 0, skipped = 0] = l.counts
  const tasks = (k: number) => (l.plan ? ` ${forms(LABELS.tasks)[k === 1 ? 0 : 1]}` : '')
  const last = ([[unseen, LABELS.counts.unreviewed], [skipped, LABELS.counts.skipped]] as const).filter(([k]) => k)
  const all = last.find(([k]) => k === total(l))
  if (all) return [`${all[0]} ${LABELS.of} ${all[0]}${tasks(all[0])} ${all[1]}`]
  const more = last.map(([k, said]) => `${k} ${said}`)
  if (rest) return [
    `${fulfilled + rest} ${LABELS.of} ${total(l)}${tasks(total(l))} ${LABELS.counts.settled}`,
    ...(fulfilled ? [`${fulfilled} ${LABELS.counts.fulfilled}`] : []),
    `${rest} ${LABELS.counts.rest}`,
    ...(open > 0 ? [`${open}${fulfilled ? '' : tasks(open)} ${LABELS.counts.open}`] : []),
    ...more,
  ]
  return [
    ...(fulfilled ? [`${fulfilled} ${LABELS.of} ${total(l)}${tasks(total(l))} ${LABELS.counts.fulfilled}`] : []),
    ...(open > 0 && (l.plan || fulfilled === 0) ? [`${open}${fulfilled ? '' : tasks(open)} ${LABELS.counts.open}`] : []),
    ...more,
  ]
}
// Each flag counted, but the switch, said once where work waits on it: the person reads tasks, never pieces.
const flagsText = (l: Line): string[] =>
  FLAGS.flatMap((k, i) => (!l.flags[i] ? [] : k === 'off' ? [LABELS.checkOff] : [many(l.flags[i] ?? 0, LABELS.flags[k])]))
// The whole summary /frame-loop gives: its name; the tree's tension, in a plan its tasks; how many additions stand,
// which change no task; what needs the person's eye; and what the checks of this session spent where they spent
// anything beside a plan's rows. The band at rest draws only `restFlags`.
export const restTail = (l: Line) =>
  [
    ...(total(l) ? tensionText(l) : []),
    ...l.added,
    ...flagsText(l),
    ...(total(l) && l.spent ? [l.spent] : []),
  ].map(piece => ` · ${piece}`).join('')
export const restText = (l: Line) => `${LABELS.name}${restTail(l)}`

// A run the band takes as ended: `line` found its process gone, or its hook silent past STALE_SECONDS, or its limit
// passed.
export const isEnded = (now: Now, seconds: number) => !!now.ended || seconds - now.at > STALE_SECONDS || seconds > now.until
// Whether the band asks `line` again for a run it draws as ended with no cause known, at most once a STALE_SECONDS
// from `asked`, its last ask: a hook the host stopped writes nothing more, so only `line` finds its process gone.
export const askAgain = (l: Line, seconds: number, asked: number) =>
  !!l.now && !l.now.ended && isEnded(l.now, seconds) && seconds - asked >= STALE_SECONDS
// While a run goes on: a frame of the spinner, moving each second, how long it has run and what it spent so far, then
// what runs, last, since it may quote a row's words and a cut at the end must take no count. An ended run puts its
// state before quoted words for the same reason.
export const nowText = (now: Now, seconds: number, units: Units): string => {
  if (isEnded(now, seconds)) {
    const ended = now.ended || LABELS.ended
    return [LABELS.name, ...(now.said.includes('«') ? [ended, now.said] : [now.said, ended])].join(' · ')
  }
  const frame = LABELS.spinner[Math.floor(seconds) % LABELS.spinner.length]
  // what runs first, then what it spent and for how long; words that quote a row last, so a cut takes only words
  const quotes = now.said.includes('«')
  const spent = now.spent ? [now.spent] : []
  return [`${frame} ${LABELS.name}`, ...(quotes ? [] : [now.said]), ...spent, duration(seconds - now.began, units), ...(quotes ? [now.said] : [])].join(' · ')
}

// The rows above the prompt while a plan waits in the picker, each with whether it warns: an alert, a row a line; a check
// that runs, with what it spent, or that ended with no word; and where the plan waits. None where there is nothing of it.
export type Row = { key: string; text: string; warns: boolean }
export const waitingRows = (l: Line, seconds: number, warned: string, waits: string): Row[] => [
  ...(warned ? warned.split('\n').map((each, n) => ({ key: `alert-${n}`, text: each || ' ', warns: true })) : []),
  ...(l.now ? [{ key: 'now', text: nowText(l.now, seconds, l.units), warns: isEnded(l.now, seconds) }] : []),
  ...(waits ? [{ key: 'waits', text: waits, warns: false }] : []),
]

// The host heads a command's answer with the command's name, so the answer leaves out the one its first line begins with:
// «frame-loop: The check is now on.» reads «frame-loop: frame-loop: …» on the screen otherwise.
export const answered = (text: string) => text.replace(new RegExp(`^${LABELS.name}(?:: | · )`), '')

// A line of the person's block in two: what stands before its words, as the mark, the state and a task's number, or the
// room before a line under them; and its words, which wrap under themselves. Python sets the words after the first two
// spaces in a row, so past LEAD cells those stood in the words, and the line hangs by the room before it alone.
const LEAD = 32
export const hung = (line: string): { lead: string; words: string } => {
  const lead = /^ {2,4}\S+(?: \S+)* {2,}(?:\d+ {2})?/.exec(line)?.[0] ?? ''
  const at = lead && cells(lead) <= LEAD ? lead : /^ */.exec(line)![0]
  return { lead: at, words: line.slice(at.length) }
}
// /frame-loop: the line at rest where it counts anything, no count of naught in it, each open task, the alert where
// there is one, each standing fault's line, never a turn's routine sentence, and what runs, where a run goes on; and
// never the tool's name alone: with nothing else to say and no proposal `held` in the picker, that there is no plan
// yet and what to do, the check where it is off, then what can be typed; with one held, what can be typed alone, as
// the pane says what waits.
export const commandText = (l: Line, seconds: number, held = false) => {
  const said = [
    ...(restTail(l) ? [restText(l)] : []),
    ...l.tasks, // each open task by its number and words, state first
    ...(l.alert ? [l.alert] : []),
    ...l.faults.filter(fault => fault !== l.alert),
    ...(l.now ? [nowText(l.now, seconds, l.units)] : []),
  ]
  const who = l.reviewers.map(each => `${LABELS.reviewer} · ${each}`) // last, and beside «no plan» too: it stands in every plan
  return [...(said.length ? said : held ? [usageText] : [noPlanText(l), usageRows]), ...who].join('\n')
}

// No plan yet, and what to do; then the check where `line` said it is off, as the usage after it says how to turn it
// on. Its being on bears nothing to do, so it is not said.
const noPlanText = (l: Line) => [LABELS.name, LABELS.noPlan, ...(l.check === false ? [LABELS.checkOff] : [])].join(' · ')

const WINDOWS_NAMES = new Set([
  'con', 'prn', 'aux', 'nul', 'clock$',
  ...Array.from({ length: 9 }, (_, n) => `com${n + 1}`),
  ...Array.from({ length: 9 }, (_, n) => `lpt${n + 1}`),
])
// A session id names a file only when it is a plain id, and on Windows no reserved name or other case collides.
export const isPlain = (id: string, windows = false) =>
  /^[A-Za-z0-9_-]{1,128}$/.test(id) &&
  (!windows || (id === id.toLowerCase() && !WINDOWS_NAMES.has(id)))

// What can be typed after the command: each line of the usage as the command and what it does, the list drawn of them
// in two columns, and the words the prompt offers for the letters typed so far. The host puts the command's name before
// an answer's first line, so the list alone stands under its heading. A word is offered only where nothing follows the
// cursor, as the host writes it over what stands before it, and never once it is whole.
const [HEADING, ...LINES] = LABELS.usage.split('\n')
const TYPED = LINES.map(line => ({ command: line.split('  ')[0]!, does: line.split('  ')[1]! }))
const WIDEST = Math.max(...TYPED.map(each => cells(each.command)))
export const usageRows = TYPED.map(({ command, does }) => `${command}${padTo(command, WIDEST)}  ${does}`).join('\n')
export const usageText = `${HEADING}\n${usageRows}`
export const completions = (text: string, cursor: number): { text: string; description: string }[] => {
  const typed = /^\/frame-loop[ \t]+(\S+)$/.exec(text.slice(0, cursor))?.[1]?.toLowerCase()
  if (!typed || text.slice(cursor).trim()) return []
  return TYPED.map(({ command, does }) => ({ text: command.split(' ')[1] ?? '', description: does }))
    .filter(word => word.text !== typed && word.text.startsWith(typed))
}

export type Command = { kind: 'show' } | { kind: 'settings' } | { kind: 'switch'; to: 'on' | 'off' } | { kind: 'again'; of: string } | { kind: 'say'; text: string }
const MORE = /^again(?:\s+([0-9a-z]+))?$/ // one more attempt of a reviewer asked once a step: with no name, what there is to give
export const commandOf = (args: string, isPerson: boolean): Command => {
  const a = args.trim().toLowerCase()
  if (a === '') return { kind: 'show' }
  const more = MORE.exec(a)
  if (a !== 'on' && a !== 'off' && a !== 'settings' && !more) return { kind: 'say', text: usageText }
  if (!isPerson) return { kind: 'say', text: LABELS.personOnly }
  if (more) return { kind: 'again', of: more[1] ?? '' }
  return a === 'settings' ? { kind: 'settings' } : { kind: 'switch', to: a as 'on' | 'off' }
}
