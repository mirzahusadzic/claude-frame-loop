// The settings pane where the session moves on to another project while it is open: it stays the pane of the project it
// was opened in, whatever is picked there, so Save has where to write.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { Ran } from '../../hooks/band/frameloop'
import { listed, picked, refusedOf, savedOf, saves, settingsOf } from '../../hooks/band/settings'
import type { Offer, Place } from '../../types'

const NOTES: Place = { folder: '/machine/notes-1', root: '/work/notes', name: 'notes' }
const own = (model: string) => ({ model, efforts: ['low', 'medium'], who: model, said: model })
const LARGE = 'openrouter/made-up/large'
const said = {
  reviewer: { model: 'opus', effort: 'medium' }, said: 'reviewer', router: null, choices: [own('opus'), own(LARGE)], same: own('scope'),
  lenses: [{ name: 'scope', reviewer: { model: 'opus', effort: 'medium' } }, { name: 'security', reviewer: 'scope' }],
  recipe: 'recipe', recipes: [{ name: 'two', said: 'two', needs: '', sets: [{ name: 'security', model: LARGE, effort: 'low' }] }],
}
const answer: Ran = { exitCode: 0, stderr: '', stdout: JSON.stringify(said) }

test('the pane keeps the project it was opened in through every pick, so Save writes there', () => {
  const opened = settingsOf(answer, NOTES)
  assert.deepEqual(opened?.place, NOTES)
  const steps: ((s: Offer) => Offer)[] = [
    s => picked(s, { of: 'security' }), s => listed(s, 'model'), s => picked(s, { model: LARGE }), s => picked(s, { effort: 'low' }),
    s => picked(s, { recipe: 'two' }), s => refusedOf(s, 'refused'), s => savedOf(s, 'security', `${LARGE} low`),
  ]
  let s = opened!
  for (const step of steps) {
    s = step(s)
    assert.deepEqual(s.place, NOTES)
  }
  const save = saves(picked(picked(opened!, { of: 'security' }), { model: LARGE }))
  assert.deepEqual(save, [{ of: 'security', to: LARGE }]) // the words of a Save name no project
})
