// The picker's walks over a proposal, held to the former functions and to linear counted work.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { cells } from '../../hooks/band/cells'
import { proposalOf } from '../../hooks/band/frameloop'
import { LABELS } from '../../hooks/band/labels'
import { rowsOf, shown, withAsk } from '../../hooks/band/view'
import type { RowView, Status } from '../../hooks/band/view'
import type { Found, Hold, Item, Open, Proposal } from '../../types'
import { opened, PIECES_FILE } from './fixtures'

const legacyRowsOf = (o: Open): RowView[] => {
  const p = o.proposal
  const row = (id: string, text: string, notes: string[], details: string[], asks = false, before = false): RowView => {
    const status: Status = asks || notes.length ? (o.answered.includes(id) ? 'Yes' : 'Review') : ''
    const label = text.indexOf(': ') < 0 ? -1 : cells(text.slice(0, text.indexOf(': ')))
    const lead = cells(/^\s*(?:\d+[a-z]?\s+)?/.exec(text)?.[0] ?? '')
    return { id, text, status, notes, details, hang: label >= 0 && label < 24 ? label + 2 : Math.max(2, lead), ...(before ? { before } : {}) }
  }
  const pieces = p.items.map((it, n) => ({ it, n })).filter(e => e.it.owner !== 'parts')
  const linesOf = (it: Item): string[] => [
    ...it.parts.flatMap(part => [
      `${LABELS.partLead}${shown(part.words)}`,
      ...(part.checked && part.checked !== part.words ? [`${' '.repeat(cells(LABELS.partLead) + 2)}${LABELS.detailChecked}${shown(part.checked)}`] : []),
    ]),
    ...p.holds.filter(h => h.byCommand && h.piece === it.words).map(h => `${LABELS.partLead}${LABELS.detailCommand}${shown(h.words)} · ${shown(h.detail)}`),
  ]
  const said = (part: Item['parts'][number]): string =>
    part.kind === 'question' ? shown(part.ask)
      : part.kind === 'open' ? `${LABELS.staysOpen}${withAsk(shown(part.words), LABELS.isOk)}`
        : part.kind === 'risk' ? `${LABELS.riskRow}${withAsk(shown(part.words), LABELS.isOk)}`
        : `${LABELS.extra}${withAsk(shown(part.words), LABELS.keepIt)}`
  const lids = new Set(p.items.filter(it => it.owner === 'parts').map(it => it.lid))
  const questions = pieces.flatMap(e => e.it.parts.flatMap((part, j) => (part.ask
    ? [{ to: lids.has(part.under) ? part.under : e.it.under.find(id => lids.has(id)) ?? '', n: e.n, j, part }]
    : [])))
  const letter = (k: number) => String.fromCharCode(97 + k)
  const rows: RowView[] = []
  let k = 0
  const under = (number: number, mine: typeof questions) =>
    mine.map((q, i) => ({
      ...row(`c${q.n}p${q.j}`, `   ${number}${letter(i)}  ${said(q.part)}`, [], [], true,
        (q.part.kind === 'question' || q.part.kind === 'risk') && (o.settled ?? []).includes(`${q.part.words}\n${q.part.ask}`)),
      ...(q.part.kind === 'risk' ? { risk: true as const } : {}),
    }))
  const drawn = new Set<number>()
  p.items.forEach((it, n) => {
    if (it.owner !== 'parts') return
    k += 1
    const mine = pieces.filter(e => e.it.under.includes(it.lid) && !drawn.has(e.n))
    const notes = it.ask ? [shown(it.ask)] : []
    rows.push(row(`c${n}`, `${k}  ${shown(it.words)}`, notes, []))
    for (const e of mine) {
      drawn.add(e.n)
      rows.push(row(`w${e.n}`, `     ${shown(e.it.words)}`, [], linesOf(e.it)))
    }
    rows.push(...under(k, questions.filter(q => q.to === it.lid)))
  })
  for (const e of pieces.filter(e => !e.it.under.some(id => lids.has(id)))) {
    k += 1
    const closing = p.kind === 'close' && e.it.ask ? [shown(e.it.ask)] : []
    const text = `${k}  ${LABELS.extra}${shown(e.it.words)}${closing.length ? '' : ` ${LABELS.keepIt}`}`
    rows.push(row(`c${e.n}`, text, closing, linesOf(e.it), !closing.length))
    rows.push(...under(k, questions.filter(q => !q.to && q.n === e.n)))
  }
  const byId = new Map(p.found.map(f => [f.lid, f]))
  const lineOf = (f: Found) => `${f.declared ? LABELS.yourWords : LABELS.found}${shown(f.words)}`
  for (const r of rows) {
    const it = /^[cw](\d+)$/.exec(r.id) ? p.items[Number(r.id.slice(1))] : undefined
    const on = (it?.on ?? []).map(id => byId.get(id)).filter((f): f is Found => !!f)
    if (on.length) r.details = [...r.details, ...on.map(lineOf)]
  }
  p.found.forEach((f, i) => {
    if (f.declared && !f.rested) rows.push(row(`y${i}`, `${LABELS.yourWords}${shown(f.words)}`, [LABELS.noTask], []))
  })
  ;(o.leaves ?? []).forEach((said, i) => {
    rows.push({ ...row(`l${i}`, `${LABELS.leftOut}${withAsk(shown(said), LABELS.isOk)}`, [], [], true), leave: true as const })
  })
  return rows
}

type Raw = { id: string; [field: string]: unknown }
const changed = (id: string, change: (raw: any) => void): Raw => {
  const raw = JSON.parse(JSON.stringify(PIECES_FILE))
  raw.id = id
  change(raw)
  return raw
}
const labels = (id: string) => ({ id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] })

const MANY = (n: number) => {
  const items: any[] = []
  for (let i = 0; i < n; i++) {
    items.push({ words: `task ${i}`, of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
      ledger: { ...labels(`T${i}`), layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established' } })
  }
  for (let i = 0; i < n; i++) {
    items.push({ words: `piece ${i}`, of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
      ledger: { step: i + 1, rests: [{ kind: 'item', id: `T${i}` }], parts: [
        { ...labels(`Q${i}`), words: `part ${i}`, check: { how: 'seen', words: `part ${i}` }, ask: `Keep part ${i}?` },
      ] } })
  }
  return { id: `rows-${n}`, kind: 'piece', place: '', title: 'rows', items, holds: [], found: [], ledger: { items: items.map(item => item.ledger) } }
}

const filterVisits = (o: Open): number => {
  const original = Array.prototype.filter
  let visits = 0
  Array.prototype.filter = function (this: unknown[], ...args: any[]) {
    visits += this.length
    return Reflect.apply(original, this, args)
  } as typeof Array.prototype.filter
  try {
    rowsOf(o)
  } finally {
    Array.prototype.filter = original
  }
  return visits
}

test('the picker rows match the former walk and grow linearly with tasks and pieces', () => {
  const shapes = [
    opened(PIECES_FILE),
    opened(changed('multi', raw => {
      raw.items[2].ledger.rests.push({ kind: 'item', id: 'UP2' })
      raw.items[2].ledger.parts[0].rests = [{ kind: 'item', id: 'UP2' }]
    })),
    opened(changed('duplicates', raw => {
      raw.items[1].ledger.id = 'UP1'
      raw.items[2].ledger.rests = [{ kind: 'item', id: 'UP1' }, { kind: 'item', id: 'UP1' }]
    })),
    opened(changed('unknown', raw => {
      raw.items[2].ledger.rests = [{ kind: 'item', id: 'NOPE' }]
      raw.items[2].ledger.parts[0].under = 'NOPE'
    })),
    opened(changed('found', raw => {
      raw.items[2].on = ['F1', 'NOPE', 'F1']
      raw.found = [{ ...labels('F1'), words: 'A found row.', provenance: 'declared', rests: [] }]
      raw.items[2].ledger.step = 2
    })),
    opened(changed('close', raw => {
      raw.kind = 'close'
      raw.items[4].ask = 'Close it as it stands?'
    })),
    opened({ id: 'empty', kind: 'piece', place: '', title: 'empty', items: [], holds: [], found: [], ledger: { items: [] } }),
  ]
  shapes[0] = { ...shapes[0]!, answered: ['c2p0'], settled: ['Tags match case and all.\nTags match exactly. OK?'], leaves: ['A row left out.'] }
  for (const o of shapes) assert.deepEqual(rowsOf(o), legacyRowsOf(o))
  const many = opened(MANY(30))
  assert.deepEqual(rowsOf(many), legacyRowsOf(many))

  const visits = [100, 200, 400].map(n => filterVisits(opened(MANY(n))))
  assert.ok(visits[1]! <= 8 * visits[0]!, `${visits.join(', ')} filter visits`)
  assert.ok(visits[2]! <= 8 * visits[0]!, `${visits.join(', ')} filter visits`)
})

const legacyStr = (x: unknown): string =>
  typeof x === 'string' ? x : typeof x === 'number' || typeof x === 'boolean' ? String(x) : x == null ? '' : JSON.stringify(x)
const legacyList = (x: unknown): unknown[] => (Array.isArray(x) ? x : [])
const legacyObj = (x: unknown): Record<string, unknown> => (x !== null && typeof x === 'object' && !Array.isArray(x) ? x as Record<string, unknown> : {})
type LegacyLedger = Map<string, Record<string, unknown>>
const legacyRestingOn = (rests: unknown, items: LegacyLedger, above: Set<string>): string => {
  const queue = legacyList(rests).map(legacyObj).filter(r => r.kind === 'item').map(r => legacyStr(r.id))
  const seen = new Set<string>()
  while (queue.length) {
    const at = queue.shift()!
    if (above.has(at)) return at
    if (seen.has(at)) continue
    seen.add(at)
    queue.push(...legacyList(items.get(at)?.rests).map(legacyObj).filter(r => r.kind === 'item').map(r => legacyStr(r.id)))
  }
  return ''
}
const legacyPieceOf = (x: unknown, items: LegacyLedger, above: Set<string>) => {
  const l = legacyObj(legacyObj(x).ledger)
  return {
    lid: legacyStr(l.id),
    under: typeof l.step === 'number' ? legacyList(l.rests).map(legacyObj).map(r => legacyStr(r.id)) : [],
    parts: legacyList(l.parts).map(legacyObj).map(part => ({
      words: legacyStr(part.words), ask: legacyStr(part.ask), under: legacyRestingOn(part.rests, items, above),
      read: ['seen', 'person'].includes(legacyStr(legacyObj(part.check).how)),
      checked: legacyObj(part.check).how === 'seen' ? legacyStr(legacyObj(part.check).words) : '',
      kind: !legacyStr(part.ask) ? ('' as const)
        : legacyObj(part.check).how === 'person' ? ('question' as const)
          : items.get(legacyStr(part.id))?.opening === true ? ('open' as const)
            : part.role === 'unknown' ? ('risk' as const) : ('extra' as const),
    })),
  }
}
const legacyItemOf = (x: unknown, items: LegacyLedger, above: Set<string>, resting: (x: unknown) => string[]): Item => {
  const i = legacyObj(x)
  const l = legacyObj(i.ledger)
  const on = [...new Set([...resting(l.rests), ...legacyList(l.parts).flatMap(part => resting(legacyObj(part).rests))])]
  return { words: legacyStr(i.words), owner: legacyStr(i.owner), ask: legacyStr(i.ask), ...legacyPieceOf(x, items, above), on }
}
const legacyHoldOf = (h: unknown): Hold => {
  const command = legacyStr(legacyObj(h).command)
  return {
    words: legacyStr(legacyObj(h).words), detail: command || legacyList(legacyObj(h).untouched).map(legacyStr).join(' '), byCommand: command !== '',
    piece: legacyStr(legacyObj(h).piece),
    ...(legacyObj(h).contract ? { joins: { provider: legacyStr(legacyObj(legacyObj(h).contract).provider), dependents: legacyList(legacyObj(legacyObj(h).contract).dependents).map(legacyStr) } } : {}),
  }
}
const legacyProposalOf = (raw: unknown, id: string): Proposal | null => {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return null
  const p = legacyObj(raw)
  const ledger: LegacyLedger = new Map(legacyList(legacyObj(p.ledger).items).map(legacyObj).map(each => [legacyStr(each.id), each]))
  const above = new Set(legacyList(p.items).map(legacyObj).filter(each => legacyStr(each.owner) === 'parts').map(each => legacyStr(legacyObj(each.ledger).id)))
  const r = p.reason === null || typeof p.reason !== 'object' ? null : legacyObj(p.reason)
  const about = r ? (Array.isArray(r.about) ? legacyList(r.about).map(legacyStr) : legacyStr(r.about)) : ''
  const found = legacyList(p.found).map(legacyObj)
  const ids = new Set(found.map(each => legacyStr(each.id)))
  const resting = (x: unknown) => legacyList(x).map(legacyObj).filter(r => r.kind === 'item' && ids.has(legacyStr(r.id))).map(r => legacyStr(r.id))
  const rested = new Set([...legacyList(p.items).map(legacyObj).flatMap(i => [...resting(legacyObj(i.ledger).rests), ...legacyList(legacyObj(i.ledger).parts).flatMap(part => resting(legacyObj(part).rests))]),
    ...legacyList(p.holds).flatMap(h => resting(legacyObj(legacyObj(h).ledger).rests)), ...found.flatMap(f => resting(f.rests))])
  return {
    id, kind: legacyStr(p.kind), place: legacyStr(p.place), items: legacyList(p.items).map(each => legacyItemOf(each, ledger, above, resting)),
    holds: legacyList(p.holds).map(legacyHoldOf), reason: r && { words: legacyStr(r.words), about },
    found: found.map(f => ({
      lid: legacyStr(f.id), words: legacyStr(f.words), declared: f.provenance === 'declared', rested: rested.has(legacyStr(f.id)),
      paths: [...new Set(legacyList(f.rests).map(legacyObj).filter(r => r.kind === 'lines').map(r => legacyStr(r.path)))],
    })),
  }
}

const walkRaw = (id: string, edges: Record<string, string[]>, parts: unknown[][], above: string[] = [], found: unknown[] = [], holds: unknown[] = []) => {
  const ids = [...new Set([...Object.keys(edges), ...above])]
  return {
    id, kind: 'piece', place: '', title: 'walk', items: [
      ...above.map(lid => ({ words: lid, of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
        ledger: { ...labels(lid), layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] } })),
      { words: 'the piece', of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
        ledger: { step: 1, rests: [], parts: parts.map((rests, j) => ({ ...labels(`PART${j}`), words: `part ${j}`,
          check: { how: 'seen', words: `part ${j}` }, rests })) } },
    ],
    holds, found, ledger: { items: ids.map(lid => ({ ...labels(lid), rests: (edges[lid] ?? []).map(rid => ({ kind: 'item', id: rid })) })) },
  }
}

const held = (n: number) => {
  const parts: any[] = []
  const items: any[] = []
  for (let i = 0; i < n; i++) {
    const part = { ...labels(`P${i}`), words: `part ${i}`, check: { how: 'seen', words: `part ${i}` },
      rests: i + 1 < n ? [{ kind: 'item', id: `P${i + 1}` }] : [] }
    parts.push(part)
    items.push({ words: `piece ${i}`, of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
      ledger: { step: i + 1, rests: [], parts: [part] } })
  }
  return { id: 'held', kind: 'piece', place: '', title: 'held', found: [], items, holds: [], ledger: { items: parts } }
}

const walkWork = (n: number) => {
  const shift = Array.prototype.shift
  const get = Map.prototype.get
  let shifts = 0
  let gets = 0
  Array.prototype.shift = function (this: unknown[], ...args: any[]) {
    shifts++
    return Reflect.apply(shift, this, args)
  } as typeof Array.prototype.shift
  Map.prototype.get = function (this: Map<unknown, unknown>, key: unknown) {
    gets++
    return get.call(this, key)
  }
  try {
    proposalOf(held(n), 'held')
  } finally {
    Array.prototype.shift = shift
    Map.prototype.get = get
  }
  return { shifts, gets }
}

test('the proposal walk matches the former walk and grows linearly through rest chains', () => {
  const shapes = [
    walkRaw('chain', { P0: ['P1'], P1: ['P2'], P2: ['T'], T: ['LOOP'] }, [[{ kind: 'item', id: 'P0' }]], ['T']),
    walkRaw('cycle', { A: ['B'], B: ['C'], C: ['A'] }, [[{ kind: 'item', id: 'A' }]]),
    walkRaw('exit', { A: ['B', 'T'], B: ['A'], T: [] }, [[{ kind: 'item', id: 'A' }]], ['T']),
    walkRaw('direct', { A: ['B'], B: ['T'], T: ['B'] }, [[{ kind: 'item', id: 'T' }]], ['T']),
    walkRaw('nearest', { A: ['X', 'T'], X: ['Y'], Y: ['Z'], Z: ['T2'], T: [], T2: [] }, [[{ kind: 'item', id: 'A' }]], ['T', 'T2']),
    walkRaw('seeds', { B: ['T1'], C: ['T2'], T1: [], T2: [] }, [[{ kind: 'item', id: 'B' }, { kind: 'item', id: 'C' }]], ['T1', 'T2']),
    walkRaw('diamond', { A: ['B', 'C'], B: ['T1', 'T2'], C: ['T2', 'T1'], T1: [], T2: [] }, [[{ kind: 'item', id: 'A' }]], ['T1', 'T2']),
    walkRaw('odd', { P: ['T'], T: [] }, [[{ kind: 'lines', id: 'L' }, 'junk', { kind: 'item', id: 'P' }, { kind: 'item', id: 'P' }, { kind: 'item', id: 'NOPE' }]], ['T']),
    walkRaw('many parts', { A: ['T1'], B: ['T2'], T1: [], T2: [] }, [[{ kind: 'item', id: 'A' }], [{ kind: 'item', id: 'B' }]], ['T1', 'T2']),
    walkRaw('found', { A: ['T'], T: [] }, [[{ kind: 'item', id: 'A' }]], ['T'],
      [{ ...labels('F1'), words: 7, provenance: 'declared', rests: [{ kind: 'item', id: 'PART0' }, { kind: 'lines', path: 'a.py' }] }],
      [{ words: 'check', command: 'make check', piece: 'the piece', ledger: labels('C1') }]),
    walkRaw('empty', {}, [[]]),
  ]
  for (const raw of shapes) assert.deepEqual(proposalOf(raw, raw.id), legacyProposalOf(raw, raw.id))
  for (const raw of [null, [], 'not a proposal', 4]) assert.deepEqual(proposalOf(raw, 'none'), legacyProposalOf(raw, 'none'))
  for (const n of [1, 30, 100]) assert.deepEqual(proposalOf(held(n), 'held'), legacyProposalOf(held(n), 'held'))

  const work = [100, 200, 400].map(walkWork)
  assert.ok(work[1]!.shifts <= 8 * work[0]!.shifts, JSON.stringify(work))
  assert.ok(work[2]!.shifts <= 8 * work[0]!.shifts, JSON.stringify(work))
  assert.ok(work[1]!.gets <= 8 * work[0]!.gets, JSON.stringify(work))
  assert.ok(work[2]!.gets <= 8 * work[0]!.gets, JSON.stringify(work))
})
