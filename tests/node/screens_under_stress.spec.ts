// Screens under stress: the picker and the band line at widths, counts and words that press them.
// Draws only through the band's own functions; every width is measured with `cells`, never `.length`.
import assert from 'node:assert/strict';
import { test } from 'node:test';

import { cells, chars } from '../../hooks/band/cells';
import { proposalOf } from '../../hooks/band/frameloop';
import { LABELS } from '../../hooks/band/labels';
import { commandText, isEnded, isQuiet, lineOf, nowText, restText } from '../../hooks/band/line';
import {
  MAX_WIDTH,
  filesIn,
  fit,
  footPieces,
  groupCount,
  groupRows,
  groupsOf,
  heightOf,
  pageTo,
  paneScreen,
  pathIn,
  plain,
  rowsOf,
  screen,
  shown,
  stopsOf,
} from '../../hooks/band/view';
import type { Group, Open } from '../../types';
import { PIECES_FILE, QUIET_FILE, opened, proposed, read, run } from './fixtures';

// Small helpers. Tests fail only for real tool faults, not fixture-shape mistakes: every raw
// below is cloned from PIECES_FILE so it keeps the stored shape `proposalOf` reads.
const effective = (width: number): number => Math.max(30, Math.min(width, MAX_WIDTH));
const assertWidths = (lines: string[], width: number, label = ''): void => {
  for (const line of lines) assert.ok(cells(line) <= width, `${label} ${cells(line)} cells > ${width}: ${line}`);
};
const visible = (o: Open, width = 78, project = 'notes', alert = '', focused = true): string[] =>
  plain(screen(o, width, project, alert, false, focused));
// Host flex-wrap: lay pieces out in rows, each row whole, none wider than the pane.
const packed = (pieces: string[], width: number): string[][] => {
  const rows: string[][] = [[]];
  let used = 0;
  for (const p of pieces) {
    const w = cells(p);
    if (w > width) {
      rows.push([p]);
      used = width;
      continue;
    }
    const cur = rows[rows.length - 1]!;
    if (cur.length === 0 || used + w <= width) {
      cur.push(p);
      used += w;
    } else {
      rows.push([p]);
      used = w;
    }
  }
  return rows.filter((r) => r.length > 0);
};
const squash = (text: string): string => text.replace(/\s+/g, '');
const proposal = (id: string, mutate: (raw: any) => void = () => {}): any => {
  const raw = JSON.parse(JSON.stringify(PIECES_FILE));
  raw.id = id;
  mutate(raw);
  return raw;
};
const withRows = (o: Open) => rowsOf(o);
const atGroup = (o: Open, to: Group): Open => {
  const next = run([{ type: 'group', to }], { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open;
  assert.ok(next);
  return next;
};
const taskRaw = (i: number, words: string): any => ({
  words, of: '', narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null,
  ledger: { id: `UP${i}`, layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] },
});
const partRaw = (id: string, words: string, ask: string, how: 'person' | 'seen' = 'person'): any => ({
  id, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [],
  words, check: { how, words: how === 'person' ? 'q' : words }, ...(ask ? { ask } : {}),
});
const pieceRaw = (step: number, words: string, rests: string[], parts: any[]): any => ({
  words, of: '', narrows: null, owner: 'work', step: null, predicts: 'fulfilled', old: null,
  ledger: { step, rests: rests.map((id) => ({ kind: 'item', id })), parts },
});

test('picker widths 30 through 250 keep every drawn row inside the effective width with the rule column fixed', () => {
  const longPath = `${'longpath/'.repeat(28)}file.ts`;
  const raw = proposal('s1', (r) => {
    r.items[0].words = 'AntidisestablishmentarianismAntidisestablishmentarianismAntidisestablishmentarianism';
    r.items[1].words = ('note '.repeat(16)).slice(0, 80);
    assert.equal(cells(r.items[1].words), 80);
    r.items[2].words = '添加命令接受一个或多个标签选项并把每个标签保存在笔记里按照给出顺序排列';
    r.items[3].words = 'Notes keep a ❤️ and a 👍🏽 next to their 🇸🇪 tags so 🎉🎉 shows each one 🙂 in list';
    r.found = [
      { id: 'F1', layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed',
        rests: [{ kind: 'lines', path: longPath, from: 1, to: 1 }], words: 'The list is built in notes.py.' },
    ];
  });
  const direct = proposalOf(raw, raw.id);
  assert.ok(direct);
  const base = opened(raw);
  assertWidths(visible(base, 78), effective(78), 'base78');
  for (let width = 30; width <= 250; width++) {
    const eff = effective(width);
    const decideOg = atGroup(base, 'decide');
    const decideScreen = screen(decideOg, width, 'notes', '', false, true);
    const decideRows = groupRows(decideOg, 'decide');
    const decideStops = stopsOf(decideOg);
    for (const r of withRows(base).filter((r) => r.status === 'Review')) {
      assert.equal(decideRows.filter((d) => d.id === r.id).length, 1, `${width} must-answer ${r.id} once in Decide`);
      assert.ok(decideStops.includes(r.id), `${width} must-answer ${r.id} unreachable in Decide`);
      const atCursor = run([{ type: 'go', stop: r.id }], { open: decideOg, waiting: [], told: [], ever: true, closing: '' }).state.open!;
      const fitted = fit(screen(atCursor, width, 'notes', '', false, true), 10, 0);
      assert.ok(fitted.lines.some((line) => line.stop === r.id), `${width} must-answer ${r.id} pushed out of reach`);
      const left = decideScreen.lines.filter((line) => line.stop === r.id)
        .map((line) => line.segs.map((seg) => seg.text).join('').split('│')[0]!).join('');
      assert.ok(!left.includes('…'), `${width} must-answer ${r.id} cut: ${left}`);
      assert.ok(squash(left).endsWith(squash(r.text)), `${width} must-answer ${r.id} incomplete: ${left}`);
    }
    for (const g of groupsOf(base)) {
      const og = atGroup(base, g);
      const sc = screen(og, width, 'notes', '', false, true);
      const lines = plain(sc);
      for (const line of lines) assert.ok(Number.isFinite(cells(line)), `${width} ${g}`);
      sc.lines.forEach((l, i) => {
        const text = lines[i]!;
        if (['head', 'blank', 'row', 'note', 'detail', 'input', 'typed', 'table', 'reads', 'ok', 'writer', 'reason', 'heading', 'more'].includes(l.kind)) {
          assert.ok(cells(text) <= eff, `${width} ${g} ${l.kind} ${cells(text)}>${eff}: ${text}`);
        }
      });
      const ruled = sc.lines.flatMap((l, i) => (['row', 'note', 'detail', 'input', 'typed'].includes(l.kind) && lines[i]!.includes('│') ? [i] : []));
      if (ruled.length > 1) {
        const cols = ruled.map((i) => cells(lines[i]!.slice(0, lines[i]!.indexOf('│'))));
        for (const c of cols) assert.equal(c, cols[0], `${width} ${g} rule column moved: ${lines[ruled[0]!]} vs ${cols.join(',')}`);
        assert.equal(cells('│'), 1, 'rule is one cell column');
      }
      const bar = sc.lines.find((l) => l.kind === 'groups');
      if (bar) {
        const tabs = (bar.groups ?? []).map((t) => `  ${t.text}`);
        for (const row of packed(tabs, eff)) assert.ok(cells(row.join('')) <= eff, `${width} ${g} tabs overflow: ${row.join('')}`);
      }
      const pieces = footPieces(sc);
      for (const p of pieces) assert.ok(Number.isFinite(cells(p)), `${width} ${g} foot piece`);
      for (const row of packed(pieces, eff - 1)) assert.ok(cells(row.join('')) <= eff, `${width} ${g} foot overflow: ${row.join('')}`);
      const ids = groupRows(og).map((r) => r.id);
      assert.equal(new Set(ids).size, ids.length, `${width} ${g} duplicate row id`);
      for (const gg of groupsOf(og)) {
        const rows = groupRows(og, gg);
        if (gg === 'decide') assert.equal(groupCount(og, gg), rows.filter((r) => r.status === 'Review').length, `${width} decide count`);
        else if (gg === 'work') assert.equal(groupCount(og, gg), rows.filter((r) => r.id.startsWith('w') || r.text.includes(LABELS.extra)).length, `${width} work count`);
        else assert.equal(groupCount(og, gg), rows.length, `${width} ${gg} count`);
      }
      const ps = paneScreen(og, width, 10, 'notes', '', false, true);
      assert.ok(heightOf(ps) >= 1, `${width} ${g} height`);
      const f = fit(sc, 10, 0);
      assert.ok(f.lines.length > 0, `${width} ${g} fit empty`);
      const pg = pageTo(sc, 10, 1);
      assert.ok(typeof pg.stop === 'string', `${width} ${g} page`);
      assert.ok(cells(pathIn(longPath, 20)) <= 20, `${width} pathIn`);
      assert.ok(cells(filesIn([longPath, 'b.py'], 24)) <= 24, `${width} filesIn: ${filesIn([longPath, 'b.py'], 24)}`);
      assert.ok(cells('notes') === 5, `${width} cells sanity`);
    }
  }
});

test('one task against sixty, one piece against thirty, twenty parts and forty checks stay countable and reachable', () => {
  const small = proposal('small1', (r) => {
    r.items = [taskRaw(1, 'Notes stay in order.'), pieceRaw(1, 'The list keeps notes in order.', ['UP1'], [partRaw('IM1', 'The list sorts notes.', '', 'seen')])];
    r.holds = [{ words: 'The note tests pass.', command: 'make check-one', piece: 'The list keeps notes in order.',
      ledger: { id: 'EV1', layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] } }];
    r.found = [];
  });
  const tasks60: any[] = [];
  for (let i = 0; i < 60; i++) tasks60.push(taskRaw(i, `Task number ${i} keeps its order in the list.`));
  const pieces30: any[] = [];
  for (let i = 0; i < 30; i++) {
    const parts = i === 0 ? Array.from({ length: 20 }, (_, j) => partRaw(`P0-${j}`, `Part number ${j} keeps its tags in order.`, '', 'seen')) : [partRaw(`PX${i}`, `Piece number ${i} keeps its row in order.`, '', 'seen')];
    pieces30.push(pieceRaw(i + 1, i === 0 ? 'The first piece keeps twenty parts in order.' : `Piece number ${i} keeps its row in order.`, ['UP0'], parts));
  }
  const holds40: any[] = [];
  for (let i = 0; i < 40; i++) holds40.push({ words: `Check number ${i} passes.`, command: `make check-${i}`, piece: 'The first piece keeps twenty parts in order.',
    ledger: { id: `EV${i}`, layer: 'implementation', role: 'implementation', provenance: 'proposed', status: 'proposed', rests: [] } });
  const big = proposal('big60', (r) => {
    r.items = [...tasks60, ...pieces30];
    r.holds = holds40;
    r.found = [];
  });
  for (const [name, raw, taskN, pieceN, holdN] of [['small', small, 1, 1, 1], ['big', big, 60, 30, 40]] as const) {
    const o = opened(raw);
    const rows = withRows(o);
    const work = groupRows(o, 'work');
    assert.equal(work.filter((r) => r.id.startsWith('c')).length, taskN, `${name} tasks`);
    assert.equal(work.filter((r) => r.id.startsWith('w')).length, pieceN, `${name} pieces`);
    assert.equal(groupRows(o, 'checks').length, holdN, `${name} checks`);
    const ids = rows.map((r) => r.id);
    assert.equal(new Set(ids).size, ids.length, `${name} duplicate row id`);
    for (const g of groupsOf(o)) {
      const gids = groupRows(o, g).map((r) => r.id);
      assert.equal(new Set(gids).size, gids.length, `${name} ${g} duplicate`);
    }
    const sc = screen(o, 78, 'notes', '', false, true);
    assertWidths(visible(o, 78), effective(78), name);
    assert.ok(heightOf(sc) >= 1, `${name} height`);
    const tall = paneScreen(o, 78, 5, 'notes', '', false, true);
    const f = fit(tall, 5, 0);
    assert.ok(f.lines.length > 0, `${name} fit`);
    const first = stopsOf(o)[0]!;
    const moved = run([{ type: 'go', stop: first }], { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!;
    assert.equal(moved.cursor, first, `${name} go`);
    const pg = pageTo(sc, 5, 1);
    assert.ok(stopsOf(o).includes(pg.stop) || pg.stop === '', `${name} page reach ${pg.stop}`);
    const detailRow = work.find((r) => r.id.startsWith('w'))!;
    const detailed: Open = { ...o, group: 'work', cursor: detailRow.id, details: detailRow.id };
    const foundDetails = groupRows(detailed, 'work').find((r) => r.id === detailRow.id)!.details;
    const partLines = foundDetails.filter((d) => d.startsWith(LABELS.partLead) && !d.includes(LABELS.detailCommand));
    const commandLines = foundDetails.filter((d) => d.includes(LABELS.detailCommand));
    if (name === 'big') {
      assert.equal(partLines.length, 20, 'twenty part lines under d');
      assert.equal(commandLines.length, 40, 'forty command lines under d');
    } else {
      assert.equal(partLines.length, 1, 'one part line under d');
      assert.equal(commandLines.length, 1, 'one command line under d');
    }
  }
});

test('every picker group empty and full keeps its digit and its rows', () => {
  const base = opened(proposal('gbase'));
  const withFound = opened(proposal('gfound', (r) => {
    r.found = [1, 2].map((i) => ({ id: `F${i}`, layer: 'evidence', role: 'evidence', provenance: 'source_supported', status: 'observed',
      rests: [{ kind: 'lines', path: `notes-${i}.py`, from: 1, to: 1 }], words: `Found row number ${i} rests on its file.` }));
  }));
  const noChecks = opened(proposal('nochecks', (r) => { r.holds = []; }));
  const emptyWorkRaw: any = { id: 'emptywork', kind: 'piece', place: '', title: 'Empty', split: null, options: null, reason: null, found: [], items: [], holds: [] };
  assert.ok(proposalOf(emptyWorkRaw, emptyWorkRaw.id));
  const emptyWork = opened(emptyWorkRaw);
  const quiet = opened(QUIET_FILE);
  assert.equal(groupRows(quiet, 'decide').length, 0, 'Decide empty has no rows');
  assert.ok(groupRows(base, 'decide').length > 0, 'Decide full has rows');
  assert.equal(groupRows(emptyWork, 'work').length, 0, 'Work empty');
  assert.ok(groupRows(base, 'work').length > 0, 'Work full');
  assert.equal(groupRows(base, 'found').length, 0, 'Found empty');
  assert.equal(groupRows(withFound, 'found').length, 2, 'Found full');
  assert.equal(groupRows(noChecks, 'checks').length, 0, 'Checks empty');
  assert.ok(groupRows(base, 'checks').length > 0, 'Checks full');
  assert.deepEqual(groupsOf(noChecks).map((g) => ['decide', 'work', 'found', 'checks'].indexOf(g) + 1), [1, 2], 'absent groups reuse no digit');
  assert.deepEqual(groupsOf(withFound).map((g) => ['decide', 'work', 'found', 'checks'].indexOf(g) + 1), [1, 2, 3, 4], 'full groups show digits 1-4');
  assert.deepEqual(groupsOf(emptyWork), ['decide'], 'only Decide where nothing else holds a row');
  for (const o of [base, withFound, noChecks, emptyWork, quiet]) {
    for (const g of groupsOf(o)) {
      const rows = groupRows(o, g);
      const ids = rows.map((r) => r.id);
      assert.equal(new Set(ids).size, ids.length, `${g} duplicate`);
      if (g === 'decide') assert.equal(groupCount(o, g), rows.filter((r) => r.status === 'Review').length, 'decide count');
      else if (g === 'work') assert.equal(groupCount(o, g), rows.filter((r) => r.id.startsWith('w') || r.text.includes(LABELS.extra)).length, 'work count');
      else assert.equal(groupCount(o, g), rows.length, `${g} count`);
    }
    const og = groupsOf(o).includes('work') ? atGroup(o, 'work') : o;
    assertWidths(visible(og, 78), effective(78), 'groups78');
    const sc = screen(og, 78, 'notes', '', false, true);
    for (const line of plain(sc)) assert.ok(Number.isFinite(cells(line)), 'cells measured');
  }
});

test('twenty-five questions are each a stop answered in sequence until OK is offered', () => {
  const parts = Array.from({ length: 25 }, (_, i) => partRaw(`Q${i}`, `Part number ${i} keeps its order.`, `Part number ${i} is kept in order. OK?`, 'person'));
  const raw = proposal('q25', (r) => {
    r.items = [taskRaw(1, 'Notes stay in order.'), pieceRaw(1, 'The list keeps notes in order.', ['UP1'], parts)];
    r.holds = [];
    r.found = [];
  });
  let o = opened(raw);
  assert.equal(withRows(o).filter((r) => r.status === 'Review').length, 25, 'twenty-five to answer');
  assert.equal(groupCount(o, 'decide'), 25, 'bar counts twenty-five');
  assert.equal(stopsOf(o).length, 26, 'twenty-five stops and OK');
  assert.equal(isOfferedFor(o), false, 'nothing offered at first');
  const seen = new Set<string>();
  for (let i = 0; i < 25; i++) {
    const cur = o.cursor;
    assert.ok(stopsOf(o).includes(cur), `stop ${cur} reachable`);
    assert.ok(!seen.has(cur), `stop ${cur} duplicated`);
    seen.add(cur);
    const row = withRows(o).find((r) => r.id === cur)!;
    assert.equal(row.status, 'Review', `${cur} must answer`);
    assert.ok(row.text.length > 0 && !row.text.includes('…'), `${cur} cut`);
    o = run([{ type: 'yes' }], { open: o, waiting: [], told: [], ever: true, closing: '' }).state.open!;
    assert.equal(groupCount(o, 'decide'), 25 - (i + 1), `count falls after ${i + 1}`);
    assert.equal(isOfferedFor(o), i === 24, `offered only after all (${i + 1})`);
  }
  assert.equal(o.cursor, 'ok', 'lands on OK');
  assert.equal(seen.size, 25, 'no question duplicated');
  const texts = withRows(o).map((r) => r.text);
  assert.equal(new Set(texts).size, texts.length, 'no question text duplicated');
  const drawn = visible(o, 78).join('\n');
  for (let i = 0; i < 25; i++) assert.ok(drawn.includes(`Part number ${i} is kept in order.`), `question ${i} whole in pane`);
  function isOfferedFor(x: Open): boolean {
    return withRows({ ...x, answered: x.answered }).filter((r) => r.status === 'Review').length === 0 && !x.writing;
  }
});

test('fifteen omitted rows are each Review grouped with the obligations', () => {
  const leaves = Array.from({ length: 15 }, (_, i) => `Omitted row number ${i} says notes carry the time.`);
  const o0 = opened(proposal('leaves15'));
  const o: Open = { ...o0, leaves, reads: { parts: 1, tasks: 0, calls: 12 }, group: 'decide', cursor: 'l0' };
  const rows = withRows(o);
  const left = rows.filter((r) => (r as any).leave);
  assert.equal(left.length, 15, 'fifteen leaves');
  for (const r of left) assert.equal(r.status, 'Review', `${r.id} must answer`);
  assert.equal(new Set(left.map((r) => r.id)).size, 15, 'no duplicate leave id');
  assert.equal(new Set(leaves).size, 15, 'no duplicate leave words');
  const decide = groupRows(o, 'decide');
  for (const r of left) assert.ok(decide.some((d) => d.id === r.id), `${r.id} grouped in Decide`);
  const asked = decide.filter((r) => !((r as any).leave) && r.status === 'Review');
  assert.ok(asked.length > 0, 'obligations stay with leaves');
  assert.equal(decide.filter((r) => (r as any).leave).length, 15, 'count equals fifteen');
  let cur = o;
  for (let i = 0; i < 15; i++) {
    assert.ok(stopsOf(cur).includes(cur.cursor), `${cur.cursor} reachable`);
    cur = run([{ type: 'go', stop: `l${i}` }, { type: 'yes' }], { open: cur, waiting: [], told: [], ever: true, closing: '' }).state.open!;
  }
  assert.equal(withRows(cur).filter((r) => r.status === 'Review').length, groupRows(cur, 'decide').filter((r) => r.status === 'Review').length, 'counts match rows');
  assertWidths(visible(o, 78), effective(78), 'leaves78');
  const sc = screen(o, 78, 'notes', '', false, true);
  for (const line of plain(sc)) assert.ok(Number.isFinite(cells(line)), 'leaves measured');
});

test('a close of 20 tasks shows 20 distinct Review rows answerable to OK', () => {
  const asked = 'Keep this row as it stands, closed by you?';
  const words20 = Array.from({ length: 20 }, (_, i) => `Notes keep order number ${i} in the list.`);
  const closeTask = (words: string, id: string): any => ({ words, of: words, narrows: null, owner: 'parts', step: null, predicts: 'fulfilled', old: null, ask: asked,
    ledger: { id, layer: 'user_posture', role: 'commitment', provenance: 'declared', status: 'established', rests: [] } });
  const raw: any = { id: 'close20', kind: 'close', place: '', title: 'Close tasks', split: null, options: null, found: [], holds: [],
    reason: { words: 'You take them as they stand.', about: words20 }, items: words20.map((w, i) => closeTask(w, `UP${i}`)) };
  assert.ok(proposalOf(raw, raw.id));
  let o = opened(raw);
  const rows = withRows(o);
  assert.equal(rows.length, 20, 'twenty close rows');
  assert.equal(rows.filter((r) => r.status === 'Review').length, 20, 'each Review');
  for (const r of rows) assert.deepEqual(r.notes, [asked], `${r.id} one close question`);
  assert.equal(new Set(rows.map((r) => r.id)).size, 20, 'unique ids');
  assert.equal(new Set(rows.map((r) => r.text)).size, 20, 'unique texts');
  const decide = groupRows(o, 'decide');
  assert.equal(decide.length, 20, 'Decide holds twenty');
  assert.equal(groupCount(o, 'decide'), 20, 'count 20');
  assert.equal(stopsOf(o).length, 21, 'twenty stops and OK');
  for (const id of rows.map((r) => r.id)) assert.ok(stopsOf(o).includes(id), `${id} reachable`);
  let cur = o;
  for (let i = 0; i < 20; i++) {
    cur = run([{ type: 'go', stop: rows[i]!.id }, { type: 'yes' }], { open: cur, waiting: [], told: [], ever: true, closing: '' }).state.open!;
    assert.equal(groupCount(cur, 'decide'), 20 - (i + 1), `count falls after ${i + 1}`);
  }
  assert.equal(cur.cursor, 'ok', 'lands on OK');
  assertWidths(visible(o, 78), effective(78), 'close20');
  const sc = screen(o, 78, 'notes', '', false, true);
  for (const line of plain(sc)) assert.ok(Number.isFinite(cells(line)), 'close measured');
});

test('band line at rest shows tension with no naught and fits a 250-cell pane', () => {
  const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' };
  const live = (line: unknown, tension: unknown, more: Record<string, unknown> = {}) => JSON.stringify({ line, tension, at: 1, units: UNITS, ...more });
  const l = lineOf(live('', { open: 2, fulfilled: 1, rest: 0 }));
  for (const line of [restText(l), ...commandText(l, 1047).split('\n')]) assert.ok(cells(line) <= 250, `rest over 250: ${line}`);
  const m = restText(l).match(/(\d+) of (\d+)/)!;
  assert.equal(Number(m[1]), 1, 'passed shown');
  assert.equal(Number(m[2]), 3, 'total adds open, passed and closed');
  assert.ok(isQuiet(lineOf(live('', { open: 0, fulfilled: 0, rest: 0 }))), 'nothing is quiet');
  assert.ok(!commandText(l, 1047).split('\n').some((row) => row.trim() === LABELS.name), 'no name-alone row');
});

test('band line while a check runs shows what runs with counts before quoted words', () => {
  const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' };
  const live = (line: unknown, tension: unknown, more: Record<string, unknown> = {}) => JSON.stringify({ line, tension, at: 1, units: UNITS, ...more });
  const NOW = { said: 'checking 2 of 5', began: 1000, at: 1040, until: 1600, spent: '8.2k tokens' };
  const l = lineOf(live('', { open: 1 }, { now: NOW }));
  for (const line of [restText(l), ...commandText(l, 1047).split('\n')]) assert.ok(cells(line) <= 250, `running over 250: ${line}`);
  assert.ok(!isQuiet(l), 'running is not quiet');
  assert.equal(isEnded(NOW as any, 1040 + 46), true, 'stale ends');
  assert.equal(isEnded(NOW as any, 1041), false, 'fresh runs');
  const quoted = nowText({ ...(NOW as any), said: 'checking 3 of 5: \u00abA note longer than 200 characters is refused.\u00bb' }, 1047, UNITS);
  assert.ok(quoted.indexOf('8.2k') < quoted.indexOf('\u00ab'), `counts before quoted words: ${quoted}`);
  assert.ok(cells(quoted) <= 250, 'quoted line fits');
  assert.ok(cells(nowText(NOW as any, 1047, UNITS)) <= 250, 'now line fits');
});

test('band line with an alert keeps the alert present and distinct and fits a 250-cell pane', () => {
  const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' };
  const live = (line: unknown, tension: unknown, more: Record<string, unknown> = {}) => JSON.stringify({ line, tension, at: 1, units: UNITS, ...more });
  const l = lineOf(live('', { open: 1 }, { alert: 'frame-loop: a hand changed it.' }));
  for (const line of [restText(l), ...commandText(l, 1047).split('\n')]) assert.ok(cells(line) <= 250, `alert over 250: ${line}`);
  assert.ok(!isQuiet(l), 'alerted is not quiet');
  assert.ok(commandText(l, 1047).includes('frame-loop: a hand changed it.'), 'alert present');
  assert.notEqual(commandText(l, 1047).split('\n')[0], 'frame-loop: a hand changed it.', 'alert distinct from rest');
});

test('band line with every count at once adds up with no duplicate task row', () => {
  const UNITS = { seconds: '{n} s', minutes: '{n} m', both: '{m} m {n} s' };
  const live = (line: unknown, tension: unknown, more: Record<string, unknown> = {}) => JSON.stringify({ line, tension, at: 1, units: UNITS, ...more });
  const l = lineOf(live('', { open: 2, fulfilled: 3, rest: 1 }, { flags: { off: 0, opened: 1, outside: 2, unplanned: 1, failing: 1, leftout: 1, unlike: 1 }, spent: '12 model calls' }));
  for (const line of [restText(l), ...commandText(l, 1047).split('\n')]) assert.ok(cells(line) <= 250, `full over 250: ${line}`);
  const m = restText(l).match(/(\d+) of (\d+) settled · (\d+) passed · (\d+) closed by you · (\d+) open/)!;
  assert.deepEqual(m.slice(1).map(Number), [4, 6, 3, 1, 2], 'settled leads, then passed, closed and open, adding up');
  const listed = lineOf(live('', { open: 1, fulfilled: 1 }, { tasks: ['  \u00b7 open  2  Notes can be exported.', '  \u00b7 open  3  Notes keep their tags.'] }));
  const told = commandText(listed, 0).split('\n');
  for (const line of told) assert.ok(cells(line) <= 250, `task line fits: ${line}`);
  assert.equal(told.filter((x) => x.includes('Notes can be exported.')).length, 1, 'task text once');
  assert.equal(told.filter((x) => x.includes('Notes keep their tags.')).length, 1, 'second task once');
  assert.equal(new Set(told).size, told.length, 'no duplicate task row');
  assert.ok(!told.some((row) => row.trim() === LABELS.name), 'no name-alone row');
});

test('person words with tabs, newline in quotes, controls, RTL and marks stay in one logical row', () => {
  const rtl = 'הודעה בעברית עם סדר';
  const words = [
    'Tab\there separates two words.',
    'He said "line one\nline two" and left.',
    'Control here is neutralized.',
    `${rtl} ‪${rtl}‬ with bidi marks.`,
    'café keeps its mark as typed 👍🏽.',
  ];
  const raw = proposal('words5', (r) => {
    r.items = words.map((w, i) => taskRaw(100 + i, w));
    r.holds = [];
    r.found = [];
  });
  const o = opened(raw);
  const rows = withRows(o);
  assert.equal(rows.length, words.length, 'one logical row each');
  for (const r of rows) {
    assert.ok(!r.text.includes('\n'), `newline survives in ${r.id}`);
    assert.ok(!/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u2028\u2029]/.test(r.text), `raw control survives in ${r.id}: ${JSON.stringify(r.text)}`);
    assert.ok(!/[\u202a-\u202e\u2066-\u2069]/.test(r.text), `bidi control survives in ${r.id}`);
  }
  assert.ok(rows[0]!.text.includes('Tab here'), 'tab neutralized');
  assert.ok(rows[1]!.text.includes('⏎'), 'newline in quotes shown as mark');
  assert.ok(rows[1]!.text.includes('"line one'), 'quoted phrase stays in its row');
  assert.ok(!shown('a\tb').includes('\t') && shown('a\tb') === 'a b', 'shown tabs');
  assert.equal(shown('x\ny'), 'x ⏎ y', 'shown newline');
  const sc = screen(o, 78, 'notes', '', false, true);
  for (const line of plain(sc)) {
    assert.ok(!/[\u0000-\u001f\u007f-\u009f\u2028\u2029‪-\u202e]/.test(line), `raw control in drawn line: ${JSON.stringify(line)}`);
    assert.ok(Number.isFinite(cells(line)), 'measured in cells');
  }
  assertWidths(visible(o, 78), effective(78), 'words78');
  for (const line of plain(sc)) {
    const cs = chars(line);
    assert.equal(cs.join(''), line, `split inside a character: ${line}`);
    assert.ok(!cs.some((c) => /^[\u0300-\u036f\u1ab0-\u1aff\u1dc0-\u1dff\u20d0-\u20ff\ufe20-\ufe2f]$/.test(c)), `lone combining mark: ${line}`);
  }
  assert.ok(rows[4]!.text.includes('café'), 'combining mark kept');
  assert.ok(rows[3]!.text.includes(rtl), 'RTL base kept without its bidi controls');
});
