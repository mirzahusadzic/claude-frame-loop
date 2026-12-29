import { expect, mock, test } from 'claude-code/testing'

import { LABELS } from '../hooks/band/labels'
import { INPUT } from '../hooks/band/picker'
import { GROUPS } from '../hooks/band/view'
import { barLine, rowLines } from './drawn'
import { JOURNEYS } from './journeys/records'

// The band's half of each journey (tests/journey.py walks the hooks' half): the record of what the real command line
// answered at each frame stands for `hooks/hand.sh`, and the band itself is driven through the storyboard's steps, as
// the host raises them. A call the record does not hold fails the journey, and so does a write or a look the record
// holds that the band never made: the Python half asked what the band asks, no more. Each step the hooks do not show
// is held to what the band draws: the command's answer, a sentence it submits, its line, or the picker's pane.
const ROOT = '/made-up/shop'
const DATA = '/made-up/plugin-data'
const TOOL = 'mcp__frame-loop__propose'
const SESSION = 'journey'
const READS = ['where', 'models', 'line', 'show'] // asked as the band's clock or its cache asks them, so never owed
const BAND = {
  plugin: 'frame-loop', component: 'AbovePrompt', requestId: 'band',
  props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 30, bodyColumns: 80, scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const
const PANE = {
  plugin: 'frame-loop', component: 'Pane', requestId: 'picker',
  props: { title: 'frame-loop · pick', isFocused: true, bodyColumns: 80, placement: 'dock', scroll: { offset: 0, bodyRows: 60 }, view: {} },
} as const

type Call = { verb: string; args: string[]; stdin: string | null; answer: { exitCode: number; stdout: string; stderr: string } }
type Step = { kind: string; text: string; owner?: string }
type Record_ = { calls: Call[]; files: Record<string, string> }
type Frame = Record_ & { step: Step; see?: Step[]; draft: Record<string, unknown> | null; ended?: boolean; running?: Record_[] }

const keyOf = (verb: string, args: readonly string[], stdin: string | null | undefined) => JSON.stringify([verb, args, stdin ?? ''])
// A drawing's text as the host draws it: a hotkey's Button with its key before it, as `o: build it`.
const flat = (x: any): string => (typeof x === 'string' ? x
  : (x?.props?.hotkey ? `${x.props.hotkey}: ` : '') + (x.children ?? []).map(flat).join('') + (x.props?.label && !x.children?.length ? x.props.label : ''))
const linesOf = (tree: any): string[] => (tree.children ?? []).flatMap((child: any) =>
  child?.props?.flexWrap === 'wrap' ? [barLine(child, flat) ?? ` ${flat(child)}`] : (rowLines(child, flat) ?? flat(child).split('\n')))
// A text as a storyboard holds it: each line without the spaces at its end, and no blank line.
const trimmed = (text: string) => text.split('\n').map(l => l.trimEnd()).filter(Boolean).join('\n')
// What a storyboard's step says, as a pattern: word for word, a name in braces standing for any words. A command's
// answer is one paragraph the host wraps at its own width, so there every run of spaces and line ends is one space.
const flowed = (text: string) => text.replace(/\s+/g, ' ').trim()
// A name that ends «where any» stands for any words or none, with the « · » before it, as tests/journey.py has it.
const escaped = (p: string) => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const says = (said: string, shown: string, flow = false) => {
  let pattern = ''
  for (const p of (flow ? flowed : trimmed)(said).split(/(\{[^{}]+\})/)) {
    if (p.startsWith('{') && p.endsWith('where any}') && pattern.endsWith(escaped(' · '))) pattern = `${pattern.slice(0, -escaped(' · ').length)}(?:${escaped(' · ')}.+?)?`
    else pattern += p.startsWith('{') ? '.+?' : escaped(p)
  }
  return new RegExp(`^${pattern}$`, 's').test((flow ? flowed : trimmed)(shown))
}

type Journey = { pending: boolean; faults: string[]; frames: Frame[] }
// What the session was told that only the band holds, by the step that says it: held against what the session was told
// in the frame, the texts the band submitted and the context the classic prompt event added to them, never shown.
const TOLD: Record<string, (told: string[]) => boolean> = {
  "is told the change once, about the row of the person's words": told =>
    told.filter(text => text.includes(`${LABELS.change} `) && text.includes(` ${LABELS.row} “`) && text.includes(LABELS.yourWords))
      .length === 1,
}

for (const [name, journey] of Object.entries(JOURNEYS as Record<string, Journey>)) {
  const frames = journey.frames
  // A journey still pending waits for the calls that turn it: it must fail, in the hooks' half or here, and once it
  // passes it is taken off pending.
  test(`the band through the journey ${name} asks what the record holds and draws what its storyboard says${journey.pending ? ', and fails while pending' : ''}`, async ($, on) => {
    let at = 0
    let running = -1 // while a run of the turn's end goes on: the band answered from that run of the frame's `running`
    const now = (): Record_ => (running >= 0 ? frames[at]!.running![running]! : frames[at]!)
    const written: Record<string, string> = {}
    const owed = new Map<string, number>() // each write or look the record holds, by frame and key, still to be asked
    const unasked: string[] = []
    const submitted: string[] = []
    const logged: string[] = [] // the transcript's lines, where the kit has no place for a row
    const added: string[] = [] // what the classic prompt event added for the session alone
    const queue = (k: number) => {
      const held = new Map<string, Call[]>()
      for (const call of frames[k]!.calls) held.set(keyOf(call.verb, call.args, call.stdin), [...(held.get(keyOf(call.verb, call.args, call.stdin)) ?? []), call])
      return held
    }
    const queues = frames.map((_, k) => queue(k))
    const runs = frames.map(frame => (frame.running ?? []).map(run => new Map<string, Call[]>(run.calls.map(c => [keyOf(c.verb, c.args, c.stdin), [c]]))))
    frames.forEach((frame, k) => frame.calls.filter(c => !READS.includes(c.verb)).forEach(c => {
      const key = `${k} ${keyOf(c.verb, c.args, c.stdin)}`
      owed.set(key, (owed.get(key) ?? 0) + 1)
    }))
    on('fs.read', (_: unknown, e: { path: string }) => {
      const text = written[e.path] ?? now().files[e.path]
      return text === undefined ? { deny: 'ENOENT' } : { value: text }
    })
    on('fs.write', (_: unknown, e: { path: string; text: string }) => {
      written[e.path] = e.text
      return { value: undefined }
    })
    on('process.hookEnv', () => ({ value: { CLAUDE_PLUGIN_DATA: DATA, CLAUDE_PROJECT_DIR: ROOT } }))
    on('process.run', (_: unknown, e: { argv: readonly string[]; init?: { stdin?: string } }) => {
      const argv = e.argv[0] === 'bash' ? e.argv.slice(1) : e.argv
      const [, verb = '', ...asked] = argv
      const args = asked.at(-2) === '--until' ? asked.slice(0, -2) : asked // the time an OK has, by the band's own clock
      const key = keyOf(verb, args, e.init?.stdin)
      const held = (running >= 0 ? runs[at]![running]! : queues[at]!).get(key) ?? []
      const call = held.length > 1 ? held.shift() : held[0]
      if (!call) {
        unasked.push(`frame ${at}: ${key}`)
        return { value: { exitCode: 9, stdout: '', stderr: 'not in the record' } } as any
      }
      const due = `${at} ${key}`
      if (owed.get(due)) owed.set(due, owed.get(due)! - 1)
      return { value: call.answer } as any
    })
    const stored = new Map<string, unknown>()
    on('store.get', (_: unknown, e: { key: string }) => ({ value: stored.get(e.key) }))
    on('store.set', (_: unknown, e: { key: string; value: unknown }) => {
      stored.set(e.key, e.value)
      return { value: undefined }
    })
    on('session.root', () => ({ value: ROOT }))
    on('session.id', () => ({ value: SESSION }))
    on('tool.register', (_: unknown, e: { name: string }) => ({ value: { tool: `mcp__frame-loop__${e.name}` } }))
    on('command.register', (_: unknown, e: { name: string }) => ({ value: { command: e.name } }))
    let up = false
    on('ui.open', () => ((up = true), { value: { isPlaced: true } }))
    on('ui.close', () => ((up = false), { value: undefined }))
    on('ui.panes', () => ({ value: up ? [{ id: 'picker', title: 'frame-loop · pick', isShown: true, isFocused: true, isPlaced: true }] : [] }))
    on('ui.focus', { plugin: '*' }, (_: unknown, e: any) => (e.origin === undefined ? { value: {} } : {}) as any)
    on('ui.scroll', (_: unknown, e: any) => (e.origin === undefined ? { value: {} } : {}) as any)
    on('ui.log', (_: unknown, e: { text: string; to?: string }) => {
      if (e.to !== 'debug') logged.push(e.text)
      return { value: undefined }
    })
    on('prompt.submit', (_: unknown, e: { text: string; context?: readonly string[] }) => {
      submitted.push(e.text)
      return { text: e.text, ...(e.context ? { context: e.context } : {}) }
    })
    on('turn.complete', (_: unknown, e: { answer: string }) => ({ text: e.answer }))
    on('session.start', (_: unknown, e: { cwd: string }) => ({ cwd: e.cwd }))
    on('classic.SessionStart', () => ({}))
    on('classic.Stop', () => ({}))
    on('classic.UserPromptSubmit', () => ({}))
    on('ui.render', ($: any, e: any) => {
      const { Text } = $.ui.resolve(e)
      return <Text>engine</Text>
    })
    const clock = mock.clock(on, { now: 1000 * 1000 }) // where the record's runs began: tests/journey.py BEGAN
    const drawn = async (target: any) => {
      const ui = await $.ui.mount({ ...target, surface: 'terminal' })
      const lines = linesOf(await ui.drawn()).filter(l => l !== 'engine')
      await ui.unmount()
      return lines.join('\n')
    }
    const misses: string[] = []
    let was = await drawn(BAND)
    let line = false // the line under a row, opened by enter, takes the next words typed as their change
    // The picker's stops in order, and the one under the cursor, as the pane draws them.
    const stops = async () => {
      const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
      const buttons = (await ui.findAll({ type: 'Button' })).filter((b: any) => !String(b.key).startsWith('key-') && b.key !== 'head')
      await ui.unmount()
      return { keys: buttons.map((b: any) => String(b.key)), at: buttons.findIndex((b: any) => b.props.autoFocus) }
    }
    const press = async (key: string) => {
      const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
      await ui.press({ key })
      await ui.unmount()
    }
    for (const [k, frame] of frames.entries()) {
      at = k
      const shown: string[] = []
      let answered = '' // a command's answer, a paragraph the host wraps
      const before = submitted.length
      const loggedBefore = logged.length
      const addedBefore = added.length
      const { kind, text } = frame.step
      try { // a step the band cannot take is a miss of its frame, as a line it does not draw is
      if (kind === 'start') {
        await $.session.start({ cwd: ROOT, surface: 'terminal', isInteractive: true })
        await ($ as any).classic.SessionStart({ hook_event_name: 'SessionStart', session_id: SESSION, cwd: ROOT, source: 'startup' })
      } else if (kind === 'you type' && text.startsWith('/frame-loop')) {
        const args = text.split(' ').slice(1).join(' ')
        const done = await $.command.run({ command: 'frame-loop', args, origin: { kind: 'composer' }, presentation: { isFullscreen: false, columns: 100 } } as any)
        answered = `${LABELS.name}: ${done.text ?? ''}` // as the real host shows it: the command's name before its answer
      } else if (kind === 'you type' && line) { // their change, typed in the line and sent
        const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
        await ui.input({ key: INPUT, text, kind: 'change' })
        await ui.input({ key: INPUT, text })
        await ui.unmount()
        // the engine raises the classic prompt event for the words the band submitted: what it adds is the session's alone
        const raised = await $.classic.UserPromptSubmit({ hook_event_name: 'UserPromptSubmit', prompt: text } as any)
        added.push(...((raised as { additionalContext?: string[] }).additionalContext ?? []))
        line = false
      } else if (kind === 'you type') {
        await $.prompt.submit({ text, wait: false, origin: { kind: 'composer' } } as any)
      } else if (kind === 'you press' && text === 'tab') { // the host's ring onto the next stop
        const { keys, at: k } = await stops()
        const next = keys[(k + 1) % keys.length]
        await $.ui.focus({ component: 'Pane', requestId: 'picker', element: next, plugin: 'frame-loop', origin: { kind: 'person' } } as any)
      } else if (kind === 'you press' && text === 'enter') {
        const { keys, at: k } = await stops()
        await press(keys[k]!)
        line = true
      } else if (kind === 'you press' && /^[1-4]$/.test(text)) { // a group, by its digit
        await press(`group-${GROUPS[Number(text) - 1]}`)
      } else if (kind === 'you press') {
        await press(`key-${text}`)
      } else if (frame.draft) {
        const { asked: _asked, laid: _laid, ...fields } = frame.draft
        await $.tool.call({ tool: TOOL, ...fields } as any) // its result is the session's, hidden from the transcript
        const sent = JSON.parse(written[`${DATA}/drafts/${SESSION}.json`] ?? 'null')
        expect(sent, `frame ${k}: the band sent ${JSON.stringify(sent)}`).toEqual(frame.draft) // the band sent what the Python half sent
      }
      } catch (error) {
        misses.push(`frame ${k} (${text}): the band could not: ${String(error).split('\n')[0]}`)
        break
      }
      await clock.settle()
      if (up) shown.push(await drawn(PANE))
      shown.push(...submitted.slice(before))
      shown.push(await drawn(BAND))
      if (frame.ended) {
        await ($ as any).classic.Stop({ hook_event_name: 'Stop', session_id: SESSION, cwd: ROOT, stop_hook_active: false })
        for (const [j] of (frame.running ?? []).entries()) { // the band through each run of the turn's end, in order
          running = j
          await clock.advance(1000)
          shown.push(await drawn(BAND))
        }
        running = -1
        await $.turn.complete({ answer: 'Done.', durationMs: 5, isAborted: false, turnId: `t${k}`, reason: 'answer' } as any)
      }
      await clock.advance(1000) // the band's clock: the live file read, and `line` asked where it changed
      const rest = await drawn(BAND)
      if (up) shown.push(await drawn(PANE)) // what the picker asks by itself, once the turn has ended
      shown.push(...logged.slice(loggedBefore))
      for (const step of frame.see ?? []) {
        if (step.owner === 'told' && !TOLD[step.text]?.([...submitted.slice(before), ...added.slice(addedBefore)])) misses.push(`frame ${k}: the session ${step.text}: not so in what it was told`)
        if (step.owner === 'nothing' && rest !== was) misses.push(`frame ${k} (${text}): nothing new, but the band went from\n${was}\nto\n${rest}`)
        if (step.owner !== 'band') continue
        const against = step.kind === 'at rest' ? [rest] : [...shown, rest]
        if (!against.some(each => says(step.text, each)) && !(answered && says(step.text, answered, true))) misses.push(`frame ${k} (${text || 'start'}) ${step.kind}:\n${step.text}\nthe band showed:\n${[answered, ...against].filter(Boolean).join('\n--\n')}`)
      }
      was = rest
    }
    const left = [...owed].filter(([, n]) => n > 0).map(([key]) => key)
    if (journey.pending) {
      expect([...journey.faults, ...unasked, ...left, ...misses].length).toBeGreaterThan(0) // passes now: take it off pending
      return
    }
    expect({ unasked, left, misses }).toEqual({ unasked: [], left: [], misses: [] })
  })
}
