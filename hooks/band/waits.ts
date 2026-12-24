// The person's own answer, kept until it is written. While a tool call, a check's command or the watch's lock keeps the
// person's hand from writing, their on, off or filters answer is asked again after each pause until it lands, so none
// is refused or lost. The newest of theirs by a verb stands alone, a lens's reviewer by the verb and the lens, and one
// more attempt by the verb and the attempt it is in the place of: one that still waits as they answer again is let go.
import { waitFor, type Ran } from './frameloop'

const newest = new Map<string, number>()
// The person answered by this verb some other way, as with the plan they approve: what waits of it is let go.
export const answeredBy = (verb: string): number => {
  newest.set(verb, (newest.get(verb) ?? 0) + 1)
  return newest.get(verb) ?? 0
}
// Writes the person's answer now, and answers what that gave. Where it has to wait, `write` is asked again after each
// `pause`, with whether the answer still stands, until it is written or refused for good: then `landed` has it. A write
// that finds its answer let go gives null.
export const untilWritten = async (
  verb: string,
  write: (stands: () => boolean) => Promise<Ran | null>,
  pause: () => Promise<unknown>,
  landed: (ran: Ran) => unknown,
): Promise<Ran | null> => {
  const mine = answeredBy(verb)
  const stands = () => newest.get(verb) === mine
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
