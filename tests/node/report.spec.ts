// The person's report at a turn's end: each line split where its words begin, so a long one goes on under them.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { hung } from '../../hooks/band/line'
import { cells } from '../../hooks/band/cells'

// As the Python side lays it (tests/test_report_columns.py).
const REPORT = [
  'frame-loop · 1 of 2 tasks passed · 47 s · 4 model calls, 73.7k tokens',
  '  ✓ passed          9  Notes are listed  in the order they came.',
  '  ✗ failed         10  Notes can be exported.',
  '    ! not reviewed     The export writes one file per note. · no lines changed',
  '                       «The changed lines write every note  into one file.»',
  '  ◦ concurrency        nothing found in this change',
  '    reviewer           sonnet at medium',
  '  3 files’ changes weren’t linked to a task',
  'Claude goes on with these.',
]

test('each line of a report is split where its words begin, in one column, whatever stands in the words', () => {
  const split = REPORT.map(hung)
  assert.deepEqual(split.map(each => each.lead + each.words), REPORT) // nothing of it is lost
  assert.deepEqual(split.map(each => each.words), [
    REPORT[0]!,
    'Notes are listed  in the order they came.',
    'Notes can be exported.',
    'The export writes one file per note. · no lines changed',
    '«The changed lines write every note  into one file.»',
    'nothing found in this change',
    'sonnet at medium',
    '3 files’ changes weren’t linked to a task',
    'Claude goes on with these.',
  ])
  assert.deepEqual(split.map(each => cells(each.lead)), [0, 23, 23, 23, 23, 23, 23, 2, 0])
})

test('a line of words with two spaces far in hangs by the room before it, never by half the screen', () => {
  const line = '  3 files’ changes weren’t linked to a task  as they were made'
  assert.deepEqual(hung(line), { lead: '  ', words: line.trim() })
})
