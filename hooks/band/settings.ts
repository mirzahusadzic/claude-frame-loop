// The settings pane: who reviews the person's steps, and who they may pick, with nothing written before Save. Pure, as
// the picker is: what the verb answered in, what is drawn and the words for the person's own hand out.
import type { Choice, Offer } from '../../types'
import { cells } from './cells'
import { list, parsed, str, type Ran } from './frameloop'
import { LABELS } from './labels'
import { answered } from './line'
import { shown } from './view'

export const SESSION = 'session' // the session's own model, as the verb takes it
export const LEFT = '-' // the effort left to the model: a value of the list, and no effort's name
const LIST_CELLS = 4 // what the host draws around the row its list shows: a margin, and the mark of the list
export type Pick = { model: string } | { effort: string }
export const UNASKED: Offer = { now: '', router: '', choices: [], model: '', effort: '', refused: '' }
export type Option = { value: string; label: string }

const choiceOf = (x: unknown): Choice | null => {
  const c = (x !== null && typeof x === 'object' ? x : {}) as Record<string, unknown>
  const model = c.model === null ? SESSION : typeof c.model === 'string' ? c.model : ''
  return model ? { model, said: str(c.said), efforts: list(c.efforts).map(str).filter(Boolean) } : null
}
const offered = (s: Offer) => s.choices.find(c => c.model === s.model)

// The pane as the verb's answer opens it: who reviews now is picked, where it is still offered; null where the verb
// answered no choices.
export const settingsOf = (ran: Ran): Offer | null => {
  const said = ran.exitCode === 0 ? parsed(ran) : null
  const choices: Choice[] = []
  for (const c of list(said?.choices).map(choiceOf)) if (c && !choices.some(had => had.model === c.model)) choices.push(c)
  if (!said || !choices.length) return null
  const now = (said.reviewer ?? { model: SESSION }) as Record<string, unknown>
  const blank: Offer = { ...UNASKED, now: str(said.said), router: str(said.router), choices }
  return picked(picked(blank, { model: str(now.model) }), { effort: str(now.effort) || LEFT })
}

// A pick in one of the two lists, on screen alone. An effort the model picked does not take is left to the model.
export const picked = (s: Offer, to: Pick): Offer => {
  const next = { ...s, ...to, refused: '' }
  const efforts = offered(next)?.efforts
  if (!efforts || ('effort' in to && to.effort !== LEFT && !efforts.includes(to.effort))) return s
  return { ...next, effort: efforts.includes(next.effort) ? next.effort : LEFT }
}
export const refusedOf = (s: Offer, said: string): Offer => ({ ...s, refused: said })

// What Save gives the person's own hand: the model and how hard it thinks where they picked it, a word each, or the
// session's own; '' where nothing is picked.
export const saves = (s: Offer): string => (s.effort === LEFT ? s.model : [s.model, s.effort].filter(Boolean).join(' '))

// What is drawn: who reviews now, which is so until Save; the two lists, the second only for a model that is told how
// hard to think; the model picked whole, where the host's list has to cut its line in a pane `width` cells wide, since
// its end says who gets the code and who pays; why the router offers nothing; why the last Save was refused; and the
// keys that act in every state.
export const settingsScreen = (s: Offer, width = Infinity) => {
  const efforts = offered(s)?.efforts ?? []
  const said = shown(offered(s)?.said ?? '')
  const { tab, next, enter, change, esc, close } = LABELS.keys
  return {
    now: `${shown(answered(s.now))} · ${LABELS.here}`,
    router: shown(s.router),
    models: s.choices.map((c): Option => ({ value: c.model, label: shown(c.said) })),
    model: s.model || undefined,
    whole: cells(`${LABELS.reviewer}: ${said}`) + LIST_CELLS > width ? said : '',
    efforts: efforts.length ? [{ value: LEFT, label: LABELS.left }, ...efforts.map((e): Option => ({ value: e, label: e }))] : [],
    effort: s.effort || undefined,
    refused: shown(answered(s.refused)),
    keys: [[tab, next], [enter, change], [esc, close]].map(key => key.join(' ')).join(' · '),
  }
}
