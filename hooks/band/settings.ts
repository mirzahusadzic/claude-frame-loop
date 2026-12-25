// The settings pane: who reviews the person's steps, the plan's rows and each lens, and who they may pick, with nothing
// written before Save. Pure, as the picker is: what the verb answered in, what is drawn and the words for the person's
// own hand out.
import type { Choice, Limit, Look, Offer, Place, Recipe } from '../../types'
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
export const LIST_IN = '  ' // how far a model stands in from the head of its group
const LIST_CELLS = 4 // what the host draws around the row its list shows: a margin, and the mark of the list
export type Pick = { of: string } | { model: string } | { effort: string } | { often: string } | { limit: string; to: string } | { recipe: string }
const NOBODY: Choice = { model: '', who: '', costs: '', said: '', efforts: [], priced: false }
export const UNASKED: Offer = { router: '', at: '', same: NOBODY, often: {}, limits: [], recipe: '', recipes: [], choices: [], lenses: [], of: SCOPE, refused: '', list: false }
export type Option = { value: string; label: string }
export type Group = { head: string; rows: { value: string; text: string; on: boolean }[] }

const modelOf = (x: unknown): string => (x === null ? SESSION : typeof x === 'string' ? x : '')
const choiceOf = (x: unknown): Choice => {
  const c = obj(x)
  return { model: modelOf(c.model), who: str(c.who), costs: str(c.costs), said: str(c.said), efforts: list(c.efforts).map(str).filter(Boolean), priced: c.priced === true }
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

// The pane as the verb's answer opens it, on Scope, in the project it was asked in: who reviews each lens now is picked,
// where it is still offered; null where the verb answered no choices.
export const settingsOf = (ran: Ran, place?: Place): Offer | null => {
  const said = ran.exitCode === 0 ? parsed(ran) : null
  const choices: Choice[] = []
  for (const c of list(said?.choices).map(choiceOf)) if (c.model && !choices.some(had => had.model === c.model)) choices.push(c)
  if (!said || !choices.length) return null
  let s: Offer = { ...UNASKED, place, router: str(said.router), at: str(said.at), same: choiceOf(said.same), choices,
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
// that cannot be held to an amount of money keeps none of another's. Any pick closes the list of models.
export const picked = (held: Offer, to: Pick): Offer => {
  const s = held.list ? { ...held, list: false } : held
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
// The list of models opened, or closed with nothing picked.
export const listed = (s: Offer, list: boolean): Offer => (s.list === list ? s : { ...s, list })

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

// Every model at once, a row each under who gets the code and who pays, the groups in the order they are offered.
const groupsOf = (s: Offer): Group[] => {
  const groups = new Map<string, Group['rows']>()
  for (const c of offers(s)) {
    const on = c.model === lookOf(s)?.model
    const row = { value: c.model, text: `${on ? LABELS.cursor : ' '} ${shown(c.who)}`, on }
    groups.set(shown(c.costs), [...(groups.get(shown(c.costs)) ?? []), row])
  }
  return [...groups].map(([head, rows]) => ({ head, rows }))
}
const reviewerOf = (s: Offer): string =>
  `${LABELS.reviewer}: ${shown(offered(s, lookOf(s)?.model)?.said ?? '')} ${s.list ? LABELS.folds : LABELS.unfolds}`
// The most rows the pane takes in a width, each text wrapped as the host wraps it: with its list of models open, where
// it draws nothing else to pick, or closed, a row each list, Save and the keys.
export const settingsRows = (s: Offer, width: number): number => {
  const tall = (texts: string[]) => texts.flatMap(x => x.split('\n')).reduce((n, x) => n + wrap(x, Math.max(1, width - 1)).length, 0)
  const at = settingsScreen(s, width)
  const top = tall([at.now, ...at.lenses.map(l => l.text), ...[at.router].filter(Boolean), reviewerOf(s)])
  const list = tall(groupsOf(s).flatMap(g => [g.head, ...g.rows.map(r => `${LIST_IN}${r.text}`)]))
  const rest = tall([at.refused].filter(Boolean)) + [at.efforts, at.oftens, at.recipes].filter(each => each.length).length + s.limits.length + 1
  return top + Math.max(list, rest) + tall([at.keys])
}

// What is drawn: who reviews the lens shown, which is so until Save; a row for each lens, where there is more than the
// plan's rows; the lists, the second only for a model that is told how hard to think, and only for a lens with a
// reviewer of its own how often it is asked and each of its limits; why the router offers nothing; the recipes, the one
// the picks are now shown; why the last Save was refused; and the keys that act in every state. Where the pane has the
// `rows` for every model at once (`full`), the models are the pane's own list: who is picked, and under it while it is
// open each model in its group. Else they are the host's list, which shows a few and scrolls, and the model picked
// stands whole under it where it has to cut its line in a pane `width` cells wide, since its end says who pays.
export const settingsScreen = (s: Offer, width = Infinity, rows = 0) => {
  const mine = lookOf(s)
  const at = offered(s, mine?.model)
  const efforts = at?.efforts ?? []
  const said = shown(at?.said ?? '')
  const wide = Math.max(0, ...s.lenses.map(l => cells(nameOf(l))))
  const full = rows > 0 && rows >= settingsRows(s, width)
  const { tab, next, enter, change, esc, close } = LABELS.keys
  return {
    now: `${shown(answered(mine?.said ?? ''))} · ${LABELS.here}`,
    lenses: s.lenses.length > 1 ? s.lenses.map(l => ({ name: l.name, on: l === mine, text: rowOf(s, l, wide, width) })) : [],
    router: shown(s.router),
    full,
    reviewer: reviewerOf(s),
    groups: full && s.list ? groupsOf(s) : [],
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
