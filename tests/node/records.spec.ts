// The band's line over the records of one real project, kept as the public main drew it and as this tree drew it now.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import { lineOf, restText } from '../../hooks/band/line'

const records = new URL('../records/', import.meta.url)

for (const name of ['main-left', 'now']) {
  test(`the band's line from ${name} is kept word for word`, () => {
    const answer = readFileSync(new URL(`${name}/line.json`, records), 'utf-8')
    const expected = readFileSync(new URL(`${name}/band.txt`, records), 'utf-8').trimEnd()
    assert.equal(restText(lineOf(answer)), expected)
  })
}
