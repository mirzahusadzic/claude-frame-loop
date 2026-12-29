// The person's own answer, kept until it is written. While a tool call, a check's command or the watch's lock keeps the
// person's hand from writing, their on, off or filters answer is asked again after each pause until it lands, so none
// is refused or lost. In each project the newest of theirs by a verb stands alone, a lens's reviewer by the verb and the
// lens, and one more attempt by the verb and the attempt it is in the place of: one that still waits there as they answer
// again is let go, and one that waits in another project stays.
import type { Answer } from '../../types'
import { waitFor, type Ran } from './frameloop'

type Where = Pick<Answer, 'root' | 'folder'>
const placeOf = (of: Where) => of.folder || of.root // no folder where frame-loop stands aside
// What an answer goes by, here and in the host's state: its verb, and the project it was typed in.
export const keyOf = (verb: string, of: Where) => `${verb}\n${placeOf(of)}`
export const verbOf = (key: string) => key.split('\n')[0] ?? key // a release before kept it by its verb alone
// What waits but this verb's answer in this project.
export const without = (all: Record<string, Answer>, verb: string, of: Where) =>
  Object.fromEntries(Object.entries(all).filter(([key, held]) => verbOf(key) !== verb || placeOf(held) !== placeOf(of)))

const newest = new Map<string, number>()
// The person answered under this key some other way, as with the plan they approve: what waits of it is let go.
export const answeredBy = (key: string): number => {
  newest.set(key, (newest.get(key) ?? 0) + 1)
  return newest.get(key) ?? 0
}
// Writes the person's answer now, and answers what that gave. Where it has to wait, `write` is asked again after each
// `pause`, with whether the answer still stands, until it is written or refused for good: then `landed` has it. A write
// that finds its answer let go gives null.
export const untilWritten = async (
  key: string,
  write: (stands: () => boolean) => Promise<Ran | null>,
  pause: () => Promise<unknown>,
  landed: (ran: Ran) => unknown,
): Promise<Ran | null> => {
  const mine = answeredBy(key)
  const stands = () => newest.get(key) === mine
  const first = await write(() => true)
  const again = async () => {
    for (let ran = first; ran && waitFor(ran); ) {
      await pause()
      ran = await write(stands)
      if (ran && !waitFor(ran)) await landed(ran)
    }
  }
  if (first && waitFor(first)) void again().catch(() => undefined)
  return first
}

// One run of something at a time: a call while another is under way does nothing. The place is taken before anything is
// awaited, so of two calls that come together one alone runs, and it is free again however that one ended.
export const oneAtATime = () => {
  let taken = false
  return async (run: () => Promise<void>): Promise<void> => {
    if (taken) return
    taken = true
    try {
      await run()
    } finally {
      taken = false
    }
  }
}
