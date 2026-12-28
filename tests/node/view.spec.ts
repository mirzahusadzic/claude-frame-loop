// What the picker shows in its pane, as the settled screen: drawn as plain text, and read with every tone taken away.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { cells } from '../../hooks/band/cells'
import { shownOf } from '../../hooks/band/frameloop'
import { LABELS, many } from '../../hooks/band/labels'
import { answersTold, paneKey, step } from '../../hooks/band/picker'
import { closingOf, filesIn, fit, footerText, footPieces, groupRows, heightOf, pathIn, helpLines, isOffered, MAX_WIDTH, pageTo, paneScreen, plain, rowsOf, screen, shown, stopsOf, withAsk } from '../../hooks/band/view'
import type { Screen } from '../../hooks/band/view'
import type { Open } from '../../types'
import { AMEND_FILE, opened, PIECES_FILE, proposed, QUIET_FILE, run, WORDED_FILE } from './fixtures'

const at = (o: Open, ...events: Parameters<typeof step>[1][]) => {
  const s = run(events, { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open
  assert.ok(s)
  return s
}
// The picker as the pane draws it, the pane holding the keyboard unless `focused` is false.
const drawn = (o: Open, width = 78, focused = true) => plain(screen(o, width, 'notes', '', false, focused))
const foot = (o: Open, focused = true) => footerText(screen(o, 78, 'notes', '', false, focused).foot)
const TABS = LABELS.keys.groups.replace('{n}', '3') // Decide, Work and Checks: Found holds nothing
const KEYS_TAIL = `${TABS}: ${LABELS.keys.groupsMeans} · h: help · esc: ${LABELS.keys.close}`
// The group shown, as 1 to 4 show it.
const group = (o: Open, to: 'decide' | 'work' | 'found' | 'checks') => at(o, { type: 'group', to })
// The bar of the groups as drawn, set apart from the header; and the tab of it that stands on a background, the one shown.
const bar = (o: Open, width = 78) => drawn(o, width)[2] ?? ''
const lit = (o: Open) => screen(o, 78, 'notes', '', false, true).lines.flatMap(l => l.segs).filter(x => x.tone === 'tab').map(x => x.text.trim())
// The lines of the list that carry its rule: each row, question, detail and line typed, never a heading.
const ruled = (o: Open, width = 78) => {
  const sc = screen(o, width, 'notes', '', false, true)
  const text = plain(sc)
  return sc.lines.flatMap((l, i) => (['row', 'note', 'detail', 'input', 'typed', 'found'].includes(l.kind) ? [text[i]!] : []))
}
// The plan: three questions under review, 1a, 1b and 3, as c2p0, c2p2 and c4.
const PLAN = PIECES_FILE
const HEAD = ` ${LABELS.name} · notes`
// The plan with one row's words changed, as the session laid it out.
const worded = (n: number, words: string) => ({ ...PLAN, items: PLAN.items.map((it, k) => (k === n ? { ...it, words } : it)) })
// The plan with one part's question changed.
const asking = (part: number, ask: string) => {
  const raw = JSON.parse(JSON.stringify(PLAN))
  raw.items[2].ledger.parts[part].ask = ask
  return raw
}

test('the plan in the pane: Decide first, with what to answer and OK; then Work, its tasks and pieces; then Checks', () => {
  assert.deepEqual(drawn(opened(PLAN)), [
    HEAD,
    '',
    '  1: Decide 3   2: Work 3   3: Checks 2 ', // one order, the mark on the group shown; Found holds nothing, so is left out and Checks takes 3
    '',
    ' To answer',
    ' ❯ 1a  Tags match exactly. OK?                                       │ Review', // the names in one column
    '   1b  Extra: add prints the tags it kept. Keep it?                  │ Review',
    '   3   Extra: The README names every command. Keep it?               │ Review',
    '',
    '   OK, build it · 3 left to answer',
    '',
    ` y: yes · n: no · enter: change · ${KEYS_TAIL}`,
  ])
  assert.deepEqual(drawn(group(opened(PLAN), 'work')), [
    HEAD,
    '',
    '  1: Decide 3   2: Work 3   3: Checks 2 ',
    '',
    ' I\'d build                                                           │ Check', // the table's head on Work alone
    '   1  add takes one or more --tag options.                           │',
    '        add stores the tags given.                                   │',
    '   2  delete removes a note by its number.                           │',
    '        delete removes the note --list shows as n.                   │',
    ' ❯ 3  Extra: The README names every command. Keep it?                │ Review', // a row that asks, here as in Decide
    '',
    ' y: yes · n: no · enter: change · d: details · h: help · esc: close', // one row has no room for the digits, which the bar shows
  ])
  assert.deepEqual(drawn(group(opened(PLAN), 'checks')), [
    HEAD,
    '',
    '  1: Decide 3   2: Work 3   3: Checks 2 ',
    '',
    ' Checks',
    ' ❯ The tag tests pass.', // asking nothing: no rule, no status
    '   .gitignore stays as it is.',
    '',
    ` n: no · enter: ${LABELS.keys.change} · d: details · ${KEYS_TAIL}`, // a check takes a no too
  ])
})

// A revision as `show` answers it, read back: the checks its plan held before, and the tasks and commands it adds,
// revises and carries.
type Counts = { new: [number, number]; revised: [number, number]; carried: [number, number] }
const NONE: Counts = { new: [0, 0], revised: [0, 0], carried: [0, 0] }
const revised = (o: Open, before: unknown[], counts: Counts = NONE): Open => ({ ...o, revision: { before, counts } } as Open)

test('a revised check shows what it replaces, and a check the revision keeps as it was says Kept', () => {
  const o = revised(opened(PLAN), [
    { words: 'The tag tests pass.', detail: 'python3 -m unittest test_notes', byCommand: true, piece: 'add stores the tags given.' },
    { words: '.gitignore stays as it is.', detail: '.gitignore', byCommand: false, piece: '' },
  ])
  assert.deepEqual(drawn(group(o, 'checks')).slice(4, 9), [
    ' Checks',
    ' ❯ The tag tests pass.',
    '     ↳ Replaces python3 -m unittest test_notes', // the old check, beside the new one under d
    '   .gitignore stays as it is.',
    '     ↳ Kept',
  ])
  // a check the plan did not hold before, as every check of a new plan, is marked neither way
  assert.deepEqual(drawn(group(opened(PLAN), 'checks')).slice(5, 7), [' ❯ The tag tests pass.', '   .gitignore stays as it is.'])
})

test('of two checks in the same words, each is marked by what it runs itself', () => {
  const said = { words: 'The tag tests pass.', piece: 'add stores the tags given.' }
  const marks = (before: string[], now: string[]) => {
    const o = revised(
      opened({ ...PLAN, holds: now.map(command => ({ ...said, command })) }),
      before.map(detail => ({ ...said, detail, byCommand: true })),
    )
    return drawn(group(o, 'checks')).filter(l => l.includes('↳')).map(l => l.trim())
  }
  assert.deepEqual(marks(['true', 'test -f a'], ['true', 'test -f a']), ['↳ Kept', '↳ Kept'])
  assert.deepEqual(marks(['true', 'test -f a'], ['true', 'test -s a']), ['↳ Kept', '↳ Replaces test -f a'])
  assert.deepEqual(marks(['true', 'test -f a'], ['test -s a', 'test -s b']), ['↳ Replaces true', '↳ Replaces test -f a'])
  assert.deepEqual(marks(['true'], ['true', 'test -s a']), ['↳ Kept']) // the second is new, and marked neither way
})

test('the header counts nothing of a revision, which stands beside why the plan is back', () => {
  const o = revised(opened({ ...PLAN, reason: { words: 'The order was wrong.', about: 'x' } }), [], { new: [1, 1], revised: [1, 0], carried: [2, 3] })
  assert.equal(drawn(o)[0], HEAD)
  assert.ok(drawn(o, 110)[4]!.endsWith('  1 task and 1 command added · 1 task revised · 2 tasks and 3 commands kept'), drawn(o, 110)[4])
})

test('with the check off the picker opens at once, says so, judges no row, and offers OK once each question is answered', () => {
  const o = opened(PLAN, 'off')
  const lines = drawn(o)
  assert.equal(lines[0], `${HEAD} · ${LABELS.checkOff}`)
  assert.ok(!lines.some(l => /│ Clear$/.test(l)), lines.join('\n'))
  assert.equal(isOffered(at(o, { type: 'yes' }, { type: 'yes' }, { type: 'yes' })), true)
})

test('o is a key whenever the picker holds the keys, though the last line draws it only once OK is offered', () => {
  const o = opened(PLAN)
  assert.ok(rowsOf(o).some(r => r.status === 'Review'))
  const keys = (x: Open) => paneScreen(x, 81, 40, 'notes', '', false, true).foot.keys.map(k => k.key)
  assert.ok(!keys(o).includes('o')) // not drawn while rows wait, as no key is drawn that builds nothing
  const pressed = { open: o, waiting: [], told: [], ever: true, closing: '' }
  assert.deepEqual(paneKey(pressed, 'o'), { type: 'approve' }) // taken all the same, never left to the host's prompt
  assert.deepEqual(step(pressed, paneKey(pressed, 'o')!), { state: pressed, effects: [] }) // and builds nothing: OK says how many rows are left
  const answered = at(o, ...rowsOf(o).filter(r => r.status === 'Review').map(() => ({ type: 'yes' as const })))
  assert.ok(keys(answered).includes('o')) // drawn once OK is offered
})

test('OK says how many rows are left to answer, counts them down, and says none once none is', () => {
  const o = opened(PLAN)
  const left = rowsOf(o).filter(r => r.status === 'Review').length
  assert.ok(left > 1)
  const line = (n: number) => `   ${LABELS.ok}${LABELS.okLeft.replace('{n}', String(n))}`
  assert.ok(drawn(o).includes(line(left)), drawn(o).join('\n'))
  const pressed = at(o, { type: 'press', stop: 'ok' })
  assert.equal(pressed.writing, false) // nothing built while rows are to answer
  assert.ok(drawn(at(pressed, { type: 'yes' })).includes(line(left - 1)))
  const answered = at(pressed, ...Array.from({ length: left }, () => ({ type: 'yes' as const })))
  assert.equal(isOffered(answered), true)
  assert.ok(drawn(answered).includes(` ${LABELS.cursor} ${LABELS.ok}`), drawn(answered).join('\n'))
})

test('switched on by the person, with no prompt yet to take it, the header says the check is on from the next prompt', () => {
  const head = (o: Open, onNext: boolean) => [
    plain(screen(o, 78, 'notes', '', false, true, false, onNext))[0],
    plain(paneScreen(o, 78, 4, 'notes', '', false, true, onNext))[0], // a pane too short for the whole: the same header
  ]
  const next = `${HEAD} · ${LABELS.checkNext}`
  assert.deepEqual(head(opened(PLAN, 'off'), true), [next, next])
  assert.deepEqual(head(opened(PLAN, 'off'), false), Array(2).fill(`${HEAD} · ${LABELS.checkOff}`))
  assert.deepEqual(head(opened(PLAN), true), Array(2).fill(HEAD)) // `show` read it on
})

test('the last line shows only the keys that act at the cursor, and all of them fit one row of 81 columns', () => {
  const off = opened(PLAN, 'off')
  assert.ok(/^n: no · enter: change · /.test(foot(at(group(off, 'work'), { type: 'focus', stop: 'c0' })))) // a task asks nothing, but takes a no
  const on = at(opened(PLAN), { type: 'focus', stop: 'c2p2' })
  assert.equal(rowsOf(on).find(r => r.id === 'c2p2')?.status, 'Review')
  assert.ok(/^y: yes · n: no · enter: change · /.test(foot(on)))
  assert.ok(foot(on).includes(`${TABS}: ${LABELS.keys.groupsMeans}`)) // Decide, Work and Checks
  // every key that may act at once, in one row of an 81-column terminal: on a row under review, and in Work once o
  // builds the plan, a piece's details there too (o and y never stand together)
  const answered = at(opened(PLAN), ...rowsOf(opened(PLAN)).filter(r => r.status === 'Review').flatMap(r => [{ type: 'go' as const, stop: r.id }, { type: 'yes' as const }]))
  const piece = rowsOf(answered).find(r => r.id.startsWith('w') && r.details.length)!
  for (const o of [on, at(group(answered, 'work'), { type: 'focus', stop: piece.id })]) {
    const sc = paneScreen(o, 81, 30, 'notes', '', false, true)
    const keys = footPieces(sc).join('')
    assert.ok(keys.length <= sc.width - 1, `${keys.length} of ${sc.width - 1}: ${keys}`)
  }
  assert.ok(footPieces(paneScreen(at(group(answered, 'work'), { type: 'focus', stop: piece.id }), 81, 30, 'notes', '', false, true)).join('').includes('o: build'))
})

test('n marks a row no, and the row shows No in its status column', () => {
  const o = opened(QUIET_FILE, 'off')
  const marked = at(o, { type: 'move', by: -1 }, { type: 'no' })
  const row = rowsOf(marked).find(r => r.id === marked.cursor)!
  assert.equal(row.status, 'No')
  const lines = drawn(marked)
  assert.ok(lines.some(l => l.includes(row.text.trim().slice(0, 24)) && l.trimEnd().endsWith(LABELS.no)), lines.join('\n'))
  assert.ok(lines.some(l => l.includes(LABELS.okDecline)), lines.join('\n')) // OK says it sends the noes back
  assert.ok(!drawn(o).some(l => l.includes(LABELS.okDecline))) // and builds, with none marked
  const check = at(group(opened(PLAN, 'off'), 'checks'), { type: 'no' }) // Checks has no status column: the no after the words
  const marked2 = groupRows(check).find(r => r.id === check.cursor)!
  assert.equal(marked2.status, 'No')
  assert.ok(drawn(check).some(l => l.trimEnd().endsWith(`${marked2.text.trim()} · ${LABELS.no}`)), drawn(check).join('\n'))
})

test('the keys tell n on a row, and y on a row marked no, within 81 columns, and the help tells n', () => {
  const o = at(opened(QUIET_FILE, 'off'), { type: 'move', by: -1 })
  const sc = paneScreen(o, 81, 30, 'notes', '', false, true)
  assert.ok(sc.foot.keys.some(k => k.key === 'n' && k.means === LABELS.no.toLowerCase() && k.hotkey === 'n'))
  assert.ok(footPieces(sc).join('').length <= sc.width - 1)
  const marked = paneScreen(at(o, { type: 'no' }), 81, 30, 'notes', '', false, true)
  assert.ok(marked.foot.keys.some(k => k.key === 'y'))
  assert.ok(!marked.foot.keys.some(k => k.key === 'n'))
  assert.ok(LABELS.help.some(line => line.startsWith('n  no: ')))
})

test('every task asks a review where the session worded it, and stands where it quotes the request', () => {
  const o = opened(WORDED_FILE, 'off')
  assert.equal(o.group, 'decide') // something to answer: Decide first, no bare OK
  const tasks = groupRows(o, 'decide').filter(r => /^c\d+$/.test(r.id))
  assert.equal(tasks.length, 2)
  for (const r of tasks) {
    assert.equal(r.status, 'Review')
    assert.ok(r.text.trimEnd().endsWith(LABELS.isOk), r.text)
  }
  const quoted = opened({ ...WORDED_FILE, ledger: { asked: 'add takes one or more --tag options. delete removes a note by its number.', items: [] } }, 'off')
  assert.deepEqual(groupRows(quoted, 'decide').filter(r => /^c\d+$/.test(r.id)), []) // the person's own words stand
  assert.deepEqual([quoted.group, quoted.cursor], ['work', 'ok'])
})

test('the footer names Enter when Enter on OK builds the plan', () => {
  const all = at(opened(PLAN), { type: 'yes' }, { type: 'yes' }, { type: 'yes' })
  assert.equal(all.cursor, 'ok')
  const sc = paneScreen(all, 81, 30, 'notes', '', false, true)
  assert.deepEqual(sc.foot.keys.slice(0, 2), [
    { key: 'o', means: LABELS.keys.build, hotkey: 'o' },
    { key: LABELS.keys.enter, means: LABELS.keys.build },
  ])
  assert.ok(footPieces(sc).join('').length <= 80)
})

test('the bar counts down what is left to answer, and the cursor goes to the next row under review, then to OK', () => {
  const o = opened(PLAN)
  assert.equal(o.cursor, 'c2p0') // the first row under review
  const one = at(o, { type: 'yes' })
  assert.equal(one.cursor, 'c2p2')
  assert.deepEqual([drawn(one)[0], bar(one)], [HEAD, '  1: Decide 2   2: Work 3   3: Checks 2 ']) // the header counts nothing
  assert.ok(drawn(one).includes('   1a  Tags match exactly. OK?                                       │ Yes'))
  const all = at(one, { type: 'yes' }, { type: 'yes' })
  assert.equal(all.cursor, 'ok')
  assert.equal(bar(all), '  1: Decide   2: Work 3   3: Checks 2 ') // nothing left: no number, no naught
  assert.equal(isOffered(all), true)
  assert.ok(foot(all).startsWith(`o: ${LABELS.keys.build}`), foot(all)) // on OK, o approves as it does everywhere it is offered
  assert.ok(foot(group(all, 'work')).includes(`o: ${LABELS.keys.build}`), foot(group(all, 'work'))) // and from any group
  assert.deepEqual([opened(QUIET_FILE).group, opened(QUIET_FILE).cursor], ['work', 'ok']) // none to answer: Work, OK under its tasks
})

test('the column rule never breaks: every line of the list carries it at one column, a wrapped row and its question too', () => {
  const long = asking(0, 'Tags match exactly, so a tag given as Work and one given as work are two tags, each listed apart. OK?')
  for (const o of [opened(PLAN), at(group(opened(PLAN), 'work'), { type: 'go', stop: 'w2' }, { type: 'details' }),
    opened(long), at(opened(long), { type: 'press' }), group(opened(long), 'work')]) {
    const lines = ruled(o)
    assert.ok(lines.length > 2)
    for (const line of lines) assert.equal(line.indexOf('│'), 69, line)
    if (o.group === 'work') assert.equal(drawn(o).find(l => l.endsWith(`│ ${LABELS.check}`))?.indexOf('│'), 69) // its heading too
  }
  const lines = drawn(opened(long))
  const row = lines.findIndex(l => l.includes('Tags match exactly, so'))
  assert.ok(lines[row]!.trimEnd().endsWith(LABELS.review), lines[row]) // the status word next to the row's first line
  const words = lines.slice(row, row + 3).map(l => l.split('│')[0]!.slice(1).trim()).join(' ').replace(/^❯?\s*1a\s+/, '')
  assert.ok(lines[row + 1]!.startsWith('       ') && words.startsWith('Tags match exactly, so a tag given as Work and one given as work are two tags'), lines.join('\n')) // whole, wrapped under its words, no …
  assert.ok(!lines.slice(3).join('\n').includes('…'))
})

test('a row wrapped at any width keeps the rule at one column: its later lines, set further in, wrap shorter', () => {
  const words = 'notes --list prints every saved note on a line of its own, numbered from 1 in the order they were added, and the ' +
    'number may be up to four digits wide so that a store of ten thousand notes still lines up in one straight column of plain text'
  const long = worded(1, words)
  for (let width = 40; width <= MAX_WIDTH; width++) {
    const column = drawn(group(opened(long), 'work'), width).find(l => l.includes('│ Check'))!.indexOf('│')
    for (const g of ['decide', 'work'] as const) {
      for (const line of ruled(group(opened(long), g), width)) assert.equal(line.indexOf('│'), column, `${width} ${g}: ${line}`)
    }
  }
})

test('at most MAX_WIDTH wide, at the left of a wide pane, so the status word stays near its row', () => {
  const lines = drawn(group(opened(PLAN), 'work'), 243)
  assert.equal(MAX_WIDTH, 110)
  for (const line of lines) assert.ok(line.length <= MAX_WIDTH, `${line.length}: ${line}`)
  assert.ok(lines.find(l => l.includes('│ Review'))!.indexOf('│') < MAX_WIDTH - 7)
})

test('compact: one blank line between two parts, never two, and none but the last in a pane too short for them', () => {
  for (const o of [opened(PLAN), opened(QUIET_FILE), opened(PLAN, 'off')]) {
    const lines = drawn(o)
    assert.ok(lines.every((l, i) => l || lines[i + 1]), lines.join('\n'))
    assert.equal(lines.at(-2), '')
    const short = plain(paneScreen(o, 78, 4, 'notes', '', false, true))
    assert.deepEqual([short.filter(l => l === '').length, short.at(-2)], [1, ''])
  }
})

test('nothing is told by colour alone: with every tone taken away, each state is still told by its words and glyphs', () => {
  const states: [string, Open][] = [
    ['under review', opened(PLAN)],
    ['answered', at(opened(PLAN), { type: 'yes' })],
    ['check off', opened(PLAN, 'off')],
    ['choosing', at(opened(PLAN), { type: 'press' })],
    ['changing', at(opened(PLAN), { type: 'press' }, { type: 'typed', text: 'match case' })],
  ]
  for (const [name, o] of states) {
    for (const focused of [true, false]) {
      const sc = screen(o, 78, 'notes', '', false, focused)
      const text = plain(sc)
      const rows = rowsOf(o)
      const left = rows.filter(r => r.status === 'Review').length
      const decide = new RegExp(`${LABELS.groups.decide}${left ? ` ${left}` : ''}(\\s{2}|$)`) // by its number, with the digit or without
      assert.ok(decide.test(text[2]!), `${name}: ${text[2]}`)
      for (const r of rows.filter(r => r.status)) { // Decide holds each row that asks
        const line = text.find(l => l.includes(r.text.replace(/^\s*\S+\s{2}/, '').slice(0, 20)))
        const word = { Review: LABELS.review, Yes: LABELS.yes, No: LABELS.no, '': '' }[r.status]
        assert.ok(line && (word ? line.trimEnd().endsWith(word) : !/(Review|Yes)$/.test(line.trimEnd())), `${name}: ${r.id} ${line}`)
        if (r.status === 'Review') assert.ok(r.text.trimEnd().endsWith('?'), name) // its words ask the question
      }
      // the cursor by its glyph, once, in the list; the tab shown by the heading under it; colour only on what words say
      assert.equal(text.join('\n').split(LABELS.cursor).length - 1, 1, name)
      assert.equal(text[4], ` ${LABELS.decideAsks}`)
      for (const line of sc.lines) {
        for (const seg of line.segs.filter(x => x.tone === 'accent')) {
          assert.ok(seg.text === LABELS.cursor || seg.text === LABELS.review, `${name}: "${seg.text}"`)
        }
      }
    }
  }
})

test('a plan laid out again for a mismatch says what brought it back', () => {
  const again = { ...PLAN, reason: { words: 'A review found the tags kept out of order.', about: 'add keeps every tag in order.' } }
  assert.deepEqual(drawn(opened(again)).slice(4, 7), [` ${LABELS.again}`, '   A review found the tags kept out of order.', ''])
  const long = 'A review found the tags kept out of order on a note saved before the change and opened again after it.'
  const lines = drawn(opened({ ...PLAN, reason: { words: long, about: 'add keeps every tag in order.' } }))
  assert.ok(lines.slice(5, 7).every(line => /^ {3}\S/.test(line)), lines.join('\n')) // each line of it under its first word
  assert.equal(lines.slice(5, 7).map(line => line.trim()).join(' '), long)
})

test('h lists every key, wrapped under its first word, and there is no key that closes the picker but esc', () => {
  const o = at(opened(PLAN), { type: 'help' })
  const sc = screen(o, 36, 'notes', '', false, true)
  const lines = drawn(o, 36)
  for (const key of ['↑ ↓,', 'pgup pgdn', 'y', 'enter', 'o', 'd', 'h', 'esc']) assert.ok(LABELS.help.some(h => h.startsWith(`${key} `)), key)
  const help = helpLines(sc)
  assert.ok(help.length > LABELS.help.length) // a long key line wraps
  for (const line of help) assert.ok(/^ \S/.test(line), line) // every line begins under the list's first word
  assert.equal(help.join(' ').replace(/\s+/g, ' ').trim(), LABELS.help.join(' ').replace(/\s+/g, ' ').trim())
  assert.deepEqual(lines.slice(-help.length - 1), [...help, ` ${LABELS.keys.help}: ${LABELS.keys.close} · ${LABELS.keys.esc}: ${LABELS.keys.close}`])
  assert.ok(!LABELS.help.some(h => h.startsWith('x ') || h.startsWith('? ')))
  assert.ok(footPieces(screen(opened(PLAN), 78, 'notes', '', false, true)).includes('h: help · ')) // a hotkey, not ?
  for (const state of [opened(PLAN), opened(PLAN, 'off')]) {
    assert.ok(!screen(state, 78, 'notes', '', false, true).foot.keys.some(k => k.key === 'x'))
  }
})

test('a row detail that wraps keeps its words under the first word', () => {
  const long = 'add stores every tag it is given in a file of its own before it answers the command that added the note.'
  const part = { id: 'IM9', layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [], words: long, check: { how: 'seen', words: long } }
  const one = { ...PLAN, items: [PLAN.items[0], { ...PLAN.items[2], ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [part] } }], holds: [] }
  const o = opened(one)
  const sc = screen({ ...o, group: 'work', details: 'w1' }, 40, 'notes', '', false, true) // a piece's part, under its details
  const details = sc.lines.filter(line => line.kind === 'detail')
  assert.ok(details.length > 1)
  const first = details[0]!.segs.filter(seg => seg.tone === 'dim')[0]!.text
  const under = first.indexOf('add') // the part's first word, past its mark
  assert.ok(under > 4, first)
  for (const line of details.slice(1)) {
    const words = line.segs.filter(seg => seg.tone === 'dim')
    assert.equal(words.length, 1)
    assert.ok(new RegExp(`^ {${under}}\\S`).test(words[0]!.text), line.segs.map(seg => seg.text).join(''))
  }
})

test('a line break or a control character in a proposal stays inside its own row', () => {
  const forged = `Counted.\n${LABELS.ok}\r\n\u001b[2J‮evil\u2028more`
  const o = opened({ ...PLAN, items: [{ ...PLAN.items[0], words: forged }], holds: [] }, 'off')
  assert.equal(rowsOf(o)[0]?.text, `1  Counted. ⏎ ${LABELS.ok} ⏎ �[2J�evil ⏎ more`)
  for (const line of drawn(o)) assert.doesNotMatch(line, /[\u0000-\u001f\u007f-\u009f\u2028\u2029‪-‮]/)
  assert.equal(shown('tab\there'), 'tab here')
})

test('the last line is always there: without the keyboard and with it; the header holds no hint', () => {
  const o = opened(PLAN)
  const without = drawn(o, 78, false)
  assert.equal(without[0], HEAD)
  assert.equal(without.at(-1), ` ${LABELS.hintAll} · ${LABELS.toAnswer} y: yes · n: no · enter: change`) // the keys they will have
  const given = drawn(o)
  assert.equal(given[0], without[0])
  assert.equal(given.at(-1), ` y: yes · n: no · enter: change · ${KEYS_TAIL}`)
  assert.ok(plain(screen(o, 78, 'notes', '', true)).at(-1)?.startsWith(` ${LABELS.sendsAll} · `)) // they typed in the prompt
})

test('enter on a row opens one line under it, dim while empty; its words wrap inside the table; esc goes back', () => {
  const o = opened(PLAN)
  assert.equal(foot(o), `y: yes · n: no · enter: ${LABELS.keys.change} · ${KEYS_TAIL}`) // no hint to write before the line opens
  const pressed = at(o, { type: 'press' })
  assert.deepEqual([pressed.changing, pressed.cursor], ['c2p0', 'c2p0'])
  const sc = screen(pressed, 78, 'notes', '', false, true)
  const lines = plain(sc)
  const row = lines.findIndex(l => l.includes('Tags match exactly'))
  assert.ok(lines[row]!.trimEnd().endsWith(LABELS.review), lines.join('\n')) // nothing answered or changed yet
  const input = sc.lines.findIndex(l => l.kind === 'input')
  assert.equal(lines[input], `     ${LABELS.inputHint}`.padEnd(69) + '│')
  assert.deepEqual([sc.lines[input - 1]?.kind, sc.lines[input]?.stop], ['row', 'c2p0']) // under its row, in its block
  assert.equal(sc.lines.filter(l => l.kind === 'input').length, 1) // one line, never two
  assert.equal(sc.lines.length, screen(o, 78, 'notes', '', false, true).lines.length + 1)
  assert.equal(lines.at(-1), ` enter: ${LABELS.keys.confirm} · esc: ${LABELS.keys.back}`)
  assert.ok(!lines.join('\n').toLowerCase().includes('type'), lines.join('\n')) // no letter is a hint before the line opens
  const typing = at(pressed, { type: 'typed', text: 'match them case and all' })
  assert.deepEqual([typing.cursor, typing.changing], ['c2p0', 'c2p0'])
  const typed = plain(screen(at(typing, { type: 'typed', text: 'match them case and all' }), 78, 'notes', '', false, true))
  assert.equal(typed[input], `     match them case and all`.padEnd(69) + '│')
  assert.ok(typed[row]!.trimEnd().endsWith(LABELS.review))
  assert.equal(typed.at(-1), ` enter: ${LABELS.keys.send} · esc: ${LABELS.keys.back}`)
  const longer = screen(at(typing, { type: 'typed', text: 'every tag is one word of at most twenty characters, and a longer one is refused with a message' }),
    78, 'notes', '', false, true)
  const long = plain(longer)
  const wrapped = long.slice(input, long.findIndex(l => l.includes('1b  ')))
  const kinds = longer.lines.slice(input, input + wrapped.length).map(l => l.kind)
  assert.deepEqual(kinds, [...kinds.slice(0, -1).map(() => 'typed'), 'input']) // whole above the field, the field last
  assert.ok(kinds.length > 2, kinds.join()) // the host's field cuts a longer line: the words are drawn whole above it
  assert.ok(wrapped.slice(0, -1).join(' ').replace(/[\s│]+/g, ' ').includes('refused with a message'), wrapped.join('\n')) // never cut
  assert.ok(wrapped.every(l => l.length === 70 && l.endsWith('│')), wrapped.join('\n')) // inside the table
  assert.equal(wrapped.at(-1), '     '.padEnd(69) + '│') // the field, one row
  for (const closed of [at(pressed, { type: 'back' }), at(typing, { type: 'back' }), at(pressed, { type: 'move', by: -1 }), at(typing, { type: 'move', by: 1 })]) {
    assert.equal(closed.changing, '')
    assert.ok(!screen(closed, 78, 'notes', '', false, true).lines.some(l => l.kind === 'input'))
  }
})

test('the empty line says enter closes on a row not under review', () => {
  const task = at(group(opened(PLAN), 'work'), { type: 'focus', stop: 'c0' }, { type: 'press', stop: 'c0' })
  const closing = screen(task, 78, 'notes', '', false, true)
  const closingText = plain(closing).join('\n')
  assert.deepEqual(closing.foot.keys[0], { key: LABELS.keys.enter, means: LABELS.keys.close })
  assert.ok(closingText.includes(LABELS.inputHint.replace(LABELS.keys.confirm, LABELS.keys.close)))
  assert.doesNotMatch(closingText, /enter to confirm|enter confirm/)
  const review = at(opened(PLAN), { type: 'press' })
  assert.deepEqual(screen(review, 78, 'notes', '', false, true).foot.keys[0], { key: LABELS.keys.enter, means: LABELS.keys.confirm })
  assert.ok(plain(screen(review, 78, 'notes', '', false, true)).join('\n').includes(LABELS.inputHint))
})

// One task, its piece asking twelve questions of eighteen parts, and a check: taller than a pane of a short terminal.
const MANY = { ...PLAN, id: 'p8', holds: [PLAN.holds[0]],
  items: [PLAN.items[0], { ...PLAN.items[2], ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }],
    parts: [...Array(18).keys()].map(k => ({ id: `IM${k}`, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed',
      rests: [], words: `part number ${k} of the list`, check: { how: 'person', words: 'q' }, ...(k % 3 ? { ask: `Shall I keep part ${k}? OK?` } : {}) })) } }] }
const shownIn = (sc: Screen, rows: number, top = 0) => {
  const win = fit(sc, rows, top)
  return { lines: plain({ ...sc, lines: win.lines }), top: win.top }
}
// The footer in the rows the host lays it out, each piece whole, as `view.footPieces` gives them.
const footRows = (sc: Screen): number => {
  const width = sc.width - 1
  let rows = 0
  let used = width
  for (const piece of footPieces(sc)) {
    const cellsIn = cells(piece)
    if (used + cellsIn <= width) used += cellsIn
    else {
      rows += Math.max(1, Math.ceil(cellsIn / width))
      used = cellsIn > width ? width : cellsIn
    }
  }
  return Math.max(1, rows)
}

test('the whole stands in the pane where it fits, nothing cut and nothing windowed', () => {
  const sc = paneScreen(opened(MANY), 78, 60, 'notes', '', false, true)
  assert.deepEqual(fit(sc, 60, 0).lines, sc.lines)
  assert.ok(!footerText(sc.foot).includes(LABELS.keys.page)) // no page to move by
})

test('taller than the pane: the header and the last line stay, the rest is windowed around the cursor, what is out of view counted', () => {
  const rows = 14
  let o = opened(MANY)
  const sc = paneScreen(o, 78, rows, 'notes', '', false, true)
  assert.ok(footerText(sc.foot).includes(` · ${LABELS.keys.page}: ${LABELS.keys.pageMeans} · `)) // the page keys, where there is a page to move by
  const first = shownIn(sc, rows)
  assert.ok(first.lines.length <= rows, first.lines.join('\n'))
  assert.deepEqual(first.lines.slice(0, 3), [HEAD, '  1: Decide 12   2: Work 1   3: Checks 1 ', ' To answer']) // all above the first under review
  assert.ok(first.lines.some(l => l.startsWith(` ${LABELS.cursor} 1a  Shall I keep part 1? OK?`)))
  assert.ok(new RegExp(`^ ${LABELS.below} \\d+ ${LABELS.more}$`).test(first.lines.at(-2) ?? ''), first.lines.at(-2) ?? '')
  assert.equal(first.lines.at(-1), ` ${footerText(sc.foot)}`)
  for (let k = 0; k < 9; k++) o = at(o, { type: 'move', by: 1 }) // down the list: the window follows, the header stays
  const later = shownIn(paneScreen(o, 78, rows, 'notes', '', false, true), rows, first.top)
  assert.deepEqual(later.lines.slice(0, 2), first.lines.slice(0, 2)) // the header and the bar stay
  assert.ok(later.lines.some(l => l.startsWith(` ${LABELS.cursor}`) && l.includes('Shall I keep part 14?')))
  assert.ok(new RegExp(`^ ${LABELS.above} \\d+ ${LABELS.more} · ${LABELS.below} \\d+ ${LABELS.more}$`).test(later.lines.at(-2) ?? ''), later.lines.at(-2) ?? '')
  const ok = shownIn(paneScreen(at(o, { type: 'focus', stop: 'ok' }), 78, rows, 'notes', '', false, true), rows, later.top)
  assert.ok(ok.lines.some(l => l.startsWith(` ${LABELS.cursor} ${LABELS.ok}`)))
  assert.ok(new RegExp(`^ ${LABELS.above} \\d+ ${LABELS.more}$`).test(ok.lines.at(-2) ?? ''), ok.lines.at(-2) ?? '')
})

test('page down and page up move the cursor a window’s room of lines, at least a stop, no further than either end', () => {
  const rows = 14
  const o = opened(MANY) // on the first question
  const sc = paneScreen(o, 78, rows, 'notes', '', false, true)
  const down = pageTo(sc, rows, 1)
  const at1 = sc.lines.findIndex(l => l.stop === 'c1p1')
  const room = rows - 2 - 1 - 1 // the header and the bar, the line of what is out of view, and the keys line, in one row at this width
  assert.ok(down.lines > 0 && down.lines <= room, String(down.lines))
  assert.equal(sc.lines.findIndex(l => l.stop === down.stop) - at1, down.lines)
  const next = sc.stops[sc.stops.indexOf(down.stop) + 1]!
  assert.ok(sc.lines.findIndex(l => l.stop === next) - at1 > room) // the furthest within the room
  const end = paneScreen(at(o, { type: 'focus', stop: 'ok' }), 78, rows, 'notes', '', false, true)
  assert.deepEqual(pageTo(end, rows, 1), { stop: 'ok', lines: 0 })
  assert.deepEqual(pageTo(sc, rows, -1), { stop: 'c1p1', lines: 0 }) // on the first stop: no further
  const second = paneScreen(at(o, { type: 'focus', stop: 'c1p2' }), 78, rows, 'notes', '', false, true)
  assert.equal(pageTo(second, rows, -1).stop, 'c1p1') // up from the second stop, the first
})

test('the keys line is counted as the pane lays it out: each piece whole, on the next row where this one has no room', () => {
  const o = opened(MANY)
  const sc = paneScreen(o, 60, 14, 'notes', '', false, true)
  assert.deepEqual(footPieces(sc), ['y: yes · ', 'n: no · ', 'enter: change · ', 'h: help · ', `esc: ${LABELS.keys.close}`])
  // in 59 cells after the margin one row; in 39 y, n and enter (32), then h and esc (20), whatever else would act
  assert.equal(heightOf(sc), sc.lines.length + 1)
  const narrow = paneScreen(o, 40, 14, 'notes', '', false, true)
  assert.equal(footerText(narrow.foot), footerText(sc.foot))
  assert.equal(footRows(narrow), 2)
  // at the widest, the page keys and the groups both in it, the keys line takes one row: every key fits
  assert.equal(heightOf(paneScreen(o, 110, 14, 'notes', '', false, true)) - paneScreen(o, 110, 14, 'notes', '', false, true).lines.length, 1)
  assert.ok(fit(sc, 14, 0).lines.length + 1 <= 14) // the window never draws past the pane, its wrapped rows counted
})

test('four, five and six rows draw only what the pane holds, the header and footer wrapping counted', () => {
  const o = opened(MANY)
  for (const width of [60, 78, 81]) {
    for (const rows of [4, 5, 6]) {
      const sc = paneScreen(o, width, rows, 'notes', '', false, true)
      const win = fit(sc, rows, 0)
      const head = win.lines.slice(0, sc.head).reduce((n, line) => {
        const text = line.segs.map(x => x.text).join('')
        return n + Math.max(1, Math.ceil(cells(text) / sc.width))
      }, 0)
      const drawn = head + win.lines.length - sc.head + footRows(sc)
      assert.ok(drawn <= rows, `${width} columns, ${rows} rows: ${drawn} drawn`)
    }
  }
})

test('a last line with no room for all lets whole keys go, the digits and then the page keys, and no more than it takes', () => {
  const o = opened(MANY)
  const at = (width: number) => footerText(paneScreen(o, width, 14, 'notes', '', false, true).foot).split(' · ')
  const acts = ['y: yes', 'n: no', 'enter: change']
  assert.deepEqual(at(100), [...acts, 'pgup pgdn: a page', '1–3: tabs', 'h: help', 'esc: close'])
  assert.deepEqual(at(81), [...acts, 'pgup pgdn: a page', 'h: help', 'esc: close'])
  assert.deepEqual(at(60), [...acts, 'h: help', 'esc: close'])
  assert.deepEqual(at(40), at(60)) // in two rows, where all of it would take three
})

test('no key of the last line stands without what it does, however narrow the pane', () => {
  const many = opened(MANY)
  const row = run([{ type: 'group', to: 'work' }, { type: 'focus', stop: 'c4' }],
    { open: opened(PIECES_FILE), waiting: [], told: [], ever: true, closing: '' }).state.open!
  for (const o of [many, row, at(many, { type: 'focus', stop: 'ok' })]) {
    for (let width = 30; width <= 110; width++) {
      const { keys } = paneScreen(o, width, 9, 'notes', '', false, true).foot
      assert.ok(keys.every(k => k.key && k.means), `${width}: ${footerText({ lead: '', keys })}`)
      assert.deepEqual(keys.slice(-2).map(k => k.key), ['h', LABELS.keys.esc]) // the way to the others, and the way out
    }
  }
})

test('a paged review row with details keeps every key that acts on the row on one 81-column line', () => {
  const o = run([{ type: 'group', to: 'work' }, { type: 'focus', stop: 'c4' }],
    { open: opened(PIECES_FILE), waiting: [], told: [], ever: true, closing: '' }).state.open!
  const sc = paneScreen(o, 81, 9, 'notes', '', false, true)
  assert.equal(footRows(sc), 1)
  assert.ok(cells(footPieces(sc).join('')) <= sc.width - 1)
  assert.ok(cells(` ${footerText(sc.foot)}`) <= sc.width)
  assert.deepEqual(sc.foot.keys.map(k => k.key), ['y', 'n', LABELS.keys.enter, 'd', 'h', LABELS.keys.esc])
})

test('a proposal of pieces shows each task numbered, its pieces as rows under it with their parts counted, then its questions', () => {
  const o = opened(PIECES_FILE)
  assert.deepEqual(rowsOf(o).map(r => [r.id, r.text, r.status]), [
    ['c0', `1  add takes one or more --tag options.`, ''],
    ['w2', `     add stores the tags given.`, ''], // the order of work, before approving
    ['c2p0', `   1a  Tags match exactly. OK?`, 'Review'], // the session's own question, alone
    ['c2p2', `   1b  ${LABELS.extra}add prints the tags it kept. ${LABELS.keepIt}`, 'Review'], // an extra part, under its task
    ['c1', `2  delete removes a note by its number.`, ''],
    ['w3', `     delete removes the note --list shows as n.`, ''],
    ['c4', `3  ${LABELS.extra}The README names every command. ${LABELS.keepIt}`, 'Review'], // a piece resting on nothing asked
  ])
  assert.ok(rowsOf(o).every(r => r.notes.length === 0)) // one line a question: no second line repeating it
  assert.deepEqual(rowsOf(o)[1]!.details, [ // each part in its words, which its review is asked
    `${LABELS.partLead}Tags match case and all.`,
    `${LABELS.partLead}add keeps every tag in order.`,
    `${LABELS.partLead}add prints the tags it kept.`,
    `${LABELS.partLead}${LABELS.detailCommand}The tag tests pass. · python3 -m unittest test_tags`,
  ])
  assert.ok(!drawn(o).join('\n').includes('add keeps every tag in order.')) // a part asks nothing: folded under d
  assert.equal(isOffered(o), false)
  const answered = at(o, { type: 'go', stop: 'c2p0' }, { type: 'yes' }, { type: 'go', stop: 'c2p2' }, { type: 'yes' }, { type: 'go', stop: 'c4' }, { type: 'yes' })
  assert.equal(isOffered(answered), true)
  assert.deepEqual(rowsOf(answered).filter(r => r.status === 'Yes').map(r => r.id), ['c2p0', 'c2p2', 'c4'])
  // told in the person's voice under the numbers the picker gave, a question whole, a row without the picker's words
  assert.deepEqual(answersTold(answered), [LABELS.answeredYes, '  1a  Tags match exactly. OK?', '  1b  add prints the tags it kept.', '  3   The README names every command.'])
  const opened_ = at(group(o, 'work'), { type: 'go', stop: 'w2' }, { type: 'details' })
  assert.ok(drawn(opened_).join('\n').includes('add keeps every tag in order.')) // d opens what is folded
})

test('a saved plan with pairs of facts opens, and shows none of them', () => {
  const pointing = { version: 1, labels: { s1: 'add prints a b c for a b c.', c1: 'add prints c b a for a b c.' }, pairs: [{ support: 's1', contrary: 'c1' }] }
  const raw = JSON.parse(JSON.stringify(PIECES_FILE))
  raw.items[2].ledger.parts[1].pointing = pointing
  const read = (file: any) => drawn(at(group(opened(file), 'work'), { type: 'go', stop: 'w2' }, { type: 'details' }), 100)
  assert.deepEqual(read(raw), read(PIECES_FILE))
})

test('a plan laid out again shows answered each question the person said yes to in the plan they approved', () => {
  const before = { ...(proposed(PIECES_FILE) as any), settled: ['Tags match case and all.\nTags match exactly. OK?'] }
  const o = run([before]).state.open!
  assert.deepEqual(rowsOf(o).filter(r => r.status).map(r => [r.id, r.status]), [['c2p0', 'Yes'], ['c2p2', 'Review'], ['c4', 'Review']])
  const other = { ...before, settled: ['Tags match case and all.\nTags match case. OK?'] } // another question: asked
  assert.equal(rowsOf(run([other]).state.open!).find(r => r.id === 'c2p0')?.status, 'Review')
  const extra = { ...before, settled: ['add prints the tags it kept.\nNothing you asked for rests under this row, so it is extra. Keep it?'] }
  assert.equal(rowsOf(run([extra]).state.open!).find(r => r.id === 'c2p2')?.status, 'Review') // only a question carries
})

test('the header counts nothing: the bar says what is left to answer beside Decide, wherever the cursor is', () => {
  const o = opened(PIECES_FILE)
  for (const x of [o, at(o, { type: 'go', stop: 'c2p2' }), group(o, 'work'), group(o, 'checks')]) {
    assert.deepEqual([drawn(x, 110)[0], bar(x, 110)], [HEAD, '  1: Decide 3   2: Work 3   3: Checks 2 '])
  }
  const all = at(o, { type: 'go', stop: 'c2p0' }, { type: 'yes' }, { type: 'go', stop: 'c2p2' }, { type: 'yes' }, { type: 'go', stop: 'c4' }, { type: 'yes' })
  assert.equal(bar(group(all, 'work'), 110), '  1: Decide   2: Work 3   3: Checks 2 ') // counted down to no number
  assert.equal(bar(opened(QUIET_FILE), 110), '  1: Decide   2: Work 3   3: Checks 2 ') // nothing asked: no number, and Work shown
  const found = opened({ ...PIECES_FILE, found: [{ id: 'F1', layer: 'implementation', role: 'consequence', provenance: 'proposed', status: 'proposed', rests: [], words: 'The store is one JSON file.' }] })
  assert.equal(bar(found, 110), '  1: Decide 3   2: Work 3   3: Found 1   4: Checks 2 ') // a group that holds a row is in the bar
})

test('Checks holds each check a row, its command, its paths or what a contract joins under its details', () => {
  const pact = { words: 'The README names the tags add keeps.', command: 'make doc-check', contract: { provider: 'add stores the tags given.', dependents: ['The README names every command.'] }, ledger: { id: 'CO1', layer: 'consequence', role: 'consequence', provenance: 'proposed', status: 'proposed', rests: [] } }
  const o = opened({ ...PIECES_FILE, holds: [...PIECES_FILE.holds, pact] })
  assert.deepEqual(groupRows(o, 'checks').map(r => [r.text, r.details, r.status]), [
    ['The tag tests pass.', [`${LABELS.detailCommand}python3 -m unittest test_tags`], ''],
    ['.gitignore stays as it is.', ['.gitignore'], ''],
    ['The README names the tags add keeps.', [`${LABELS.detailContract}«add stores the tags given.»${LABELS.contractTo}«The README names every command.» · make doc-check`], ''],
  ])
  assert.ok(!rowsOf(o).some(r => r.id === 'h')) // no summary row of the checks: Checks holds each
})

test('an unknown part asks to be taken as a risk you take, and its yes is told so', () => {
  const asRisk = (part: any, j: number) => (j === 1 ? { ...part, role: 'unknown', check: null, ask: 'Nothing here can settle this. OK?' } : part)
  const p = { ...PIECES_FILE, items: PIECES_FILE.items.map((it: any, n) => (n === 2 ? { ...it, ledger: { ...it.ledger, parts: it.ledger.parts.map(asRisk) } } : it)) }
  const o = opened(p)
  const row = rowsOf(o).find(r => r.id === 'c2p1')
  assert.equal(row?.text, `   1b  add keeps every tag in order. ${LABELS.isOk}`) // under its heading
  const yes = at(o, { type: 'go', stop: 'c2p1' }, { type: 'yes' })
  assert.deepEqual(answersTold(yes), [LABELS.answeredYes, `  1b  ${LABELS.risk}add keeps every tag in order.`]) // the risk said whole, with no heading
  assert.equal(withAsk('Is the order kept?', LABELS.isOk), 'Is the order kept?') // words that ask take no OK? after them
  assert.equal(withAsk('The order is kept.', LABELS.keepIt), `The order is kept. ${LABELS.keepIt}`)
  const taken = run([{ ...(proposed(p) as any), settled: ['add keeps every tag in order.\nNothing here can settle this. OK?'] }]).state.open!
  assert.equal(rowsOf(taken).find(r => r.id === 'c2p1')?.status, 'Yes') // a risk taken in the plan approved: taken still
})

test('the picker shows no sentence of theirs and holds no stop for it', () => {
  const o = opened(PIECES_FILE)
  assert.ok(!stopsOf(o).includes('said'))
  assert.ok(!drawn(o).join('\n').includes('You said'))
})

test('a question goes under the row its own part rests on, through the ledger, not its piece’s first', () => {
  const both = { ...PIECES_FILE, items: PIECES_FILE.items.map(it => {
    if (it.words !== 'add stores the tags given.') return it
    const ledger = it.ledger as { step: number; rests: unknown[]; parts: Record<string, unknown>[] }
    return { ...it, ledger: { ...ledger, rests: [{ kind: 'item', id: 'UP1' }, { kind: 'item', id: 'UP2' }],
      parts: ledger.parts.map(part => (part.id === 'IN1' ? { ...part, rests: [{ kind: 'item', id: 'EV9' }] } : part)) } }
  }), ledger: { items: [{ id: 'EV9', rests: [{ kind: 'item', id: 'UP2' }] }] } } // IN1 rests on UP2 through EV9
  const o = opened(both)
  const ids = rowsOf(o).map(r => r.id)
  assert.ok(ids.indexOf('c2p0') > ids.indexOf('c1'), ids.join(' ')) // under delete's row, where its part rests
  assert.ok(ids.indexOf('c2p2') < ids.indexOf('c1'), ids.join(' ')) // the extra part, resting on nothing: its piece's first
})

test('a long question wraps under its own first word, after what the row says it is', () => {
  const long = JSON.parse(JSON.stringify(PIECES_FILE))
  long.items[2].ledger.parts[0].ask = 'With a tag filter, should notes keep their full-list numbers (say 2 and 5), so that delete takes the very number you see?'
  const lines = drawn(opened(long), 80)
  const first = lines.findIndex(l => l.includes(`1a  With`))
  assert.ok(first > 0)
  const column = lines[first]!.indexOf('With')
  assert.equal(lines[first + 1]!.search(/\S/), column) // the next line begins where its words began
})

test('with the check on, the picker gives no count of calls, though an older answer to show held one', () => {
  const held = { proposal: QUIET_FILE, shown: 'a'.repeat(64), check: 'on', reads: { parts: 12, tasks: 2, calls: 168 } }
  const answer = shownOf({ exitCode: 0, stdout: JSON.stringify(held), stderr: '' }, 'p3')!
  const o = run([{ type: 'proposed', ...answer }]).state.open!
  for (const group of ['decide', 'work', 'checks'] as const)
    assert.ok(!plain(screen({ ...o, group }, 100, 'notes')).some(line => /\bcalls?\b|168/.test(line)))
})

test('a plan of two tasks and four pieces: each piece a line under the task it rests on, its parts counted, the questions after', () => {
  const lab = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })
  const task = (id: string, words: string) => ({ words, of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
    ledger: { ...lab(id), layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established' } })
  const piece = (step: number, on: string, words: string, parts: string[], ask = '') => ({ words, of: '', narrows: null, owner: 'work', step: null,
    predicts: 'fulfilled', old: null, ledger: { step, rests: [{ kind: 'item', id: on }], parts: parts.map((said, j) => ({ ...lab(`IM${step}${j}`), words: said,
      check: ask && j === 0 ? { how: 'person', words: 'q' } : { how: 'seen', words: 's' }, ...(ask && j === 0 ? { ask } : {}) })) } })
  const raw = {
    id: 'p7', kind: 'piece', place: '', title: 'Notes', split: null, options: null, reason: null, found: [], holds: [],
    items: [
      task('UP1', 'Notes are listed in the order they came.'),
      task('UP2', 'Notes can be exported.'),
      piece(1, 'UP1', 'The list keeps the order notes came in.', ['The list shows notes in order.', 'A new note is last.']),
      piece(2, 'UP1', 'The README tells the order.', ['README.md tells the order.']),
      piece(3, 'UP2', 'Notes leave as files.', ['Each note is a file.', 'A file there is kept.', 'Files are named after notes.'], 'Name files after the note? OK?'),
      piece(4, 'UP2', 'A missing folder is refused.', ['With no folder it stops.']),
    ],
  }
  const lines = plain(screen({ ...opened(raw), group: 'work' }, 100, 'notes')).map(line => line.replace(/\s+│.*$/, '').trimEnd())
  const at = (said: string) => lines.findIndex(line => line.includes(said))
  assert.ok(at('1  Notes are listed') < at('The list keeps') && at('The list keeps') < at('The README tells'))
  assert.ok(at('The README tells') < at('2  Notes can be exported.'))
  assert.ok(at('2  Notes can be exported.') < at('Notes leave as files.') && at('Notes leave as files.') < at('A missing folder'))
  assert.equal(at('Name files after the note?'), -1) // a question is Decide's: the names of the work alone here
  assert.ok(plain(screen(opened(raw), 100, 'notes')).some(l => l.includes('2a  Name files after the note? OK?')))
  for (const said of ['The list keeps the order notes came in.', 'The README tells the order.', 'Notes leave as files.', 'A missing folder is refused.'])
    assert.equal(lines[at(said)], `        ${said}`) // under its task, no label and no count of parts: those are under d
  assert.ok(!lines.some(line => line.includes('Each note is a file.'))) // its parts fold under d, nothing pressed
})

test('what was found sits under the row resting on it, Found holds every one, and a declared item no task holds is asked', () => {
  const lab = (id: string, provenance = 'proposed', role = 'consequence') => ({ id, layer: 'implementation', role, provenance, status: 'proposed', rests: [] })
  const raw = {
    ...PIECES_FILE, id: 'p8',
    items: PIECES_FILE.items.map((it: any, n: number) => (n === 3
      ? { ...it, ledger: { ...it.ledger, parts: it.ledger.parts.map((part: any) => ({ ...part, rests: [{ kind: 'item', id: 'F2' }] })) } }
      : it)),
    found: [
      { ...lab('F1', 'declared', 'interpretation'), words: 'Notes stay on this machine.' }, // the person said it; no task holds it
      { ...lab('F2'), words: 'The list renumbers after a delete.' }, // a part of delete's piece rests on it
      { ...lab('F3'), words: 'Old notes keep their numbers.' },
      { ...lab('F4'), words: 'The store is one JSON file.' },
    ],
  }
  const o = opened(raw)
  const rows = rowsOf(o)
  const yours = rows.find(r => r.text === `${LABELS.yourWords}Notes stay on this machine.`)
  assert.ok(yours, rows.map(r => r.text).join('\n')) // a row that says the person said it
  assert.deepEqual([yours!.notes, yours!.status], [[LABELS.noTask], 'Review']) // no task is made of it: leave it out?
  const work = { ...o, group: 'work' as const }
  assert.ok(!plain(screen(work, 100, 'notes')).join('\n').includes('The list renumbers')) // Found alone draws it
  const piece = rowsOf(o).find(r => r.text.includes('delete removes the note --list'))!
  assert.equal(piece.details.at(-1), `${LABELS.found}The list renumbers after a delete.`) // under d of the row resting on it
  assert.deepEqual(groupRows(o, 'found').map(r => r.text), [`${LABELS.yourWords}Notes stay on this machine.`, // no kind word but theirs
    'The list renumbers after a delete.', 'Old notes keep their numbers.', 'The store is one JSON file.'])
  assert.ok(!rows.some(r => r.id === 'f')) // no summary row of the rest: Found holds each
  const said = answersTold(at(o, { type: 'go', stop: yours!.id }, { type: 'yes' }))
  assert.ok(said.includes(`      ${LABELS.leftOut}Notes stay on this machine.`), said.join('\n')) // their yes, told as such
})

test('Decide holds what to answer, then what they take on by approving, each heading once, and the risk answered as a question', () => {
  const asRisk = (part: any, j: number) => (j === 1 ? { ...part, role: 'unknown', check: null, ask: 'Nothing here can settle this. OK?' } : part)
  const p = { ...PIECES_FILE, items: PIECES_FILE.items.map((it: any, n) => (n === 2 ? { ...it, ledger: { ...it.ledger, parts: it.ledger.parts.map(asRisk) } } : it)) }
  const o = { ...opened(p), reads: { parts: 3, tasks: 2, calls: 48 } }
  assert.deepEqual(drawn(o), [
    HEAD,
    '',
    '  1: Decide 4   2: Work 3   3: Checks 2 ', // the risk counted among what is left
    '',
    ` ${LABELS.decideAsks}`,
    ' ❯ 1a  Tags match exactly. OK?                                       │ Review',
    '   1c  Extra: add prints the tags it kept. Keep it?                  │ Review',
    '   3   Extra: The README names every command. Keep it?               │ Review',
    '',
    ` ${LABELS.decideRisks}`,
    '   1b  add keeps every tag in order. OK?                             │ Review', // the heading says what it is
    '',
    '   OK, build it · 4 left to answer',
    '',
    ` y: yes · n: no · enter: change · ${KEYS_TAIL}`,
  ])
  assert.deepEqual([1, 2, 3].map(k => at(o, ...Array(k).fill({ type: 'yes' })).cursor), ['c2p2', 'c4', 'c2p1']) // in Decide's order
  const risk = at(o, { type: 'go', stop: 'c2p1' })
  assert.equal(foot(risk).startsWith('y: yes'), true) // answered yes as a question
  assert.equal(isOffered(at(risk, { type: 'yes' })), false) // OK only once the risk and every question are answered
  const all = at(o, { type: 'yes' }, { type: 'yes' }, { type: 'yes' }, { type: 'yes' })
  assert.deepEqual([all.cursor, isOffered(all)], ['ok', true])
  const lone = { id: 'IM9', layer: 'implementation', role: 'unknown', provenance: 'proposed', status: 'proposed', rests: [],
    words: 'add keeps every tag in order.', check: null, ask: 'Nothing here can settle this. OK?' }
  const risks = { ...PLAN, items: [PLAN.items[0], { ...PLAN.items[2], ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [lone] } }], holds: [] }
  const alone = drawn(opened(risks)) // a plan whose one ask is a risk: its heading alone
  assert.deepEqual([alone.filter(l => l === ` ${LABELS.decideAsks}`).length, alone.filter(l => l === ` ${LABELS.decideRisks}`).length], [0, 1])
})

test('Found draws each item with its files at the right, a long path cut from the left so its name stays, whole under d', () => {
  const lab = (id: string) => ({ id, layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed' })
  const lines = (path: string, from = 1) => ({ kind: 'lines', path, from, to: from })
  const deep = 'hooks/band/a/very/long/way/down/to/the/view.ts'
  const raw = { ...PIECES_FILE, found: [
    { ...lab('F1'), words: 'The list is built in notes.py.', rests: [lines('notes.py'), lines('notes.py', 4)] },
    { ...lab('F2'), words: 'The view draws the picker, row by row, and the bar above the rows.', rests: [lines(deep)] },
    { ...lab('F3'), words: 'The store is one JSON file.', rests: [] },
  ] }
  const o = group(opened(raw), 'found')
  const drawn_ = drawn(o, 78)
  assert.deepEqual(drawn_.slice(2, 9), [
    '  1: Decide 3   2: Work 3   3: Found 3   4: Checks 2 ',
    '',
    ' Found',
    ' ❯ The list is built in notes.py.                    notes.py', // the file once, in a column a third as wide
    '   The view draws the picker, row by row, and the    …/way/down/to/the/view.ts', // cut from the left: its name kept
    '   bar above the rows.',
    '   The store is one JSON file.', // resting on no file: none
  ])
  for (const line of drawn_.slice(0, -1)) assert.ok(line.length <= 78, line) // the keys line the host lays out in pieces
  const d = drawn(at(o, { type: 'go', stop: 'f1' }, { type: 'details' }), 78)
  assert.ok(d.some(l => l.trim() === deep), d.join('\n')) // whole under d
  assert.ok(foot(at(o, { type: 'go', stop: 'f1' })).includes('d: details')) // and the keys say so
})

test('a piece names no count of parts, which stand under d; a risk stands in Decide alone', () => {
  const asRisk = (part: any, j: number) => (j === 1 ? { ...part, role: 'unknown', check: null, ask: 'Nothing here can settle this. OK?' } : part)
  const p = { ...PIECES_FILE, items: PIECES_FILE.items.map((it: any, n) => (n === 2 ? { ...it, ledger: { ...it.ledger, parts: it.ledger.parts.map(asRisk) } } : it)) }
  const piece = rowsOf(opened(p)).find(r => r.id === 'w2')!
  assert.equal(piece.text, `     add stores the tags given.`)
  assert.equal(piece.details.filter(d => d.includes('add keeps every tag in order.')).length, 1) // under d all the same
  assert.ok(rowsOf(opened(p)).every(r => !/\bparts?\b/.test(r.text))) // the person reads tasks, never a count of parts
})

test('a path cut for Found is cut at a slash, the bare name only where it alone is too long; several show the first and +N', () => {
  assert.equal(pathIn('notes.py', 20), 'notes.py') // whole where it fits
  assert.equal(pathIn('frameloop/hooks/band/view.ts', 20), '…/hooks/band/view.ts') // the longest tail at a slash
  assert.equal(pathIn('frameloop/hooks/band/view.ts', 18), '…/band/view.ts') // never «…oks/band/view.ts»
  assert.equal(pathIn('docs/a-very-long-file-name-indeed.md', 12), '…e-indeed.md') // the name alone too long
  assert.equal(filesIn(['README.md', 'docs/setup.md'], 30), 'README.md, docs/setup.md') // all, where they fit
  assert.equal(filesIn(['README.md', 'docs/setup.md'], 16), 'README.md +1') // counted, never cut through
  assert.equal(filesIn(['frameloop/hooks/band/view.ts', 'b.py', 'c.py'], 18), '…/band/view.ts +2') // the first cut in what +2 leaves
  for (const [paths, width] of [[['a/b/c/d.py'], 6], [['x.py', 'y.py'], 7], [['frameloop/hooks/band/view.ts'], 25]] as const) {
    assert.ok(filesIn([...paths], width).length <= width, `${paths} in ${width}`)
  }
})

test('OK says the plan is being written while the writer runs, and a part that needs opening says it is asked at the end', () => {
  const quiet = opened(QUIET_FILE)
  const writing = run([{ type: 'approve' }], { open: quiet, waiting: [], told: [], ever: true, closing: '' }).state.open!
  assert.ok(drawn(writing).includes(` ${LABELS.cursor} ${LABELS.writing}`), drawn(writing).join('\n')) // Decide shown, its OK at work
  assert.equal(LABELS.writing, 'writing…')
  const raw = JSON.parse(JSON.stringify(PIECES_FILE))
  raw.items[2].ledger.parts[1] = { ...raw.items[2].ledger.parts[1], ask: 'This needs opening first. OK?' }
  raw.ledger = { items: [{ id: raw.items[2].ledger.parts[1].id, opening: true }] }
  const row = rowsOf(opened(raw)).find(r => r.text.includes(LABELS.atEnd))
  assert.equal(row?.text, `   1b  ${LABELS.atEnd}add keeps every tag in order. ${LABELS.isOk}`, rowsOf(opened(raw)).map(r => r.text).join('\n'))
})

test('d shows the person no word of the ledger: no layer, role, provenance or status of any row', () => {
  const o = opened(PIECES_FILE)
  const task = rowsOf(o).find(r => r.id === 'c0')!
  assert.deepEqual(task.details, []) // the task the person declared: their words, nothing of the ledger's under it
  assert.deepEqual([task.status, rowsOf(o).filter(r => r.status === 'Review').map(r => r.id)], ['', ['c2p0', 'c2p2', 'c4']]) // as before
  const found = { ...PIECES_FILE, found: [{ id: 'F1', layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed', rests: [], words: 'The store is one JSON file.' }] }
  assert.deepEqual(groupRows(opened(found), 'found')[0]!.details, [])
  const ledger = /\b(user_posture|implementation|evidence|established|proposed|observed|source_supported)\b/
  for (const r of [...rowsOf(o), ...groupRows(opened(found), 'found')]) for (const d of r.details) assert.ok(!ledger.test(d), d)
})

// Cells as a terminal draws them, told apart here from the band's own measure: two for the Chinese, Japanese and
// Korean and the emoji these rows hold, none for a mark, a tone or a selector after a wide emoji, one for the rest.
const terminal = (x: string) => {
  let n = 0
  let before = 1
  for (const c of x) {
    const cp = c.codePointAt(0)!
    const wide = /[\u3000-\u30ff\u3400-\u9fff\uac00-\ud7a3\uff01-\uff60]/u.test(c) || (cp >= 0x1f300 && cp <= 0x1faff && !(cp >= 0x1f3fb && cp <= 0x1f3ff))
    if (/\p{M}/u.test(c) || (cp >= 0x1f3fb && cp <= 0x1f3ff)) n += c === '\ufe0f' ? 2 - before : 0
    else if (cp >= 0x1f1e6 && cp <= 0x1f1ff) n += 1 // a flag is two of these
    else n += wide ? 2 : 1
    if (!/\p{M}/u.test(c)) before = wide ? 2 : 1
  }
  return n
}
// What a cut inside a character leaves: half an emoji, a mark or a tone with nothing before it, half a flag.
const broken = (x: string) => {
  const t = x.trimStart()
  return /[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]/.test(x) || /^[\p{M}\u{1f3fb}-\u{1f3ff}]/u.test(t) ||
    (t.match(/[\u{1f1e6}-\u{1f1ff}]/gu) ?? []).length % 2 === 1
}
const WIDE_WORDS = [
  '添加命令接受一个或多个标签选项，并把每个标签都保存在笔记里，按照给出的顺序排列，不改变大小写',
  'ノートの一覧は番号付きで表示され、追加された順番に並び、各行は一つのノートだけを示す',
  '메모 목록은 번호가 매겨져 표시되고 추가된 순서대로 정렬되며 각 줄에는 메모가 하나만 있습니다',
  'Notes keep a ❤️ and a 👍🏽 next to their 🇸🇪 tags, so 🎉🎉🎉🎉 shows each one 🙂 in the list as saved',
  '🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽👍🏽🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪🇸🇪',
  'add 保存 the tags 标签 given, 日本語のタグ and 한국어 태그 alike, each 👍🏽 kept cafe\u0301 as typed',
] as const
const widePlan = () => {
  const raw = JSON.parse(JSON.stringify(PIECES_FILE))
  raw.items[0].words = WIDE_WORDS[0]
  raw.items[1].words = WIDE_WORDS[3]
  raw.items[2].words = WIDE_WORDS[1]
  raw.items[3].words = WIDE_WORDS[4]
  raw.items[4].words = WIDE_WORDS[2]
  raw.items[2].ledger.parts[0].ask = `${WIDE_WORDS[5]}？`
  raw.items[2].ledger.parts[1].words = WIDE_WORDS[5]
  raw.holds[0].words = WIDE_WORDS[1]
  raw.reason = { words: WIDE_WORDS[2], about: WIDE_WORDS[0] }
  const lab = (id: string) => ({ id, layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed' })
  raw.found = [
    { ...lab('F1'), words: WIDE_WORDS[0], rests: [{ kind: 'lines', path: '文档/说明/一个非常长的文件名字在这里.md', from: 1, to: 1 }] },
    { ...lab('F2'), words: WIDE_WORDS[3], rests: [{ kind: 'lines', path: 'docs/🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉.md', from: 1, to: 1 }] },
  ]
  return raw
}

test('rows in Chinese, Japanese, Korean and emoji fit their room at every width, the rule in one column, no character cut', () => {
  const plan = opened(widePlan())
  const states = (g: 'decide' | 'work' | 'found' | 'checks') => {
    const o = group(plan, g)
    return [o, ...stopsOf(o).map(stop => at(o, { type: 'go', stop }, { type: 'details' })),
      at(o, { type: 'press' }, { type: 'typed', text: WIDE_WORDS[5] })]
  }
  for (let width = 24; width <= MAX_WIDTH + 10; width++) {
    for (const g of ['decide', 'work', 'found', 'checks'] as const) {
      for (const o of states(g)) {
        const sc = screen(o, width, '笔记', WIDE_WORDS[3], false, true) // with an alert under the header
        const lines = plain(sc)
        const head = lines.find(l => l.endsWith(`│ ${LABELS.check}`))
        assert.equal(head !== undefined, g === 'work')
        const column = head ? terminal(head.slice(0, head.indexOf('│'))) : -1
        sc.lines.forEach((l, i) => {
          const line = lines[i]!
          if (l.kind !== 'head' && l.kind !== 'groups') assert.ok(terminal(line) <= sc.width, `${width} ${g}: ${terminal(line)} cells: ${line}`)
          assert.ok(!broken(line) && l.segs.every(s => !broken(s.text)), `${width} ${g}: cut inside a character: ${line}`)
          if (['row', 'note', 'detail', 'input', 'typed'].includes(l.kind) && line.includes('│') && column >= 0) {
            assert.equal(terminal(line.slice(0, line.indexOf('│'))), column, `${width} ${g}: ${line}`)
          }
        })
      }
    }
  }
})

test('a row in Chinese and a row with emoji, as the picker draws them at 81 columns', () => {
  assert.deepEqual(drawn(group(opened({ ...widePlan(), reason: null }), 'work'), 81).slice(5, 11), [
    '   1  添加命令接受一个或多个标签选项，并把每个标签都保存在笔记里，按照  │',
    '      给出的顺序排列，不改变大小写                                      │',
    '        ノートの一覧は番号付きで表示され、追加された順番に並び、各行は  │',
    '        一つのノートだけを示す                                          │',
    '   2  Notes keep a ❤️ and a 👍🏽 next to their 🇸🇪 tags, so 🎉🎉🎉🎉 shows │',
    '      each one 🙂 in the list as saved                                  │',
  ])
})

test('a header in wide characters is counted in the rows it takes, as one of as many cells in Latin letters', () => {
  const o = opened(PLAN)
  for (const width of [30, 40, 81]) {
    assert.equal(heightOf(screen(o, width, '笔记'.repeat(12), '', false, true)), heightOf(screen(o, width, 'ab'.repeat(24), '', false, true)))
  }
})

test('Found cuts a path in wide characters to its column in cells, at a slash, and its bare name between characters', () => {
  assert.equal(pathIn('文档/说明/文件名字.md', 14), '…/文件名字.md')
  assert.equal(pathIn('文档/说明/一个非常长的文件名字.md', 12), '…文件名字.md')
  assert.equal(pathIn('docs/🎉🎉🎉🎉🎉🎉.md', 8), '…🎉🎉.md')
  for (let width = 9; width <= 24; width++) { // a column holds a third of the picker, nine cells at the least
    for (const paths of [['文档/说明/一个非常长的文件名字.md'], ['docs/🎉🎉🎉🎉🎉🎉.md', '标签.md'], ['한국어/파일.md', 'b.md']]) {
      const shown_ = filesIn(paths, width)
      assert.ok(terminal(shown_) <= width && !broken(shown_), `${paths} in ${width}: ${shown_}`)
    }
  }
})

test('a plan laid out again shows each row that would leave under one question', () => {
  const labels = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })
  const left = [
    'Notes carry the time they were added.',
    'The time tests pass.',
    'Each note shows the time it was added beside its title in the list.',
  ]
  const raw = {
    id: 'p7', kind: 'piece', place: '', title: 'shop', found: [], ledger: { items: [] },
    reason: { words: 'The order comes from the file, not the clock.', about: 'Notes are listed in the order they came.' },
    items: [
      { words: 'Notes are listed in the order they came.', owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: labels('UP1') },
      { words: 'Notes can be exported.', owner: 'parts', narrows: null, step: null, predicts: 'fulfilled', ledger: labels('UP2') },
      { words: 'The list keeps notes in order.', owner: 'work', narrows: null, step: { maker: 'ledger', lines: [] }, predicts: 'fulfilled',
        ledger: { step: 1, rests: [{ kind: 'item', id: 'UP1' }], parts: [] } },
      { words: 'Notes leave as files.', owner: 'work', narrows: null, step: { maker: 'ledger', lines: [] }, predicts: 'fulfilled',
        ledger: { step: 2, rests: [{ kind: 'item', id: 'UP2' }], parts: [] } },
    ],
    holds: [{ words: 'The note tests pass.', untouched: ['notes/*'], ledger: labels('C1') }],
  }
  const o = { ...opened(raw), leaves: left, reads: { parts: 1, tasks: 0, calls: 12 }, group: 'decide' as const, cursor: 'l0' }
  assert.deepEqual(plain(paneScreen(o, 81, 30, 'shop', '', false, true)), [
    ' frame-loop · shop',
    '',
    '  1: Decide 1   2: Work 2   3: Checks 1 ',
    '',
    ' Why it is back',
    '   The order comes from the file, not the clock.',
    '',
    ' Taken out of the plan',
    ' ❯ 3 rows you approved. OK?                                             │ Review',
    '     ↳ Notes carry the time they were added.                            │',
    '     ↳ The time tests pass.                                             │',
    '     ↳ Each note shows the time it was added beside its title in the    │',
    '       list.                                                            │',
    '',
    '   OK, build it · 1 left to answer',
    '',
    ' y: yes · n: no · enter: change · 1–3: tabs · h: help · esc: close',
  ])
  assert.equal(isOffered(o), false) // one OK gate: nothing offered while an omitted row is left to answer
  const answered = at(o, ...rowsOf(o).filter(r => r.status === 'Review').flatMap(r => [{ type: 'go' as const, stop: r.id }, { type: 'yes' as const }]))
  assert.equal(isOffered(answered), true)
  assert.deepEqual(answersTold(answered), [LABELS.answeredYes, ...left.map(each => `      ${LABELS.leftOut}${each}`)])
})

test('a close tells the session each task the person closed by its own words, never the question alone', () => {
  const asked = 'Keep this row as it stands, closed by you?' // the one question a close puts to every task it names
  const task = (words: string, id: string) => ({ words, of: words, narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', ask: asked,
    ledger: { id, layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] } })
  const o = opened({ id: 'c1', kind: 'close', place: '', title: 'Close tasks', split: null, options: null, found: [], holds: [],
    reason: { words: 'You take them as they stand.', about: ['Notes keep their order.', 'Notes keep their tags.'] },
    items: [task('Notes keep their order.', 'UP1'), task('Notes keep their tags.', 'UP2')] })
  const review = rowsOf(o).filter(r => r.status === 'Review').map(r => r.id)
  assert.equal(review.length, 2)
  const answered = at(o, ...review.flatMap(stop => [{ type: 'go', stop } as const, { type: 'yes' } as const]))
  assert.deepEqual(answersTold(answered), [LABELS.answeredYes,
    `  1   Notes keep their order. · ${LABELS.counts.rest}`, `  2   Notes keep their tags. · ${LABELS.counts.rest}`])
})

test('a close asks an extra it names its own question, and tells it closed as an extra', () => {
  const asked = 'Keep this row as it stands, closed by you?'
  const o = opened({ id: 'c2', kind: 'close', place: '', title: 'Close an extra', split: null, options: null, found: [], holds: [],
    reason: { words: 'You take it as it stands.', about: ['The list prints in colour.'] },
    items: [{ words: 'The list prints in colour.', of: 'The list prints in colour.', narrows: null, owner: 'work', step: null,
      predicts: 'fulfilled', ask: asked, ledger: { step: 1, rests: [], parts: [] } }] })
  const [only] = rowsOf(o)
  assert.deepEqual([only!.text, only!.notes, only!.status], [`1  ${LABELS.extra}The list prints in colour.`, [asked], 'Review'])
  assert.ok(!only!.text.includes(LABELS.keepIt)) // the close's question, never «Keep it?» beside it
  const answered = at(o, { type: 'go', stop: only!.id }, { type: 'yes' })
  assert.deepEqual(answersTold(answered), [LABELS.answeredYes, `  1   ${LABELS.extra}The list prints in colour. · ${LABELS.counts.rest}`])
})

test('a close asks a piece of a task its own question, and never calls it an extra', () => {
  const asked = 'Keep this row as it stands, closed by you?'
  const said = 'A live run rejects a guide out of order.'
  const o = opened({ id: 'c4', kind: 'close', place: '', title: 'Close the paused piece', split: null, options: null, found: [], holds: [],
    reason: { words: 'Paused before it ran.', about: [said] },
    items: [{ words: said, of: said, narrows: null, owner: 'work', step: null, predicts: 'fulfilled', ask: asked,
      ledger: { step: 4, rests: [{ kind: 'item', id: 'N1' }], parts: [] } }] }) // its task, N1, is not in the close
  const [only] = rowsOf(o)
  assert.deepEqual([only!.text, only!.notes, only!.status], [`1  ${said}`, [asked], 'Review'])
  const answered = at(o, { type: 'go', stop: only!.id }, { type: 'yes' })
  assert.deepEqual(answersTold(answered), [LABELS.answeredYes, `  1   ${said} · ${LABELS.counts.rest}`])
})

test('a take-on asks nothing, so it opens on OK and one press takes the plan on as it stands', () => {
  const task = { words: 'Notes can be exported.', of: 'Notes can be exported.', narrows: null, owner: 'parts', step: null,
    predicts: 'fulfilled', ledger: { id: 'B0', layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] } }
  const o = opened({ id: 't1', kind: 'take', place: '', title: 'Take it on', split: null, options: null, found: [], holds: [],
    reason: { words: 'It was approved in another harness.', about: ['Notes can be exported.'] }, items: [task] })
  assert.deepEqual(rowsOf(o).filter(r => r.status === 'Review').map(r => r.text), []) // nothing to answer
  assert.ok(isOffered(o))
  assert.equal(o.cursor, 'ok')
  const drawn = plain(paneScreen(o, 80, 40, 'shop')).join('\n')
  assert.ok(drawn.includes('Notes can be exported.'), drawn)
  assert.ok(drawn.includes(LABELS.ok), drawn)
})

test('a close of one row of a step shows that row by its own words, with the close question', () => {
  const asked = 'Keep this row as it stands, closed by you?'
  const row = { words: 'An empty list prints nothing.', of: 'An empty list prints nothing.', narrows: { place: '', words: 'The list keeps its order.' },
    owner: 'work', step: null, predicts: 'fulfilled', ask: asked,
    ledger: { id: 'S', layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] } }
  const o = opened({ id: 'c3', kind: 'close', place: '', title: 'Close the row', split: null, options: null, found: [], holds: [],
    reason: { words: 'The review said no to it.', about: ['An empty list prints nothing.'] }, items: [row] })
  const review = rowsOf(o).filter(r => r.status === 'Review')
  assert.equal(review.length, 1)
  assert.ok(review[0]!.text.includes('An empty list prints nothing.'), review[0]!.text)
  assert.ok(!review[0]!.text.includes(LABELS.extra), review[0]!.text) // a row of a step, never an extra
  assert.deepEqual(review[0]!.notes, [asked])
  const answered = at(o, { type: 'go', stop: review[0]!.id }, { type: 'yes' })
  assert.deepEqual(answersTold(answered), [LABELS.answeredYes, `  1   An empty list prints nothing. · ${LABELS.counts.rest}`])
})

test('a take-on asks nothing of an extra the other tool kept, and is headed by its own lead', () => {
  const extra = { words: 'The list prints in colour.', of: 'The list prints in colour.', narrows: null, owner: 'work', step: null,
    predicts: 'fulfilled', ledger: { step: 1, rests: [], parts: [] } }
  const o = opened({ id: 't2', kind: 'take', place: '', title: 'Take it on', split: null, options: null, found: [], holds: [],
    reason: { words: 'It was approved in another harness.', about: ['The list prints in colour.'] }, items: [extra] })
  assert.deepEqual(rowsOf(o).filter(r => r.status === 'Review').map(r => r.text), []) // kept there: nothing to answer
  assert.ok(isOffered(o))
  assert.equal(o.cursor, 'ok')
  const drawn = plain(paneScreen(o, 80, 40, 'shop')).join('\n')
  assert.ok(drawn.includes(LABELS.takenOn.trim()), drawn)
  assert.ok(!drawn.includes(LABELS.again.trim()), drawn)
  assert.ok(!drawn.includes(LABELS.keepIt), drawn)
})

test('a reason draws the line separator as a dash, never as a piece of the line', () => {
  const lines = drawn(opened(AMEND_FILE))
  assert.ok(lines.some(line => line.includes('The page now states it - a line check shows it.')), lines.join('\n'))
  assert.equal(lines.filter(line => line.includes('The page now states it')).length, 1) // under its row alone, once
  assert.ok(!lines.some(line => line.includes('states it · a line')), lines.join('\n'))
})

test('with one group the keys line offers no group key', () => {
  const amend = opened(AMEND_FILE) // its one row in Decide, and no other group
  assert.equal(drawn(amend).filter(l => l.includes(LABELS.groups.work)).length, 0)
  assert.ok(foot(amend).endsWith(`h: help · esc: ${LABELS.keys.close}`))
  assert.ok(!foot(amend).includes(LABELS.keys.groupsMeans))
  assert.ok(foot(at(opened(PLAN), { type: 'focus', stop: 'c2p2' })).includes(`${TABS}: ${LABELS.keys.groupsMeans}`)) // three keep theirs
})

test('an approved amend closes on approved with no count of tasks', () => {
  assert.equal(closingOf(opened(AMEND_FILE), 'notes', '3 tasks'), `${LABELS.name} · ${LABELS.approved} ${LABELS.in} notes`) // it lays out no task
  assert.equal(closingOf(opened(AMEND_FILE), '', '3 tasks'), `${LABELS.name} · ${LABELS.approved}`)
  assert.equal(closingOf(opened(PLAN), 'notes', '3 tasks'), `${LABELS.name} · ${LABELS.approved} 3 tasks ${LABELS.in} notes`) // a plan counts as answered
})
