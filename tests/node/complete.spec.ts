// What the prompt offers as a word after /frame-loop is typed, and the list the same words stand in.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import { answered, commandOf, commandText, completions, lineOf, usageRows, usageText } from '../../hooks/band/line'

const words = (text: string, cursor = text.length) => completions(text, cursor).map(row => row.text)
const ALL = ['on', 'off', 'settings', 'again']

test('each word that fits the letters typed is offered, with what it does', () => {
  assert.deepEqual(words('/frame-loop s'), ['settings'])
  assert.deepEqual(words('/frame-loop o'), ['on', 'off'])
  assert.deepEqual(words('/frame-loop of'), ['off'])
  assert.deepEqual(words('/frame-loop ag'), ['again'])
  assert.deepEqual(words('/frame-loop   SET'), ['settings']) // as the command itself takes any case and any blanks
  for (const word of ALL) {
    const [row] = completions(`/frame-loop ${word.slice(0, -1)}`, 11 + word.length)
    assert.equal(row!.text, word)
    assert.ok(row!.description.split(' ').length > 3, row!.description) // what it does, not its name alone
  }
})

test('nothing is offered once the word is whole, nor for one that fits none', () => {
  for (const word of ALL) assert.deepEqual(words(`/frame-loop ${word}`), [], word)
  for (const text of ['/frame-loop x', '/frame-loop son', '/frame-loop ', '/frame-loop', '/frame-loop again 3']) assert.deepEqual(words(text), [], text)
})

test('nothing is offered elsewhere in a prompt', () => {
  for (const text of ['s', 'o', '/frame-loops o', '/other s', 'type /frame-loop s', 'first\n/frame-loop s', '/frame-loop\ns', '/frame-loop on s']) {
    assert.deepEqual(words(text), [], text)
  }
  assert.deepEqual(words('/frame-loop settings', 13), []) // the cursor inside a word: taking a row would double its end
  assert.deepEqual(words('/frame-loop s and more', 13), []) // more is typed behind it, so it is no command yet
  assert.deepEqual(words('/frame-loop s  ', 13), ['settings'])
})

test('the list gives each word it knows and what that does, in columns', () => {
  const rows = usageRows.split('\n')
  assert.deepEqual(rows.map(row => row.split(/ {2,}/)[0]), ['/frame-loop', ...ALL.map(word => `/frame-loop ${word}`)])
  assert.equal(new Set(rows.map(row => cells(/^.*? {2,}/.exec(row)![0]))).size, 1) // each says what it does from one column on
  for (const row of rows) assert.ok(cells(row) <= 80, row)
  for (const word of ALL) { // what is listed is taken, and what is offered says what the list says
    assert.notEqual(commandOf(word, true).kind, 'say', word)
    const [row] = completions(`/frame-loop ${word.slice(0, -1)}`, 11 + word.length)
    assert.ok(rows.some(each => each.endsWith(`  ${row!.description}`)), word)
  }
})

test('an unknown word and no plan are answered with that list', () => {
  assert.deepEqual(commandOf('review', true), { kind: 'say', text: usageText })
  assert.equal(answered(commandText(lineOf(''), 0)), `${LABELS.noPlan}\n${usageRows}`)
  // The host puts «frame-loop: » before the first line, so that line is never one of the list, or its columns break.
  assert.equal(usageText.split('\n').slice(1).join('\n'), usageRows)
  assert.ok(!usageText.startsWith('/'))
})
