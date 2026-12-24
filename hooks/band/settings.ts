// The settings pane: who reviews the person's steps, the plan's rows and each lens, and who they may pick, with nothing
// written before Save. Pure, as the picker is: what the verb answered in, what is drawn and the words for the person's
// own hand out.
import type { Choice, Limit, Look, Offer, Recipe } from '../../types'
import { cells, padTo } from './cells'
import { list, obj, parsed, str, type Ran } from './frameloop'
import { LABELS } from './labels'
import { answered } from './line'
import { nameOf, shown, wrap } from './view'

export const SESSION = 'session' // the session's own model, as the verb takes it
export const SCOPE = 'scope' // the plan's own rows; and picked for a lens, whoever reviews them
export const LEFT = '-' // the effort left to the model: a value of the list, and no effort's name
export const EVERY = 'every' // how often a lens's own reviewer is asked: at every version of a step
export const ONCE = 'once' // or once a step, as the verb takes it after the reviewer
export const NONE = '-' // no limit: a value of its list, and no amount
const MONEY = 'usd' // the limit only a reviewer takes whose price bounds what a call costs
const LIST_CELLS = 4 // what the host draws around the row its list shows: a margin, and the mark of the list
export type Pick = { of: string } | { model: string } | { effort: string } | { often: string } | { limit: string; to: string } | { recipe: string }
const NOBODY: Choice = { model: '', who: '', said: '', efforts: [], priced: false }
export const UNASKED: Offer = { router: '', at: '', same: NOBODY, often: {}, limits: [], recipe: '', recipes: [], choices: [], lenses: [], of: SCOPE, refused: '' }
export type Option = { value: string; label: string }

const modelOf = (x: unknown): string => (x === null ? SESSION : typeof x === 'string' ? x : '')
const choiceOf = (x: unknown): Choice => {
  const c = obj(x)
  return { model: modelOf(c.model), who: str(c.who), said: str(c.said), efforts: list(c.efforts).map(str).filter(Boolean), priced: c.priced === true }
}
const limitOf = (x: unknown): Limit => {
  const l = obj(x)
  const offers = list(l.offers).map(obj).map(o => ({ value: str(o.value), said: str(o.said), whole: str(o.whole) }))
  return { name: str(l.name), asked: str(l.asked), none: str(l.none), offers: offers.filter(o => o.value) }
}
const amount = (x: unknown): string => (typeof x === 'number' ? `${x}` : '')
const amountsOf = (s: Offer, l: Record<string, unknown>) => Object.fromEntries(s.limits.map(({ name }) => [name, amount(l[name])]))
const recipeOf = (s: Offer) => (x: unknown): Recipe => {
  const r = obj(x)
  const sets = list(r.sets).map(obj).map(l => ({ name: str(l.name), model: modelOf(l.model), effort: str(l.effort) || LEFT, often: l.once === true ? ONCE : EVERY, limits: amountsOf(s, l) }))
  return { name: str(r.name), said: str(r.said), needs: str(r.needs), sets }
}
const lookOf = (s: Offer): Look | undefined => s.lenses.find(l => l.name === s.of)
// What the lists offer the lens shown: every reviewer, and for a lens beside Scope to go with the plan's rows first.
const offers = (s: Offer): Choice[] => (s.of === SCOPE ? s.choices : [s.same, ...s.choices])
const offered = (s: Offer, model?: string) => offers(s).find(c => c.model === model)
// Whether a lens may be asked less often than the plan's rows: only one with a reviewer of its own.
const ownOf = (l?: Look): boolean => !!l && l.name !== SCOPE && !!l.model && l.model !== SCOPE
// The limits a lens may be given: none but with a reviewer of its own, and money only for one that can be held to it,
// or that is held to it now, so a Save while the router is away never drops it unseen.
const limitsOf = (s: Offer, l?: Look): Limit[] =>
  !l || !ownOf(l) ? [] : s.limits.filter(each => each.name !== MONEY || offered(s, l.model)?.priced || l.limits[MONEY])
// A reviewer as the verb takes it: the model, how hard it thinks where that is said, how often it is asked where that
// is not at every version, and each limit after its name; '' for none.
const wordsOf = (s: Offer, l: Look): string => {
  if (!l.model) return ''
  const held = limitsOf(s, l).flatMap(each => (l.limits[each.name] ? [each.name, l.limits[each.name]!] : []))
  return [l.model, l.effort === LEFT ? '' : l.effort, ownOf(l) && l.often === ONCE ? ONCE : '', ...held].filter(Boolean).join(' ')
}

// The pane as the verb's answer opens it, on Scope: who reviews each lens now is picked, where it is still offered; null
// where the verb answered no choices.
export const settingsOf = (ran: Ran): Offer | null => {
  const said = ran.exitCode === 0 ? parsed(ran) : null
  const choices: Choice[] = []
  for (const c of list(said?.choices).map(choiceOf)) if (c.model && !choices.some(had => had.model === c.model)) choices.push(c)
  if (!said || !choices.length) return null
  let s: Offer = { ...UNASKED, router: str(said.router), at: str(said.at), same: choiceOf(said.same), choices,
    limits: list(said.limits).map(limitOf).filter(each => each.name && each.offers.length),
    often: Object.fromEntries(Object.entries(obj(said.often)).map(([name, word]) => [name, str(word)])) }
  for (const l of list(said.lenses).map(obj)) {
    const now = typeof l.reviewer === 'object' && l.reviewer ? obj(l.reviewer) : { model: modelOf(l.reviewer) }
    const [model, effort] = [modelOf(now.model), str(now.effort) || LEFT]
    const limits = amountsOf(s, l)
    const look: Look = { name: str(l.name), who: str(l.who), said: str(l.said), was: '', model: '', effort: '', often: l.once === true ? ONCE : EVERY, limits }
    look.was = wordsOf(s, { ...look, model, effort })
    s = picked(picked({ ...s, of: look.name, lenses: [...s.lenses, look] }, { model }), { effort })
  }
  return { ...s, of: SCOPE, recipe: str(said.recipe), recipes: list(said.recipes).map(recipeOf(s)).filter(r => r.name) }
}
// A recipe filled in, on screen alone: each check as it says, and every lens it says nothing of with the plan's rows.
const filled = (s: Offer, r: Recipe): Offer => {
  const next = s.lenses.reduce((held, l) => {
    const to = r.sets.find(set => set.name === l.name)
    const picks: Pick[] = [{ of: l.name }, { model: to?.model ?? SCOPE }, { effort: to?.effort ?? LEFT }, { often: to?.often ?? EVERY },
      ...s.limits.map(({ name }) => ({ limit: name, to: to?.limits[name] || NONE }))]
    return picks.reduce(picked, held)
  }, s)
  return { ...next, of: s.of, refused: '' }
}
const same = (a: Offer, b: Offer): boolean => a.lenses.every((l, n) => wordsOf(a, l) === wordsOf(b, b.lenses[n]!))

// A lens to pick for, a pick for it in one of the lists, or a recipe for all of them, on screen alone. An effort the model picked does not
// take is left to the model, how often it is asked and its limits are picked only for a reviewer of its own, and one
// that cannot be held to an amount of money keeps none of another's.
export const picked = (s: Offer, to: Pick): Offer => {
  if ('of' in to) return s.lenses.some(l => l.name === to.of) ? { ...s, of: to.of, refused: '' } : s
  if ('recipe' in to) {
    const r = s.recipes.find(each => each.name === to.recipe)
    return !r ? s : r.needs ? { ...s, refused: r.said } : filled(s, r) // one whose reviewer is not there says so alone
  }
  const mine = lookOf(s)
  if ('limit' in to) {
    const each = limitsOf(s, mine).find(l => l.name === to.limit)
    if (!mine || !(to.to === NONE ? each : each?.offers.some(o => o.value === to.to))) return s
    const limits = { ...mine.limits, [to.limit]: to.to === NONE ? '' : to.to }
    return { ...s, refused: '', lenses: s.lenses.map(l => (l === mine ? { ...mine, limits } : l)) }
  }
  const next = { ...mine, ...to } as Look
  const efforts = offered(s, next.model)?.efforts
  if (!mine || !efforts || ('effort' in to && to.effort !== LEFT && !efforts.includes(to.effort))) return s
  if ('often' in to && !(ownOf(mine) && [EVERY, ONCE].includes(to.often))) return s
  const look = { ...next, effort: efforts.includes(next.effort) ? next.effort : LEFT }
  if (mine.model && next.model !== mine.model && look.limits[MONEY] && !offered(s, next.model)?.priced) look.limits = { ...look.limits, [MONEY]: '' }
  return { ...s, refused: '', lenses: s.lenses.map(l => (l === mine ? look : l)) }
}
export const refusedOf = (s: Offer, said: string): Offer => ({ ...s, refused: said })

// What Save gives the person's own hand, a lens each, '' for the plan's rows: each reviewer they changed, or where they
// changed none the one shown, so Save still says who reviews; none where nothing is picked.
export const saves = (s: Offer): { of: string; to: string }[] => {
  const all = s.lenses.filter(l => l.model).map(l => ({ l, to: wordsOf(s, l) }))
  const changed = all.filter(({ l, to }) => to !== l.was)
  return (changed.length ? changed : all.filter(({ l }) => l.name === s.of)).map(({ l, to }) => ({ of: l.name === SCOPE ? '' : l.name, to }))
}
// One written: it is no change of theirs any more, so a Save after a refusal writes the others alone.
export const savedOf = (s: Offer, of: string, to: string): Offer =>
  ({ ...s, lenses: s.lenses.map(l => (l.name === (of || SCOPE) ? { ...l, was: to } : l)) })

// A lens's own row: its name, who reviews it now, and beside that who was picked in its place, until Save; what a pane
// `width` cells wide has no room for goes on under who reviews.
const rowOf = (s: Offer, l: Look, wide: number, width: number): string => {
  const who = offered({ ...s, of: l.name }, l.model)?.who ?? ''
  const hard = l.effort === LEFT ? who : s.at.replace('{model}', () => who).replace('{effort}', () => l.effort)
  const held = limitsOf(s, l).map(each => each.offers.find(o => o.value === l.limits[each.name])?.whole)
  const pick = [hard, ownOf(l) && l.often === ONCE ? s.often[ONCE] : '', ...held].filter(Boolean).join(' · ')
  const now = [l.who, ...(l.model && wordsOf(s, l) !== l.was ? [pick] : [])].map(shown).join(LABELS.down)
  const lead = `${l.name === s.of ? LABELS.cursor : ' '} ${nameOf(l)}${padTo(nameOf(l), wide)}   `
  return `${lead}${wrap(now, width - cells(lead) - 1).join(`\n${' '.repeat(cells(lead))}`)}`
}

// What is drawn: who reviews the lens shown, which is so until Save; a row for each lens, where there is more than the
// plan's rows; the lists, the second only for a model that is told how hard to think, and only for a lens with a
// reviewer of its own how often it is asked and each of its limits; the model picked whole, where the host's list has
// to cut its line in a pane `width` cells wide, since its end says who gets the code and who pays; why the router
// offers nothing; the recipes, the one the picks are now shown; why the last Save was refused; and the keys that act in
// every state.
export const settingsScreen = (s: Offer, width = Infinity) => {
  const mine = lookOf(s)
  const at = offered(s, mine?.model)
  const efforts = at?.efforts ?? []
  const said = shown(at?.said ?? '')
  const wide = Math.max(0, ...s.lenses.map(l => cells(nameOf(l))))
  const { tab, next, enter, change, esc, close } = LABELS.keys
  return {
    now: `${shown(answered(mine?.said ?? ''))} · ${LABELS.here}`,
    lenses: s.lenses.length > 1 ? s.lenses.map(l => ({ name: l.name, on: l === mine, text: rowOf(s, l, wide, width) })) : [],
    router: shown(s.router),
    models: offers(s).map((c): Option => ({ value: c.model, label: shown(c.said) })),
    model: mine?.model || undefined,
    whole: cells(`${LABELS.reviewer}: ${said}`) + LIST_CELLS > width ? said : '',
    efforts: efforts.length ? [{ value: LEFT, label: LABELS.left }, ...efforts.map((e): Option => ({ value: e, label: e }))] : [],
    effort: mine?.effort || undefined,
    asked: shown(s.often.asked ?? ''),
    oftens: ownOf(mine) ? [EVERY, ONCE].filter(o => s.often[o]).map((o): Option => ({ value: o, label: shown(s.often[o]!) })) : [],
    often: mine?.often,
    limits: limitsOf(s, mine).map(l => ({ name: l.name, asked: shown(l.asked), value: mine!.limits[l.name] || NONE,
      options: [{ value: NONE, label: shown(l.none) }, ...l.offers.map((o): Option => ({ value: o.value, label: shown(o.said) }))] })),
    asks: shown(s.recipe),
    recipes: s.recipes.map((r): Option => ({ value: r.name, label: shown(r.said) })),
    recipe: s.recipes.find(r => !r.needs && same(s, filled(s, r)))?.name,
    saves: saves(s).length > 0,
    refused: shown(answered(s.refused)),
    keys: [[tab, next], [enter, change], [esc, close]].map(key => key.join(' ')).join(' · '),
  }
}
