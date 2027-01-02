import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register, RenderChildren } from 'claude-code'

import { cells } from './band/cells'
import { againOf, sentMore, okPressed, okWritten, argvOf, whyOf, keepsAt, parsed, goneOf, countedOf, digestsOf, isAsk, isUnsure, failure, waitFor, droppedOf, letBe, lockedOf, lostOf, markOf, faultLine, folded, isWord, lineOfRan, NOTHING, pathOf, proposedOf, requestOf, restoredOf, retiredOf, saidOf, sameDigests, sentNow, switchOf, shownNow, shownOf, whereOf, windowsNow, wordOf, writtenOf } from './band/frameloop'
import type { Proposed, Ran, Word } from './band/frameloop'
import { AMEND_SCHEMA, LABELS, SCHEMA } from './band/labels'
import { alertOf, answered, askAgain, CLOSING_SECONDS, commandOf, commandText, completions, hung, isEnded, isPlain, isQuiet, lineOf, nowText, restFlags, restTail, waitingRows, type Line } from './band/line'
import { approvedTold, askHeld, changeTold, closedTold, elsewhere, EMPTY, held, inFront, INPUT, isWriting, paneKey, pickerLine, pickerOf, pickerTold, refusedIn, replacedTold, stepOf, withdrawable } from './band/picker'
import type { Effect, Event } from './band/picker'
import { across, listed as listOpen, nowOf, pressed, refusedOf, renewed, savedOf, saves, settingsOf, settingsRows, settingsScreen, UNASKED, verbFor, waited, waitsIn } from './band/settings'
import type { Line as SettingsLine, Press } from './band/settings'
import { closingOf, fit, heightOf, helpLines, helpNext, keyText, MAX_WIDTH, pageTo, paneScreen, screen, shown, stopsOf, turnedDown } from './band/view'
import type { Screen, ScreenLine, Seg } from './band/view'
import { answeredBy, keyOf, oneAtATime, untilWritten, verbOf, without } from './band/waits'
import type { Answer, Laid, Lens, Open, Picker, Place, Seat, Sent } from '../types'

// The shell: host events into the picker's events, its effects carried out, the picker drawn in a pane of its own and
// the line in the band above the prompt. What it decides is in hooks/band/, plain functions; the Python side, run
// through `hooks/hand.sh`, writes and says everything else.
const TOOL = 'mcp__frame-loop__propose'
const WITHDRAW = 'mcp__frame-loop__withdraw'
// matched as a pattern: the host types a tool's name only once it has loaded the tool, so a new one types as any
const AMEND = /^mcp__frame-loop__amend$/
// What an amend may be sent with: its changes, or one of them by itself, each passed on as it came for `amend` to judge.
const AMEND_FIELDS = ['changes', 'target', 'now', 'ends_review', 'command', 'reason', 'check'] as const
const FIELDS = ['title', 'items', 'order', 'reason', 'change'] // the ledger, as the session answers the prompt with it
// The picker's pane: one, by this id, opened with the keyboard asked for, closed by esc as the person's own close.
const PANE = 'picker'
const SETTINGS = 'settings' // the settings pane, by its own id, so a picker open keeps its place beside it
// The one tone of what needs the person: the host's own for its "auto mode on" label. Every state is told by its words
// alone, the tab shown by the heading under it, and beside it only the keys that act are coloured.
const ACCENT = 'autoAccept'
const KEY = 'suggestion' // the keys of a last line: the colour the host itself draws a hotkey in
// Two backgrounds of the person's own theme: what the tab shown stands on, under the host's own digit, and what the row
// under the cursor does, as the host draws their messages. The host draws none for a name it does not know.
const TAB = 'selectionBg'
const ROW = 'userMessageBackground'
// A pane drawn but not given the keyboard this long after it opened is told as waiting for ctrl+x tab.
const UNHELD_MS = 1500

// Kept by the engine for the session, through a reload of this module: the one open proposal with the ids that
// wait behind it, the live file's text as last read, and the person's own last prompt, as the prompt hook saw it.
const picker = atom({ plugin: 'frame-loop', key: 'picker' } as const, EMPTY, { shape: 'picker-6' })
const live = atom({ plugin: 'frame-loop', key: 'live' } as const, '')
const asked = atom({ plugin: 'frame-loop', key: 'asked' } as const, '')
// Whether the plan the request answered has finished, approved or withdrawn: the request stands for the session to
// propose that plan again with a reason, and the person's next line starts the next request afresh.
const fresh = atom({ plugin: 'frame-loop', key: 'fresh' } as const, false)
// The newest messages of theirs in each project, and by each plan they approved how many there were by then: a change of
// an approved plan is sorted on what was approved and on what they sent since that very approval, apart. So another
// plan's approval takes none of it, nor does a close or a withdrawal.
const since = atom({ plugin: 'frame-loop', key: 'since' } as const, {} as Record<string, Sent>, { shape: 'since-1' })
// The requests of the person's the band gave the session a prompt for: the digest `propose` answered each with, and that
// of each kept plan's own words, the newest last. Sent with each ledger, so one is built only where the prompt of its
// request was given. What they add to a request leaves it the same one, until they approve or withdraw its plan.
const laid = atom({ plugin: 'frame-loop', key: 'laid' } as const, { session: '', given: [] } as Laid, { shape: 'laid-2' })
const LAID_KEPT = 20 // the newest requests of a session, as each open plan may come back under its own
// Whether the host's prompt holds text, as their edits leave it: the picker's last line says what enter there sends.
const drafted = atom({ plugin: 'frame-loop', key: 'drafted' } as const, false)
// Where the host seated the picker's pane: the band says what opens it where it waits undrawn or without the keys.
const seat = atom({ plugin: 'frame-loop', key: 'seat' } as const, { id: '', seat: '' } as Seat, { shape: 'seat-1' })
// The band's clock in whole seconds, moved each second only while a run goes on, so the line above the prompt is
// drawn again to move the spinner and the seconds; at rest it stays, and nothing is drawn again.
const beat = atom({ plugin: 'frame-loop', key: 'beat' } as const, 0)
const witnessed = atom({ plugin: 'frame-loop', key: 'witness' } as const, { line: '', told: false }, { shape: 'witness-1' })
// Each block a turn's end drew in the transcript, its lines by the id its row was placed under: kept in the session's
// state, so a reload of the module draws them still.
const blocks = atom({ plugin: 'frame-loop', key: 'blocks' } as const, {} as Record<string, string[]>)
// The person's answers that wait to be written, kept by the host so a reload of the module takes them up again.
const answers = atom({ plugin: 'frame-loop', key: 'answers' } as const, {} as Record<string, Answer>, { shape: 'answers-1' })
// When the last main turn ended, by the band's clock, 0 where none has: a turn the person stopped, or ended by refusing a
// call, raises no turn's end hook, so each prompt says it, and the hooks let go what that turn left where they had not.
const turnEnded = atom({ plugin: 'frame-loop', key: 'turnEnded' } as const, 0)
// The settings pane as the person has it open, their picks kept through a reload of this module.
const settings = atom({ plugin: 'frame-loop', key: 'settings' } as const, UNASKED, { shape: 'settings-8' })
// The blocks this module placed, read by its render at once; and the module's load, so an id is never one placed
// before a reload, whose row stands still.
const placedHere = { rows: new Map<string, string[]>(), size_: 0 }
const LOADED = Date.now().toString(36)
// The person's word, kept in the host's own store for each machine folder, apart from the files a session's shell
// writes: approved.json's text and the switch's as the band's own writes left them, written only at the person's
// press in the picker or their typed command. KEPT is where the band's first witness kept their digests alone.
const WORD = 'word:'
const KEPT = 'kept-digests:'

type $ = EngineInterface

// The machine folder as `where` named it, or why it could not be asked, and the one ask in flight:
// asked once, and again only while unknown or where the session's root moved since, as by the host's /cd. A reload of
// the module asks again. `project` is the project's folder name, the head of the picker's path, and `rootAt` the root
// it was asked from.
let folder = ''
let rootAt = ''
let whyNot = ''
let project = ''
let asking: Promise<string> | null = null
// The pane as this band last opened it: the proposal it holds, '' where none is open; the rows it asked for; when it
// opened; whether it has held the keyboard since and the host has listed it. `room` is the pane's body as last drawn,
// `top` the first line of the window over the list, by the proposal's id; `order` the keys of the elements drawn, in
// their order, and `ring` the one the ring last landed on, to tell a wrap of the ring from a move up; `band` the
// band's width, the pane's before it is drawn.
let paneFor = ''
let paneRows = 0
let paneAt = 0
// When a proposal last took another's place in the pane, and how long OK builds nothing after it: a key meant for the
// one before it never approves one the person has not seen.
let overAt = -Infinity
const SEEN_MS = 1000
const pressesOk = (e: Event, o: Open | null) => e.type === 'approve' || (e.type === 'press' && (e.stop || o?.cursor) === 'ok')
// The close that last stepped in front by itself, with no key of theirs: a yes meant for the plan before it answers
// nothing of it as long.
let front = ''
const saysYes = (e: Event, o: Open | null) => o?.id === front && (e.type === 'yes' || (e.type === 'submit' && !e.text.trim()))
let heldOnce = false
let listed = false
let room = { width: 0, rows: 0 }
let top = { id: '', at: 0, paged: '' } // the window's first line, and the row taller than it whose pages they turn
let order: string[] = []
let ring = ''
let band = 0
let draws = 0

// `still` is asked right before the program starts: LET_GO, with nothing started, where it says no.
const LET_GO: Ran = { exitCode: 1, stdout: '', stderr: '' }
const run = async ($: $, verb: string, args: string[] = [], timeoutMs = 60000, stdin?: string, root?: string, still?: () => Promise<boolean>): Promise<Ran> => {
  const began = await $.clock.now()
  try {
    const env = await $.process.hookEnv()
    const init = { cwd: root || (await $.session.root()), env, timeoutMs, ...(stdin === undefined ? {} : { stdin }) }
    if (still && !(await still())) return LET_GO
    return await $.process.run(argvOf($.plugin.root, verb, args), init)
  } catch (err) {
    return lostOf(err, (await $.clock.now()) - began, timeoutMs)
  }
}
const nameOf = (root: string) => root.replace(/[\\/]+$/, '').split(/[\\/]/).pop() ?? ''
const where = async ($: $): Promise<string> => {
  const root = await $.session.root()
  if (root !== rootAt) asking = null
  rootAt = root
  asking ??= run($, 'where', [], 15000, undefined, root).then(async ran => {
    if (root !== rootAt) return asking ?? folder // moved again meanwhile: the newer ask answers
    folder = whereOf(ran)
    whyNot = folder ? '' : saidOf(ran, 'where') // the refusal's own sentence, in the one shape of a fault
    project = nameOf(root)
    await arrived($)
    return folder
  })
  const found = await asking
  if (!found) asking = null
  return found
}
// The project as last asked: where the session is now.
const placeNow = (): Place => ({ folder, root: rootAt, name: project })
// The session in this project now: its own picker is in hand, and its pane drawn anew, as two projects number their
// proposals alike; what the line above the prompt said of the project before is let go. An ask that failed in the same
// place moves nothing.
const ELSEWHERE = '\u0000' // no proposal's id: the pane shows another project's plan
const arrived = async ($: $) => {
  const at = placeNow(), was = (await read($, picker)).at
  if (was && was.root === at.root && (was.folder === at.folder || !at.folder)) return
  if (was && was.folder !== at.folder) {
    if (paneFor) paneFor = ELSEWHERE
    top = { id: '', at: 0, paged: '' }
    onNext = false
    reask = false
    lastLive = ASK_AGAIN
    await update($, live, () => '')
  }
  await dispatch($, { type: 'arrived', at })
}
// The person switched the check on here, and no prompt has taken it yet: `show` answers off until their next prompt,
// as the watch takes the switch there, so the picker's header says the check is on from that prompt. Dropped by a
// prompt, by `show` answering on, and at once by their off; a reload of the module drops it too. `reask`: a prompt
// dropped it while the picker held a proposal read with the check off, so that proposal is shown again as the main
// turn ends, the switch then taken.
let onNext = false
let reask = false
const taken = async ($: $) => {
  if (onNext) reask = (await read($, picker)).open?.check === 'off'
  onNext = false
}
// The folder as known, asked again only where the session's root moved since: no word of one project is then kept or
// looked with under another's, nor a plan of one shown in another. An ask under way is waited for.
const here = async ($: $): Promise<string> => {
  if (!rootAt) return folder
  return (await $.session.root()) !== rootAt ? where($) : asking ?? folder
}
// A prompt that went in, as a submit answers it: no other hook dropped it.
const entered = (done: unknown) => !(done !== null && typeof done === 'object' && 'drop' in done)
// A proposal as the picker shows it, through `show`: what the Python side read, and the digests it read it by. `at` is
// the project it is of, where the session may have left it.
const show = async ($: $, id: string, at?: Place) => (await shownNowOr($, id, at)).got
// The same, with why where the proposal can be approved no more.
const shownNowOr = async ($: $, id: string, at?: Place) => {
  const ran = await run($, 'show', [id], 15000, undefined, at?.root), got = shownOf(ran, id)
  if (got?.check === 'on') onNext = false
  return { got, gone: goneOf(ran) }
}
const text = async ($: $, path: string): Promise<string | null> => $.fs.read(path).catch(() => null)
const seconds = async ($: $) => Math.floor((await $.clock.now()) / 1000)

// After each write of its own, the band keeps the word it answered. At each look (a session's start, each prompt,
// before each turn's end hook, as each turn completes and right before an approval is written) it sends the word to `look`, which puts back whatever the
// copies or the watch's record say other than it: the sentence of what was put back is its line, told to the
// session once. A band that has kept nothing for a folder takes its word from the copies only where its first
// witness kept their digests as they stand; else it keeps nothing, and the look takes out what it never wrote.
// The band's own writes of the word and its looks go one at a time: a look takes the word only once no write of the
// band's is under way, so it never carries a word older than an approval or a switch just written, and never puts
// that write back as another hand's. Each waits for the one before it, whatever that one met.
let wordTurn: Promise<unknown> = Promise.resolve()
const inTurn = <T,>(fn: () => Promise<T>): Promise<T> => {
  const next = wordTurn.then(fn, fn)
  wordTurn = next.catch(() => undefined)
  return next
}
const keep = async ($: $, ran: Ran, at: string) => {
  const w = wordOf(ran)
  if (w && at) await $.store.set(`${WORD}${at}`, w)
}
// What an approval written leaves with the band: a no to filters that waits is let go, and the word is kept.
const saved = async ($: $, ran: Ran, args: string[], of: Place): Promise<Ran> => {
  if (ran.exitCode === 0 && args.includes('--filters')) {
    answeredBy(keyOf('filters', of))
    await update($, answers, all => without(all, 'filters', of))
  }
  await keep($, ran, of.folder)
  return ran
}
// The word after a switch: its own half alone, so no approval another hand wrote since the last look is taken for theirs.
const keepSwitch = async ($: $, ran: Ran, at: string, root: string) => {
  const w = wordOf(ran)
  if (!w || !at) return
  const held = await wordHeld($, at, root)
  await $.store.set(`${WORD}${at}`, { ...(isWord(held) ? held : NOTHING), switch: w.switch })
}
// The person's own on, off, filters or reviewer answer, written at once or, while a call is out, as soon as it has ended, in the
// project it was typed in. While it waits the host keeps it, and `held` is one a reload of the module found there; asked
// again it says when it was given, so the writer lets it go where the person gave a newer one in another window. A verb
// of two words, as «reviewer security», is an answer of its own, asked by the first with the second before the answer.
const handed = async ($: $, verb: string, to: string, held?: Answer, of?: Place): Promise<Ran> => {
  const at = of?.folder ?? (await here($))
  const mine = held ?? { to, at: await $.clock.now(), root: of?.root ?? rootAt, folder: at }
  let again = !!held
  const write = (stands: () => boolean) => inTurn(async () => {
    if (!stands()) return null
    const [name = verb, ...of] = verb.split(' ')
    const wrote = await run($, name, [...of, ...to.split(' '), ...(again ? ['--given', String(mine.at / 1000)] : [])], 15000, undefined, mine.root)
    again = true
    await keepSwitch($, wrote, mine.folder, mine.root) // an answer to filters gives no word
    await update($, answers, all => ({ ...without(all, verb, mine), ...(waitFor(wrote) ? { [keyOf(verb, mine)]: { ...mine, waits: waitFor(wrote) } } : {}) }))
    return wrote
  })
  const pause = () => $.clock.sleep(WAIT_AGAIN_MS)
  return (await untilWritten(keyOf(verb, mine), write, pause, late => landed($, verb, late, mine))) as Ran // the first try always writes
}
// An answer that waited, carried out since: the transcript says so, with the project's name where the session has left it.
const landed = async ($: $, verb: string, ran: Ran, mine: Answer) => {
  if (verb === 'filters') return
  const home = mine.folder === (await here($))
  if (home && verb === 'switch') await switchedTo($, ran)
  if (verb.startsWith('reviewer')) await settingsAgain($, mine)
  if (home && verb.startsWith('reviewer')) await shownAgain($)
  $.ui.log(answered(home ? saidOf(ran, verb) : inProject(saidOf(ran, verb), mine.root)))
}
const inProject = (said: string, root: string) => `${said} · ${nameOf(root)}`
// An OK that could not be written yet, asked for again in the project it was given in, until it is written, or taken
// back by an answer changed since. One attempt after another, so a call that ends while one is under way asks for
// itself once that one was refused. Each ends by its own write alone, and holds the next OK_HOLDS_MS at most.
const okTried: Record<string, Promise<unknown>> = {}
const okAgain = ($: $, of: Place): Promise<unknown> => {
  const asked = (okTried[of.folder] ?? Promise.resolve()).then(() => new Promise<void>(done => {
    void dispatch($, { type: 'again' }, of, done).catch(() => undefined).then(() => done())
  }))
  return (okTried[of.folder] = Promise.race([asked, $.clock.sleep(OK_HOLDS_MS)]))
}
// Asked by the clock, one a project, set anew by each refusal, and as long as the OK is kept: a line they have open under
// a row holds it back for that time alone.
const okClock: Record<string, number> = {}
const okLater = ($: $, of: Place) => {
  const mine = (okClock[of.folder] = (okClock[of.folder] ?? 0) + 1)
  void $.clock.sleep(WAIT_AGAIN_MS).then(async () => {
    if (okClock[of.folder] !== mine) return
    await okAgain($, of)
    if (okClock[of.folder] === mine && pickerOf(await read($, picker), of).open?.given) okLater($, of)
  }).catch(() => undefined)
}
// And as a call of Claude's ends, before the next one can start: by the clock alone, calls that follow one another
// could hold an OK back for their whole turn. The end of the call waits for the write and for nothing after it, since
// the message an approval sends enters the turn only once that call has ended.
const okNow = async ($: $) => {
  const all = await read($, picker)
  for (const { open: o, at } of [all, ...Object.values(all.away ?? {})]) if (o?.given && at) await okAgain($, at)
}
// What waited as the module was reloaded, taken up again.
const takenUp = async ($: $) => {
  const all = await read($, picker)
  for (const { open: o, at } of [all, ...Object.values(all.away ?? {})]) {
    if (!o || !at || !(o.given || isWriting(o))) continue
    if (o.tried) await unanswered($, { id: o.id, ...o.tried }, at, o) // the reload cut the writer, or its answer
    else {
      await dispatch($, { type: 'waits', id: o.id }, at) // the writer had not begun
      okLater($, at)
    }
  }
  for (const [key, held] of Object.entries(await read($, answers))) {
    const verb = verbOf(key)
    const ran = await handed($, verb, held.to, held)
    if (!waitFor(ran)) await landed($, verb, ran, held)
  }
}
// The check switched by the person's own hand: a switch writes no live file, so the line is asked again and no surface
// keeps the old state, and a picker open is read again, never under the writer.
const switchedTo = async ($: $, ran: Ran) => {
  if (ran.exitCode !== 0) return
  const was = onNext
  onNext = switchOf(ran) === 'on' // as it stands now: a newer answer of theirs may have been written since
  lastLive = ASK_AGAIN
  await tick($)
  await shownAgain($, was !== onNext)
}
// A picker open read again, as after the person's own hand moved what it tells beside the plan, never under the writer.
const shownAgain = async ($: $, drawn = false) => {
  const { open: o, at } = await read($, picker)
  if (o && !o.changed && !isWriting(o)) await refresh($, o, drawn, at)
}
// The settings pane as it is to be drawn: what they picked, and what each reviewer saved and not written yet waits for.
const settingsNow = async ($: $) => waitsIn(await read($, settings), await read($, answers))
// One that waited was written, or refused for good: a settings pane of its project reads who reviews again.
const settingsAgain = async ($: $, { folder: of, root }: { folder: string; root: string }) => {
  const { place } = await read($, settings)
  if (!place || place.folder !== of) return
  const now = settingsOf(await run($, 'reviewer', [], 15000, undefined, root), place)
  const all = await read($, answers)
  if (now) await update($, settings, held => (held.place?.folder === of ? renewed(held, waited(now, all)) : held))
}
// Which version each Claude model is now, asked of Claude Code with nobody waiting for it, as that takes most of a second.
// Where it is another than was kept, what stands open and names a reviewer is read anew.
const versions = async ($: $) => {
  const at = placeNow()
  if (!at.folder || parsed(await run($, 'models', [], 30000, undefined, at.root))?.changed !== true) return
  await settingsAgain($, at)
  if (at.folder === folder) await shownAgain($)
}
// The settings pane opened, or opened again to take the keys back: its title says which project it is for, and it is as
// wide as the picker may be, and as tall as its longest list open where inline.
const settingsPane = async ($: $) => {
  await $.ui.open({ id: SETTINGS, title: `${LABELS.name} · ${LABELS.reviewer} · ${LABELS.here}`, focus: true, closeOnEscape: true, backgroundColor: 'transparent',
    columns: MAX_WIDTH, rows: settingsRows(await settingsNow($), MAX_WIDTH) + 1 }).catch(() => null)
}
// /frame-loop settings: who reviews and who could, asked of the Python side as it stands now, in a pane of its own with
// the keyboard asked for. Answers who reviews now, or why the pane cannot open.
const settingsOpen = async ($: $): Promise<string> => {
  await here($)
  const at = placeNow()
  const ran = await run($, 'reviewer', [], 15000, undefined, at.root)
  const stands = settingsOf(ran, at)
  if (!stands) return saidOf(ran, 'reviewer')
  const s = waited(stands, await read($, answers))
  await update($, settings, () => s)
  await settingsPane($)
  void versions($).catch(() => undefined)
  return nowOf(s)
}
// A press in the settings pane, but for Save: what it makes of the pane, and where a list opens or closes, or another
// page, tab or recipe is shown, the ring to the line the keys go to there, once the pane is drawn anew, as the host
// keeps the ring by its place and what is under it moved.
let settingsDrawn = 0
const settingsRing = async ($: $, key: string) => {
  const after = settingsDrawn
  for (let k = 0; k < RING_TRIES; k++) {
    await $.clock.sleep(k ? 60 : 0)
    if (settingsDrawn <= after && k < RING_TRIES - 1) continue
    const done = await $.ui.focus({ requestId: SETTINGS, key }).catch(() => ({ deny: faultLine('reviewer', LABELS.cannotRun) }))
    if (!done.deny) return
  }
}
const settingsPressed = async ($: $, to: Press, width: number, rows: number) => {
  if ('save' in to) return settingsSaved($)
  const was = await settingsNow($)
  await update($, settings, held => pressed(held, to))
  const s = await settingsNow($)
  const { first } = settingsScreen(s, width, rows)
  if (s.list === was.list && s.page === was.page && s.of === was.of && first === settingsScreen(was, width, rows).first) return
  await settingsAt($, first) // drawn there at once, before the host's ring follows
  void settingsRing($, first).catch(() => undefined)
}
// The row of the settings pane the host's ring is on, kept as it lands there, since only the picker has a cursor of its own.
const settingsAt = async ($: $, ring: string) => void (await update($, settings, held => (held.ring === ring ? held : { ...held, ring })))
// Esc with a list open closes that list alone: the pane is opened again, as esc took the keys from it.
const settingsFolded = async ($: $) => {
  await update($, settings, held => listOpen(held, ''))
  const { row } = await read($, settings)
  afterDraw($, async () => {
    await settingsPane($)
    await settingsRing($, row)
  })
}
// Save, the one press that changes who reviews: by the person's own hand, or once a call has ended, each lens whose
// reviewer they changed an answer of its own, and the transcript says who reviews each now. All are of the project the
// pane was opened in, which is named where the session has left it. One refused for good stands in the pane, their
// picks not written yet kept.
const settingsSaved = async ($: $) => {
  const told: string[] = []
  const s = await read($, settings)
  const away = s.place && s.place.folder !== (await here($)) ? s.place : null
  for (const { of, to } of saves(s)) {
    const ran = await handed($, verbFor(of), to, undefined, s.place)
    const waits = waitFor(ran)
    if (ran.exitCode !== 0 && !waits) return void (await update($, settings, held => refusedOf(held, saidOf(ran, 'reviewer'))))
    await update($, settings, held => savedOf(held, of, to))
    const now = waits || saidOf(ran, 'reviewer')
    told.push(answered(away ? inProject(now, away.root) : now))
  }
  if (!told.length) return
  await $.ui.close({ id: SETTINGS }).catch(() => undefined)
  if (!away) await shownAgain($) // the picker names who gets the code
  for (const said of told) $.ui.log(said)
}
// The word, or what a run that gave none answered: no word is taken from that.
const wordHeld = async ($: $, at = folder, root = rootAt): Promise<Word | Ran> => {
  const held = await $.store.get(`${WORD}${at}`)
  return isWord(held) ? held : firstWord($, at, root)
}
// A word taken afresh, as a band that has kept nothing for a folder takes one.
const firstWord = async ($: $, at = folder, root = rootAt): Promise<Word | Ran> => {
  const read = await run($, 'look', [], LOOK_MS, '', root)
  const was = await $.store.get(`${KEPT}${at}`)
  const now = digestsOf(read)
  if (!now) return read
  const taken = was !== undefined && sameDigests(was, now) ? (wordOf(read, 'copies') ?? NOTHING) : NOTHING
  await $.store.set(`${WORD}${at}`, taken)
  return taken
}
// Each look also names the proposals the picker holds, none of them approved, so the turn's end can tell work done
// while one waits, and the one they turned down whole, which keeps no addition back.
const LOOK_TRIES = 5 // a look the watch's lock refused, asked again so many times
const LOOK_WAIT = 200 // milliseconds apart
const LOOK_MS = 5000 // and how long one may take: their message waits for it, and it answers in well under a second
const look = async ($: $): Promise<string> => inTurn(async () => ((await here($)) && !(folder in unsure) ? lookNow($) : ''))
const lookNow = async ($: $, at = placeNow()): Promise<string> => {
  const session = await $.session.id()
  const now = pickerOf(await read($, picker), at), refused = refusedIn(now)
  const waiting = isPlain(session) ? ['--session', session, '--waiting', held(now).join(','), ...(refused ? ['--refused', refused] : [])] : []
  const once = async (word: Word | Ran) => ('exitCode' in word ? word : run($, 'look', waiting, LOOK_MS, JSON.stringify(word), at.root))
  let ran = await once(await wordHeld($, at.folder, at.root))
  for (let n = 1; lockedOf(ran) && n < LOOK_TRIES; n++) { // a hook's write holds the lock a moment: asked again
    await $.clock.sleep(LOOK_WAIT)
    ran = await once(await wordHeld($, at.folder, at.root))
  }
  if (letBe(ran)) {
    $.ui.log(`look: ${ran.late ? ran.stderr : 'lock held after every try'}`, { to: 'debug' })
    return ''
  }
  const aside = droppedOf(ran)
  if (!aside) return restoredOf(ran)
  // a word kept in a form the Python side no longer reads, as an older release kept it: set aside, a word is taken
  // afresh as a first look takes one and looked with, and its one line says so in the place of what was put back
  await once(await firstWord($, at.folder, at.root))
  return aside
}
const looked = async ($: $) => tellFound($, await look($))
const tellFound = async ($: $, found: string) => {
  if (found) await update($, witnessed, () => ({ line: found, told: false }))
}

// One of our own hooks with an event the host raises none of, as a child of the band's: nothing is answered to it.
const hookTold = async ($: $, e: Record<string, unknown>): Promise<void> => {
  try {
    const env = await $.process.hookEnv()
    const argv = [...(windowsNow() ? ['bash'] : []), pathOf($.plugin.root, 'hooks', 'run.sh')]
    for await (const _ of $.process.spawn({ argv, cwd: await $.session.root(), env, input: JSON.stringify(e) })) void _
  } catch {
    // their next message tells it again
  }
}
// Each report of a check that ended, as `line` gives those not drawn yet: into the transcript, drawn as a notice and never
// sent to the model, and told as drawn, which the check waits for before the host wakes the agent. So it stands above what
// the agent does next, and one that ended while this module was away is drawn as it is back.
const checkEnded = async ($: $, l: Line) => {
  const found = l.reports.filter(r => r.at > drawnAt)
  if (!found.length) return
  drawnAt = found.at(-1)!.at
  for (const r of found) await drawBlock($, r.said)
  await run($, 'drawn', [await $.session.id(), String(drawnAt)], 15000)
  await checkOver($)
}
const checkOver = async ($: $) => {
  checking = false
  end()
  await dispatch($, { type: 'checked' })
}
// The person's block in the transcript as one row the band draws itself (`Placed`): its lines one under another, the
// name once on its head. Where no row can stand, as with no conversation or past the host's cap, a line a call, so it
// is never lost: nothing else shows it again.
const drawBlock = async ($: $, block: string) => {
  const lines = block.split('\n').filter(said => said.trim())
  if (!lines.length) return
  const id = `block-${LOADED}-${++placedHere.size_}`
  placedHere.rows.set(id, lines) // drawn from here at once, whatever moment the session's state is read in
  await update($, blocks, all => ({ ...all, [id]: lines }))
  const placed = await $.ui.place({ id }).catch(() => undefined)
  $.ui.log(`place ${id} ${lines.length} ${placed?.isPlaced ? 'placed' : placed ? placed.reason : 'refused'}`, { to: 'debug' })
  if (!placed || (!placed.isPlaced && placed.requestId === undefined)) lines.forEach((said, n) => $.ui.log(n === 0 ? answered(said) : said))
}
// A block's lines drawn, each long one going on under its own words.
const blockDrawn = ($: $, e: Parameters<$['ui']['resolve']>[0], lines: string[]) => {
  const { Box, Text } = $.ui.resolve(e)
  return (
    <Box flexDirection="column">
      {lines.map((said, n) => {
        const { lead, words } = hung(said)
        if (!lead) return <Text key={String(n)} wrap="wrap">{said}</Text>
        return (
          <Box key={String(n)}>
            <Box flexShrink={0} width={cells(lead)}><Text>{lead}</Text></Box>
            <Text wrap="wrap">{words}</Text>
          </Box>
        )
      })}
    </Box>
  )
}
// One event through the picker and its effects in order; answers what an effect has for the session to be told. Then
// the pane follows the picker: open while it holds a proposal, closed else. `of`, the project whose picker it is for,
// where what was begun there ends now, as the session may have left it meanwhile; else the one in hand.
// How many pages the pane as it was last drawn breaks the list of keys into.
const helpPages = (o: Open | null) => (o?.help && room.rows ? paneScreen(o, room.width, room.rows, project, '', false, true).pages ?? 1 : 1)
let underWay = 0 // how many events are being carried out now, their effects with them
const dispatch = async ($: $, event: Event, of?: Place, wrote?: () => void): Promise<string[]> => {
  underWay++
  try {
    return await dispatched($, event, of, wrote)
  } finally {
    underWay--
  }
}
const dispatched = async ($: $, event: Event, of?: Place, wrote?: () => void): Promise<string[]> => {
  const at = draws, now = await $.clock.now(), { open } = await read($, picker)
  if ((pressesOk(event, open) || saysYes(event, open)) && now - overAt < SEEN_MS) return []
  let effects: Effect[] = []
  let mine = of
  const given = event.type === 'help' ? { ...event, pages: helpPages((await read($, picker)).open) } : event
  let alone = false // opened by itself, as an OK that waited stands no more: that is as unseen as another's place
  await update($, picker, s => {
    if (event.type === 'front' && underWay > 1) return s // what they just did is not carried out yet: asked again at the next tick
    const next = stepOf(s, given, of)
    effects = next.effects
    if (event.type === 'front' && next.state !== s) [front, overAt] = [event.id, now]
    mine = of ?? s.at
    alone = event.type !== 'resume' && !!s.open?.given && s.open.aside && next.state.open?.aside === false
    return next.state
  })
  if (alone) overAt = await $.clock.now()
  const notes: string[] = []
  for (const fx of effects) notes.push(...(await carry($, fx, at, mine ?? placeNow(), wrote)))
  const left = effects.find(fx => fx.kind === 'withdrawn') // told once the next plan is open
  if (left) dropEnds(mine ?? placeNow(), left.id, notes, pickerLine(pickerOf(await read($, picker), mine)))
  await paneNow($).catch(() => undefined)
  return notes
}
// Who reviews each lens offered, to tell whether one changed.
const whoOf = (lenses: Lens[] = []) => lenses.map(l => `${l.name} ${l.who ?? ''} ${l.by ?? ''}`).join('\n')
// Whether the frame moved under a proposal shown: it leaves out other rows now, waits for another plan or row to end, or
// has other Git filters to ask about; or the person chose another reviewer since, for the plan's rows or a lens.
const moved = (got: { leaves: string[]; full: string; blocking: string[]; filters: string[]; lenses: Lens[] }, o: Open) =>
  whoOf(got.lenses) !== whoOf(o.lenses) ||
  got.leaves.join('\n') !== o.leaves.join('\n') || got.full !== (o.full ?? '') || got.blocking.join('\n') !== (o.blocking ?? []).join('\n') || got.filters.join('\n') !== (o.filters ?? []).join('\n')
// The switch is not part of the proposal's digest. Read it with the proposal when the person asks to reopen, or after
// their own switch, so the picker says whether the check is off; `drawn`, shown again all the same, where the header
// changes with `onNext` alone.
const refresh = async ($: $, o: Open, drawn = false, at?: Place) => {
  const { got, gone } = await shownNowOr($, o.id, at)
  if (gone || (got && got.id !== o.id)) return void (await remade($, o.id, got, gone, at))
  if (got && (drawn || got.shown !== o.shown || got.check !== o.check || moved(got, o))) await dispatch($, { type: 'reshown', ...got }, at)
}
// A proposal whose rows moved since it was kept, or a plan an id of which another took: the one built again takes its
// place, `why` under its OK where its rows look the same, and one with nothing left is let go, which the transcript says
// to the person and the picker to the session.
const remade = ($: $, id: string, got: Awaited<ReturnType<typeof show>>, gone: string, mine?: Place, wrote?: () => void, why = '') => {
  if (got) return dispatch($, { type: 'proposed', was: id, ...(why ? { why } : {}), ...got }, mine, wrote)
  $.ui.log(answered(closedTold(id, gone)))
  return dispatch($, { type: 'lost', id, why: gone }, mine, wrote)
}
// A message sent as a write ends. The host refuses one while the hook of a call that ended still waits for that write, so
// `wrote` lets the hook go first, and the message is tried again until the host takes it.
const SEND_WAIT = 60
const SEND_TRIES = 100 // past OK_HOLDS_MS in all, the longest a call's end waits
const submitted = async ($: $, message: ReturnType<typeof sentNow>, wrote?: () => void): Promise<boolean> => {
  wrote?.()
  for (let k = 1; ; k++) {
    try {
      return entered(await $.prompt.submit(message))
    } catch (err) {
      if (!wrote || k === SEND_TRIES) throw err
      await $.clock.sleep(SEND_WAIT)
    }
  }
}
// How the picker stands, for the session to be told now: read and marked as told in one, as a write may end between.
const toldNow = async ($: $, theirs = false): Promise<string[]> => {
  let told: string[] = []
  await update($, picker, s => {
    told = pickerTold(s, theirs)
    return told.length ? stepOf(s, { type: 'told' }).state : s
  })
  return told
}
// A proposal `propose` or `amend` kept, opened in the picker at once: the call's result says where it stands, or why it
// could not be placed.
const placed = async ($: $, verb: string, got: Extract<Proposed, { kind: 'stored' }>, of: Place) => {
  const shownNowIs = await show($, got.id, of)
  if (!shownNowIs) return { deny: faultLine(verb, `${LABELS.cannotRun}: ${pathOf(of.folder, 'proposals', `${got.id}.json`)}`) }
  const notes = await dispatch($, { type: 'proposed', ...shownNowIs }, of)
  await closeInFront($)
  const now = pickerOf(await read($, picker), of)
  if (held(now).includes(got.id)) return { result: [got.said, ...notes, `${LABELS.pickerNow} ${pickerLine(now)}`, LABELS.pickerActs].filter(Boolean).join('\n') }
  return { deny: [got.said, ...notes, faultLine('picker', LABELS.unplaced)].filter(Boolean).join('\n') }
}
// The withdrawals that wait for a write under way, each by its project and plan, told how that write left the plan, and
// `now` what the picker holds by then: a call reads its state as it stood when the call came.
type Dropping = { of: string; end: (told: string[], now?: string) => void }
const WAITS_FOR_WRITE = 'dropping' // what a withdrawal comes to at first, where the writer has the plan
const DROP_MS = 90000 // how long it waits at most: more than the writer may take, as a reload may let that write go
const droppings = new Set<Dropping>()
const builtHere = new Set<string>() // each plan an OK wrote since this module was loaded: none is withdrawn any more
const dropOf = (at: Place, id: string) => `${at.folder} ${id}`
// The OK being written in each project, which ends once what became of it stands: `builtHere` and the request after it.
const okEnds: Record<string, Promise<void>> = {}
// The plan whose OK is out there, until it is known what became of it; and what they sent meanwhile, which begins the
// request after it where it was written.
const okOut: Record<string, string> = {}
const meanwhile: Record<string, string[]> = {}
// By when an OK is written or never is, as proposal.OK_SECONDS; how much longer the session waits to be told that nobody
// knows; and the try nobody knows the end of, by its time. As long as nobody does, no look is made in its project, however
// long it takes: what it may have written is not in their word yet, and would be put back as another hand's.
const OK_MS = 60000
const UNSURE_MS = 30000
const unsure: Record<string, number> = {}
type Try = { id: string; args: string[]; until: number }
const untilOf = ({ until }: Try) => ['--until', String(until / 1000)]
// An OK whose try gave no answer: what was saved of it is looked up once its time is over, again and again until it is
// known, and then all goes on as at any answer of the writer. `why`, what the writer said as it broke.
const unanswered = async ($: $, tried: Try, of: Place, held: Open, why = '') => {
  okOut[of.folder] = tried.id
  unsure[of.folder] = tried.until
  await dispatch($, { type: 'late', id: tried.id, until: tried.until }, of)
  const left = tried.until - (await $.clock.now()), said = faultLine('approve', LABELS.noAnswer.replace('{n}', String((OK_MS + UNSURE_MS) / 1000)))
  void $.clock.sleep(Math.max(0, left + UNSURE_MS)).then(() => dispatch($, { type: 'unsettled', id: tried.id, until: tried.until, said }, of)).catch(() => undefined)
  void lookedUp($, tried, of, held, why, Math.max(0, left)).catch(() => undefined)
}
const lookedUp = async ($: $, tried: Try, of: Place, held: Open, why: string, first: number) => {
  for (let wait = first; ; wait = WAIT_AGAIN_MS) {
    await $.clock.sleep(wait)
    const ran = await inTurn(async () => {
      const word = await $.store.get(`${WORD}${of.folder}`)
      const found = await run($, 'approved', [...tried.args, ...untilOf(tried)], 15000, isWord(word) ? JSON.stringify(word) : '', of.root)
      if (found.exitCode !== 0 && parsed(found)?.unwritten !== true) return null
      await saved($, found, tried.args, of)
      delete unsure[of.folder] // only now is their word whole again, so looks go on
      if (found.exitCode === 0) await lookNow($, of).then(put => tellFound($, put)).catch(() => undefined) // another window may have put the copies back
      return found
    }).catch(() => null) // one that could not be made is made again
    if (ran) return became($, tried, ran.exitCode !== 0 && why ? { ...ran, stdout: '', stderr: why } : ran, held, of, () => undefined, () => undefined)
  }
}
// Words they had not sent, put in the host's prompt: the keys go there as the pane closes, so what they typed on comes after.
const atPrompt = async ($: $, words: string): Promise<boolean> => {
  const { text } = await $.prompt.read()
  return (await $.prompt.fill({ text: words + text })).isFilled
}
const dropEnds = (at: Place, id: string, told: string[], now?: string) => {
  for (const one of droppings) if (one.of === dropOf(at, id)) one.end(told, now)
}
const carry = async ($: $, fx: Effect, drawnAt: number, mine: Place, wrote?: () => void): Promise<string[]> => {
  if (fx.kind === 'replaced') return [replacedTold(fx.id)]
  if (fx.kind === 'dropping') return [WAITS_FOR_WRITE]
  if (fx.kind === 'undropped') dropEnds(mine, fx.id, [])
  if (fx.kind === 'focus' && paneFor) void ringTo($, fx.key, drawnAt).catch(() => undefined)
  if (fx.kind === 'regain') afterDraw($, () => regain($))
  if (fx.kind === 'submit') { // the band's own submit passes no hook of its own, and takes no context: its text
    const text = [fx.text, ...(await toldNow($))].filter(Boolean).join('\n') // carries the picker as it then stands
    if (await submitted($, sentNow(text), wrote)) await taken($) // its hook takes the switch
  }
  if (fx.kind === 'withdrawn') {
    $.ui.log(answered(closedTold(fx.id)))
    await update($, fresh, () => true) // the plan finished, and their next line starts afresh
    await update($, laid, held => ({ ...held, given: [] })) // a request of its own, to be sorted by the prompt anew
    return [closedTold(fx.id)]
  }
  if (fx.kind === 'decline') {
    if (fx.unfiltered) await handed($, 'filters', 'off', undefined, mine)
    await sendDeclined($, fx.text, mine, wrote)
  }
  if (fx.kind === 'words') await sendWords($, fx, mine, wrote)
  if (fx.kind === 'unsent' && !(await atPrompt($, fx.text).catch(() => false))) $.ui.log(fx.text) // on screen at least
  if (fx.kind === 'follow') { // the plan it was a change to is approved: the request after it begins with their words
    await requested($, fx.text)
    pendingChange = { text: fx.text, told: await toldNow($) }
    if (await submitted($, sentNow(fx.text, true), wrote).catch(() => false)) await taken($)
    else pendingChange = null
  }
  if (fx.kind === 'approve') {
    if (!fx.again) await update($, since, all => ({ ...all, [mine.folder]: okPressed(all[mine.folder], fx.id) }))
    let ended = () => {}
    okEnds[mine.folder] = new Promise<void>(end => { ended = end })
    let held = null as Open | null // the plan as the writer is given it, in its own project: what they press after is no part of it
    const tried: Try = { id: fx.id, args: fx.args, until: 0 }
    const still = async () => { // asked and marked in one, so nothing they press comes between
      await update($, picker, s => {
        const next = stepOf(s, { type: 'begun', ...tried, ...(fx.again ? { again: true } : {}) }, mine).state, o = pickerOf(next, mine).open
        held = o?.id === fx.id && o.tried?.until === tried.until ? o : null
        return next
      })
      return held !== null
    }
    const ran = await inTurn(async () => {
      if (mine.folder in unsure) return LET_GO // an earlier OK of this plan, whose end nobody knows yet
      if (mine.folder) await tellFound($, await lookNow($, mine)) // first, so nothing another hand wrote since the last look goes into the word with it
      okOut[mine.folder] = fx.id
      tried.until = (await $.clock.now()) + OK_MS
      const wrote = await run($, 'approve', [...fx.args, ...untilOf(tried)], OK_MS, undefined, mine.root, still)
      if (held && isUnsure(wrote)) unsure[mine.folder] = tried.until // before the next in turn looks
      return saved($, wrote, fx.args, mine)
    })
    if (ran === LET_GO) { // taken back before the writer started
      ended()
      if (!(mine.folder in unsure)) delete okOut[mine.folder]
      return dispatch($, { type: 'unsent', id: fx.id }, mine, wrote)
    }
    if (held && isUnsure(ran)) {
      ended()
      wrote?.() // nothing waits for it longer
      await unanswered($, tried, mine, held, ran.late ? '' : failure(ran))
      return []
    }
    return became($, tried, ran, held, mine, ended, wrote)
  }
  if (fx.kind === 'load') {
    const { got, gone } = await readBack($, fx.id, mine)
    if (gone || (got && got.id !== fx.id)) return remade($, fx.id, got, gone, mine) // what was approved before it took rows of it
    const ask = pickerOf(await read($, picker), mine).waiting.some(w => w.id === fx.id && isAsk(w)) // asked for again by the next line
    if (!got && !ask) $.ui.log(answered(closedTold(fx.id)))
    if (!got && ask) lastLive = ASK_AGAIN
    return dispatch($, got ? { type: 'proposed', ...got } : { type: 'lost', id: fx.id }, mine)
  }
  return []
}
// A proposal that waits, read to be shown: again where a read fails, as one cut at its time does, before it counts as gone.
const readBack = async ($: $, id: string, mine?: Place) => {
  let found = await shownNowOr($, id, mine)
  for (let k = 1; k < LOOK_TRIES && !found.got && !found.gone; k++) {
    await $.clock.sleep(LOOK_WAIT)
    found = await shownNowOr($, id, mine)
  }
  return found
}
// The close that can make room for the plan the picker holds back, set in front of it (`inFront`), and never while the
// host's prompt holds text, as they may be writing about that plan. One built again of the rows still open waits in its
// place, for the next tick to ask of it anew.
const stepping = oneAtATime()
const closeInFront = async ($: $) => stepping(async () => {
  const s = await read($, picker), id = inFront(s)
  if (!id || (await read($, drafted))) return
  const { got, gone } = await readBack($, id, s.at)
  if (gone || (got && got.id !== id)) return void (await remade($, id, got, gone, s.at))
  if (!got) $.ui.log(answered(closedTold(id)))
  if (!got) return void (await dispatch($, { type: 'lost', id }, s.at))
  if (!(await read($, drafted))) await dispatch($, { type: 'front', ...got }, s.at)
})
// What the writer answered to an OK, or what was found saved of one that gave no answer, carried out: `held` the plan as
// the writer had it, `ended` what lets go of the next message, and `wrote` of the end of a call.
const became = async ($: $, fx: Try, ran: Ran, held: Open | null, mine: Place, ended: () => void, wrote?: () => void): Promise<string[]> => {
  const sentSince = meanwhile[mine.folder] ?? []
  delete meanwhile[mine.folder]
  delete okOut[mine.folder]
  if (ran.exitCode !== 0) ended()
  if (ran.exitCode === 0 && held && !isAsk(held.proposal)) builtHere.add(dropOf(mine, fx.id))
  if (ran.exitCode === 0) wrote?.() // one refused ends with its dispatch, so the next finds it settled
  const again = againOf(ran), anew = again ? await show($, again, mine) : null // its plan moved: shown as built on it now
  const gone = goneOf(ran) // or nothing of what it names is left
  if (anew || gone) {
    const told = await dispatch($, { type: 'unwritten', id: fx.id, text: '', moved: true }, mine)
    if (told.includes(closedTold(fx.id))) return told // withdrawn meanwhile, and so is the one built again of it
    return remade($, fx.id, anew, gone, mine, wrote, whyOf(ran))
  }
  const done = writtenOf(fx.id, ran)
  const now = done.type === 'unwritten' && held ? await show($, fx.id, mine) : null
  if (done.type === 'unwritten' && held && now && (now.full || now.shown !== held.shown || moved(now, held))) { // refused over what moved since: shown as it is now
    await dispatch($, { ...done, ...(now.full ? { text: '' } : {}), moved: true }, mine) // one plan too many, which stands under OK
    if (now.id !== fx.id) return remade($, fx.id, now, '', mine, wrote, now.full ? '' : done.text) // with free ids by now
    return dispatch($, { type: 'reshown', ...now }, mine, wrote)
  }
  if (done.type === 'waits') okLater($, mine)
  if (done.type === 'written' && held && isAsk(held.proposal)) { // their answers on the steps asked about: no plan finished
    answersKept++
    lastLive = ASK_AGAIN
    ended()
    return dispatch($, { ...done, closing: '', sent: held }, mine, wrote)
  }
  if (done.type === 'written') { // the plan finished: their next line starts afresh, and the request it was laid out
    await update($, fresh, () => true) // under stands till then, none where no message of theirs asked for it
    const under = held?.proposal.asked ?? requestOf(await read($, asked))
    const plan = held?.proposal.kind === 'piece' && !held.proposal.amend ? held.proposal.plan ?? held.shown : ''
    if (plan) await update($, since, all => ({ ...all, [mine.folder]: okWritten(all[mine.folder], fx.id, plan) }))
    await update($, asked, () => under)
    for (const each of sentSince) await requested($, each)
  }
  ended()
  const retired = retiredOf(ran) // the finished plans this approval retired, said at the line's end
  const closing = held ? `${closingOf(held, mine.name, countedOf(ran))}${retired ? ` · ${retired}` : ''}` : ''
  if (done.type === 'written' && closing) { // drawn its time, then gone: the transcript keeps the approval
    void $.clock.sleep(CLOSING_SECONDS * 1000).then(() => dispatch($, { type: 'faded', closing }, mine)).catch(() => undefined)
  }
  return dispatch($, done.type === 'written' && held ? { ...done, closing, sent: held } : done, mine, wrote)
}

// The pane's ring onto the cursor's stop, where the pane holds the keys: after the hook that moved the cursor has
// answered, as a move asked from inside the host's own move of the ring, to an element its next drawing brings, does
// not land; asked again a few times while the cursor stays there. A focus effect waits for a pane drawing made after
// its event: the host keeps its place by position, so a changed list or a closed line moves it unless the ask follows
// that drawing.
const RING_TRIES = 4
const ringTo = async ($: $, key = '', after = 0) => {
  let to = ''
  for (let k = 0; k < RING_TRIES && paneFor; k++) {
    if (draws <= after || k) await $.clock.sleep(k === 0 || (k === 1 && !key) ? 0 : 60)
    if (draws <= after) continue
    const o = (await read($, picker)).open
    to ||= key || o?.cursor || ''
    if (!o || o.aside || o.changed || !to || (!key && o.cursor !== to) || (key && (!o.changing || o.changing !== o.cursor))) return
    if (!key && order.includes(INPUT)) continue // wait for the drawing in which the line is gone
    const pane = (await $.ui.panes().catch(() => [])).find(p => p.id === PANE)
    if (!pane) return
    const r = await $.ui.focus({ requestId: PANE, key: to }).catch(() => ({ deny: faultLine('picker', LABELS.cannotRun) }))
    if (!r.deny) return
  }
}
// An effect that opens the pane again waits one turn, after the close that took its keys has been drawn.
const afterDraw = ($: $, effect: () => Promise<void>) => {
  const run = () => void effect().catch(() => undefined)
  try {
    $.clock.after(0, run)
  } catch {
    run()
  }
}
// The pane's rows while seated inline: all the height its content needs, as it would be drawn at the pane's width,
// or the band's before the pane was drawn.
const rowsWanted = async ($: $, o: Open) =>
  heightOf(screen(o, room.width || band || MAX_WIDTH, project, '', await read($, drafted), true, true, onNext)) + 1
// The pane opened, or opened again for a new proposal or for more rows: with the keyboard asked for, esc its close,
// a transparent background, as wide as the picker may be where docked, and as tall as its content where inline. Where
// the host leaves it undrawn, the band says what opens it.
const paneOpen = async ($: $, o: Open) => {
  const rows = await rowsWanted($, o)
  if (!paneFor) {
    heldOnce = false
    listed = false
    paneAt = await $.clock.now()
  }
  if (paneFor !== o.id && (paneFor || isAsk(o.proposal))) overAt = await $.clock.now() // one that opens by itself is as unseen
  paneFor = o.id
  paneRows = rows
  const r = await $.ui.open({ id: PANE, title: `${LABELS.name} · ${LABELS.pick}`, focus: true, closeOnEscape: true,
    backgroundColor: 'transparent', columns: MAX_WIDTH, rows }).catch(() => null)
  // drawn again for more rows, a pane never given the keys is still without them, and one that lost them still away
  const had = await read($, seat)
  const kept = had.id === o.id && (had.seat === 'unheld' || had.seat === 'away')
  await seated($, o.id, !r || !r.isPlaced ? 'undrawn' : kept ? had.seat : 'shown')
}
const seated = async ($: $, id: string, now: Seat['seat']) => {
  const had = await read($, seat)
  if (had.id !== id || had.seat !== now) await update($, seat, () => ({ id, seat: now }))
}
// The pane follows the picker: open on the proposal it holds, unless closed by esc or while the session answers their
// change, and closed where none is open; and, from the band's clock, `grow`, opened again where its content wants more
// rows than it asked for, never from inside a move of the host's that the open would wait on.
const paneNow = async ($: $, grow = false) => {
  const o = (await read($, picker)).open
  const want = o && !o.aside && !o.changed ? o : null
  if (!want) {
    if (!paneFor) return
    paneFor = ''
    paneRows = 0
    await seated($, '', '')
    await $.ui.close({ id: PANE }).catch(() => undefined)
    return
  }
  if (paneFor !== want.id || (grow && (await rowsWanted($, want)) > paneRows)) await paneOpen($, want)
}
// Esc in the line: the host gives the keys back to the prompt as it closes the pane, which the band keeps open;
// opened again, the pane takes them back, its ring on the stop the line was under.
const regain = async ($: $) => {
  await $.ui.panes().catch(() => [])
  const o = (await read($, picker)).open
  if (o && !o.aside && !o.changed) await paneOpen($, o)
}
// Their change, as they typed it in the line under a row: the picker closes while the session answers, and the session is told it as their change with the picker as it stands. Enter on nothing, or spaces alone,
// confirms a row under review or closes the line, and sends nothing. A line that never entered, as one another hook
// dropped, opens the picker again at once.
// Their words go as their own, read bare, and they see nothing else of it. What the change is to, and the picker as
// it stands, reach the session as the classic prompt event's added context, which the engine raises for that prompt:
// a plugin's own prompt.submit hook does not see its own submit.
let pendingChange: { text: string; told: string[] } | null = null
const sendWords = async ($: $, { text, told, asks }: Extract<Effect, { kind: 'words' }>, of: Place, wrote?: () => void) => {
  if (asks) await requested($, text) // a message of theirs like any other, which a plan may answer
  await sent($, text, of, asks ? null : pickerOf(await read($, picker), of).open)
  await dispatch($, { type: 'spoke', mark: await markOf(text) }, of) // and the pane follows the picker, closed by them
  if (of.folder in okOut) (meanwhile[of.folder] ??= []).push(text)
  pendingChange = { text, told: [...told, ...(await toldNow($))] } // taken by the classic prompt event of this text, once
  if (await submitted($, sentNow(text, true), wrote).catch(() => false)) return taken($)
  pendingChange = null // it never entered: nothing to tell
  await dispatch($, { type: 'reopen' }, of)
  await dispatch($, { type: 'spoke', mark: '' }, of)
}
// The request gathers each line of theirs since the last plan finished, approved or withdrawn, oldest first and word for
// word, so a remark after it never takes its place; a plan open in the picker takes their lines as changes, and the first
// line after a plan finished starts the next request afresh.
const requested = async ($: $, text: string) => {
  const anew = await read($, fresh)
  await update($, asked, before => (anew || !before ? folded(text) : `${before}\n${folded(text)}`))
  if (anew) await update($, fresh, () => false)
}
// And each message of theirs is kept with the plan it is a change to, where it is one.
const sent = async ($: $, text: string, of: Place, to: Open | null) =>
  void (await update($, since, all => ({ ...all, [of.folder]: sentMore(all[of.folder], text, to?.proposal.plan ?? '') })))
// OK with rows marked no: their noes go as their own change to the whole proposal, read bare, as a typed change goes,
// and the picker closes while the session answers it; one that never entered opens the picker again at once. Where they
// leave nothing new in it while an addition is to settle, it is let go with them, as it would keep that one back.
const sendDeclined = async ($: $, text: string, of: Place, wrote?: () => void) => {
  const o = pickerOf(await read($, picker), of).open
  if (!o || o.changed) return
  const over = lineOf(await read($, live)).left && turnedDown(o)
  const told = over ? [closedTold(o.id)] : changeTold(o, true)
  await sent($, text, of, o)
  await dispatch($, { type: 'changed', text, noes: true, ...(over ? { over } : {}) }, of)
  pendingChange = { text, told: [...told, ...(await toldNow($))] } // taken by the classic prompt event of this text, once
  if (await submitted($, sentNow(text, true), wrote).catch(() => false)) {
    if (over) $.ui.log(answered(closedTold(o.id)))
    await dispatch($, { type: 'over', id: o.id }, of)
    return taken($)
  }
  pendingChange = null
  await dispatch($, { type: 'reopen' }, of)
}
// Page down and page up: the cursor a page of the list away, and the window with it, so it stays where it was.
const paged = async ($: $, by: 1 | -1) => {
  const s = await read($, picker)
  const o = s.open
  if (!o || !room.rows) return
  const sc = paneScreen(o, room.width, room.rows, project, unapprovedOf(s, await read($, live)), await read($, drafted), true, onNext)
  const from = top.id === o.id ? top.at : 0
  const to = pageTo(sc, room.rows, by, from)
  if (!to.stop || (to.stop === o.cursor && !to.lines)) return
  top = { id: o.id, at: Math.max(0, from + to.lines), paged: to.stop === o.cursor ? to.stop : '' }
  await dispatch($, { type: 'go', stop: to.stop })
}
// Files changed while one of this picker's proposals waited, with nothing of it approved: the hooks' sentence for it.
const unapprovedOf = (s: Picker, text: string) => {
  const l = lineOf(text)
  const waited = held(s)
  return l.unapproved && l.unapproved.proposals.some(id => waited.includes(id)) ? l.unapproved.said : ''
}

// Each second: the live file of this session, drawn only as `line` finds the hooks wrote it, the watch recording that
// write as the file stands, and the band's clock while a run goes on; where the host seated the pane, and the pane
// following the picker; and the open proposal as it stands: where it is not what the picker showed, it is shown again,
// as it now stands. A run drawn as ended with no cause known has `line` asked again, since a hook the host stopped
// writes nothing more.
let lastLive = '', askedAt = 0
// The check of a turn's end, which the host runs behind the prompt as a background hook of ours: whether one is under way
// that this module saw begin, what settles as it ends, and the newest report drawn, by when it was told.
let checking = false
let end = () => {}
let ended: Promise<void> = Promise.resolve()
let drawnAt = 0
// How long an answer the hand refused as a call was out, an OK among them, waits before it is asked again: the band sees
// no call end.
const WAIT_AGAIN_MS = 2000
const OK_HOLDS_MS = 5000 // how long the end of a call may wait for an OK that is being written
let keyAt = 0 // when a letter or a digit was last typed in the pane
const BEHIND = 'frame_loop_behind' // as hooks.BEHIND: our own Stop hook answers at once, its check behind the prompt
const ENDED = 'frame_loop_ended' // as hooks.ENDED
const ROOT = 'frame_loop_root' // as hooks.ROOT
const RUNNING = 'frame_loop_running' // as hooks.RUNNING
const AUTOMATIC = 'frame_loop_automatic' // as hooks.AUTOMATIC
const DOOR = 'plugin:crossings:door' // the server of the plugin Crossings, as /mcp lists it
const MARK = 'mcp__plugin_crossings_door__mark' // its tool that keeps a line, as Claude is offered it
const DOOR_MS = 2000 // how long the message after a plan finished may wait for its answer
let keptAt = 0 // when the hook left the last such request, so none is passed on twice
// Where a message a person sent comes from: the keyboard, a phone, the program that runs the session, a chat it is
// joined to. Any other, as a background task's ending, a schedule or another session, begins no new count of repairs.
const BY_HAND = new Set(['composer', 'bridge', 'sdk', 'channel', 'slack-ping', 'auto-continuation'])
const MOST_WAITING = 50 // so one that never enters is kept for a while alone
let byItself: string[] = [] // each message nobody sent by hand, until its hook runs, which a queued one's does later
const STOPPED = 'TurnStopped' // as watch.STOPPED
// A main turn that ended with no answer, as one the person stopped or ended by refusing a call, raises no turn's end hook.
// Our own is told at once, so what that turn left out is let go and nothing of theirs waits for their next message; and
// which agents run on, as one in the background does, since a command of theirs is out still.
const stopTold = async ($: $, at: number) => {
  if (!(await here($))) return
  await hookTold($, await over($, { hook_event_name: STOPPED, session_id: await $.session.id(), cwd: await $.session.root() }, at))
}
// The agents that run on now, as our hooks get them, since a command of theirs is out still. A workflow's stand in no
// list of the host's, so each whose turn was heard to begin and not to end counts too. A teammate between turns runs
// none. Where the host gives no list, nothing is said, and the hooks let no agent's command go.
const heard = new Set<string>()
const agentsOn = async ($: $) => {
  const all = await $.agent.list().catch(() => undefined)
  if (!all) return {}
  const gone = new Set(all.filter(a => ['idle', 'completed', 'failed', 'killed'].includes(a.status)).map(a => a.id))
  gone.forEach(id => heard.delete(id)) // one killed may end with no word
  return { [RUNNING]: [...new Set([...all.map(a => a.id).filter(id => !gone.has(id)), ...heard])] }
}
// An event as our own hooks get it, with the folder the session works in now: the host goes on naming the one it began
// in once it moved into a worktree. Before a call the host passes nothing added on, so that event is left as it is.
const rooted = async <E,>($: $, e: E): Promise<E> => ({ ...e, [ROOT]: await $.session.root() })
// The same for one that lets go what a turn left out: when that turn ended, where one has, and which agents run on.
const over = async <E,>($: $, e: E, at?: number | null): Promise<E> =>
  ({ ...(await rooted($, e)), ...(await agentsOn($)), ...(at ? { [ENDED]: at / 1000 } : {}) })
// The request that a line about a finished plan be kept in Crossings, where a message's hook just left one in the live
// file, as it does once a plan; for every other message nothing more is done than to look there. It is passed on only
// where Crossings keeps what is said in this project, by the one thing its door says of that to anyone: the home shared
// by a person's projects is answered for only where Crossings is on. No door, a refusal, a fault or no answer in time is
// no, and the request is let go. What the door answers is not kept. The words are taken before the door is asked, as
// that call has hooks of ours run around it, which write the live file anew without them.
const keepsOf = async ($: $): Promise<string[]> => {
  if (!(await where($))) return []
  const id = await $.session.id()
  const at = keepsAt(isPlain(id, windowsNow()) ? await $.fs.read(pathOf(folder, 'live', `${id}.json`)) : '')
  if (!at || at === keptAt) return []
  keptAt = at
  const asked = async () => {
    if (!(await $.tool.list()).some(tool => tool.name === MARK)) return []
    const said = parsed(await run($, 'line', [id], DOOR_MS))?.keeps
    if (typeof said !== 'string') return []
    return (await $.mcp.call(DOOR, 'status', { home: 'ours' })).isError === false ? [said] : []
  }
  return Promise.race([asked(), $.clock.sleep(DOOR_MS).then(() => [])])
}
const WAIT_SHOWN_MS = 700 // how long a message may be on its way before the line is asked whether it waits
const ASK_AGAIN = '\u0000' // no live file's text, so the next tick asks `line` again
let answersKept = 0 // the answers on steps asked about that were written, so a line asked before one asks nothing anew
// What the hooks left to ask the person, as `line` names it: opened in the picker by itself, in the place of what it
// asked before; and let go where there is nothing left to ask.
const askedOf = async ($: $, id: string) => {
  const s = await read($, picker), was = askHeld(s)
  if (id === was) return
  if (!id) return void (await dispatch($, { type: 'unasked', id: was }))
  const got = await show($, id, s.at)
  if (got) await dispatch($, { type: 'proposed', ...got }, s.at)
  else lastLive = ASK_AGAIN
}
// A proposal they turned down whole, let go once a check found an addition to settle.
const letGo = async ($: $) => {
  const s = await read($, picker), id = refusedIn(s)
  if (!id || s.open!.changed) return
  await dispatch($, { type: 'over', id, left: true }, s.at)
  $.ui.log(answered(closedTold(id)))
}
const tick = async ($: $) => {
  if (!(await here($))) return
  const id = await $.session.id()
  const held = isPlain(id, windowsNow()) ? await $.fs.read(pathOf(folder, 'live', `${id}.json`)).catch(() => '') : ''
  if (held !== lastLive || askAgain(lineOf(await read($, live)), await seconds($), askedAt)) {
    lastLive = held
    askedAt = await seconds($)
    const full = await read($, picker) // a turn ended: the plan theirs waits for may have ended with it
    // and a check an amend changes may have answered since, which they are to read before they say yes
    if ((full.open?.full || full.open?.proposal.amend) && !isWriting(full.open) && !full.open.changed) await refresh($, full.open, false, full.at)
    const kept = answersKept
    const drawn = held ? lineOfRan(await run($, 'line', [id], 15000)) : ''
    if (drawn !== (await read($, live))) await update($, live, () => drawn)
    await checkEnded($, lineOf(drawn))
    if (drawn && kept === answersKept) await askedOf($, lineOf(drawn).asks)
  }
  await closeInFront($)
  const l = lineOf(await read($, live))
  if (l.left) await letGo($)
  const { open, at } = await read($, picker)
  if (l.now) {
    const now = await seconds($)
    if (now !== (await read($, beat))) await update($, beat, () => now)
    if (checking && isEnded(l.now, now)) await checkOver($) // stopped before it could report: no more comes of it
  }
  await seatNow($)
  await paneNow($, true)
  if (!open || isWriting(open)) return
  const kept = await text($, pathOf(at?.folder ?? folder, 'proposals', `${open.id}.json`))
  if (kept === null || (await shownNow(kept)) === open.shown) return
  const got = await show($, open.id, at)
  if (got && got.shown !== open.shown) await dispatch($, { type: 'reshown', ...got }, at)
}
// Where the host seated the pane, as its list says: undrawn, drawn without the keyboard since it opened, or shown. A
// pane the host listed and no longer lists, gone with no close the band heard, leaves the proposal waiting as esc does.
const seatNow = async ($: $) => {
  const o = (await read($, picker)).open
  if (!o || o.aside || o.changed || paneFor !== o.id) return
  const p = (await $.ui.panes().catch(() => [])).find(x => x.id === PANE)
  if (!p) {
    if (!listed) return
    paneFor = ''
    return void (await dispatch($, { type: 'aside' }))
  }
  listed = true
  if (p.isFocused) heldOnce = true
  if (p.isPlaced && !p.isFocused && o.changing) await dispatch($, { type: 'blurred' }) // a line left open, the keys gone
  const waited = (await $.clock.now()) - paneAt >= UNHELD_MS
  const held = p.isFocused ? 'shown' : 'away'
  await seated($, o.id, !p.isPlaced ? 'undrawn' : heldOnce ? held : !waited ? 'shown' : 'unheld')
}

// Whether the host's prompt holds text, kept as their edits and the host's own changes leave it.
const typing = async ($: $, text: string) => {
  if ((text.trim() !== '') !== (await read($, drafted))) await update($, drafted, () => text.trim() !== '')
}
// The pieces of one line of the pane, each its Text; a stop's lines padded to the picker's width, so the background of
// the cursor's row runs from edge to edge, and a blank line as a space, so it takes its row.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Els = { Box: any; Button: any; Input: any; Text: any }
const pieces = ({ Text }: Els, line: ScreenLine, k: number, pad = 0) => {
  const used = line.segs.reduce((n, x) => n + cells(x.text), 0)
  const fill: Seg[] = pad > used ? [{ text: ' '.repeat(pad - used) }] : used === 0 ? [{ text: ' ' }] : []
  return [...line.segs, ...fill].map((x, j) => (
    <Text key={`s${k}-${j}`} color={x.tone === 'accent' || x.cursor ? ACCENT : undefined} dimColor={x.tone === 'dim' ? true : undefined}
      bold={x.tone === 'bold' ? true : undefined}>{x.text}</Text>
  ))
}
// A row that can be pressed, its lines in a box of its own: the host then keeps a column at its left, where it draws a bar
// while the ring is on it, and never turns the row's colours round; `lit` puts the row on its background.
const rowOf = ({ Box, Button, Text }: Omit<Els, 'Input'>, key: string, lines: RenderChildren[], lit: boolean, first: boolean, press: () => void) => (
  <Button key={key} plain autoFocus={first ? true : undefined} onPress={press}>
    <Box flexDirection="column" backgroundColor={lit ? ROW : undefined}>
      {lines.map((line, i) => <Text key={`n${i}`}>{line}</Text>)}
    </Box>
  </Button>
)
// A line without the cell its margin takes, which the host's own column stands in for.
const inset = (line: ScreenLine): ScreenLine => ({ ...line, segs: line.segs.map((x, i) => (i ? x : { ...x, text: x.text.replace(/^ /, '') })) })
// A key of a last line and what it does, drawn as the host draws a hotkey, whichever of the two draws it.
const keyDrawn = (Text: Els['Text'], key: string, means: string) => (
  <Text key={`key ${key}`} dimColor><Text color={KEY}>{key}</Text>{keyText(key, means).slice(key.length)}</Text>
)
// A bar of tabs, the picker's groups or the settings pane's, each the host's Button, pressed by its digit while the pane
// holds the keys, the one shown bold on a background, a cell of it at either side; a bar too long for the pane goes on in
// a row of its own between tabs.
type BarTab = { key: string; hotkey: string; label: string; lit: boolean; press: () => void }
const barOf = ({ Box, Button, Text }: Omit<Els, 'Input'>, key: string, tabs: BarTab[], focused: boolean, pad = 0) => (
  <Box key={key} flexWrap="wrap" paddingLeft={pad}>
    {tabs.map((t, i) => (
      <Box key={`at-${t.key}`} flexShrink={0}>
        <Box key="on" paddingX={1} backgroundColor={t.lit ? TAB : undefined}>
          <Button key={t.key} plain hotkey={focused ? t.hotkey : undefined} onPress={t.press}>
            {t.lit ? <Text bold>{t.label}</Text> : <Text dimColor>{t.label}</Text>}
          </Button>
        </Box>
        {i < tabs.length - 1 ? <Text key="gap">{' '}</Text> : null}
      </Box>
    ))}
  </Box>
)

// The line under the row they pressed enter on: one Input, held by the keyboard as it opens, whose dim words say what
// enter does; one row, with the column rule beside it, since the host's field cuts a longer line: words that outgrow
// it are drawn whole above it, as the view lays them out.
const inputLine = (els: Els, o: Open, sc: Screen, rows: number, $: $) => {
  const { Box, Input, Text } = els
  return (
    <Box key="input-line" flexDirection="row">
      <Box flexDirection="row" flexShrink={0} width={sc.width - 9}>
        <Text>{'     '}</Text>
        <Box flexGrow={1} flexShrink={1}>
          <Input key={INPUT} placeholder={LABELS.inputHint} submitLabel="" autoFocus rows={Math.max(1, rows)} value={o.typed.trim() ? o.typed : ''}
            onInput={(v: string) => void dispatch($, { type: 'typed', text: String(v ?? '') })} onSubmit={(v: string) => void dispatch($, { type: 'submit', text: v })} />
        </Box>
      </Box>
      <Text>{Array.from({ length: rows }, () => '│').join('\n')}</Text>
    </Box>
  )
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    paneFor = '' // a session's own pane is opened by its own picker
    paneRows = 0
    top = { id: '', at: 0, paged: '' }
    order = []
    ring = ''
    draws = 0
    onNext = false // nothing switched in this session yet
    reask = false
    void where($).then(() => versions($)).catch(() => undefined)
    // Before the prompt, so a prompt given at launch never meets a missing tool. The description is the band's own words
    // alone: the host hands the model its first 4,096 characters and cuts the rest, so nothing is added to it here.
    await $.tool.register({ name: 'propose', description: LABELS.tool, inputSchema: SCHEMA, isDeferred: false }).catch(() => undefined)
    const withdrawSchema = { type: 'object', properties: { id: { type: 'string', description: LABELS.withdrawId }, words: { type: 'string' }, asks_to_drop: { type: 'boolean' } }, required: ['id', 'words', 'asks_to_drop'] } as const
    await $.tool.register({ name: 'withdraw', description: LABELS.withdrawTool, inputSchema: withdrawSchema, isDeferred: false }).catch(() => undefined)
    await $.tool.register({ name: 'amend', description: LABELS.amendTool, inputSchema: AMEND_SCHEMA, isDeferred: false }).catch(() => undefined)
    // at once in mid-turn too: held back to the turn's end, it came too late to take back an OK or to stop that check
    await $.command.register({ name: 'frame-loop', description: LABELS.command, argumentHint: '[on|off|settings|again]', immediate: true })
    $.clock.every(1000, () => tick($))
    void takenUp($).catch(() => undefined)
    return next(e)
  })

  // The tool call keeps the proposal and opens the picker with it in its pane, its rows shown at once.
  on('tool.call', { tool: TOOL }, async ($, e) => {
    if (!(await where($))) return { deny: whyNot }
    const at = placeNow() // the project the plan is for, whatever the session does next
    const given = e as unknown as Record<string, unknown>
    const fields = Object.fromEntries(FIELDS.filter(k => k in given).map(k => [k, given[k]]))
    const session = await $.session.id()
    const draft = pathOf((await $.process.hookEnv()).CLAUDE_PLUGIN_DATA ?? '', 'drafts', `${isPlain(session, windowsNow()) ? session : 'session'}.json`)
    const change = (given.reason ?? null) !== null || Boolean(given.change) // sorted with what they sent since its approval
    const beside = change ? { since: (await read($, since))[at.folder] ?? null } : {}
    const request = requestOf(await read($, asked))
    const gave = await read($, laid)
    const prompts = gave.session === session ? gave.given : []
    await $.fs.write(draft, `${JSON.stringify({ ...fields, asked: request, ...beside, laid: prompts }, null, 2)}\n`)
    const waits = held(pickerOf(await read($, picker), at)) // it is held to those of them that stay in the picker beside it
    const got = proposedOf(await run($, 'propose', [draft, ...(waits.length ? ['--waiting', waits.join(',')] : [])], 60000, undefined, at.root))
    const met = got.kind === 'lay' || got.kind === 'stored' ? got.laid : undefined // the prompt given, or its request
    if (met) await update($, laid, () => ({ session, given: [...prompts.filter(each => each !== met), met].slice(-LAID_KEPT) }))
    if (got.kind === 'lay') { // the first call of a request: nothing kept, and the prompt that lays it out its answer
      return { result: `${got.lay}\n\n${got.said}` }
    }
    if (got.kind !== 'stored') return { deny: got.kind === 'failed' ? faultLine('propose', `${LABELS.cannotRun}: ${got.text}`) : got.text }
    return placed($, 'propose', got, at)
  }).catch(() => ({ deny: faultLine('propose', LABELS.cannotRun) }))

  // The amend call: checks of an approved plan, kept as that plan with a command in the place of each, and opened in the
  // picker with a row each, as a proposal is; the plan's own request is the command line's to find.
  on('tool.call', { tool: AMEND }, async ($, e) => {
    if (!(await where($))) return { deny: whyNot }
    const at = placeNow()
    const given = e as unknown as Record<string, unknown>
    const fields = Object.fromEntries(AMEND_FIELDS.filter(k => k in given).map(k => [k, given[k]]))
    const session = await $.session.id()
    const draft = pathOf((await $.process.hookEnv()).CLAUDE_PLUGIN_DATA ?? '', 'drafts', `${isPlain(session, windowsNow()) ? session : 'session'}-amend.json`)
    await $.fs.write(draft, `${JSON.stringify(fields, null, 2)}\n`)
    const got = proposedOf(await run($, 'amend', [draft], 60000, undefined, at.root))
    if (got.kind === 'lay') return { deny: faultLine('amend', LABELS.cannotRun) } // amend lays out nothing: no prompt comes
    if (got.kind !== 'stored') return { deny: got.kind === 'failed' ? faultLine('amend', `${LABELS.cannotRun}: ${got.text}`) : got.text }
    return placed($, 'amend', got, at)
  }).catch(() => ({ deny: faultLine('amend', LABELS.cannotRun) }))

  // The pane's ring walks the list as the host moves it, each stop an element of the host's. A move onto the header is
  // the person's up, onto the last line their down, and the ring stays where it is while the cursor moves; the ring
  // landing on a stop moves the cursor there, and off their change's line closes it, nothing sent.
  on('ui.focus', async ($, e, next) => {
    if (e.component === 'Pane' && e.requestId === SETTINGS) {
      const done = await next(e)
      if (!done.deny) await settingsAt($, e.element ?? '')
      return done
    }
    if (e.component !== 'Pane' || e.requestId !== PANE) return next(e)
    if (e.origin.kind === 'person') heldOnce = true // the person moves a ring only in a pane that holds the keys
    const o = (await read($, picker)).open
    if (!o || o.aside || o.changed) return next(e)
    const stops = stopsOf(o)
    const leaving = !!o.changing && e.origin.kind === 'person' && e.element !== undefined && e.element !== INPUT // the person moved the ring off the line
    if (leaving) {
      if (e.element && stops.includes(e.element)) {
        await dispatch($, { type: 'focus', stop: e.element })
        void ringTo($).catch(() => undefined) // the line is gone from the next drawing before the ring asks again
      }
      else if (e.element !== 'head' && !e.element?.startsWith('key-') && !e.element?.startsWith('group-')) await dispatch($, { type: 'back' })
    }
    if (e.origin.kind === 'person') {
      if (e.element === undefined) return {} // the ring stays on the list: round again, never out
      const wrapped = ring !== '' && ring === order.at(-1) // forward past the last element, round to the first
      if (e.element === 'head' || e.element.startsWith('group-')) return (await dispatch($, { type: 'move', by: wrapped ? 1 : -1 }), {}) // the bar is the head's
      if (e.element.startsWith('key-')) return (await dispatch($, { type: 'move', by: 1 }), {}) // the ring follows once this answered
    }
    if (!leaving && !o.changing && e.element && stops.includes(e.element)) await dispatch($, { type: 'focus', stop: e.element })
    const done = await next(e)
    if (!done.deny) heldOnce = true
    if (!done.deny && e.element) ring = e.element
    return done
  }).catch(($, e, next) => next(e))

  // The arrows, where the host would scroll rather than move the ring, a wheel's tick, and the page keys, which move
  // only the host's window: each moves the cursor, the ring with it, and the pane's own window follows it.
  on('ui.scroll', async ($, e, next) => {
    if (e.component !== 'Pane' || e.requestId !== PANE || e.origin.kind !== 'person') return next(e)
    const o = (await read($, picker)).open
    if (!o || o.aside || o.changed || !e.by) return next(e)
    const by = e.by > 0 ? 1 : -1
    if (e.pointer || Math.abs(e.by) === 1) await dispatch($, { type: 'move', by })
    else await paged($, by)
    return {}
  }).catch(($, e, next) => next(e))

  // A key in the pane, before any Button hears it: each of the picker's keys is taken, where no Button draws it too, so
  // none reaches the host's prompt. The host lets a key go on unanswered past 50 ms, so it is dispatched after.
  on('ui.key', async ($, e, next) => {
    if (e.component !== 'Pane' || e.requestId !== PANE || e.ctrl || e.meta) return next(e)
    const [at, s] = await Promise.all([$.clock.now(), read($, picker)])
    const event = paneKey(s, e.key, at - keyAt)
    if (e.key.length === 1) keyAt = at // a letter or a digit: an arrow before o is no word
    if (!event) return next(e)
    if (event.type !== 'none') void dispatch($, event).catch(() => undefined)
    return {}
  }).catch(($, e, next) => next(e))

  // The person's close, by esc, the close mark or its key: the proposal waits with its answers until /frame-loop. Esc
  // in the line closes only that line: the pane is kept open, and takes the keys back on the stop. Esc in the settings
  // pane with a list open closes only that list, in the same way.
  on('ui.close', async ($, e, next) => {
    if (e.id === SETTINGS && e.origin.kind === 'person' && (await read($, settings)).list) return (await settingsFolded($), { value: undefined })
    if (e.id !== PANE || e.origin.kind !== 'person') return next(e)
    const o = (await read($, picker)).open
    if (!o || o.aside || o.changed) return next(e)
    if (!o.changing && !o.help && !o.details) {
      paneFor = ''
      await seated($, '', '')
    }
    await dispatch($, { type: 'closed' })
    return (await read($, picker)).open?.aside ? next(e) : { value: undefined }
  }).catch(($, e, next) => next(e))

  // A key the person types into the prompt box: whether the box holds text, for the picker's last line to say what
  // enter there sends.
  on('prompt.edit', async ($, e, next) => {
    await typing($, `${e.text.slice(0, e.start)}${e.inputText}${e.text.slice(e.end)}`)
    return next(e)
  }).catch(($, e, next) => next(e))
  on('prompt.change', async ($, e, next) => {
    await typing($, e.text)
    return next(e)
  }).catch(($, e, next) => next(e))

  // The session's withdrawal of the open proposal: only at the newest message the person typed since it opened, which it
  // gives whole and says asks for that (`withdrawable`), so it closes none of its own accord. Whether it left is settled
  // as the picker takes it, in the project it was asked in, and all that follows goes with its leaving (`carry`). While
  // the writer has the plan the call alone waits for that write, and says how it left the plan.
  on('tool.call', { tool: WITHDRAW }, async ($, e) => {
    await here($) // the picker of the project it is in: two projects number their proposals alike
    const id = String((e as unknown as { id?: unknown }).id ?? '')
    const { words = '', asks_to_drop: asks } = e as unknown as { words?: unknown; asks_to_drop?: unknown }
    const at = placeNow(), mark = asks === true ? await markOf(String(words)) : ''
    const wait: Dropping = { of: dropOf(at, id), end: () => undefined }
    let after = '' // nothing where the picker holds no other
    const ended = new Promise<string[]>(end => { wait.end = (told, now = '') => { after = now; end(told) } })
    droppings.add(wait) // before it is asked for, so no write ends unheard
    let done = mark ? await dispatch($, { type: 'withdrawn', id, mark }, at) : []
    const lost = faultLine('withdraw', LABELS.noAnswer.replace('{n}', String(DROP_MS / 1000)))
    if (done.includes(WAITS_FOR_WRITE)) done = await Promise.race([ended, $.clock.sleep(DROP_MS).then(() => [lost])])
    droppings.delete(wait)
    if (builtHere.has(dropOf(at, id))) return { deny: approvedTold(id) }
    if (done.includes(lost)) return { deny: lost }
    if (!done.includes(closedTold(id))) {
      const o = pickerOf(await read($, picker), at).open
      return { deny: faultLine('withdraw', `${LABELS.withdrawRefused} ${o?.id ?? id}`) }
    }
    return { result: [closedTold(id), ...(after ? [`${LABELS.pickerNow} ${after}`] : [])].join('\n') }
  }).catch(() => ({ deny: faultLine('withdraw', LABELS.cannotRun) }))

  // Tab after /frame-loop: the words that fit the letters typed join the rows of the plugins beneath.
  on('prompt.autocomplete', { text: /^\/frame-loop[ \t]/ }, async (_, e, next) => {
    const below = await next(e)
    return { suggestions: [...below.suggestions, ...completions(e.text, e.cursor)] }
  }).catch((_, e, next) => next(e))

  // /frame-loop: the whole state; asked by the person, it brings back the picker closed by esc, and draws a pane that
  // waits undrawn, at any width, with the keyboard.
  on('command.run', { command: 'frame-loop' }, async ($, e) => {
    const c = commandOf(e.args ?? '', e.origin?.kind === 'composer' || e.origin?.kind === 'bridge')
    if (c.kind === 'say') return { text: answered(c.text) }
    if (!(await where($))) return { text: answered(whyNot) }
    if (c.kind === 'settings') return { text: answered(await settingsOpen($)) }
    if (c.kind === 'again') { // one more attempt of a reviewer asked once a step: what there is, or the one they name
      const verb = ['again', c.of].filter(Boolean).join(' ')
      const ran = c.of ? await handed($, verb, 'yes') : await run($, 'again', [], 30000)
      return { text: answered(waitFor(ran) || saidOf(ran, 'again')) }
    }
    if (c.kind === 'switch') {
      if (c.to === 'off' && (checking || lineOf(await read($, live)).now)) { // a check runs: it stops first, then the switch
        await run($, 'stop', [await $.session.id()], 15000)
        await Promise.race([ended, $.clock.sleep(8000)])
        checking = false // one that told no end in that time is waited for no more
      }
      const ran = await handed($, 'switch', c.to)
      await switchedTo($, ran)
      return { text: answered(waitFor(ran) || saidOf(ran, 'switch')) }
    }
    await tick($)
    const id = await $.session.id()
    // asked as it stands now: no line is written yet at a session's start, nor any where who reviews was chosen since
    const asked = isPlain(id, windowsNow()) ? lineOfRan(await run($, 'line', [id], 15000)) : ''
    const l = lineOf(asked || (await read($, live)))
    await shownAgain($)
    const nowOpen = (await read($, picker)).open
    if (nowOpen?.aside) await dispatch($, { type: 'resume' })
    else if (nowOpen && !nowOpen.changed) await paneOpen($, nowOpen)
    const now = await read($, picker)
    // the pane says what waits; with none held, that there is no plan yet and what to do
    return { text: answered(commandText(l, await seconds($), !!(now.open || now.waiting.length))) }
  })

  // The prompt of a change typed under a row: what it changes, told to the session alone, beside their words.
  on('classic.UserPromptSubmit', async ($, e, next) => {
    const at = await read($, turnEnded)
    let waits = true // held while the check's commands run: the line above the prompt says so at once, not at its next beat
    void $.clock.sleep(WAIT_SHOWN_MS).then(() => { if (waits) lastLive = ASK_AGAIN }).catch(() => undefined)
    const by = byItself.indexOf(String((e as { prompt?: unknown }).prompt))
    if (by >= 0) byItself = byItself.filter((_, n) => n !== by)
    const passed = { ...(await over($, e, at)), ...(by >= 0 ? { [AUTOMATIC]: true } : {}) }
    const done = await next(passed as typeof e).finally(() => { waits = false })
    const keeps = await keepsOf($).catch(() => [])
    const mine = pendingChange && (e as { prompt?: unknown }).prompt === pendingChange.text ? pendingChange.told : null
    if (mine) pendingChange = null
    return mine || keeps.length ? { ...done, additionalContext: [...(done.additionalContext ?? []), ...(mine ?? []), ...keeps] } : done
  }).catch(($, e, next) => next(e))

  // As a session starts and before each turn's end hook: the band looks first, so the hooks read the person's word.
  on('classic.SessionStart', async ($, e, next) => {
    if (await where($)) await looked($)
    return next(await rooted($, e))
  }).catch(($, e, next) => next(e))
  on('classic.PostToolUse', async ($, e, next) => {
    const said = await next(await rooted($, e)) // our own hook takes the call out first
    await okNow($).catch(() => undefined)
    return said
  }).catch(($, e, next) => next(e))
  on('classic.PostToolUseFailure', async ($, e, next) => {
    const said = await next(await rooted($, e))
    await okNow($).catch(() => undefined)
    return said
  }).catch(($, e, next) => next(e))
  on('classic.SessionEnd', async ($, e, next) => next(await rooted($, e))).catch(($, e, next) => next(e))
  on('classic.Stop', async ($, stop, next) => {
    // when it ended goes with it, as its check may end once the next turn runs, whose calls it then leaves alone
    const e = await over($, stop, await $.clock.now())
    if (!(await where($))) return next(e)
    await looked($)
    // every settings hook runs as before: of our own two, the one the host waits for answers at once, and the one in the
    // background checks, never holding the prompt, and wakes the agent where there is something to mend
    checking = true
    ended = new Promise<void>(done => { end = done })
    return next({ ...e, [BEHIND]: true } as typeof e)
  }).catch(($, e, next) => next(e))

  // At each prompt, before its hook: a line the person sends while the picker is open is their change to the whole
  // proposal, told so to the session beside their line, and the picker is closed while the session answers it; else their
  // own words kept word for word, as the request a ledger answers. Then what the look finds, or what it found since,
  // told to the session once.
  on('prompt.submit', async ($, e, next) => {
    if (e.command || !(await where($))) return next(e)
    const theirs = !e.origin || BY_HAND.has(e.origin.kind) || 'asUser' in e.origin
    if (!theirs) byItself = [...byItself, e.text].slice(-MOST_WAITING)
    let change: string[] = []
    let being = '' // the plan being written as they sent it: what their line is to it hangs on how that write ends
    if (e.origin?.kind === 'composer') {
      await typing($, '')
      const s = await read($, picker)
      if (s.open && isWriting(s.open)) being = s.open.id
      if (s.open && !isAsk(s.open.proposal) && !s.open.aside && !s.open.changed && !s.open.writing && !s.open.tried?.late) {
        change = changeTold(s.open, true)
        await sent($, e.text, placeNow(), s.open)
        await dispatch($, { type: 'changed', text: e.text })
      } else {
        // a change of one that may be approved by now, which the picker's line beside it says
        if (s.open?.tried?.late && !isAsk(s.open.proposal) && !s.open.aside) change = changeTold(s.open, true)
        await sent($, e.text, placeNow(), null)
        if (!being) await requested($, e.text)
        if (s.closing) await dispatch($, { type: 'prompted' })
      }
      await dispatch($, { type: 'spoke', mark: await markOf(e.text) }) // as they typed it, so an OK or an answer after it is the newer
    }
    const found = await look($) // which waits for a write under way
    if (being) {
      const at = placeNow()
      await Promise.race([okEnds[at.folder], $.clock.sleep(OK_HOLDS_MS)])
      if (builtHere.has(dropOf(at, being))) change = [] // no change of a plan approved by then
      if (okOut[at.folder] === being) { // or nobody knows yet, which the picker's line says
        change = change.slice(0, 1);
        (meanwhile[at.folder] ??= []).push(e.text)
      }
      if (!change.length) await requested($, e.text)
    }
    const held = await read($, witnessed)
    const say = found || (held.line && !held.told ? held.line : '')
    await update($, witnessed, () => (say ? { line: say, told: true } : { line: held.told ? '' : held.line, told: false }))
    // the picker as the person sees it, and each proposal closed with nothing written since the last prompt
    const told = await toldNow($, theirs)
    const context = [...change, ...(say ? [say] : []), ...told]
    const done = await next(context.length ? { ...e, context: [...(e.context ?? []), ...context] } : e)
    if (change.length && 'drop' in done) await dispatch($, { type: 'reopen' }) // their line never entered: no answer comes
    if (e.origin?.kind === 'composer' && 'drop' in done) await dispatch($, { type: 'spoke', mark: '' })
    if (entered(done)) await taken($) // its hook takes the switch
    return done
  }).catch(($, e, next) => next(e))

  // An agent's turn begins, and below ends: what a command of its may hold (`agentsOn`).
  on('turn.start', ($, e, next) => {
    if (e.agentId !== undefined) heard.add(e.agentId)
    return next(e)
  }).catch(($, e, next) => next(e))

  // A main turn ended: the picker their change closed opens again, on the same proposal where the session made no new
  // one, with their answers; and the line that told what they approved gives way to the band at rest.
  on('turn.complete', async ($, e, next) => {
    if (e.agentId !== undefined) heard.delete(e.agentId)
    else {
      const now = await $.clock.now()
      await update($, turnEnded, () => now)
      if (e.reason !== 'answer') void stopTold($, now).catch(() => undefined) // the next message says it too
    }
    const done = await next(e)
    if (e.agentId === undefined) await dispatch($, { type: 'turned' })
    if (e.agentId === undefined && e.reason !== 'answer') await dispatch($, { type: 'checked' }) // no check comes after it
    if (e.agentId === undefined && reask) { // a prompt took the switch the person turned on: the header as `show` reads it now
      reask = false
      const o = (await read($, picker)).open
      if (o && o.check === 'off' && !o.changed && !isWriting(o)) await refresh($, o)
    }
    if (e.agentId === undefined && folder) await looked($)
    if (e.agentId === undefined) { // the turn's end hook wrote last: its line asked again, whatever the file's text
      lastLive = ''
      await tick($)
    }
    return done
  }).catch(($, e, next) => next(e))

  // The propose call is one quiet line in the transcript, and its result none: the picker is the one place. Where it
  // says it is, before the title, so a cut at the end takes only the session's words: laid out, as a title alone keeps
  // nothing; proposing until it is answered; sent back where nothing was kept; else in the picker. An amend's names its commands.
  on('ui.render', { component: 'ToolUse' }, async ($, e, next) => {
    const amends = AMEND.test(e.props.tool)
    if ((e.props.tool !== TOOL && !amends) || e.props.isExpanded || e.props.isInterrupted) return next(e)
    const { Text } = $.ui.resolve(e)
    const ended = !e.props.isRunning && (e.props.isErrored || e.props.output !== undefined) // it stands there before its hooks answered
    const input = (e.props.input ?? {}) as { title?: unknown; changes?: unknown; command?: unknown }
    const changes = Array.isArray(input.changes) ? input.changes as ({ command?: unknown } | null)[] : [input]
    const command = `${LABELS.detailCommand}${changes.map(c => String(c?.command ?? '')).join(' · ')}`
    const what = !amends && Object.entries(input).every(([key, given]) => key === 'title' || given == null) ? LABELS.layingOut
      : !ended ? LABELS.proposing
        : `${e.props.isErrored ? LABELS.sentBack : LABELS.inPicker} · ${LABELS.proposed}`
    return <Text dimColor wrap="truncate-end">{`${LABELS.name} · ${what} ${shown(amends ? command : String(input.title ?? ''))}`}</Text>
  })
  // A block a turn's end placed: its lines one under another, no blank between them, a long one going on under its own
  // words and never at the left edge.
  on('ui.render', { component: 'Placed' }, async ($, e, next) => {
    const lines = e.props.plugin !== LABELS.name ? undefined : placedHere.rows.get(e.props.id) ?? (await read($, blocks))[e.props.id]
    return lines ? blockDrawn($, e, lines) : next(e)
  })
  on('ui.render', { component: 'ToolResult' }, async ($, e, next) => {
    if ((e.props.tool !== TOOL && !AMEND.test(e.props.tool)) || e.props.isExpanded) return next(e)
    const { Box } = $.ui.resolve(e)
    return <Box />
  })

  // The picker in its pane, one list the host's ring walks: the header, the path, the table with every row and its one
  // question, OK, a blank line and the keys line; each stop one element of the host's, the
  // cursor's drawn first to take the ring; their change's one line under the stop they chose. Where the whole is taller
  // than the pane's body, the header and the last line stay and the rest is windowed around the cursor, with what is
  // out of view counted. With the keyboard the last line's hotkeys are the host's Buttons; without it, what a line
  // typed at the prompt is and how to give the pane the keys.
  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    draws++
    const s = await read($, picker)
    const l = await read($, live)
    const typed = await read($, drafted)
    const els = $.ui.resolve(e)
    const { Box, Button, Input, Text } = els
    const o = s.open
    if (!o || o.aside || o.changed) return <Box />
    const rows = Math.max(4, e.props.scroll.bodyRows)
    room = { width: e.props.bodyColumns, rows }
    const sc = paneScreen(o, e.props.bodyColumns, rows, project, unapprovedOf(s, l), typed, e.props.isFocused, onNext)
    const paged = top.id === o.id && !!sc.cursor && top.paged === sc.cursor
    const win = fit(sc, rows, top.id === o.id ? top.at : 0, paged)
    top = { id: o.id, at: win.top, paged: paged ? sc.cursor : '' }
    const send = (event: Event) => () => void dispatch($, event)
    const drawn: RenderChildren[] = []
    const keys: string[] = []
    for (let k = 0; k < win.lines.length;) {
      const line = win.lines[k]!
      if (line.kind === 'input') { // the one line under the stop, the field of one row
        const block: ScreenLine[] = []
        while (k < win.lines.length && win.lines[k]!.kind === 'input') block.push(win.lines[k++]!)
        keys.push(INPUT)
        drawn.push(inputLine(els, o, sc, block.length, $))
        continue
      }
      if (line.kind === 'typed') { // their words whole above the field, which cuts a longer line: plain text, no stop
        drawn.push(<Text key={`l${k}`}>{pieces(els, line, k)}</Text>)
        k++
        continue
      }
      const stop = line.stop
      if (stop && sc.stops.includes(stop)) { // a stop's lines, its row, its question and its details, as one element
        const block: ScreenLine[] = []
        while (k < win.lines.length && win.lines[k]!.stop === stop && !['input', 'typed'].includes(win.lines[k]!.kind)) block.push(win.lines[k++]!)
        keys.push(stop)
        drawn.push(
          rowOf(els, stop, block.map((b, i) => pieces(els, inset(b), k * 100 + i, sc.width - 1)), stop === sc.cursor, !o.changing && stop === sc.cursor,
            send({ type: 'press', stop })),
        )
        continue
      }
      if (line.kind === 'groups' && line.groups) { // the groups, each the host's Button pressed by its digit
        const tabs = line.groups
        for (const t of tabs) keys.push(`group-${t.group}`)
        drawn.push(barOf(els, `l${k}`, tabs.map(t => ({ ...t, key: `group-${t.group}`, press: send({ type: 'group', to: t.group }) })), sc.focused, 1))
        k++
        continue
      }
      if (line.kind === 'head' && sc.stops.length) { // a move of the ring onto it is the person's up
        keys.push('head')
        drawn.push(<Button key="head" plain onPress={send({ type: 'move', by: -1 })}>{pieces(els, line, k)}</Button>)
      } else if (line.kind === 'unapproved') {
        drawn.push(<Text key={`l${k}`} color="warning">{line.segs.map(x => x.text).join('')}</Text>)
      } else {
        drawn.push(<Text key={`l${k}`}>{pieces(els, line, k)}</Text>)
      }
      k++
    }
    const keyOf = (hotkey: string): Event =>
      hotkey === 'y' ? { type: 'yes' } : hotkey === 'n' ? { type: 'no' } : hotkey === 'o' ? { type: 'approve' } : hotkey === 'd' ? { type: 'details' } : { type: 'help' }
    // the last line in pieces, each going whole to the next row where this one has no room for it, as `footPieces`
    // counts them: the lead, then each key and its meaning, a hotkey the host's Button
    const f = sc.foot
    const lead = f.lead ? `${f.lead}${f.keys.length ? ' ' : ''}` : ''
    const last = sc.help.length
      ? [
          ...helpLines(sc).map((line, i) => <Text key={`h${i}`} dimColor>{line}</Text>),
          <Box key="help-close" flexWrap="wrap" paddingLeft={1}>
            <Button key="key-h" plain dimColor hotkey="h" onPress={send({ type: 'help' })}>{helpNext(sc)}</Button>
            <Text key="dot" dimColor>{' · '}</Text>
            {keyDrawn(Text, LABELS.keys.esc, LABELS.keys.close)}
          </Box>,
        ]
      : [
          <Box key="keys" flexWrap="wrap" paddingLeft={1}>
            {lead ? <Text key="lead" dimColor>{lead}</Text> : null}
            {f.keys.map((k, i) => {
              if (k.hotkey && sc.focused) keys.push(`key-${k.hotkey}`)
              const dot = i < f.keys.length - 1 ? ' · ' : ''
              return (
                <Box key={`p${i}`} flexShrink={0}>
                  {k.hotkey && sc.focused ? (
                    <Button key={`key-${k.hotkey}`} plain dimColor hotkey={k.hotkey} onPress={send(keyOf(k.hotkey))}>{k.means}</Button>
                  ) : keyDrawn(Text, k.key, k.means)}
                  {dot ? <Text key="d" dimColor>{dot}</Text> : null}
                </Box>
              )
            })}
          </Box>,
        ]
    order = keys
    if (sc.help.length) order = ['key-h']
    return (
      <Box flexDirection="column">
        {drawn}
        {last}
      </Box>
    )
  })

  // The settings pane, a line each as `settingsScreen` gives them: the tabs by their digits, as the picker's groups are,
  // one that can be pressed the host's Button, drawn across the pane, and a list the pane's own rows. The host's own list
  // takes every key while the ring is on it, a digit too, and shows a few of its rows however tall the pane is. A press
  // changes the pane alone, and esc closes it with who reviews as it was.
  on('ui.render', { component: 'Pane', requestId: SETTINGS }, async ($, e) => {
    const s = await settingsNow($)
    const { Box, Button, Text } = $.ui.resolve(e)
    if (!s.lenses.length) return <Box />
    const { bodyColumns: width, scroll: { bodyRows: rows } } = e.props
    const sc = settingsScreen(s, width, rows, e.props.isFocused)
    const press = (to: Press) => () => void settingsPressed($, to, width, rows)
    const here_ = sc.lines.some(l => l.to && l.key === s.ring) ? s.ring : sc.first
    settingsDrawn++
    const lineDrawn = (l: SettingsLine) => {
      const { key, text, indent = 0, tone, to, tabs, keys } = l
      if (tabs) return barOf({ Box, Button, Text }, key, tabs.map(t => ({ ...t, key: `tab-${t.name}`, press: press({ of: t.name }) })), e.props.isFocused, 1)
      const first = key === sc.first || undefined
      if (to && key !== 'save') return rowOf({ Box, Button, Text }, key, across(l, width - 1), e.props.isFocused && key === here_, !!first, press(to))
      return (
        <Box key={`in-${key}`} paddingLeft={indent + 1}>
          {to ? <Button key={key} autoFocus={first} onPress={press(to)}>{text}</Button>
            : <Text key={key} bold={tone === 'bold'} dimColor={tone === 'dim'} color={tone === 'warning' ? 'warning' : undefined} wrap="wrap">
              {keys ? keys.map(([k, means], i) => <Text key={k}>{i ? ' · ' : ''}{keyDrawn(Text, k!, means!)}</Text>) : text}
            </Text>}
        </Box>
      )
    }
    return <Box flexDirection="column">{sc.lines.map(lineDrawn)}</Box>
  })

  // The band above the prompt: only what bears value. For an open picker, nothing but an alert, a check that runs with
  // what it spent, and one line where its pane is not in front of them: closed by esc and how to reopen it, waiting
  // undrawn or without the keyboard and what opens it, or closed while the session answers their change (`waitingRows`).
  // With no picker open: what runs, while a run goes on;
  // else what the band's look put back, or an alert the hooks wrote; else the line that tells what was approved, dim,
  // for CLOSING_SECONDS or until the turn it starts ends; else the band at rest, what needs the person's eye alone,
  // and under any of these the project where a plan waits while the session is in another (`elsewhere`);
  // never the tasks' counts or the spend, which /frame-loop gives, so a plan at rest or settled draws nothing. The
  // event's own sentence is never drawn. A line in the warning tone tells a failure or an alert, and wraps whole; every
  // other line puts its state and counts first, so a cut at its end takes no count.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    band = e.props.bodyColumns
    const s = await read($, picker)
    const text_ = await read($, live)
    const l = lineOf(text_)
    const w = (await read($, witnessed)).line
    const at = await read($, beat)
    const where_ = await read($, seat)
    if (e.props.hasSurvey) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const o = s.open
    const unapproved = unapprovedOf(s, text_)
    // work done while a proposal waited is the picker's to show: once none of its proposals waits, it is gone
    const alert = l.unapproved && l.alert === l.unapproved.said && !unapproved ? '' : alertOf(l)
    const there = elsewhere(s)
    const last = there ? <Text key="elsewhere" wrap="truncate-end">{there}</Text> : null
    if (o) {
      const placed = where_.id === o.id ? where_.seat : ''
      const away = placed === 'away' ? ((await read($, drafted)) ? LABELS.emptyFirst : LABELS.opens) : ''
      const opens = o.aside ? LABELS.opens : placed === 'undrawn' ? LABELS.opens : placed === 'unheld' ? LABELS.answers : away
      const ask = isAsk(o.proposal) // their words on a step may leave nothing to ask, so nothing is said to come back
      const line = o.changed && o.sends ? `${LABELS.name} · ${LABELS.writing}` // their words go out once that write ends
        : o.changed ? [LABELS.name, LABELS.changeSent, ...(ask || o.over ? [] : [LABELS.opensAgain])].join(' · ')
        : opens && (o.given || o.tried?.late) ? `${LABELS.name} · ${o.tried?.late ? LABELS.writing : LABELS.okGiven}` : opens ? `${LABELS.name} · ${ask ? LABELS.asks : LABELS.waiting} · ${opens}` : ''
      const warned = unapproved || (w ? shown(w) : '') || alert
      const rows = waitingRows(l, at, warned, line)
      if (!rows.length && !last) return next(e)
      return (
        <Box flexDirection="column">
          {rows.map(r => <Text key={r.key} color={r.warns ? 'warning' : undefined} wrap={r.warns ? 'wrap' : 'truncate-end'}>{r.text}</Text>)}
          {last}
        </Box>
      )
    }
    if (isQuiet(l) && !w && !s.closing) return last ? <Box>{last}</Box> : next(e)
    if (l.now) {
      const ended = isEnded(l.now, at)
      return (
        <Box flexDirection="column">
          <Text color={ended ? 'warning' : undefined} wrap={ended ? 'wrap' : 'truncate-end'}>{nowText(l.now, at, l.units)}</Text>
          {last}
        </Box>
      )
    }
    if (w || alert) { // a warning before an approval's confirmation, which the transcript keeps
      // a row a line, each wrapping whole: the lines the hooks wrote it in stay apart (`shownLines`)
      const rows = (w ? shown(w) : alert).split('\n')
      return <Box flexDirection="column">{rows.map((each, n) => <Text key={`alert-${n}`} color="warning" wrap="wrap">{each || ' '}</Text>)}{last}</Box>
    }
    if (s.closing) { // dim, for CLOSING_SECONDS
      return (
        <Box flexDirection="column">
          <Text dimColor wrap="truncate-end">{s.closing}</Text>
          {last}
        </Box>
      )
    }
    return (
      <Box flexDirection="column">
        <Box>
          <Box flexShrink={0}>
            <Text bold>{LABELS.name}</Text>
          </Box>
          <Text wrap="truncate-end">{restFlags(l)}</Text>
        </Box>
        {last}
      </Box>
    )
  })
}
