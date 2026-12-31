// Every fixed word the band shows or says. Every other sentence is the Python side's, shown as given;
// these are the picker's words, the line's counts and its tool's own words, in one place so a script can
// gather them into the page of everything said.
export const LABELS = {
  name: 'frame-loop',
  // The picker's header: the project, whether the check is off, and at its right the lenses ticked, after this.
  pick: 'pick', // the title of the pane
  lensesOn: 'lenses · ',
  checkOff: 'check off', // in the header, and said once, never counted, wherever work waits on the switch
  checkNext: 'check on from next prompt', // switched on by the person, until a prompt takes it
  tasks: 'task{s}',
  commands: 'command{s}',
  // A plan laid out again: what stands beside why it is back, the tasks and commands joined by `and` before each of the
  // three; and in Checks, each check the plan held before by its words, kept as it was or the check it replaces.
  revision: { added: 'added', revised: 'revised', kept: 'kept', and: 'and', replaces: 'Replaces ' },
  // The last line while the pane does not hold the keys, which the person gives it with ctrl+x tab: how to give them,
  // and the keys they will be; what a line typed in the host's prompt is, and what enter there sends.
  toAnswer: 'ctrl+x tab, then',
  hintAll: 'What do you want to change?',
  sendsAll: 'enter sends it as your change to the whole proposal',
  // The line enter opens under a row, dim while empty.
  inputHint: 'enter to confirm · or write your change here',
  // The lines of a list out of view above and below its window, in a pane shorter than the whole.
  more: 'more',
  above: '↑',
  below: '↓',
  // The headings over the reason of a plan: the mismatch that brought it back, or that another tool approved it, with
  // nothing asked before; and the table's heading.
  again: 'Why it is back',
  takenOn: 'Approved elsewhere',
  build: 'I\'d build',
  check: 'Check',
  // The status words at the right edge, and the marks of the path, the note, the cursor, a list to
  // open or close, and a lens that has a reviewer of its own.
  review: 'Review',
  yes: 'Yes', // in small letters beside its key, as No is
  no: 'No', // a row the person said no to, with n: OK then sends it back as their change
  note: '↳ ',
  cursor: '❯',
  unfolds: '▾',
  folds: '▴',
  own: '•',
  down: ' → ',
  ok: 'OK, build it',
  okDecline: 'OK, send back the rows marked no',
  okSave: 'OK, save your answers', // where the picker asks by itself about steps nobody but the person can settle
  noTo: 'No to these rows:', // the change OK sends where rows are marked no, each row quoted on a line under it
  // A line the person sends at the host's prompt while the picker is open: their change, to the row they chose or to the
  // whole proposal, as the session is told it beside their line, which reaches it as they typed it.
  change: 'frame-loop · the person’s message is a change to proposal',
  row: 'row',
  changeTold:
    'frame-loop · next: sort the request again with every change so far, on the lists given here if any, then propose ' +
    'it again · build nothing until approved · a message not about it → ' +
    'answer it; it opens again unchanged · asked to drop it → withdraw it',
  writing: 'writing…',
  okLeft: ' · {n} left to answer', // after OK, until none is
  okGiven: 'OK given · goes through once the running command ends', // in the pane, and above the prompt with it closed
  // A proposal of pieces as the person reads it: what they asked for, each with its pieces under its details; the
  // questions and the extras under the row they belong to; and every check on one row.
  // Each row says what it is first, numbered so a question shows the task it belongs to.
  extra: 'Extra: ',
  atEnd: 'Asked at the end: ', // what nothing can check in one go: one yes or no, once all else of the plan is settled
  risk: 'Risk: ', // to the session alone, as the picker has the heading
  keepIt: 'Keep it?',
  isOk: 'OK?',
  // What the session found, with no check, under the row resting on it and in Found; and what the person said that
  // became no task, asked whether to leave it out, and told so once they say yes.
  found: 'Found: ',
  cutLeft: '…', // before a path cut from the left, so the name of its file stays
  cutMore: '+', // before how many more files a column holds than it shows
  yourWords: 'Your words: ',
  noTask: 'Nothing here is planned for it. Leave it for later?',
  leftOut: 'Left out: ', // to the session alone too
  leftOutRows: '{n} rows you approved.', // several, asked in one question
  gitFilters: 'Nothing is checked unless Git filters run here, as you. Let them run?', // a no is an answer: it builds
  // a plan laid out again to split a step held as too large to review: its smaller steps take that step's place
  splitStep: 'Split «{words}» into smaller steps, as it is too large to review?',
  // The request a plan answers: a paste kept as one line with its size, and the earlier lines the bound left out.
  pastedLines: 'lines pasted',
  earlierLeftOut: 'earlier line{s} left out',
  partLead: '  · ',
  detailContract: 'contract: ',
  contractTo: ' to ',
  // What the session is told of the questions the person said yes to, beside what they approved.
  answeredYes: 'I said yes to:',
  // A check's command, as a row's details name it.
  detailCommand: 'command: ',
  // The last line while the pane holds the keys: each key that applies now, and its meaning; and the full list.
  keys: {
    enter: 'enter',
    change: 'change',
    confirm: 'confirm',
    send: 'send your change',
    build: 'build',
    tab: 'tab',
    next: 'next',
    page: 'pgup pgdn',
    pageMeans: 'a page',
    d: 'details',
    help: 'h',
    helpMeans: 'help',
    esc: 'esc',
    close: 'close',
    back: 'back, nothing sent',
    groups: '1–{n}', // the digits of the tabs shown
    groupsMeans: 'tabs',
    space: 'space',
    tick: 'tick or untick',
  },
  // The picker's groups, in their order, by the digit that shows each: what the person must answer and take on by
  // approving, the work, what the session found, the checks, and what the reviews look for.
  groups: { decide: 'Decide', work: 'Work', found: 'Found', checks: 'Checks', lenses: 'Lenses' },
  // What a review looks for, a row each with its tick; how many model calls a finished step then takes; and why the
  // last tick stays.
  ticked: '[x]',
  unticked: '[ ]',
  lensCalls: 'model call{s} for each finished step',
  lastLens: 'At least one must stay ticked. /frame-loop off stops all reviews.',
  // The headings in Decide: every question; the risks, taken on by approving; the rows a plan laid out again drops; and,
  // where the picker opened by itself, the steps it asks about.
  decideAsks: 'To answer',
  decideRisks: 'Risks you take',
  decideLeaves: 'Taken out of the plan',
  decideSteps: 'What did not pass',
  help: [
    '↑ ↓, tab, shift+tab  move between the rows of the group shown, and OK, build it in Decide, round again at either end',
    'pgup pgdn  move a page up or down the list',
    'a digit  show the tab of that number, as the bar counts the tabs that hold anything',
    'y  yes: answers the row under the cursor and goes to the next under review',
    'n  no: marks the row under the cursor no; OK then sends the rows marked no back as your change, and builds nothing',
    'enter  open a line under the row; enter in the empty line confirms a row under review, words send your ' +
      'change, and on OK it builds it',
    'o  build it, once nothing is left to review',
    'd  the details of the row: its steps, their parts and their checks',
    'space  tick or untick what a review looks for, in the tab Lenses',
    'h  this list; h again closes it',
    'esc  close this list, or the picker for now, nothing approved; /frame-loop reopens the picker as you left it',
  ],
  // The picker closed by esc, waiting undrawn where the terminal is too narrow for a pane nobody asked for, or open
  // without the keyboard; closed while the session answers their change; and the one line that tells what was approved.
  waiting: 'a plan waits',
  asks: 'a question waits', // one the picker opened by itself for, no plan
  opens: '/frame-loop opens it',
  answers: 'ctrl+x tab answers it',
  emptyFirst: 'the prompt holds words: empty it, then /frame-loop answers it',
  changeSent: 'your change went to Claude',
  opensAgain: 'the plan comes back after its answer',
  approved: 'approved',
  closed: 'closed',
  in: 'in',
  // The propose call's one quiet line in the transcript.
  proposed: 'proposed',
  inPicker: 'in the picker',
  layingOut: 'laying out',
  proposing: 'proposing',
  sentBack: 'not kept',
  counts: { open: 'open', fulfilled: 'passed', rest: 'closed by you', unreviewed: 'not reviewed', skipped: 'skipped', settled: 'settled' },
  // The band at rest: the tree's tension with its total, "1 of 6 passed", then what needs the person's eye, each
  // counted by `many`, then what the checks of this session spent.
  of: 'of',
  flags: {
    opened: 'open again',
    outside: 'file{s} outside the plan',
    unplanned: 'file{s} changed outside a task', // every task settled as it changed
    unlinked: ['file’s changes weren’t linked to a task', 'files’ changes weren’t linked to a task'], // a task open
    failing: 'command{s} or rule{s} failed',
    leftout: 'frame file{s} left out',
    unlike: 'file{s} not as approved',
  },
  // While a run goes on: a frame of the spinner each second, how long it has run, and what it spends.
  spinner: ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'],
  ended: 'ended · no answer',
  // What can be typed: a heading, then a line each, the command, two spaces and what it does. The prompt offers the
  // same words.
  usage:
    'what you can type\n' +
    '/frame-loop  show where the work stands\n' +
    '/frame-loop on  turn the check on, so each finished step is reviewed\n' +
    '/frame-loop off  turn the check off, so no model is called\n' +
    '/frame-loop settings  choose who reviews, how often and at what limits\n' +
    '/frame-loop again  give a reviewer asked once per step another attempt',
  // /frame-loop with nothing else to say and no proposal held: what is so, then the check where off.
  noPlan: 'no plan',
  personOnly: 'frame-loop: on, off, settings and again · refused · the person’s alone',
  cannotRun: 'could not run',
  noAnswer: 'no answer within {n} seconds',
  command: 'Show where the work stands, switch the check on or off, or choose who reviews',
  // The settings pane: who reviews now, as the Python side says it, and for where; the first of its rows, the others
  // named by that side too; an effort nobody picked; Save, with how much it would change, before which nothing does; and
  // the last line while the prompt has the keyboard.
  here: 'this project only',
  reviewer: 'reviewer',
  left: 'model default',
  save: 'Save {n} change{s}',
  takeKeys: 'ctrl+x tab to use this pane',
  // What the session is told of the picker, which it alone reads.
  pickerActs:
    'frame-loop · next: point to the picker in one sentence and retell none of the plan · say what stands half-built, ' +
    'if anything does · end the turn · the answer is the person’s next message',
  replaced: 'frame-loop · replaces proposal {id} · about the same plan · dropped, nothing of it written',
  pickerNow: 'frame-loop · picker:',
  pickerHolds: 'proposal',
  pickerAside: 'closed for now by the person',
  pickerChanged: 'closed until this turn ends',
  pickerWaiting: 'waiting:',
  unapprovedTold:
    'frame-loop · nothing of it approved → build nothing toward it; a message answering it → sort the request again ' +
    'with that change, on the lists given here if any, and propose it again; one that drops it → withdraw it',
  unknownTold: // in its place while an OK is being written, or gave no answer in its time
    'frame-loop · whether it is approved is not known yet → build nothing toward it; the result follows',
  closedUnwritten: 'closed · nothing written',
  unplaced: 'not shown here',
  // The withdraw tool: the session's way to close a proposal at the person's word, and only there.
  withdrawTool:
    'Withdraw the proposal open in frame-loop’s picker, only where the person’s newest message asks to drop it ' +
    'altogether. Give that message whole, as they typed it, as `words`, and `asks_to_drop` as true only where it asks ' +
    'for that, and not to change the proposal, keep it or put it off. ' +
    'Any other message is no leave to: propose it again with their change, or leave it open. One that ' +
    'came before another of theirs, or before they answered in the picker, counts no more; where you cannot tell, ' +
    'or theirs holds a paste, ask them in a line. Nothing of it is approved or written.',
  withdrawId: 'the id of the proposal to withdraw, as the picker holds it',
  // The amend tool: checks of an approved plan, each changed to a command, through the picker.
  amendTool:
    'Change what checks one or more rows of an approved plan, each to a command. Use it where a command of the plan ' +
    'is itself at fault, or where a command shows a row better than a review of the change does, never to get past a ' +
    'check the work does not meet. frame-loop rebuilds the plan around the changes and opens it in the picker, with ' +
    'a question for each; only the person approves it.\n\n' +
    'Each change names its `target`, the new `command` and the `reason`, and says what gives way:\n' +
    '- Where a command checks the row now, `now`: that command, whole, as the status gives it.\n' +
    '- Where a review reads the row, `ends_review`: true. That review of the row then ends for good. Send it only ' +
    'where you mean to end one, never to mend a command.\n\n' +
    'A change that does not fit its target is sent back with nothing kept. Every other row keeps its review and its ' +
    'answers, and the new command runs at the next turn’s end where the step is done.',
  withdrawRefused: 'refused · only at the person’s newest message, whole, with no answer of theirs after it · proposal',
  cannotLook: 'frame-loop: look · approvals and switch not put back',
  tool:
    'Bring the person’s request to them as a plan in frame-loop’s picker, where they approve it. Call this ' +
    'before the first edit when they ask for work that no approved plan covers, however small, and again, with a ' +
    '`reason`, when approved work turns out wrong or is to change. Don’t call it for a question, or for work an ' +
    'approved plan already covers.\n\n' +
    'You sort the request, and frame-loop builds the plan from that. It takes two calls:\n' +
    '1. A title alone. For new work, send it before you look into the code. It keeps nothing, and answers with their ' +
    'request and the sieve, the lists to sort it on. Keep apart what they asked for, what you assume and what you do ' +
    'not know yet. Then look up what bears on it and go back over the gaps, before you settle on any plan.\n' +
    '2. The matrix that gives: each thing they asked for, each you read into it, propose or found, and each you cannot ' +
    'know yet, as an item with its four labels, what it rests on and how it is checked, and last the order of work.\n' +
    'For a change to approved work, call 1 is `change` beside the title: the words of a task of that plan. It shows ' +
    'what they approved of it apart from what they sent since. The `reason` comes with the matrix, as one with no items ' +
    'closes what it names.\n' +
    'frame-loop mends small slips in it, and answers with what to do next or what to put right.\n\n' +
    'What becomes of the items\n' +
    'Each item says one thing. Its labels are yours to give: frame-loop makes none up, and sorts the items by them.\n' +
    '- A declared commitment becomes a task. Give one for each thing they asked for: what the software does once it is ' +
    'done, in plain words of your own. Leave none out, as the picker asks about one that no work serves.\n' +
    '- What you propose becomes the work under the task it rests on.\n' +
    '- An unknown with no check becomes a risk, which they take as they approve.\n' +
    '- What you found and what you read into their words stand beside the plan, unless they are checked.\n' +
    '- Each step of the `order` carries the items its work makes so.\n\n' +
    'How each item is checked\n' +
    'With the check on, one review reads each finished step’s code change and answers yes or no for each item ' +
    'checked `seen` or `person`. What that change does not show is looked for in the plan’s other finished steps.\n' +
    '- `seen`: something the software does that the changed lines show. Ask which lines would show it. If none ' +
    'would, or only a test’s, use another check.\n' +
    '- `command`: something only a run shows, such as tests that pass, an exact number, or old behaviour that stays. ' +
    'It proves only what it tests.\n' +
    '- `person`: a choice only they can make, such as what a word of theirs means. The check’s words ask them ' +
    'as they approve. The item says what the software does if they say yes, and the review looks for that in your ' +
    'change. A limit they accept in code you leave as it is shows in no change, so it is an unknown.\n' +
    '- `untouched`: files that must stay as they are.\n' +
    '- A task passes once the work under it has and, as its plan ends, a review finds it in the plan’s changes. One ' +
    'no code change shows, as «It comes with a test.» or «Old notes stay.», takes a command as its own check with ' +
    'no work under it, and passes by it. Tests you add unasked need no item.\n\n' +
    'Give each other task about what the software does an item checked `seen`, even where commands cover it too. No ' +
    'review reads tests or documents: check those by a command, and never call them verified.\n\n' +
    'Example\n' +
    '`{"title":"Count the notes","items":[{"id":"T1","words":"The list says how many notes there are.","layer":' +
    '"user_posture","role":"commitment","provenance":"declared","status":"established"},{"id":"W1","words":"The count ' +
    'follows each note added or removed.","layer":"implementation","role":"implementation","provenance":"proposed",' +
    '"status":"proposed","rests":[{"kind":"item","id":"T1"}],"check":{"how":"seen"}},{"id":"W2","words":"The tests of ' +
    'the count pass.","layer":"evidence","role":"evidence","provenance":"proposed","status":"proposed","rests":[{' +
    '"kind":"item","id":"T1"}],"check":{"how":"command","command":"python3 -m unittest tests.test_count"}}],"order":[{' +
    '"words":"The list counts its notes","carries":["W1","W2"]}]}`',
} as const

// A label's words for one and for many: one text whose `{s}` many take, or a text for each.
export const forms = (said: string | readonly [string, string]): readonly [string, string] =>
  typeof said === 'string' ? [said.replaceAll('{s}', ''), said.replaceAll('{s}', 's')] : said
export const many = (n: number, said: string | readonly [string, string]): string => `${n} ${forms(said)[n === 1 ? 0 : 1]}`

// The tool's input, as the session reads it: the ledger it answers the prompt with, less the person's request and the
// digests of the prompts it saw, which the band adds. Only `title` is required, as a title alone asks for the prompt;
// each item needs its four labels, which are the agent's to give. null stands for none. Every field reaches the model
// whole, so each rule its words meet, and each that sends a plan back, is told in it.
const text = { type: 'string' }
export const SCHEMA = {
  type: 'object',
  properties: {
    title: text,
    change: text,
    items: {
      type: 'array',
      description: 'the matrix the sieve gives: one entry for each thing they asked for, each you read into it, each ' +
        'you propose or found, and each you cannot know yet',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', description: 'its id, such as T1: a letter, then letters, digits, dots, dashes or underscores' },
          // what makes a row easy to read, told in the schema itself; none goes back for its length or its wording
          words: { type: 'string', description: 'what the person reads in the picker and the review is asked: one ' +
            'plain sentence about the software, best about 80 characters, never about "the person". It begins with ' +
            'what they get or see, never a path, a flag or an id, and has none of frame-loop\'s own words for a ' +
            'plan, as ledger, item, claim or provenance. Words copied whole from their request may be longer' },
          // the four labels of the sieve, each the agent's own to give: none is filled in for it (`ledger.set_out`)
          layer: { enum: ['user_posture', 'product_posture', 'sponsor_posture', 'architecture', 'implementation', 'evidence', 'uncertainty', 'consequence'] },
          role: { enum: ['commitment', 'interpretation', 'implementation', 'evidence', 'unknown', 'consequence'] },
          provenance: { enum: ['declared', 'source_supported', 'proposed', 'unverified'] },
          status: { enum: ['established', 'observed', 'proposed', 'disputed', 'unknown', 'missing'] },
          rests: {
            type: 'array',
            description: 'what it rests on: { kind: "item", id } for another item, { kind: "lines", path, from, to } ' +
              'for lines of a file of the project, { kind: "external", words } for anything else; empty for nothing. ' +
              'Work rests on the task it serves, and a task on none of the work',
            items: {
              type: 'object',
              properties: {
                kind: { enum: ['lines', 'item', 'external'] },
                path: text,
                from: { type: 'integer' },
                to: { type: 'integer' },
                id: text,
                words: text,
              },
              required: ['kind'],
            },
          },
          check: { type: ['object', 'null'], description: 'how it is checked; null for what you found, and for a task ' +
              'that passes with the work under it. An `untouched` one gives the `paths` that stay as they are, and a ' +
              '`contract` a command failing while the work of one step and the steps using it do not fit. What nothing ' +
              'here can show, as how it runs on another system or a limit they accept, is an unknown with no check. The ' +
              'person takes it as they approve, and nothing is done for it',
            properties: {
              how: { enum: ['seen', 'command', 'person', 'untouched', 'contract'] },
              words: { type: 'string', description: 'for a person, one question to them as "you" that has yes for an ' +
                'answer, ending on its one question mark; none needed for any other, which ' +
                'takes its item\'s own' },
              command: { type: 'string', description: 'for a command or a contract: one line, run as the person from the top ' +
                'of the project as the turn that finished its step ends. It fails where its item is not so, which for ' +
                'something new is until the work is done. It ends within 30 seconds, and all of a plan together ' +
                'within 60, time for the real tests of the work. What takes longer you run yourself before the ' +
                'step is done, and tell the person its result. Leave `.frame/`, where frame-loop writes the plan, out of a ' +
                'check of every file, as a formatter\'s' },
              paths: { type: 'array', items: text },
              provider: { type: 'string', description: 'for a contract: the words of the step whose work the others use' },
              dependents: { type: 'array', items: text, description: 'for a contract: the words of the steps that use it' },
            },
            required: ['how'],
          },
          opening: { type: 'boolean', description: 'true for what neither a review nor a command can settle in one go, which the person is asked at the end; a step still carries it' },
        },
        required: ['id', 'words', 'layer', 'role', 'provenance', 'status'],
      },
    },
    order: {
      type: 'array',
      description: 'the order of work, each step what its work makes so, as one claim and never an activity, ' +
        'in words of its own that no item and no other step has, and the ids of the items it carries: every item ' +
        'to work, a task with a check of its own too, each once; an untouched rule, a contract and a risk need ' +
        'no step. A review reads at most 256 KB of a step\'s code change, so larger work is several steps',
      items: {
        type: 'object',
        properties: { words: { type: 'string', description: 'held to the same rules as the words of an item' }, carries: { type: 'array', items: text } },
        required: ['words', 'carries'],
      },
    },
    reason: {
      type: ['object', 'null'],
      description: '{ words, about } where approved work turned out wrong or is to change: what is wrong, and the ' +
        'words of the task it is about, or of several rows of one plan. Send with it each task it is about and every ' +
        'row under that task, those that stay too; a task left out stays as it is. To reword a task or a row, send its ' +
        'id with the new words. The reason alone, no items, closes each task, step or row it names as it stands, once ' +
        'the person says yes, and never as passed; take work they dropped out of the project first. Null for a new plan',
      properties: { words: text, about: { type: ['string', 'array'], items: text } },
      required: ['words', 'about'],
    },
  },
  required: ['title'],
} as const

// The amend tool's input: each check it changes, and nothing else, as `amend` refuses more.
export const AMEND_SCHEMA = {
  type: 'object',
  properties: {
    changes: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          target: { type: 'string', description: 'the handle frame-loop gave for the check, or the whole words of its row' },
          now: { type: 'string', description: 'where a command checks the row now, that command, whole' },
          ends_review: { type: 'boolean', description: 'true where a review reads the row and is to end' },
          command: { type: 'string', description: 'the new command, on one line, ending within 30 seconds' },
          reason: { type: 'string', description: 'why the new command shows the same row, in one sentence' },
        },
        required: ['target', 'command', 'reason'],
      },
    },
  },
  required: ['changes'],
} as const
