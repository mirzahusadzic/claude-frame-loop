// Every fixed word the band shows or says. Every other sentence is the Python side's, shown as given;
// these are the picker's words, the line's counts and its tool's own words, in one place so a script can
// gather them into the page of everything said.
export const LABELS = {
  name: 'frame-loop',
  // The picker's header: the state, then the rows counted and what is left for the person.
  pick: 'pick',
  checkOff: 'check off',
  // Above OK, with the check on: what approving the plan will read, and about how many reader calls.
  reads: { about: 'About', calls: 'reader calls' },
  tasks: ['task', 'tasks'],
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
  build: 'I\'d build',
  check: 'Check',
  // The status words at the right edge, and the marks of the path, the note and the cursor.
  review: 'Review',
  yes: 'Yes',
  note: '↳ ',
  cursor: '❯',
  down: ' → ',
  ok: 'OK, build it',
  // A line the person sends at the host's prompt while the picker is open: their change, to the row they chose or to the
  // whole proposal, as the session is told it beside their line, which reaches it as they typed it.
  changeRow: 'frame-loop: the person’s message is a change to this row of proposal',
  changeWhole: 'frame-loop: the person’s message is a change to the whole of proposal',
  changeTold:
    'Nothing of it is approved: propose it again with this change, through the propose tool, and build nothing ' +
    'until the person approves it in the picker. If the message is not about the proposal at all, answer it, and ' +
    'the same proposal opens again unchanged. If the person asks to drop the proposal altogether, withdraw it ' +
    'through the withdraw tool.',
  writing: 'writing…',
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
  noTask: 'No task is made of them. Leave them out?',
  leftOut: 'Left out: ',
  // The request a plan answers: a paste kept as one line with its size, and the earlier lines the bound left out.
  pastedLines: 'lines pasted',
  earlierLeftOut: ['earlier line left out', 'earlier lines left out'],
  partLead: '  · ',
  detailContract: 'contract: ',
  contractTo: ' to ',
  // What the session is told of the questions the person said yes to, beside what they approved.
  answeredYes: 'I said yes to:',
  // A check's command, as a row's details name it; and the words the check reads a part in, where they differ.
  detailCommand: 'command: ',
  detailChecked: 'checked as: ',
  // The last line while the pane holds the keys: each key that applies now, and its meaning; and the full list.
  keys: {
    y: 'yes',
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
    groups: '1–4',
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
    '1 2 3 4  show Decide, Work, Found or Checks: what you answer and take on, the work, what was found, the checks',
    'y  yes: answers the row under the cursor and goes to the next under review',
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
  sentBack: 'sent back, nothing kept',
  counts: { open: 'open', fulfilled: 'passed', rest: 'closed by you', settled: 'settled' },
  // The band at rest: the tree's tension with its total, "1 of 6 passed", then what needs the person's eye, each
  // counted, as one and as many, then what the checks of this session spent.
  of: 'of',
  offWaits: 'check off', // said once, never counted, where work waits on the switch
  flags: {
    opened: ['open again', 'open again'],
    outside: ['file nobody asked for', 'files nobody asked for'],
    unplanned: ['file outside the plan', 'files outside the plan'],
    failing: ['check that failed', 'checks that failed'],
    leftout: ['file left out', 'files left out'],
    unlike: ['file not as you ticked it', 'files not as you ticked it'],
  },
  // While a run goes on: a frame of the spinner each second, how long it has run, and what it spends.
  spinner: ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'],
  ended: 'ended without a word',
  usage: '/frame-loop · /frame-loop on · /frame-loop off',
  // /frame-loop with nothing else to say and no proposal held: what is so and what to do, then the check where off.
  noPlan: 'no plan yet: ask for work, and its plan opens here',
  personOnly: 'frame-loop: switch: only the person switches frame-loop, typing /frame-loop on or /frame-loop off',
  cannotRun: 'could not run',
  exitCode: 'exit code',
  command: 'The frame here and its tension; on or off switches the check',
  // What the session is told of the picker, which it alone reads.
  opened:
    'The picker is open in a pane of its own with this proposal. Say one sentence that points the person ' +
    'to the picker, and do not retell the proposal; then end your turn: the answer arrives as the person’s next ' +
    'message.',
  waitsBehind: 'Another picker is open: this proposal waits behind proposal',
  waits: 'It opens by itself when those before it close. Say so in one sentence, then end your turn.',
  replaced: 'It takes the place of proposal',
  replacedTail: ', kept for the same place and kind, which is dropped from the picker with nothing of it written.',
  asked:
    'Each prompt tells you the picker as the person sees it: say what is open or waiting from that alone, never ' +
    'from memory.',
  pickerNow: 'frame-loop, the picker as the person sees it now:',
  pickerHolds: 'the picker holds proposal',
  pickerAside: 'closed for now by the person, who reopens it with /frame-loop',
  pickerChanged: 'closed while you answer the person’s change to it, and open again once your turn ends',
  pickerWaiting: 'waiting behind it:',
  unapprovedTold:
    'Nothing of it is approved: build nothing toward it until the person approves it in the picker. A message of ' +
    'the person’s that answers the proposal means: propose it again with that change, through the propose tool.',
  proposal: 'frame-loop: the picker of proposal',
  closedUnwritten: 'closed with nothing written, so nothing of it is approved.',
  unplaced: 'could not be shown here',
  // The withdraw tool: the session's way to close a proposal at the person's word, and only there.
  withdrawTool:
    'Withdraw the proposal open in frame-loop’s picker, at the person’s word: only while their change to it, sent ' +
    'from the picker or typed at the prompt, stands unanswered, and only where they asked to drop it altogether. ' +
    'Nothing of it is approved or written. Otherwise propose it again with their change.',
  withdrawId: 'the id of the proposal to withdraw, as the picker holds it',
  withdrawn: 'is withdrawn at the person’s word, with nothing of it approved or written.',
  withdrawRefused: 'refused: only at the person’s word, and no change of theirs stands to proposal',
  withdrawKept: 'the picker keeps it',
  // A proposal sent while a turn's end's check runs behind the prompt: nothing new is taken until it ends.
  checkRuns: 'refused while the check of the last turn runs; propose again once it ends',
  cannotLook: 'frame-loop: look: could not hold the ticks and switch to the person’s word this time:',
  tool:
    'Put the person’s request to them in frame-loop’s picker, laid out as a ledger. Call it first with only `title`: ' +
    'it keeps nothing and answers with the prompt that lays the request out. Answer that prompt in the next call: ' +
    '`items`, each { id, words, layer, role, provenance, status, rests, check, opening }, and `order`, the order of ' +
    'work, each step { words, carries }: its words what its work makes so, one claim and never an activity, in ' +
    'words of its own that no item and no other step has, and it carries the ids of its items. frame-loop ' +
    'builds the proposal from the ledger: each step a piece, worked, checked and judged once as it is done, and each ' +
    'item it carries a row of that piece or its command. One claim a row: an item saying several things becomes ' +
    'several items, and a row with a semicolon, a colon before a clause, or a list joined by commas and "and" ' +
    'comes back. Each takes one of two roads. What a person using or running the software could see for ' +
    'themselves is checked "seen", in the work. What only a run can show is checked by a "command" failing while it ' +
    'is not so: how the software is made, what it is built from, a number inside it, a published test vector. What ' +
    'only the person can settle, such as the meaning you took of a word of theirs, is checked by the "person", its ' +
    'words one line asking them. A rule that paths stay unchanged is "untouched", with its `paths`, and no step ' +
    'carries it. What cannot be checked in one go has `opening` true, and stays open until it is opened. What ' +
    'nothing here can show, such as how it runs on another operating system, has the role "unknown": the person ' +
    'takes it as a risk as they approve, and it keeps nothing open. A step carries each that needs opening and each ' +
    'unknown. A commitment the person declared that no step carries stands above ' +
    'the pieces, and is read in its own words once the pieces resting on it pass. What you found, with no check, is shown under each row resting on it and never read. `rests`: ' +
    '{ kind: "lines", path, from, to } for lines of a file of the project, { kind: "item", id } for another item, ' +
    '{ kind: "external", words } for anything else; none for nothing. A proposed item says how it is checked or needs ' +
    'opening, and each item to work is carried by one step, no earlier than the steps of the items it rests on. ' +
    '`status` is what you say of it now; frame-loop works out its own. `reason` null, or { words, about } where a ' +
    'mismatch brought it back. `about` is one task\'s or extra\'s words or a list; to close them as they stand, send the ' +
    'reason alone, no items. A ledger in full: {"title":"Notes","items":[{"id":"UP1","words":"Notes stay in ' +
    'order.","layer":"user_posture","role":"commitment","provenance":"declared","status":"established","rests":[],' +
    '"check":null,"opening":false},{"id":"IM1","words":"The list sorts notes.","layer":"implementation","role":' +
    '"implementation","provenance":"proposed","status":"proposed","rests":[{"kind":"item","id":"UP1"}],"check":{' +
    '"how":"seen","words":"The list shows notes in order."},"opening":false},{"id":"IM2","words":"Tests pass.",' +
    '"layer":"evidence","role":"evidence","provenance":"proposed","status":"proposed","rests":[{"kind":"item",' +
    '"id":"IM1"}],"check":{"how":"command","words":"Run them.","command":"test -f pass"},"opening":false}],' +
    '"order":[{"words":"The list keeps its order.","carries":["IM1","IM2"]}],"reason":null}. frame-loop checks ' +
    'its form: faults come back as ' +
    'this tool’s error naming field, rule and what it got, to mend and send again. A row looking like several claims comes back ' +
    'once the same way: split it, or send the same ledger again to keep it as written. With no faults, the picker ' +
    'opens at once in a pane of its own, with nothing more checked before the person approves; run nothing. ' +
    'Say one sentence that points the person there, and never retell the proposal. Frame files are written by ' +
    'frame-loop at the person’s approval, never by you; the approval stays on their machine, never in a frame file.',
} as const

// The tool's input, as the session reads it: the ledger it answers the prompt with, less the person's request and the
// prompt's digest, which the band adds. Only `title` is asked for, since the first call of a request carries it alone;
// `propose` keeps no ledger with a field missing. null stands for none.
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
          words: text,
          layer: { enum: ['user_posture', 'product_posture', 'sponsor_posture', 'architecture', 'implementation', 'evidence', 'uncertainty', 'consequence'] },
          role: { enum: ['commitment', 'interpretation', 'implementation', 'evidence', 'unknown', 'consequence'] },
          provenance: { enum: ['declared', 'source_supported', 'proposed', 'unverified'] },
          status: { enum: ['established', 'observed', 'proposed', 'disputed', 'unknown', 'missing'] },
          rests: {
            type: 'array',
            description: 'what it rests on: lines of a file of the project, another item, or something outside it; empty for nothing',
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
          check: { type: ['object', 'null'], description: 'how it is checked, or null for what you found: seen in the ' +
              'work, a command failing while it is not so, the person asked in one line, paths that stay untouched, or a ' +
              'contract: a command failing while the work of one step and the steps using it do not fit',
            properties: {
              how: { enum: ['seen', 'command', 'person', 'untouched', 'contract'] },
              words: text,
              command: text,
              paths: { type: 'array', items: text },
              provider: { type: 'string', description: 'for a contract: the words of the step whose work the others use' },
              dependents: { type: 'array', items: text, description: 'for a contract: the words of the steps that use it' },
            },
            required: ['how', 'words'],
          },
          opening: { type: 'boolean', description: 'true where it cannot be checked in one go and needs opening; a step still carries it' },
        },
        required: ['id', 'words', 'layer', 'role', 'provenance', 'status', 'rests', 'check', 'opening'],
      },
    },
    order: {
      type: 'array',
      description: 'the order of work: each step what its work makes so, as one claim and never an activity, ' +
        'in words of its own that no item and no other step has, and the ids of the items it carries: every item ' +
        'to work, each once',
      items: {
        type: 'object',
        properties: { words: text, carries: { type: 'array', items: text } },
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
