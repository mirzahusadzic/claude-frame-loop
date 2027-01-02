// A proposal as the band shows it: the stored file read back and made safe to draw
// (hooks/band/frameloop.ts, proposalOf). Every text is a string, every list a list. A proposal is a plan of pieces,
// built by code from the session's ledger, or a close of tasks already in the frame.
// A part of a piece, with its question: `under`, the row above its question belongs under; `kind`: what it asks, a
// question of the session's, an extra, that it stays open, or a risk the person takes; '' where it asks nothing.
// `read`: whether the review of its piece is asked it, as a part seen in the work or settled by the person.
export type Part = { words: string; ask: string; under: string; kind: '' | 'question' | 'read' | 'extra' | 'open' | 'risk' }
// A row: a task of the person's above the pieces, owned by `parts`, or a piece. `ask` is the session's own question
// to the person, where the row says more, less or other than their words; `lid` the row's item id; `under` the ids a
// piece's own row rests on, and `parts` its parts.
// `on`: the found items the row's item or its parts rest on, by their ids.
export type Item = { words: string; owner: string; ask: string; lid: string; under: string[]; parts: Part[]; on: string[];
  narrows?: boolean } // `narrows`: a row of a step a close names, never a piece of its own
// An item the session found, with no check: kept beside the rows and never read. `declared` where the person said it;
// `rested` where a row or a check of the plan rests on it, itself or through what else was found.
export type Found = { lid: string; words: string; declared: boolean; rested: boolean; paths: string[] }
// A check: `byCommand` where a command checks it, its detail that command; else its detail the paths a change must not
// touch. `piece`, the piece a command checks; `joins`, for a contract, its provider and dependents.
export type Hold = { words: string; detail: string; byCommand: boolean; piece: string; joins?: { provider: string; dependents: string[] } }
// A plan laid out again, as `show` answers it: `before` each check its plan held, and `counts` the tasks and commands
// it adds, revises and carries, each as [tasks, commands]. `stands`, what of it the plan of the frame holds already, by
// its place among the proposal's items and holds, a part as its step and its place there; none where nothing says.
export type Stands = { items: number[]; parts: [number, number][]; holds: number[] }
export type Revision = { before: Hold[]; counts: { new: [number, number]; revised: [number, number]; carried: [number, number] }; stands?: Stands }
export type Proposal = {
  id: string
  kind: string
  place: string
  // the plan of the frame it lays out again or takes on; none for a new one
  plan?: string
  items: Item[]
  holds: Hold[]
  reason: { words: string; about: string | string[] } | null
  found: Found[]
  // the request the plan answers, by which a task the session worded asks and one quoting the person stands
  asked?: string
  // the step too large to review that this plan's smaller steps take the place of, by its words
  split?: string
  // an amend: what it rests on, and each check it changes
  amend?: { base: string; changes: Change[] }
  // what the picker asks by itself, of steps nobody but the person can settle: for each item, a line each, what keeps
  // the step from passing, and the task it serves
  asks?: { told: string[]; of: string; atEnd?: true }[]
}

// One check an amend changes: its handle and its id, the step it stands under, the words of the row, what checked the
// row and what that gave, a line each, the command that takes its place, why, and the one question it asks.
export type Change = { target: string; replaces: string; piece: string; words: string; was: string[]; command: string; why: string; ask: string }

// The one open proposal, as the picker in its pane holds it, and the ids stored while it was open, which wait their
// turn. `shown` is the digest `show` gave of the proposal as drawn, which the writer is held to; `check` the switch
// as `show` read it. `cursor` is the stop under the cursor: a row by its id, or `ok`; `answered` the rows under review
// the person said yes to;
// `kept` the rows a proposal this one took the place of had answered, each by its words, its question and the row that
// asks about, kept where they stand unchanged; several alike, each by its place among them too;
// `settled` each question of a plan the person already said yes to in the plan they approved, by its part's words
// and the question;
// `changing` the stop the person pressed enter on, under which its one line is open in the pane; `typed` their words in
// that line as they type them; `changed` the line they sent as their change, there or at the host's prompt, while the
// session answers it and the picker is
// closed; `details` the row whose details are open; `help` the list of keys; `aside` the picker closed by esc, the
// proposal waiting; `writing` and `failed` the writer's run and its refusal.
// The picker's groups, which 1 to 5 move between: what the person must answer and take on, the work, what was found,
// the checks, and the lenses.
export type Group = 'decide' | 'work' | 'found' | 'checks' | 'lenses'
// What a review may look for, by its name: the question it asks, whether the person ticked it, and `by`, who reviews it
// and who gets the code; `papers`, the same where the documents go too; `more`, a line each, how hard they think, what
// they may use and who is billed; `who`, which tells one reviewer from another; `once`, asked once a step; `apart`, one
// of its own, which takes a call more. Last among them stands the tick that lets the lenses read documents too, which is
// no lens, with what the person should know of it as its `note`.
export type Lens = { name: string; asks: string; on: boolean; by?: string; papers?: string; more?: string[]; who?: string; once?: true; apart?: true; note?: string }
export type Open = {
  id: string
  proposal: Proposal
  shown: string
  check: 'on' | 'off'
  settled: string[]
  // the omitted rows, as `show` read them, each drawn in Decide under what the person takes on
  leaves: string[]
  // why it cannot be approved now, as it would be one plan more than there may be open; none where it can
  full?: string
  // then each row still open in the plans that take the places up, by which a close can make room for it
  blocking?: string[]
  // the request it answers with the sieve under it, sent with a change to it; none where no sieve sorted it
  sieve?: string
  // each Git filter that waits for the person's yes, by its name and what it runs, asked once
  filters?: string[]
  // the lenses the person may tick for this plan, `scope`, its own rows, the first; none where the plan offers none
  lenses?: Lens[]
  // what the picker says of the calls the ticks take, by its name, as `show` words it, for the numbers and the lenses to
  // be set in as the ticks change: `elsewhere` a question, only for a plan that was approved elsewhere
  ticked?: Record<string, string>
  // the person pressed the last tick left, which stays: the tab says so until they move
  lastLens?: boolean
  // for a plan laid out again, the checks its plan held before and what it adds, revises and carries; none for a new plan
  revision?: Revision
  cursor: string
  answered: string[]
  kept: string[]
  changing: string
  typed: string
  changed: string
  over?: true // beside `changed`, where their noes left nothing new in it and an addition is to settle: it leaves with them
  refused?: string[] // the noes that left nothing new in it, as they went out; it stands turned down while they do
  lensed?: true // they ticked a lens in it, or in the one whose place it took
  details: string
  help: boolean
  helpAt?: number // the page of that list shown, from 0, where the pane is too short for it all
  aside: boolean
  writing: boolean
  failed: string
  // the group drawn, Decide where none is kept
  group?: Group
  // the person gave their OK while a tool call was out, so it could not be written yet: kept, and asked again until it is;
  // not `waits`, which an older band kept with no OK given
  given?: boolean
  // that OK is being asked again right now, or they took it back while it was written: they may still take it back
  again?: boolean
  // where they stood as they pressed OK, for an n right after it to act there
  from?: { group: Group; cursor: string }
  // the rows the person said no to with n: OK then sends them back as their change, and builds nothing
  declined?: string[]
  // the digest of the newest message the person sent since it opened, and since they last did anything in it: the
  // session may withdraw it at that one alone. Empty for one that holds a paste
  said?: string
  // the session's withdrawal that came while the writer had the plan, by the digest of the message it goes by: settled
  // as that write ends
  drop?: string
  // what they sent while the writer had the plan, which waits for that write to end: their noes, by an OK over rows
  // marked no, or their words under a row, with what the session is told beside them
  sends?: 'noes' | { text: string; told: string[] }
  // the try the writer began: by when it writes or never does, in milliseconds, and what it was asked. `late` once it gave
  // no answer in that time, so nobody knows whether it wrote; `told` once the session was told so
  tried?: { until: number; args: string[]; late?: true; told?: true }
  // the session was told that what becomes of the OK being written follows
  follows?: true
}
// What a proposal is about, which one that takes its place shares: its kind and place, the plan it brings back, the
// checks an amend changes, and the rows a close names.
export type About = { kind: string; place: string; plan?: string; checks?: string[]; rows?: string[] }
// A proposal stored while another was open, by its id, with what it is about; `was`, how the person left it where another
// came in front: the steps the picker asks about by itself behind a plan, and a plan held back behind a close.
export type Waiting = { id: string; was?: Open } & About
// `told`: each proposal closed with nothing written, as the sentence the session is told at its next prompt;
// `ever`: whether this session's picker ever held a proposal, so each prompt then says how it stands; `closing`:
// the one line that tells what the person approved last, drawn in the band until their next prompt; `at`: the
// project this picker is of, and `away`: the pickers of the projects the session has left,
// each as it stood, by its machine folder.
export type Picker = { open: Open | null; waiting: Waiting[]; told: string[]; ever: boolean; closing: string
  at?: Place; away?: Record<string, Picker> }
// A project a session works in: its machine folder, '' outside a repository, the root it was asked from, and its name.
export type Place = { folder: string; root: string; name: string }

// What the band, as a second witness, found changed outside the picker: the sentence on its line, and whether the
// session has been told it yet.
export type Witness = { line: string; told: boolean }

// Where the host seated the picker's pane, for the proposal `id`: `shown` drawn with the keyboard given it once at
// least, `unheld` drawn but never given the keyboard, `undrawn` open but waiting undrawn on a terminal too narrow for
// a pane nobody asked for; '' where no pane is open.
// `away` where it held the keyboard once and holds it no longer.
export type Seat = { id: string; seat: '' | 'shown' | 'unheld' | 'undrawn' | 'away' }

// The prompts the band gave a session, one a request, each by the digest `propose` answered, the newest last: a plan
// brought back is laid out under its own request again, which had its prompt before.
export type Laid = { session: string; given: string[] }

// The person's own on, off, filters or reviewer answers that wait to be written, by their verb, a lens's reviewer by the
// verb and the lens, and by the project it was typed in: the newest of each there, when it was given, and that project,
// by its root and its machine folder; and what it waits for, as the Python side last said it.
export type Answer = { to: string; at: number; root: string; folder: string; waits?: string }

// The settings pane as the person has it open: why their router offers nothing, '' where it does; each model they may
// pick, `session` the session's own, by its name, with who gets the code and who is billed, both in a line, how hard it
// may be told to think, and whether its calls can be held to an amount of money; `same`, the choice a lens has beside
// them, to go with the plan's rows; `at`, how a model and its effort read, and `thinks`, its row's name; `often`, the words for how often one is
// asked; `limits`, what a lens's own reviewer may be held to, and `limited`, their row's name; each lens of `lenses`,
// `scope` the plan's rows, the first; `of`, the tab shown, a lens whose reviewer the lists pick or `recipes`; why Save was
// refused; the `list` that is open, by its row, '' for none, with its `page`, and the `row` whose list was the last one
// open, where the keys go back; and the `place` it was opened in, where Save writes though the session has moved since,
// none in one a reload of the module found from before; and `ring`, the row the host's ring is on.
export type Choice = { model: string; who: string; costs: string; said: string; efforts: string[]; priced: boolean }
// What they sent in this session to one project: how many messages, the newest of them, each with the plan it was typed to
// as a change, by each plan approved how many there were as they pressed its OK, and of an OK under way the same.
export type Sent = { n: number; sent: { said: string; on: string; n: number }[]; approved: Record<string, number>; ok?: { id: string; n: number } }
// One limit, by the name the verb takes: what it is of, the words for none, and each amount to pick, alone and in a line.
export type Limit = { name: string; asked: string; none: string; offers: { value: string; said: string; whole: string }[] }
// An arrangement of who reviews to fill in: what it does, or what of it the router does not serve, `needs`; and who it
// gives each check it says anything of, every other lens going with the plan's rows.
export type Recipe = { name: string; said: string; needs: string; sets: { name: string; model: string; effort: string; often: string; limits: Record<string, string> }[] }
export type Offer = {
  router: string; at: string; thinks: string; often: Record<string, string>; limits: Limit[]; limited: string; recipe: string; recipes: Recipe[]
  same: Choice; choices: Choice[]; lenses: Look[]; of: string; refused: string; list: string; page: number; row: string
  place?: Place; ring?: string; papers?: Papers
}
// Whether each new plan starts with the documents ticked, `on` or `off`, in the settings pane: what that tick does, what is
// picked and, under `was`, what is kept, the words for either, and what one they saved waits for.
export type Papers = { name: string; asks: string; on: string; was: string; said: Record<string, string>; waits?: string }
// A lens in the settings pane: what it asks; who reviews it now, by name and as the Python side says it whole, and as the
// verb takes it under `was`; and the model, the effort, how often it is asked and its limits, '' for none, picked for it, on screen
// alone until Save. `waits` where one they saved is not written yet: it is picked then, and stands under `was`.
export type Look = {
  name: string; asks: string; who: string; said: string; was: string
  model: string; effort: string; often: string; limits: Record<string, string>; waits?: string
}

declare module 'claude-code' {
  interface PluginState {
    'frame-loop': {
      picker: Shaped<Picker>; live: string; witness: Shaped<Witness>; beat: number; asked: string; drafted: boolean; seat: Shaped<Seat>
      laid: Shaped<Laid>; fresh: boolean; since: Shaped<Record<string, Sent>>; blocks: Record<string, string[]>; answers: Shaped<Record<string, Answer>>
      settings: Shaped<Offer>; turnEnded: number
    }
  }
}
