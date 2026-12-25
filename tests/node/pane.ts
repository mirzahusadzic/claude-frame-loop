// What the settings pane shows, read back from its screen for the tests: a line by its key, a row's list by what it
// offers, and which of it is picked.
import { settingsScreen } from '../../hooks/band/settings'
import type { Offer } from '../../types'

export const lineAt = (s: Offer, key: string, width?: number, rows?: number): string | undefined =>
  settingsScreen(s, width, rows).lines.find(l => l.key === key)?.text
export const rowAt = (s: Offer, key: string) => settingsScreen(s).rows.find(r => r.key === key)
const listed = (s: Offer, key: string) => rowAt(s, key)?.groups.flatMap(g => g.rows) ?? []
export const texts = (s: Offer, key: string): string[] => listed(s, key).map(r => r.text)
export const values = (s: Offer, key: string): string[] => listed(s, key).map(r => r.key.slice(key.length + 1))
export const on = (s: Offer, key: string): string | undefined => values(s, key)[listed(s, key).findIndex(r => r.on)]
