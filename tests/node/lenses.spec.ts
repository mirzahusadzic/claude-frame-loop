// The tab of lenses: what a review looks for, ticked with the plan. Plain data: no host.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { approveArgs, shownOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { paneKey } from '../../hooks/band/picker'
import type { Event } from '../../hooks/band/picker'
import { footerText, groupRows, groupsOf, plain, screen, stopsOf } from '../../hooks/band/view'
import type { Lens, Open } from '../../types'
import { opened, PIECES_FILE, proposed, QUIET_FILE, run } from './fixtures'

const OFFERED: Lens[] = [
  { name: 'scope', asks: 'Reviews each change against the plan you approved', on: true },
  { name: 'security', asks: 'Looks for unauthorized access and exposed secrets or personal data', on: false },
  { name: 'failures', asks: 'Looks for data loss caused by errors, interruptions or upgrades', on: false },
]
const plan = (raw = QUIET_FILE, lenses = OFFERED): Event => ({ ...proposed(raw), lenses } as Event)
const tab = (events: Event[] = [], raw = QUIET_FILE) => run([plan(raw), { type: 'group', to: 'lenses' }, ...events]).state
const down: Event = { type: 'move', by: 1 }
const drawn = (o: Open, width = 100) => plain(screen(o, width, '/home/a/shop', '', false, true))
const on = (o: Open) => (o.lenses ?? []).filter(l => l.on).map(l => l.name)

test('the tab stands last, counts what is ticked, and gives each lens with its question', () => {
  const o = tab().open!
  assert.deepEqual(groupsOf(o).at(-1), 'lenses')
  const lines = drawn(o)
  assert.ok(lines.some(l => l.includes(`${groupsOf(o).length}: Lenses 1`)), lines.join('\n'))
  const rows = lines.filter(l => l.includes(LABELS.ticked) || l.includes(LABELS.unticked))
  assert.deepEqual(rows.map(l => l.trimEnd()), [
    ` ${LABELS.cursor} [x] Scope      Reviews each change against the plan you approved`,
    '   [ ] Security   Looks for unauthorized access and exposed secrets or personal data',
    '   [ ] Failures   Looks for data loss caused by errors, interruptions or upgrades',
  ])
  assert.ok(lines.some(l => l.includes('1 model call for each finished step')))
})

test('space ticks and unticks the lens under the cursor, and enter does the same', () => {
  const security = tab([down, { type: 'tick' }])
  assert.deepEqual(on(security.open!), ['scope', 'security'])
  assert.ok(drawn(security.open!).some(l => l.includes('Lenses 2')))
  assert.deepEqual(paneKey(security, ' '), { type: 'tick' })
  assert.deepEqual(paneKey(security, 'space'), { type: 'tick' })
  assert.deepEqual(on(run([{ type: 'tick' }], security).state.open!), ['scope'])
  const pressed = run([{ type: 'press', stop: 'l2' }], security).state.open!
  assert.deepEqual([on(pressed), pressed.changing, pressed.cursor], [['scope', 'security', 'failures'], '', 'l2'])
})

test('Scope comes off once another lens is ticked, and the last tick stays with why', () => {
  const alone = tab([{ type: 'tick' }]).open!
  assert.deepEqual(on(alone), ['scope'])
  assert.ok(drawn(alone).some(l => l.trim() === LABELS.lastLens))
  const held = run([{ type: 'focus', stop: 'l0' }], tab([{ type: 'tick' }])).state.open!
  assert.equal(held.lastLens, true) // the ring drawn on the same row again takes nothing from the screen
  assert.equal(run([down], tab([{ type: 'tick' }])).state.open!.lastLens, false)
  const off = tab([down, { type: 'tick' }, { type: 'move', by: -1 }, { type: 'tick' }]).open!
  assert.deepEqual(on(off), ['security'])
  assert.ok(!drawn(off).some(l => l.trim() === LABELS.lastLens))
})

test('a lens takes no yes, no no and no words, and never keeps OK waiting', () => {
  const at = tab([down])
  assert.equal(run([{ type: 'no' }, { type: 'yes' }, { type: 'details' }], at).state.open!.declined ?? undefined, undefined)
  assert.equal(footerText(screen(at.open!, 100, '/home/a/shop', '', false, true).foot).startsWith(`${LABELS.keys.space}: ${LABELS.keys.tick}`), true)
  assert.ok(stopsOf(at.open!).includes('ok')) // nothing asked, so OK stands under the lenses too
  assert.ok(!stopsOf(tab([], PIECES_FILE).open!).includes('ok')) // its questions stand first
  assert.deepEqual(groupRows(at.open!, 'decide').map(r => r.lens).filter(Boolean), [])
})

test('OK gives the ticks to the person\'s own hand, and a plan that offers none gives none', () => {
  const { open } = tab([down, { type: 'tick' }])
  assert.deepEqual(approveArgs(open!).slice(-2), ['--lenses', 'scope,security'])
  assert.ok(!approveArgs(opened(QUIET_FILE)).includes('--lenses'))
  assert.ok(!groupsOf(opened(QUIET_FILE)).includes('lenses'))
})

test('the ticks stay as the person left them where the plan is shown again or another takes its place', () => {
  const ticked = tab([down, { type: 'tick' }])
  const again = run([{ ...plan(), type: 'reshown', id: QUIET_FILE.id } as Event], ticked).state
  assert.deepEqual(on(again.open!), ['scope', 'security'])
  const next = run([plan({ ...QUIET_FILE, id: 'p10' })], ticked).state
  assert.deepEqual([next.open!.id, on(next.open!)], ['p10', ['scope', 'security']])
  const gone = run([plan({ ...QUIET_FILE, id: 'p10' }, [OFFERED[0]!, OFFERED[2]!])], tab([down, { type: 'tick' }, { type: 'move', by: -1 }, { type: 'tick' }])).state
  assert.deepEqual(on(gone.open!), ['scope']) // the one lens ticked is offered no more: never a plan with none
})

const PAPERS: Lens = { name: 'documents', asks: 'Lets the lenses read changed documents as well', on: false, note: 'nothing else reads a document here' }
test('the tick for documents stands last with what to know of it, and is no lens', () => {
  const at = run([plan(QUIET_FILE, [...OFFERED, PAPERS]), { type: 'group', to: 'lenses' }]).state
  const lines = drawn(at.open!)
  const last = lines.findIndex(l => l.includes('[ ] Documents'))
  assert.ok(last > lines.findIndex(l => l.includes('Failures')))
  assert.ok(lines[last + 1]!.includes(PAPERS.note!), lines.join('\n'))
  const ticked = run([{ type: 'press', stop: 'l3' }], at).state
  assert.deepEqual(on(ticked.open!), ['scope', 'documents'])
  assert.ok(drawn(ticked.open!).some(l => l.includes('Lenses 1')), 'it is not counted')
  assert.deepEqual(approveArgs(ticked.open!).slice(-2), ['--lenses', 'scope,documents'])
  const alone = run([{ type: 'press', stop: 'l0' }], ticked).state.open! // the last lens stays, whatever stands beside it
  assert.deepEqual([on(alone), alone.lastLens], [['scope', 'documents'], true])
})

test('space is the tab\'s alone: anywhere else it is a word begun at the prompt', () => {
  const work = run([{ type: 'group', to: 'work' }], tab()).state
  assert.equal(paneKey(work, ' '), null)
  assert.deepEqual(paneKey(work, String(groupsOf(work.open!).length)), { type: 'group', to: 'lenses' })
})

test('what show answers of the lenses is read whole, and anything else is left out', () => {
  const show = (lenses: unknown) => shownOf({ exitCode: 0, stdout: JSON.stringify({ proposal: QUIET_FILE, shown: 'a', check: 'on', lenses }), stderr: '' }, QUIET_FILE.id)
  assert.deepEqual(show([...OFFERED, PAPERS])?.lenses, [...OFFERED, PAPERS])
  assert.deepEqual(show([{ name: 3 }, null, { name: 'scope', asks: 'a', on: 'yes' }])?.lenses, [{ name: 'scope', asks: 'a', on: false }])
  assert.deepEqual(show(undefined)?.lenses, [])
})

test('a narrow pane wraps a question under itself and cuts nothing', () => {
  const lines = screen(tab().open!, 40, '/home/a/shop', '', false, true).lines.filter(l => ['row', 'lens'].includes(l.kind))
    .map(l => l.segs.map(x => x.text).join('')) // the bar and the keys are laid out by the host
  assert.ok(lines.every(l => l.length <= 40), lines.join('\n'))
  assert.ok(lines.join(' ').replace(/\s+/g, ' ').includes('Reviews each change against the plan you approved'))
})
