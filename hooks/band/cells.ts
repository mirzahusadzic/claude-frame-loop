// Text as a terminal draws it, in cells. A character is what a person sees as one: a letter with its marks, a Hangul
// syllable of its jamo, a flag of two letters, or an emoji with its tone, its selector and what a joiner joins to it.
// It takes the cells of its first code point, two where that is wide or fullwidth, and two where a selector asks an
// emoji's look; a mark, a joiner or a selector alone takes none. frameloop/cells.py measures the same way, and a test
// holds the two tables as one.

// Each range of code points Unicode 17 calls wide or fullwidth, in hex, the unassigned ones between two of them
// taken in; frameloop/cells.py holds the same text.
export const WIDE_RANGES = [
  '1100-115f,231a-231b,2329-232a,23e9-23ec,23f0,23f3,25fd-25fe,2614-2615,2630-2637,2648-2653,267f,268a-268f,2693',
  '26a1,26aa-26ab,26bd-26be,26c4-26c5,26ce,26d4,26ea,26f2-26f3,26f5,26fa,26fd,2705,270a-270b,2728,274c,274e',
  '2753-2755,2757,2795-2797,27b0,27bf,2b1b-2b1c,2b50,2b55,2e80-303e,3041-3247,3250-a4c6,a960-a97c,ac00-d7a3',
  'f900-faff,fe10-fe19,fe30-fe6b,ff01-ff60,ffe0-ffe6,16fe0-1b2fb,1d300-1d376,1f004,1f0cf,1f18e,1f191-1f19a',
  '1f200-1f320,1f32d-1f335,1f337-1f37c,1f37e-1f393,1f3a0-1f3ca,1f3cf-1f3d3,1f3e0-1f3f0,1f3f4,1f3f8-1f43e,1f440',
  '1f442-1f4fc,1f4ff-1f53d,1f54b-1f54e,1f550-1f567,1f57a,1f595-1f596,1f5a4,1f5fb-1f64f,1f680-1f6c5,1f6cc',
  '1f6d0-1f6d2,1f6d5-1f6df,1f6eb-1f6ec,1f6f4-1f6fc,1f7e0-1f7f0,1f90c-1f93a,1f93c-1f945,1f947-1f9ff,1fa70-1faf8',
  '20000-3fffd',
].join(',')
const WIDE: readonly (readonly [number, number])[] = WIDE_RANGES.split(',').map(range => {
  const [from, to = from] = range.split('-').map(hex => parseInt(hex, 16))
  return [from!, to!] as const
})

const within = (cp: number) => {
  let lo = 0
  let hi = WIDE.length - 1
  while (lo <= hi) {
    const mid = (lo + hi) >> 1
    const [from, to] = WIDE[mid]!
    if (cp < from) hi = mid - 1
    else if (cp > to) lo = mid + 1
    else return true
  }
  return false
}
const MARK = /^\p{M}$/u
// What draws nothing alone: a mark, a joiner, a tag, or a Hangul vowel or final that follows its initial.
const unseen = (cp: number, c: string) =>
  cp === 0x200c || cp === 0x200d || (cp >= 0xe0020 && cp <= 0xe007f) || (cp >= 0x1160 && cp <= 0x11ff) || (cp >= 0xd7b0 && cp <= 0xd7ff) ||
  MARK.test(c)
// What joins the character before it: what draws nothing alone, and an emoji's skin tone.
const joins = (cp: number, c: string) => unseen(cp, c) || (cp >= 0x1f3fb && cp <= 0x1f3ff)
// What a joiner joins into one emoji: a pictograph on each side of it.
const pictured = (cp: number) =>
  (cp >= 0x1f000 && cp <= 0x1faff) || (cp >= 0x2100 && cp <= 0x2bff) || [0xa9, 0xae, 0x203c, 0x2049, 0x3030, 0x303d, 0x3297, 0x3299].includes(cp)
const flag = (cp: number) => cp >= 0x1f1e6 && cp <= 0x1f1ff
const PLAIN = /^[\x20-\x7e]*$/

// The characters of a text, as a person sees them, in order.
export const chars = (x: string): string[] => {
  const points = Array.from(x)
  const at = (i: number) => points[i]!.codePointAt(0)!
  const out: string[] = []
  for (let i = 0; i < points.length;) {
    const first = at(i)
    let one = points[i++]!
    if (flag(first) && i < points.length && flag(at(i))) one += points[i++]!
    while (i < points.length && joins(at(i), points[i]!)) {
      const joiner = at(i) === 0x200d
      one += points[i++]!
      if (joiner && pictured(first) && i < points.length && pictured(at(i))) one += points[i++]!
    }
    out.push(one)
  }
  return out
}
// The cells one character takes.
export const cellsOf = (one: string): number => {
  const first = one.codePointAt(0) ?? 0
  if (first < 0x20 || (first >= 0x7f && first < 0xa0) || unseen(first, String.fromCodePoint(first))) return 0
  return within(first) || one.includes('\ufe0f') || (flag(first) && flag(one.codePointAt(2) ?? 0)) ? 2 : 1
}
// The cells a text takes.
export const cells = (x: string): number => (PLAIN.test(x) ? x.length : chars(x).reduce((n, one) => n + cellsOf(one), 0))
// The longest end of a text that fits in `n` cells, cut between characters.
export const tailIn = (x: string, n: number): string => {
  if (PLAIN.test(x)) return n > 0 ? x.slice(-n) : ''
  let used = 0
  let out = ''
  for (const one of chars(x).reverse()) {
    used += cellsOf(one)
    if (used > n) break
    out = one + out
  }
  return out
}
// Spaces that fill a text out to `n` cells.
export const padTo = (x: string, n: number): string => ' '.repeat(Math.max(0, n - cells(x)))
