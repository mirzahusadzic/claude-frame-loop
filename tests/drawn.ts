// What the band drew, read back as lines of text, for its tests under the host's kit and for the journeys: a row that
// can be pressed, and the bar of tabs. `flat` is the caller's own reading of one element as text.
type Flat = (x: any) => string

// The lines of a row that can be pressed, a box of its own inside the host's Button, which keeps a cell at its left.
// Undefined for anything else.
export const rowLines = (x: any, flat: Flat): string[] | undefined => {
  const box = x?.type === 'Button' ? (x.children ?? []).find((c: any) => c?.type === 'Box') : undefined
  return box && box.children.map((line: any) => ` ${flat(line)}`)
}
// The bar of tabs in a line, the tab shown in brackets, which stand for the background it is drawn on. Undefined for
// anything else.
export const barLine = (x: any, flat: Flat): string | undefined => {
  const tabs = (x?.children ?? []).filter((c: any) => String(c?.key ?? c?.props?.key ?? '').startsWith('at-'))
  if (!tabs.length) return undefined
  const on = (tab: any) => tab.children.find((c: any) => c?.type === 'Box')
  return ` ${tabs.map((tab: any) => (on(tab).props.backgroundColor ? `[${flat(on(tab))}]` : ` ${flat(on(tab))} `)).join(' ')}`.trimEnd()
}
