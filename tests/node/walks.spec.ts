// The picker's walks over a proposal, held to the former functions and to linear counted work.
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { cells } from '../../hooks/band/cells'
import { LABELS } from '../../hooks/band/labels'
import { rowsOf, shown, withAsk } from '../../hooks/band/view'
import type { RowView, Status } from '../../hooks/band/view'
import type { Found, Hold, Item, Open } from '../../types'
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
    return original.apply(this, args)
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

  const visits = [100, 200, 400].map(n => filterVisits(opened(MANY(n))))
  assert.ok(visits[1]! <= 8 * visits[0]!, `${visits.join(', ')} filter visits`)
  assert.ok(visits[2]! <= 8 * visits[0]!, `${visits.join(', ')} filter visits`)
})
