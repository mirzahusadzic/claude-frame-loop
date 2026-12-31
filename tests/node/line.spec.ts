// The line above the prompt, and the /frame-loop command.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import { lineOfRan } from '../../hooks/band/frameloop'
import { LABELS, many } from '../../hooks/band/labels'
import { alertOf, answered, askAgain, CLOSING_SECONDS, commandOf, commandText, duration, isEnded, isPlain, isQuiet, lineOf, nowText, restFlags, restText, STALE_SECONDS, unitsOf, usageRows, usageText } from '../../hooks/band/line'
import { EMPTY, step } from '../../hooks/band/picker'

// The templates of time `line` hands from frameloop/words.py's TIME_UNITS, and what it says of a spend.
const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' }
const live = (line: unknown, tension: unknown, more: Record<string, unknown> = {}) => JSON.stringify({ line, tension, at: 1, units: UNITS, ...more })
// The line a real turn left on the old band, which counted twice, named files and showed naughts.
const TURN = "frame-loop: this turn changed the work · 1 held · in no claim's place: tests/__init__.py, tests/test_cli.py, tests/test_contract_notes_v1.py and 1 more · of 4 the change bears on: 1 fulfilled, 3 open"
const TYPICAL = live(TURN, { open: 5, fulfilled: 1, rest: 0 }, { flags: { outside: 3 } })
const NOW = { said: 'checking 2 of 5', began: 1000, at: 1040, until: 1600, spent: '8.2k tokens' }

test('at rest, the tree counted once with its total, naughts and files left out, and what needs the eye counted', () => {
  assert.equal(restText(lineOf(TYPICAL)), `${LABELS.name} · 1 ${LABELS.of} 6 ${LABELS.counts.fulfilled} · ${many(3, LABELS.flags.outside)}`)
  assert.equal(restText(lineOf(TYPICAL)), 'frame-loop · 1 of 6 passed · 3 files outside the plan')
  const never = restText(lineOf(live('frame-loop: this turn changed the work · 1 held', { open: 5 }, { flags: { off: 5 } })))
  assert.equal(never, 'frame-loop · 5 open · check off') // no count of naught leads it, the switch said once
})

test('at rest in a plan, the tasks: those passed of all, and those open always said, never a piece or a part', () => {
  const plan = (tension: unknown, parts: unknown, more: Record<string, unknown> = {}) => restText(lineOf(live('', tension, { parts, ...more })))
  assert.equal(plan({ open: 2, fulfilled: 1 }, { passed: 4, total: 5, pieces: 1 }, { spent: '93k tokens' }),
    'frame-loop · 1 of 3 tasks passed · 2 open · 93k tokens') // as Screen 1 draws it
  assert.equal(plan({ open: 2 }, { passed: 0, total: 5, pieces: 0 }, { flags: { off: 2 } }), 'frame-loop · 2 tasks open · check off')
  assert.equal(plan({ open: 2 }, { passed: 0, total: 5, pieces: 2 }), 'frame-loop · 2 tasks open')
  assert.equal(plan({ open: 1 }, { passed: 0, total: 5, pieces: 1 }), 'frame-loop · 1 task open')
  assert.equal(plan({ fulfilled: 2 }, { passed: 5, total: 5, pieces: 0 }, { spent: '32 model calls' }), 'frame-loop · 2 of 2 tasks passed · 32 model calls')
  assert.equal(plan({ rest: 2 }, { passed: 0, total: 5, pieces: 0 }), 'frame-loop · 2 of 2 tasks settled · 2 closed by you') // no naught passed
  assert.equal(plan({ fulfilled: 4, rest: 4 }, { passed: 0, total: 8, pieces: 0 }), 'frame-loop · 8 of 8 tasks settled · 4 passed · 4 closed by you')
  assert.equal(plan({ open: 2, fulfilled: 4, rest: 2 }, { passed: 4, total: 8, pieces: 0 }), 'frame-loop · 6 of 8 tasks settled · 4 passed · 2 closed by you · 2 open')
  assert.equal(plan({ open: 3, rest: 2 }, { passed: 0, total: 5, pieces: 0 }), 'frame-loop · 2 of 5 tasks settled · 2 closed by you · 3 tasks open')
  assert.equal(plan({ fulfilled: 1 }, { passed: 1, total: 1, pieces: 0 }), 'frame-loop · 1 of 1 task passed')
  assert.equal(plan({ fulfilled: 1, unreviewed: 1 }, { passed: 1, total: 2, pieces: 0 }), 'frame-loop · 1 of 2 tasks passed · 1 not reviewed')
  assert.equal(plan({ open: 1, unreviewed: 1 }, { passed: 0, total: 2, pieces: 0 }), 'frame-loop · 1 task open · 1 not reviewed')
  assert.equal(plan({ unreviewed: 1 }, { passed: 0, total: 1, pieces: 0 }), 'frame-loop · 1 of 1 task not reviewed')
  assert.equal(plan({ skipped: 2 }, { passed: 0, total: 2, pieces: 0 }), 'frame-loop · 2 of 2 tasks skipped')
  assert.equal(plan({ fulfilled: 1, unreviewed: 1, skipped: 2 }, { passed: 1, total: 4, pieces: 0 }), 'frame-loop · 1 of 4 tasks passed · 1 not reviewed · 2 skipped')
  assert.equal(plan({ fulfilled: 1, rest: 1, unreviewed: 1 }, { passed: 1, total: 3, pieces: 0 }), 'frame-loop · 2 of 3 tasks settled · 1 passed · 1 closed by you · 1 not reviewed')
  for (const drawn of [plan({ open: 1, fulfilled: 1 }, { passed: 4, total: 5, pieces: 1 }), plan({ open: 2 }, null, { flags: { off: 2 } })])
    assert.doesNotMatch(drawn, /\bpieces?\b|\bparts?\b/)
})

test('the resting line is short, holds no file name, no naught, and no sentence of the turn', () => {
  const drawn = restText(lineOf(TYPICAL))
  assert.ok(drawn.length <= 80, `${drawn.length}: ${drawn}`)
  assert.doesNotMatch(drawn, /\.py\b|\//)
  assert.doesNotMatch(drawn, /(^|\s)0 (?!of )/)
  assert.doesNotMatch(drawn, /changed in|held|bears on/)
  const all = restText(lineOf(live('', { open: 1, fulfilled: 2, rest: 1 }, { flags: { off: 2, opened: 1, outside: 4, failing: 2 } })))
  for (const piece of [LABELS.checkOff, `${many(1, LABELS.flags.opened)}`, `${many(4, LABELS.flags.outside)}`, `${many(2, LABELS.flags.failing)}`])
    assert.ok(all.includes(` · ${piece}`), piece)
})

test('the band counts in one form alone, and never in the turn’s', () => {
  for (const tension of [{ open: 5, fulfilled: 1 }, { open: 0, fulfilled: 3 }, { open: 2, fulfilled: 1, rest: 1 }, { open: 4 }]) {
    const drawn = restText(lineOf(live(TURN, tension)))
    assert.ok((drawn.match(/\d+ of \d+ /g)?.length ?? 0) <= 1, drawn)
    assert.doesNotMatch(drawn, / 0 of /) // no count of naught
    assert.doesNotMatch(drawn, /the change bears on|: \d/)
  }
})

test('the numbers the band draws add up to its total', () => {
  const states = [
    { open: 5, fulfilled: 1, rest: 0 }, { open: 0, fulfilled: 6, rest: 0 },
    { open: 2, fulfilled: 1, rest: 2 }, { open: 0, fulfilled: 0, rest: 4 }, { open: 7, fulfilled: 0, rest: 0 },
    { open: 0, fulfilled: 3, rest: 2 },
  ]
  for (const tension of states) {
    const pieces = restText(lineOf(live('', tension))).split(' · ').slice(1)
    const counted = /^\d+ of \d+ /.test(pieces[0] ?? '')
    const [head = '', ...rest] = counted ? pieces : ['0 of 0 ', ...pieces] // nothing passed: no total is drawn
    const [led, total] = (head.match(/^(\d+) of (\d+) /)?.slice(1) ?? []).map(Number)
    if (!counted) {
      assert.equal(tension.fulfilled, 0, JSON.stringify(tension))
      assert.ok(rest.every(piece => !piece.startsWith('0 ')), JSON.stringify(rest))
      continue
    }
    const named = Object.fromEntries(rest.map(piece => [piece.replace(/^\d+ /, ''), Number(piece.split(' ')[0])]))
    const closed = named[LABELS.counts.rest] ?? 0
    const settled = head.endsWith(` ${LABELS.counts.settled}`) // led by those settled where any are closed, then each part
    assert.equal(settled, closed > 0, head)
    assert.notEqual(named[LABELS.counts.fulfilled], 0, head) // no naught passed beside the settled
    const fulfilled = settled ? named[LABELS.counts.fulfilled] ?? 0 : led
    if (settled) assert.equal(led, (fulfilled ?? 0) + closed, head)
    const open = named[LABELS.counts.open] ?? (total ?? 0) - (fulfilled ?? 0) - closed // left out only where it is what is left
    assert.notEqual(named[LABELS.counts.open], 0, head) // no naught: open is drawn only where some is open
    if (named[LABELS.counts.open] === undefined && closed) assert.equal(open, 0, head) // beside a close, left out only at none
    assert.equal((fulfilled ?? 0) + open + closed, total, JSON.stringify(tension))
  }
})

test('no two numbers ever stand next to each other in the band’s line', () => {
  const lines = [
    live(TURN, { open: 5, fulfilled: 0, rest: 0 }, { flags: { off: 5 } }),
    live('frame-loop: this turn changed the work · 1 held · open, not read · 5', { open: 5 }, { flags: { off: 5, outside: 12 } }),
    live('', { open: 1, fulfilled: 22, rest: 3 }, { flags: { opened: 2, failing: 1 } }),
  ]
  for (const text of lines) assert.doesNotMatch(restText(lineOf(text)), /\d[\s,]+\d/)
  assert.doesNotMatch(nowText({ ...NOW, spent: '2 model calls' }, 1047, UNITS), /\d \d/)
})

test('nothing with no frame, nothing running and nothing to alert, with no file, or with one in mid-write', () => {
  for (const text of ['', '{"line": "x", "tens', live('A line.', { open: 0, fulfilled: 0, rest: 0 }), live('A line.', null), 'null'])
    assert.equal(isQuiet(lineOf(text)), true, text)
  assert.equal(isQuiet(lineOf(live('', {}, { now: NOW }))), false) // an examination before any frame
  assert.equal(isQuiet(lineOf(live('', {}, { alert: 'frame-loop could not do its part.' }))), false)
  assert.equal(isQuiet(lineOf(live('', {}, { flags: { leftout: 1 } }))), false) // a frame file left out, with no plan
  assert.equal(restText(lineOf(live('', {}, { flags: { leftout: 1 } }))), `${LABELS.name} · ${many(1, LABELS.flags.leftout)}`)
})

test('a command answer leaves out the name the host puts before it, and only at its start', () => {
  assert.equal(answered('frame-loop: The check is now on.'), 'The check is now on.')
  assert.equal(answered('frame-loop · 1 file left out\nframe-loop: .frame/frame.json · not JSON'), '1 file left out\nframe-loop: .frame/frame.json · not JSON')
  assert.equal(answered('Turn it on or off, as /frame-loop on.'), 'Turn it on or off, as /frame-loop on.')
})

test('a count that is not a count reads as naught; a line with a break stays one line', () => {
  const l = lineOf(live('one\ntwo\u001b[31m', { open: '3', fulfilled: -2, rest: 1.7 }, { flags: { outside: 'x', off: Infinity } }))
  assert.deepEqual([l.line, l.counts, l.flags], ['one ⏎ two�[31m', [0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0]])
})

test('while a run goes on: a spinner frame that moves each second, what runs, what it spent so far and its seconds', () => {
  const l = lineOf(live(TURN, { open: 1 }, { now: NOW }))
  assert.equal(nowText(l.now!, 1047, l.units), '⠧ frame-loop · checking 2 of 5 · 8.2k tokens · 47 s')
  assert.notEqual(nowText(l.now!, 1048, l.units).split(' ')[0], nowText(l.now!, 1047, l.units).split(' ')[0])
  assert.equal(nowText({ ...NOW, spent: '1 model call' }, 1000, UNITS), `${LABELS.spinner[0]} ${LABELS.name} · checking 2 of 5 · 1 model call · 0 s`)
  assert.equal(nowText({ ...NOW, spent: '' }, 1000, UNITS), `${LABELS.spinner[0]} ${LABELS.name} · checking 2 of 5 · 0 s`) // no naught
  assert.ok(/ · 1 m 40 s$/.test(nowText({ ...NOW, at: 1095 }, 1100, UNITS))) // past a minute, in minutes
  assert.equal(nowText({ ...NOW, said: 'reviewing 1 of 2', spent: '1 model call' }, 1047, UNITS), '⠧ frame-loop · reviewing 1 of 2 · 1 model call · 47 s')
  // what runs that quotes a row comes last, so a cut at the end of the line takes the quoted words and never a count
  const quoted = nowText({ ...NOW, said: 'checking 3 of 5: «A note longer than 200 characters is refused with a message.»' }, 1047, UNITS)
  assert.equal(quoted, '⠧ frame-loop · 8.2k tokens · 47 s · checking 3 of 5: «A note longer than 200 characters is refused with a message.»')
  assert.ok(quoted.indexOf('8.2k') < quoted.indexOf('«'))
})

test('time is worded by the templates `line` hands: the band divides the seconds alone, and words no unit itself', () => {
  const cases: [number, string][] = [[0, '0 s'], [42, '42 s'], [59, '59 s'], [60, '1 m'], [100, '1 m 40 s'], [120, '2 m'],
    [3599, '59 m 59 s'], [3600, '60 m'], [47.9, '47 s'], [-3, '0 s']] // as frameloop/words.py's duration
  for (const [seconds, said] of cases) assert.equal(duration(seconds, UNITS), said, String(seconds))
  const other = { seconds: '{n} sec', minutes: '{n} min', both: '{m} min {n} sec' }
  assert.equal(duration(100, other), '1 min 40 sec')
  assert.equal(duration(100, unitsOf(undefined)), '1:40') // none handed: the bare numbers, never a word of the band's
  assert.equal(nowText({ ...NOW, spent: '' }, 1047, unitsOf({ seconds: '{n}s' })), `${LABELS.spinner[7]} ${LABELS.name} · checking 2 of 5 · 47s`)
})

test('at rest the line ends with what the checks of this session spent, and draws nothing of a spend of naught', () => {
  assert.equal(restText(lineOf(live('', { open: 5, fulfilled: 1 }, { spent: '175.0k tokens' }))), 'frame-loop · 1 of 6 passed · 175.0k tokens')
  assert.equal(restText(lineOf(live('', { open: 5, fulfilled: 1 }, { spent: '12 model calls' }))), 'frame-loop · 1 of 6 passed · 12 model calls')
  for (const spent of ['', {}, { tokens: 175000, calls: 40 }, 3]) { // said by `line`, else nothing
    const drawn = restText(lineOf(live('', { open: 5, fulfilled: 1 }, { spent })))
    assert.equal(drawn, 'frame-loop · 1 of 6 passed', JSON.stringify(spent))
  }
  assert.equal(isQuiet(lineOf(live('', {}, { spent: '' }))), true)
  assert.equal(isQuiet(lineOf(live('', {}, { spent: '68.7k tokens' }))), true) // no plan: a spend alone bears no value
  assert.equal(restText(lineOf(live('', {}, { spent: '68.7k tokens' }))), 'frame-loop') // nor beside nothing
})

test('a run whose hook went silent, or passed its limit, ends without a word', () => {
  assert.equal(isEnded(NOW, NOW.at + STALE_SECONDS), false)
  assert.equal(isEnded(NOW, NOW.at + STALE_SECONDS + 1), true)
  assert.equal(isEnded({ ...NOW, at: 1599 }, 1601), true)
  assert.equal(nowText(NOW, NOW.at + STALE_SECONDS + 1, UNITS), `${LABELS.name} · ${NOW.said} · ${LABELS.ended}`)
  assert.equal(lineOf(live('', {}, { now: { ...NOW, began: 'soon' } })).now, null) // what is not in its form is nothing
})

test('an ended state and a live run’s spend and time all stand before quoted words', () => {
  const said = 'checking 3 of 5: «' + 'x'.repeat(300) + '»'
  const ended = nowText({ said, began: 1, at: 40, until: 50, spent: '8.2k tokens', ended: LABELS.ended }, 100, UNITS)
  assert.ok(ended.indexOf(LABELS.ended) < ended.indexOf('«'))
  const running = nowText({ said, began: 1, at: 99, until: 200, spent: '8.2k tokens' }, 100, UNITS)
  assert.ok(running.indexOf('8.2k tokens') < running.indexOf('«'))
  assert.ok(running.indexOf('1 m 39 s') < running.indexOf('«'))
})

test('a run whose process is gone says why in place of ending without a word, and a silent one is asked again', () => {
  const stopped = lineOf(live('', {}, { now: { ...NOW, ended: 'stopped before it finished' } })).now!
  assert.equal(isEnded(stopped, NOW.at + 1), true) // `line` found its process gone: ended at once
  assert.equal(nowText(stopped, NOW.at + 1, UNITS), `${LABELS.name} · ${NOW.said} · stopped before it finished`)
  assert.deepEqual(lineOf(live('', {}, { now: { ...NOW, ended: '' } })).now, NOW) // no cause: none kept
  const silent = lineOf(live('', {}, { now: NOW }))
  assert.equal(askAgain(silent, NOW.at + STALE_SECONDS + 1, NOW.at), true) // no write follows a stopped hook
  assert.equal(askAgain(silent, NOW.at + STALE_SECONDS + 1, NOW.at + 2), false) // asked again a moment ago
  assert.equal(askAgain(silent, NOW.at + 1, 0), false) // it still runs
  assert.equal(askAgain(lineOf(live('', {}, { now: { ...NOW, ended: 'stopped before it finished' } })), 5000, 0), false)
  assert.equal(askAgain(lineOf(live('', {})), 5000, 0), false) // nothing runs
})

test('what the hooks no longer write is not read: no maker counted in what runs, and no steps raised to open', () => {
  const made = lineOf(live('', {}, { now: { ...NOW, maker: 3, records: 12, tokens: 8214, writer: 1 }, raised: ['12'] }))
  assert.deepEqual(made.now, NOW) // its counts are `line`'s to say: the band keeps only what it was handed said
  assert.equal(nowText(made.now!, 1000, made.units), `${LABELS.spinner[0]} ${LABELS.name} · checking 2 of 5 · 8.2k tokens · 0 s`)
  assert.equal('raised' in made, false)
})

test('/frame-loop shows the line at rest with no count of naught, the alert, each standing fault and what runs', () => {
  const whole = commandText(lineOf(TYPICAL), 0).split('\n')
  assert.deepEqual(whole, [restText(lineOf(TYPICAL))]) // never the turn's routine sentence
  assert.doesNotMatch(whole[0] ?? '', /(^|\s)0 (?!of )/) // no naught
  const left = 'frame-loop: .frame/frame.json · not JSON; left out until mended'
  const faulty = lineOf(live('A line.', { open: 1 }, { now: NOW, alert: 'frame-loop: a hand changed it.', faults: [left, 3], flags: { leftout: 1 } }))
  const running = commandText(faulty, 1047).split('\n')
  assert.deepEqual(running, [restText(faulty), 'frame-loop: a hand changed it.', left, nowText(NOW, 1047, UNITS)])
  assert.ok((running[0] ?? '').endsWith(`${many(1, LABELS.flags.leftout)}`), running[0]) // the flag at rest, while it stands
  const open = ['  · open  2  Notes can be exported.', 3]
  const listed = lineOf(live('A line.', { open: 1, fulfilled: 1 }, { tasks: open }))
  assert.deepEqual(commandText(listed, 0).split('\n'), [restText(listed), '  · open  2  Notes can be exported.']) // each open task
})

test('a name that holds the word ready stays on the band; the tool’s own ready never does', () => {
  assert.equal(lineOf(live('frame-loop · get-ready · 1 open', { open: 1 })).line, 'frame-loop · get-ready · 1 open')
  assert.equal(lineOf(live('frame-loop · ready · 1 open', { open: 1 })).line, 'frame-loop · 1 open')
  assert.equal(lineOf(live('frame-loop: ready: nothing under the frame is open', { open: 0 })).line, '')
})

test('/frame-loop never answers with the tool’s name alone, whatever state its line is in', () => {
  const states: Record<string, string> = {
    'no line at all': '',
    'a line with every count naught': live('', { open: 0, fulfilled: 0, rest: 0 }),
    'stopped for the filters': live('frame-loop: Git filters · not trusted here.', {}, { alert: 'frame-loop: Git filters · not trusted here.' }),
    'a fault alone': live('', {}, { faults: ['frame-loop: .frame/frame.json · not JSON; left out until mended'] }),
    'a run going on': live('', {}, { now: NOW }),
    'open tasks alone': live('', {}, { tasks: ['  · open  1  Notes can be exported.'] }),
    'counts': live('Checked.', { open: 1, fulfilled: 1 }),
  }
  for (const [state, text] of Object.entries(states)) {
    const said = answered(commandText(lineOf(text), 1000))
    assert.ok(said.trim() && said.trim() !== LABELS.name, `${state}: «${said}»`)
    assert.ok(!said.split('\n').some(row => row.trim() === LABELS.name), `${state}: a row of the name alone`)
  }
  // nothing else to say and no proposal held: no plan, the check as `line` gave it, then what can be typed
  const noPlan = (more: Record<string, unknown>) => answered(commandText(lineOf(live('', {}, more)), 0))
  assert.equal(noPlan({ check: true }), `no plan\n${usageRows}`)
  assert.equal(noPlan({ check: false }), `no plan · check off\n${usageRows}`)
  assert.equal(answered(commandText(lineOf(''), 0)), `no plan\n${usageRows}`) // the check not known: not said
  assert.equal(answered(commandText(lineOf(live('', {}, { check: true })), 0, true)), usageText) // a proposal held: the pane says what waits
})

test('/frame-loop tells the additions beside the tasks, and the line above the prompt never does', () => {
  const rows = ['  ◦ addition  «The search now saves each query.»', '              search.js:2']
  const more = { added: ['1 addition'], tasks: rows, check: true }
  const held = lineOf(live('frame-loop · 1 of 1 task passed', { fulfilled: 1 }, more))
  assert.equal(answered(commandText(held, 0)).split('\n').slice(0, 3).join('\n'), ['1 of 1 passed · 1 addition', ...rows].join('\n'))
  const plain = lineOf(live('frame-loop · 1 of 1 task passed', { fulfilled: 1 }, { check: true }))
  assert.deepEqual([held.line, restFlags(held)], [plain.line, restFlags(plain)])
  assert.deepEqual(lineOf(live('', {}, { added: 'one' })).added, []) // anything but a list of texts counts nothing
  assert.deepEqual(lineOf(live('', {}, { added: [1, '1 addition'] })).added, ['1 addition'])
})

test('all that the command line answers of the line reaches the band', () => {
  const verb = (readFileSync(new URL('../../frameloop/__main__.py', import.meta.url), 'utf-8').split('\ndef line(')[1] ?? '').split('\ndef ')[0] ?? ''
  const names = [...verb.matchAll(/^ {12}"(\w+)": /gm)].map(each => each[1] ?? '')
  assert.ok(names.includes('tension') && names.includes('added') && names.length > 12, names.join())
  const answer = Object.fromEntries(names.map(name => [name, name === 'line' ? '' : name === 'check' ? true : { [name]: 1 }]))
  const kept = JSON.parse(lineOfRan({ exitCode: 0, stdout: JSON.stringify(answer), stderr: '' }))
  assert.deepEqual(names.filter(name => JSON.stringify(kept[name]) !== JSON.stringify(answer[name])), [])
})

test('/frame-loop on and off switch only by the person’s hand', () => {
  assert.deepEqual(commandOf('', false), { kind: 'show' })
  assert.deepEqual(commandOf(' OFF ', true), { kind: 'switch', to: 'off' })
  assert.deepEqual(commandOf('on', true), { kind: 'switch', to: 'on' })
  assert.deepEqual(commandOf('off', false), { kind: 'say', text: LABELS.personOnly })
  assert.deepEqual(commandOf('review', true), { kind: 'say', text: usageText })
})

test('/frame-loop again gives one more attempt by its name, and only by the person’s hand', () => {
  assert.deepEqual(commandOf('again', true), { kind: 'again', of: '' })
  assert.deepEqual(commandOf(' again  3FA2c1 ', true), { kind: 'again', of: '3fa2c1' })
  assert.deepEqual(commandOf('again 3fa2c1', false), { kind: 'say', text: LABELS.personOnly })
  for (const said of ['again 3fa2c1 yes', 'again --given', 'againx', 'again;x']) assert.deepEqual(commandOf(said, true), { kind: 'say', text: usageText })
})

test('a session id names a file only when it is plain', () => {
  assert.equal(isPlain('5d608460-dcb6-f138'), true)
  for (const id of ['', '../escape', 'a/b', 'a.json', 'x'.repeat(129)]) assert.equal(isPlain(id), false, id)
  for (const id of ['CON', 'con', 'com1', 'LPT9', 'Upper']) assert.equal(isPlain(id, true), false, id)
  assert.equal(isPlain('5d608460-dcb6-f138', true), true)
  assert.equal(isPlain('Upper', false), true)
})

test('a line is never drawn with the word ready, whatever a file says', () => {
  const l = lineOf(JSON.stringify({ line: 'frame-loop: this turn changed the work · 3 held · ready: nothing under the frame is open', tension: { open: 0 } }))
  assert.equal(l.line, 'frame-loop: this turn changed the work · 3 held')
})

test('each flag the band counts says its count with its own noun, one or more', () => {
  const at = (flags: Record<string, number>) => restText(lineOf(live('', { open: 1 }, { flags })))
  assert.equal(at({ off: 1 }), `${LABELS.name} · 1 open · ${LABELS.checkOff}`) // the switch, said once and never counted
  assert.ok(at({ outside: 1 }).endsWith(' · 1 file outside the plan'), at({ outside: 1 }))
  assert.ok(at({ unlike: 1 }).endsWith(' · 1 file not as approved'), at({ unlike: 1 }))
  assert.ok(at({ unlike: 2 }).endsWith(' · 2 files not as approved'), at({ unlike: 2 }))
  assert.ok(at({ unplanned: 1 }).endsWith(' · 1 file changed outside a task'), at({ unplanned: 1 }))
  assert.ok(at({ unplanned: 2 }).endsWith(' · 2 files changed outside a task'), at({ unplanned: 2 }))
  assert.ok(at({ unlinked: 1 }).endsWith(' · 1 file’s changes weren’t linked to a task'), at({ unlinked: 1 }))
  assert.ok(at({ unlinked: 2 }).endsWith(' · 2 files’ changes weren’t linked to a task'), at({ unlinked: 2 }))
  assert.ok(at({ failing: 1 }).endsWith(' · 1 command or rule failed'), at({ failing: 1 }))
  assert.ok(at({ failing: 2 }).endsWith(' · 2 commands or rules failed'), at({ failing: 2 }))
  assert.ok(at({ leftout: 2 }).endsWith(' · 2 frame files left out'), at({ leftout: 2 }))
})

test('the check as `line` answered it reaches the bare command through the band\'s own read of the answer', () => {
  const answer = { line: '', tension: {}, flags: {}, alert: null, now: null, spent: '', check: false }
  const l = lineOf(lineOfRan({ exitCode: 0, stdout: JSON.stringify(answer), stderr: '' }))
  assert.equal(l.check, false)
  assert.ok(answered(commandText(l, 0)).includes(LABELS.checkOff)) // the switch off, said where there is no plan
})

test('an alert of several lines keeps its lines apart, each made safe to draw', () => {
  const said = 'frame-loop: a first line\nframe-loop · a second line\u0007'
  assert.equal(lineOf(live('x', { open: 1 }, { alert: said })).alert, 'frame-loop: a first line\nframe-loop · a second line�')
  assert.ok(!lineOf(live('x', { open: 1 }, { alert: said })).alert.includes('⏎')) // never run together with a mark
})

test('a standing fault of several lines keeps them apart in what /frame-loop says', () => {
  const fault = 'frame-loop: .frame/frame.json · not as approved · open\n  - Add a --tz option to clock.py.'
  const l = lineOf(live('x', { open: 1 }, { faults: [fault] }))
  assert.deepEqual(l.faults, [fault])
  assert.ok(commandText(l, 0).split('\n').includes('  - Add a --tz option to clock.py.'))
})

// The band at rest, as a plan's tasks stand: its counts and spend go to /frame-loop, and the line above the prompt keeps
// only what asks for the person's eye.
const PARTS = { parts: { tasks: 3 } }
const NOTICE = `${LABELS.name} · ${many(10, LABELS.flags.unplanned)}`

test('at rest the band draws no task counts and no spend', () => {
  const open = lineOf(live(TURN, { open: 2, fulfilled: 1, rest: 0 }, { ...PARTS, spent: '12.3k tokens' }))
  assert.equal(restFlags(open), '')
  assert.equal(isQuiet(open), true) // tasks open, nothing for the eye: nothing above the prompt
  assert.ok(commandText(open, 1).includes('1 of 3 tasks passed · 2 open · 12.3k tokens')) // /frame-loop keeps them all
  const flagged = lineOf(live(TURN, { open: 2, fulfilled: 1, rest: 0 }, { ...PARTS, spent: '12.3k tokens', flags: { outside: 3 } }))
  assert.equal(restFlags(flagged), ` · ${many(3, LABELS.flags.outside)}`)
  assert.equal(isQuiet(flagged), false)
})

test('the spinner draws only while a check runs', () => {
  const resting = lineOf(live(TURN, { open: 1, fulfilled: 2, rest: 0 }, PARTS))
  assert.equal(isQuiet(resting), true)
  assert.ok(!LABELS.spinner.some(glyph => restFlags(resting).includes(glyph)))
  const running = lineOf(live(TURN, { open: 1, fulfilled: 2, rest: 0 }, { ...PARTS, now: NOW }))
  assert.equal(isQuiet(running), false)
  assert.ok(LABELS.spinner.some(glyph => nowText(running.now!, 1041, running.units).startsWith(glyph)))
})

test('a settled plan is not drawn again above the prompt', () => {
  for (const tension of [{ open: 0, fulfilled: 3, rest: 0 }, { open: 0, fulfilled: 1, rest: 2 }]) {
    const l = lineOf(live(TURN, tension, { ...PARTS, spent: '1.1m tokens' }))
    assert.equal(isQuiet(l), true, JSON.stringify(tension)) // its block in the transcript told it once
  }
  assert.ok(commandText(lineOf(live(TURN, { open: 0, fulfilled: 1, rest: 2 }, PARTS)), 1).includes('3 of 3 tasks settled · 1 passed · 2 closed by you'))
})

test('a settled plan with only files changed while no piece was carried draws nothing', () => {
  const l = lineOf(live(TURN, { open: 0, fulfilled: 3, rest: 0 }, { ...PARTS, flags: { unplanned: 10 }, alert: NOTICE, spent: '1.1m tokens' }))
  assert.equal(alertOf(l), '')
  assert.equal(restFlags(l), '')
  assert.equal(isQuiet(l), true)
  assert.ok(commandText(l, 1).includes('10 files changed outside a task')) // /frame-loop still counts them
  const open = lineOf(live(TURN, { open: 1, fulfilled: 2, rest: 0 }, { ...PARTS, flags: { unplanned: 10 }, alert: NOTICE }))
  assert.equal(alertOf(open), NOTICE) // during open work they still show
  assert.equal(restFlags(open), ` · ${many(10, LABELS.flags.unplanned)}`)
  const other = lineOf(live(TURN, { open: 0, fulfilled: 3, rest: 0 }, { ...PARTS, flags: { unplanned: 10 }, alert: `${NOTICE} · and more` }))
  assert.equal(alertOf(other), `${NOTICE} · and more`) // only that notice word for word is left to the block
})

test('warnings, failures, open again, files outside the plan and the check off still draw', () => {
  const flags = { off: 1, opened: 1, outside: 2, failing: 1, leftout: 1, unlike: 1 }
  const l = lineOf(live(TURN, { open: 0, fulfilled: 3, rest: 0 }, { ...PARTS, flags, alert: 'frame-loop: holds · another hand wrote it' }))
  assert.equal(isQuiet(l), false)
  assert.equal(alertOf(l), 'frame-loop: holds · another hand wrote it')
  for (const piece of [LABELS.checkOff, `${many(1, LABELS.flags.opened)}`, `${many(2, LABELS.flags.outside)}`, `${many(1, LABELS.flags.failing)}`, `${many(1, LABELS.flags.leftout)}`, `${many(1, LABELS.flags.unlike)}`]) {
    assert.ok(restFlags(l).includes(piece), piece)
  }
})

test('an approval confirmation draws dim for five seconds, then leaves', () => {
  assert.equal(CLOSING_SECONDS, 5) // a glance: the transcript keeps the approval
  const closing = `${LABELS.name} · ${LABELS.approved} ${many(2, LABELS.tasks)} in notes`
  const drawn = { ...EMPTY, closing }
  assert.equal(step(drawn, { type: 'faded', closing }).state.closing, '') // its time drawn: gone
  const later = `${LABELS.name} · ${LABELS.approved} ${many(1, LABELS.tasks)} in notes`
  assert.equal(step({ ...EMPTY, closing: later }, { type: 'faded', closing }).state.closing, later) // a later one stands its own time
  assert.deepEqual(step(drawn, { type: 'faded', closing }).effects, [])
})

test('the band tells files not linked to a task as the turn did', () => {
  const turn = 'frame-loop · 3 files’ changes weren’t linked to a task' // words.not_linked(3), the turn's own line
  const l = lineOf(live(TURN, { open: 1, fulfilled: 0, rest: 0 }, { ...PARTS, flags: { unlinked: 3 }, alert: turn }))
  assert.equal(restFlags(l), ' · 3 files’ changes weren’t linked to a task')
  assert.equal(alertOf(l), turn) // its first refresh and every later one say the same
  const settledNow = lineOf(live(TURN, { open: 0, fulfilled: 1, rest: 0 }, { ...PARTS, flags: { unlinked: 3 }, alert: turn }))
  assert.deepEqual([alertOf(settledNow), restFlags(settledNow)], ['', '']) // its block told it once
})

test('the command tells files outside a task as the turn did', () => {
  const l = lineOf(live(TURN, { open: 1, fulfilled: 0, rest: 0 }, { ...PARTS, flags: { unplanned: 3, unlinked: 2 } }))
  const first = commandText(l, 1).split('\n')[0]!
  assert.ok(first.includes('3 files changed outside a task'), first) // words.outside_plan(3)
  assert.ok(first.includes('2 files’ changes weren’t linked to a task'), first) // words.not_linked(2)
  assert.ok(!first.includes('no piece carried'), first) // the precise reason is the session's alone
})

test('an idle warning names the files and reopened tasks while the command keeps the full account', () => {
  const tension = { open: 3, fulfilled: 5, rest: 1 }
  const alert = 'frame-loop · 3 files changed outside a task' // the hook's notice, word for word
  const l = lineOf(live(TURN, tension, { ...PARTS, flags: { opened: 1, unplanned: 3 }, alert, spent: '2.2m tokens' }))
  assert.equal(restFlags(l), ' · 1 open again · 3 files changed outside a task')
  assert.equal(alertOf(l), LABELS.name + restFlags(l)) // the notice on its first refresh: the line drawn at rest
  assert.equal(alertOf({ ...l, alert: `${alert}!` }), `${alert}!`) // a warning with any other detail keeps it
  assert.equal(commandText(l, 1).split('\n')[0],
    'frame-loop · 6 of 9 tasks settled · 5 passed · 1 closed by you · 3 open · 1 open again · 3 files changed outside a task · 2.2m tokens')
})
