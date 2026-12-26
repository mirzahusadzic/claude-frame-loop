// The settings pane: who reviews the person's steps, the plan's rows and each lens, and who they may pick, a tab for each
// lens and one for the recipes, with nothing written before Save. Pure, as the picker is: what the verb answered in, what
// is drawn and the words for the person's own hand out.
import type { Answer, Choice, Limit, Look, Offer, Papers, Place, Recipe } from '../../types'
import { cells, padTo } from './cells'
import { list, obj, parsed, str, type Ran } from './frameloop'
import { forms, LABELS } from './labels'
import { answered } from './line'
import { barRows, keyText, nameOf, shown, wrap } from './view'
import { keyOf } from './waits'

export const SESSION = 'session' // the session's own model, as the verb takes it
export const SCOPE = 'scope' // the plan's own rows; and picked for a lens, whoever reviews them
export const RECIPES = 'recipes' // the tab of the recipes, beside those of the lenses
export const LEFT = '-' // the effort left to the model: a value of the list, and no effort's name
export const EVERY = 'every' // how often a lens's own reviewer is asked: at every version of a step
export const ONCE = 'once' // or once a step, as the verb takes it after the reviewer
export const NONE = '-' // no limit: a value of its list, and no amount
export const [ON, OFF] = ['on', 'off'] // whether each new plan starts with the documents ticked, as the verb takes it
const MONEY = 'usd' // the limit only a reviewer takes whose price bounds what a call costs
const COLUMN = 4 // where whatever a tab holds starts, the names of the recipes and the rows of a lens alike
const LIST_IN = 2 // how far a list stands in from the row it opens under
const AT_PICK = -1 // the page of an open list that holds what is picked
export type Pick = { of: string } | { model: string } | { effort: string } | { often: string } | { limit: string; to: string } | { recipe: string } | { papers: string }
const NOBODY: Choice = { model: '', who: '', costs: '', said: '', efforts: [], priced: false }
// What a press asks of the pane: a pick, a list opened or closed, another page of it, or Save.
export type Press = Pick | { list: string } | { page: number } | { save: true }
export const UNASKED: Offer = { router: '', at: '', thinks: '', same: NOBODY, often: {}, limits: [], limited: '', recipe: '', recipes: [], choices: [], lenses: [], of: SCOPE, refused: '', list: '', page: AT_PICK, row: '' }
// What a list offers, under a head where it has more than one kind of thing; a row of the pane with such a list under
// it, by what it is of and what is picked; a `lead` before what is offered, a column of its own; a tab of the bar, by
// the digit that opens it; and a line as drawn, `indent` cells in, one that can be pressed saying what for, and the bar
// holding its tabs.
export type Group = { head: string; rows: { key: string; lead?: string; text: string; on: boolean; to: Pick }[] }
export type Row = { key: string; label: string; value: string; groups: Group[] }
export type Tab = { name: string; hotkey: string; label: string; lit: boolean }
export type Line = { key: string; text: string; indent?: number; tone?: 'dim' | 'warning' | 'bold'; to?: Press; tabs?: Tab[]; keys?: string[][] }

// A line of its own as the pane begins it, with a capital.
const begun = (said: string): string => nameOf({ name: said })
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
const papersOf = (x: unknown): Papers | undefined => {
  const p = obj(x)
  const said = Object.fromEntries([OFF, ON].map(each => [each, str(obj(p.said)[each])]))
  const on = p.on === true ? ON : OFF
  return p.name && said.on && said.off ? { name: str(p.name), asks: str(p.asks), on, was: on, said } : undefined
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
  let s: Offer = { ...UNASKED, place, router: str(said.router), at: str(said.at), thinks: str(said.thinks), same: choiceOf(said.same), choices,
    limits: list(said.limits).map(limitOf).filter(each => each.name && each.offers.length), limited: str(said.limited),
    often: Object.fromEntries(Object.entries(obj(said.often)).map(([name, word]) => [name, str(word)])) }
  for (const l of list(said.lenses).map(obj)) {
    const now = typeof l.reviewer === 'object' && l.reviewer ? obj(l.reviewer) : { model: modelOf(l.reviewer) }
    const [model, effort] = [modelOf(now.model), str(now.effort) || LEFT]
    const limits = amountsOf(s, l)
    const look: Look = { name: str(l.name), asks: str(l.asks), who: str(l.who), said: str(l.said), was: '', model: '', effort: '', often: l.once === true ? ONCE : EVERY, limits }
    look.was = wordsOf(s, { ...look, model, effort })
    s = picked(picked({ ...s, of: look.name, lenses: [...s.lenses, look] }, { model }), { effort })
  }
  return { ...s, of: SCOPE, papers: papersOf(said.documents), recipe: str(said.recipe), recipes: list(said.recipes).map(recipeOf(s)).filter(r => r.name) }
}
// The verb a lens's reviewer is written by, the plan's rows with no name.
export const verbFor = (of: string): string => (of && of !== SCOPE ? `reviewer ${of}` : 'reviewer')
// A reviewer as `wordsOf` gives it, read back as the picks that make it.
const picksOf = (s: Offer, to: string): [{ model: string }, ...Pick[]] => {
  const [model = '', ...said] = to.split(' ')
  const names = s.limits.map(l => l.name)
  const effort = said[0] && ![ONCE, ...names].includes(said[0]) ? said[0] : LEFT
  const limits = names.map(limit => ({ limit, to: (said.includes(limit) && said[said.indexOf(limit) + 1]) || NONE }))
  return [{ model }, { effort }, { often: said.includes(ONCE) ? ONCE : EVERY }, ...limits]
}
// What of the pane waits, of the answers that wait: those of the pane's own project alone.
const waiting = (s: Offer, all: Record<string, Answer>, of: string): Answer | undefined => (s.place ? all[keyOf(verbFor(of), s.place)] : undefined)
export const waitsIn = (s: Offer, all: Record<string, Answer>): Offer =>
  ({ ...s, lenses: s.lenses.map(l => ({ ...l, waits: waiting(s, all, l.name)?.waits ?? '' })),
    papers: s.papers && { ...s.papers, waits: waiting(s, all, s.papers.name)?.waits ?? '' } })
// The pane with each choice they saved that is not written yet picked, as no change to save: where a call keeps it from
// being written, the verb still answers the one before. A reviewer offered no more is told by its words alone.
export const waited = (s: Offer, all: Record<string, Answer>): Offer => {
  const lenses = s.lenses.map(l => {
    const mine = waiting(s, all, l.name)
    const picks = mine && picksOf(s, mine.to)
    if (!picks || !offered({ ...s, of: l.name }, picks[0].model)) return l
    const next = lookOf(picks.reduce(picked, { ...s, of: l.name }))!
    return { ...next, was: wordsOf(s, next) }
  })
  const on = s.papers && waiting(s, all, s.papers.name)?.to
  return waitsIn({ ...s, lenses, papers: s.papers && on ? { ...s.papers, on, was: on } : s.papers }, all)
}
// The pane open as one that waited was written: who reviews as it stands now, with what they picked since and have not
// saved, and where they are in the pane.
export const renewed = (s: Offer, now: Offer): Offer => ({ ...now, of: s.of, list: s.list, page: s.page, row: s.row, refused: s.refused,
  papers: now.papers && s.papers && s.papers.on !== s.papers.was ? { ...now.papers, on: s.papers.on } : now.papers,
  lenses: now.lenses.map(l => {
    const { model, effort, often, limits } = s.lenses.find(each => each.name === l.name && each.model && wordsOf(s, each) !== each.was) ?? l
    return { ...l, model, effort, often, limits }
  }) })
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
// The tabs, each lens and then the recipes where there are any: a lens with a reviewer of its own bears a mark, by who
// is picked, or by who reviews it where they are not offered now.
const tabsOf = (s: Offer): Tab[] => {
  const all = [...s.lenses.map(l => ({ name: l.name, label: `${nameOf(l)}${l.name !== SCOPE && l.model !== SCOPE ? ` ${LABELS.own}` : ''}` })),
    ...(s.recipes.length ? [{ name: RECIPES, label: nameOf({ name: s.recipe }) }] : [])]
  return all.map((t, n) => ({ ...t, hotkey: `${n + 1}`, lit: t.name === s.of }))
}

// A tab to show, a pick for its lens in one of the lists, or a recipe for all of them, on screen alone. An effort the
// model picked does not take is left to the model, how often it is asked and its limits are picked only for a reviewer
// of its own, and one that cannot be held to an amount of money keeps none of another's. A pick closes the list it was
// made in.
export const picked = (held: Offer, to: Pick): Offer => {
  const s = listed(held, '')
  if ('of' in to) return tabsOf(s).some(t => t.name === to.of) ? { ...s, of: to.of, page: AT_PICK, row: '', refused: '' } : s
  if ('recipe' in to) {
    const r = s.recipes.find(each => each.name === to.recipe)
    return !r ? s : r.needs ? { ...s, refused: r.said } : filled(s, r) // one whose reviewer is not there says so alone
  }
  if ('papers' in to) return s.papers?.said[to.papers] ? { ...s, refused: '', papers: { ...s.papers, on: to.papers } } : s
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

// What Save gives the person's own hand, by the lens, '' for the plan's rows, or by the documents: each choice they
// changed, none where they changed nothing.
export const saves = (s: Offer): { of: string; to: string }[] => [
  ...s.lenses.filter(l => l.model && wordsOf(s, l) !== l.was).map(l => ({ of: l.name === SCOPE ? '' : l.name, to: wordsOf(s, l) })),
  ...(s.papers && s.papers.on !== s.papers.was ? [{ of: s.papers.name, to: s.papers.on }] : [])]
// One written: it is no change of theirs any more, so a Save after a refusal writes the others alone.
export const savedOf = (s: Offer, of: string, to: string): Offer =>
  ({ ...s, lenses: s.lenses.map(l => (l.name === (of || SCOPE) ? { ...l, was: to } : l)), papers: s.papers && of === s.papers.name ? { ...s.papers, was: to } : s.papers })

// What each list offers: every reviewer, under who gets the code and who is billed; how hard one thinks; how often it is
// asked; and each limit under what it is of.
const modelsOf = (s: Offer): Group[] => {
  const groups = new Map<string, Group['rows']>()
  for (const c of offers(s)) {
    const row = { key: `model-${c.model}`, text: shown(c.who), on: c.model === lookOf(s)?.model, to: { model: c.model } }
    groups.set(begun(c.costs), [...(groups.get(begun(c.costs)) ?? []), row])
  }
  return [...groups].map(([head, rows]) => ({ head, rows }))
}
const PAPERS = 'papers' // its row
const papersRow = (p: Papers): Row => ({ key: PAPERS, label: p.name, value: p.said[p.on] ?? '', groups: [{ head: '',
  rows: [OFF!, ON!].map(on => ({ key: `papers-${on}`, text: shown(p.said[on]!), on: on === p.on, to: { papers: on } })) }] })
const hardOf = (effort: string): string => (effort === LEFT ? LABELS.left : effort)
// The rows of the lens shown, a list under each: who reviews it, as they are picked or, where they are not offered now,
// as they review; how hard they think, for one that is told; and only for a reviewer of its own how often they are
// asked and their limits, each in a line where it is set. Last, on the first tab alone, whether each new plan starts with
// the documents ticked, since that is one choice for all the lenses.
const rowsOf = (s: Offer): Row[] => {
  const mine = lookOf(s)
  if (!mine) return []
  const at = offered(s, mine.model)
  const limits = limitsOf(s, mine)
  const held = limits.flatMap(l => l.offers.filter(o => o.value === mine.limits[l.name]).map(o => o.whole))
  const rows: Row[] = [
    { key: 'model', label: LABELS.reviewer, value: at?.who ?? mine.who, groups: modelsOf(s) },
    { key: 'effort', label: s.thinks, value: hardOf(mine.effort || LEFT), groups: [{ head: '',
      rows: (at?.efforts.length ? [LEFT, ...at.efforts] : []).map(effort => ({ key: `effort-${effort}`, text: hardOf(effort), on: effort === mine.effort, to: { effort } })) }] },
    { key: 'often', label: s.often.asked ?? '', value: s.often[mine.often] ?? '', groups: [{ head: '',
      rows: (ownOf(mine) ? [EVERY, ONCE] : []).filter(o => s.often[o]).map(often => ({ key: `often-${often}`, text: shown(s.often[often]!), on: often === mine.often, to: { often } })) }] },
    { key: 'limits', label: s.limited, value: held.join(' · ') || (limits[0]?.none ?? ''), groups: limits.map(l => ({ head: begun(l.asked),
      rows: [{ value: NONE, said: l.none }, ...l.offers].map(o => ({ key: `limit-${l.name}-${o.value}`, text: shown(o.said), on: o.value === (mine.limits[l.name] || NONE), to: { limit: l.name, to: o.value } })) })) },
    ...(mine.name === SCOPE && s.papers ? [papersRow(s.papers)] : []),
  ]
  return rows.filter(r => r.groups.some(g => g.rows.length)).map(r => ({ ...r, label: begun(r.label), value: shown(r.value) }))
}
// A name as a column, as wide as the widest of those beside it.
const column = (name: string, wide: number): string => `${name}${padTo(name, wide)}   `
const halves = (r: Recipe): string[] => shown(r.said).split(/ · (.*)/s) // its name, and what it does
// How wide the names on the tab of the recipes are, theirs and the lenses' under them.
const namesOf = (s: Offer): number => Math.max(...[...s.lenses.map(nameOf), ...s.recipes.map(r => halves(r)[0]!)].map(cells))
// What the tab of the recipes offers: each by its name and what it does, the one the picks are now shown.
export const recipesOf = (s: Offer): Group[] => {
  const on = s.recipes.find(r => !r.needs && same(s, filled(s, r)))
  const wide = namesOf(s)
  return [{ head: '', rows: s.recipes.map(r => {
    const [name, does] = halves(r)
    return { key: `recipe-${r.name}`, lead: column(name!, wide), text: does ?? '', on: r === on, to: { recipe: r.name } }
  }) }]
}
// Why one waits, by the last part of what was said of it.
const reasonOf = (l: { waits?: string }): string => shown((l.waits ?? '').split(' · ').at(-1)!)
// Who reviews a lens now, and beside that who was picked in their place, until Save, or who was saved and what that waits
// for until it is written.
const whoOf = (s: Offer, l: Look): string => {
  const who = offered({ ...s, of: l.name }, l.model)?.who ?? ''
  const hard = l.effort === LEFT ? who : s.at.replace('{model}', () => who).replace('{effort}', () => l.effort)
  const held = limitsOf(s, l).map(each => each.offers.find(o => o.value === l.limits[each.name])?.whole)
  const pick = [hard, ownOf(l) && l.often === ONCE ? s.often[ONCE] : '', ...held].filter(Boolean).join(' · ')
  const changed = !!l.model && wordsOf(s, l) !== l.was
  const said = [l.who, ...(changed || (l.waits && pick !== l.who) ? [pick] : [])].map(shown).join(LABELS.down)
  return l.waits && !changed ? `${said} · ${reasonOf(l)}` : said
}

// How many rows a line takes in a pane `width` cells wide, wrapped as the host wraps it.
const tall = (lines: Line[], width: number): number =>
  lines.flatMap(l => l.text.split('\n').map(x => wrap(x, Math.max(1, width - 1 - (l.indent ?? 0))))).reduce((n, x) => n + x.length, 0)
// What is said after a lead `indent` cells in, going on under itself where the pane is too narrow for it.
const hung = (lead: string, said: string, width: number, indent: number): { text: string; indent: number } =>
  ({ text: `${lead}${wrap(said, width - indent - cells(lead) - 1).join(`\n${' '.repeat(cells(lead))}`)}`, indent })
// A list whose marks stand `indent` cells in, what it offers past them.
type Listed = { groups: Group[]; indent: number }
const offeredLine = (r: Group['rows'][number], width: number, indent: number): Line =>
  ({ key: r.key, ...hung(`${r.on ? LABELS.cursor : ' '} ${r.lead ?? ''}`, r.text, width, indent), to: r.to })
// A list in pages of at most `room` rows, one at least of what it offers in each, the head of a kind again on each page
// it goes on to, and the lines told `after` it on the same pages.
const pagesOf = ({ groups, indent }: Listed, width: number, room: number, after: Line[] = []): Line[][] => {
  const pages: Line[][] = [[]]
  for (const [n, g] of groups.entries()) {
    const head: Line[] = g.head ? [{ key: `head-${n}`, text: g.head, indent, tone: 'dim' }] : []
    for (const [k, r] of g.rows.entries()) {
      const page = pages.at(-1)!
      const line = offeredLine(r, width, indent)
      const more = [...(k ? [] : head), line]
      if (page.some(l => l.to) && tall([...page, ...more], width) > room) pages.push([...head, line])
      else page.push(...more)
    }
  }
  for (const line of after) {
    if (tall([...pages.at(-1)!, line], width) > room) pages.push([line])
    else pages.at(-1)!.push(line)
  }
  return pages
}
// The list as drawn in `room` rows: all of it where it fits, else the page asked for, at first the one that holds what is
// picked, and a row that says how many stand above and below it and shows the next page, the first again after the last.
const listIn = (s: Offer, list: Listed, width: number, room: number, after: Line[] = []): Line[] => {
  const [whole, ...others] = pagesOf(list, width, room, after)
  if (!others.length) return whole!
  const pages = pagesOf(list, width, Math.max(1, room - 1), after)
  const on = list.groups.flatMap(g => g.rows).find(r => r.on)?.key
  const at = s.page === AT_PICK ? Math.max(0, pages.findIndex(page => page.some(l => l.key === on))) : s.page % pages.length
  const count = (some: Line[][]) => some.flat().filter(l => !l.key.startsWith('head-')).length
  const sides = [[LABELS.above, count(pages.slice(0, at))], [LABELS.below, count(pages.slice(at + 1))]] as const
  const said = sides.filter(([, n]) => n).map(([way, n]) => `${way} ${n} ${LABELS.more}`).join(' · ')
  return [...pages[at]!, { key: 'more', text: said, indent: list.indent + 2, to: { page: (at + 1) % pages.length } }]
}

// A line that can be pressed as the pane draws it, each of its rows `width` cells wide with its room at the left in it,
// so the background of the one the ring is on runs from edge to edge, as in the picker.
export const across = (l: Line, width: number): string[] =>
  l.text.split('\n').map(x => ' '.repeat(l.indent ?? 0) + x).map(x => x + padTo(x, width))

// The bar of tabs, first in every state, as a digit acts only while its tab is drawn: the picker's own bar, the tab
// shown, by its `lit`, on the same background there and with no mark before it.
const barOf = (s: Offer, width: number): Line => {
  const tabs = tabsOf(s)
  return { key: 'tabs', text: barRows(tabs.map(t => `${t.hotkey}: ${t.label}`), width - 1).join('\n'), tabs }
}
// Who reviews the plan's rows now, which is so until Save, as the command that opens the pane answers it; then each
// reviewer they saved that is not written yet, with what it waits for.
export const nowOf = (s: Offer): string =>
  [`${shown(answered(s.lenses.find(l => l.name === SCOPE)?.said ?? ''))} · ${LABELS.here}`,
    ...[...s.lenses, s.papers].flatMap(l => (l?.waits ? [shown(answered(l.waits))] : []))].join('\n')

// What is drawn in a pane `width` cells wide with `rows` rows, a line each: the tabs; then of the lens shown what it asks,
// why the router offers nothing, its rows with their lists, who gets the code and who is billed, and what one saved and
// not written yet waits for, with the documents in new plans on the first tab, or on the tab of the recipes each of them
// and who reviews each lens; why the last Save was refused; Save; and the keys that act, or where the pane is not
// `focused` how to give it the keyboard. The parts are set apart by blank lines, which go first where the pane is short,
// and then what the lens and the documents' tick do.
// While a list is open nothing stands under it but the keys, and where the pane is too short for it all, only its own
// row above it. All of it but the tabs and the keys starts in one column. `first` is the line the keys go to.
export const settingsScreen = (s: Offer, width = Infinity, rows = Infinity, focused = true) => {
  const mine = lookOf(s)
  const { groups, groupsMeans, tab, next, enter, change, esc, close } = LABELS.keys
  const has = rowsOf(s)
  const open = has.find(r => r.key === s.list)
  const label = Math.max(0, ...has.map(r => cells(r.label)))
  const lineOf = (r: Row): Line =>
    ({ key: r.key, ...hung(column(r.label, label), `${r.value}${r.value ? ' ' : ''}${r === open ? LABELS.folds : LABELS.unfolds}`, width, COLUMN), to: { list: r.key } })
  const text = (key: string, said: string, tone?: Line['tone'], indent = COLUMN): Line[] => (said ? [{ key, text: said, indent, tone }] : [])
  const tabs = tabsOf(s).length
  const bar = tabs > 1 ? [barOf(s, width)] : [] // no bar of one
  const name = tabs > 1 ? text('name', nameOf({ name: mine?.name ?? s.recipe }), 'bold') : []
  const asks = text('asks', begun(mine?.asks ?? ''), 'dim')
  const router = text('router', begun(s.router), 'warning')
  const digits = tabs > 1 ? [[groups.replace('{n}', `${tabs}`), groupsMeans]] : []
  // the keys that act, each written and drawn as the picker's are
  const acts = [...digits, [tab, next], [enter, change], [esc, close]]
  const keys = text('keys', focused ? acts.map(([key, means]) => keyText(key!, means!)).join(' · ') : LABELS.takeKeys, 'dim', 0).map(l => (focused ? { ...l, keys: acts } : l))
  const changed = saves(s).length
  const save: Line[] = [...text('refused', begun(answered(s.refused)), 'warning'),
    ...(changed ? [{ key: 'save', text: forms(LABELS.save)[changed === 1 ? 0 : 1].replace('{n}', `${changed}`), indent: COLUMN, to: { save: true as const } }] : [])]
  const laid = (...parts: Line[][]): Line[] | undefined => {
    const apart = parts.filter(part => part.length).flatMap((part, n) => [...(n || bar.length ? [{ key: `blank-${n}`, text: ' ' }] : []), ...part]) // one above the tabs too
    return [apart, parts.flat()].find(lines => tall(lines, width) <= rows)
  }
  const paged = (above: Line[], list: Listed, below: Line[], after: Line[] = []) =>
    [...above, ...listIn(s, list, width, rows - tall([...above, ...below], width), after), ...below]
  const firstOf = (list: Listed, lines: Line[]) => {
    const offered = list.groups.flatMap(g => g.rows).filter(r => lines.some(l => l.key === r.key))
    return (offered.find(r => r.on) ?? offered[0])?.key ?? 'more' // on a page that only tells, the row that goes on
  }
  if (!mine) {
    const list = { groups: recipesOf(s), indent: COLUMN - 2 } // the mark of the one picked stands before the column
    const who = s.lenses.map((l): Line => ({ key: `who-${l.name}`, ...hung(column(nameOf(l), namesOf(s)), whoOf(s, l), width, COLUMN) }))
    const lines = laid(bar, router, [...name, ...pagesOf(list, width, Infinity)[0]!], who, save, keys) ?? paged([...bar, ...router, ...name], list, [...save, ...keys], who)
    return { rows: has, first: firstOf(list, lines), lines }
  }
  if (open) {
    const above = has.slice(0, has.indexOf(open) + 1).map(lineOf)
    const list = { groups: open.groups, indent: COLUMN + LIST_IN }
    const lines = laid(bar, [...name, ...asks], router, [...above, ...pagesOf(list, width, Infinity)[0]!], keys) ?? paged([...bar, ...name, lineOf(open)], list, keys)
    return { rows: has, first: firstOf(list, lines), lines }
  }
  const papers = has.filter(r => r.key === PAPERS).map(lineOf)
  const does = papers.length ? text('papers-asks', begun(s.papers!.asks), 'dim') : []
  const late = papers.length ? text('papers-waits', begun(reasonOf(s.papers!))) : []
  const under = (asked: Line[]): Line[][] => [has.filter(r => r.key !== PAPERS).map(lineOf), text('costs', begun(offered(s, mine.model)?.costs ?? ''), 'dim'),
    text('waits', begun(reasonOf(mine))), [...papers, ...asked, ...late], save, keys]
  return { rows: has, first: has.some(r => r.key === s.row) ? s.row : 'model', lines: laid(bar, [...name, ...asks], router, ...under(does)) ?? laid(bar, name, router, ...under([])) ?? [...bar, ...router, ...under([]).flat()] }
}
// The most rows the pane takes in a width, whichever of its tabs is shown and whichever list is open.
export const settingsRows = (s: Offer, width: number): number => {
  const shows = tabsOf(s).map(t => pressed(s, { of: t.name })).flatMap(t => [t, ...rowsOf(t).map(r => listed(t, r.key))])
  return Math.max(...shows.map(each => tall(settingsScreen(each, width).lines, width)))
}
