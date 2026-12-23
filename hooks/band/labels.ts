// Every fixed word the band shows or says. Every other sentence is the Python side's, shown as given;
// these are the picker's words, the line's counts and its tool's own words, in one place so a script can
// gather them into the page of everything said.
export const LABELS = {
  name: 'frame-loop',
  // The picker's header: the state, then the rows counted and what is left for the person.
  pick: 'pick',
  checkOff: 'check off',
  checkNext: 'check on from next prompt', // switched on by the person, until a prompt takes it
  tasks: ['task', 'tasks'],
  commands: ['command', 'commands'],
  // A plan laid out again: what its header counts, each kind's tasks and commands joined by `and`; and in Checks, each
  // check the plan held before by its words, kept as it was or the check it replaces.
  revision: { new: 'New', revised: 'Revised', carried: 'Carried', and: 'and', kept: 'Kept', replaces: 'Replaces ' },
  // The last line while the pane does not hold the keys, which the person gives it with ctrl+x tab: how to give them,
  // and the keys they will be; what a line typed in the host's prompt is, and what enter there sends.
  toAnswer: 'ctrl+x tab to answer:',
  hintAll: 'What do you want to change?',
  sendsAll: 'enter sends it as your change to the whole proposal',
  // The line enter opens under a row, dim while empty.
  inputHint: 'enter to confirm · or write your change here',
  // The lines of a list out of view above and below its window, in a pane shorter than the whole.
  more: 'more',
  above: '↑',
  below: '↓',
  // The mismatch that brought a proposal back, and the table's heading.
  again: 'Asked again because: ',
  takenOn: 'Approved elsewhere: ', // the lead of a take-on: a plan approved in another tool, nothing asked before
  build: 'I\'d build',
  check: 'Check',
  // The status words at the right edge, and the marks of the path, the note and the cursor.
  review: 'Review',
  yes: 'Yes',
  no: 'No', // a row the person said no to, with n: OK then sends it back as their change
  note: '↳ ',
  cursor: '❯',
  down: ' → ',
  ok: 'OK, build it',
  okDecline: 'OK, send back the rows marked no',
  noTo: 'No to these rows:', // the change OK sends where rows are marked no, each row quoted on a line under it
  // A line the person sends at the host's prompt while the picker is open: their change, to the row they chose or to the
  // whole proposal, as the session is told it beside their line, which reaches it as they typed it.
  change: 'frame-loop · the person’s message is a change to proposal',
  row: 'row',
  nothingApproved: 'nothing approved',
  changeTold:
    'frame-loop · next: propose it again with the change · build nothing until approved · a message not about it → ' +
    'answer it; it opens again unchanged · asked to drop it → withdraw it',
  writing: 'writing…',
  okLeft: 'Left to answer before OK: {n}', // under OK pressed while rows are still to answer, until none is
  okWaits: 'OK waits while a command runs',
  // A proposal of pieces as the person reads it: what they asked for, each with its pieces under its details; the
  // questions and the extras under the row they belong to; and every check on one row.
  // Each row says what it is first, numbered so a question shows the task it belongs to.
  extra: 'Extra: ',
  staysOpen: 'Stays open: ',
  risk: 'A risk you take: ',
  riskRow: 'Risk: ', // under «You take on by approving», which says the rest
  keepIt: 'Keep it?',
  isOk: 'OK?',
  // What the session found, with no check, under the row resting on it and in Found; and what the person said that
  // became no task, asked whether to leave it out, and told so once they say yes.
  found: 'Found: ',
  cutLeft: '…', // before a path cut from the left, so the name of its file stays
  cutMore: '+', // before how many more files a column holds than it shows
  yourWords: 'Your words: ',
  noTask: 'Nothing here is planned for it. Leave it for later?',
  leftOut: 'Left out: ',
  leftOutRows: '{n} rows you approved.', // several, asked in one question
  // a plan past the two a frame holds open: one question, the open plans under d
  thirdPlan: 'Two plans are open already. Add this as a third?',
  onePlanMore: '{n} plans are open already. Add this one too?',
  gitFilters: 'Nothing is checked unless Git filters run here, as you. Let them run?', // a no is an answer: it builds
  // a plan laid out again to split a step held as too large to review: its smaller steps take that step's place
  splitStep: 'Split «{words}» into smaller steps, as it is too large to review?',
  // how the question ends that accepts a step without a review (`words.ACCEPT_ASK`), so a yes is told as not reviewed
  noReview: 'without a review?',
  // The request a plan answers: a paste kept as one line with its size, and the earlier lines the bound left out.
  pastedLines: 'lines pasted',
  earlierLeftOut: ['earlier line left out', 'earlier lines left out'],
  partLead: '  · ',
  detailContract: 'contract: ',
  contractTo: ' to ',
  // What the session is told of the questions the person said yes to, beside what they approved.
  answeredYes: 'I said yes to:',
  // A check's command, as a row's details name it.
  detailCommand: 'command: ',
  // The last line while the pane holds the keys: each key that applies now, and its meaning; and the full list.
  keys: {
    y: 'yes',
    n: 'no',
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
    listClose: 'close it',
    esc: 'esc',
    close: 'close',
    back: 'back, nothing sent',
    groups: '1–{n}', // the digits of the tabs shown
    groupsMeans: 'groups',
  },
  // The picker's groups, in their order, by the digit that shows each: what the person must answer and take on by
  // approving, the work, what the session found, and the checks.
  groups: { decide: 'Decide', work: 'Work', found: 'Found', checks: 'Checks' },
  decideAsks: 'To answer',
  decideTakes: 'You take on by approving',
  help: [
    '↑ ↓, tab, shift+tab  move between the rows of the group shown, and OK, build it in Decide, round again at either end',
    'pgup pgdn  move a page up or down the list',
    'a digit  show the tab of that number, as the bar counts the tabs that hold anything',
    'y  yes: answers the row under the cursor and goes to the next under review',
    'n  no: marks the row under the cursor no; OK then sends the rows marked no back as your change, and builds nothing',
    'enter  open a line under the row; enter in the empty line confirms a row under review, words send your ' +
      'change, and on OK it builds it',
    'o  build it, once nothing is left to review',
    'd  the details of the row: its pieces, their parts and their checks',
    'h  this list; h again closes it',
    'esc  close this list, or the picker for now, nothing approved; /frame-loop reopens the picker as you left it',
  ],
  // The picker closed by esc, waiting undrawn where the terminal is too narrow for a pane nobody asked for, or open
  // without the keyboard; closed while the session answers their change; and the one line that tells what was approved.
  waiting: 'a plan waits',
  opens: '/frame-loop opens it',
  answers: 'ctrl+x tab answers it',
  takesBack: '/frame-loop answers it',
  emptyFirst: 'the prompt holds words: empty it, then /frame-loop answers it',
  changeSent: 'your change went to Claude',
  opensAgain: 'the plan comes back after its answer',
  approved: 'approved',
  in: 'in',
  // The propose call's one quiet line in the transcript.
  proposed: 'proposed',
  inPicker: 'in the picker',
  layingOut: 'laying out',
  proposing: 'proposing',
  sentBack: 'not kept',
  counts: { open: 'open', fulfilled: 'passed', rest: 'closed by you', unreviewed: 'not reviewed', settled: 'settled' },
  // The band at rest: the tree's tension with its total, "1 of 6 passed", then what needs the person's eye, each
  // counted, as one and as many, then what the checks of this session spent.
  of: 'of',
  offWaits: 'check off', // said once, never counted, where work waits on the switch
  flags: {
    opened: ['open again', 'open again'],
    outside: ['file outside the plan', 'files outside the plan'],
    unplanned: ['file changed outside a task', 'files changed outside a task'], // every task settled as it changed
    unlinked: ['file’s changes weren’t linked to a task', 'files’ changes weren’t linked to a task'], // a task open
    failing: ['command or rule failed', 'commands or rules failed'],
    leftout: ['frame file left out', 'frame files left out'],
    unlike: ['file not as approved', 'files not as approved'],
  },
  // While a run goes on: a frame of the spinner each second, how long it has run, and what it spends.
  spinner: ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'],
  ended: 'ended · no answer',
  usage: '/frame-loop · /frame-loop on · /frame-loop off',
  // /frame-loop with nothing else to say and no proposal held: what is so, then the check where off.
  noPlan: 'no plan',
  personOnly: 'frame-loop: switch · refused · the person’s alone, by /frame-loop on or /frame-loop off',
  cannotRun: 'could not run',
  exitCode: 'exit code',
  command: 'The frame here and its tension; on or off switches the check',
  // What the session is told of the picker, which it alone reads.
  opened: 'frame-loop · picker: open in a pane of its own',
  pickerActs:
    'frame-loop · next: one sentence pointing to the picker · nothing retold · end the turn · the answer is the ' +
    'person’s next message',
  waitsBehind: 'frame-loop · picker: waits behind proposal',
  waits: 'opens when those before it close',
  replaced: 'frame-loop · replaces proposal',
  replacedTail: ' · about the same plan · dropped, nothing of it written',
  asked: 'frame-loop · the picker as it stands: told at each prompt',
  pickerNow: 'frame-loop · picker:',
  pickerHolds: 'proposal',
  pickerOpen: 'open',
  pickerAside: 'closed for now by the person',
  pickerChanged: 'closed until this turn ends',
  pickerWaiting: 'waiting:',
  unapprovedTold:
    'frame-loop · nothing of it approved → build nothing toward it; a message answering it → propose it again with ' +
    'that change; one that drops it → withdraw it',
  proposal: 'frame-loop · proposal',
  closedUnwritten: 'closed · nothing written',
  unplaced: 'not shown here',
  // The withdraw tool: the session's way to close a proposal at the person's word, and only there.
  withdrawTool:
    'Withdraw the proposal open in frame-loop’s picker, at the person’s word: only while their change to it, sent ' +
    'from the picker or typed at the prompt, stands unanswered, or in the turn of a message they sent with the ' +
    'picker closed, and only where they asked to drop it altogether. ' +
    'Nothing of it is approved or written. Otherwise propose it again with their change.',
  withdrawId: 'the id of the proposal to withdraw, as the picker holds it',
  // The amend tool: one check of an approved plan, seen by the review, checked by a command instead, through the picker.
  amendTool:
    'Check one row of an approved plan by a command instead of the review: `target`, the handle frame-loop gave ' +
    'for that check, `reason`, why the command shows the same row, and `check`, { how: "command", command }. ' +
    'frame-loop rebuilds the plan around that one change and opens it in the picker; only the person approves it. ' +
    'Once approved, the row’s piece opens again and needs its done again.',
  // An amend in the picker: one row, the row checked by a command in place of the review, asked yes like a risk.
  amendRow: 'Checked by a command now: ',
  withdrawn: 'withdrawn · nothing written',
  withdrawRefused: 'refused · no change of the person’s stands to proposal',
  withdrawKept: 'kept',
  // Beside the prompt that lays a ledger out, where the band laid it under the request its plan was approved under.
  laidUnderApproved:
    'This ledger has a reason, so it is laid out under the request its plan was approved under; a new plan carries ' +
    'no reason.',
  cannotLook: 'frame-loop: look · approvals and switch not put back',
  tool:
    'Put the person’s request in frame-loop’s picker, laid out as a ledger, in one call. A call with only `title` ' +
    'keeps nothing and answers with the prompt that lays the request out, which also comes beside any fault. Send ' +
    '`items`, each { id, words, rests, check }, with its `kind` and any label its kind does not give, and `order`, the order of ' +
    'work, each step { words, carries }, its words what its work makes so, one claim and never an activity, in ' +
    'words of its own that no item and no other step has, carrying the ids of its items. frame-loop ' +
    'builds the proposal from the ledger, each step a piece, worked, checked and reviewed once as it is done, and each ' +
    'item it carries a row of that piece or its command. A review reads up to 256 KB of a step’s code change, so lay ' +
    'larger work out as several steps. One claim a row. An item saying several things becomes ' +
    'several items, as a row with a semicolon, a colon before a clause, or a list joined by commas and "and" ' +
    'may. Each takes one of two roads. What a person using or running the software could see for ' +
    'themselves is checked "seen", by the review of the change. What only a run can show is checked by a ' +
    '"command" failing while it is not so, as how the software is made, what it is built from, a number inside it, a published test vector. What ' +
    'only the person can settle, such as the meaning you took of a word of theirs, is checked by the "person", its ' +
    'words one line asking them. A rule that paths stay unchanged is "untouched", with its `paths`, and no step ' +
    'carries it. What cannot be checked in one go has `opening` true, and stays open until it is opened. What ' +
    'nothing here can show, as how it runs on another operating system, has the role "unknown", and the person ' +
    'takes it as a risk as they approve, and it keeps nothing open. A step carries each that needs opening and each ' +
    'unknown. A commitment the person declared that no step carries stands above the pieces, and passes once ' +
    'every piece resting on it has. What you found, with no check, is shown under each row resting on it and ' +
    'never read. `rests` is ' +
    '{ kind: "lines", path, from, to } for lines of a file of the project, { kind: "item", id } for another item, ' +
    '{ kind: "external", words } for anything else; none for nothing. A proposed item says how it is checked or needs ' +
    'opening, and each item to work is carried by one step, no earlier than the steps of the items it rests on. ' +
    '`status` is what you say of it now; frame-loop works out its own. `reason` null, or { words, about } where a ' +
    'mismatch brought it back. `about` is one task\'s or extra\'s words or a list; to close them as they stand, send the ' +
    'reason alone, no items. A short ledger is `{"title":"Notes","items":[{"id":"T1","words":"Notes stay in order.",' +
    '"check":{"how":"seen"}},{"id":"W1","words":"Tests pass.","kind":"work",' +
    '"rests":[{"kind":"item","id":"T1"}],"check":{"how":"command","words":"Run them.","command":"test -f pass"}}]}`: ' +
    'an item is a task where it names no `kind`, and frame-loop fills in the labels of its kind, work or found, an ' +
    'opening of false, and with no `order` one step in the title\'s words. frame-loop checks ' +
    'its form and faults come back as ' +
    'this tool’s error naming field, rule and what it got, to mend and send again. With no faults, the picker ' +
    'opens at once in a pane of its own, with nothing more checked before the person approves; run nothing. ' +
    'Say one sentence that points the person there, and never retell the proposal. Frame files are written by ' +
    'frame-loop at the person’s approval, never by you; the approval stays on their machine, never in a frame file.',
} as const

// The tool's input, as the session reads it: the ledger it answers the prompt with, less the person's request and the
// prompt's digest, which the band adds. Only `title` is required, as a title alone asks for the prompt and a ledger
// sent in one call carries the rest; `propose` keeps no ledger with a field missing. null stands for none.
const text = { type: 'string' }
export const SCHEMA = {
  type: 'object',
  properties: {
    title: text,
    items: {
      type: 'array',
      description: 'the items of the ledger, one claim each: what you propose and what you found',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', description: 'its id, such as UP1: a letter, then letters, digits, dots, dashes or underscores' },
          // the rules a row's words meet, told in the schema itself so a first send can meet them (`ledger._readable`)
          words: { type: 'string', description: 'what the person reads in the picker, one plain sentence of at most 80 ' +
            'characters that begins with what they get or see, never a path, a flag or an id, with none of the words ' +
            'layer, role, provenance, ledger, item, piece, part, claim or account; words standing whole in their ' +
            'request may run longer' },
          kind: { enum: ['task', 'work', 'found'] },
          layer: { enum: ['user_posture', 'product_posture', 'sponsor_posture', 'architecture', 'implementation', 'evidence', 'uncertainty', 'consequence'] },
          role: { enum: ['commitment', 'interpretation', 'implementation', 'evidence', 'unknown', 'consequence'] },
          provenance: { enum: ['declared', 'source_supported', 'proposed', 'unverified'] },
          status: { enum: ['established', 'observed', 'proposed', 'disputed', 'unknown', 'missing'] },
          rests: {
            type: 'array',
            description: 'what it rests on: lines of a file of the project, another item, or something outside it; ' +
              'empty for nothing. Work rests on the declared task it serves, and a declared task on nothing proposed',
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
          check: { type: ['object', 'null'], description: 'how it is checked, or null for what you found, as seen by the ' +
              'review of the change, a command failing while it is not so, the person asked in one line, paths that stay untouched, or a ' +
              'contract, a command failing while the work of one step and the steps using it do not fit',
            properties: {
              how: { enum: ['seen', 'command', 'person', 'untouched', 'contract'] },
              words: { type: 'string', description: 'none needed for seen, as the review is asked the item\'s own; ' +
                'for a person, one question to them of at most 80 characters, ending on its one question mark' },
              command: { type: 'string', description: 'run from the top of the project, failing while it is not so, and ' +
                'measured to end within 5 seconds, all of a plan together within 10. Slow suites, builds and live ' +
                'sessions run apart, after approval' },
              paths: { type: 'array', items: text },
              provider: { type: 'string', description: 'for a contract: the words of the step whose work the others use' },
              dependents: { type: 'array', items: text, description: 'for a contract: the words of the steps that use it' },
            },
            required: ['how'],
          },
          opening: { type: 'boolean', description: 'true where it cannot be checked in one go and needs opening; a step still carries it' },
        },
        required: ['id', 'words'],
      },
    },
    order: {
      type: 'array',
      description: 'the order of work, each step what its work makes so, as one claim and never an activity, ' +
        'in words of its own that no item and no other step has, and the ids of the items it carries: every item ' +
        'to work, each once',
      items: {
        type: 'object',
        properties: { words: { type: 'string', description: 'held to the same rules as the words of an item' }, carries: { type: 'array', items: text } },
        required: ['words', 'carries'],
      },
    },
    reason: {
      type: ['object', 'null'],
      description: '{ words, about }: the mismatch that brought it back, and the words of the task it is about, or a list of tasks or extras to close as they stand; else null',
      properties: { words: text, about: { type: ['string', 'array'], items: text } },
      required: ['words', 'about'],
    },
  },
  required: ['title'],
} as const

// The amend tool's input: the check by its handle, why, and the command, and nothing else, as `amend` refuses more.
export const AMEND_SCHEMA = {
  type: 'object',
  properties: {
    target: text,
    reason: text,
    check: { type: 'object', properties: { how: { enum: ['command'] }, command: text }, required: ['how', 'command'] },
  },
  required: ['target', 'reason', 'check'],
} as const
