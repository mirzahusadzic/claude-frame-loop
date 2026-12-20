// The Python side's answers and stored files, as the band reads them.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { argvOf, digestsOf, droppedOf, failure, fieldsText, leavesOf, lockedOf, pathOf, proposalOf, proposedOf, restoredOf, revisionOf, saidOf, sameDigests, shownNow, shownOf, whereOf, writtenOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'

const ran = (stdout: unknown, exitCode = 0, stderr = '') => ({ exitCode, stdout: typeof stdout === 'string' ? stdout : JSON.stringify(stdout), stderr })

test('each verb runs through the plugin’s own launcher, never a python3 of the project’s path', () => {
  assert.deepEqual(argvOf('/the/plugin', 'switch', ['off'], false), ['/the/plugin/hooks/hand.sh', 'switch', 'off'])
  assert.deepEqual(argvOf('/the/plugin', 'where', [], false), ['/the/plugin/hooks/hand.sh', 'where'])
  assert.deepEqual(argvOf('C:\\Program Files\\frame-loop\\', 'where', [], true), ['bash', 'C:/Program Files/frame-loop/hooks/hand.sh', 'where'])
  assert.equal(pathOf('C:\\plug\\', 'live', 'a.json'), 'C:/plug/live/a.json')
  assert.equal(pathOf('', 'drafts', 'a.json'), 'drafts/a.json')
})

test('where names the folder, or nothing, and why in the sentence it refused with', () => {
  assert.equal(whereOf(ran({ folder: '/m/.frame/claude/app-0123456789abcdef/' })), '/m/.frame/claude/app-0123456789abcdef')
  assert.equal(whereOf(ran({ folder: 'C:\\m\\.frame\\claude\\app-0123456789abcdef\\' })), 'C:/m/.frame/claude/app-0123456789abcdef')
  assert.equal(whereOf(ran({ folder: '/m' }, 1)), '')
  assert.equal(whereOf(ran({ folder: '/m\n/x' })), '')
  assert.equal(whereOf(ran('not json')), '')
  const refused = ran({ folder: null, said: 'A made-up refusal: no repository here.' }, 1)
  assert.equal(whereOf(refused), '')
  assert.equal(failure(refused), 'A made-up refusal: no repository here.')
})

test('propose: faults go back as the answer; a stored one by its id; a refusal by its sentence; else a failure', () => {
  assert.deepEqual(proposedOf(ran({ id: 'p1', path: '/x', faults: ['claim 2 says two things', { item: 3 }], said: 'Two faults.' }, 1)), {
    kind: 'faults', text: 'Two faults.\nclaim 2 says two things\n{"item":3}',
  })
  assert.deepEqual(proposedOf(ran({ id: 'p1', path: '/x', faults: [], said: 'Stored.' })), { kind: 'stored', id: 'p1', said: 'Stored.' })
  assert.deepEqual(proposedOf(ran({ id: null, path: null, faults: ['a row too long'], said: 'Not kept.', rules: 'The prompt.', laid: 'd1' }, 1)), {
    kind: 'faults', text: 'Not kept.\na row too long', rules: 'The prompt.', laid: 'd1',
  }) // sent in one call with no prompt seen: the prompt comes beside the faults
  assert.deepEqual(proposedOf(ran('', 2, 'Traceback: boom\n')), { kind: 'failed', text: 'Traceback: boom' })
  assert.deepEqual(proposedOf(ran({ faults: [] }, 0)), { kind: 'failed', text: '{"faults":[]}' })
  assert.deepEqual(proposedOf(ran('', 3)), { kind: 'failed', text: `${LABELS.exitCode} 3` })
  assert.deepEqual(proposedOf(ran({ id: null, path: null, faults: [], said: 'A made-up refusal.' }, 1)), { kind: 'refused', text: 'A made-up refusal.' })
  assert.deepEqual(proposedOf(ran({ id: null, path: null, faults: [], afresh: true, said: 'No request.' }, 1)), { kind: 'refused', text: 'No request.', afresh: true })
})

test('propose: rows that look like several claims are faults it marks as such, and a proposal is known again by its fields', () => {
  const back = { id: null, path: null, faults: ['frame-loop: propose · «a; b»: may say more than one thing'], several: true, said: 'Not kept yet.' }
  assert.deepEqual(proposedOf(ran(back, 1)), { kind: 'faults', text: 'Not kept yet.\nframe-loop: propose · «a; b»: may say more than one thing', several: true })
  assert.equal(fieldsText({ kind: 'frame', items: [{ words: 'a', of: 'b' }] }), fieldsText({ items: [{ of: 'b', words: 'a' }], kind: 'frame' }))
  assert.notEqual(fieldsText({ items: [{ words: 'a' }, { words: 'b' }] }), fieldsText({ items: [{ words: 'b' }, { words: 'a' }] }))
})

test('approve: its sentence when it wrote, the sentence it refused with, or its words when it failed', () => {
  assert.deepEqual(writtenOf('p1', ran({ written: ['.frame/frame.json'], approved: 2, said: 'I approve two claims.' })), { type: 'written', id: 'p1', said: 'I approve two claims.', closing: '' })
  const refused = { written: [], approved: 0, said: 'Nothing is written: a made-up refusal.' }
  assert.deepEqual(writtenOf('p1', ran(refused, 1)), { type: 'unwritten', id: 'p1', text: refused.said })
  assert.deepEqual(writtenOf('p1', ran(refused, 1, 'a stray warning')), { type: 'unwritten', id: 'p1', text: refused.said })
  assert.deepEqual(writtenOf('p1', ran('', 1, 'locked')), { type: 'unwritten', id: 'p1', text: 'locked' })
  assert.deepEqual(writtenOf('p1', ran({ written: [] })), { type: 'unwritten', id: 'p1', text: '{"written":[]}' })
})

test('switch: its sentence, the sentence it refused with, or why it could not run', () => {
  assert.equal(saidOf(ran({ switch: 'off', said: 'The reading is off here.' }), 'switch'), 'The reading is off here.')
  assert.equal(saidOf(ran({ switch: 'off', said: 'A made-up refusal inside a hook.' }, 1), 'switch'), 'A made-up refusal inside a hook.')
  assert.equal(saidOf(ran('', 1, 'no module named frameloop'), 'switch'), 'frame-loop: switch · could not run · no module named frameloop')
})

test('look: a word set aside says its one line; any other answer, or one that failed, says none', () => {
  const ran = (stdout: string, exitCode = 0) => ({ stdout, stderr: '', exitCode })
  assert.equal(droppedOf(ran('{"restored": [], "dropped": true, "said": "Set aside."}')), 'Set aside.')
  assert.equal(droppedOf(ran('{"restored": ["switch"], "said": "Put back."}')), '')
  assert.equal(droppedOf(ran('{"restored": [], "dropped": true, "said": "Set aside."}', 1)), '')
})

test('a stored proposal of any shape reads as texts and lists', () => {
  assert.equal(proposalOf(null, 'x'), null)
  assert.equal(proposalOf([1], 'x'), null)
  const p = proposalOf({ title: 7, items: [{ words: ['a', 'b'], step: 'one step' }, 'not an item'], holds: 'none', split: { parts: [{ place: 'src/a' }], holes: 'none' }, options: [{}] }, 'x')
  assert.deepEqual(p, { // a field no plan holds, as a split or options, is not read
    id: 'x', kind: '', place: '',
    items: [
      { words: '["a","b"]', owner: '', ask: '', lid: '', under: [], parts: [], on: [] },
      { words: '', owner: '', ask: '', lid: '', under: [], parts: [], on: [] },
    ],
    holds: [], reason: null, found: [],
  })
  const rests = [{ kind: 'lines', path: 'notes.py', from: 1, to: 2 }, { kind: 'lines', path: 'notes.py', from: 5, to: 5 },
    { kind: 'item', id: 'UP1' }, { kind: 'lines', path: 7 }, 'not a rest']
  const found = proposalOf({ items: [], found: [{ id: 'F1', words: 7, provenance: 'declared', rests }, 'not an item'] }, 'x')
  assert.deepEqual(found?.found, [ // the files it rests on, each once, by the lines of them it names
    { lid: 'F1', words: '7', declared: true, rested: false, paths: ['notes.py', '7'] },
    { lid: '', words: '', declared: false, rested: false, paths: [] },
  ])
})

test('a close keeps each task its reason names, as one word or a list', () => {
  const proposal = proposalOf({ kind: 'close', place: '', items: [], holds: [], reason: { words: 'As they stand.', about: ['A.', 'B.'] } }, 'x')
  assert.deepEqual(proposal?.reason, { words: 'As they stand.', about: ['A.', 'B.'] })
})

test('propose answers with the prompt that lays a request out, and keeps nothing', () => {
  assert.deepEqual(proposedOf(ran({ id: null, path: null, faults: [], lay: 'Lay it out.', laid: 'abc', said: 'Nothing kept.' })),
    { kind: 'lay', lay: 'Lay it out.', laid: 'abc', said: 'Nothing kept.' })
  assert.equal(proposedOf(ran({ id: null, lay: 'Lay it out.', laid: '' })).kind, 'failed') // no digest: no prompt to send back
  assert.equal(proposedOf(ran({ id: '3', said: 'Kept.' })).kind, 'stored')
})

test('show answers the plan by its own digest and the switch of the check it read; a digest is of the text alone', async () => {
  const proposal = { kind: 'piece', place: '', title: 'T', items: [{ words: 'W' }], holds: [], split: null, options: null, reason: null }
  const digest = await shownNow(JSON.stringify(proposal))
  assert.ok(/^[0-9a-f]{64}$/.test(digest), digest) // as the Python side's sha256 of the bytes: no examination beside it
  assert.deepEqual(shownOf(ran({ proposal, shown: digest, check: 'on', settled: [] }), '1'),
    { proposal: proposalOf(proposal, '1'), shown: digest, check: 'on', settled: [], leaves: [] })
  assert.equal(shownOf(ran({ proposal, shown: digest }), '1')?.check, 'off') // anything else: off
  assert.equal(shownOf(ran({ proposal }), '1'), null) // no digest: not shown
})

test('show keeps a reader plan whose calls are all tasks', () => {
  const proposal = { kind: 'piece', place: '', title: 'T', items: [], holds: [] }
  const reads = { parts: 0, tasks: 1, calls: 12 }
  assert.deepEqual(shownOf(ran({ proposal, shown: 'a'.repeat(64), check: 'on', reads }), '1')?.reads, reads)
})

test('the digests the band keeps as a witness: read from a good answer alone, and held the same in any order', () => {
  const d = { 'approved.json': 'a1', switch: null }
  assert.deepEqual(digestsOf(ran({ digests: d })), d)
  for (const bad of [ran({ digests: d }, 1), ran({ digests: [1] }), ran({ digests: { switch: 3 } }), ran('not json'), ran({})])
    assert.equal(digestsOf(bad), null)
  assert.equal(sameDigests({ switch: null, 'approved.json': 'a1' }, d), true)
  for (const other of [{ 'approved.json': 'a2', switch: null }, { 'approved.json': 'a1' }, null, 'a1', undefined])
    assert.equal(sameDigests(other, d), false)
})

test('a look that could not run says so in one line, the tool named once and one colon in it, with why', () => {
  const said = restoredOf(ran('', 1, 'no module named frameloop'))
  assert.equal(said, `${LABELS.cannotLook} · no module named frameloop`)
  for (const inner of ['frame-loop: look · refused · lock held', 'frame-loop: look · refused · lock held']) {
    const told = restoredOf(ran({ restored: [], said: inner }, 1)) // a fault of the command line's inside the band's
    assert.equal(told, `${LABELS.cannotLook} · refused · lock held`)
    assert.equal((told.match(/:/g) ?? []).length, 1, told)
  }
  assert.equal(restoredOf(ran({ restored: [], said: '' })), '') // nothing put back: nothing said
})

test('a look the lock refused is known as such, and no other refusal is', () => {
  assert.equal(lockedOf(ran({ restored: [], locked: true, said: 'frame-loop: look · refused · lock held' }, 1)), true)
  assert.equal(lockedOf(ran({ restored: [], said: 'frame-loop: look · refused · lock held' }, 1)), false)
  assert.equal(lockedOf(ran({ restored: [], locked: true }, 0)), false)
})

test('show leaves read omitted rows as the picker draws them, nothing where none left', async () => {
  assert.deepEqual(leavesOf(['add keeps every tag in order.', 7, null]), ['add keeps every tag in order.'])
  assert.deepEqual(leavesOf(undefined), [])
  const proposal = { kind: 'piece', place: '', title: 'T', items: [{ words: 'W' }], holds: [], split: null, options: null, reason: null }
  const digest = await shownNow(JSON.stringify(proposal))
  assert.deepEqual(shownOf(ran({ proposal, shown: digest, check: 'on', settled: [], leaves: ['Left out.'] }), '1')?.leaves, ['Left out.'])
  assert.deepEqual(shownOf(ran({ proposal, shown: digest, check: 'on', settled: [] }), '1')?.leaves, [])
})

test('show reads a revision as the picker draws it: the checks held before as a proposal\'s are, and each count', () => {
  const before = [{ words: 'The list tests pass.', command: 'test -f pass', piece: 'Notes keep their order.' }, { words: 'README stays.', untouched: ['README.md'] }]
  assert.deepEqual(revisionOf({ before, counts: { new: [1, 0], revised: [0, 2], carried: [3, 1] } }), {
    before: [
      { words: 'The list tests pass.', detail: 'test -f pass', byCommand: true, piece: 'Notes keep their order.' },
      { words: 'README stays.', detail: 'README.md', byCommand: false, piece: '' },
    ],
    counts: { new: [1, 0], revised: [0, 2], carried: [3, 1] },
  })
  assert.deepEqual(revisionOf({ counts: { new: [-1, 'x'] } })?.counts, { new: [0, 0], revised: [0, 0], carried: [0, 0] }) // nothing read is none
  for (const none of [null, undefined, [], 'x']) assert.equal(revisionOf(none), undefined) // a new plan's null
  const proposal = { kind: 'piece', place: '', title: 'T', items: [], holds: [] }
  assert.equal(shownOf(ran({ proposal, shown: 'a'.repeat(64), check: 'on', revision: null }), '1')?.revision, undefined)
  assert.deepEqual(shownOf(ran({ proposal, shown: 'a'.repeat(64), check: 'on', revision: { before: [], counts: {} } }), '1')?.revision,
    { before: [], counts: { new: [0, 0], revised: [0, 0], carried: [0, 0] } })
})
