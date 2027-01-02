import { expect, mock, test } from 'claude-code/testing'

import { shownNow } from '../hooks/band/frameloop'
import { LABELS, many } from '../hooks/band/labels'
import { answered, CLOSING_SECONDS, STALE_SECONDS } from '../hooks/band/line'
import { approvedTold, closedTold, INPUT } from '../hooks/band/picker'
import { barLine, rowLines } from './drawn'
import { begun } from './node/pane'

// The shell, through the engine's own kit (`claude plugin test .`). Each hook here stands for the engine.
// The kit runs no process, so the fake `hooks/hand.sh` is the `process.run` hook below: it plays
// each verb as the contract has it, from the files of a made-up home. No test reaches a real home:
// every file the band asks for outside /made-up/ is refused and counted in `reached`.
const HOME = '/made-up/home'
const FOLDER = `${HOME}/.frame/claude/notes-0123456789abcdef`
// The templates of time `line` hands from frameloop/words.py's TIME_UNITS.
const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' }
const DATA = `${HOME}/plugin-data`
const ROOT = '/made-up/notes'
const folderOf = (root: string) => (root === ROOT ? FOLDER : `${FOLDER}-${root.split('/').pop()}`) // each project's own
const TOOL = 'mcp__frame-loop__propose'
const BAND = {
  plugin: 'frame-loop', component: 'AbovePrompt', requestId: 'band',
  props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 30, bodyColumns: 78, scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const
// The picker's pane as the host seats it, docked with the keyboard given it, unless a test says other.
const PANE = {
  plugin: 'frame-loop', component: 'Pane', requestId: 'picker',
  props: { title: 'frame-loop · pick', isFocused: true, bodyColumns: 78, placement: 'dock', scroll: { offset: 0, bodyRows: 40 }, view: {} },
} as const

const SAID = 'a smal cli app for notes, add saves a note and --list prints them numberd'
const QUESTION = '«add saves a note» may not hold. Is that fine?'
// A task of the person's, above the pieces, with the session's own question where it asks one.
const task = (id: string, words: string, ask?: string) => ({ words, of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
  ...(ask ? { ask } : {}), ledger: { id, layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] } })
// The plan the Python side builds from the ledger the call carries: two tasks of the person's, the first carried by a
// piece of one part, the second asking the one question, as no piece carries it yet.
const PLAN = {
  kind: 'piece', place: '', title: 'notes', holds: [], split: null, options: null, reason: null, found: [],
  items: [
    task('UP1', 'add saves the note it is given'),
    task('UP2', '--list prints every note, numbered from 1', QUESTION),
    { words: 'add keeps each note in the file.', of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
      ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [{ id: 'IM1', layer: 'implementation', role: 'implementation',
        provenance: 'proposed', status: 'proposed', rests: [], words: 'add appends the note to the file.', check: { how: 'seen', words: 'The file holds it.' } }] } },
  ],
}
// The same plan asking nothing, so OK is offered as it opens; and asking of both tasks.
const QUIET = { ...PLAN, items: PLAN.items.map(({ ask: _ask, ...it }: any) => it) }
const BOTH = { ...PLAN, items: PLAN.items.map((it: any, k: number) => (k === 0 ? { ...it, ask: QUESTION } : it)) }

type Ran = { exitCode: number; stdout: string; stderr: string }
type Given = {
  faults?: string[]; approve?: () => Ran | Promise<Ran>; files?: Record<string, string>; stored?: Record<string, unknown>; now?: number
  check?: 'on' | 'off'; drop?: boolean; narrow?: boolean
  full?: string // why `show` says a plan cannot be approved now, as two others are open: its approval is refused for it
  blocking?: string[] // the rows still open in those two
  filters?: string[] // the Git filters nobody answered for, as `show` reads them now: a yes to others is refused
  shows?: () => Promise<void> // `show` answers only then
  answers?: () => Promise<void> // their answer about those is written only then
  limits?: unknown[] // what a lens's own reviewer may be held to, as the verb `reviewer` offers it
  gate?: boolean // the Python side gives the prompt for a request before it keeps a ledger, as `propose` does
  refusing?: string // `propose` refuses with this sentence
  aside?: string // `where` refuses with this sentence, as outside a git repository
  sieve?: string // the request and the sieve `show` answers with each plan
  versions?: () => Promise<boolean> // `models` answers only then, whether a version is another than was kept
  whereHangs?: boolean // `where` answers nothing, as a Python start that is stuck
  slowRead?: number // the band's read of a proposal answers this many real milliseconds late, as on a slow runner
  moved?: Record<string, string> // a proposal whose rows moved since: the id `show` answers it under now, or '' for gone
  fresh?: Record<string, unknown> // `line` with no live file yet: the line as the frame stands, as the start hook runs
  behind?: () => Promise<string> // the check of a turn's end, which the host runs in the background: its report, when
  promptWaits?: () => Promise<void> // the prompt's own hook, held while a check's commands run
  enters?: (text: string) => Promise<void> | undefined // a message sent enters the turn only then
  bare?: boolean // no conversation to place a row in, as a host with none
  takes?: boolean // `show` answers the switch as the last prompt's hook took it, as the watch does, not as last written
  calls?: () => string // what keeps the switch from being written now, a call that runs, or nothing
  root?: () => string // the session's project root now, which the host's /cd moves; `where` answers a folder for each
  newer?: 'on' | 'off' // the person's newer answer, from another window, which one that waited finds
  agents?: () => unknown // what the host answers of the agents of the session, else one of each state
  door?: () => unknown // what the door of the plugin Crossings answers, whose tools the session has only with it
  left?: Record<string, unknown> // the answers that waited as the band's module was reloaded
  picked?: unknown // the picker as it stood then
  approved?: (word: string) => Ran | undefined // what is found saved of an OK that gave no answer; unknown where nothing is said
  storeFails?: () => boolean // the host's store cannot be read now
  looks?: () => Promise<void> | undefined // what a look waits for before it answers
  hangs?: () => boolean // a look now runs until it is cut at its time, as on a computer too busy to start it
  locked?: number // this many looks with a word are refused, as a hook's write holds the watch's lock a moment
  router?: string // why the person’s router offers no model, nothing where it does
  refuses?: boolean // a choice of who reviews is refused for good, as inside a hook
  lenses?: Record<string, unknown>[] // what the reviews of a plan may look for, as `show` answers it, and the settings then
}
const GONE = 'what it names is no longer in the plan'
const LATE: Ran = { exitCode: 1, stdout: '', stderr: 'late' } // a run cut at its time
// Real time, which the host's own clock never moves: a slow runner, or a wait for what is read.
const pause = (ms: number) => new Promise<void>(done => (globalThis as any).setTimeout(done, ms))
const ok = (out: unknown, exitCode = 0): { value: Ran } => ({ value: { exitCode, stdout: JSON.stringify(out), stderr: '' } })

// What the verb with no words offers the settings pane: Claude's own, the session's and one of the router's.
const OFTEN = { asked: 'frequency', every: 'every revision', once: 'once per step' }
const CHOICES = [
  { model: 'opus', who: 'opus', costs: 'code sent to Anthropic · on your Claude sign-in', said: 'opus · code sent to Anthropic · on your Claude sign-in', efforts: ['low', 'medium', 'high'] },
  { model: null, who: 'this session’s own model', costs: 'code sent to Anthropic · on your Claude sign-in', said: 'this session’s own model · code sent to Anthropic · on your Claude sign-in', efforts: [] },
  { model: 'openrouter/made-up/large', who: 'openrouter/made-up/large', costs: 'code sent to made-up · billed to your router’s account', said: 'openrouter/made-up/large · code sent to made-up · billed to your router’s account', efforts: ['low', 'medium', 'high'] },
]

// Who reviews as `show` and `line` answer it: none for the default.
const named = (who: any): string =>
  `${who?.model ?? 'this session’s own model'} · code sent to made-up`
// And as `line` gives /frame-loop each reviewer they chose, none where they chose nobody.
const toldOf = ({ reviewer, security }: any) => (security !== 'scope'
  ? [{ lenses: ['scope'], said: named(reviewer) }, { lenses: ['security'], said: named(security) }]
  : reviewer?.model === 'opus' && reviewer.effort === 'medium' ? [] : [{ lenses: [], said: named(reviewer) }])
const world = async ($: any, on: any, given: Given = {}) => {
  const seen = {
    session: 's1', // the conversation's id, another once it is cleared
    ran: [] as string[][], inits: [] as any[], commands: [] as any[], files: { ...given.files } as Record<string, string>,
    submitted: [] as string[], origins: [] as any[], reached: [] as string[], focused: [] as any[],
    uiCalls: [] as string[], registered: [] as { name: string; description: string }[],
    copies: { 'approved.json': null, switch: null } as Record<string, string | null>, contexts: [] as (readonly string[] | undefined)[],
    order: [] as string[], looks: [] as (string | undefined)[], forged: [] as string[], check: given.check ?? 'on',
    lookArgs: [] as string[][], untils: [] as [string, number][], refused: 0, opened: [] as any[], closed: 0, up: false, placed: false, holding: true, narrow: given.narrow ?? false,
    paneChecks: 0,
    stops: [] as Record<string, unknown>[], prompts: [] as Record<string, unknown>[], asked: [] as unknown[], spawned: [] as { argv: readonly string[]; input?: string }[], logs: [] as string[], rows: [] as string[],
    next: undefined as Record<string, unknown> | undefined, // what the Python side builds from the ledger sent now
    refusing: given.refusing ?? '', // the sentence `propose` refuses with now, none where it keeps the ledger
    version: '', // what follows the name of their own Opus, once Claude Code told it
    names: '', // the digest a kept plan names its request by
    taken: given.check ?? 'on', // the switch as the last prompt's hook took it
    drawn: 0, // the newest report the band said it drew, as the mark on the machine keeps it
    answers: undefined as unknown, // the answers that wait, as the host keeps them
    picker: undefined as unknown, // and the picker
    reviewer: { model: 'opus', effort: 'medium' } as { model: string; effort: string | null } | null, // who reviews now
    security: 'scope' as 'scope' | { model: string; effort: string | null } | null, // and who reviews that lens
  }
  const inside = (path: string) => {
    if (path.startsWith('/made-up/')) return
    seen.reached.push(path)
    throw new Error('outside the made-up home')
  }
  on('fs.read', async (_: unknown, e: { path: string }) => {
    inside(e.path)
    if (given.slowRead && e.path.includes('/proposals/')) await pause(given.slowRead)
    return seen.files[e.path] === undefined ? { deny: 'ENOENT' } : { value: seen.files[e.path] }
  })
  on('fs.write', (_: unknown, e: { path: string; text: string }) => {
    inside(e.path)
    seen.files[e.path] = e.text
    return { value: undefined }
  })
  on('process.hookEnv', () => ({ value: { CLAUDE_PLUGIN_DATA: DATA, CLAUDE_PROJECT_DIR: ROOT } }))
  on('process.run', async (_: unknown, e: { argv: readonly string[]; init?: { stdin?: string } }) => {
    const asked = e.argv[0] === 'bash' ? e.argv.slice(1) : e.argv // Git Bash is the Windows wrapper, not the verb
    const argv = asked.at(-2) === '--until' ? asked.slice(0, -2) : asked // the time an OK has, by the band's clock
    if (argv !== asked) seen.untils.push([asked[1]!, Number(asked.at(-1))])
    seen.ran.push([...argv])
    seen.inits.push(e.init)
    seen.order.push(argv[1] ?? '')
    const [, verb, ...args] = argv
    if (verb === 'where' && given.whereHangs) return new Promise(() => undefined)
    const at = given.root ? folderOf((e.init as any).cwd) : FOLDER // the project it runs in, each with proposals of its own
    if (verb === 'where' && given.root) return ok({ folder: at })
    if (verb === 'where') return given.aside ? ok({ folder: null, said: given.aside }, 1) : ok({ folder: FOLDER })
    if (verb === 'propose') {
      const draft = JSON.parse(seen.files[args[0] ?? ''] ?? '{}') as Record<string, unknown>
      if (given.gate && !(draft.laid as string[]).includes(`laid:${draft.asked}`)) { // the prompt for this request first, and nothing kept
        return ok({ id: null, path: null, faults: [], lay: `${draft.asked}\n\nLay it out.`, laid: `laid:${draft.asked}`, said: 'Nothing of this call is kept.' })
      }
      if (seen.refusing) return ok({ id: null, path: null, faults: [], said: seen.refusing }, 1)
      if (given.faults) return ok({ id: '', path: '', faults: given.faults, said: 'The proposal has faults.' }, 1)
      const id = `p${given.root ? 1 + Object.keys(seen.files).filter(path => path.startsWith(`${at}/proposals/`)).length : seen.ran.filter(a => a[1] === 'propose').length}`
      const { asked: _asked, laid: _laid, ...fields } = draft
      seen.files[`${at}/proposals/${id}.json`] = JSON.stringify({ id, ...(seen.next ?? { kind: 'piece', place: '', holds: [], ...fields }) })
      return ok({ id, path: `${at}/proposals/${id}.json`, faults: [], said: `Stored as ${id}.`, ...(seen.names ? { laid: seen.names } : {}) })
    }
    if (verb === 'amend') { // an amend kept as the plan it rebuilds
      const path = `${FOLDER}/proposals/a1.json`
      seen.files[path] = JSON.stringify({ id: 'a1', ...AMEND })
      return ok({ id: 'a1', path, faults: [], said: 'Stored as a1.' })
    }
    if (verb === 'line') { // the line as the hooks wrote it, where the watch recorded that write: a forged one is none
      const text = seen.files[`${at}/live/${args[0]}.json`]
      if (text === undefined && given.fresh) return ok({ flags: {}, faults: [], tasks: [], ...given.fresh })
      if (text === undefined || seen.forged.includes(text)) return ok({ line: null })
      const { line, tension, flags, alert, now, spent, units, unapproved, faults, tasks, parts, asks, reports, keeps, left } = JSON.parse(text) // spend as `line` says it
      const switched = seen.check === 'on' && flags?.off ? { ...flags, off: 0 } : flags // as `line` lets the off flag go once on
      return ok({ line, tension, flags: switched ?? {}, alert: alert ?? null, now: now ?? null, spent: spent ?? '', units: units ?? UNITS, unapproved: unapproved ?? null, faults: faults ?? [], tasks: tasks ?? [], parts: parts ?? null, asks: asks ?? null, reviewers: toldOf(seen),
        reports: (reports ?? []).filter((each: any) => each.at > seen.drawn), ...(keeps ? { keeps } : {}), ...(left ? { left } : {}) })
    }
    if (verb === 'show') { // the proposal and its examination as the files hold them, with the digests they are shown by
      await given.shows?.()
      const now = given.moved?.[args[0] ?? ''] ?? args[0]
      if (now === '') return ok({ proposal: null, gone: GONE, said: 'It is gone.' }, 1)
      const held = seen.files[`${at}/proposals/${now}.json`]
      if (held === undefined) return ok({ proposal: null, said: 'No such proposal.' }, 1)
      const full = JSON.parse(held).kind === 'close' ? '' : given.full ?? '' // a close opens no plan
      return ok({ proposal: JSON.parse(held), shown: await shownNow(held), check: given.takes ? seen.taken : seen.check, full, blocking: full ? given.blocking ?? [] : [], filters: given.filters ?? [], ...(given.sieve ? { sieve: given.sieve } : {}),
        lenses: (given.lenses ?? []).map(l => ({ ...l, ...(l.name === 'security' && seen.security === 'scope' ? { by: 'same as Scope' } : { by: named(l.name === 'security' ? seen.security : seen.reviewer), apart: l.name === 'security' }) })) })
    }
    if (verb === 'approve') {
      if (given.full && JSON.parse(seen.files[`${at}/proposals/${args[0]}.json`] ?? '{}').kind !== 'close') return ok({ written: [], approved: 0, said: `frame-loop: approve · nothing written · ${given.full}` }, 1)
      const yes = args.includes('--filters') ? args[args.indexOf('--filters') + 1] : 'off'
      if (yes !== 'off' && yes !== JSON.stringify(given.filters)) return ok({ written: [], approved: 0, said: 'The proposal changed after it was shown.' }, 1)
      if (given.approve) {
        const ran = await given.approve()
        return ran === LATE ? { deny: 'frame-loop: $.process.run(hand.sh) aborted: still running after 60000ms' } : { value: ran }
      }
      seen.copies = { ...seen.copies, 'approved.json': `ticks-${seen.ran.length}` } // the writer wrote them
      return ok({ written: ['.frame/frame.json'], approved: 2, counted: '2 tasks', said: 'I approved 2 rows.', word: seen.copies })
    }
    if (verb === 'approved') { // what was saved of an OK that gave no answer, asked with the word the band holds
      const ran = await given.approved?.(e.init?.stdin ?? '')
      if (ran === LATE) return { deny: 'frame-loop: $.process.run(hand.sh) aborted: still running after 15000ms' }
      if (ran?.exitCode === 0 && JSON.parse(ran.stdout).word) seen.copies = { ...JSON.parse(ran.stdout).word } // as it stands in the files
      return ran ? { value: ran } : ok({ written: [], approved: 0, unknown: true }, 1)
    }
    if (verb === 'reviewer') { // who reviews, and who could; or the person's choice, written, refused or waiting
      const waits = args.length ? given.calls?.() : ''
      if (waits) return ok({ reviewer: seen.reviewer, said: 'frame-loop: reviewer · refused · a Bash call is out', busy: true, waits }, 1)
      if (args.length && given.refuses) return ok({ reviewer: seen.reviewer, said: 'frame-loop: reviewer · refused · inside a hook' }, 1)
      const of = args[0] === 'security' ? args.shift() : undefined // a lens's own, beside the plan's rows'
      const to = args[0] === 'session' ? null : args[0] === 'scope' ? 'scope' : { model: args[0] ?? '', effort: args[1] ?? null }
      if (args.length && of) seen.security = to
      else if (args.length) seen.reviewer = to as typeof seen.reviewer
      const whoOf = (by: typeof to) => (by === 'scope' ? 'same as Scope' : by ? [by.model, by.effort].filter(Boolean).join(' at ') : 'this session’s own model')
      const said = (by: typeof to, name = '') => `frame-loop: reviewer · ${name ? `${name} · ` : ''}${whoOf(by)}`
      if (args.length) return ok({ reviewer: of ? seen.security : seen.reviewer, said: said(of ? seen.security : seen.reviewer, of) })
      const lenses = [['scope', seen.reviewer], ['security', seen.security]].map(([name, by]: any) =>
        ({ name, reviewer: by, who: whoOf(by), said: said(by, name === 'scope' ? '' : name) }))
      return ok({ reviewer: seen.reviewer, said: said(seen.reviewer), router: given.router ?? null,
        choices: CHOICES.map(each => (each.model === 'opus' ? { ...each, who: `${each.who}${seen.version}` } : each)),
        at: '{model} at {effort}', thinks: 'effort', often: OFTEN, same: { model: 'scope', who: 'same as Scope', costs: 'reviewed together with Scope, in one call', said: 'same as Scope · reviewed together with Scope, in one call', efforts: [] },
        limits: given.limits ?? [], limited: 'limits',
        lenses: given.lenses ? lenses : lenses.slice(0, 1) })
    }
    if (verb === 'filters') {
      await given.answers?.()
      return ok({ filters: args[0], said: 'Git filters are not trusted.' })
    }
    if (verb === 'again') {
      const waits = args.length ? given.calls?.() : ''
      if (waits) return ok({ said: 'frame-loop: again · refused · a Bash call is out', busy: true, waits }, 1)
      return ok({ said: args.length ? 'frame-loop: again · one more attempt · security' : 'frame-loop: again · how\n  3fa2c1 · security' })
    }
    if (verb === 'drawn') { // each report up to this one stands in the transcript: given no more
      seen.drawn = Number(args[1])
      return ok({ drawn: true })
    }
    if (verb === 'models') return ok({ changed: (await given.versions?.()) ?? false }) // which version each model is now
    if (verb === 'stop') return ok({ stopping: true }) // the person's off, asked of the check behind the prompt
    if (verb === 'switch') {
      const waits = given.calls?.() // what keeps the person's hand from writing now, as `_by_hand` says it
      if (waits) return ok({ switch: seen.check, said: 'frame-loop: switch · refused · a Bash call is out', busy: true, waits }, 1)
      if (given.newer && args.includes('--given')) {
        seen.check = given.newer
        return ok({ switch: given.newer, said: given.newer === 'on' ? 'frame-loop: The check is on.' : 'frame-loop: The check is off. Commands still run.' })
      }
      seen.check = args[0] === 'on' ? 'on' : 'off'
      seen.copies = { ...seen.copies, switch: `${args[0]}\n` }
      return ok({ switch: args[0], said: args[0] === 'on' ? 'frame-loop: The check is on.' : 'frame-loop: The check is off. Commands still run.', word: seen.copies }) // as words.SWITCHED and SWITCHED_OFF
    }
    if (verb === 'look') { // the look as the contract has it: the word sent puts back each copy that says other
      const sent = e.init?.stdin ?? ''
      seen.looks.push(sent)
      seen.lookArgs.push(args)
      await given.looks?.()
      if (given.hangs?.()) {
        await clock.advance((e.init as any).timeoutMs)
        return { deny: 'frame-loop: $.process.run(hand.sh) aborted: still running' }
      }
      if (sent && (given.locked ?? 0) > seen.refused) { // a hook's write holds the lock: refused, and said so
        seen.refused += 1
        return ok({ restored: [], locked: true, said: 'frame-loop: look · refused · lock held' }, 1)
      }
      if (!sent) return ok({ copies: seen.copies, digests: Object.fromEntries(Object.entries(seen.copies).map(([k, v]) => [k, v && `sha-${v}`])) })
      const word = JSON.parse(sent) as Record<string, string | null>
      if (word['approved.json'] === 'kept-by-an-older-release') return ok({ restored: [], dropped: true, said: 'Set aside.' })
      const restored = Object.keys(seen.copies).filter(k => seen.copies[k] !== word[k])
      seen.copies = { ...word }
      return ok(restored.length ? { restored, said: `Put back: ${restored.join(', ')}.` } : { restored })
    }
    return ok({}, 2)
  })
  const stored = new Map<string, unknown>(Object.entries(given.stored ?? {})) // the host's own store, apart from every file
  on('store.get', (_: unknown, e: { key: string }) => (given.storeFails?.() ? { deny: 'EIO' } : { value: stored.get(e.key) }) as any)
  on('store.set', (_: unknown, e: { key: string; value: unknown }) => {
    stored.set(e.key, e.value)
    return { value: undefined }
  })
  on('session.root', () => ({ value: given.root?.() ?? ROOT }))
  on('session.id', () => ({ value: seen.session }))
  on('turn.start', (_: unknown, e: { turnId: string }) => ({ turnId: e.turnId }) as any)
  on('agent.list', () => given.agents?.() ?? ({ value: [['runs', 'running'], ['waits', 'waiting'], ['done', 'completed'], ['broke', 'failed'], ['stopped', 'killed']]
    .map(([id, status]) => ({ id, status })) as any }))
  on('tool.list', () => ({ value: [{ name: 'Bash' }, ...(given.door ? [{ name: 'mcp__plugin_crossings_door__mark' }] : [])] as any }))
  on('mcp.call', (_: unknown, e: unknown) => {
    seen.asked.push(e)
    // the host runs our hooks around a call of the band's own too, and each writes the live file as that event has it
    const at = `${FOLDER}/live/s1.json`, { keeps, ...rest } = JSON.parse(seen.files[at] ?? '{}')
    seen.files[at] = JSON.stringify({ ...rest, at: (rest.at ?? 0) + 0.1 })
    return given.door?.() as any
  })
  if (given.left) { // what the host kept of them over the reload, until the band writes them again
    let kept: unknown = { shape: 'answers-1', value: given.left }
    on('state.get', { plugin: 'frame-loop', key: 'answers' }, () => ({ value: { value: kept, version: 1 } }))
    on('state.set', { plugin: 'frame-loop', key: 'answers' }, (_: unknown, e: { value: unknown }) => {
      kept = e.value
      seen.answers = e.value
      return { value: { isSet: true, version: 1 } }
    })
  }
  if (given.picked) {
    let held: unknown = { shape: 'picker-6', value: given.picked }
    on('state.get', { plugin: 'frame-loop', key: 'picker' }, () => ({ value: { value: held, version: 1 } }))
    on('state.set', { plugin: 'frame-loop', key: 'picker' }, (_: unknown, e: { value: unknown }) => {
      held = e.value
      seen.picker = e.value
      return { value: { isSet: true, version: 1 } }
    })
  }
  on('tool.register', (_: unknown, e: { name: string; description: string }) => {
    seen.registered.push({ name: e.name, description: e.description })
    return { value: { tool: `mcp__frame-loop__${e.name}` } }
  })
  on('command.register', (_: unknown, e: { name: string }) => {
    seen.commands.push(e)
    return { value: { command: e.name } }
  })
  // The pane as the host keeps it: opened, drawn, or left undrawn while the terminal is too narrow for a pane nobody
  // asked for (the person's own open, which the test stands for by widening it), listed, and closed.
  on('ui.open', (_: unknown, e: unknown) => {
    seen.opened.push(e)
    seen.up = true
    seen.placed = seen.placed || !seen.narrow
    return { value: seen.placed ? { isPlaced: true } : { isPlaced: false, reason: 'unasked below 144 columns (100 now)' } }
  })
  on('ui.close', () => {
    seen.uiCalls.push('close')
    seen.closed++
    seen.up = false
    seen.placed = false
    return { value: undefined }
  })
  on('ui.panes', () => {
    seen.uiCalls.push('panes')
    seen.paneChecks++
    return { value: seen.up ? [{ id: 'picker', title: 'frame-loop · pick', isShown: true, isFocused: seen.holding, isPlaced: seen.placed }] : [] }
  })
  on('ui.focus', { plugin: '*' }, (_: unknown, e: any) => { // the pane holds the keyboard where the person gave it: the band's own ask, or the host's move
    seen.focused.push(e)
    seen.uiCalls.push(`focus:${e.origin === undefined ? e.key : e.element ?? ''}`)
    const answer = seen.holding ? {} : { deny: 'the pane does not hold the keyboard' }
    return e.origin === undefined ? { value: answer } : answer
  })
  on('ui.scroll', (_: unknown, e: any) => (e.origin === undefined ? { value: {} } : {})) // the host's window, which the band moves itself
  on('prompt.submit', async (_: unknown, e: { text: string; context?: readonly string[]; origin?: unknown }) => {
    if (given.drop) return { drop: 'not now' } // a hook beneath the band's: the line never enters
    seen.taken = seen.check // the prompt's hook takes the switch
    seen.submitted.push(e.text)
    seen.origins.push(e.origin)
    seen.contexts.push(e.context)
    await given.enters?.(e.text)
    return { text: e.text, ...(e.context ? { context: e.context } : {}) }
  })
  on('turn.complete', (_: unknown, e: { answer: string }) => ({ text: e.answer }))
  on('session.start', (_: unknown, e: { cwd: string }) => ({ cwd: e.cwd }))
  on('classic.UserPromptSubmit', async (_: unknown, e: Record<string, unknown>) => { // the prompt's hooks beneath the band
    seen.prompts.push(e)
    await given.promptWaits?.()
    return {}
  })
  on('classic.Stop', (_: unknown, e: Record<string, unknown>) => { // the turn's end hook, beneath the band: it reads the copies as the band left them
    seen.order.push('Stop hook')
    seen.stops.push(e)
    const path = `${FOLDER}/live/s1.json`
    void given.behind?.().then(said => { // the hook beside it, in the background: its report goes into the live file
      const held = JSON.parse(seen.files[path] ?? '{"line":"","tension":{}}')
      seen.files[path] = JSON.stringify({ ...held, reports: [...(held.reports ?? []), { said, at: ++reported }] })
    })
    return {}
  })
  let reported = 0
  on('process.spawn', async function* (_: unknown, e: { argv: readonly string[]; input?: string }) { // a hook of ours the band starts
    seen.spawned.push(e)
    yield { stream: 'stdout', text: '{}' }
    return { value: { code: 0, signal: null } }
  })
  on('ui.log', (_: unknown, e: { text: string; to?: string }) => { // the transcript's lines; the debug log is no one's screen
    if (e.to !== 'debug') seen.logs.push(e.text)
    return { value: undefined }
  })
  on('ui.place', (_: unknown, e: { id: string }) => { // the host's conversation, which the kit holds none of
    if (given.bare) return { value: { isPlaced: false, reason: 'no conversation' } }
    seen.rows.push(e.id)
    return { value: { isPlaced: true, requestId: `placed:${e.id}` } }
  })
  on('ui.render', ($: any, e: any) => { // the engine's own row, where the band draws none
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  const clock = mock.clock(on, given.now === undefined ? undefined : { now: given.now })
  await $.session.start({ cwd: ROOT, surface: 'terminal', isInteractive: true })
  // The propose tool as the model calls it: it answers once the proposal is kept, and the check it started runs on.
  // `fields` stands for what the Python side builds and keeps from the ledger the call carries.
  const propose = async (fields: Record<string, unknown> = PLAN) => {
    seen.next = fields
    const called = await $.tool.call({ tool: TOOL, ...fields } as any)
    seen.next = undefined
    await clock.settle()
    return called
  }
  // A move of the pane's ring as the host raises it, the person's by default; the kit has no ring of its own.
  const ring = async (element: string | undefined, origin: 'person' | 'plugin' = 'person') => {
    const done = await $.ui.focus({ component: 'Pane', requestId: 'picker', ...(element === undefined ? {} : { element, plugin: 'frame-loop' }),
      origin: origin === 'person' ? { kind: 'person' } : { kind: 'plugin', name: 'frame-loop' } } as any).catch(() => undefined)
    await clock.settle()
    return done
  }
  // A key the host's window would move by, as it raises it: an arrow a row, a page key the body's rows, a wheel's tick.
  const scroll = async (by: number, pointer = false) => {
    const done = await $.ui.scroll({ component: 'Pane', requestId: 'picker', offset: 0, by, bodyRows: 40, contentRows: 40, origin: { kind: 'person' },
      ...(pointer ? { pointer: { column: 3, row: 3 } } : {}) } as any).catch(() => undefined)
    await clock.settle()
    return done
  }
  // The pane gone from the host's list: the kit raises no person's close (esc), so a close the band did not hear
  // stands for it here; the hook itself is the picker's `closed` (tests/node/picker.spec.ts) and the live check's.
  const gone = async () => {
    await clock.advance(1000) // listed once
    seen.up = false
    await clock.advance(1000)
  }
  return { seen, clock, stored, propose, ring, scroll, gone }
}
// A command as the person types it at the prompt, or as anyone else runs it.
const typed = (args: string, kind = 'composer') =>
  ({ command: 'frame-loop', args, origin: { kind }, presentation: { isFullscreen: false, columns: 100 } }) as any
// The picker as a call's result says it stands: the proposal it shows.
const holds = (id: string) => `${LABELS.pickerNow} ${LABELS.pickerHolds} ${id} · ${LABELS.counts.open}`
const verbs = (seen: { ran: string[][] }) => seen.ran.map(a => a[1])
const HAND = expect.stringMatching(/^\/.+\/hooks\/hand\.sh$/) // the plugin's own launcher, by its absolute path
// The session's withdrawal at a message of theirs; `asks` is whether it says that message asks for it, left out where undefined.
const dropping = async ($: any, id: string, words: string, ...asks: unknown[]): Promise<any> =>
  $.tool.call({ tool: 'mcp__frame-loop__withdraw', id, words, asks_to_drop: asks.length ? asks[0] : true } as any)
// A prompt as the person sends it, and a turn's end of the main loop.
const said = (text: string) => ({ text, wait: false, origin: { kind: 'composer' } }) as any
const ended = { answer: 'Done.', durationMs: 5, isAborted: false, turnId: 't1', reason: 'answer' } as any
const flat = (x: any): string => (typeof x === 'string' ? x : (x.children ?? []).map(flat).join('') + (x.props?.label && !x.children?.length ? x.props.label : ''))
const rowText = (x: any): string => flat(x).trim() // the words of such a row, without the room that fills it
// The band as drawn, each line its text, with every colour left out: what the person reads.
const band = async ($: any) => {
  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  const tree = await ui.drawn()
  const ours = (tree.children ?? []).filter((child: any) => flat(child) !== 'engine')
  const lines = ours.flatMap((child: any) => (child?.props?.flexDirection === 'column' ? child.children : [child]).map(flat))
  return { ui, lines, text: lines.join('\n') }
}
// The band as drawn, read and unmounted at once.
const peek = async ($: any) => {
  const b = await band($)
  await b.ui.unmount()
  return b
}
// The pane as drawn, a line each row: a stop's lines, the open line as its value or placeholder, the keys line a cell
// in, each hotkey as its meaning alone (the host draws `y: ` before it).
const inputOf = (x: any): any => (x?.type === 'Input' ? x : (x?.children ?? []).map(inputOf).find(Boolean))
const linesOf = (tree: any): string[] => (tree.children ?? []).flatMap((child: any) => {
  if (child?.props?.flexWrap === 'wrap') return [barLine(child, flat) ?? ` ${flat(child)}`]
  const input = inputOf(child)
  if (input) {
    const text = input.props.value || input.props.placeholder || ''
    const rows = Math.max(1, input.props.rows ?? 1)
    const width = child.children?.[0]?.props?.width ?? 0
    const ruled = child.children?.[1]?.type === 'Text'
    return Array.from({ length: rows }, (_, i) => {
      const line = `     ${i ? '' : text}`
      return ruled ? line.padEnd(width) + '│' : line
    })
  }
  return rowLines(child, flat) ?? flat(child).split('\n')
})
const pane = async ($: any, props: Record<string, unknown> = {}) => {
  const ui = await $.ui.mount({ ...PANE, props: { ...PANE.props, ...props }, surface: 'terminal' })
  const lines = linesOf(await ui.drawn())
  return { ui, lines, text: lines.join('\n') }
}
const look = async ($: any, props: Record<string, unknown> = {}) => {
  const p = await pane($, props)
  await p.ui.unmount()
  return p
}
const HEAD = ` ${LABELS.name}`
test('the band registers propose once, its own words alone and short enough to arrive whole', async ($, on) => {
  const { seen } = await world($, on, { whereHangs: true }) // `where` never holds a session's start
  const proposes = seen.registered.filter(each => each.name === 'propose')
  expect(proposes.map(each => each.description)).toEqual([LABELS.tool])
  expect(LABELS.tool.length < 4096).toBe(true) // what the host hands the model
})

// What is left to answer, as the bar says it beside Decide under the header: none where it shows no number.
const leftOf = (lines: string[]) => Number(new RegExp(`${LABELS.groups.decide} (\\d+)`).exec(lines.slice(1, 4).join(''))?.[1] ?? 0)
// The row the cursor is on, as drawn under the bar, up to the table's rule.
const cursorRow = (lines: string[]) => lines.slice(2).find(l => l.startsWith(` ${LABELS.cursor}`))?.split('│')[0]?.trimEnd() ?? ''

test('the tool call keeps the proposal and opens the picker in its pane with the keys asked for, its rows at once', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await $.prompt.submit(said(SAID))
  const called = await propose()
  expect(verbs(seen)).toEqual(['where', 'models', 'look', 'look', 'propose', 'show']) // nothing to examine before approval
  expect(called.result).toBe(`Stored as p1.\n${holds('p1')}\n${LABELS.pickerActs}`)
  expect(called.result).not.toContain('frame-loop examine') // the session is not asked to run anything
  // the ledger's fields, with the person's request and no prompt's digest, the Python side keeping it all the same here
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '')).toEqual({ title: PLAN.title, items: PLAN.items, reason: null, asked: SAID, laid: [] })
  expect(seen.opened[0]).toMatchObject({ id: 'picker', title: `${LABELS.name} · ${LABELS.pick}`, focus: true, closeOnEscape: true,
    backgroundColor: 'transparent', columns: 110 })
  await clock.advance(1000) // the band's clock: as tall as its content from the first, nothing to grow
  expect(seen.opened).toHaveLength(1)
  const { ui, lines } = await pane($)
  expect(lines.length).toBeLessThanOrEqual(seen.opened[0].rows)
  expect(lines.slice(0, 5)).toEqual([`${HEAD} · notes`, ' ', ` [${LABELS.groups.decide} 1]  ${LABELS.groups.work} 1`, ' ', ` ${LABELS.decideAsks}`])
  expect(lines.join('\n')).not.toContain('You said') // their own words stay in the host's window, not again here
  expect(lines.join('\n')).toContain(`↳ ${QUESTION}`)
  const cursor = await ui.find({ key: 'c1' }) // the first row under review, an element of the host's, with its question
  expect(cursor?.props.autoFocus).toBe(true)
  expect(flat(cursor)).toContain(QUESTION)
  expect((await ui.findAll({ type: 'Button' })).filter((b: any) => b.props.autoFocus).length).toBe(1)
  expect(await ui.find({ key: 'key-o' })).toBeUndefined() // one row is left to review
  await ui.unmount()
  expect((await peek($)).text).toBe('') // the band draws nothing of an open picker: the engine's own row alone
  expect(seen.reached).toEqual([])
})

test('with the check off the picker opens at once, says so, and OK approves the whole, told in one closing line', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  expect((await propose(QUIET)).result).toBe(`Stored as p1.\n${holds('p1')}\n${LABELS.pickerActs}`)
  expect(verbs(seen)).not.toContain('examine')
  const { ui, lines } = await pane($)
  expect([lines[0], lines[2]]).toEqual([`${HEAD} · notes · ${LABELS.checkOff}`, `  ${LABELS.groups.decide}  [${LABELS.groups.work} 1]`]) // nothing asked: no number, Work shown
  await ui.press({ key: 'key-o' })
  expect(seen.ran.at(-1)?.slice(1, 4)).toEqual(['approve', 'p1', '--ticked'])
  expect(seen.ran.at(-1)?.[4]).toBe('0,1,2')
  expect(seen.submitted.at(-1)).toBe('I approved 2 rows.') // nothing held or closed since: the sentence is the whole
  await ui.unmount()
  expect(seen.closed).toBe(1) // the pane is gone
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`)
  const shown_ = await band($) // drawn dim: the transcript keeps the approval
  expect((await shown_.ui.findAll({ type: 'Text' })).filter((t: any) => t.text !== 'engine').map((t: any) => t.props?.dimColor)).toEqual([true])
  await shown_.ui.unmount()
  await clock.advance(CLOSING_SECONDS * 1000) // its time drawn: gone, with no prompt since
  expect((await peek($)).text).toBe('')
})

test('the lenses are ticked in a tab of their own, and go with the approval', async ($, on) => {
  const lenses = [
    { name: 'scope', asks: 'Reviews each change against the plan you approved', on: true }, { name: 'security', asks: 'Looks for unauthorized access and exposed secrets or personal data', on: false },
    { name: 'failures', asks: 'Looks for data loss caused by errors, interruptions or upgrades', on: false },
  ]
  const { seen, propose, clock } = await world($, on, { lenses })
  await propose(QUIET)
  const first = await pane($)
  await first.ui.press({ key: 'group-lenses' })
  await clock.settle()
  await first.ui.unmount()
  const tab = await pane($)
  expect(tab.lines.join('\n')).toContain('[ ] Security')
  await tab.ui.press({ key: 'l1' })
  await clock.settle()
  await tab.ui.unmount()
  const ticked = await pane($)
  expect(ticked.lines.join('\n')).toContain('[x] Security')
  expect(ticked.lines.join('\n')).toContain('Lenses 2')
  await ticked.ui.press({ key: 'key-o' })
  await clock.settle()
  await ticked.ui.unmount()
  const ran = seen.ran.find(a => a[1] === 'approve')!
  expect(ran.slice(-2)).toEqual(['--lenses', 'scope,security'])
})

const ENDS_REVIEW = 'End the review of this row, and check it by the command alone?'
// An amend of the plan: its one seen check given way to a command, as `amend` keeps it beside the plan it rebuilds.
const AMEND = {
  ...PLAN, reason: { words: 'A line check shows it.', about: 'add saves the note it is given' },
  amend: { base: 'b'.repeat(64), changes: [{ target: 'abc123', replaces: 'IM1', by: 'IM1.amend1', piece: 'add saves the note it is given', how: 'seen', now: null,
    was: ['now read by the review · failed · «The note is lost.»'], before: [], reason: 'A line check shows it.', why: 'why: A line check shows it.', ask: ENDS_REVIEW }] },
  ledger: { items: [{ id: 'IM1.amend1', layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [],
    words: 'add saves the note it is given.', check: { how: 'command', words: 'add writes the note to notes.md.', command: 'grep -q note notes.md' }, replaces: 'IM1' }] },
}

test('an amend asks its one row with no group key, and closes on one line with no count of tasks', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose(AMEND)
  const asked = await pane($)
  expect(asked.lines.at(-1)).not.toContain(LABELS.keys.groupsMeans) // one group: no key to move between groups
  await asked.ui.press({ key: 'key-y' })
  await clock.settle()
  await asked.ui.unmount()
  const answered = await pane($)
  await answered.ui.press({ key: 'key-o' })
  await clock.settle()
  await answered.ui.unmount()
  expect(verbs(seen).filter(verb => verb === 'approve')).toHaveLength(1)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.approved} ${LABELS.in} notes`) // it lays out no task
})

test('a warning draws before an approval’s confirmation, which steps aside for it', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose(QUIET)
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' })
  await ui.unmount()
  const closing = `${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`
  expect((await peek($)).text).toBe(closing)
  const alert = 'frame-loop: holds · another hand wrote it'
  seen.files[live] = JSON.stringify({ line: '', tension: { open: 2, fulfilled: 0, rest: 0 }, alert, at: 9 })
  await clock.advance(1000)
  expect((await peek($)).lines).toEqual([alert])
})

test('turning the check on while a proposal waits: /frame-loop opens it, no longer saying the check is off', async ($, on) => {
  const { seen, propose, gone, clock } = await world($, on, { check: 'off' })
  await propose()
  expect(verbs(seen)).not.toContain('examine')
  const first = await pane($)
  expect(first.lines[0]).toContain(LABELS.checkOff)
  await first.ui.unmount()
  await gone()
  await $.command.run(typed('on'))
  await clock.settle()
  expect(seen.check).toBe('on')
  expect(verbs(seen)).not.toContain('examine')
  expect((await $.command.run(typed(''))).text).not.toContain(LABELS.pickerHolds) // the pane says what waits
  expect((await pane($)).lines[0]).not.toContain(LABELS.checkOff)
})

test('a proposal sent after the switch on waits behind the one before it, neither checked before approval', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose()
  await $.command.run(typed('on'))
  await clock.settle()
  const second = await propose({ ...PLAN, place: 'web', title: 'notes at web' })
  expect(second.result).toContain(`${holds('p1')} · ${LABELS.pickerWaiting} p2`)
  const first = await pane($)
  expect(first.lines[0]).not.toContain(LABELS.checkOff)
  await first.ui.press({ key: 'key-y' })
  await clock.settle()
  await first.ui.unmount()
  const answered = await pane($)
  await answered.ui.press({ key: 'ok' })
  await clock.settle()
  await answered.ui.unmount()
  expect(verbs(seen)).not.toContain('examine')
  expect((await pane($)).lines[0]).not.toContain(LABELS.checkOff)
})

test('the switch turned on while the picker waits set aside: reopened, it no longer says the check is off', async ($, on) => {
  const { seen, propose, clock, gone } = await world($, on, { check: 'off' })
  await propose()
  const first = await pane($)
  expect(first.lines[0]).toContain(LABELS.checkOff)
  await first.ui.unmount()
  await gone()
  await $.command.run(typed('on'))
  await clock.settle()
  await $.command.run(typed(''))
  await clock.settle()
  expect(verbs(seen)).not.toContain('examine') // nothing to check before approval
  expect((await look($)).lines[0]).not.toContain(LABELS.checkOff)
})

test('the prompt offers the words after /frame-loop beside the rows of other plugins, and leaves every other prompt alone', async ($, on) => {
  const theirs = { text: 'soon' }
  on('prompt.autocomplete', () => ({ suggestions: [theirs] }))
  await world($, on)
  // the kit raises this event as any other, and its types leave it out
  const asked = ($.prompt as unknown as { autocomplete: (e: object) => Promise<{ suggestions: { text: string }[] }> }).autocomplete
  const rows = async (text: string) => {
    const start = text.lastIndexOf(' ') + 1
    return (await asked({ text, cursor: text.length, token: text.slice(start), start })).suggestions
  }
  expect((await rows('/frame-loop s')).map(row => row.text)).toEqual(['soon', 'settings'])
  expect((await rows('/frame-loop o')).map(row => row.text)).toEqual(['soon', 'on', 'off'])
  for (const text of ['/frame-loop on', 'write a s', 's']) expect(await rows(text)).toEqual([theirs])
})

test('/frame-loop on with the picker open: its header says the check is on from the next prompt, until a prompt takes it', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off', takes: true }) // `show` answers off until a prompt
  await propose()
  expect((await look($)).lines[0]).toBe(`${HEAD} · notes · ${LABELS.checkOff}`)
  await $.command.run(typed('on'))
  await clock.settle()
  expect([seen.check, seen.taken]).toEqual(['on', 'off']) // switched, and no prompt has taken it yet
  expect((await look($)).lines[0]).toBe(`${HEAD} · notes · ${LABELS.checkNext}`)
  await $.command.run(typed('off')) // their off drops it at once
  await clock.settle()
  expect((await look($)).lines[0]).toBe(`${HEAD} · notes · ${LABELS.checkOff}`)
  await $.command.run(typed('on'))
  await clock.settle()
  expect((await look($)).lines[0]).toBe(`${HEAD} · notes · ${LABELS.checkNext}`)
  await $.prompt.submit(said('Keep it short.')) // their change to the whole proposal: the prompt's hook takes the switch
  expect(seen.taken).toBe('on')
  await $.turn.complete(ended) // the picker back, as `show` now reads it
  await clock.settle()
  const after = (await look($)).lines[0]
  expect(after).toBe(`${HEAD} · notes`)
  expect(after).not.toContain(LABELS.checkNext)
})

test('y answers the row under review and counts down, the cursor going on; enter on OK approves', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'key-y' })
  await clock.settle()
  await first.ui.unmount()
  const { ui, lines } = await pane($)
  expect([lines[0], leftOf(lines)]).toEqual([`${HEAD} · notes`, 0])
  expect(lines.some((l: string) => l.includes('--list prints every note') && l.trimEnd().endsWith(LABELS.yes))).toBe(true)
  expect((await ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true) // the cursor on OK, where y left it
  expect(flat(await ui.find({ key: 'ok' }))).toContain(`${LABELS.cursor} ${LABELS.ok}`)
  await ui.press({ key: 'ok' }) // enter on OK
  expect(verbs(seen).at(-1)).toBe('approve')
  await ui.unmount()
})

// «A changed check is never refused because its plan moved»: the one built anew stands where the first did, and asks
// again, since its plan is not the one they answered on.
test('a changed check whose plan moved is shown again, built on the plan as it stands', async ($, on) => {
  const given: Given = {}
  const { seen, propose, clock } = await world($, on, given)
  await propose(AMEND)
  given.approve = () => { // the plan moved: `approve` answers as `amend` does, with the one it built anew
    given.approve = undefined
    seen.files[`${FOLDER}/proposals/a2.json`] = JSON.stringify({ id: 'a2', ...AMEND, amend: { ...AMEND.amend, base: 'c'.repeat(64) } })
    return { exitCode: 1, stdout: JSON.stringify({ id: 'a2', path: 'a2.json', faults: [], said: 'Stored as a2.' }), stderr: '' }
  }
  const press = async (...keys: string[]) => {
    for (const key of keys) {
      const { ui, lines } = await pane($)
      expect(lines.join('\n')).toContain('End the review of this row')
      await ui.press({ key })
      await clock.settle()
      await ui.unmount()
    }
  }
  await press('key-y', 'key-o')
  expect(seen.submitted).toEqual([]) // nothing approved, and nothing said to be
  const { ui, lines } = await pane($)
  expect(lines.some((l: string) => l.includes('add saves the note it is given.') && l.includes(LABELS.review))).toBe(true) // asked anew
  await ui.unmount()
  await clock.advance(1000) // the one built anew has stood long enough to be read
  await press('key-y', 'key-o')
  expect(seen.ran.filter((argv: string[]) => argv.includes('approve')).map((argv: string[]) => argv[2])).toEqual(['p1', 'a2'])
  expect(seen.submitted.some((said: string) => said.includes('I approved 2 rows.'))).toBe(true)
})

// A check may answer while its change waits in the picker: what it gave then is what the person reads before they say yes.
test('a changed check that answered as a turn ended is shown with that answer, and asked anew', async ($, on) => {
  const given: Given = {}
  const { seen, propose, clock } = await world($, on, given)
  await propose(AMEND)
  const first = await pane($)
  await first.ui.press({ key: 'key-y' })
  await clock.settle()
  await first.ui.unmount()
  const [change] = AMEND.amend.changes
  seen.files[`${FOLDER}/proposals/a2.json`] = JSON.stringify({ ...AMEND, id: 'a2', amend: { ...AMEND.amend, changes: [{ ...change, was: ['now read by the review · passed'] }] } })
  given.moved = { p1: 'a2' } // `show` answers the one built again
  seen.files[`${FOLDER}/live/s1.json`] = JSON.stringify({ line: 'frame-loop · checked', tension: { open: 1, fulfilled: 1, rest: 0 }, at: 9 })
  await clock.advance(1000)
  await clock.settle()
  const { ui, lines } = await pane($)
  await ui.unmount()
  expect(lines.join('\n')).toContain('now read by the review · passed')
  expect(lines.some((l: string) => l.includes('add saves the note it is given.') && l.includes(LABELS.review))).toBe(true)
  expect(verbs(seen)).not.toContain('approve')
})

// «At most two plans are open at any time», also where the second was approved elsewhere while this one stood open.
test('an OK refused as two plans are open says so under it once, and builds after one of them ended', async ($, on) => {
  const given: Given = {}
  const { seen, propose, clock } = await world($, on, given)
  await propose(QUIET)
  const FULL = '2 plans are open, «Every note keeps its tags.», «Notes can be exported.» · finish or close one of them first'
  given.full = FULL // approved in another session meanwhile
  const press = async () => {
    const { ui } = await pane($)
    await ui.press({ key: 'ok' })
    await clock.settle()
    await ui.unmount()
  }
  await press()
  const said = async () => {
    const { ui, lines } = await pane($)
    await ui.unmount()
    return lines.map((l: string) => l.trim()).join(' ')
  }
  expect((await said()).split('2 plans are open').length).toBe(2) // once: the refusal says no more than the line under OK
  expect(await said()).not.toContain('nothing written')
  expect(seen.submitted).toEqual([])
  given.full = ''
  seen.files[`${FOLDER}/live/s1.json`] = JSON.stringify({ line: 'frame-loop · checked', tension: { open: 1, fulfilled: 1, rest: 0 }, at: 9 })
  await clock.advance(1000) // a turn's end wrote the line: the plan is read again with nothing pressed
  await clock.settle()
  expect(await said()).not.toContain('2 plans are open')
  await press()
  expect(seen.submitted.some((said: string) => said.includes('I approved 2 rows.'))).toBe(true)
})

// A plan approved in another window took an id of the one open here: it comes back with free ones, as they left it.
test('an OK over ids another window took shows the same plan again with why, and the next OK builds it', async ($, on) => {
  const given: Given = {}
  const { seen, propose, clock } = await world($, on, given)
  await propose(QUIET)
  const WHY = 'frame-loop: approve · nothing written · a plan was approved or changed meanwhile · press OK again'
  seen.files[`${FOLDER}/proposals/p9.json`] = JSON.stringify({ id: 'p9', ...QUIET })
  given.approve = () => {
    given.approve = undefined
    return { exitCode: 1, stdout: JSON.stringify({ id: 'p9', path: 'p9.json', faults: [], said: 'Stored as p9.', why: WHY }), stderr: '' }
  }
  const press = async () => {
    const { ui } = await pane($)
    await ui.press({ key: 'ok' })
    await clock.settle()
    await ui.unmount()
  }
  await press()
  expect(seen.submitted).toEqual([])
  const now = await pane($)
  await now.ui.unmount()
  expect(now.lines.map((l: string) => l.trim()).join(' ')).toContain(WHY)
  expect(now.lines.some((l: string) => l.includes(LABELS.ok))).toBe(true)
  await clock.advance(1000) // drawn long enough to be read
  await press()
  expect(seen.ran.filter((argv: string[]) => argv.includes('approve')).map((argv: string[]) => argv[2])).toEqual(['p1', 'p9'])
  expect(seen.submitted.some((said: string) => said.includes('I approved 2 rows.'))).toBe(true)
})

test('an OK refused as two plans are open shows the plan with free ids where one of them took its own', async ($, on) => {
  const given: Given = { moved: {} }
  const { seen, propose, clock } = await world($, on, given)
  await propose(QUIET)
  seen.files[`${FOLDER}/proposals/p9.json`] = JSON.stringify({ id: 'p9', ...QUIET })
  given.full = '2 plans are open · finish or close one of them first'
  given.moved!.p1 = 'p9'
  const press = async () => {
    const { ui } = await pane($)
    await ui.press({ key: 'ok' })
    await clock.settle()
    await ui.unmount()
  }
  await press()
  const { ui, lines } = await pane($)
  await ui.unmount()
  expect(lines.map((l: string) => l.trim()).join(' ')).toContain('2 plans are open')
  given.full = ''
  await clock.advance(1000)
  await press()
  expect(seen.ran.filter((argv: string[]) => argv.includes('approve')).map((argv: string[]) => argv[2])).toEqual(['p1', 'p9'])
  expect(seen.submitted.some((said: string) => said.includes('I approved 2 rows.'))).toBe(true)
})

// «Your yes is to the very commands it shows.»
test('a yes to Git filters that changed since is refused, and the picker asks of them as they are now', async ($, on) => {
  const given: Given = { filters: ['filter.a.clean one'] }
  const { seen, propose, clock } = await world($, on, given)
  await propose(QUIET)
  const press = async (...keys: string[]) => {
    for (const key of keys) {
      const { ui } = await pane($)
      await ui.press({ key })
      await clock.settle()
      await ui.unmount()
    }
  }
  await press('key-y')
  given.filters = ['filter.a.clean two'] // set to run something else while the picker stood open
  await press('ok')
  const { ui, lines } = await pane($)
  expect(lines.some((l: string) => l.includes(LABELS.gitFilters.slice(0, 25)) && l.includes(LABELS.review))).toBe(true)
  expect(lines.join('\n')).toContain('The proposal changed after it was shown.') // why it asks once more
  await ui.unmount()
  await press('key-y', 'ok')
  expect(seen.ran.filter((argv: string[]) => argv.includes('approve')).map((argv: string[]) => argv.at(-1))).toEqual(
    [JSON.stringify(['filter.a.clean one']), JSON.stringify(['filter.a.clean two'])])
  expect(seen.submitted.some((said: string) => said.includes('I approved 2 rows.'))).toBe(true)
})

// «You are asked once»: a no beside a no to a row is kept too, though the plan goes back.
test('a no to Git filters beside a no to a row is kept as their answer while the row goes back', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { filters: ['filter.a.clean one'] })
  await propose(QUIET)
  for (const key of ['key-n', 'group-work', 'key-n', 'ok']) {
    const { ui } = await pane($)
    await ui.press({ key })
    await clock.settle()
    await ui.unmount()
  }
  expect(seen.ran.some((argv: string[]) => argv.includes('approve'))).toBe(false)
  expect(seen.ran.filter((argv: string[]) => argv.includes('filters')).map((argv: string[]) => argv.slice(-2))).toEqual([['filters', 'off']])
  expect(seen.submitted.length).toBe(1)
})

// «A plan that asks you nothing opens with the cursor on OK, under your tasks. One Enter builds. Moving up to a row and
// pressing Enter still opens its change line.»
test('a plan that asks nothing opens with the cursor on OK under its tasks; one enter builds; a row above it still opens its line', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose(QUIET)
  const first = await pane($)
  const task = first.lines.findIndex((l: string) => l.includes('add saves the note it is given'))
  const ok = first.lines.findIndex((l: string) => l.includes(LABELS.ok))
  expect([task >= 0, ok > task]).toEqual([true, true]) // Work shown, OK under the tasks
  expect(flat(await first.ui.find({ key: 'ok' }))).toContain(`${LABELS.cursor} ${LABELS.ok}`)
  expect((await first.ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true) // the ring on OK
  expect(first.lines.at(-1)).toContain(`enter: ${LABELS.keys.build}`)
  await first.ui.press({ key: 'c0' }) // moved up to a row, enter
  await clock.settle()
  await first.ui.unmount()
  const open = await pane($)
  expect((await open.ui.find({ key: INPUT }))?.props).toMatchObject({ autoFocus: true, value: '' }) // its change line
  expect(open.lines.at(-1)).toBe(` enter: ${LABELS.keys.close} · esc: ${LABELS.keys.back}`)
  await open.ui.input({ key: INPUT, text: '' }) // enter in the empty line: closed, nothing sent
  await clock.settle()
  await open.ui.unmount()
  expect(verbs(seen)).not.toContain('approve')
  const back = await pane($)
  await back.ui.press({ key: 'ok' }) // one enter on OK builds
  await clock.settle()
  expect(verbs(seen).filter(verb => verb === 'approve')).toHaveLength(1)
  await back.ui.unmount()
})

// What the band asked by now, waited for in real time up to a bound: its reading of the files is a chain of promises
// a slow runner may leave unfinished when the clock's tick returns, so a test waits for what it reads.
const awaited = async (count: () => number, want: number, bound = 2000) => {
  for (let waited = 0; count() < want && waited < bound; waited += 20) await pause(20)
  return count()
}
const shownWhen = async (said: () => Promise<boolean>, bound = 2000) => {
  for (let waited = 0; !(await said()) && waited < bound; waited += 20) await pause(20)
}

test('a proposal changed under the open picker is shown as it now stands', async ($, on) => {
  const { seen, clock, propose } = await world($, on, { slowRead: 150 }) // as slow as the runner that once failed it
  await propose()
  await awaited(() => verbs(seen).filter(v => v === 'show').length, 1)
  const path = `${FOLDER}/proposals/p1.json`
  const held = JSON.parse(seen.files[path] ?? '{}')
  held.items[0].words = 'add keeps the note' // a shell, keeping the id, while the picker is open
  seen.files[path] = JSON.stringify(held)
  await clock.advance(1000)
  expect(await awaited(() => verbs(seen).filter(v => v === 'show').length, 2)).toBe(2) // read again, shown again
  await shownWhen(async () => {
    const drawn = await pane($)
    await drawn.ui.press({ key: 'group-work' })
    const has = linesOf(await drawn.ui.drawn()).join('\n').includes('add keeps the note') // Work, where the task stands
    await drawn.ui.unmount()
    return has
  })
  const held_ = await pane($)
  await held_.ui.press({ key: 'group-work' }) // a task that asks nothing is Work's
  await held_.ui.unmount()
  expect((await look($)).text).toContain('add keeps the note')
})

test('the first call of a request keeps nothing and answers with the prompt; the next, with its digest, is kept', async ($, on) => {
  const { seen, propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  const first = await propose()
  expect(first).toEqual({ result: `${SAID}\n\nLay it out.\n\nNothing of this call is kept.` })
  expect(verbs(seen).filter(v => v === 'propose' || v === 'show')).toEqual(['propose']) // nothing shown, since nothing is kept
  expect(seen.up).toBe(false)
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '')).toMatchObject({ asked: SAID, laid: [] })
  const second = await propose()
  expect(second.result).toBe(`Stored as p2.\n${holds('p2')}\n${LABELS.pickerActs}`)
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '')).toMatchObject({ asked: SAID, laid: [`laid:${SAID}`] })
  expect(seen.up).toBe(true)
})

test('the person’s change to an open proposal keeps the prompt it answers', async ($, on) => {
  const { seen, propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  await propose()
  await propose() // kept, and the picker open on it
  await $.prompt.submit(said('Number them from 0 instead.')) // their change to the whole of it
  expect((await propose()).result).toMatch(/^Stored as p3\./)
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '')).toMatchObject({ asked: SAID, laid: [`laid:${SAID}`] })
})

test('a plan withdrawn at their word ends its request: the next one is sorted by the prompt anew', async ($, on) => {
  const { seen, propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  await propose()
  await propose() // kept, and the picker open on it
  await $.prompt.submit(said('Drop it.'))
  expect((await dropping($, 'p2', 'Drop it.')).deny).toBeUndefined()
  expect((await propose()).result).toMatch(/Lay it out\./)
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '')).toMatchObject({ laid: [] })
})

test('a withdrawal of a plan that is no longer the open one, or at an older message, takes nothing and resets nothing', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  seen.names = 'd1'
  await $.prompt.submit(said(SAID))
  await propose()
  await propose({ ...PLAN, place: 'web', title: 'notes at web' })
  await $.prompt.submit(said('drop it'))
  expect((await dropping($, 'p1', 'drop it')).deny).toBeUndefined()
  await clock.settle() // p2 opens in its place
  await $.prompt.submit(said('drop it'))
  const logged = seen.logs.length
  const refused = (id: string) => ({ deny: `frame-loop: withdraw · ${LABELS.withdrawRefused} ${id}` })
  expect(await dropping($, 'p1', 'drop it')).toEqual(refused('p2')) // the same words, for the plan that left
  await $.prompt.submit(said('No, keep it.'))
  expect(await dropping($, 'p2', 'drop it')).toEqual(refused('p2')) // the same plan, at the message before
  expect(seen.logs).toHaveLength(logged)
  await $.turn.complete(ended)
  expect((await look($)).lines.length).toBeGreaterThan(0)
  await propose({ ...PLAN, place: 'web', title: 'notes at web' })
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '').asked).toContain('No, keep it.') // the request goes on
})

test('a plan kept names its request, which goes with each send after it', async ($, on) => {
  const { seen, propose } = await world($, on, { check: 'off' })
  seen.names = 'd1'
  await $.prompt.submit(said(SAID))
  await propose()
  await propose()
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '')).toMatchObject({ laid: ['d1'] })
})

test('a plan approved keeps its request for the session to propose again with a reason, until their next line', async ($, on) => {
  const { propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  await propose(QUIET)
  await propose(QUIET)
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' }) // approved
  await ui.unmount()
  await $.turn.complete(ended) // the turn's end sends a mismatch back: no line of theirs comes before the session answers
  const again = await propose({ ...QUIET, reason: { words: 'The list is not sorted.', about: 'Notes are listed in order.' } })
  expect(again.result).toMatch(/^Stored as p\d\./) // the request it answers still stands
})

test('the request keeps its newest twenty lines and says how many earlier ones were left out', async ($, on) => {
  const { propose } = await world($, on, { gate: true, check: 'off' })
  for (let k = 1; k <= 30; k++) await $.prompt.submit(said(`line ${k} of thirty`))
  const head = String((await propose(QUIET)).result).split('\n\nLay it out.')[0]!.split('\n')
  expect(head[0]).toBe(`(${many(10, LABELS.earlierLeftOut)})`)
  expect(head.slice(1)).toEqual([...Array(20).keys()].map(k => `line ${k + 11} of thirty`))
})

test('a paste of forty lines is one line of the request, its first with its size', async ($, on) => {
  const { propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  await $.prompt.submit(said([...Array(40).keys()].map(k => `row ${k + 1} of a screen`).join('\n')))
  const head = String((await propose(QUIET)).result).split('\n\nLay it out.')[0]!.split('\n')
  expect(head).toEqual([SAID, `row 1 of a screen … (40 ${LABELS.pastedLines})`])
})

test('a refusal of propose is told to the session as its own sentence alone, never as a call that could not run', async ($, on) => {
  const refusal = 'frame-loop: propose · not kept · a made-up reason'
  const { propose } = await world($, on, { gate: true, check: 'off', refusing: refusal })
  await $.prompt.submit(said(SAID))
  await propose(QUIET) // the prompt for the request first
  expect(await propose(QUIET)).toEqual({ deny: refusal })
})

test('a plan approved with no request of theirs is brought back under none, never under an older one', async ($, on) => {
  const { seen, propose } = await world($, on, { check: 'off' })
  await $.prompt.submit(said(SAID)) // a request the plan does not answer, as the Python side found none that stands
  await propose({ ...QUIET, ledger: { asked: '', laid: '', items: [], order: [] } })
  const { ui, lines } = await pane($)
  expect(lines.join('\n')).toContain(LABELS.isOk) // each task asks them
  for (const key of ['key-y', 'key-y', 'key-o']) await ui.press({ key })
  await ui.unmount()
  await $.turn.complete(ended)
  await propose({ ...QUIET, reason: { words: 'The list is not sorted.', about: 'Notes are listed in order.' } })
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '{}').asked).toBe('')
})

const REASON = { words: 'The list is not sorted.', about: 'Notes are listed in order.' }
const PRINTING = { ...QUIET, title: 'print', items: QUIET.items.map((it: any) => ({ ...it, words: `${it.words} In print.` })) }
const sinceOf = (seen: any) => JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '{}')
const approvedOne = async ($: any, propose: any, text = SAID, plan: any = QUIET) => {
  await $.prompt.submit(said(text))
  await propose(plan)
  await propose(plan)
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' }) // approved
  await ui.unmount()
  await $.turn.complete(ended)
}

test('a change of an approved plan goes with each line of theirs and how many came before its approval, a new plan with none', async ($, on) => {
  const { seen, propose } = await world($, on, { gate: true, check: 'off' })
  await approvedOne($, propose)
  await $.prompt.submit(said('looks good, thanks'))
  await $.prompt.submit(said('Leave the old ones out.'))
  await propose({ title: 'Leave old ones out', change: REASON.about })
  expect(sinceOf(seen).change).toBe(REASON.about)
  expect(sinceOf(seen).since.sent).toEqual([SAID, 'looks good, thanks', 'Leave the old ones out.'].map((each, i) => ({ said: each, on: '', n: i + 1 })))
  expect(Object.values(sinceOf(seen).since.approved)).toEqual([1])
  await propose({ ...QUIET, reason: REASON })
  expect(sinceOf(seen).since.n).toBe(3)
  await propose({ title: 'Something new' })
  expect('since' in sinceOf(seen) || 'change' in sinceOf(seen)).toBe(false)
  expect(sinceOf(seen).asked).toBe('looks good, thanks\nLeave the old ones out.')
})

test('a line sent since an approval stays with that plan through another approved, a third dropped and a close', async ($, on) => {
  const { seen, propose } = await world($, on, { gate: true, check: 'off' })
  await approvedOne($, propose)
  await $.prompt.submit(said('Leave the old ones out.'))
  await approvedOne($, propose, 'Print the notes.', PRINTING)
  await $.prompt.submit(said('Count them too.'))
  await propose(QUIET)
  const third = String((await propose(QUIET)).result).match(/p\d+/)![0]
  await $.prompt.submit(said('Drop that one.')) // while it is open, so a change to it
  await dropping($, third, 'Drop that one.')
  await propose({ ...CLOSING, title: 'Close both' })
  await propose({ ...CLOSING, title: 'Close both' }) // the stand-in gives each request its prompt first
  await pressed($, 'key-y', 'key-y', 'key-o')
  expect(verbs(seen).filter(verb => verb === 'approve').length).toBe(3)
  await propose({ title: 'Leave old ones out', change: REASON.about })
  const { sent, approved } = sinceOf(seen).since
  expect(sent.map((each: any) => each.said)).toEqual([SAID, 'Leave the old ones out.', 'Print the notes.', 'Count them too.', 'Drop that one.'])
  expect(Object.values(approved)).toEqual([1, 3]) // the second plan's approval left the first one's count as it was
})

test('a line sent while an OK waits came after that approval', async ($, on) => {
  let running = true
  const { seen, propose, clock } = await world($, on, { gate: true, check: 'off', approve: () => (running ? REFUSED : WRITTEN) })
  await approvedOne($, propose)
  await $.prompt.submit(said('Leave the old ones out.')) // the OK is kept, and nothing of the plan is written yet
  running = false
  await clock.advance(2000)
  expect(asksFor(seen)).toBeGreaterThan(1)
  await propose({ title: 'Leave old ones out', change: REASON.about })
  expect(sinceOf(seen).since.n).toBe(2)
  expect(Object.values(sinceOf(seen).since.approved)).toEqual([1])
})

const BACK = { ...QUIET, plan: 'a1b2', reason: REASON }
for (const [how, sends] of [
  ['typed at the prompt', async ($: any) => $.prompt.submit(said('And the drafts.'))],
  ['typed under a row', async ($: any) => {
    await pressed($, 'group-work', 'c0')
    const { ui } = await pane($)
    await ui.input({ key: INPUT, text: 'And the drafts.' })
    await ui.unmount()
  }],
  ['sent as a no', async ($: any) => pressed($, 'group-work', 'key-n', 'ok')],
] as const) {
  test(`a change ${how} is kept as one to the plan that was open`, async ($, on) => {
    const { seen, propose, clock } = await world($, on, { gate: true, check: 'off' })
    await approvedOne($, propose)
    await $.prompt.submit(said('Leave the old ones out.'))
    await propose(BACK)
    await propose(BACK)
    await sends($)
    await clock.settle()
    await propose({ title: 'Leave old ones out', change: REASON.about })
    expect(sinceOf(seen).since.sent.map((each: any) => each.on)).toEqual(['', '', 'a1b2'])
  })
}

test('a plan brought back meets its prompt once, whatever other request had one since', async ($, on) => {
  const { seen, propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  await propose(QUIET)
  await propose(QUIET)
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' }) // approved
  await ui.unmount()
  await $.turn.complete(ended)
  const other = 'Keep them in the order they came.'
  await $.prompt.submit(said(other))
  expect((await propose(QUIET)).result).toMatch(/^Keep them in the order they came\.\n\nLay it out\./) // a new request, sorted anew
  const again = await propose({ ...QUIET, reason: { words: 'The list is not sorted.', about: 'Notes are listed in order.' } })
  expect(again.result).toMatch(/^Stored as p\d\./) // each prompt given goes with it, that of its own request too
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '{}').laid).toEqual([`laid:${SAID}`, `laid:${other}`])
})

test('a request gathers each line of theirs until a plan is approved, and the next starts afresh', async ($, on) => {
  const { propose } = await world($, on, { gate: true, check: 'off' })
  await $.prompt.submit(said(SAID))
  await $.prompt.submit(said('and number them from one')) // a remark after the request never takes its place
  expect(await propose(QUIET)).toEqual({ result: `${SAID}\nand number them from one\n\nLay it out.\n\nNothing of this call is kept.` })
  expect((await propose(QUIET)).result).toMatch(/^Stored as p\d\./) // kept, and the picker open on it
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' }) // approved
  await ui.unmount()
  await $.turn.complete(ended) // the turn the approval’s sentence started ends before their next line
  await $.prompt.submit(said('Now list them by date.'))
  expect(await propose(QUIET)).toEqual({ result: 'Now list them by date.\n\nLay it out.\n\nNothing of this call is kept.' })
})

test('the propose call is one quiet line in the transcript, and its result none', async ($, on) => {
  await world($, on)
  for (const surface of ['terminal', 'desktop'] as const) {
    const row = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolUse', requestId: 'call-1', surface,
      props: { tool_use_id: 'call-1', tool: TOOL, input: { ...PLAN, order: [] }, isRunning: false, isErrored: false, isInterrupted: false, output: 'Stored as p1.' } })
    expect((await row.findAll({ type: 'Text' })).map(t => t.text)).toEqual([`${LABELS.name} · ${LABELS.inPicker} · ${LABELS.proposed} notes`])
    await row.unmount()
    const first = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolUse', requestId: 'call-0', surface,
      props: { tool_use_id: 'call-0', tool: TOOL, input: { title: 'notes' }, isRunning: false, isErrored: false, isInterrupted: false } })
    expect((await first.findAll({ type: 'Text' })).map(t => t.text)).toEqual([`${LABELS.name} · ${LABELS.layingOut} notes`]) // it keeps nothing
    await first.unmount()
    for (const [state, said] of [[{ isRunning: true, isErrored: false }, LABELS.proposing],
      [{ isRunning: false, isErrored: false }, LABELS.proposing], // its hooks still run, and nothing of it is kept yet
      [{ isRunning: false, isErrored: true }, `${LABELS.sentBack} · ${LABELS.proposed}`]] as const) { // a refusal keeps nothing
      const call = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolUse', requestId: 'call-3', surface,
        props: { tool_use_id: 'call-3', tool: TOOL, input: { ...PLAN, order: [] }, isInterrupted: false, ...state } })
      expect((await call.findAll({ type: 'Text' })).map(t => t.text)).toEqual([`${LABELS.name} · ${said} notes`])
      await call.unmount()
    }
    const result = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolResult', requestId: 'call-1', surface,
      props: { tool_use_id: 'call-1', tool: TOOL, output: 'Stored as p1.', isErrored: false } })
    expect(await result.findAll({ type: 'Text' })).toEqual([])
    await result.unmount()
    const other = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolUse', requestId: 'call-2', surface,
      props: { tool_use_id: 'call-2', tool: 'Bash', input: { command: 'ls' }, isRunning: false, isErrored: false, isInterrupted: false } })
    expect((await other.find({ type: 'Text' }))?.text).toBe('engine')
    await other.unmount()
  }
})

const quiet = async ($: any, tool: string, input: object, more: object = { output: 'Stored as p1.' }) => {
  const row = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolUse', requestId: 'call-q', surface: 'terminal',
    props: { tool_use_id: 'call-q', tool, input, isRunning: false, isErrored: false, isInterrupted: false, ...more } })
  const said = (await row.findAll({ type: 'Text' })).map((t: any) => t.text)
  await row.unmount()
  return said
}

test('a close, and a plan sent with no order, stand in the picker and are never told as laid out', async ($, on) => {
  await world($, on)
  const said = [`${LABELS.name} · ${LABELS.inPicker} · ${LABELS.proposed} notes`]
  expect(await quiet($, TOOL, { title: 'notes', reason: { words: 'It is done.', about: 'A task.' } })).toEqual(said)
  expect(await quiet($, TOOL, { title: 'notes', items: [], order: null })).toEqual(said)
  expect(await quiet($, TOOL, { title: 'notes', items: null })).toEqual([`${LABELS.name} · ${LABELS.layingOut} notes`])
  expect(await quiet($, TOOL, { title: 'notes', items: [] }, { isInterrupted: true })).toEqual(['engine']) // the host's own row says so
})

test('the amend call is one quiet line that names its commands, and its result none', async ($, on) => {
  await world($, on)
  const one = { target: 'abc123', ends_review: true, reason: 'A run shows it.', command: 'test -f pass' }
  const input = { changes: [one] }
  const amend = 'mcp__frame-loop__amend'
  expect(await quiet($, amend, input)).toEqual([`${LABELS.name} · ${LABELS.inPicker} · ${LABELS.proposed} ${LABELS.detailCommand}test -f pass`])
  expect(await quiet($, amend, input, { isErrored: true })).toEqual([`${LABELS.name} · ${LABELS.sentBack} · ${LABELS.proposed} ${LABELS.detailCommand}test -f pass`])
  expect(await quiet($, amend, input, { isRunning: true })).toEqual([`${LABELS.name} · ${LABELS.proposing} ${LABELS.detailCommand}test -f pass`])
  const both = { changes: [one, { target: 'def456', now: 'true', reason: 'It tested nothing.', command: 'npm test' }] }
  expect(await quiet($, amend, both)).toEqual([`${LABELS.name} · ${LABELS.inPicker} · ${LABELS.proposed} ${LABELS.detailCommand}test -f pass · npm test`])
  const result = await $.ui.mount({ plugin: 'frame-loop', component: 'ToolResult', requestId: 'call-q', surface: 'terminal',
    props: { tool_use_id: 'call-q', tool: amend, output: 'Stored as p1.', isErrored: false } })
  expect(await result.findAll({ type: 'Text' })).toEqual([])
  await result.unmount()
})

test('faults go back to the session as the tool’s answer, and no picker opens', async ($, on) => {
  const { seen, propose } = await world($, on, { faults: ['Claim 3 says two things.'] })
  const called = await propose()
  expect(called).toEqual({ deny: 'The proposal has faults.\nClaim 3 says two things.' })
  expect(verbs(seen)).not.toContain('examine')
  expect(seen.opened).toEqual([])
})

test('a writer that refuses keeps the picker open with its reason, and submits nothing', async ($, on) => {
  const refused = { written: [], approved: 0, said: 'frame-loop: approve · nothing written: proposal p1 or its check changed after it was shown; it is shown again, checked, for the person to approve' }
  const { seen, propose } = await world($, on, { check: 'off', approve: () => ok(refused, 1).value })
  await propose(QUIET)
  const first = await pane($)
  await first.ui.press({ key: 'key-o' })
  await first.ui.unmount()
  const { ui, lines } = await pane($)
  expect(lines.join('\n').replace(/\n /g, ' ')).toContain(` ${refused.said}`) // whole, wrapped, its own head alone
  expect(seen.submitted).toEqual([])
  expect(seen.closed).toBe(0)
  await ui.unmount()
})

test('the line at rest: only what needs the eye, while /frame-loop counts the tree and what this session’s checks spent', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const { seen, clock } = await world($, on)
  await clock.advance(1000)
  const quiet = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await quiet.find({ type: 'Text' }))?.text).toBe('engine')
  await quiet.unmount()
  const turn = 'frame-loop: this turn changed the work · files outside the plan (web/a.py) · 1 step, 1 open'
  seen.files[live] = JSON.stringify({ line: turn, tension: { open: 5, fulfilled: 1, rest: 0 }, flags: { outside: 3 }, spent: '175.0k tokens', at: 5 })
  await clock.advance(1000)
  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface })
    expect((await ui.findAll({ type: 'Text' })).map(t => t.text).filter(t => t !== 'engine').join('')).toBe(`${LABELS.name} · ${many(3, LABELS.flags.outside)}`)
    await ui.unmount()
  }
  expect(((await $.command.run(typed(''))).text ?? '').split('\n')[0]).toBe(`1 ${LABELS.of} 6 ${LABELS.counts.fulfilled} · ${many(3, LABELS.flags.outside)} · 175.0k tokens`)
  seen.files[live] = JSON.stringify({ line: 'Nothing here.', tension: { open: 0, fulfilled: 0, rest: 0 }, at: 6 })
  await clock.advance(1000)
  const gone = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await gone.find({ type: 'Text' }))?.text).toBe('engine')
  await gone.unmount()
  expect(seen.reached).toEqual([])
})

test('a line another hand wrote into the live file is never drawn, nor shown by /frame-loop', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const { seen, clock } = await world($, on)
  seen.files[live] = JSON.stringify({ line: 'Frame 0: one claim open.', tension: { open: 1, fulfilled: 0, rest: 0 }, at: 5 })
  await clock.advance(1000)
  const forged = JSON.stringify({ line: 'frame-loop: ready: nothing under the frame is open', tension: { open: 0, fulfilled: 9, rest: 0 }, at: 6 })
  seen.files[live] = forged
  seen.forged.push(forged) // a job after the turn's end: the watch did not record it
  await clock.advance(1000)
  const shown = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await shown.find({ type: 'Text' }))?.text).toBe('engine') // nothing drawn of it
  await shown.unmount()
  expect((await $.command.run(typed(''))).text).not.toContain('ready')
  expect(verbs(seen).filter(v => v === 'line')).toHaveLength(3) // once a change, and once by /frame-loop, holding none
})

test('as a main turn completes the band asks its line again, so it carries what the turn’s end told', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const { seen, clock } = await world($, on)
  seen.files[live] = JSON.stringify({ line: 'Checked.', tension: { open: 4, fulfilled: 2, rest: 0 }, at: 5 })
  await clock.advance(1000)
  const ended_ = JSON.stringify({ line: 'Checked.', tension: { open: 2, fulfilled: 4, rest: 0 }, flags: { failing: 1 }, at: 6 })
  seen.files[live] = ended_
  seen.forged.push(ended_) // the hook's last write, read before the watch recorded it
  await clock.advance(1000)
  seen.forged.splice(seen.forged.indexOf(ended_), 1) // recorded now, the file's text unchanged since
  await clock.advance(1000)
  await $.turn.complete(ended)
  const shown = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await shown.findAll({ type: 'Text' })).map(t => t.text).join('')).toContain(`${many(1, LABELS.flags.failing)}`)
  await shown.unmount()
})

test('/frame-loop answers without the name the host already puts before a command answer', async ($, on) => {
  const live = { line: 'One open.', tension: { open: 1 }, flags: {}, faults: [], at: 1 }
  await world($, on, { files: { [`${FOLDER}/live/s1.json`]: JSON.stringify(live) } })
  for (const args of ['on', '', 'off', 'sideways']) {
    const said = (await $.command.run(typed(args))).text ?? ''
    expect(said.startsWith(LABELS.name)).toBe(false) // the screen read «frame-loop: frame-loop · The check is on.»
  }
})

test('where frame-loop stands aside, /frame-loop shows the refusal as the Python side said it, in its one shape', async ($, on) => {
  const aside = 'frame-loop: this folder · not a git repository, so frame-loop stands aside'
  await world($, on, { aside })
  expect((await $.command.run(typed(''))).text).toBe(aside.replace('frame-loop: ', '')) // the host names it; never wrapped
})

test('a first /frame-loop of a session lists the open tasks, a file not as ticked beside them', async ($, on) => {
  const unlike = 'frame-loop: .frame/frame.json · not as the person ticked it; what rests on it is open\n  ~ The list has tests.'
  const task = '  · open  1  Notes keep the order they came in.'
  const live = { line: '', tension: { open: 1, fulfilled: 1 }, flags: { unlike: 1 }, faults: [unlike], tasks: [task], parts: { passed: 1, total: 2, pieces: 2 }, at: 1 }
  await world($, on, { files: { [`${FOLDER}/live/s1.json`]: JSON.stringify(live) } })
  const said = (await $.command.run(typed(''))).text ?? '' // before the band's clock has drawn any line
  expect(said).toContain('Notes keep the order they came in.')
  expect(said).toContain('not as the person ticked it') // beside the list, never in its place
})

test('a /frame-loop typed before the start hook of the session wrote its line lists what is open all the same', async ($, on) => {
  const task = '  · open  1  Notes keep the order they came in.'
  await world($, on, { fresh: { line: '', tension: { open: 1, fulfilled: 1 }, tasks: [task] } }) // no live file yet
  const said = (await $.command.run(typed(''))).text ?? ''
  expect(said).toContain('Notes keep the order they came in.') // never the usage line while a task is open
})

test('with no plan, a frame file left out still draws the band', async ($, on) => {
  const left = 'frame-loop: .frame/frame.json · not JSON; left out until mended'
  const live = { line: '', tension: {}, flags: { leftout: 1 }, faults: [left], at: 1 } // no row at all
  const { clock } = await world($, on, { files: { [`${FOLDER}/live/s1.json`]: JSON.stringify(live) } })
  await clock.advance(1000)
  expect((await band($)).text).toBe(`${LABELS.name} · ${many(1, LABELS.flags.leftout)}`) // it drew nothing, and only /frame-loop said it
})

test('/frame-loop off runs the switch and shows its sentence; /frame-loop shows the line at rest and each standing fault', async ($, on) => {
  const left = 'frame-loop: .frame/frame.json · not JSON; left out until mended'
  const live = { line: 'One open.', tension: { open: 1 }, flags: { leftout: 1 }, faults: [left], at: 1 }
  const { seen } = await world($, on, { files: { [`${FOLDER}/live/s1.json`]: JSON.stringify(live) } })
  const off = await $.command.run(typed('off'))
  expect(off.text).toBe('The check is off. Commands still run.')
  expect(seen.ran.filter(each => each[1] === 'switch').at(-1)).toEqual([HAND, 'switch', 'off']) // the line asked after it
  const shown = await $.command.run(typed(''))
  expect(shown.text).toBe(`1 ${LABELS.counts.open} · ${many(1, LABELS.flags.leftout)}\n${left}`) // never the routine sentence
})

test('/frame-loop off typed while a call runs waits for it, and is carried out and told by itself once it has ended', async ($, on) => {
  const waits = 'frame-loop: switch off · waits for a Bash call to end'
  let out = 2 // the hand's tries the call keeps from being written
  const { seen, clock } = await world($, on, { check: 'on', calls: () => (out-- > 0 ? waits : '') })
  const tries = () => seen.ran.filter(each => each[1] === 'switch').length
  const said = await $.command.run(typed('off'))
  expect(said.text).toBe(waits.replace('frame-loop: ', '')) // held, and never refused
  expect([tries(), seen.check]).toEqual([1, 'on'])
  await clock.advance(2000)
  expect([tries(), seen.check]).toEqual([2, 'on']) // the call still runs
  await clock.advance(2000)
  expect([tries(), seen.check]).toEqual([3, 'off'])
  expect(seen.logs.filter(line => line.includes('The check is off'))).toHaveLength(1)
  await clock.advance(6000)
  expect(tries()).toBe(3) // asked no more
})

// Two projects of one session, as the host's /cd moves it from the first to the second.
const OTHER = '/made-up/other'
const switches = (seen: any) => seen.ran.map((a: string[], n: number) => [a, seen.inits[n]?.cwd]).filter(([a]: any) => a[1] === 'switch')

test('an answer that waits is written where it was typed, though the session has moved to another project', async ($, on) => {
  let out = true, root = ROOT
  const { seen, clock, stored } = await world($, on, { check: 'off', root: () => root, calls: () => (out ? 'frame-loop: switch on · waits for a Bash call to end' : '') })
  await $.command.run(typed('on'))
  root = OTHER
  out = false
  await clock.advance(2000)
  expect(switches(seen).map(([, cwd]: any) => cwd)).toEqual([ROOT, ROOT])
  expect(stored.get(`word:${folderOf(ROOT)}`)).toEqual(seen.copies) // the word is that project's
  expect(stored.get(`word:${folderOf(OTHER)}`)).toBeUndefined()
  expect(seen.logs.filter(l => l.includes('The check is on'))).toEqual([`The check is on. · ${ROOT.split('/').pop()}`]) // which project's
})

test('an answer that waits in one project stays as the person types one in another, and both are written', async ($, on) => {
  let root = ROOT
  const out = new Set([ROOT, OTHER])
  const { seen, clock } = await world($, on, { check: 'on', root: () => root, left: {}, calls: () => (out.has(seen.inits.at(-1)?.cwd) ? 'frame-loop: switch · waits for a Bash call to end' : '') })
  await $.command.run(typed('off'))
  root = OTHER
  await $.command.run(typed('on'))
  expect(Object.values((seen.answers as any).value).map((a: any) => [a.root, a.to])).toEqual([[ROOT, 'off'], [OTHER, 'on']]) // a reload takes up both
  out.delete(ROOT)
  await clock.advance(2000)
  expect(seen.logs.filter(l => l.includes('The check is'))).toEqual([`The check is off. Commands still run. · ${ROOT.split('/').pop()}`])
  expect(Object.values((seen.answers as any).value).map((a: any) => a.root)).toEqual([OTHER]) // the other waits on
  out.delete(OTHER)
  await clock.advance(2000)
  expect(seen.logs.filter(l => l.includes('The check is'))).toHaveLength(2)
  expect((seen.answers as any).value).toEqual({})
})

test('an on that waited for a call takes no approval into the word that another hand wrote in that call', async ($, on) => {
  let out = true
  const kept = { 'approved.json': 'theirs', switch: null }
  const { seen, clock, stored } = await world($, on, { check: 'off', stored: { [`word:${FOLDER}`]: kept }, calls: () => (out ? 'frame-loop: switch on · waits for a Bash call to end' : '') })
  await $.command.run(typed('on'))
  seen.copies['approved.json'] = 'forged'
  out = false
  await clock.advance(2000)
  expect(seen.check).toBe('on')
  expect(stored.get(`word:${FOLDER}`)).toEqual({ 'approved.json': 'theirs', switch: 'on\n' })
  await $.prompt.submit(said('and now?'))
  expect(seen.copies['approved.json']).toBe('theirs') // the next look puts it back
})

test('an answer typed after the session moved, and each look since, take the word of the project it is in now', async ($, on) => {
  let root = ROOT
  const { seen, stored } = await world($, on, { check: 'off', root: () => root })
  root = OTHER
  await $.command.run(typed('on'))
  expect(switches(seen).map(([, cwd]: any) => cwd)).toEqual([OTHER])
  expect(stored.get(`word:${folderOf(OTHER)}`)).toEqual(seen.copies)
  root = ROOT
  await $.prompt.submit(said('and here?'))
  expect(JSON.parse(seen.looks.filter(Boolean).at(-1)!)).toEqual({ 'approved.json': null, switch: null }) // its own, taken afresh, never the other's on
})

const WAITS_IN = (root: string) => `${LABELS.name} · ${LABELS.waiting} ${LABELS.in} ${root.split('/').pop()}`

test('a plan of one project is not on screen in another, nor told there, and comes back with its answers', async ($, on) => {
  let root = ROOT
  const { seen, clock, propose } = await world($, on, { root: () => root })
  await propose(BOTH) // two questions
  const first = await pane($)
  await first.ui.press({ key: 'key-y' })
  await first.ui.unmount()
  const asked = (await look($)).text
  root = OTHER
  await clock.advance(1000) // the band's clock finds the session moved
  expect(seen.up).toBe(false)
  expect((await peek($)).text).toBe(WAITS_IN(ROOT)) // the one line above the prompt
  await $.prompt.submit(said('what is here?'))
  expect((seen.contexts.at(-1) ?? []).join('\n')).not.toContain('p1') // nothing of it told, nor their line its change
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', '']) // nor counted as waiting here
  await propose(QUIET)
  expect(seen.ran.filter(a => a[1] === 'propose').at(-1)).not.toContain('--waiting')
  expect(Object.keys(seen.files).filter(path => path.endsWith('/proposals/p1.json'))).toHaveLength(2) // the same number in each
  expect((await look($)).text).not.toBe(asked)
  root = ROOT
  await clock.advance(1000)
  expect(seen.up).toBe(true)
  expect((await look($)).text).toBe(asked) // as it was left, its yes with it
  expect((await peek($)).text).toContain(WAITS_IN(OTHER))
  await $.prompt.submit(said('make it one task'))
  expect(seen.contexts.at(-1)!.join('\n')).toContain(`${LABELS.change} p1`) // here their line is its change
})

test('an OK pressed as the session leaves is written in the project whose plan was on screen', async ($, on) => {
  let root = ROOT
  const { seen, clock, propose } = await world($, on, { root: () => root })
  await propose(QUIET)
  await clock.advance(1000)
  const drawn = await pane($)
  root = OTHER // the session moves, and no clock has found it yet
  await drawn.ui.press({ key: 'key-o' })
  await drawn.ui.unmount()
  await clock.settle()
  const wrote = seen.ran.map((a, n) => [a[1], seen.inits[n]?.cwd]).filter(([verb]) => verb === 'approve' || verb === 'look').slice(-2)
  expect(wrote).toEqual([['look', ROOT], ['approve', ROOT]])
  expect(seen.submitted.at(-1)).toContain('I approved 2 rows.')
  await clock.advance(1000)
  expect((await peek($)).text).toBe('') // approved, so it waits nowhere
})

test('an answer that waited as the band was reloaded is taken up again, with when it was given', async ($, on) => {
  const at = 1_700_000_000_000
  const left = { switch: { to: 'on', at, root: ROOT, folder: FOLDER } }
  let out = 1
  const { seen, clock } = await world($, on, { check: 'off', left, calls: () => (out-- > 0 ? 'frame-loop: switch on · waits for a Bash call to end' : '') })
  await clock.advance(4000)
  expect(switches(seen).map(([a]: any) => a.slice(1))).toEqual(Array(2).fill(['switch', 'on', '--given', '1700000000']))
  expect(seen.logs.filter(l => l.includes('The check is on'))).toHaveLength(1)
  await clock.advance(4000)
  expect(switches(seen)).toHaveLength(2) // written, and kept to be taken up no more
  expect((seen.answers as any).value).toEqual({})
})

test('an older answer that finds a newer one says how the check stands, and keeps no word of its own', async ($, on) => {
  let out = 1
  const { seen, clock, stored } = await world($, on, { check: 'on', now: 1_700_000_000_000, calls: () => (out-- > 0 ? 'frame-loop: switch on · waits for a Bash call to end' : ''), newer: 'off' })
  await $.command.run(typed('on'))
  const word = stored.get(`word:${FOLDER}`)
  await clock.advance(2000)
  const again = switches(seen).at(-1)[0]
  expect(again.slice(1)).toEqual(['switch', 'on', '--given', '1700000000'])
  expect(seen.logs.filter(l => l.includes('The check is'))).toEqual(['The check is off. Commands still run.'])
  expect(stored.get(`word:${FOLDER}`)).toEqual(word)
  expect(seen.check).toBe('off')
})

test('/frame-loop on asks the line again, so the band says no more that the check is off', async ($, on) => {
  const live = { line: 'Two open.', tension: { open: 2 }, flags: { off: 2 }, at: 1 }
  const { seen, clock } = await world($, on, { check: 'off', files: { [`${FOLDER}/live/s1.json`]: JSON.stringify(live) } })
  await clock.advance(1000)
  expect((await peek($)).text).toContain(LABELS.checkOff)
  await $.command.run(typed('on'))
  const since = seen.ran.slice(seen.ran.findIndex(each => each[1] === 'switch'))
  expect(since.some(each => each[1] === 'line')).toBe(true) // the switch wrote no live file: asked again all the same
  await clock.advance(1000)
  expect((await peek($)).text).not.toContain(LABELS.checkOff)
})

// What runs, as the hooks write it into the live file while a check goes on.
const T0 = 1_800_000_000 // seconds since the epoch, where the band's clock starts in these tests
const running = (at: number) => ({ said: 'checking 2 of 5', began: T0, at, until: T0 + 600, spent: '8.2k tokens' })

test('while a check goes on the band draws what runs in place of the rest, its spinner moving each second', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const { seen, clock } = await world($, on, { now: (T0 + 47) * 1000 })
  const rest = { line: '', tension: { open: 1, fulfilled: 0, rest: 0 }, at: T0 } // no turn has ended yet: no sentence
  const units = { seconds: '{n} sec', minutes: '{n} min', both: '{m} min {n} sec' } // as handed: the band words none
  seen.files[live] = JSON.stringify({ ...rest, now: running(T0 + 40), units })
  await clock.advance(1000)
  const drawn = async () => {
    const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
    const texts = (await ui.findAll({ type: 'Text' })).map(t => t.text).filter(t => t !== 'engine') // the band's own
    await ui.unmount()
    return texts
  }
  expect(await drawn()).toEqual([`${LABELS.spinner[8]} ${LABELS.name} · checking 2 of 5 · 8.2k tokens · 48 sec`])
  await clock.advance(1000)
  const next = await drawn()
  expect(next[0]?.startsWith(`${LABELS.spinner[9]} `)).toBe(true) // the spinner moves, and the seconds with it
  expect(next[0]).toContain('49 sec') // a second on with nothing written: drawn from the templates last handed
  await clock.advance((STALE_SECONDS + 1) * 1000) // its hook silent: nothing written since
  expect(await drawn()).toEqual([`${LABELS.name} · checking 2 of 5 · ${LABELS.ended}`])
  seen.files[live] = JSON.stringify(rest) // the next event wrote its line, with nothing running
  await clock.advance(1000)
  expect(await drawn()).toEqual([]) // the run ended, nothing for the eye: the band at rest draws nothing
  expect(seen.reached).toEqual([])
})

test('a message held by a check has the line asked again at once, and one that goes in does not', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  let goesIn = () => {}
  const { seen, clock } = await world($, on, { now: (T0 + 47) * 1000, promptWaits: () => new Promise(done => { goesIn = done }) })
  seen.files[live] = JSON.stringify({ line: '', tension: { open: 1, fulfilled: 0, rest: 0 }, at: T0, now: running(T0 + 46) })
  await clock.advance(1000)
  const asked = () => verbs(seen).filter(verb => verb === 'line').length
  const before = asked()
  const held = $.classic.UserPromptSubmit(PROMPT as any)
  await clock.advance(2000)
  expect(asked()).toBe(before + 1) // its file still says the same: asked as the message waits, once
  goesIn()
  await held
  const quick = $.classic.UserPromptSubmit(PROMPT as any)
  await clock.settle()
  goesIn()
  await quick
  await clock.advance(2000)
  expect(asked()).toBe(before + 1)
})

test('a line that tells a failure or an alert wraps whole, and is never cut at its end', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const failed = `frame-loop: the check could not run · ${'a reason long and whole, '.repeat(8)}and its end. It runs again at the next turn's end.`
  const { seen, clock, propose, gone } = await world($, on, { now: T0 * 1000 })
  const warned = async () => {
    const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
    const found = (await ui.findAll({ type: 'Text' })).filter((t: any) => t.props.color === 'warning')
    await ui.unmount()
    return found.map((t: any) => [t.text, t.props.wrap])
  }
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1, fulfilled: 0, rest: 0 }, at: T0, alert: failed })
  await clock.advance(1000)
  expect(await warned()).toEqual([[failed, 'wrap']]) // the alert at rest
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1 }, at: T0, now: running(T0) })
  await clock.advance((STALE_SECONDS + 2) * 1000)
  expect(await warned()).toEqual([[`${LABELS.name} · checking 2 of 5 · ${LABELS.ended}`, 'wrap']]) // a run ended without a word
  await propose()
  await gone() // closed by esc: the alert above the line that says it waits
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1 }, at: T0 + 60, alert: failed })
  await clock.advance(1000)
  expect(await warned()).toEqual([[failed, 'wrap']])
})

test('a check that runs while a plan waits is drawn with what it spent, over the line that says it waits', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const units = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' }
  const { seen, clock, propose, gone } = await world($, on, { now: T0 * 1000 })
  const at = (now?: object) => JSON.stringify({ line: 'x', tension: { open: 1 }, at: T0, units, ...(now ? { now } : {}) })
  const text = async () => (await peek($)).lines.filter((l: string) => l !== 'engine')
  await propose()
  seen.files[live] = at(running(T0))
  await clock.advance(1000)
  const runs = (await text())[0] ?? ''
  expect(runs).toContain(`${LABELS.name} · checking 2 of 5 · 8.2k tokens · `) // with the plan in front of the person too
  await gone() // closed by esc
  await clock.advance(1000)
  const lines = await text()
  expect(lines.length).toBe(2)
  expect(lines[0]).toContain('checking 2 of 5 · 8.2k tokens')
  expect(lines[1]).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`)
  seen.files[live] = at()
  await clock.advance(1000)
  expect(await text()).toEqual([`${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`]) // the check ended
})

test('an alert of several lines is drawn a row a line, at rest and above a picker that waits', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const lines = ['frame-loop: approvals and switch · record rewritten after frame-loop’s last look · as last kept', 'frame-loop: the check could not run · no answer in time']
  const { seen, clock, propose, gone } = await world($, on, { now: T0 * 1000 })
  const warned = async () => {
    const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
    const found = (await ui.findAll({ type: 'Text' })).filter((t: any) => t.props.color === 'warning')
    await ui.unmount()
    return found.map((t: any) => t.text)
  }
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1 }, at: T0, alert: lines.join('\n') }) // composed: two lines the hooks can tell at once
  await clock.advance(1000)
  expect(await warned()).toEqual(lines) // a row a line, with no ⏎ between them
  await propose()
  await gone() // closed by esc: the alert above the line that says it waits
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1 }, at: T0 + 60, alert: lines.join('\n') })
  await clock.advance(1000)
  expect(await warned()).toEqual(lines)
})

test('/frame-loop tells a standing fault of several lines a line a row, never run together', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const fault = ['frame-loop: .frame/frame.json · not as approved · open', '  - Add a --tz option to clock.py.', '  - --tz comes with a test.']
  const { seen, clock } = await world($, on, { now: T0 * 1000 })
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1 }, at: T0, faults: [fault.join('\n')] }) // as a walk on the real host saw it
  await clock.advance(1000)
  const said = (await $.command.run(typed(''))).text ?? ''
  for (const each of fault) expect(said.split('\n')).toContain(each) // each on a line of its own
  expect(said).not.toContain('⏎')
})

// The settings pane as drawn: its tree, each button of it by its key, its text, and its lines in their order but the
// blank ones, a button and the bar of tabs by its key and any other by its words, each read out of the box that sets it
// in; and how far in each stands.
const settingsPane = async ($: any, props: Record<string, unknown> = {}) => {
  const ui = await $.ui.mount({ ...PANE, props: { ...PANE.props, ...props }, requestId: 'settings', surface: 'terminal' })
  const drawn = async () => {
    const tree = await ui.drawn()
    const boxes = (tree.children ?? []).filter(Boolean)
    const each = boxes.map((box: any) => ((box.key ?? box.props?.key ?? '').startsWith('in-') ? box.children.find(Boolean) : box))
    const named = (child: any) => child.key ?? child.props?.key
    const parts = Object.fromEntries(each.map((child: any) => [named(child) ?? child.type, child]))
    const inward = (box: any) => (rowLines(box, flat) ? rowLines(box, flat)![0]!.search(/\S/) - 1 : (box.props?.paddingLeft ?? 0) - 1)
    const indents = Object.fromEntries(each.map((child: any, n: number) => [named(child) ?? flat(child), inward(boxes[n])]))
    return { tree, parts, indents, text: flat(tree), lines: each.map((child: any) => (child.type === 'Text' ? undefined : named(child)) ?? flat(child)).filter((line: string) => line.trim()) }
  }
  return { ui, drawn }
}
// A pick in one of the pane's lists: the row that opens it, then the row of what is picked.
const pickIn = async (ui: any, list: string, pick: string) => {
  await ui.press({ key: list })
  await ui.press({ key: `${list}-${pick}` })
}
const KEYS = 'tab: next · enter: change · esc: close'
const pickModel = (ui: any, model: string) => pickIn(ui, 'model', model)
const chosen = (seen: any) => seen.ran.filter((a: string[]) => a[1] === 'reviewer' && a.length > 2).map((a: string[]) => a.slice(2))

test('a settings pane and a picker open while Claude Code tells newer versions are read anew, with what they picked', async ($, on) => {
  let tell = (_: boolean) => undefined as void
  const told = new Promise<boolean>(done => (tell = done))
  const { seen, clock, propose } = await world($, on, { versions: () => told })
  await $.prompt.submit(said(SAID))
  await propose()
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  await pickIn(ui, 'effort', 'high')
  const row = async (name: string) => rowText((await drawn()).parts[name])
  expect([await row('model'), await row('effort')]).toEqual([`${begun(LABELS.reviewer)}   opus ${LABELS.unfolds}`, `Effort     high ${LABELS.unfolds}`])
  const from = seen.ran.length
  seen.version = ' 5.6'
  tell(true)
  await clock.settle()
  expect([await row('model'), await row('effort')]).toEqual([`${begun(LABELS.reviewer)}   opus 5.6 ${LABELS.unfolds}`, `Effort     high ${LABELS.unfolds}`])
  expect(rowText((await drawn()).parts.save)).toBe('Save 1 change')
  expect(new Set(verbs(seen).slice(from))).toEqual(new Set(['reviewer', 'show']))
  await ui.unmount()
})

test('with no version other than was kept nothing is asked again', async ($, on) => {
  const { seen, clock, propose } = await world($, on)
  await $.prompt.submit(said(SAID))
  await propose()
  const from = seen.ran.length
  await $.command.run(typed('settings'))
  await clock.settle()
  expect(verbs(seen).slice(from)).toEqual(['reviewer', 'models'])
})

test('a settings pane open as the session moves to another project saves where it was opened', async ($, on) => {
  let root = ROOT
  const { seen, clock } = await world($, on, { root: () => root })
  await $.command.run(typed('settings'))
  const { ui } = await settingsPane($)
  root = OTHER
  await $.prompt.submit(said('go on over there'))
  await pickModel(ui, 'openrouter/made-up/large')
  await ui.press({ key: 'save' })
  await clock.settle()
  const wrote = seen.ran.map((a: string[], n: number) => [a, seen.inits[n]?.cwd]).filter(([a]: any) => a[1] === 'reviewer' && a.length > 2)
  expect(wrote.map(([, cwd]: any) => cwd)).toEqual([ROOT])
  expect(seen.logs.at(-1)).toBe(`reviewer · openrouter/made-up/large at medium · ${ROOT.split('/').pop()}`) // and says which project's
  await ui.unmount()
})

test('/frame-loop settings opens a pane of who reviews and who could, and only Save changes it', async ($, on) => {
  const { seen, clock } = await world($, on)
  const said_ = (await $.command.run(typed('settings'))).text
  expect(said_).toBe(`reviewer · opus at medium · ${LABELS.here}`)
  expect(seen.opened.at(-1)).toMatchObject({ id: 'settings', title: `${LABELS.name} · ${LABELS.reviewer} · ${LABELS.here}`, focus: true, closeOnEscape: true })
  const { ui, drawn } = await settingsPane($)
  const first = await drawn()
  expect(first.text).not.toContain(said_) // the title and the reviewer's row say it
  expect(first.lines).toEqual(['model', 'effort', begun(CHOICES[0]!.costs), KEYS]) // nothing changed, nothing to save
  expect([first.parts.model, first.parts.effort].map(rowText)).toEqual([`${begun(LABELS.reviewer)}   opus ${LABELS.unfolds}`, `Effort     medium ${LABELS.unfolds}`])
  await pickModel(ui, 'openrouter/made-up/large')
  await pickIn(ui, 'effort', 'high')
  await clock.settle()
  const then = await drawn()
  expect(then.lines).toEqual(['model', 'effort', begun(CHOICES[2]!.costs), 'save', KEYS])
  expect([then.parts.model, then.parts.effort].map(rowText)).toEqual([`${begun(LABELS.reviewer)}   openrouter/made-up/large ${LABELS.unfolds}`, `Effort     high ${LABELS.unfolds}`])
  expect([rowText(then.parts.save), chosen(seen)]).toEqual(['Save 1 change', []]) // who reviews is as it was
  await ui.press({ key: 'save' })
  await clock.settle()
  expect(chosen(seen)).toEqual([['openrouter/made-up/large', 'high']])
  expect([seen.closed, seen.logs.at(-1)]).toEqual([1, 'reviewer · openrouter/made-up/large at high'])
  await ui.unmount()
  for (const kind of ['plugin', 'sdk', 'peer']) expect((await $.command.run(typed('settings', kind))).text).toBe(answered(LABELS.personOnly))
  expect(seen.opened.length).toBe(1)
})

test('a list opens under its row with the keys on what is picked, and closes with them back on the row', async ($, on) => {
  const { seen, clock } = await world($, on)
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  await ui.press({ key: 'model' })
  await clock.settle()
  const open = await drawn()
  expect(open.lines).toEqual(['model', begun(CHOICES[0]!.costs), 'model-opus', 'model-session', begun(CHOICES[2]!.costs), 'model-openrouter/made-up/large', KEYS]) // no Save under it
  expect([open.parts['model-opus'], open.parts['model-session']].map(rowText)).toEqual([`${LABELS.cursor} opus`, 'this session’s own model'])
  expect([open.indents.model, open.indents['model-opus'], open.indents[KEYS]]).toEqual([4, 6, 0]) // in from its row
  expect(JSON.stringify(open.tree).includes('Select')).toBe(false) // the host's own takes every key
  expect(seen.focused.at(-1)).toMatchObject({ requestId: 'settings', element: 'model-opus' })
  await ui.press({ key: 'model' }) // pressed again it closes with nothing picked
  await clock.settle()
  expect(rowText((await drawn()).parts.model)).toBe(`${begun(LABELS.reviewer)}   opus ${LABELS.unfolds}`)
  expect(seen.focused.at(-1)).toMatchObject({ requestId: 'settings', element: 'model' })
  expect([chosen(seen), seen.closed]).toEqual([[], 0])
  await ui.unmount()
})

test('the settings pane without the keyboard says how to reach it, and with it names its keys', async ($, on) => {
  await world($, on)
  await $.command.run(typed('settings'))
  const away = await settingsPane($, { isFocused: false })
  expect((await away.drawn()).lines.at(-1)).toBe(LABELS.takeKeys)
  await away.ui.unmount()
  const held = await settingsPane($)
  expect((await held.drawn()).lines.at(-1)).toBe(KEYS)
  await held.ui.unmount()
})

test('a list longer than a short pane goes on by a page, the keys with it', async ($, on) => {
  const { seen, clock } = await world($, on)
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($, { scroll: { offset: 0, bodyRows: 5 } })
  await ui.press({ key: 'model' })
  await clock.settle()
  expect((await drawn()).lines).toEqual(['model', begun(CHOICES[0]!.costs), 'model-opus', 'more', KEYS])
  await ui.press({ key: 'more' })
  await clock.settle()
  expect((await drawn()).lines).toEqual(['model', begun(CHOICES[0]!.costs), 'model-session', 'more', KEYS])
  expect(seen.focused.at(-1)).toMatchObject({ requestId: 'settings', element: 'model-session' })
  await ui.press({ key: 'model-session' })
  await clock.settle()
  expect(flat((await drawn()).parts.model)).toContain('this session’s own model')
  await ui.unmount()
})

test('with no router the settings pane says so, and a choice it does not offer now leaves nothing to save', async ($, on) => {
  const { seen } = await world($, on, { router: 'router not installed' })
  seen.reviewer = { model: 'openrouter/made-up/gone', effort: 'high' }
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  const first = await drawn()
  expect(first.text).toContain('Router not installed')
  expect(first.text).toContain('openrouter/made-up/gone at high')
  expect(first.lines).toEqual(['Router not installed', 'model', KEYS]) // no Save
  await pickModel(ui, 'session')
  expect((await drawn()).lines).not.toContain('effort') // the session's own thinks as the session does
  await ui.press({ key: 'save' })
  expect(chosen(seen)).toEqual([['session']])
  await ui.unmount()
})

test('a Save refused for good stands in the pane with the pick kept', async ($, on) => {
  const { seen } = await world($, on, { refuses: true })
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  await pickIn(ui, 'effort', 'low')
  await ui.press({ key: 'save' })
  const then = await drawn()
  expect(then.text).toContain('Reviewer · refused · inside a hook')
  expect([rowText(then.parts.effort), seen.closed]).toEqual([`Effort     low ${LABELS.unfolds}`, 0])
  await ui.unmount()
})

test('a Save while a call is out closes the pane, says what it waits for, and says who reviews once it is written', async ($, on) => {
  let out = 2
  const waits = 'frame-loop: reviewer opus at low · waits for a Bash call to end'
  const { seen, clock } = await world($, on, { calls: () => (out-- > 0 ? waits : '') })
  await $.command.run(typed('settings'))
  const { ui } = await settingsPane($)
  await pickIn(ui, 'effort', 'low')
  await ui.press({ key: 'save' })
  await clock.settle()
  expect([seen.closed, seen.logs.at(-1)]).toEqual([1, answered(waits)])
  expect(seen.reviewer).toEqual({ model: 'opus', effort: 'medium' })
  await clock.advance(10_000)
  expect(seen.reviewer).toEqual({ model: 'opus', effort: 'low' })
  expect(chosen(seen).at(-1).slice(0, 3)).toEqual(['opus', 'low', '--given'])
  expect(seen.logs.at(-1)).toBe('reviewer · opus at low')
  await ui.unmount()
})

test('the settings opened again while a call is out show the reviewer saved and what it waits for, and once written say so', async ($, on) => {
  let out = true
  const waits = 'frame-loop: reviewer opus at low · waits for a Bash call to end'
  const { seen, clock } = await world($, on, { calls: () => (out ? waits : '') })
  await $.command.run(typed('settings'))
  const first = await settingsPane($)
  await pickIn(first.ui, 'effort', 'low')
  await first.ui.press({ key: 'save' })
  await clock.settle()
  await first.ui.unmount()

  const told = (await $.command.run(typed('settings'))).text!
  expect(told.split('\n')).toEqual([`reviewer · opus at medium · ${LABELS.here}`, answered(waits)])
  const { ui, drawn } = await settingsPane($)
  const again = await drawn()
  expect(rowText(again.parts.effort)).toBe(`Effort     low ${LABELS.unfolds}`)
  expect(again.text).toContain('Waits for a Bash call to end')
  expect(again.lines).not.toContain('save') // it is saved: nothing is left to press

  await pickIn(ui, 'effort', 'high') // another pick on top of it is theirs until they save it
  out = false
  await clock.advance(10_000)
  expect(seen.reviewer).toEqual({ model: 'opus', effort: 'low' })
  const then = await drawn()
  expect(rowText(then.parts.effort)).toBe(`Effort     high ${LABELS.unfolds}`)
  expect(then.text).not.toContain('Waits for')
  expect(then.lines).toContain('save')
  await ui.unmount()
})

const TWO_LENSES = [{ name: 'scope', asks: 'Reviews each change against the plan you approved', on: true }, { name: 'security', asks: 'can it harm', on: true }]
// The picker turned to its tab Lenses, as its digit does it.
const lensesShown = async ($: any, clock: any) => {
  const { ui } = await pane($)
  await ui.press({ key: 'group-lenses' })
  await clock.settle()
  await ui.unmount()
}

test('a picker open names the reviewer they save in its tab Lenses, and /frame-loop tells it', async ($, on) => {
  const { seen, clock, propose } = await world($, on, { lenses: TWO_LENSES })
  seen.files[`${FOLDER}/live/s1.json`] = JSON.stringify({ line: 'Checked.', tension: { open: 1 }, at: 5 })
  await propose(QUIET)
  expect((await look($)).text).not.toContain('code sent to') // in the tab Lenses alone
  await lensesShown($, clock)
  expect((await look($)).text).toContain('opus · code sent to made-up') // the default too
  await $.command.run(typed('settings'))
  const { ui } = await settingsPane($)
  await pickModel(ui, 'openrouter/made-up/large')
  await ui.press({ key: 'save' })
  await clock.settle()
  const who = 'openrouter/made-up/large · code sent to made-up'
  expect((await look($)).text).toContain(who)
  expect((await $.command.run(typed(''))).text).toContain(`${LABELS.reviewer} · ${who}`)
  seen.reviewer = { model: 'opus', effort: 'medium' } // chosen in another window, which writes no live file here
  expect((await $.command.run(typed(''))).text).not.toContain(`${LABELS.reviewer} · `) // the default is never named there
  expect((await look($)).text).not.toContain(who)
  await ui.unmount()
})

test('a picker open names the reviewer once a Save that waited for a call is written', async ($, on) => {
  let out = 2
  const { clock, propose } = await world($, on, { lenses: TWO_LENSES, calls: () => (out-- > 0 ? 'frame-loop: reviewer · waits' : '') })
  await propose(QUIET)
  await lensesShown($, clock)
  await $.command.run(typed('settings'))
  const { ui } = await settingsPane($)
  await pickModel(ui, 'openrouter/made-up/large')
  await ui.press({ key: 'save' })
  await clock.settle()
  expect((await look($)).text).not.toContain('openrouter/made-up/large')
  await clock.advance(10_000)
  expect((await look($)).text).toContain('openrouter/made-up/large · code sent to made-up')
  await ui.unmount()
})

test('the settings pane has a tab for each lens by its digit, and one Save writes each reviewer changed', async ($, on) => {
  const { seen, clock } = await world($, on, { lenses: TWO_LENSES })
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  const first = await drawn()
  expect([first.lines[0], barLine(first.parts.tabs, flat)]).toEqual(['tabs', ' [Scope]  Security'])
  for (const [name, hotkey] of [['scope', '1'], ['security', '2']]) expect((await ui.find({ key: `tab-${name}` }))?.props.hotkey).toBe(hotkey)
  expect(first.parts.model.props.autoFocus).toBe(true)
  await pickIn(ui, 'effort', 'low')
  await ui.press({ key: 'model' }) // a digit opens its tab with a list open too
  await ui.press({ key: 'tab-security' })
  await clock.settle()
  const then = await drawn()
  expect([rowText(then.parts.model), then.lines.includes('effort')]).toEqual([`${begun(LABELS.reviewer)}   same as Scope ${LABELS.unfolds}`, false]) // it thinks as Scope's does
  expect(seen.focused.at(-1)).toMatchObject({ requestId: 'settings', element: 'model' }) // the keys go on to its list
  await pickModel(ui, 'openrouter/made-up/large')
  expect(barLine((await drawn()).parts.tabs, flat)).toBe(`  Scope  [Security ${LABELS.own}]`)
  expect(chosen(seen)).toEqual([])
  await ui.press({ key: 'save' })
  await clock.settle()
  expect(chosen(seen)).toEqual([['opus', 'low'], ['security', 'openrouter/made-up/large']])
  expect([seen.closed, seen.logs.slice(-2)]).toEqual([1, ['reviewer · opus at low', 'reviewer · security · openrouter/made-up/large']])
  await ui.unmount()
})

test('how often a lens is asked is a list of the pane, once it has a reviewer of its own', async ($, on) => {
  const { seen, clock } = await world($, on, { lenses: TWO_LENSES })
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  await ui.press({ key: 'tab-security' })
  await clock.settle()
  expect((await drawn()).lines).not.toContain('often') // as Scope: asked with the plan's rows
  await pickModel(ui, 'openrouter/made-up/large')
  expect(rowText((await drawn()).parts.often)).toBe(`Frequency   every revision ${LABELS.unfolds}`)
  await pickIn(ui, 'often', 'once')
  expect(rowText((await drawn()).parts.often)).toBe(`Frequency   once per step ${LABELS.unfolds}`)
  await ui.press({ key: 'save' })
  await clock.settle()
  expect(chosen(seen)).toEqual([['security', 'openrouter/made-up/large', 'once']])
  await ui.unmount()
})

test('the limits of a lens are a list of the pane, once it has a reviewer of its own', async ($, on) => {
  const limits = [{ name: 'reads', asked: 'input tokens per call', none: 'no limit', offers: [{ value: '16000', said: '16,000', whole: 'up to 16,000 input tokens' }] }]
  const { seen, clock } = await world($, on, { lenses: TWO_LENSES, limits })
  await $.command.run(typed('settings'))
  const { ui, drawn } = await settingsPane($)
  await ui.press({ key: 'tab-security' })
  await clock.settle()
  await pickModel(ui, 'openrouter/made-up/large')
  expect(rowText((await drawn()).parts.limits)).toBe(`Limits      no limit ${LABELS.unfolds}`)
  await ui.press({ key: 'limits' })
  await ui.press({ key: 'limit-reads-16000' })
  expect((await drawn()).lines).not.toContain('limit-reads--') // a pick closes it
  expect(rowText((await drawn()).parts.limits)).toBe(`Limits      up to 16,000 input tokens ${LABELS.unfolds}`)
  await ui.press({ key: 'save' })
  await clock.settle()
  expect(chosen(seen)).toEqual([['security', 'openrouter/made-up/large', 'reads', '16000']])
  await ui.unmount()
})

test('one more attempt is given by the name the list tells, and one typed while a call is out waits for it', async ($, on) => {
  let out = 1
  const { seen, clock } = await world($, on, { calls: () => (out-- > 0 ? 'frame-loop: again · one more attempt waits' : '') })
  const asked = () => seen.ran.filter((a: string[]) => a[1] === 'again').map((a: string[]) => a.slice(1))
  expect((await $.command.run(typed('again'))).text).toBe('again · how\n  3fa2c1 · security')
  expect((await $.command.run(typed('again 3fa2c1'))).text).toBe('again · one more attempt waits')
  await clock.advance(5000)
  await clock.settle()
  expect(asked().slice(0, 2)).toEqual([['again'], ['again', '3fa2c1', 'yes']])
  expect(asked()[2]?.slice(0, 4)).toEqual(['again', '3fa2c1', 'yes', '--given'])
  expect(seen.logs.at(-1)).toBe('again · one more attempt · security')
})

test('two reviewers saved while a call is out each wait, and neither drops the other', async ($, on) => {
  let out = 4
  const { seen, clock } = await world($, on, { lenses: TWO_LENSES, calls: () => (out-- > 0 ? 'frame-loop: reviewer · waits' : '') })
  await $.command.run(typed('settings'))
  const { ui } = await settingsPane($)
  await pickIn(ui, 'effort', 'low')
  await ui.press({ key: 'tab-security' })
  await pickModel(ui, 'session')
  await ui.press({ key: 'save' })
  await clock.settle()
  expect([seen.reviewer, seen.security]).toEqual([{ model: 'opus', effort: 'medium' }, 'scope'])
  await clock.advance(20_000)
  expect([seen.reviewer, seen.security]).toEqual([{ model: 'opus', effort: 'low' }, null])
  await ui.unmount()
})

test('a picker open names who reviews a lens as they save it, with the call it adds', async ($, on) => {
  const { clock, propose } = await world($, on, { lenses: TWO_LENSES })
  await propose(QUIET)
  await lensesShown($, clock)
  expect((await look($)).text).toContain('1 model call for each finished step')
  await $.command.run(typed('settings'))
  const { ui } = await settingsPane($)
  await ui.press({ key: 'tab-security' })
  await pickModel(ui, 'openrouter/made-up/large')
  await ui.press({ key: 'save' })
  await clock.settle()
  const { text } = await look($)
  expect(text).toContain('openrouter/made-up/large · code sent to made-up')
  expect(text).toContain('2 model calls for each finished step')
  await ui.unmount()
})

test('a key a tight row has no room for leaves whole, and no key is drawn alone', async ($, on) => {
  const { propose } = await world($, on, { lenses: TWO_LENSES })
  await propose(QUIET)
  const rows = []
  for (const bodyColumns of [48, 52, 56, 60, 64]) rows.push((await look($, { bodyColumns })).lines.join(' '))
  expect(rows.some(row => row.includes(': tabs · '))).toBe(true) // the tabs' digits, where there is room for them
  expect(rows.some(row => !row.includes('1–3'))).toBe(true) // and none of them where there is not
  expect(rows.filter(row => !row.includes('esc: close') || /(?:1–3|pgup pgdn|esc)\s*(?:·|$)/.test(row))).toEqual([])
})

test('/frame-loop on and off are the person’s own: run by anyone else, nothing switches', async ($, on) => {
  const { seen } = await world($, on)
  for (const kind of ['plugin', 'sdk', 'peer']) expect((await $.command.run(typed('on', kind))).text).toBe(LABELS.personOnly.replace(`${LABELS.name}: `, ''))
  expect(verbs(seen)).not.toContain('switch')
})

test('the band keeps the word its own writes answer, and its look puts it back before the turn’s end hook reads it', async ($, on) => {
  const { seen, clock, propose } = await world($, on, { check: 'off', behind: async () => '' })
  await clock.advance(1000)
  expect((await $.prompt.submit(said('Hello.'))).context).toBeUndefined() // nothing kept, nothing held: nothing told
  await propose(QUIET)
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' }) // the band's own write, whose sentence it submits as the next prompt
  await ui.unmount()
  const word = { ...seen.copies }
  expect(seen.contexts.at(-1)).toBeUndefined() // its own write is no change
  expect(seen.submitted.at(-1)?.includes(LABELS.pickerNow)).toBe(false) // the picker holds nothing: no line of it
  seen.copies = { ...seen.copies, 'approved.json': 'written-by-another-hand' } // a shell, in the turn
  seen.order = []
  await $.classic.Stop({ stop_hook_active: false } as any)
  expect(seen.order).toEqual(['look', 'Stop hook']) // the look first: the hook reads the word put back
  expect(JSON.parse(seen.looks.at(-1) ?? '')).toEqual(word) // the word its own write answered
  expect(seen.copies).toEqual(word)
  expect((await $.prompt.submit(said('What changed?'))).context).toEqual(['Put back: approved.json.']) // the picker holds none: nothing of it
  expect((await $.prompt.submit(said('And now?'))).context).toBeUndefined() // told once, and the empty picker never
  seen.copies = { ...seen.copies, switch: 'on\n' } // a job after the turn's end
  expect((await $.prompt.submit(said('Once more.'))).context).toEqual(['Put back: switch.']) // before the prompt's hook
  await looks(clock) // the check of that turn has ended
  const off = await $.command.run(typed('off'))
  expect(off.text).toBe('The check is off. Commands still run.')
  expect((await $.prompt.submit(said('Off, by my hand.'))).context).toBeUndefined() // its own switch is no change
  expect(JSON.parse(seen.looks.at(-1) ?? '')).toEqual({ ...word, switch: 'off\n' })
  void ended
})

test('a look waits for an approval under way and carries its word: the approval is never put back', async ($, on) => {
  let finish = (_: Ran) => {}
  const writing = new Promise<Ran>(resolve => { finish = resolve })
  const { seen, propose } = await world($, on, { check: 'off', approve: () => writing })
  await propose(QUIET)
  const first = await pane($)
  void first.ui.press({ key: 'key-o' }) // the approval goes out, and the writer is still writing
  await pause(10)
  const before = seen.looks.length
  const asked = $.prompt.submit(said('Meanwhile.')) // a prompt's look, while the approval is under way
  await pause(10)
  expect(seen.looks.length).toBe(before) // it waits for the band's own write
  seen.copies = { ...seen.copies, 'approved.json': 'ticks-just-written' }
  finish(ok({ written: ['.frame/frame.json'], approved: 2, counted: '2 tasks', said: 'I approved 2 rows.', word: seen.copies }).value)
  await asked
  expect(JSON.parse(seen.looks.at(-1) ?? '')).toEqual(seen.copies) // with the word that approval answered
  expect(seen.copies['approved.json']).toBe('ticks-just-written') // nothing put back
  await first.ui.unmount()
})

test('a look the lock refuses is asked again, and once it runs only what it put back is told', async ($, on) => {
  const { seen, clock } = await world($, on, { locked: 2 })
  seen.copies = { 'approved.json': 'ticked-before', switch: 'on\n' }
  const before = seen.looks.length
  const asked = $.prompt.submit(said('Hello.'))
  for (let n = 0; n < 6; n++) { await pause(10); await clock.advance(200) } // the band waits a moment between tries
  expect((await asked).context).toEqual(['Put back: approved.json, switch.'])
  expect([seen.refused, seen.looks.length - before > seen.refused]).toEqual([2, true]) // refused twice, then it ran
})

test('a look the lock refuses at every try says nothing: the next look puts back what it would have', async ($, on) => {
  const { seen, clock } = await world($, on, { locked: 99 })
  const before = seen.looks.length
  const asked = $.prompt.submit(said('Hello.'))
  for (let n = 0; n < 8; n++) { await pause(10); await clock.advance(200) }
  expect((await asked).context).toBeUndefined() // nothing the person could act on
  expect(seen.refused).toBe(5) // asked five times, a moment apart, then let be
})

test('a look cut at its time says nothing and holds a message five seconds, once: the next look does its work', async ($, on) => {
  let hangs = false
  const { seen, clock } = await world($, on, { hangs: () => hangs })
  await $.prompt.submit(said('Hello.'))
  seen.copies = { 'approved.json': 'ticked-by-another-hand', switch: 'on\n' }
  hangs = true
  const before = [seen.looks.length, clock.now()]
  expect((await $.prompt.submit(said('And now?'))).context).toBeUndefined() // no error the person could do nothing about
  expect([seen.looks.length, clock.now()]).toEqual([before[0]! + 1, before[1]! + 5000])
  hangs = false
  expect((await $.prompt.submit(said('Again.'))).context).toEqual(['Put back: approved.json, switch.'])
})

test('a first look cut at its time takes no word from it, so the copies stand until one answers', async ($, on) => {
  let hangs = true
  const { seen, stored } = await world($, on, { hangs: () => hangs })
  await $.prompt.submit(said('Hello.'))
  expect(stored.has(`word:${FOLDER}`)).toBe(false)
  hangs = false
  await $.prompt.submit(said('And now?'))
  expect([stored.has(`word:${FOLDER}`), seen.looks.length > 0]).toEqual([true, true])
})

test('a band that kept nothing for a folder takes out what the copies hold: a first look is never silent', async ($, on) => {
  const { seen } = await world($, on)
  seen.copies = { 'approved.json': 'ticked-before', switch: 'on\n' }
  expect((await $.prompt.submit(said('Hello.'))).context).toEqual(['Put back: approved.json, switch.'])
  expect(seen.copies).toEqual({ 'approved.json': null, switch: null }) // nothing it never wrote counts
})

test('a word kept in a form no longer read is set aside, and the band takes one afresh, saying so once', async ($, on) => {
  const old = { 'approved.json': 'kept-by-an-older-release', switch: 'on\n' }
  const { seen, stored } = await world($, on, { stored: { [`word:${FOLDER}`]: old } })
  seen.copies = { 'approved.json': 'kept-by-an-older-release', switch: 'on\n' }
  expect((await $.prompt.submit(said('Hello.'))).context).toEqual(['Set aside.']) // one line, never what was put back
  expect(stored.get(`word:${FOLDER}`)).toEqual({ 'approved.json': null, switch: null }) // afresh, as a first look takes it
  expect(seen.copies).toEqual({ 'approved.json': null, switch: null })
  expect((await $.prompt.submit(said('Hello again.'))).context).toBeUndefined() // and quiet after
})

test('the band takes its word from the copies where its first witness kept their digests as they stand', async ($, on) => {
  const kept = { 'approved.json': 'sha-ticked-by-the-band', switch: 'sha-on\n' }
  const { seen, stored } = await world($, on, { stored: { [`kept-digests:${FOLDER}`]: kept } })
  seen.copies = { 'approved.json': 'ticked-by-the-band', switch: 'on\n' }
  expect((await $.prompt.submit(said('Hello again.'))).context).toBeUndefined()
  expect(stored.get(`word:${FOLDER}`)).toEqual({ 'approved.json': 'ticked-by-the-band', switch: 'on\n' })
})

test('the last line is always there: without the keyboard it says how to give it, with it the keys, the hotkeys the host’s', async ($, on) => {
  const { propose } = await world($, on)
  await propose()
  const before = await pane($, { isFocused: false })
  expect(before.lines[0]).toBe(`${HEAD} · notes`) // no hint in the header
  expect(before.lines.at(-1)).toBe(` ${LABELS.hintAll} · ${LABELS.toAnswer} y: yes · n: no · enter: change`) // the task's cursor row has no details: d would do nothing
  expect(await before.ui.find({ key: 'key-y' })).toBeUndefined()
  expect((await before.ui.find({ key: 'c1' }))?.props.autoFocus).toBe(true) // ctrl+x tab: the ring starts on the cursor
  await before.ui.unmount()
  const after = await pane($)
  expect(after.lines[0]).toBe(before.lines[0])
  expect(after.lines.at(-1)).toContain(`esc: ${LABELS.keys.close}`)
  expect((await after.ui.find({ key: 'key-y' }))?.props.hotkey).toBe('y')
  expect((await after.ui.find({ key: 'key-h' }))?.props.hotkey).toBe('h')
  expect(await after.ui.find({ key: 'key-x' })).toBeUndefined() // nothing closes it but OK, a change and esc
  await after.ui.unmount()
})

test('h opens the key list; h again closes it on the same mark, whose enter approves, the ring asked for after each drawing', async ($, on) => {
  const { seen, propose, clock, ring } = await world($, on, { check: 'off' })
  await propose(QUIET)
  const shown = await pane($)
  await shown.ui.press({ key: 'group-decide' }) // OK is Decide's: a plan that asks nothing opens on Work
  await shown.ui.unmount()
  await ring('ok')
  const held = await pane($)
  const before = linesOf(await held.ui.drawn())
  const first = seen.uiCalls.length
  const checks = seen.paneChecks
  await held.ui.press({ key: 'key-h' })
  await clock.settle()
  expect(seen.paneChecks).toBeGreaterThan(checks) // the kit lands no plugin's focus; it holds the wait before the ask
  expect(seen.uiCalls.slice(first)[0]).toBe('panes')
  expect((await held.ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true)
  expect((await held.ui.find({ key: 'key-h' }))?.props.hotkey).toBe('h') // the list's own h closes it
  expect(linesOf(await held.ui.drawn()).at(-1)).toBe(` ${LABELS.keys.close} · ${LABELS.keys.esc}: ${LABELS.keys.close}`)
  const second = seen.uiCalls.length
  const again = seen.paneChecks
  await held.ui.press({ key: 'key-h' })
  await clock.settle()
  expect(seen.uiCalls.slice(second)[0]).toBe('panes')
  expect(seen.paneChecks).toBeGreaterThan(again)
  expect(linesOf(await held.ui.drawn())).toEqual(before)
  expect((await held.ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true)
  await held.ui.press({ key: 'ok' })
  await clock.settle()
  expect(verbs(seen).filter(verb => verb === 'approve')).toHaveLength(1)
})

test('d opens a row’s details; d again closes them on the same row, whose line still opens, the ring asked for after each drawing', async ($, on) => {
  const { seen, propose, clock, ring } = await world($, on, { check: 'off' })
  await propose(QUIET)
  const shown = await pane($)
  await shown.ui.press({ key: 'group-work' }) // the piece is Work's
  await shown.ui.unmount()
  await ring('w2') // the piece's row, whose parts fold under d
  const held = await pane($)
  const before = linesOf(await held.ui.drawn())
  const first = seen.uiCalls.length
  const checks = seen.paneChecks
  await held.ui.press({ key: 'key-d' })
  await clock.settle()
  expect(seen.uiCalls.slice(first)[0]).toBe('panes')
  expect(seen.paneChecks).toBeGreaterThan(checks)
  expect(linesOf(await held.ui.drawn()).length).toBeGreaterThan(before.length)
  expect((await held.ui.find({ key: 'w2' }))?.props.autoFocus).toBe(true)
  const second = seen.uiCalls.length
  const again = seen.paneChecks
  await held.ui.press({ key: 'key-d' })
  await clock.settle()
  expect(seen.uiCalls.slice(second)[0]).toBe('panes')
  expect(seen.paneChecks).toBeGreaterThan(again)
  expect(linesOf(await held.ui.drawn())).toEqual(before)
  await held.ui.press({ key: 'w2' })
  await clock.settle()
  expect(await held.ui.find({ key: INPUT })).toBeDefined()
})

test('tab, shift+tab and the arrows walk the stops and never close the pane: twenty-odd moves each way, round at either end', async ($, on) => {
  const { seen, propose, ring, scroll } = await world($, on, { check: 'off' })
  await propose(BOTH)
  const stops = ['c0', 'c1', 'ok'] // Decide: each task that asks, and OK
  const held = await pane($) // drawn while they move
  const cursor = async () => cursorRow(linesOf(await held.ui.drawn()))
  for (let k = 0; k < 23; k++) await ring('key-h') // past the last stop onto the last line: the cursor down, round again
  expect(stops[23 % stops.length]).toBe('ok')
  expect(await cursor()).toBe(` ${LABELS.cursor} ${LABELS.ok}${LABELS.okLeft.replace('{n}', '2')}`)
  expect((await held.ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true)
  for (let k = 0; k < 23; k++) await ring('head') // past the first onto the header: up, round again
  expect(await cursor()).toContain('add saves the note')
  for (let k = 0; k < 23; k++) await ring('group-work') // the bar is the header's: up, round again
  expect(await cursor()).toContain('--list prints every note')
  for (let k = 0; k < 20; k++) expect(await ring(undefined)).toEqual({}) // off every element: kept on the list
  for (let k = 0; k < 20; k++) await scroll(k % 2 ? 1 : -1) // the arrows where the host would scroll its window
  expect(await cursor()).toContain('--list prints every note')
  await ring('c0') // the ring landing on a stop of its own moves the cursor there
  expect(await cursor()).toContain('add saves the note')
  await held.ui.unmount()
  expect(seen.closed).toBe(0)
  expect(seen.opened.length).toBe(1)
})

test('page down and page up move the cursor a page of the list, the window with it, the header and the bar staying', async ($, on) => {
  const { propose, scroll } = await world($, on, { check: 'off' })
  const long = { ...PLAN, items: [...Array(12).keys()].map(k => task(`UP${k}`, `row ${k} of a long list`, `Row ${k}? OK?`)) }
  await propose(long)
  const rows = 12
  const shown = async () => (await look($, { scroll: { offset: 0, bodyRows: rows } })).lines
  const first = await shown()
  expect(first.length).toBeLessThanOrEqual(rows) // the header and the last line stay; the rest windowed
  expect([first[0], first[1]]).toEqual([`${HEAD} · notes · ${LABELS.checkOff}`, ` [${LABELS.groups.decide} 12]  ${LABELS.groups.work}`])
  expect(first.at(-2)).toMatch(new RegExp(`^ ${LABELS.below} \\d+ ${LABELS.more}$`))
  await scroll(rows) // page down
  const down = await shown()
  expect(down.slice(0, 2)).toEqual(first.slice(0, 2)) // the header and the bar stay
  const at = Number(new RegExp(`^ ${LABELS.cursor} (\\d+)`).exec(cursorRow(down))?.[1])
  expect(at).toBeGreaterThan(2)
  expect(cursorRow(down)).toBe(` ${LABELS.cursor} ${String(at).padEnd(2)}  row ${at - 1} of a long list`) // the names in one column
  expect(down.at(-2)).toMatch(new RegExp(`^ ${LABELS.above} \\d+ ${LABELS.more} · ${LABELS.below} \\d+ ${LABELS.more}$`))
  for (let k = 0; k < 10; k++) await scroll(rows)
  expect(cursorRow(await shown())).toBe(` ${LABELS.cursor} ${LABELS.ok}${LABELS.okLeft.replace('{n}', '12')}`) // no further than OK
  for (let k = 0; k < 10; k++) await scroll(-rows)
  expect(cursorRow(await shown())).toContain('row 0 of a long list')
  await scroll(1, true) // a wheel's tick: the next stop
  expect(cursorRow(await shown())).toContain('row 1 of a long list')
})

test('a row taller than the pane is turned by the page keys to its end before the cursor leaves it', async ($, on) => {
  const { propose, scroll } = await world($, on, { check: 'off' })
  const words = Array.from({ length: 120 }, (_, k) => `word${k}`)
  await propose({ ...QUIET, items: QUIET.items.map((it: any, k: number) => (k ? it : { ...it, words: words.join(' ') })) })
  const rows = 10
  const seen = new Set<string>()
  const see = async () => {
    const { lines } = await look($, { scroll: { offset: 0, bodyRows: rows } })
    expect(lines.length).toBeLessThanOrEqual(rows)
    for (const word of lines.join(' ').match(/word\d+/g) ?? []) seen.add(word)
  }
  await see()
  for (let k = 0; k < 10; k++) await scroll(-rows) // from OK, where the plan opens, up to the row
  await see()
  expect(seen.has('word0')).toBe(true)
  for (let k = 0; k < 10; k++) {
    await scroll(rows)
    await see()
  }
  expect(words.filter(word => !seen.has(word))).toEqual([])
})

test('a change goes with the plan’s request and the sieve in the one message, at the prompt and after esc', async ($, on) => {
  const { propose, gone, clock } = await world($, on, { sieve: 'add tags\n\nLay it out.' })
  const sorted = 'add tags\n\nLay it out.'
  await propose()
  const open = await $.prompt.submit(said('sort them by name'))
  expect(open.context!.filter(each => each === sorted)).toEqual([sorted])
  await clock.settle()
  await $.turn.complete(ended)
  await clock.settle()
  await gone()
  const notice = await $.prompt.submit({ text: 'A task ended.', wait: false, origin: { kind: 'task-notification' } } as any)
  expect(notice.context).toContain(LABELS.unapprovedTold)
  expect(notice.context).not.toContain(sorted) // nobody typed it, so it changes nothing
  const aside = await $.prompt.submit(said('and newest first'))
  expect(aside.context!.filter(each => each === sorted)).toEqual([sorted])
  await clock.settle()
  await $.command.run(typed(''))
  await clock.settle()
  expect((await look($)).lines[0]).toBe(`${HEAD} · notes`) // a question or a change not proposed: the plan as it was
})

test('answers kept through a prompt sent while the picker is set aside, and the picker reopened', async ($, on) => {
  const { propose, gone, clock } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'key-y' })
  await first.ui.unmount()
  await gone()
  await $.prompt.submit(said('What does count return?')) // a question of theirs, not about the proposal
  await clock.settle()
  await $.command.run(typed(''))
  await clock.settle()
  expect(leftOf((await look($)).lines)).toBe(0) // their yes kept
})

test('the pane closed, as by esc: the proposal waits with its answers, the band says /frame-loop opens it, which it does', async ($, on) => {
  const { seen, propose, gone } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'key-y' })
  await first.ui.unmount()
  await gone()
  const aside = await peek($)
  expect(aside.text).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`)
  expect(await aside.ui.find({ type: 'Button' }).catch(() => undefined)).toBeUndefined()
  expect((await $.command.run(typed(''))).text).not.toContain(LABELS.pickerHolds) // the pane says what waits
  expect(seen.up).toBe(true) // opened again at their command
  expect(seen.opened.at(-1)).toMatchObject({ id: 'picker', focus: true, closeOnEscape: true })
  expect(leftOf((await look($)).lines)).toBe(0) // their yes kept
  expect((await peek($)).text).toBe('')
  expect(verbs(seen)).not.toContain('approve')
})

test('enter on a row opens one line under it with the keyboard in it; enter with words sends their change to that row', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const first = await pane($)
  expect(first.lines.at(-1)).toContain(`enter: ${LABELS.keys.change}`)
  await first.ui.press({ key: 'c1' }) // enter on the row under review
  await clock.settle()
  await first.ui.unmount()
  const open = await pane($)
  const row = open.lines.findIndex((l: string) => l.includes('--list prints every note'))
  expect(open.lines[row]?.trimEnd().endsWith(LABELS.review)).toBe(true) // nothing answered or changed yet
  expect(open.lines[row + 2]).toBe(`     ${LABELS.inputHint}`.padEnd(69) + '│') // under the row and its question
  expect((await open.ui.find({ key: INPUT }))?.props).toMatchObject({ placeholder: LABELS.inputHint, submitLabel: '', autoFocus: true, rows: 1, value: '' })
  expect(open.lines.at(-1)).toBe(` enter: ${LABELS.keys.confirm} · esc: ${LABELS.keys.back}`)
  expect(open.lines.filter((l: string) => /type|write/i.test(l))).toEqual([open.lines[row + 2]]) // the hint to write is only in the line
  expect((await open.ui.findAll({ type: 'Button' })).filter((b: any) => b.props.autoFocus)).toEqual([])
  expect((await open.ui.findAll({ type: 'Input' })).filter((i: any) => i.props.autoFocus)).toHaveLength(1)
  await open.ui.input({ key: INPUT, text: 'start the numbers at 0', kind: 'change' })
  await clock.settle()
  await open.ui.unmount()
  const typing = await pane($)
  expect(typing.lines[row]?.trimEnd().endsWith(LABELS.review)).toBe(true)
  expect(typing.lines[row + 2]).toBe(`     start the numbers at 0`.padEnd(69) + '│')
  expect((await typing.ui.find({ key: INPUT }))?.props).toMatchObject({ autoFocus: true, value: 'start the numbers at 0' })
  expect(typing.lines.at(-1)).toBe(` enter: ${LABELS.keys.send} · esc: ${LABELS.keys.back}`)
  expect(await typing.ui.find({ key: 'key-y' })).toBeUndefined() // every key is their words while they type
  expect(seen.submitted).toEqual([]) // nothing sent until they press enter there
  await typing.ui.input({ key: INPUT, text: 'start the numbers at 0' })
  await typing.ui.unmount()
  expect(seen.submitted.at(-1)).toBe('start the numbers at 0') // their line alone, as they typed it: all they see of it
  expect(seen.origins.at(-1)).toMatchObject({ kind: 'plugin', asUser: true }) // read bare, as their own words
  // the session's own channel: the classic prompt event the engine raises for their words adds what it changes
  const raised = await $.classic.UserPromptSubmit({ hook_event_name: 'UserPromptSubmit', prompt: 'start the numbers at 0' } as any)
  expect((raised as any).additionalContext?.slice(0, 2)).toEqual([
    `${LABELS.change} p1, ${LABELS.row} “2  --list prints every note, numbered from 1”`, LABELS.changeTold])
  const again = await $.classic.UserPromptSubmit({ hook_event_name: 'UserPromptSubmit', prompt: 'start the numbers at 0' } as any)
  expect((again as any).additionalContext ?? []).toEqual([]) // told once
  expect(seen.closed).toBe(1) // closed while the session answers
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.changeSent} · ${LABELS.opensAgain}`)
  // in the person's nouns, Claude and the plan: never the session or the picker
  expect((await peek($)).text).toBe('frame-loop · your change went to Claude · the plan comes back after its answer')
  await $.turn.complete(ended) // the session made no new proposal: the same one again
  expect(seen.up).toBe(true)
  expect(leftOf((await look($)).lines)).toBe(1)
  expect(verbs(seen)).not.toContain('approve')
})

test('enter in the empty line answers a row under review yes, as y does; spaces alone are empty', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await clock.settle()
  await first.ui.unmount()
  const typed_ = await pane($)
  await typed_.ui.input({ key: INPUT, text: '  ', kind: 'change' })
  await clock.settle()
  await typed_.ui.unmount()
  const spaces = await pane($)
  expect(spaces.lines.at(-1)).toBe(` enter: ${LABELS.keys.confirm} · esc: ${LABELS.keys.back}`) // spaces alone are empty
  expect(seen.submitted).toEqual([])
  expect(seen.closed).toBe(0)
  await spaces.ui.input({ key: INPUT, text: '  ' }) // enter in the empty line
  await clock.settle()
  await spaces.ui.unmount()
  const after = await pane($)
  expect(leftOf(after.lines)).toBe(0)
  expect(after.lines.some((l: string) => l.includes(LABELS.inputHint))).toBe(false) // the line closed
  expect(after.lines.some((l: string) => l.includes('--list prints every note') && l.trimEnd().endsWith(LABELS.yes))).toBe(true)
  expect((await after.ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true) // on to OK after the last
  await after.ui.unmount()
  expect(seen.submitted).toEqual([])
})

test('after enter confirms a row, enter opens the line under the next row the mark shows', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose(BOTH)
  const first = await pane($)
  expect(leftOf(first.lines)).toBe(2)
  const before = seen.paneChecks
  await first.ui.press({ key: 'c0' }) // enter on the first row under review
  await clock.settle()
  expect(await first.ui.find({ key: INPUT })).toBeDefined()
  await first.ui.input({ key: INPUT, text: '' }) // enter in the empty line: yes
  await clock.settle()
  expect(seen.paneChecks).toBeGreaterThan(before) // the ring was asked again only after the next drawing
  expect(await first.ui.find({ key: INPUT })).toBeUndefined()
  expect((await first.ui.find({ key: 'c1' }))?.props.autoFocus).toBe(true) // the mark is on the next under review
  await first.ui.press({ key: 'c1' }) // enter there
  await clock.settle()
  expect(await first.ui.find({ key: INPUT })).toBeDefined() // its line opened
  const lines = linesOf(await first.ui.drawn())
  const row = lines.findIndex((line: string) => line.includes('--list prints every note'))
  expect(lines[row + 2]).toContain(LABELS.inputHint)
})

test('with one row left under review, enter, enter, then enter approves the proposal', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const first = await pane($)
  const before = seen.paneChecks
  await first.ui.press({ key: 'c1' })
  await clock.settle()
  await first.ui.input({ key: INPUT, text: '' })
  await clock.settle()
  expect(seen.paneChecks).toBeGreaterThan(before)
  expect((await first.ui.find({ key: 'ok' }))?.props.autoFocus).toBe(true) // the mark is on OK
  await first.ui.press({ key: 'ok' })
  await clock.settle()
  expect(verbs(seen).filter(verb => verb === 'approve')).toHaveLength(1)
  expect(seen.ran.at(-1)?.slice(1, 4)).toEqual(['approve', 'p1', '--ticked'])
  // the question they said yes to goes to the session beside what they approved, so it knows their answer
  expect(seen.submitted.at(-1)).toBe(`I approved 2 rows.\n${LABELS.answeredYes}\n  2  ${QUESTION}`)
})

test('enter, back off the line, then enter opens the same row’s line again', async ($, on) => {
  const { seen, propose, clock, ring } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await clock.settle()
  expect(await first.ui.find({ key: INPUT })).toBeDefined()
  const before = seen.paneChecks
  await ring('c1') // the host's ring leaves the line for the row itself
  expect(seen.paneChecks).toBeGreaterThan(before) // the ask waits for the drawing without the line
  expect(await first.ui.find({ key: INPUT })).toBeUndefined()
  await first.ui.press({ key: 'c1' })
  await clock.settle()
  expect(await first.ui.find({ key: INPUT })).toBeDefined()
})

test('enter in an empty line closes a row not under review, unanswered; their words at the prompt change the whole', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await $.prompt.submit(said(SAID))
  await propose()
  const sentBefore = seen.submitted.length
  const first = await pane($)
  await first.ui.press({ key: 'group-work' }) // a task that asks nothing is Work's
  await first.ui.press({ key: 'c0' })
  await clock.settle()
  await first.ui.unmount()
  const clear = await pane($)
  await clear.ui.input({ key: INPUT, text: '' })
  await clock.settle()
  await clear.ui.unmount()
  const closed = await pane($)
  expect(closed.lines.some((l: string) => l.includes(LABELS.inputHint))).toBe(false)
  expect(leftOf(closed.lines)).toBe(1)
  expect((await closed.ui.find({ key: 'c0' }))?.props.autoFocus).toBe(true)
  expect(await closed.ui.find({ key: 'said' })).toBeUndefined() // no stop of their sentence: it is the host's
  expect(seen.submitted).toHaveLength(sentBefore)
  await closed.ui.unmount()
  const told = await $.prompt.submit(said('start the numbers at 0'))
  expect(told.context?.[0]).toBe(`${LABELS.change} p1`) // a line at the prompt is their change to the whole
})

test('a change longer than its line is drawn whole above it inside the table: the Input stays one row, as the host cuts a longer one', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await first.ui.unmount()
  const typing = await pane($)
  const long = 'start the numbers at zero, and keep each note to one line of at most eighty characters please'
  await typing.ui.input({ key: INPUT, text: long, kind: 'change' } as any) // each key as the host tells it
  await clock.settle()
  await typing.ui.unmount()
  const grown = await pane($)
  const field = (await grown.ui.find({ key: INPUT }))?.props
  expect(field).toMatchObject({ value: long, rows: 1 })
  const line = (await grown.ui.drawn()).children.find((c: any) => inputOf(c))
  expect(flat(line.children[1]).split('\n')).toHaveLength(1)
  expect(line.children[0].props.width).toBe(69) // up to the table's rule, at the pane's 78 columns
  const drawn = flat(await grown.ui.drawn())
  expect(drawn.replace(/[\s│]+/g, ' ')).toContain('of at most eighty characters please') // whole, above the field
  await grown.ui.unmount()
  expect(seen.submitted).toEqual([]) // typing sends nothing
})

// Cells as a terminal draws the rows below: two for each Chinese character, one for the rest.
const cellsIn = (x: string) => [...x].reduce((n, c) => n + (/[\u3000-\u303f\u4e00-\u9fff\uff01-\uff60]/.test(c) ? 2 : 1), 0)

test('a row in Chinese is padded to the picker’s width in cells: no line runs past the pane, and the rule stays in its column', async ($, on) => {
  const { propose } = await world($, on)
  const words = '笔记列表按添加的顺序编号显示，每一行只显示一条笔记，编号从一开始'
  await propose({ ...PLAN, items: PLAN.items.map((it: any, k: number) => (k === 1 ? { ...it, words } : it)) })
  const { lines, text } = await look($, { bodyColumns: 81 })
  expect(text).toContain('笔记列表')
  const ruled = lines.filter(l => l.includes('│'))
  expect(ruled.length).toBeGreaterThan(1)
  for (const line of lines.slice(2, -1)) expect(cellsIn(line)).toBeLessThanOrEqual(81) // the header and the keys wrap in the host
  for (const line of ruled) expect(cellsIn(line.slice(0, line.indexOf('│')))).toBe(cellsIn(ruled[0]!.slice(0, ruled[0]!.indexOf('│'))))
})

test('the ring moved off the line closes it, nothing sent and nothing answered', async ($, on) => {
  const { seen, propose, clock, ring } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await clock.settle()
  await first.ui.unmount()
  await ring('ok')
  const moved = await pane($)
  expect(moved.lines.some((l: string) => l.includes(LABELS.inputHint))).toBe(false)
  expect(leftOf(moved.lines)).toBe(1)
  await moved.ui.unmount()
  expect(seen.submitted).toEqual([])
})

test('a plugin focus retry, or a focus with no element, leaves the line and its words open', async ($, on) => {
  const { propose, clock, ring } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await clock.settle()
  await first.ui.unmount()
  const typing = await pane($)
  await typing.ui.input({ key: INPUT, text: 'keep this change', kind: 'change' })
  await clock.settle()
  await typing.ui.unmount()
  await ring('c1', 'plugin') // a stale ring retry from before the line opened
  await ring(undefined, 'plugin')
  await ring(undefined, 'person') // the ring did not move off the line
  const held = await pane($)
  expect((await held.ui.find({ key: INPUT }))?.props.value).toBe('keep this change')
  expect(held.lines.at(-1)).toBe(` enter: ${LABELS.keys.send} · esc: ${LABELS.keys.back}`)
  await held.ui.unmount()
})

test('a line they type at the host’s prompt is a change to the whole proposal, even with a row’s line open', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await first.ui.unmount()
  const sent = await $.prompt.submit(said('and a delete command'))
  expect(sent.context).toEqual([`${LABELS.change} p1`, LABELS.changeTold, `${LABELS.pickerNow} ${LABELS.pickerHolds} p1 · ${LABELS.pickerChanged}`,
    LABELS.unapprovedTold])
  expect(seen.closed).toBe(1)
  const again = await propose({ ...PLAN, place: 'web', title: 'notes with delete' }) // its answer, whatever its place
  expect(again.result).toContain(LABELS.replaced.replace('{id}', 'p1'))
  await clock.settle()
  const { lines } = await look($)
  expect([lines[0], leftOf(lines)]).toEqual([`${HEAD} · notes → web`, 1])
  await $.turn.complete(ended)
  expect((await look($)).lines[0]).toBe(`${HEAD} · notes → web`) // the new one stays open
  expect(verbs(seen)).not.toContain('approve')
})

test('a change that never entered, dropped by another hook, opens the picker again at once', async ($, on) => {
  const { seen, propose } = await world($, on, { drop: true }) // beneath the band: the line never reaches the session
  await propose()
  await $.prompt.submit(said('wait'))
  expect(leftOf((await look($)).lines)).toBe(1)
  const first = await pane($)
  await first.ui.press({ key: 'c1' })
  await first.ui.unmount()
  const line = await pane($)
  await line.ui.input({ key: INPUT, text: 'start at 0' })
  await line.ui.unmount()
  expect(seen.up).toBe(true)
  expect(leftOf((await look($)).lines)).toBe(1)
})

test('the session withdraws a proposal only at their word: refused without a change of theirs, done after one', async ($, on) => {
  const { seen, propose } = await world($, on)
  await propose()
  const refused = { deny: `frame-loop: withdraw · ${LABELS.withdrawRefused} p1` }
  expect(await dropping($, 'p1', 'drop it')).toEqual(refused) // nothing of theirs came
  expect(leftOf((await look($)).lines)).toBe(1)
  await $.prompt.submit(said('don’t drop it, I changed my mind'))
  expect(await dropping($, 'p1', 'drop it')).toEqual(refused) // a part of their message says something else
  await $.prompt.submit(said('drop it, I changed my mind'))
  expect(await dropping($, 'p1', 'don’t drop it, I changed my mind')).toEqual(refused) // an older one stands no more
  for (const asks of [undefined, false, 'true']) { // nor is a wish of theirs read out of a field left out
    expect((await dropping($, 'p1', 'drop it, I changed my mind', asks)).deny).toBeDefined()
  }
  const done = await dropping($, 'p1', 'Drop it,  I changed my mind')
  expect(done.result).toBe(closedTold('p1')) // the picker holds no other: nothing of it
  expect((await peek($)).text).toBe('')
  expect(seen.up).toBe(false)
  expect(verbs(seen)).not.toContain('approve')
})

test('without the keyboard the pane says what a line typed at the prompt sends, and the hint goes as it closes', async ($, on) => {
  const { propose } = await world($, on, { check: 'off' })
  await propose(QUIET)
  expect((await look($, { isFocused: false })).lines.at(-1)).toContain(LABELS.hintAll)
  await ($.prompt as any).edit({ text: '', cursor: 0, start: 0, end: 0, inputText: 'h', origin: { kind: 'composer' } }).catch(() => undefined)
  const typed_ = await look($, { isFocused: false })
  expect(typed_.lines[0]).toContain(LABELS.checkOff)
  expect(typed_.lines.at(-1)?.startsWith(` ${LABELS.sendsAll} · ${LABELS.toAnswer}`)).toBe(true)
  const held = await pane($)
  await held.ui.press({ key: 'key-o' }) // approved: the picker closes
  await held.ui.unmount()
  const after = await peek($)
  expect(after.text).not.toContain(LABELS.hintAll)
  expect(after.text).not.toContain(LABELS.sendsAll)
})

test('after the turn their approval started, the band at rest draws nothing, not what was approved', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const { seen, clock, propose } = await world($, on, { check: 'off' })
  await propose(QUIET)
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' })
  await ui.unmount()
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`)
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 1, fulfilled: 1, rest: 0 }, spent: '168.1k tokens', at: 9 })
  await clock.advance(1000)
  await $.turn.complete(ended) // the turn that built it ended
  expect((await peek($)).text).toBe('')
  expect(((await $.command.run(typed(''))).text ?? '').split('\n')[0]).toBe(`1 ${LABELS.of} 2 ${LABELS.counts.fulfilled} · 168.1k tokens`)
})

test('with tasks the person closed, /frame-loop leads with those settled, then each part once, and the band at rest draws none of it', async ($, on) => {
  // the line that read «4 of 8 tasks passed · 4 closed by you», where 4 or 8 could be taken for passed
  const at = (tension: unknown) => JSON.stringify({ line: '', tension, parts: { passed: 0, total: 8, pieces: 0 }, at: 1 })
  const live = `${FOLDER}/live/s1.json`
  const { seen, clock } = await world($, on, { files: { [live]: at({ open: 0, fulfilled: 4, rest: 4 }) } })
  await clock.advance(1000)
  const settled = 'frame-loop · 8 of 8 tasks settled · 4 passed · 4 closed by you'
  expect((await peek($)).lines).toEqual([]) // settled: its block told it, and the band draws nothing
  expect(((await $.command.run(typed(''))).text ?? '').split('\n')[0]).toBe(settled.replace('frame-loop · ', ''))
  seen.files[live] = at({ open: 2, fulfilled: 4, rest: 2 })
  await clock.advance(1000)
  expect((await peek($)).lines).toEqual([])
  expect(((await $.command.run(typed(''))).text ?? '').split('\n')[0]).toBe('6 of 8 tasks settled · 4 passed · 2 closed by you · 2 open')
  seen.files[live] = at({ open: 2, fulfilled: 1, rest: 0 }) // none closed: as it was
  await clock.advance(1000)
  expect((await peek($)).lines).toEqual([])
  expect(((await $.command.run(typed(''))).text ?? '').split('\n')[0]).toBe('1 of 3 tasks passed · 2 open')
})

test('where the host leaves the pane undrawn, the band says a plan waits and /frame-loop opens it, which draws it', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off', narrow: true })
  await propose()
  expect(seen.placed).toBe(false)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`)
  expect((await peek($)).text).toBe('frame-loop · a plan waits · /frame-loop opens it') // the person's noun, never a proposal
  await clock.advance(1000)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`) // the host's list says so too
  const opens = seen.opened.length
  seen.narrow = false // the person's own open is drawn at any width
  await $.command.run(typed(''))
  expect(seen.opened.length).toBe(opens + 1)
  expect(seen.placed).toBe(true)
  expect((await peek($)).text).toBe('')
})

test('a pane drawn but never given the keyboard: the band says ctrl+x tab answers it, until the pane holds the keys', async ($, on) => {
  const { seen, propose, clock, ring } = await world($, on, { check: 'off' })
  seen.holding = false // text in their prompt, say: the host opens the pane without the keyboard
  await propose()
  await clock.advance(1000)
  expect((await peek($)).text).toBe('') // a moment for the host to give it
  await clock.advance(1000)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.answers}`)
  seen.holding = true
  await ring('c0', 'plugin') // ctrl+x tab: the cursor's element takes the ring
  await clock.advance(1000)
  expect((await peek($)).text).toBe('')
})

test('a pane that held the keyboard and lost it: the band says /frame-loop answers it, the prompt emptied first where it holds words', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose(QUIET)
  await clock.advance(1000)
  expect((await peek($)).text).toBe('') // the pane holds the keys: nothing to say
  seen.holding = false // a key that is no hotkey handed the keys to the host's prompt
  await clock.advance(1000)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`)
  await ($.prompt as any).edit({ text: '', cursor: 0, start: 0, end: 0, inputText: 'yes', origin: { kind: 'composer' } }).catch(() => undefined)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.waiting} · ${LABELS.emptyFirst}`) // the host gives no keys over words
  seen.holding = true
  await clock.advance(1000)
  expect((await peek($)).text).toBe('')
})

test('a line left open under a row as the keyboard leaves the pane closes, nothing sent, and asks no keys back', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose()
  const first = await pane($)
  await first.ui.press({ key: 'c1' }) // its line opens under it
  await clock.settle()
  await first.ui.unmount()
  const open = await pane($)
  expect(open.lines.at(-1)).toBe(` enter: ${LABELS.keys.confirm} · esc: ${LABELS.keys.back}`)
  await open.ui.unmount()
  const sent = seen.submitted.length
  const asked = seen.focused.length
  seen.holding = false // the keys gone to the host's prompt
  await clock.advance(1000)
  const shut = await look($, { isFocused: false })
  expect(shut.lines.some((l: string) => l.includes(LABELS.inputHint))).toBe(false) // the line closed with nothing sent
  expect(shut.lines.at(-1)).not.toBe(` enter: ${LABELS.keys.confirm} · esc: ${LABELS.keys.back}`)
  expect(seen.submitted).toHaveLength(sent)
  expect(seen.focused).toHaveLength(asked) // no keys asked back from where the person put them
})

test('pieces approved: the band asks no maker in the background, as each part is read in one turn', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  const labels = { layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] }
  const PIECES = {
    kind: 'piece', place: '', title: 'notes', holds: [], split: null, options: null, reason: null, found: [],
    items: [
      { words: 'add takes tags.', of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null, ledger: { id: 'UP1', ...labels } },
      { words: 'add stores the tags.', of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
        ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [] } },
    ],
  }
  await propose(PIECES)
  const first = await pane($)
  await first.ui.press({ key: 'key-o' }) // o, from Work, where a plan that asks nothing opens
  await clock.settle()
  await first.ui.unmount()
  await clock.settle()
  expect(seen.ran.filter(a => a[1] === 'fixtures')).toEqual([]) // nothing is made before a piece is done
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`) // as the approval counted them, whatever the proposal lists
})

test('files changed while a proposal waits: the failure stands under the pane’s header and in the band, until it is closed', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const failed = 'frame-loop: Unapproved work · 3 files changed while proposal p1 waited in the picker, and nothing of it is approved. Approve it there, or close it.'
  const { seen, clock, propose, gone } = await world($, on)
  await propose()
  await $.classic.Stop({ stop_hook_active: false } as any) // each look names what the picker holds, none of it approved
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', 'p1'])
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 0 }, at: 5, alert: failed, unapproved: { said: failed, files: 3, proposals: ['p9'] } })
  await clock.advance(1000)
  expect((await look($)).text).not.toContain('failed') // not a proposal of this picker's: nothing of it drawn
  seen.files[live] = JSON.stringify({ line: 'x', tension: { open: 0 }, at: 6, alert: failed, unapproved: { said: failed, files: 3, proposals: ['p1'] } })
  await clock.advance(1000)
  expect((await look($)).lines[1]?.startsWith(' frame-loop: Unapproved work · 3 files changed while proposal p1 waited')).toBe(true) // under the header
  expect((await peek($)).lines).toEqual([failed]) // and the band's alert
  await gone()
  expect((await peek($)).lines).toEqual([failed, `${LABELS.name} · ${LABELS.waiting} · ${LABELS.opens}`])
  expect((await dropping($, 'p1', 'drop it')).deny).toBeDefined() // no word of theirs
  await $.command.run(typed(''))
  await $.prompt.submit(said('drop it')) // their change, and the session withdraws it at their word
  await dropping($, 'p1', 'drop it')
  expect((await peek($)).text).not.toContain('failed')
  expect((await $.prompt.submit(said('ok'))).context).toEqual([closedTold('p1')])
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', ''])
})

test('the picker shows no sentence of theirs, pasted or typed: their words stay in the host’s own window', async ($, on) => {
  const { propose } = await world($, on, { check: 'off' })
  await $.prompt.submit(said('\n<pasted_content id="7">\nwrite me a notes tool\n\nwith add and list\n</pasted_content id="7">\n'))
  await propose()
  const { lines } = await look($)
  expect(lines.join('\n')).not.toMatch(/write me a notes tool|pasted_content|⏎/)
  expect(lines.join('\n')).not.toContain('You said')
})

test('a second proposal waits behind the open one, says behind which, and opens when that one closes', async ($, on) => {
  const { seen, propose, clock } = await world($, on)
  await propose()
  const second = await propose({ ...PLAN, place: 'web', title: 'notes at web' })
  expect(second.result).toBe(`Stored as p2.\n${holds('p1')} · ${LABELS.pickerWaiting} p2\n${LABELS.pickerActs}`)
  await $.prompt.submit(said('drop the first')) // their change; the session withdraws it, and the next opens
  await dropping($, 'p1', 'drop the first')
  await clock.settle()
  expect(seen.ran.filter(a => a[1] === 'show').map(a => a[2]).at(-1)).toBe('p2') // read back as it opens
  expect(seen.up).toBe(true)
})

test('a plan closed by esc is dropped at a line the person typed, in that turn, and the next opens', async ($, on) => {
  const { seen, propose, gone, clock } = await world($, on)
  await propose()
  await propose({ ...PLAN, place: 'web', title: 'notes at web' })
  await gone()
  const drop = () => dropping($, 'p1', 'drop the first one')
  expect((await drop()).deny).toBeDefined() // the session’s own idea, with no word of theirs
  await $.prompt.submit(said('drop the first one'))
  expect((await drop()).deny).toBeUndefined()
  await clock.settle()
  expect(seen.ran.filter(a => a[1] === 'show').map(a => a[2]).at(-1)).toBe('p2')
})

test('a line that never went in lets the session drop no plan the person closed', async ($, on) => {
  const { propose, gone } = await world($, on, { drop: true })
  await propose()
  await gone()
  await $.prompt.submit(said('what does add print?')) // dropped by another hook, so the session never read it
  expect((await dropping($, 'p1', 'drop it')).deny).toBeDefined()
})

test('a plan that waits is read again where one read of it fails, and named as closed where none can', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose(QUIET)
  await propose({ ...QUIET, place: 'web', title: 'notes at web' })
  await propose({ ...QUIET, place: 'api', title: 'notes at api' })
  const path = `${FOLDER}/proposals/p2.json`
  const kept = seen.files[path]!
  delete seen.files[path]
  const first = await pane($)
  const approved = first.ui.press({ key: 'key-o' })
  await pause(20)
  seen.files[path] = kept
  await clock.advance(1000)
  await approved
  await first.ui.unmount()
  expect((await look($)).text).toContain('notes → web')
  delete seen.files[`${FOLDER}/proposals/p3.json`]
  await clock.advance(2000)
  const second = await pane($)
  const last = second.ui.press({ key: 'key-o' })
  for (let n = 0; n < 8; n++) {
    await pause(5)
    await clock.advance(1000)
  }
  await last
  await second.ui.unmount()
  expect(seen.up).toBe(false)
  expect(seen.logs).toContain(answered(closedTold('p3'))) // the person sees it, and the session is told at its next prompt
  await $.prompt.submit(said('and now?'))
  expect([...(seen.contexts.at(-1) ?? []), ...seen.submitted].join('\n')).toContain(closedTold('p3'))
})

const CLOSING = { kind: 'close', place: '', holds: [], found: [], reason: { words: 'Done as they are.', about: ['A task.', 'A second.'], kept: true },
  items: ['A task.', 'A second.'].map(words => ({ words, owner: 'parts', of: 'They asked.', narrows: null, predicts: 'fulfilled', step: null, ask: 'Keep this row as it stands, closed by you?', ledger: { rests: [], parts: [] } })) }
test('a close whose rows left with the plan approved before it opens as built again, and one with none left is let go', async ($, on) => {
  const moved: Record<string, string> = {}
  const { seen, propose, clock } = await world($, on, { check: 'off', moved })
  await propose(QUIET)
  await propose({ ...CLOSING, title: 'Close both' })
  await propose({ ...CLOSING, title: 'Close the other', reason: { ...CLOSING.reason, about: ['A third.'] } })
  seen.files[`${FOLDER}/proposals/p9.json`] = JSON.stringify({ id: 'p9', ...CLOSING, items: CLOSING.items.slice(1), reason: { ...CLOSING.reason, about: ['A second.'] } })
  Object.assign(moved, { p2: 'p9', p3: '' })
  const first = await pane($)
  await first.ui.press({ key: 'key-o' }) // the plan before them is approved, and took a row of the first close out
  await first.ui.unmount()
  const drawn = (await look($)).text
  expect([drawn.includes('A second.'), drawn.includes('A task.')]).toEqual([true, false]) // about what is left alone
  await clock.advance(2000)
  const second = await pane($)
  await second.ui.press({ key: 'key-y' })
  await second.ui.press({ key: 'key-o' })
  await second.ui.unmount()
  expect(seen.ran.filter(a => a[1] === 'approve').map(a => a[2])).toEqual(['p1', 'p9']) // approved as built again
  await clock.advance(2000)
  expect(seen.up).toBe(false) // the last had nothing left: let go, and nothing of it stands in the way
  expect(seen.logs).toContain(answered(closedTold('p3', GONE)))
  await $.prompt.submit(said('and now?'))
  expect([...(seen.contexts.at(-1) ?? []), ...seen.submitted].join('\n')).toContain(closedTold('p3', GONE))
})

// A new plan that two others hold back, and a close that ends one of those, sent while the plan is open.
const heldBack = async ($: any, on: any, more: Given = {}) => {
  const given: Given = { check: 'off', full: '2 plans are open · finish or close one of them first', blocking: ['A task.', 'Another.'], ...more }
  const { seen, propose, clock, ring } = await world($, on, given)
  await propose(PLAN)
  return { given, seen, propose, clock, ring, closes: () => propose({ ...CLOSING, title: 'Close both' }) }
}
const approves = (seen: any) => seen.ran.filter((a: string[]) => a[1] === 'approve').map((a: string[]) => a[2])

test('a close that makes room for the plan held back opens in front of it, and the plan is back with their yes', async ($, on) => {
  const { given, clock, seen, closes } = await heldBack($, on)
  await pressed($, 'key-y')
  expect(leftOf((await look($)).lines)).toBe(0)
  const told = await closes()
  expect(JSON.stringify(told)).toContain('p2 · open · waiting: p1') // Claude reads which of the two is open
  expect((await look($)).text).toContain('A second.')
  await clock.advance(1100)
  await pressed($, 'key-y', 'key-y')
  given.full = ''
  await pressed($, 'key-o')
  await clock.settle()
  const back = await look($)
  expect([approves(seen), back.text.includes('2 plans are open'), leftOf(back.lines)]).toEqual([['p2'], false, 0])
  await clock.advance(1100)
  await pressed($, 'key-o')
  expect(approves(seen)).toEqual(['p2', 'p1'])
})

test('a y, an empty line or an OK within a second of such a swap answers nothing of the close, and each does after it', async ($, on) => {
  const { clock, seen, closes } = await heldBack($, on)
  await closes()
  const left = async () => leftOf((await look($)).lines)
  expect(await left()).toBe(2)
  await pressed($, 'key-y', 'key-y')
  expect(await left()).toBe(2)
  const enter = async () => { // with nothing in the line under a row it is a yes
    const { ui } = await pane($)
    await ui.input({ key: INPUT, text: '' })
    await ui.unmount()
  }
  await pressed($, 'c0')
  await enter()
  expect(await left()).toBe(2)
  await clock.advance(1100)
  await enter()
  expect(await left()).toBe(1)
  await pressed($, 'key-y')
  expect([await left(), approves(seen)]).toEqual([0, []])
})

const types = ($: any, text: string, inputText: string) =>
  $.prompt.edit({ text, cursor: 0, start: 0, end: text.length, inputText, origin: { kind: 'composer' } }).catch(() => undefined)
test('no close comes in front while the prompt holds text, nor is it read then, and it does once the prompt is empty', async ($, on) => {
  const { clock, seen, closes } = await heldBack($, on)
  await types($, '', 'what of the ')
  await closes()
  const reads = seen.ran.filter((a: string[]) => a[1] === 'show').length
  await clock.advance(3000)
  expect((await look($)).text).toContain('2 plans are open')
  expect(seen.ran.filter((a: string[]) => a[1] === 'show').length).toBe(reads)
  await types($, 'what of the ', '')
  await clock.advance(1000)
  await clock.settle()
  expect((await look($)).text).toContain('A second.')
})

// The same with that close waiting behind the plan, as the prompt held text while it came; and the prompt emptied.
const waitsBehind = async ($: any, on: any, more: Given = {}) => {
  const all = await heldBack($, on, more)
  await types($, '', 'what of the ')
  await all.closes()
  expect((await look($)).text).toContain('2 plans are open')
  return { ...all, empties: () => types($, 'what of the ', '') }
}
test('a close that waited and lost rows since comes in front as built again of those still open', async ($, on) => {
  const moved: Record<string, string> = {}
  const { clock, seen, empties } = await waitsBehind($, on, { moved })
  seen.files[`${FOLDER}/proposals/p9.json`] = JSON.stringify({ id: 'p9', ...CLOSING, items: CLOSING.items.slice(0, 1), reason: { ...CLOSING.reason, about: ['A task.'] } })
  moved.p2 = 'p9'
  await empties()
  await clock.advance(2000)
  const { text } = await look($)
  expect([text.includes('A task.'), text.includes('A second.'), text.includes('2 plans are open')]).toEqual([true, false, false])
})

for (const [how, why] of [['with nothing left', GONE], ['not to be read any more', '']] as const) {
  test(`a close that waited, ${how}, is let go and told once, and the plan stays open`, async ($, on) => {
    const moved: Record<string, string> = {}
    const { clock, seen, empties } = await waitsBehind($, on, { moved })
    if (why) moved.p2 = ''
    else delete seen.files[`${FOLDER}/proposals/p2.json`]
    await empties()
    for (let k = 0; k < 6; k++) await clock.advance(1000)
    expect(seen.logs.filter((said: string) => said === answered(closedTold('p2', why))).length).toBe(1)
    const asks = seen.ran.filter((a: string[]) => a[1] === 'show' && a[2] === 'p2').length
    await clock.advance(3000)
    expect(seen.ran.filter((a: string[]) => a[1] === 'show' && a[2] === 'p2').length).toBe(asks) // and asked for no more
    expect((await look($)).text).toContain('2 plans are open')
  })
}

test('a close that two plans sent at once and the tick all find, no longer to be read, is read by one of them and told once', async ($, on) => {
  const { given, clock, seen, empties } = await waitsBehind($, on)
  delete seen.files[`${FOLDER}/proposals/p2.json`]
  given.shows = () => pause(5)
  await empties()
  const reads = () => seen.ran.filter((a: string[]) => a[1] === 'show' && a[2] === 'p2').length
  const before = reads()
  seen.next = { ...QUIET, plan: 'b'.repeat(16) } // a plan brought back, which waits behind the new one
  await Promise.all([$.tool.call({ tool: TOOL, ...QUIET } as any), $.tool.call({ tool: TOOL, ...QUIET } as any), clock.advance(1000),
    (async () => { for (let k = 0; k < 12; k++) await pause(20).then(() => clock.advance(200)) })()])
  expect(seen.logs.filter((said: string) => said === answered(closedTold('p2'))).length).toBe(1)
  expect(reads() - before).toBe(5) // each try of one reader
  await $.prompt.submit(said('and now?'))
  expect([...(seen.contexts.at(-1) ?? []), ...seen.submitted].join('\n').split(closedTold('p2')).length).toBe(2) // Claude is told once too
})

// A close found as it may come in front, and what they do while it is still being read.
const whileRead = async ($: any, on: any, does: (all: any) => Promise<void>, more: Given = {}) => {
  const all = await heldBack($, on, more)
  await types($, '', 'what of the ')
  await all.closes()
  let read = () => {}
  const reading = new Promise<void>(end => { read = end })
  all.given.shows = () => reading
  await types($, 'what of the ', '')
  const tick = all.clock.advance(1000)
  await pause(20)
  await does(all)
  read()
  await tick
  await pause(20)
  await all.clock.settle()
  return all
}
test('no close comes in front where they began to write while it was read', async ($, on) => {
  const { clock } = await whileRead($, on, () => types($, '', 'what of '))
  expect((await look($)).text).toContain('2 plans are open')
  await types($, 'what of ', '')
  await clock.advance(1000)
  await clock.settle()
  expect((await look($)).text).toContain('A second.')
})

test('no close comes in front where their OK over noes was on its way while it was read', async ($, on) => {
  let write = () => {}
  const written = new Promise<void>(end => { write = end })
  let ok: Promise<unknown> = Promise.resolve()
  const { seen, clock } = await whileRead($, on, async ({ ring }) => {
    await pressed($, 'key-n')
    await ring('g0')
    await pressed($, 'key-n')
    const { ui } = await pane($)
    ok = ui.press({ key: 'ok' })
    await pause(20)
    await ui.unmount()
  }, { filters: ['filter.a.clean one'], answers: () => written })
  expect((await look($)).text).not.toContain('A second.')
  write()
  await ok
  await clock.settle()
  expect(seen.submitted.length).toBe(1)
  expect((await peek($)).text).toContain(LABELS.opensAgain)
})

test('no close comes in front between an OK over noes and the message that sends them', async ($, on) => {
  let write = () => {}
  const written = new Promise<void>(end => { write = end })
  const { clock, seen, ring, closes } = await heldBack($, on, { filters: ['filter.a.clean one'], answers: () => written })
  await pressed($, 'key-n') // to the task it asks about, then to the Git filters
  await ring('g0')
  await pressed($, 'key-n')
  await types($, '', 'what of the ')
  await closes()
  const { ui } = await pane($)
  const ok = ui.press({ key: 'ok' }) // their no to the filters is written first, which takes its time
  await pause(20)
  await ui.unmount()
  await types($, 'what of the ', '')
  await clock.advance(3000)
  expect((await look($)).text).not.toContain('A second.')
  write()
  await ok
  await clock.settle()
  expect(seen.submitted.length).toBe(1)
  expect((await peek($)).text).toContain(LABELS.opensAgain) // the plan is with Claude, the close still behind it
  await $.turn.complete(ended)
  await clock.advance(2000)
  expect((await look($)).text).toContain('A second.')
})

test('an OK on a close with none of its rows left lets it go, and says why', async ($, on) => {
  const { seen, propose } = await world($, on, { check: 'off', approve: () => ({ exitCode: 1, stdout: JSON.stringify({ written: [], approved: 0, gone: GONE, said: 'It is gone.' }), stderr: '' }) })
  await propose({ ...CLOSING, title: 'Close both' })
  const it = await pane($)
  await it.ui.press({ key: 'key-y' })
  await it.ui.press({ key: 'key-y' })
  await it.ui.press({ key: 'key-o' })
  await it.ui.unmount()
  expect(seen.up).toBe(false)
  expect(seen.logs).toContain(answered(closedTold('p1', GONE)))
})

test('what another hand wrote since the last look is put back before an OK is written, and told', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off', stored: { [`word:${FOLDER}`]: { 'approved.json': 'theirs', switch: null } } })
  await propose(QUIET)
  seen.copies = { 'approved.json': 'forged', switch: 'on\n' }
  const { ui } = await pane($)
  const from = seen.order.length
  await ui.press({ key: 'key-o' })
  await clock.settle()
  await ui.unmount()
  expect(seen.order.slice(from).filter(verb => verb === 'look' || verb === 'approve')).toEqual(['look', 'approve'])
  expect(seen.copies.switch).toBe(null) // so the approval's own answer carries nothing of theirs that is not
  expect((await $.prompt.submit(said('and now?'))).context).toContain('Put back: approved.json, switch.')
})

test('the o that approved one plan never approves the next, which opens under it', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off' })
  await propose(QUIET)
  await propose({ ...QUIET, place: 'web', title: 'notes at web' })
  const press = async (key: string) => {
    const { ui } = await pane($)
    await ui.press({ key })
    await ui.unmount()
  }
  const approved = () => seen.ran.filter(a => a[1] === 'approve').map(a => a[2])
  await press('key-o')
  await clock.advance(450)
  await press('key-o') // pressed again before the plan that took its place can be read
  await press('ok') // enter on OK, all the same
  expect(approved()).toEqual(['p1'])
  await clock.advance(1000)
  await press('key-o')
  expect(approved()).toEqual(['p1', 'p2'])
})

test('an approval with another proposal waiting carries the picker in its sentence, which an empty picker leaves out', async ($, on) => {
  const { seen, propose } = await world($, on, { check: 'off' })
  await propose(QUIET)
  await propose({ ...QUIET, place: 'web', title: 'notes at web' })
  const { ui } = await pane($)
  await ui.press({ key: 'key-o' })
  const [said, ...told] = (seen.submitted.at(-1) ?? '').split('\n')
  expect(said).toBe('I approved 2 rows.')
  expect(told[0]?.startsWith(`${LABELS.pickerNow} ${LABELS.pickerHolds} p2`)).toBe(true) // what still waits
  expect(told.at(-1)).toBe(LABELS.unapprovedTold) // and that nothing of it is approved
  await ui.unmount()
})

test('a plan sent again takes the open one’s place, and says it dropped it', async ($, on) => {
  const { seen, propose } = await world($, on)
  await propose()
  const again = await propose({ ...PLAN, title: 'notes, said again' })
  expect(again.result).toBe(`Stored as p2.\n${LABELS.replaced.replace('{id}', 'p1')}\n${holds('p2')}\n${LABELS.pickerActs}`)
  expect(seen.closed).toBe(0) // the same pane, holding the new one
})

test('the /frame-loop command says what it does where the host lists it', async ($, on) => {
  const { seen, clock } = await world($, on)
  await clock.settle()
  const command = seen.commands.find((c: any) => c.name === 'frame-loop')
  expect(command?.description).toBe(LABELS.command)
  expect(LABELS.command).toBe('Show where the work stands, switch the check on or off, or choose who reviews')
  expect(command?.argumentHint).toBe('[on|off|settings|again]')
  expect(command?.immediate).toBe(true) // typed while Claude works it runs then, or it could take no waiting OK back
})

// A block a turn's end placed in the transcript, as the terminal is handed its row to draw: the tree, and each of its
// lines as drawn, in order.
const placed = async ($: any, id: string) => {
  const ui = await $.ui.mount({ plugin: 'frame-loop', component: 'Placed', requestId: id, surface: 'terminal', props: { id, plugin: 'frame-loop' } })
  const tree = await ui.drawn()
  await ui.unmount()
  return { tree, lines: (tree?.children ?? []).map(flat) as string[] }
}
// The block as the person reads it, single-spaced, the name once: what a turn's end that held the turn open shows.
const SKETCH = [
  'frame-loop · 1 of 2 tasks passed · 31 s · 9.8k tokens',
  '  ✓ passed    1  Add a --date flag to clock.py that prints the date today',
  '  ✗ failed    2  It comes with a test.',
  '    ✗ failed     The suite passes. · exit 1',
  'Claude goes on with these.',
]
// A check that ended is seen as the band next looks at the live file.
const looks = async (clock: any) => {
  await pause(20)
  await clock.advance(1000)
  await pause(20)
}
test('a report is drawn with a long line going on under its own words', async ($, on) => {
  const { seen, clock } = await world($, on, { behind: async () => SKETCH.join('\n') })
  await $.classic.Stop(STOP as any)
  await looks(clock)
  const hangs = (tree: any) => (tree?.children ?? []).map((row: any) => row.children?.[0]?.props?.width ?? 0)
  const { tree, lines } = await placed($, seen.rows[0] ?? '')
  expect(lines).toEqual(SKETCH)
  expect(hangs(tree)).toEqual([0, 17, 17, 17, 0])
})

// The check of a turn's end runs behind the prompt (W8): the gate is opened by the test, as a check ends.
const gated = () => {
  let open = () => {}
  const opened = new Promise<void>(done => { open = done })
  return { open: () => open(), opened }
}
const STOP = { hook_event_name: 'Stop', session_id: 's1', stop_hook_active: false }

test('a turn ends at once: every hook beneath runs, each told the check is the background one\'s, and the band runs none', async ($, on) => {
  const gate = gated()
  const block = 'frame-loop · 1 of 1 task passed\n  ✓ passed  1  Notes are listed in the order they came.'
  const { seen, clock } = await world($, on, { behind: async () => (await gate.opened, block) })
  await $.classic.Stop(STOP as any) // it returns while the check still runs
  await looks(clock)
  expect(seen.stops.at(-1)?.frame_loop_behind).toBe(true)
  expect(seen.spawned).toEqual([]) // no child of the band's, which a reload of the plugins would end
  expect(seen.rows).toEqual([])
  gate.open()
  await looks(clock)
  expect(seen.logs).toEqual([]) // never a line a call, each a row of the host's with the name before it
  expect((await placed($, seen.rows[0] ?? '')).lines).toEqual(block.split('\n'))
})

for (const [name, tool, sent] of [
  ['a plan', TOOL, QUIET],
  ['an amend', 'mcp__frame-loop__amend', { changes: [{ target: 'abc123', ends_review: true, reason: 'A line check shows it.', command: 'true' }] }],
] as const) {
  test(`${name} sent while the last turn's check runs opens in the picker at once`, async ($, on) => {
    const gate = gated()
    const { seen, clock } = await world($, on, { behind: async () => (await gate.opened, SKETCH.join('\n')) })
    await $.classic.Stop(STOP as any)
    await looks(clock)
    expect((await $.tool.call({ tool, ...sent } as any)).deny).toBeUndefined()
    const { ui, lines } = await pane($)
    expect(lines.join('\n')).toContain(tool === TOOL ? 'add saves the note it is given' : 'End the review of this row')
    await ui.unmount()
    expect(seen.rows).toEqual([]) // the check still runs
    gate.open()
    await looks(clock)
    expect((await placed($, seen.rows[0] ?? '')).lines).toEqual(SKETCH) // and its block is told once it ends
  })
}

test('a turn\'s end block is one row in the transcript: its lines one under another, the name once, a task a line', async ($, on) => {
  // as the person saw it before: every line its own row, «frame-loop:» before it and an empty line after it
  const { seen, clock } = await world($, on, { behind: async () => SKETCH.join('\n') })
  await $.classic.Stop(STOP as any)
  await looks(clock)
  const { tree, lines } = await placed($, seen.rows[0] ?? '')
  expect(tree.type).toBe('Box') // one row of the transcript, one column
  expect(tree.props.flexDirection).toBe('column')
  expect(lines).toEqual(SKETCH) // in order, none blank between them
  expect(tree.children.every((child: any) => !flat(child).includes('\n'))).toBe(true) // none runs on
  expect(lines.filter(said => /^\s*frame-loop\s*[:·]/.test(said))).toEqual([SKETCH[0]]) // the name once, on the head
  expect(lines.slice(1, 3).every(said => /^  [✓✗?·–] /.test(said))).toBe(true) // each task one line, under the head
  expect(lines[3]?.startsWith('    ✗ ')).toBe(true) // the row that did not hold, under its task
  expect(seen.logs).toEqual([])
  await $.classic.Stop(STOP as any) // a second turn's end: a row of its own, the first still drawn
  await looks(clock)
  expect(seen.rows).toHaveLength(2)
  expect(new Set(seen.rows).size).toBe(2) // never an id placed before, whose row stands
  expect((await placed($, seen.rows[1] ?? '')).lines).toEqual(SKETCH)
  expect((await placed($, seen.rows[0] ?? '')).lines).toEqual(SKETCH)
})

test('where no row can stand in a conversation, the block goes in a line a call, never lost', async ($, on) => {
  const { seen, clock } = await world($, on, { bare: true, behind: async () => SKETCH.join('\n') })
  await $.classic.Stop(STOP as any)
  await looks(clock)
  expect(seen.logs).toEqual([(SKETCH[0] ?? '').replace('frame-loop · ', ''), ...SKETCH.slice(1)]) // the host names the first
})

const PROMPT = { hook_event_name: 'UserPromptSubmit', session_id: 's1', prompt: 'And the next thing?' }

test('each event our hooks get names the folder the session works in now, as the host names the one it began in', async ($, on) => {
  let root = ROOT
  const got: Record<string, unknown>[] = []
  const keep = (_: unknown, e: Record<string, unknown>) => {
    got.push(e)
    return {}
  }
  on('classic.SessionStart', keep as any)
  on('classic.PostToolUse', keep as any)
  on('classic.PostToolUseFailure', keep as any)
  on('classic.SessionEnd', keep as any)
  const { seen } = await world($, on, { root: () => root })
  const named = async () => {
    got.length = 0
    const call = { session_id: 's1', tool_name: 'EnterWorktree', tool_use_id: 'c1', tool_input: {} }
    await $.classic.SessionStart({ hook_event_name: 'SessionStart', session_id: 's1', source: 'startup' } as any)
    await $.classic.PostToolUse({ ...call, hook_event_name: 'PostToolUse', tool_response: {} } as any)
    await $.classic.PostToolUseFailure({ ...call, hook_event_name: 'PostToolUseFailure', error: 'No.' } as any)
    await $.classic.UserPromptSubmit(PROMPT as any)
    await $.classic.Stop(STOP as any)
    await pause(30)
    await $.classic.SessionEnd({ hook_event_name: 'SessionEnd', session_id: 's1', reason: 'other' } as any)
    return [...got, seen.prompts.at(-1), seen.stops.at(-1)].map(e => e?.frame_loop_root)
  }
  expect(await named()).toEqual(Array(6).fill(ROOT))
  root = `${ROOT}/.claude/worktrees/side` // moved there midway
  expect(await named()).toEqual(Array(6).fill(root))
})

test('each prompt says when the last main turn ended, however it did, so a call it left is let go', async ($, on) => {
  const { seen, clock } = await world($, on, { now: 1_700_000_000_000 })
  const said = async () => {
    await $.classic.UserPromptSubmit(PROMPT as any)
    return seen.prompts.at(-1)?.frame_loop_ended
  }
  expect(await said()).toBeUndefined() // none has ended here yet
  await clock.advance(5000)
  await $.turn.complete({ ...ended, isAborted: true, reason: 'aborted' }) // stopped, or ended by a refused call
  await clock.advance(3000)
  expect(await said()).toBe(1_700_000_005)
  await $.turn.complete({ ...ended, agentId: 'a1' }) // an agent's own turn, while the main one runs
  expect(await said()).toBe(1_700_000_005) // sent in mid-turn: the turn before it ended then
  await $.turn.complete(ended)
  expect(await said()).toBe(1_700_000_008)
  expect(seen.prompts.at(-1)?.prompt).toBe(PROMPT.prompt)
})

test('a main turn that ended with no answer is told to our hooks at once, so what it left out is let go', async ($, on) => {
  const { seen, clock } = await world($, on, { now: 1_700_000_000_000 })
  const told = async (turn: Record<string, unknown>) => {
    const before = seen.spawned.length
    await clock.advance(1000)
    await $.turn.complete({ ...ended, ...turn } as any)
    await pause(30)
    return seen.spawned.slice(before).map(each => JSON.parse(each.input ?? '{}'))
  }
  expect(await told({ isAborted: true, reason: 'aborted' })).toEqual([
    { hook_event_name: 'TurnStopped', session_id: 's1', cwd: ROOT, frame_loop_root: ROOT, frame_loop_ended: 1_700_000_001,
      frame_loop_running: ['runs', 'waits'] }, // an agent that runs on holds an OK by its own command
  ])
  expect((await told({ isAborted: false, reason: 'error' })).length).toBe(1)
  expect(await told({})).toEqual([]) // one that answered has a turn's end of its own
  expect(await told({ isAborted: true, reason: 'aborted', agentId: 'a1' })).toEqual([]) // an agent's, while the main one runs
})

test('a turn\'s end and each prompt name the agents that run on, a workflow\'s too, and when the turn ended', async ($, on) => {
  const { seen, clock } = await world($, on, { now: 1_700_000_000_000 })
  const both = async () => {
    await $.classic.Stop(STOP as any)
    await pause(30)
    await $.classic.UserPromptSubmit(PROMPT as any)
    return [seen.stops.at(-1), seen.prompts.at(-1)].map(each => each?.frame_loop_running)
  }
  expect(await both()).toEqual([['runs', 'waits'], ['runs', 'waits']])
  await $.turn.start({ text: 'Go.', turnId: 't1', agentId: 'flow' } as any) // a workflow's own, which no list of the host's names
  await $.turn.start({ text: 'Go.', turnId: 't2', agentId: 'stopped' } as any) // one the list says was stopped
  await $.turn.start({ text: 'Go.', turnId: 't3' } as any) // the session's own is no agent
  expect(await both()).toEqual([['runs', 'waits', 'flow'], ['runs', 'waits', 'flow']])
  await $.turn.complete({ ...ended, agentId: 'flow' })
  expect(await both()).toEqual([['runs', 'waits'], ['runs', 'waits']])
  await clock.advance(5000)
  await $.classic.Stop(STOP as any) // its check may end once the next turn runs, whose calls it leaves alone
  await pause(30)
  expect(seen.stops.at(-1)?.frame_loop_ended).toBe(1_700_000_005)
})

test('where the host gives no list of its agents, nothing is said of them', async ($, on) => {
  const { seen } = await world($, on, { agents: () => ({ deny: 'no list here' }) })
  await $.classic.UserPromptSubmit(PROMPT as any)
  expect(seen.prompts.length).toBe(1)
  expect('frame_loop_running' in (seen.prompts[0] ?? {})).toBe(false)
})

// The report of a turn held open, as the check tells the agent and the person alike.
const HELD_WAY = ['frame-loop · none of 1 task passed', '  ✗ failed    1  The list is sorted.', '                 «sort() is never called.»', 'Claude goes on with these.'].join('\n')
test('after a check that failed the band sends nothing, since the host wakes the agent, and draws the report once', async ($, on) => {
  const { seen, clock } = await world($, on, { behind: async () => HELD_WAY })
  const before = seen.submitted.length
  await $.classic.Stop(STOP as any)
  await looks(clock)
  const { tree, lines } = await placed($, seen.rows[0] ?? '')
  expect(lines).toEqual(HELD_WAY.split('\n'))
  expect(tree.children[2].children[0].props.width).toBe(17) // its sentence hangs under the words
  expect(seen.ran.at(-1)?.slice(1)).toEqual(['drawn', 's1', '1']) // told, as the agent goes on once it is drawn
  for (const _ of [1, 2]) await looks(clock)
  expect(seen.rows).toHaveLength(1)
  expect(seen.submitted.slice(before)).toEqual([])
  expect(seen.logs).toEqual([])
})

test('a report that ended while the plugins were reloaded is drawn once as the band is back, and one drawn before never again', async ($, on) => {
  const live = `${FOLDER}/live/s1.json`
  const held = { line: '', tension: {}, reports: [{ said: 'frame-loop · drawn before', at: 1 }, { said: HELD_WAY, at: 2 }] }
  const { seen, clock } = await world($, on)
  seen.drawn = 1 // the mark the band before the reload left
  seen.files[live] = JSON.stringify(held)
  for (const _ of [1, 2]) await looks(clock)
  expect(seen.rows).toHaveLength(1)
  expect((await placed($, seen.rows[0] ?? '')).lines).toEqual(HELD_WAY.split('\n'))
  expect(seen.drawn).toBe(2)
})

test('a check with nothing to tell the person draws nothing, and the band still says that it saw its end', async ($, on) => {
  const { seen, clock } = await world($, on, { behind: async () => '' })
  await $.classic.Stop(STOP as any)
  await looks(clock)
  expect([seen.rows, seen.logs, seen.drawn]).toEqual([[], [], 1])
})

test('a message nobody sent by hand is named so to its hook, once, and one of the person\'s never', async ($, on) => {
  const { seen } = await world($, on)
  const marked = async (text: string, origin?: object) => {
    await $.prompt.submit({ text, wait: false, ...(origin ? { origin } : {}) } as any)
    await $.classic.UserPromptSubmit({ ...PROMPT, prompt: text } as any)
    return seen.prompts.at(-1)?.frame_loop_automatic
  }
  for (const kind of ['task-notification', 'scheduled-trigger', 'peer', 'peer-send-message', 'unclassified']) {
    expect(await marked(`A made-up ${kind}.`, { kind })).toBe(true)
  }
  expect(await marked('Another plugin speaks.', { kind: 'plugin', name: 'other' })).toBe(true)
  for (const kind of ['composer', 'bridge', 'sdk', 'channel', 'slack-ping']) expect(await marked(`Sent by ${kind}.`, { kind })).toBeUndefined()
  expect(await marked('Pressed in a pane.', { kind: 'plugin', name: 'other', asUser: true })).toBeUndefined()
  await $.classic.UserPromptSubmit({ ...PROMPT, prompt: 'A made-up peer.' } as any) // the same words typed by the person
  expect(seen.prompts.at(-1)?.frame_loop_automatic).toBeUndefined()
})

const KEEPS = 'frame-loop · finished, the plan of «Notes stay in order.»'
// A message's hook that leaves the request about a finished plan in the live file, as `line` then answers it.
const leaves = (seen: any, at: number, keeps: string | null = KEEPS) => {
  seen.files[`${FOLDER}/live/s1.json`] = JSON.stringify({ line: '', tension: {}, at, ...(keeps ? { keeps } : {}) })
}
const door = (text: string, isError = false) => () => ({ value: { content: [{ type: 'text', text }], isError } })

test('the request about a finished plan reaches Claude once, and only where the door of Crossings answers', async ($, on) => {
  let answer: () => unknown = () => undefined
  const { seen, clock } = await world($, on, { door: () => answer() })
  const told = async (at: number, answers: () => unknown, wait = 0) => {
    answer = answers
    leaves(seen, at)
    const sent = $.classic.UserPromptSubmit(PROMPT as any)
    await pause(20)
    if (wait) await clock.advance(wait)
    return (await sent)?.additionalContext ?? []
  }
  expect(await told(1, door('The store holds 12 messages.'))).toEqual([KEEPS]) // and nothing of what it holds
  expect(seen.asked.map((e: any) => [e.server, e.tool, e.args])).toEqual([['plugin:crossings:door', 'status', { home: 'ours' }]])
  expect(await told(1, door('The store holds 12 messages.'))).toEqual([]) // the same one, as where the next hook failed
  expect(seen.asked).toHaveLength(1)
  expect(await told(2, door('Crossings is not switched on for this project.', true))).toEqual([])
  expect(await told(2, door('The store holds 12 messages.'))).toEqual([]) // let go, not kept for a later message
  expect(await told(3, () => ({ deny: 'no such server' }))).toEqual([])
  expect(await told(4, () => new Promise(() => undefined), 2000)).toEqual([]) // no answer: the message goes on
  expect(seen.asked).toHaveLength(4)
})

test('a message with nothing to ask of Crossings runs no program for it and never comes to its door', async ($, on) => {
  const { seen, clock } = await world($, on, { door: door('The store holds 12 messages.') })
  leaves(seen, 1, null)
  await looks(clock)
  const ran = seen.ran.length
  expect((await $.classic.UserPromptSubmit(PROMPT as any))?.additionalContext ?? []).toEqual([])
  expect([seen.asked, seen.ran.length - ran]).toEqual([[], 0])
})

test('where Claude has no tool of Crossings the request is let go, and its door is not asked', async ($, on) => {
  const { seen } = await world($, on)
  leaves(seen, 1)
  expect((await $.classic.UserPromptSubmit(PROMPT as any))?.additionalContext ?? []).toEqual([])
  expect(seen.asked).toEqual([])
})

test('/frame-loop off while a check runs behind the prompt stops that check first, then switches as the person', async ($, on) => {
  const gate = gated()
  const { seen, clock } = await world($, on, { behind: async () => (await gate.opened, 'frame-loop · none of 1 task passed') })
  await $.classic.Stop(STOP as any)
  await pause(30)
  const off = $.command.run(typed('off'))
  await pause(30)
  const verbOf = (each: string[]) => each[1]
  expect(seen.ran.map(verbOf)).toContain('stop')
  expect(seen.ran.map(verbOf)).not.toContain('switch') // never while the check's window stands
  gate.open()
  await looks(clock)
  expect((await off).text).toBe('The check is off. Commands still run.')
  const order = seen.ran.map(verbOf)
  expect(order.indexOf('stop')).toBeLessThan(order.indexOf('switch'))
})
test('an alert a prompt told leaves the band once the turn\'s end writes the live file with none', async ($, on) => {
  // as a walk on the real host saw it: the prompt's hook told another hand's write as the band's alert, and the turn's
  // end, run behind the prompt, wrote the live file again with no alert
  const live = `${FOLDER}/live/s1.json`
  const alert = 'frame-loop: approvals and switch · record rewritten after frame-loop\'s last look · as last kept' // as words.WATCH_CHANGED
  const rest = { line: '', tension: { open: 1, fulfilled: 0, rest: 0 }, flags: {}, faults: [], tasks: [], parts: {} }
  const gate = gated()
  const files: { held?: Record<string, string> } = {}
  const { seen, clock } = await world($, on, {
    now: T0 * 1000,
    behind: async () => {
      await gate.opened
      files.held![live] = JSON.stringify({ ...rest, line: 'none of 1 task passed', alert: null, at: T0 + 9 }) // the turn's end's own write
      return ''
    },
  })
  files.held = seen.files
  await $.prompt.submit(said('Go on.'))
  seen.files[live] = JSON.stringify({ ...rest, alert, at: T0 + 1 }) // the prompt's hook told it
  await clock.advance(1000)
  expect((await peek($)).lines).toEqual([alert])
  await $.classic.Stop(STOP as any) // it returns at once; the check runs behind the prompt
  await $.turn.complete(ended)
  await clock.advance(1000)
  gate.open()
  await looks(clock)
  expect((await peek($)).lines).toEqual([]) // the alert gone, and a task open is nothing for the eye
  await clock.advance(1000)
  expect((await peek($)).text).not.toContain(alert)
})

const REFUSED = { exitCode: 1, stdout: JSON.stringify({ written: [], approved: 0, said: 'frame-loop: approve · refused · a Bash call is out', busy: true }), stderr: '' }
const WRITTEN = { exitCode: 0, stdout: JSON.stringify({ written: ['.frame/frame.json'], approved: 2, counted: '2 tasks', said: 'I approved 2 rows.', word: { 'approved.json': 'ticks', switch: null } }), stderr: '' }

test('OK pressed while a command runs is kept: the picker closes, a line says so, and it goes through by itself', async ($, on) => {
  let refusals = 2 // the hand refuses twice, as a call of the session's own is out
  const { seen, propose, clock } = await world($, on, { check: 'off', approve: () => (refusals-- > 0 ? REFUSED : WRITTEN) })
  await propose(QUIET)
  await pressed($, 'key-o')
  const approvals = () => verbs(seen).filter(verb => verb === 'approve').length
  expect(approvals()).toBe(1)
  expect(seen.up).toBe(false)
  expect((await peek($)).lines).toEqual([`${LABELS.name} · ${LABELS.okGiven}`]) // and nothing of the hand's refusal
  await clock.advance(2000)
  expect(approvals()).toBe(2)
  expect((await peek($)).lines).toEqual([`${LABELS.name} · ${LABELS.okGiven}`])
  await clock.advance(2000) // the call has ended, and nobody pressed again
  expect(approvals()).toBe(3)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`)
  await clock.advance(6000)
  expect(approvals()).toBe(3)
})

const CALLED = { session_id: 's1', tool_name: 'Bash', tool_use_id: 'c1', tool_input: { command: 'make' } }
const ENDS = { // a call of Claude's that ended, and one that failed
  PostToolUse: { ...CALLED, hook_event_name: 'PostToolUse', tool_response: {} },
  PostToolUseFailure: { ...CALLED, hook_event_name: 'PostToolUseFailure', error: 'No.' },
}
const heardEnding = (on: any) => { // the hooks beneath the band's own, which take the call out as it ends
  for (const how of Object.keys(ENDS)) on(`classic.${how}`, () => ({}))
}
const callEnds = ($: any, how: keyof typeof ENDS = 'PostToolUse'): Promise<unknown> => $.classic[how](ENDS[how])
const asksFor = (seen: any): number => verbs(seen).filter(verb => verb === 'approve').length

for (const how of ['PostToolUse', 'PostToolUseFailure'] as const) {
  test(`an OK kept goes through as the running call ends, before Claude's next one can start: ${how}`, async ($, on) => {
    heardEnding(on)
    let running = true
    const { seen, propose } = await world($, on, { check: 'off', approve: () => (running ? REFUSED : WRITTEN) })
    await propose(QUIET)
    await pressed($, 'key-o')
    running = false
    await callEnds($, how) // with no moment passed on the clock, and nobody pressing again
    expect(asksFor(seen)).toBe(2)
    await pause(30)
    expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`)
    await callEnds($, how)
    expect(asksFor(seen)).toBe(2) // written once
  })
}

test('with no OK kept, a call that ends asks for none', async ($, on) => {
  heardEnding(on)
  const { seen, propose } = await world($, on, { check: 'off', approve: () => WRITTEN })
  await callEnds($)
  await propose(QUIET)
  await callEnds($)
  expect(asksFor(seen)).toBe(0)
})

test('a call that ends waits for the write of an OK alone, never for the message sent after it', async ($, on) => {
  heardEnding(on)
  let running = true
  // it enters the turn only once the call has ended, so waited for there it never would
  const { seen, propose } = await world($, on, { check: 'off', approve: () => (running ? REFUSED : WRITTEN),
    enters: text => (text.includes('I approved') ? new Promise<void>(() => undefined) : undefined) })
  await propose(QUIET)
  await pressed($, 'key-o')
  running = false
  expect(await Promise.race([callEnds($).then(() => 'ended'), pause(2000).then(() => 'stuck')])).toBe('ended')
  await pause(30)
  expect(seen.submitted.at(-1)).toContain('I approved 2 rows.')
})

test('calls that end at the same moment write a kept OK once, and none waits longer than the write', async ($, on) => {
  heardEnding(on)
  let running = true
  const { seen, propose } = await world($, on, { check: 'off', approve: async () => {
    await pause(50)
    return running ? REFUSED : WRITTEN
  } })
  await propose(QUIET)
  await pressed($, 'key-o')
  await pause(80)
  running = false
  const all = Promise.all([callEnds($), callEnds($, 'PostToolUseFailure'), callEnds($)])
  expect(await Promise.race([all.then(() => 'ended'), pause(2000).then(() => 'stuck')])).toBe('ended')
  expect(asksFor(seen)).toBe(2)
  await pause(30)
  expect((await peek($)).text).toContain(LABELS.approved)
})

// Two calls out at once: the first ends, and its attempt is refused as the second still runs, which ends meanwhile.
const attempts = () => {
  const gates: ((ran: Ran) => void)[] = []
  const settled = async (n: number) => {
    while (gates.length < n) await pause(5)
  }
  return { gates, settled, approve: () => new Promise<Ran>(done => { gates.push(done) }) }
}

// A plan whose OK waits for a call, their message to drop it sent since, and Claude's withdrawal at it asked while that
// OK is being written; another plan waits behind it.
const droppedInAWrite = async ($: any, on: any) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const made = await world($, on, { check: 'off', approve })
  await made.propose(QUIET)
  await made.propose({ ...PLAN, place: 'web' })
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  await $.prompt.submit(said('drop it'))
  const tried = callEnds($)
  await settled(2)
  let answer: any
  const call = dropping($, 'p1', 'drop it').then(got => (answer = got))
  await pause(20)
  expect(answer).toBeUndefined() // the call waits for the write
  return { ...made, gates, settled, end: gates[1]!, tried, call }
}
const APPROVED_TOLD = 'I approved 2 rows.'
const NEXT_PLAN = 'notes → web'
const UNREAD = 'a Bash call is out'

test('a plan withdrawn while its OK is being written is closed once that write was refused, and asked for no more', async ($, on) => {
  const { gates, end, tried, call, seen, clock } = await droppedInAWrite($, on)
  end(REFUSED)
  await tried
  expect(await call).toEqual({ result: `${closedTold('p1')}\n${holds('p2')}` }) // and what the picker holds by now
  await callEnds($)
  await clock.advance(6000)
  expect(gates).toHaveLength(2)
  expect(seen.logs.filter((each: string) => each === answered(closedTold('p1')))).toHaveLength(1)
  const { text } = await look($)
  expect(text).toContain(NEXT_PLAN) // the plan behind it, as it was proposed
  expect(text).not.toContain(UNREAD)
})

test('a plan withdrawn while its OK is being written is told as approved where that write came through', async ($, on) => {
  const { gates, end, tried, call, seen, clock } = await droppedInAWrite($, on)
  end(WRITTEN)
  await tried
  expect(await call).toEqual({ deny: approvedTold('p1') })
  await clock.advance(6000)
  expect(gates).toHaveLength(2)
  expect(seen.submitted.filter((each: string) => each.includes(APPROVED_TOLD))).toHaveLength(1)
  expect(seen.logs).not.toContain(answered(closedTold('p1')))
  expect((await look($)).text).toContain(NEXT_PLAN)
})

test('a withdrawal that comes once the plan was written is told so, and leaves the next plan as it is', async ($, on) => {
  const { propose, seen } = await world($, on, { check: 'off', approve: () => WRITTEN })
  await propose(QUIET)
  await propose({ ...PLAN, place: 'web' })
  await pressed($, 'key-o')
  await $.prompt.submit(said('drop it'))
  expect(await dropping($, 'p1', 'drop it')).toEqual({ deny: approvedTold('p1') })
  expect(seen.logs).not.toContain(answered(closedTold('p2')))
  await $.turn.complete(ended) // the picker their line closed, as any line does, opens again
  expect((await look($)).text).toContain(NEXT_PLAN)
})

test('a message sent while their first OK is being written waits for it, and drops the plan where it was refused', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { propose, clock } = await world($, on, { check: 'off', approve })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  let sent = false
  const message = $.prompt.submit(said('drop it')).then(() => (sent = true))
  await pause(20)
  expect(sent).toBe(false)
  gates[0]!(REFUSED)
  await Promise.all([press, message])
  expect((await dropping($, 'p1', 'drop it')).result).toContain(closedTold('p1'))
  await callEnds($)
  await clock.advance(6000)
  expect(gates).toHaveLength(1)
})

test('a plan withdrawn while its OK is being written stays where they sent a newer message meanwhile', async ($, on) => {
  const { gates, settled, end, tried, call } = await droppedInAWrite($, on)
  const message = $.prompt.submit(said('No, keep it.'))
  await pause(20)
  end(REFUSED)
  await tried
  expect(await call).toEqual({ deny: `frame-loop: withdraw · ${LABELS.withdrawRefused} p1` })
  await message
  void callEnds($)
  await settled(3) // and its OK is asked for again
  gates[2]!(WRITTEN)
})

test('a plan withdrawn while its OK is being written opens none built again of it', async ($, on) => {
  const { end, tried, call, seen } = await droppedInAWrite($, on)
  end({ exitCode: 1, stdout: JSON.stringify({ id: 'p9', path: 'p9.json', faults: [], said: 'built again' }), stderr: '' })
  await tried
  expect((await call).result).toContain(closedTold('p1'))
  await pause(30)
  expect(seen.ran.filter((ran: string[]) => ran[1] === 'approve' && ran[2] === 'p9')).toEqual([])
  expect((await look($)).text).toContain(NEXT_PLAN)
})

test('a withdrawal whose write never tells how it ended says so, and holds the call no longer', async ($, on) => {
  const { call, clock } = await droppedInAWrite($, on)
  await clock.advance(90000)
  expect(await call).toEqual({ deny: `frame-loop: withdraw · ${LABELS.noAnswer.replace('{n}', '90')}` })
})

// An OK that waited for a call is being written again, and the plan is open: what they do now comes while the writer has it.
const inAWrite = async ($: any, on: any) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const made = await world($, on, { check: 'off', approve })
  await made.propose(QUIET)
  await made.propose({ ...PLAN, place: 'web' })
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  await $.command.run(typed(''))
  const tried = callEnds($)
  await settled(2)
  return { ...made, gates, settled, end: gates[1]!, tried }
}
// What went to Claude, each message without what the picker adds to it.
const sentIn = (seen: any): string[] => seen.submitted.map((said: string) => said.split('\n')[0])

for (const [name, end, goes] of [['refused', REFUSED, [LABELS.noTo]], ['written', WRITTEN, [APPROVED_TOLD]]] as const) {
  test(`a no sent while the plan is being written waits for the write, and Claude is told one thing alone where it is ${name}`, async ($, on) => {
    const { gates, end: ends, tried, seen, clock } = await inAWrite($, on)
    await pressed($, 'group-work', 'key-n', 'ok')
    expect(sentIn(seen)).toEqual([])
    expect((await look($)).text).toContain(LABELS.writing)
    ends(end)
    await tried
    await clock.advance(1000) // the host takes no message while the end of that call waits for the write
    expect(sentIn(seen)).toEqual(goes)
    await callEnds($)
    await clock.advance(6000)
    expect(sentIn(seen)).toEqual(goes) // and nothing after it
    expect(gates).toHaveLength(2)
  })
}

// A no to the one task of the open plan, with another plan behind it or none, and an addition to settle as they say it.
const ONE = { ...QUIET, items: QUIET.items.filter((it: any) => it.owner !== 'parts' || it.words === QUIET.items[0]!.words) }
const lived = (left: boolean, at = 9) =>
  ({ [`${FOLDER}/live/s1.json`]: JSON.stringify({ line: 'frame-loop · checked', tension: { open: 1, fulfilled: 1 }, at, ...(left ? { left } : {}) }) })
const allRefused = async ($: any, on: any, given: Given = {}, behind = false) => {
  const made = await world($, on, { check: 'off', files: lived(true), ...given })
  await made.clock.advance(1000) // the live file is read
  await made.propose(ONE)
  if (behind) await made.propose({ ...PLAN, place: 'web' })
  await pressed($, 'group-work', 'key-n', 'ok')
  return made
}

test('beside an addition to settle, a plan they said no to whole leaves with that no, and no look names it any more', async ($, on) => {
  heardEnding(on)
  const { seen } = await allRefused($, on)
  expect(seen.submitted).toHaveLength(1)
  expect(seen.submitted[0]!.split('\n')).toHaveLength(2) // the lead and the row
  const beside = await besideOf($, seen.submitted[0]!)
  expect(beside).toContain(closedTold('p1'))
  for (const not of [LABELS.changeTold, LABELS.pickerNow, LABELS.unapprovedTold]) expect(beside).not.toContain(not)
  expect(seen.logs).toContain(answered(closedTold('p1'))) // and the person reads that it does not come back
  await $.classic.Stop(STOP as any)
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', ''])
  await $.command.run(typed(''))
  expect((await peek($)).text).not.toContain(LABELS.opensAgain)
  expect(seen.ran.filter((ran: string[]) => ran[1] === 'approve')).toEqual([])
})

test('while that no is on its way to Claude, nothing says that the plan opens again', async ($, on) => {
  let enter = () => undefined as void
  const { clock, seen, propose } = await world($, on, { check: 'off', files: lived(true), enters: () => new Promise<void>(done => { enter = done }) })
  await clock.advance(1000)
  await propose(ONE)
  const press = pressed($, 'group-work', 'key-n', 'ok')
  await pause(30)
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.changeSent}`)
  enter()
  await press
  await pause(30)
  expect(seen.logs).toContain(answered(closedTold('p1')))
})

test('the plan behind one that left so opens at once', async ($, on) => {
  const { seen } = await allRefused($, on, {}, true)
  expect((await look($)).text).toContain('add')
  expect(await besideOf($, seen.submitted[0]!)).toContain(`${LABELS.pickerNow} ${LABELS.pickerHolds} p2`)
  await $.classic.Stop(STOP as any)
  expect(seen.lookArgs.at(-1)!.at(-1)).toBe('p2')
})

test('where that no never reaches Claude, the plan opens again with it, and waits as before', async ($, on) => {
  const { seen } = await allRefused($, on, { drop: true })
  expect([seen.submitted, seen.logs.includes(answered(closedTold('p1')))]).toEqual([[], false])
  expect((await look($)).text).toContain(LABELS.okDecline)
  await $.classic.Stop(STOP as any)
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', 'p1'])
})

test('with no addition to settle it opens again, each look names it as turned down, and it leaves once a check found one', async ($, on) => {
  heardEnding(on)
  const { seen, clock } = await allRefused($, on, { files: lived(false) })
  const beside = await besideOf($, seen.submitted[0]!)
  for (const said of [LABELS.changeTold, `${LABELS.pickerHolds} p1`]) expect(beside).toContain(said)
  await $.classic.Stop(STOP as any)
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', 'p1', '--refused', 'p1'])
  await $.turn.complete(ended)
  await clock.advance(1000)
  expect((await look($)).text).toContain(LABELS.okDecline) // the same plan, with their no
  expect(seen.logs).not.toContain(answered(closedTold('p1')))
  Object.assign(seen.files, lived(true, 10))
  await clock.advance(1000)
  expect(seen.logs).toContain(answered(closedTold('p1')))
  await $.classic.Stop(STOP as any)
  expect(seen.lookArgs.at(-1)).toEqual(['--session', 's1', '--waiting', ''])
  expect((await $.prompt.submit(said('What is next?'))).context).toContain(closedTold('p1')) // Claude hears of it with their next message
})

const WORDS = 'Sort them by name.'
// What Claude is told beside a message of theirs that the band sent, as the host raises it for that prompt.
const besideOf = async ($: any, prompt: string): Promise<string> =>
  (((await $.classic.UserPromptSubmit({ hook_event_name: 'UserPromptSubmit', prompt })) as any).additionalContext ?? []).join('\n')

test('words sent under a row while the plan is being written go out as its change once the write was refused', async ($, on) => {
  const { gates, end, tried, seen, clock } = await inAWrite($, on)
  await pressed($, 'group-work', 'c0')
  const { ui } = await pane($)
  await ui.input({ key: INPUT, text: WORDS })
  await ui.unmount()
  await pause(30)
  expect(sentIn(seen)).toEqual([])
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.writing}`) // never that they went, while they wait
  end(REFUSED)
  await tried
  await clock.advance(1000)
  expect(sentIn(seen)).toEqual([WORDS])
  expect((await peek($)).text).toBe(`${LABELS.name} · ${LABELS.changeSent} · ${LABELS.opensAgain}`)
  const beside = await besideOf($, WORDS)
  expect(beside).toContain(`${LABELS.change} p1, ${LABELS.row}`)
  expect(beside).toContain(LABELS.changeTold)
  await callEnds($)
  await clock.advance(6000)
  expect([sentIn(seen), gates.length]).toEqual([[WORDS], 2])
})

test('words sent under a row while the plan is being written follow the approval as an ordinary message', async ($, on) => {
  const { gates, end, tried, seen, clock } = await inAWrite($, on)
  await pressed($, 'group-work', 'c0')
  const { ui } = await pane($)
  await ui.input({ key: INPUT, text: WORDS })
  await ui.unmount()
  await pause(30)
  end(WRITTEN)
  await tried
  await clock.advance(1000)
  expect(sentIn(seen)).toEqual([APPROVED_TOLD, WORDS])
  expect(seen.origins.at(-1)).toMatchObject({ kind: 'plugin', asUser: true })
  const beside = await besideOf($, WORDS)
  expect(beside).not.toContain(LABELS.change)
  expect(beside).toContain(holds('p2')) // the plan behind it, opened by then and left as it is
  expect(gates).toHaveLength(2)
})

for (const [name, ending, change] of [['refused', REFUSED, true], ['written', WRITTEN, false]] as const) {
  test(`words that wait for a write outlast the end of a turn and a line typed after them, and both reach Claude where it is ${name}`, async ($, on) => {
    const { end, tried, seen, clock } = await inAWrite($, on)
    await pressed($, 'group-work', 'c0')
    const { ui } = await pane($)
    await ui.input({ key: INPUT, text: WORDS })
    await ui.unmount()
    const turn = $.turn.complete(ended) // which waits for the write too, to look at the copies
    await pause(30)
    const line = $.prompt.submit(said('And export them.'))
    await pause(30)
    expect((await look($)).lines.join('').trim()).toBe('') // closed on their words still: nothing there takes their place
    end(ending)
    await Promise.all([tried, turn, line])
    await clock.advance(1000)
    const sent = sentIn(seen)
    expect([sent.filter(each => each === WORDS).length, sent.filter(each => each === 'And export them.').length, sent.includes(APPROVED_TOLD)]).toEqual([1, 1, !change])
    if (!change) expect(sent.indexOf(WORDS)).toBeGreaterThan(sent.indexOf(APPROVED_TOLD))
    expect((await besideOf($, WORDS)).includes(`${LABELS.change} p1, ${LABELS.row}`)).toBe(change)
    await $.turn.complete(ended) // the turn that answered them: the plan open again, or the next one
    await pause(30)
    expect((await look($)).text).toContain(LABELS.ok)
  })
}

for (const [name, end, change] of [['refused', REFUSED, true], ['written', WRITTEN, false]] as const) {
  test(`a line typed at the prompt while the plan is being written is ${change ? 'its change' : 'no change of it'} where that write is ${name}`, async ($, on) => {
    const { end: ends, tried, seen, clock } = await inAWrite($, on)
    await pressed($, 'group-work', 'key-n') // the OK taken back, so the plan is theirs to change
    const message = $.prompt.submit(said(WORDS))
    await pause(30)
    expect(seen.submitted).toEqual([])
    ends(end)
    await tried
    await message
    await clock.advance(1000)
    const beside = (seen.contexts[seen.submitted.indexOf(WORDS)] ?? []).join('\n')
    expect(beside.includes(`${LABELS.change} p1`)).toBe(change)
    expect(beside.includes(`${LABELS.pickerHolds} p1`)).toBe(change) // nor is it said to be open still
    expect(seen.submitted.filter((each: string) => each === WORDS)).toHaveLength(1)
  })
}

// A kept OK with the picker open again, and a line open under its first task.
const lineOverOk = async ($: any, on: any, given: Given = {}) => {
  heardEnding(on)
  const now = { running: true }
  const made = await world($, on, { check: 'off', approve: () => (now.running ? REFUSED : WRITTEN), ...given })
  await made.propose(QUIET)
  await pressed($, 'key-o')
  await $.command.run(typed(''))
  return { ...made, now }
}

const lineOpen = async ($: any): Promise<boolean> => {
  const { ui } = await pane($)
  const line = await ui.find({ key: INPUT })
  await ui.unmount()
  return !!line
}
const lineClosed = async ($: any) => { // enter with nothing in it
  const { ui } = await pane($)
  await ui.input({ key: INPUT, text: '' })
  await ui.unmount()
  expect(await lineOpen($)).toBe(false)
}

test('while a line is open under a row a kept OK is not asked for, by the clock or as a call ends, and it goes on once that line closes', async ($, on) => {
  const { seen, clock, now } = await lineOverOk($, on)
  await pressed($, 'group-work', 'c0')
  expect(await lineOpen($)).toBe(true)
  const asked = asksFor(seen)
  now.running = false // it could be written now
  await clock.advance(20000)
  await callEnds($)
  expect([asksFor(seen), seen.submitted.length]).toEqual([asked, 0])
  await lineClosed($)
  await clock.advance(1000)
  await clock.advance(1100)
  expect([asksFor(seen), sentIn(seen)]).toEqual([asked + 1, [APPROVED_TOLD]])
})

test('words sent from that line go to Claude as the change, and the OK is never asked for again', async ($, on) => {
  const { seen, clock, now } = await lineOverOk($, on)
  await pressed($, 'group-work', 'c0')
  const asked = asksFor(seen)
  now.running = false
  await clock.advance(6000)
  const { ui } = await pane($)
  await ui.input({ key: INPUT, text: WORDS })
  await ui.unmount()
  await clock.advance(20000)
  await callEnds($)
  expect([asksFor(seen), sentIn(seen)]).toEqual([asked, [WORDS]])
})

for (const [name, isFilled] of [['stands in the prompt', true], ['is said on screen where the prompt takes none', false]] as const) {
  test(`what they had typed under a row and not sent as the plan was written ${name}`, async ($, on) => {
    const filled: string[] = []
    on('prompt.read', () => ({ value: { text: 'ame.', cursor: 4 } }) as any)
    on('prompt.fill', (_: unknown, e: { text: string }) => { filled.push(e.text); return { isFilled } as any })
    const { seen, end, tried } = await inAWrite($, on)
    await pressed($, 'group-work', 'c0')
    const { ui } = await pane($)
    await ui.input({ key: INPUT, text: 'Sort them by n', kind: 'change' })
    await ui.unmount()
    end(WRITTEN)
    await tried
    await pause(30)
    expect(filled).toEqual(['Sort them by name.']) // the rest came after the pane had closed
    expect(sentIn(seen)).toEqual([APPROVED_TOLD])
    expect(seen.logs.includes('Sort them by n')).toBe(!isFilled)
  })
}

test('a line opened as an attempt is about to write stops it, and once it closes the OK is asked for again', async ($, on) => {
  let hold = false
  const reached: (() => void)[] = []
  const { seen, clock, now } = await lineOverOk($, on, { looks: () => (hold ? new Promise<void>(done => { reached.push(done) }) : undefined) })
  const asked = asksFor(seen)
  now.running = false
  hold = true
  const tried = callEnds($) // the attempt looks at the copies first, before the writer starts
  while (!reached.length) await pause(5)
  await pressed($, 'group-work', 'c0')
  hold = false
  reached[0]!()
  await tried
  await clock.advance(10000)
  expect([asksFor(seen), seen.submitted.length]).toEqual([asked, 0])
  await lineClosed($)
  await clock.advance(1000)
  await clock.advance(1100)
  expect([asksFor(seen), sentIn(seen)]).toEqual([asked + 1, [APPROVED_TOLD]])
})

// An OK whose writer gave no answer in its time, with another plan waiting behind it: nobody knows what became of it until
// `found` says so, which the band asks again and again. `at`, how long ago the OK was given.
const lateAfterOk = async ($: any, on: any, given: Given = {}) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const state = { found: undefined as Ran | undefined, asked: [] as string[] }
  const made = await world($, on, { check: 'off', approve, approved: word => (state.asked.push(word), state.found), ...given })
  await made.propose(QUIET)
  await made.propose({ ...PLAN, place: 'web' })
  const press = pressed($, 'key-o')
  await settled(1)
  await made.clock.advance(60000)
  gates[0]!(LATE)
  await press
  await pause(30)
  return { ...made, gates, state }
}
const NOT_WRITTEN: Ran = { exitCode: 1, stdout: JSON.stringify({ written: [], approved: 0, unwritten: true, said: 'frame-loop: approve · nothing written · timed out' }), stderr: '' }
const UNKNOWN_FOR_LONG = `frame-loop: approve · ${LABELS.noAnswer.replace('{n}', '90')}`

test('an OK whose answer was given up, found approved after all, is told once, and a no sent meanwhile never goes', async ($, on) => {
  const { seen, clock, gates, state } = await lateAfterOk($, on)
  expect((await look($)).text).toContain(LABELS.writing)
  await pressed($, 'group-work', 'key-n', 'ok')
  await clock.advance(4000)
  expect([sentIn(seen), (await look($)).text.includes(LABELS.writing)]).toEqual([[], true])
  state.found = WRITTEN
  await clock.advance(2000)
  expect(sentIn(seen)).toEqual([APPROVED_TOLD])
  const asked = state.asked.length
  await clock.advance(60000)
  expect([sentIn(seen), gates.length, state.asked.length]).toEqual([[APPROVED_TOLD], 1, asked]) // nothing after it, and nothing asked again
  const [approve, ...lookups] = seen.untils
  expect(approve).toEqual(['approve', lookups[0]![1]]) // of that very try, by the time it had
  expect(new Set(lookups.map(([verb, until]: [string, number]) => `${verb} ${until}`)).size).toBe(1)
  const argsOf = (verb: string) => seen.ran.find((argv: string[]) => argv[1] === verb)!.slice(2)
  expect(argsOf('approved')).toEqual(argsOf('approve')) // and by all they answered
})

test('found not written, the no goes then alone, and nothing of it is asked for again', async ($, on) => {
  const { seen, clock, gates, state } = await lateAfterOk($, on)
  await pressed($, 'group-work', 'key-n', 'ok')
  await clock.advance(10000)
  expect(sentIn(seen)).toEqual([]) // never on a guess
  state.found = NOT_WRITTEN
  await clock.advance(4000)
  expect(sentIn(seen)).toEqual([LABELS.noTo])
  await clock.advance(60000)
  expect([sentIn(seen), gates.length]).toEqual([[LABELS.noTo], 1])
})

test('unknown for 30 seconds more, Claude is told that alone; and then the result, once it is known', async ($, on) => {
  const { seen, clock, state } = await lateAfterOk($, on)
  await clock.advance(29000)
  expect(sentIn(seen)).toEqual([])
  await clock.advance(2000)
  expect(seen.submitted).toEqual([[UNKNOWN_FOR_LONG, `${LABELS.pickerNow} ${LABELS.pickerHolds} p1 · ${LABELS.writing} · ${LABELS.pickerWaiting} p2`, LABELS.unknownTold].join('\n')])
  expect((await look($)).text).toContain(LABELS.writing)
  await clock.advance(60000)
  expect(seen.submitted).toHaveLength(1)
  state.found = NOT_WRITTEN
  await clock.advance(2000)
  expect(sentIn(seen)).toEqual([UNKNOWN_FOR_LONG, 'frame-loop: approve · nothing written · timed out'])
  expect(seen.submitted[1]).toContain(LABELS.unapprovedTold)
  expect((await look($)).text).toContain('nothing written · timed out')
})

test('no look touches the word while nobody knows, past the notice too, and a late success keeps it whole and is told once', async ($, on) => {
  let broken = 0 // look-ups that fail on their way: the store, the run cut at its time, one with no answer
  const { seen, stored, clock, state } = await lateAfterOk($, on, { storeFails: () => broken === 3 })
  const word = () => stored.get(`word:${FOLDER}`) as { 'approved.json': string | null }
  const before = word()?.['approved.json'] ?? null
  seen.copies = { ...seen.copies, 'approved.json': 'ticks' } // the OK was saved, only its answer was lost
  const looks = seen.looks.length
  await clock.advance(32000)
  expect(sentIn(seen)).toEqual([UNKNOWN_FOR_LONG])
  await $.prompt.submit(said('How far is it?')) // an ordinary message, whose look would have put the approval back
  await $.turn.complete(ended)
  expect([seen.looks.length, seen.copies['approved.json'], word()?.['approved.json'] ?? null]).toEqual([looks, 'ticks', before])
  expect(seen.contexts.at(-1)).toContain(LABELS.unknownTold)
  for (broken = 1; broken <= 3; broken++) {
    state.found = broken === 1 ? LATE : { exitCode: 2, stdout: '', stderr: 'no' }
    await clock.advance(2000)
    expect([seen.looks.length, sentIn(seen).filter(said => said === APPROVED_TOLD)]).toEqual([looks, []])
  }
  state.found = WRITTEN
  await clock.advance(2000)
  expect([word()['approved.json'], seen.copies['approved.json']]).toEqual(['ticks', 'ticks'])
  expect(seen.looks.slice(looks).map(sent => JSON.parse(sent!)['approved.json'])).toEqual(['ticks']) // by the word as it is now
  await $.prompt.submit(said('And now?'))
  await clock.advance(30000)
  expect(seen.looks.length).toBeGreaterThan(looks + 1) // the looks go on
  expect(seen.copies['approved.json']).toBe('ticks')
  expect(sentIn(seen).filter(said => said === APPROVED_TOLD)).toHaveLength(1)
  expect(seen.contexts.at(-1)?.join('\n')).not.toContain(`${LABELS.pickerHolds} p1`)
  expect((seen.logs as string[]).filter(line => line.includes('Put back'))).toEqual([])
})

test('words sent while nobody knows reach Claude whole, with what is known of the plan beside them', async ($, on) => {
  const { seen, clock, state } = await lateAfterOk($, on)
  await pressed($, 'group-work', 'c0')
  const { ui } = await pane($)
  await ui.input({ key: INPUT, text: WORDS })
  await ui.unmount()
  await clock.advance(20000)
  expect(sentIn(seen)).toEqual([])
  await clock.advance(12000)
  expect(seen.submitted).toEqual([WORDS]) // with the note beside them, and no message of its own
  const beside = await besideOf($, WORDS)
  for (const told of [`${LABELS.change} p1, ${LABELS.row}`, LABELS.writing, LABELS.unknownTold]) expect(beside).toContain(told)
  for (const never of [LABELS.changeTold, LABELS.unapprovedTold]) expect(beside).not.toContain(never)
  await $.prompt.submit(said('Newest first.')) // and a line at the prompt goes at once
  expect(seen.submitted).toEqual([WORDS, 'Newest first.'])
  expect(seen.contexts.at(-1)).toContain(LABELS.unknownTold)
  state.found = WRITTEN
  await clock.advance(4000)
  expect(sentIn(seen)).toEqual([WORDS, 'Newest first.', APPROVED_TOLD])
})

test('an OK the band was reloaded in the middle of is looked up, never asked for a second time', async ($, on) => {
  const at = { folder: FOLDER, root: ROOT, name: 'notes' }
  const plan = { kind: 'piece', place: '', title: 'Notes', items: [], holds: [], found: [], reason: null }
  const args = ['4', '--ticked', '', '--shown', 'shown-4']
  const open = { id: '4', proposal: plan, shown: 'shown-4', check: 'off', settled: [], leaves: [], kept: [], answered: [], cursor: 'ok', group: 'decide',
    changing: '', typed: '', changed: '', details: '', help: false, aside: true, writing: false, again: true, failed: '', given: true, tried: { until: 5000, args } }
  const { seen, clock } = await world($, on, { check: 'off', picked: { open, waiting: [], told: [], ever: true, closing: '', at }, approve: () => WRITTEN, approved: () => WRITTEN })
  await clock.advance(4000)
  expect(seen.ran.filter((each: string[]) => each[1] === 'approve' || each[1] === 'approved')).toEqual([])
  await clock.advance(3000)
  expect(seen.ran.filter((each: string[]) => each[1] === 'approve' || each[1] === 'approved').map((each: string[]) => each.slice(1))).toEqual([['approved', ...args]])
  expect(seen.untils).toEqual([['approved', 5]])
  expect((seen.picker as any).value.open).toBe(null)
  expect(sentIn(seen)).toEqual([APPROVED_TOLD])
})

test('a writer that broke on its way is looked up too, and what it said stands under OK where nothing was written', async ($, on) => {
  heardEnding(on)
  const broke: Ran = { exitCode: 1, stdout: JSON.stringify({ said: 'frame-loop: command · KeyError', broke: true }), stderr: '' }
  let found: Ran | undefined
  const { seen, propose, clock } = await world($, on, { check: 'off', approve: () => broke, approved: () => found })
  await propose(QUIET)
  await pressed($, 'key-o')
  expect((await look($)).text).toContain(LABELS.writing)
  found = NOT_WRITTEN
  await clock.advance(62000)
  expect((await look($)).text).toContain('frame-loop: command · KeyError')
  expect(sentIn(seen)).toEqual([])
})

test('a call that ends while another attempt is under way asks for itself, and is let go by its own write alone', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { propose } = await world($, on, { check: 'off', approve })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  const ended: string[] = []
  const first = callEnds($).then(() => ended.push('first'))
  await settled(2)
  const second = callEnds($).then(() => ended.push('second'))
  await pause(30)
  expect(ended).toEqual([])
  gates[1]!(REFUSED) // as the second call still ran when it was asked
  await settled(3) // which now asks for itself, before Claude's next call can start
  await first
  expect(ended).toEqual(['first']) // the first one's end let the second go no sooner
  gates[2]!(WRITTEN)
  await second
  await pause(30)
  expect(gates).toHaveLength(3)
  expect((await peek($)).text).toContain(LABELS.approved)
})

test('an OK taken back while an attempt is under way is asked for no more, and holds no call', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { propose, clock } = await world($, on, { check: 'off', approve })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  const first = callEnds($)
  await settled(2)
  gates[1]!(REFUSED)
  await first
  await $.command.run(typed(''))
  await pressed($, 'group-work', 'key-n') // a no takes the OK back
  await callEnds($)
  await clock.advance(6000)
  expect(gates).toHaveLength(2)
})

// An attempt looks at their word first: held there, it has not reached the writer.
const heldLook = () => {
  const held: (() => void)[] = []
  const state = { holds: false }
  const reached = async (n: number) => {
    while (held.length < n) await pause(5)
  }
  return { state, held, reached, looks: () => (state.holds ? new Promise<void>(done => { held.push(done) }) : undefined) }
}

test('an OK taken back before the attempt reaches the writer writes nothing, then or later', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { state, held, reached, looks } = heldLook()
  const { propose, clock } = await world($, on, { check: 'off', approve, looks })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  await $.command.run(typed(''))
  state.holds = true
  const again = clock.advance(2000) // the next attempt, which stops at the look
  await reached(1)
  await pressed($, 'group-work', 'key-n')
  state.holds = false
  held[0]!()
  await again
  await clock.advance(6000)
  expect(gates).toHaveLength(1)
  expect((await look($)).text).toContain(LABELS.okDecline)
})

test('an OK given anew after a no is written by its own attempt, never by the one before it', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { state, held, reached, looks } = heldLook()
  const { seen, propose, clock } = await world($, on, { check: 'off', approve, looks })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  await $.command.run(typed(''))
  state.holds = true
  const again = clock.advance(2000)
  await reached(1)
  await pressed($, 'group-work', 'key-n')
  await pressed($, 'key-y')
  const anew = pressed($, 'key-o')
  state.holds = false
  held[0]!()
  await settled(2)
  await pause(30)
  expect(gates).toHaveLength(2) // the one held at the look asked the writer nothing
  gates[1]!(WRITTEN)
  await anew
  await again
  await pause(30)
  expect(asksFor(seen)).toBe(2)
  expect((await peek($)).text).toContain(LABELS.approved)
})

test('a no pressed once the writer has the plan leaves the approval as it was written, and Claude is told that', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { seen, propose } = await world($, on, { check: 'off', approve })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  const first = callEnds($)
  await settled(2)
  await $.command.run(typed(''))
  await pressed($, 'group-work', 'key-n')
  gates[1]!(WRITTEN)
  await first
  await pause(30)
  expect(seen.submitted).toHaveLength(1)
  expect(seen.submitted[0]).toContain('I approved 2 rows.')
  expect((await peek($)).text).toContain(LABELS.approved)
})

test('a no pressed while an attempt is still out takes the OK back, whatever that attempt answers', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  const { propose, clock } = await world($, on, { check: 'off', approve })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  const first = callEnds($)
  await settled(2) // the writer has it, and gives no answer yet
  await $.command.run(typed(''))
  await pressed($, 'group-work', 'key-n')
  expect((await look($)).text).toContain(LABELS.okDecline)
  gates[1]!(REFUSED)
  await first
  await clock.settle()
  expect((await look($)).text).toContain(LABELS.okDecline)
  await callEnds($)
  await clock.advance(6000)
  expect(gates).toHaveLength(2)
})

test('an attempt that breaks or comes late lets go of its own call, and of no other', async ($, on) => {
  heardEnding(on)
  const { gates, settled, approve } = attempts()
  let broken = false
  const { propose, clock } = await world($, on, { check: 'off', approve: () => {
    if (broken) throw new Error('no answer')
    return approve()
  } })
  await propose(QUIET)
  const press = pressed($, 'key-o')
  await settled(1)
  gates[0]!(REFUSED)
  await press
  const first = callEnds($)
  await settled(2)
  await clock.advance(5000) // the first gives no answer in its time, and its call goes on
  await first
  await callEnds($) // the next one finds it under way still, and is not held for it
  gates[1]!(REFUSED)
  await pause(30)
  const third = callEnds($)
  await settled(3)
  let over = false
  void third.then(() => (over = true))
  await pause(30)
  expect(over).toBe(false) // the late answer was the first one's, and let nothing of this one go
  gates[2]!(REFUSED)
  await third
  broken = true
  expect(await Promise.race([callEnds($).then(() => 'ended'), pause(2000).then(() => 'stuck')])).toBe('ended')
})

test('a write that gives no answer holds the end of a call five seconds at most', async ($, on) => {
  heardEnding(on)
  let running = true
  const { propose, clock } = await world($, on, { check: 'off', approve: () => (running ? REFUSED : new Promise<never>(() => undefined)) })
  await propose(QUIET)
  await pressed($, 'key-o')
  running = false
  let over = false
  const end = callEnds($).then(() => (over = true))
  await pause(30)
  expect(over).toBe(false)
  await clock.advance(5000)
  await end
})

test('calls that end while an OK waits leave it one clock, asked every two seconds', async ($, on) => {
  heardEnding(on)
  const { seen, propose, clock } = await world($, on, { check: 'off', approve: () => REFUSED })
  await propose(QUIET)
  await pressed($, 'key-o')
  for (let n = 0; n < 3; n++) await callEnds($)
  expect(asksFor(seen)).toBe(4)
  await clock.advance(2000)
  expect(asksFor(seen)).toBe(5)
  await clock.advance(2000)
  expect(asksFor(seen)).toBe(6)
  expect((await peek($)).lines).toEqual([`${LABELS.name} · ${LABELS.okGiven}`])
})

test('a line typed while an OK is kept is a message, and a no in the picker opened again takes the OK back', async ($, on) => {
  const { seen, propose, clock } = await world($, on, { check: 'off', approve: () => REFUSED })
  await propose(QUIET)
  await pressed($, 'key-o')
  await $.prompt.submit(said('And how far is the test?'))
  expect((await peek($)).lines).toEqual([`${LABELS.name} · ${LABELS.okGiven}`]) // never that a change went to Claude
  await $.command.run(typed(''))
  expect((await look($)).text).toContain(LABELS.okGiven)
  await pressed($, 'group-work', 'key-n')
  const asked = verbs(seen).filter(verb => verb === 'approve').length
  await clock.advance(6000)
  expect(verbs(seen).filter(verb => verb === 'approve')).toHaveLength(asked)
})

// The hand while a call is out: it keeps the OK of a plan as it was shown, and refuses at once one that changed since.
const CHANGED = 'frame-loop: approve · nothing written · proposal p1 changed after shown · shown again'
const heldBy = (seen: () => any, free: () => boolean) => async () => {
  const args = seen().ran.at(-1) as string[]
  const now = await shownNow(seen().files[`${FOLDER}/proposals/p1.json`])
  if (args[args.indexOf('--shown') + 1] !== now) return { exitCode: 1, stdout: JSON.stringify({ written: [], approved: 0, said: CHANGED }), stderr: '' }
  return free() ? WRITTEN : REFUSED
}
const digests = (seen: any): string[] =>
  seen.ran.filter((each: string[]) => each[1] === 'approve').map((each: string[]) => each[each.indexOf('--shown') + 1])

test('a plan another hand changes while an OK waits opens again with why, and takes a new OK alone', async ($, on) => {
  let free = false
  const at = `${FOLDER}/proposals/p1.json`
  const { seen, propose, clock } = await world($, on, { check: 'off', approve: heldBy(() => seen, () => free) } as Given)
  await propose(QUIET)
  const first = await shownNow(seen.files[at]!)
  await pressed($, 'key-o')
  expect(seen.up).toBe(false)
  seen.files[at] = seen.files[at]!.replace('"title":"', '"title":"Other ')
  const other = await shownNow(seen.files[at]!)
  expect(other === first).toBe(false)
  await clock.advance(1000)
  expect(seen.up).toBe(true) // by itself, with no word of theirs
  expect((await look($)).text).toContain('changed after shown')
  expect(digests(seen)).toEqual([first, first])
  free = true
  await pressed($, 'key-o') // begun before they saw it, as a word at the prompt
  await clock.advance(6000)
  expect(digests(seen)).toEqual([first, first]) // never by the OK they gave the other
  await pressed($, 'key-o')
  expect(digests(seen)).toEqual([first, first, other])
  expect((seen.picker as any)?.value?.open ?? null).toBe(null)
})

test('an OK kept as the band was reloaded is asked for again, in the project it was given in', async ($, on) => {
  const at = { folder: FOLDER, root: ROOT, name: 'notes' }
  const plan = { kind: 'piece', place: '', title: 'Notes', items: [], holds: [], found: [], reason: null }
  const open = { id: '4', proposal: plan, shown: 'shown-4', check: 'off', settled: [], leaves: [], kept: [], answered: [], cursor: 'ok', group: 'decide',
    changing: '', typed: '', changed: '', details: '', help: false, aside: true, writing: true, failed: '', given: true }
  const one = { open, waiting: [], told: [], ever: true, closing: '' }
  const { seen, clock } = await world($, on, { check: 'off', picked: { ...one, at }, approve: () => WRITTEN })
  await clock.advance(3000)
  const ran = seen.ran.filter((each: string[]) => each[1] === 'approve')
  expect(ran.map((each: string[]) => each.slice(1, 3))).toEqual([['approve', '4']])
  expect((seen.picker as any).value.open).toBe(null)
})

// What the hooks leave the person to settle: the ask in the machine folder, named by the session's live file.
const LIVE_AT = `${FOLDER}/live/s1.json`, askAt = (id: string) => `${FOLDER}/proposals/${id}.json`
const KEPT_BACK = 'not reviewed · line held back (an AWS key) · keep.py:1', SETTLE = 'Accept this as it stands, without a review?'
const asking = (id: string, ...words: string[]) => JSON.stringify({
  id, kind: 'settle', place: '', title: 'settle', reason: null, holds: [],
  items: words.map(said => ({ words: said, of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', ask: SETTLE, ledger: { step: 1, rests: [], parts: [] } })),
  asks: words.map(() => ({ plan: 'a', step: 'b', state: 'unreviewed', why: null, address: null, told: [KEPT_BACK] })),
})
const naming = (asks: string | null, line = '1 task') => JSON.stringify({ line, tension: { open: 1, fulfilled: 0, rest: 0 }, flags: {}, asks })
const asked = async ($: any, on: any, given: Given = {}) => {
  const made = await world($, on, { ...given, files: { [askAt('4')]: asking('4', 'Notes keep their order.', 'A note is found.') } })
  await $.prompt.submit(said(SAID))
  made.seen.files[LIVE_AT] = naming('4')
  await made.clock.advance(1000)
  return made
}
const pressed = async ($: any, ...keys: string[]) => {
  for (const key of keys) {
    const { ui } = await pane($)
    await ui.press({ key })
    await ui.unmount()
  }
}

test('what Claude cannot clear opens the picker by itself, and OK saves each answer and sends it to Claude at once', async ($, on) => {
  const told = 'I answered in the picker:\n  1  Notes keep their order. · closed\n  2  A note is found. · left open'
  const saved = { exitCode: 0, stdout: JSON.stringify({ written: ['.frame/frame.json'], approved: 1, counted: '', said: told, word: { 'approved.json': null, switch: null } }), stderr: '' }
  const { seen, clock } = await asked($, on, { approve: () => saved })
  expect(seen.opened).toHaveLength(1) // with no word of theirs and no call of the session's
  expect(seen.opened[0]).toMatchObject({ id: 'picker', focus: true, closeOnEscape: true })
  const { lines, text } = await look($)
  expect(leftOf(lines)).toBe(2)
  expect(text).toContain(`     ${KEPT_BACK}`)
  expect(text).toContain(`     ↳ ${SETTLE}`)
  await clock.advance(1000)
  const sent = seen.submitted.length
  await pressed($, 'key-y', 'key-n', 'key-o')
  const wrote = seen.ran.filter(a => a[1] === 'approve')
  expect(wrote).toHaveLength(1)
  expect(wrote[0]?.slice(2, 5)).toEqual(['4', '--ticked', '0']) // the yes alone
  expect(seen.submitted.slice(sent)).toEqual([told]) // as a message of theirs, and once
  expect(seen.rows).toHaveLength(0) // which stands in the talk by itself
  seen.files[LIVE_AT] = naming(null)
  await clock.advance(1000)
  expect(seen.up).toBe(false)
  expect((await peek($)).text).toBe('') // no line that a plan was approved
  expect((await $.prompt.submit(said('and print them'))).context).toBeUndefined() // nothing of it is told again
  await $.tool.call({ tool: TOOL, ...QUIET } as any)
  expect(JSON.parse(seen.files[`${DATA}/drafts/s1.json`] ?? '').asked).toBe(`${SAID}\nand print them`) // their request goes on
})

test('an OK as the picker opens by itself saves nothing, as it was meant for what stood there before', async ($, on) => {
  const { seen, clock } = await world($, on, { files: { [askAt('5')]: asking('5', 'Notes keep their order.') } })
  seen.files[LIVE_AT] = naming('5')
  await clock.advance(1000)
  await pressed($, 'key-y', 'key-o', 'ok')
  expect(verbs(seen)).not.toContain('approve')
  await clock.advance(1000)
  await pressed($, 'key-o')
  expect(verbs(seen)).toContain('approve')
})

test('a line at the prompt while steps are asked about is a message like any other, and the picker stays', async ($, on) => {
  const { seen } = await asked($, on)
  const told = await $.prompt.submit(said('what does keep.py hold?'))
  expect(told.context).toBeUndefined()
  expect(seen.up).toBe(true)
  expect(leftOf((await look($)).lines)).toBe(2)
})

test('words under such a step go to Claude with it, and the picker asks again only once the next check has ended', async ($, on) => {
  const { seen, clock } = await asked($, on, { behind: async () => '' })
  await pressed($, 'c0')
  await clock.settle()
  const { ui } = await pane($)
  await ui.input({ key: INPUT, text: 'read the key from the shell' })
  await clock.settle()
  await ui.unmount()
  expect(seen.submitted.at(-1)).toBe('read the key from the shell') // their words alone, as they see them
  const raised = await $.classic.UserPromptSubmit({ hook_event_name: 'UserPromptSubmit', prompt: 'read the key from the shell' } as any)
  expect(((raised as any).additionalContext ?? []).join('\n')).toContain(KEPT_BACK) // and what the step is, for Claude
  expect(seen.up).toBe(false)
  expect((await peek($)).text).not.toContain(LABELS.opensAgain) // the check may leave nothing to ask
  await $.turn.complete(ended)
  await clock.advance(1000)
  expect(seen.up).toBe(false) // the turn's own check still goes on
  await $.classic.Stop(STOP as any)
  await pause(30)
  await clock.advance(1000)
  expect(seen.up).toBe(true) // it still stands so: asked again
})

test('a plan proposed while steps are asked about comes in front of them, and they are asked again once it is settled', async ($, on) => {
  const { seen, propose, clock } = await asked($, on)
  await pressed($, 'key-y')
  await propose(QUIET)
  expect((await look($)).lines.join('\n')).toContain(LABELS.ok)
  await clock.advance(1000)
  await pressed($, 'key-o')
  expect(seen.ran.filter(a => a[1] === 'approve').map(a => a[2])).toEqual(['p1'])
  await clock.settle()
  const { lines, text } = await look($)
  expect(text).toContain(`     ↳ ${SETTLE}`)
  expect(leftOf(lines)).toBe(1) // the answer they gave stands
})

test('where a later check leaves nothing to ask, the picker closes by itself', async ($, on) => {
  const { seen, clock } = await asked($, on)
  seen.files[LIVE_AT] = naming(null)
  await clock.advance(1000)
  expect(seen.up).toBe(false)
  expect((await peek($)).text).toBe('')
})
