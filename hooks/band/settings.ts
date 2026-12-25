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
const LIST_IN = '  ' // how far what a list offers stands in from the row it opens under
const AT_PICK = -1 // the page of an open list that holds what is picked
export type Pick = { of: string } | { model: string } | { effort: string } | { often: string } | { limit: string; to: string } | { recipe: string }
const NOBODY: Choice = { model: '', who: '', costs: '', said: '', efforts: [], priced: false }
// What a press asks of the pane: a pick, a list opened or closed, another page of it, or Save.
export type Press = Pick | { list: string } | { page: number } | { save: true }
export const UNASKED: Offer = { router: '', at: '', same: NOBODY, often: {}, limits: [], limited: '', recipe: '', recipes: [], choices: [], lenses: [], of: SCOPE, refused: '', list: '', page: AT_PICK, row: '' }
// What a list offers, under a head where it has more than one kind of thing; a row of the pane with such a list under
// it, by what it is of and what is picked; and a line as drawn, one that can be pressed saying what for.
export type Group = { head: string; rows: { key: string; text: string; on: boolean; to: Pick }[] }
export type Row = { key: string; label: string; value: string; groups: Group[] }
export type Line = { key: string; text: string; tone?: 'bold' | 'dim' | 'warning'; to?: Press }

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
    limits: list(said.limits).map(limitOf).filter(each => each.name && each.offers.length), limited: str(said.limited),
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
  return { ...next, of: s.of, row: s.row, refused: '' }
}
const same = (a: Offer, b: Offer): boolean => a.lenses.every((l, n) => wordsOf(a, l) === wordsOf(b, b.lenses[n]!))

// A lens to pick for, a pick for it in one of the lists, or a recipe for all of them, on screen alone. An effort the model picked does not
// take is left to the model, how often it is asked and its limits are picked only for a reviewer of its own, and one
// that cannot be held to an amount of money keeps none of another's. A pick closes the list it was made in, but for the
// limits, which are three in one list.
export const picked = (held: Offer, to: Pick): Offer => {
  const s = 'limit' in to ? held : listed(held, '')
  if ('of' in to) return s.lenses.some(l => l.name === to.of) ? { ...s, of: to.of, row: '', refused: '' } : s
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
// The list under a row opened, at the page of what is picked, or with '' the open one closed; the row it stands under
// is kept, as the keys go back to it.
export const listed = (s: Offer, list: string): Offer => (s.list === list ? s : { ...s, list, page: AT_PICK, row: list || s.list })
// What a press makes of the pane, but for Save: the row of an open list closes it.
export const pressed = (s: Offer, to: Press): Offer =>
  'list' in to ? listed(s, to.list === s.list ? '' : to.list) : 'page' in to ? { ...s, page: to.page } : 'save' in to ? s : picked(s, to)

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

// What each list offers: every reviewer, under who gets the code and who is billed; how hard one thinks; how often it is
// asked; and each limit under what it is of.
const modelsOf = (s: Offer): Group[] => {
  const groups = new Map<string, Group['rows']>()
  for (const c of offers(s)) {
    const row = { key: `model-${c.model}`, text: shown(c.who), on: c.model === lookOf(s)?.model, to: { model: c.model } }
    groups.set(shown(c.costs), [...(groups.get(shown(c.costs)) ?? []), row])
  }
  return [...groups].map(([head, rows]) => ({ head, rows }))
}
const hardOf = (effort: string): string => (effort === LEFT ? LABELS.left : effort)
// The pane's rows, a list under each: who reviews the lens shown, as they are picked or, where they are not offered now,
// as they review; how hard they think, for one that is told; and only for a reviewer of a lens's own how often they are
// asked and their limits, each in a line where it is set. Then the recipes, the one the picks are now shown.
const rowsOf = (s: Offer): Row[] => {
  const mine = lookOf(s)
  const at = offered(s, mine?.model)
  const limits = limitsOf(s, mine)
  const held = limits.flatMap(l => l.offers.filter(o => o.value === mine?.limits[l.name]).map(o => o.whole))
  const recipe = s.recipes.find(r => !r.needs && same(s, filled(s, r)))
  const rows: Row[] = [
    { key: 'model', label: LABELS.reviewer, value: at?.who ?? mine?.who ?? '', groups: modelsOf(s) },
    { key: 'effort', label: LABELS.thinks, value: hardOf(mine?.effort ?? LEFT), groups: [{ head: '',
      rows: (at?.efforts.length ? [LEFT, ...at.efforts] : []).map(effort => ({ key: `effort-${effort}`, text: hardOf(effort), on: effort === mine?.effort, to: { effort } })) }] },
    { key: 'often', label: s.often.asked ?? '', value: s.often[mine?.often ?? EVERY] ?? '', groups: [{ head: '',
      rows: (ownOf(mine) ? [EVERY, ONCE] : []).filter(o => s.often[o]).map(often => ({ key: `often-${often}`, text: shown(s.often[often]!), on: often === mine?.often, to: { often } })) }] },
    { key: 'limits', label: s.limited, value: held.join(' · ') || (limits[0]?.none ?? ''), groups: limits.map(l => ({ head: shown(l.asked),
      rows: [{ value: NONE, said: l.none }, ...l.offers].map(o => ({ key: `limit-${l.name}-${o.value}`, text: shown(o.said), on: o.value === (mine!.limits[l.name] || NONE), to: { limit: l.name, to: o.value } })) })) },
    { key: 'recipe', label: s.recipe, value: recipe?.said ?? '', groups: [{ head: '',
      rows: s.recipes.map(r => ({ key: `recipe-${r.name}`, text: shown(r.said), on: r === recipe, to: { recipe: r.name } })) }] },
  ]
  return rows.filter(r => r.groups.some(g => g.rows.length)).map(r => ({ ...r, label: shown(r.label), value: shown(r.value) }))
}

// How many rows a line takes in a pane `width` cells wide, wrapped as the host wraps it.
const tall = (lines: Line[], width: number): number =>
  lines.flatMap(l => l.text.split('\n')).reduce((n, x) => n + wrap(x, Math.max(1, width - 1)).length, 0)
const offeredLine = (r: Group['rows'][number]): Line => ({ key: r.key, text: `${LIST_IN}${r.on ? LABELS.cursor : ' '} ${r.text}`, to: r.to })
// An open list in pages of at most `room` rows, one at least of what it offers in each, the head of a kind again on
// each page it goes on to.
const pagesOf = (groups: Group[], width: number, room: number): Line[][] => {
  const pages: Line[][] = [[]]
  for (const [n, g] of groups.entries()) {
    const head: Line[] = g.head ? [{ key: `head-${n}`, text: g.head, tone: 'dim' }] : []
    for (const [k, r] of g.rows.entries()) {
      const page = pages.at(-1)!
      const more = [...(k ? [] : head), offeredLine(r)]
      if (page.some(l => l.to) && tall([...page, ...more], width) > room) pages.push([...head, offeredLine(r)])
      else page.push(...more)
    }
  }
  return pages
}
// The list as drawn in `room` rows: all of it where it fits, else the page asked for, at first the one that holds what is
// picked, and a row that says how many stand above and below it and shows the next page, the first again after the last.
const listIn = (s: Offer, groups: Group[], width: number, room: number): Line[] => {
  const [whole, ...others] = pagesOf(groups, width, room)
  if (!others.length) return whole!
  const pages = pagesOf(groups, width, Math.max(1, room - 1))
  const on = groups.flatMap(g => g.rows).find(r => r.on)?.key
  const at = s.page === AT_PICK ? Math.max(0, pages.findIndex(page => page.some(l => l.key === on))) : s.page % pages.length
  const count = (some: Line[][]) => some.flat().filter(l => l.to).length
  const sides = [[LABELS.above, count(pages.slice(0, at))], [LABELS.below, count(pages.slice(at + 1))]] as const
  const said = sides.filter(([, n]) => n).map(([way, n]) => `${way} ${n} ${LABELS.more}`).join(' · ')
  return [...pages[at]!, { key: 'more', text: `${LIST_IN}  ${said}`, to: { page: (at + 1) % pages.length } }]
}

// What is drawn in a pane `width` cells wide with `rows` rows, a line each: who reviews the lens shown, which is so until
// Save; a row for each lens, where there is more than the plan's rows; why the router offers nothing; the rows with
// their lists; who gets the code and who is billed; why the last Save was refused; Save; and the keys that act in every
// state. While a list is open nothing stands under it but the keys, and where the pane is too short for it all, only
// its own row above it. `first` is the line the keys go to.
export const settingsScreen = (s: Offer, width = Infinity, rows = Infinity) => {
  const mine = lookOf(s)
  const wide = Math.max(0, ...s.lenses.map(l => cells(nameOf(l))))
  const { tab, next, enter, change, esc, close } = LABELS.keys
  const now = `${shown(answered(mine?.said ?? ''))} · ${LABELS.here}`
  const has = rowsOf(s)
  const open = has.find(r => r.key === s.list)
  const label = Math.max(0, ...has.map(r => cells(r.label)))
  const lineOf = (r: Row): Line => {
    const lead = `${r.label}${padTo(r.label, label)}   `
    const value = `${r.value}${r.value ? ' ' : ''}${r === open ? LABELS.folds : LABELS.unfolds}`
    return { key: r.key, text: `${lead}${wrap(value, width - cells(lead) - 1).join(`\n${' '.repeat(cells(lead))}`)}`, to: { list: r.key } }
  }
  const text = (key: string, said: string, tone?: Line['tone']): Line[] => (said ? [{ key, text: said, tone }] : [])
  const top = text('now', now, 'bold')
  const lenses: Line[] = s.lenses.length > 1 ? s.lenses.map(l => ({ key: `lens-${l.name}`, text: rowOf(s, l, wide, width), to: { of: l.name } })) : []
  const router = text('router', shown(s.router), 'warning')
  const keys = text('keys', [[tab, next], [enter, change], [esc, close]].map(key => key.join(' ')).join(' · '), 'dim')
  const save: Line[] = saves(s).length ? [{ key: 'save', text: LABELS.save, to: { save: true } }] : []
  const under = [...text('costs', shown(offered(s, mine?.model)?.costs ?? ''), 'dim'), ...text('refused', shown(answered(s.refused)), 'warning'), ...save]
  if (!open) return { now, rows: has, first: has.some(r => r.key === s.row) ? s.row : 'model', lines: [...top, ...lenses, ...router, ...has.map(lineOf), ...under, ...keys] }
  const above = [...top, ...lenses, ...router, ...has.slice(0, has.indexOf(open) + 1).map(lineOf)]
  const roomed = (lines: Line[]) => rows - tall([...lines, ...keys], width)
  const short = pagesOf(open.groups, width, roomed(above)).length > 1
  const least = short ? [lineOf(open)] : above
  const list = listIn(s, open.groups, width, roomed(least))
  const first = open.groups.flatMap(g => g.rows).find(r => r.on && list.some(l => l.key === r.key))?.key ?? list.find(l => l.to)?.key ?? open.key
  return { now, rows: has, first, lines: [...least, ...list, ...keys] }
}
// The most rows the pane takes in a width, whichever of its lists is open.
export const settingsRows = (s: Offer, width: number): number =>
  Math.max(...['', ...rowsOf(s).map(r => r.key)].map(list => tall(settingsScreen(listed(s, list), width).lines, width)))
