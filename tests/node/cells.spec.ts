// Text measured as a terminal draws it: in cells, by the characters a person sees.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { cells, chars, padTo, tailIn } from '../../hooks/band/cells'

test('a wide or fullwidth character and a wide emoji take two cells; a mark, a joiner and a selector none', () => {
  for (const [text, width] of [
    ['notes', 5], ['标签', 4], ['ノート', 6], ['메모', 4], ['Ａ', 2], ['ｱ', 1], ['　', 2], ['😀', 2], ['🎉', 2],
    ['e\u0301', 1], ['\u0301', 0], ['\u200d', 0], ['\ufe0f', 0], ['\u1112\u1161\u11ab', 2], ['a\u0308b', 2],
  ] as const) assert.equal(cells(text), width, `${text.codePointAt(0)!.toString(16)}`)
})

test('an emoji sequence is one character of two cells: a tone, a selector, a flag, a family joined', () => {
  for (const text of ['👍🏽', '❤️', '🇸🇪', '👨\u200d👩\u200d👧', '🧑\u200d⚕️', '🏳️\u200d🌈', '1️⃣']) {
    assert.deepEqual(chars(text), [text], text)
    assert.equal(cells(text), 2, text)
  }
  assert.deepEqual(chars('a👍🏽b🇸🇪🇳🇴c'), ['a', '👍🏽', 'b', '🇸🇪', '🇳🇴', 'c'])
  assert.deepEqual(chars('a\u200db'), ['a\u200d', 'b']) // a joiner joins only pictographs
})

test('a cut falls between characters, never inside one, and fits the cells it was given', () => {
  assert.equal(tailIn('文件名字.md', 6), '字.md')
  assert.equal(tailIn('🇸🇪🇳🇴', 3), '🇳🇴')
  assert.equal(tailIn('a👍🏽b', 2), 'b')
  assert.equal(tailIn('a👍🏽b', 3), '👍🏽b')
  assert.equal(tailIn('au lait cafe\u0301', 4), 'cafe\u0301')
  assert.equal(tailIn('notes', 3), 'tes')
  assert.equal(padTo('标签', 6), '  ')
  assert.equal(padTo('标签', 3), '')
})
