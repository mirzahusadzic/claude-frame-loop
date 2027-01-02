# Checking: what happens at a turn's end

Every time the agent ends a turn, frame-loop looks at the work as it now stands and holds it against what you approved.
All of it has 540 seconds, to fit the 600 Claude Code gives a hook.

---

### In order

A turn's end takes the same steps every time, and the chart draws them as one loop. The dashed paths are taken only
some of the time.

```mermaid
---
title: A turn's end
config:
    layout: elk
    look: neo
    flowchart:
        wrappingWidth: 220
        padding: 20
    themeCSS: >-
        .nodeLabel { text-align: left; }
        .edgeLabel { font-size: 12px; }
---
flowchart TD
    rows["<b>Your rows</b><br/>approved whole in the picker, ticked on your machine"]
    work["<b>The agent works</b><br/>saying which piece its work is for, and when each is done"]
    snap["<b>The snapshot</b><br/>the work as it stands, in a store of frame-loop's own"]
    cmds["<b>Commands</b><br/>for each piece done, and each contract joining one"]
    read["<b>The review</b><br/>one call for each piece done, a yes or no for each row"]
    tasks["<b>Your tasks</b><br/>as their plan ends, one call asks for each in the words you approved, and one for additions"]
    rules["<b>Path rules</b><br/>against the files as you left them, once the review is done"]
    back["<b>Back to the agent</b><br/>what did not hold, twice at most for a message of yours"]
    block["<b>Your block</b><br/>the outcome, and in the picker a question about each step, task or addition the agent cannot clear"]

    rows --> work --> snap --> cmds
    cmds -. with the check on .-> read
    read -.-> tasks
    cmds --> rules
    tasks --> rules
    rules --> block
    cmds -. what did not hold .-> back
    read -. what the reviewer said no to .-> back
    tasks -. a task with a no, or an addition .-> back
    rules -. a rule this turn broke .-> back
    back --> work

    classDef yours fill:#e5a50a33,stroke:#e5a50a
    classDef agent fill:#3584e433,stroke:#3584e4
    classDef code fill:#2ec27e33,stroke:#2ec27e
    classDef model fill:#9141ac33,stroke:#9141ac
    class rows,block yours
    class work,back agent
    class snap,cmds,rules code
    class read,tasks model
```

<p align="center"><em>A turn's end, from your rows to your block. The review runs only with the check on, and what a command, the review or a path rule does not bear out goes back to the agent.</em></p>

1. **The work is snapshot.** frame-loop records the working tree in a store of its own (see [trust](trust.md#n33)), all
   but `.frame`, which is the plan and not the work. Files git tracks are in it, untracked ones it does not ignore, and
   those only a local ignore rule hides.
2. **The change is found.** It is the difference from the snapshot of the last turn's end, of any session, so work that
   landed between turns counts too. Before any turn's end, it is the difference from this session's prompt.
3. **Commands run** for each piece declared done in this turn, and a contract as a piece it joins is done. Those of the
   pieces done before run once more as the last piece of their plan is done.
4. **Pieces are reviewed** where the check is on, once their commands held, each in one call for its rows and the lenses
   you ticked. A lens with a reviewer of its own gets a call apart, and one asked once per step comes last, where every
   row passed.
5. **The plan is asked about last.** As its last piece is done, one call asks about each task in the words you
   approved, which reads «done, check still to come» until then. A second asks what the work added beyond them, once
   nothing of that plan goes back to the agent.
6. **Path rules are held** against the files as you left them, so one broken in an earlier turn counts until its files
   are put back.
7. **What does not hold goes back to the agent**, and you read the outcome in one block.
8. **What the agent cannot clear is asked of you** in the picker, which opens by itself.

If the snapshot a change is read from is gone, the change is read against this turn's first snapshot, or without one
against the last commit. Before the first commit it is read against nothing. Your block says so once, as
«frame-loop: turn · read against the head commit · earlier work not found».

---

### Who does what

The reviewer, your commands and frame-loop's own code make a check, and only the reviewer is a model. It sees both what
changed and the rows the change is held to.

- **The reviewer.** One fresh call for each piece done and two as a plan ends, by Opus on your own sign-in or by a
  reviewer you name (see [setup](setup.md#who-reviews)). It sees nothing of the conversation, and nothing of yours is
  loaded in it (see [trust](trust.md#n37)).
- **A lens's own reviewer,** where you gave it one, makes one call more.
- **Your commands.** They run first, on your machine as you. Where one of a piece's commands fails, no model is asked
  about that piece.
- **frame-loop's own code.** It snapshots the work, finds each piece's own change, runs your commands, and sets each row
  by the reviewer's yes or no. Code builds every row you read, from what the agent laid out and from those answers.
- **A review's pass.** A row passes when the reviewer found that the changed lines do what it says.
  Nothing ran the software, and a reviewer can be wrong.
- **A command's pass.** A command passes when it ran here and ended well. So a row that
  must be true of the software as it runs takes a command (see [proposing](proposing.md#two-roads)).

---

### What runs

Only what you ticked runs at a turn's end: path rules against every change, and commands as their pieces are done.

- <a id="n14"></a>**Only what you ticked is run.** A command or a path rule counts only once you have ticked it, by
  approving the plan that holds it. One that arrives in a frame file any other way, by a pull or by the agent's own
  hand, is the project's and does not run (see [trust](trust.md#n30)).
- **Asked again before it runs.** Whether a command is yours is asked again right before it would run, since a frame
  file is text anyone can write.

#### Commands

A command shows what only a run can show.

- <a id="n15"></a>**A command holds only by running and exiting with 0.** Otherwise it "failed", or was "not run", and
  why follows its words: "exit 1", "timed out after 3 m", "not started" or "time spent". A command the shell could not
  find or execute, exit 127 or 126, is "not started", never failed work.
- **Where and how it runs.** Each command runs from the top of the project, with your environment and permissions, and
  with no sandbox around it. It is stopped with its group once the time left in the turn runs out.
- **It gives way to you.** Your OK, your next message or an answer you type stops the command that runs, and none starts
  after it. Each one stopped runs at the next turn's end, and until then its step's check is still to come.
- **Once more as the plan ends.** A later change may break what an earlier piece built. So as the last piece of a plan
  is done, the commands of its earlier pieces run again, and one that fails is told to you then and not before.
- **What becomes of its output.** It is dropped, but for the last lines of a command that failed, which the agent is
  given.
- **Safe to start over.** A command runs at each done of its piece, unless it held there already at the same content of
  its files. One cut short may run once more after the others, so each command you approve must be safe to start over
  from what a stopped run left behind.
- **What changes while it runs.** Nobody can tell what a command wrote from an edit made meanwhile, so the turn's end
  tells each such file once, as «1 file changed during commands · not read». It is no piece's work and opens none,
  and what another session's own edit changed is told by that session.
- **What may outlive it.** If it ended but left something it started still holding its output, frame-loop
  stops it with its group as best it can, and tells what is left running. Something that closes its output or leaves
  its group may keep running.
- **Until it holds.** A command that did not hold keeps its piece and the tasks above it open until it holds, and runs
  again at once where its files change. It is told to you where it first fails, then stands on the band, and the agent
  is told it at every turn's end.
- **A contract** joins a step whose work other steps use to those steps, with one command. It runs as any piece it
  joins is done, and where it fails, the pieces across it are open again until it holds.

#### Path rules

A path rule keeps files as you left them.

- <a id="n16"></a>**Path rules hold against every change.** A rule that paths stay untouched is held at every turn's
  end, whichever piece the work was for, with the check on or off. A change that touches one of its paths fails it and
  names the paths, and until it holds again the plan stays open.
- **Broken until its files are put back.** A rule holds again once each of those files is as you left it, whoever puts
  it back, and in that same turn. A later turn that leaves the paths alone mends nothing.
- **What you change yourself breaks nothing.** What changes between a turn's end and your next message, by a command you
  run with `!` too, is yours, and the rule holds the files so from then on. Nor does what a turn's own commands write
  break it.
- **Sent back as it breaks.** A file broken in this turn sends the agent back to put it as it was, and one broken
  before does not. Where the work needs that change, the agent is to leave it there and tell you why, and you decide.
- **How a path is written.** A rule's pattern is read from the top of the project, and one with any `..` step in it is
  refused. A leading `./` and repeated separators are read as the same path.

---

### What is read

When the check is on and a piece is declared done, one review reads the piece's own change beside its rows. Those rows
are its parts seen in the work or settled by you, and one call answers for all of them. Lines another piece or another
hand wrote in the same file stand around the change, never in it.

#### What its own change does not show

Work is often written under another piece than the one whose row it makes so. So a row is looked for once more before it
counts as failed.

- **Which rows.** Each one the piece's own review answered no, and every row of a piece that changed no code of its own
  or whose lines later pieces rewrote.
- **Where.** In the changes of all the pieces of its plan that are done, read together. One call asks for all such rows
  of a plan, at the same turn's end.
- **What it can do.** It passes a row where the answer is a yes that rests on a line of another piece. With any other
  answer the row stays as its own review left it, but where later pieces replaced the code it had passed on.
- **Which reason you read.** Where this second look says no too, the row gives what that look said, as it had the other
  pieces in view. Where it gave no clear no, the row keeps the reason of its own review.
- **Code that later pieces replaced.** A piece that had passed is checked once more in the same way as its plan ends, and
  there a no fails the row. Where a line of its own is left, the usual review reads it instead.
- **As long as that piece stays as it was.** Where the piece it rests on changes, the row reads «done, check still to
  come», and is looked for again once that piece is done.
- **A piece another one replaced.** Where a plan laid out again puts a new piece in the place of an old one, the old
  one's code that still stands is read too. So work already there need not be written again.
- **Not asked twice.** A row that is not there either is looked for again only once another piece of the plan is done. A
  look that gave no answer is made again at the next turn's end.
- **Past the limit of one review,** the changes are read as far as they fit, the piece's own first.

#### The review

What goes to the reviewer for a piece, and what never does.

- <a id="n17"></a>**Each piece is checked once, when it is done, and never twice at the same content of its files.** A
  command that already held there is not run again, and a review kept there stands, however often you open the project.
  A piece is reviewed only once every command of it has held.
- **A mended command runs by itself.** A command you change after its piece was done runs at the next turn's end, while
  the piece's work is as it was done, with no done declared again. A command that takes the place of a review runs so
  too, unless no review of the piece was kept; then the piece needs its done again.
- <a id="n18"></a>**The reviewer reads the change itself, with the rows beside it.** It is given the piece's words, its
  rows in the words you approved, and the code the piece changed, with the lines near each change. Comments in that code
  are sent too, and the reviewer is told that a comment never makes a row true.
- **Tests stay out.** A file whose path marks it as a test never reaches the reviewer. A piece whose own work is tests
  alone reads "not reviewed" unless another piece shows its rows, so give it a command.
- **Documents answer no row.** A file is a document by its ending or its name, as a `.md` page, a PDF or a README. In a
  change that mixes documents and code, your rows are answered from the code.
- **Where documents are read.** A document reaches the reviewer only where you let the lenses read them (see
  [below](#documents-for-the-lenses)).
- **Known by name alone.** A test or a document is told by its name, its ending or its folder, never by what it holds.
  One under another name is read as code.
- **Work on documents alone.** A piece whose own work is documents alone is not reviewed: once its commands hold it
  stands as «documents, not reviewed», never as passed. Its task reads the same and lets its plan finish,
  as a command that holds on documents is no proof that the task passed.
- **Files a program made.** A file your project marks `linguist-generated` in its `.gitattributes` never reaches the
  reviewer, as what makes it is read in its place. A review made late goes by the marks as the step left them.
- **What else stays out.** A file git hides, a file named as one that holds keys, any stretch that holds a known secret,
  and a row you closed (see [trust](trust.md#what-leaves-your-machine)).

Tests and documents say what someone meant the software to do. A review that read them could take the intended
behaviour of broken code for what the code does.

#### The answer

For each row the reviewer names the changed lines that bear on it, says in one sentence what they do, and answers yes or
no.

- <a id="n19"></a>**A row passes on the reviewer's yes, and fails on its no.** That yes or no alone decides. No rule of
  frame-loop's weighs the wording of the sentence, or overrules the answer.
- **On a no** that no other piece's change answers, the agent is given the row and the reviewer's sentence, and you
  read both in your block.
- **Asked once more.** A call that fails, or an answer without a yes or no for every row, is asked once more for the
  whole piece. After that the piece reads "not reviewed", with the reason.
- **Where your router's model gives no answer,** the Claude model your session works with reviews the piece in its
  place.
- **At once, or asked again first.** A refusal, a router that cannot be asked, an answer that takes over two minutes and
  one cut at its length limit go to Claude at once. A broken answer, or a provider that failed, is asked once more
  first.
- **Where your sign-in does not have the Claude model you chose,** your session's own reviews in its place too.

What a row or a task can read, and when:

| State | When |
| --- | --- |
| passed | the reviewer said yes, for a task as its plan ends, or its commands held where they alone check it |
| failed | the reviewer said no, no other piece shows it either, and its sentence follows the row; or a command failed |
| documents, not reviewed | its own work is documents alone, whether the check is on or off |
| not reviewed | no review could be made, and the reason follows the row; the picker asks you about it (see [what it asks](#what-the-picker-asks-by-itself)) |
| not read | the review is still to come: no time, cut short, or a file of the piece nobody can read (see [each case](#when-a-check-cannot-run-or-is-switched-off)) |
| not done | a row whose piece is not done yet |
| not read, «done, check still to come» | a step declared done, its turn or its check still going on, or a row that passed by another step that changed since |
| open | a task whose work is not done yet, or a row whose change is too large to review; or, as «done, check still to come», a task whose plan has a piece to do |
| open again | you, or a piece not done yet, changed its piece's own lines after its done, or a contract that joins it failed |
| skipped, the check off | a task whose work is done, and which no review read as the check is off; the head says the switch once |
| skipped, Scope off | a row, or its task, that no review was asked about, as you ticked other lenses alone |
| closed by you | you settled it in the picker |

#### Each task, in the words you approved

A piece can pass though the task above it asks for more than the rows of the piece say. So as the last piece of a plan is
done, each task whose pieces passed is asked about once more, by its own words.

- **What is asked.** Each task in the words you approved and nothing more. One call asks about all tasks of the plan,
  with a yes or no for each.
- **Beside which work.** The changes of all the plan's pieces together, as they stand now. What another plan or session
  wrote, or you by hand between two turns, stands around them as context and is credited to no task.
- **A yes has to point at a line.** It counts only where it names a line the plan's own pieces changed. Else the task
  reads "not reviewed", with «review failed (a yes that names no changed line)».
- **A task that only keeps something as it was** often has no changed line to point at, so it reads "not reviewed" and
  the picker asks you. Have it checked by a command alone: the task then passes as the command holds, and no review
  reads its words.
- **A no fails that task alone.** The agent is sent back for it with the reviewer's sentence, and after two tries the
  picker asks you.
- **Never asked twice.** The same words beside the same changes keep their answer. After a mend the changes are others,
  so one call asks about the plan's tasks again.
- **Where the changes cannot be shown,** the plan's tasks read "not reviewed" and the picker asks you. That is so where
  they are more than one review is sent, git cannot show them, or a file over 2 MB was changed outside the plan too.
- **Where no answer came,** the task stays open, and the next turn's end asks again.
- **What is not asked about.** A task checked by commands alone, one of documents alone, and one with a row or a piece
  you closed. Nor is any task with the check or Scope off, or of a plan that an earlier release had finished.
- **What stays out of the call.** Whatever a review of one piece is never sent, as files and lines with keys, files git
  hides, tests and documents. A task can pass all the same, and the report names each file held back.

#### What goes beyond what you approved

A task can be done and the software still do more than you asked for. So as a plan ends, a call of its own asks what
the plan's changes newly make the software do beyond what you approved. The plan passes only once nothing of that is
left unsettled.

- **When it is asked.** As soon as the agent is sent back for nothing else of that plan. So work that stays failed after
  the agent's two tries is looked at too, and it stays failed whatever is found.
- **While the agent still mends failed work,** your reports say nothing of additions. A message of yours in between can
  bring the call early, and it is then made once more after the mend.
- **What counts as approved.** Each task, piece and row of that plan you said yes to, among them an extra you kept, a
  row a command checks, and one you closed as it stood. An approval covers what it names, in the place it names.
- **What does not.** A risk you took says that you know of it, and what was found or left for later asks for nothing.
  Nor does a row that has left the plan count, one written by another hand, or a path rule, which allows nothing new.
- **Only this plan.** What you approved in another plan, or asked for in a message alone, is not known to this call. It
  can be kept as an addition.
- **Whose work.** Only a line that the plan's own pieces put in can show an addition. The reviewer is told to leave out
  what approved work needs, as a helper, and a change that leaves what the software does as it was.
- **Never asked twice.** The same changes under the same approval keep their answer. After a mend, or once you approved
  a change of the plan, it is asked again, and with the check or Scope off never.
- **What was found before** goes along with the next call wherever its lines still stand. It keeps its first words, and
  only an answer about that very addition clears it, never an edit beside it.

#### How an addition is settled

An addition keeps its plan open, though each of its tasks may read passed. The agent deals with it first, and the picker
asks you only about what it leaves.

- **Back to the agent at once.** Once all else of the plan is settled, the report that tells an addition also sends the
  agent back for it. Where its two tries went to failed work, you are asked without a try of the agent's.
- **Three ways for the agent.** It takes the code out, names the approved piece that cannot work without it, or proposes
  it as a row of the plan. The picker then asks you about that row by itself, like any choice only you can make.
- **Only your reviewer clears one.** Where the agent names a piece, the reviewer reads the addition once more beside that
  piece and the lines the agent points at. It gets no word of the agent's own, and is asked once about the same code.
- **What is left the picker asks you:** «Keep this addition as it stands, approved by you?» Each addition has a question
  of its own, and there is nothing to type.
- **Your yes approves that one addition,** for that plan alone. Another in the very same words is still asked about.
- **Your no sends the agent to take it out,** and it reads «not approved · to be taken out» until its line is gone. No
  later review undoes it, unless that review finds that a row you approved since asks for the same.
- **Where the call gave no answer,** the plan waits too, and the picker asks whether you do without it. Your yes approves
  nothing found before, and your no keeps the plan open until its work changes.
- **What holds no plan.** A possible addition, and work that no review can be shown, as changes too large for one. They
  are told, and the plan can finish.
- **Beside work that stays failed** an addition is told and waits. It goes back, or is asked about, once that work is
  settled, also where you closed it.
- **Where you closed what was open** before any such call, a plan with a step that passed waits for it all the same. One
  with none but those you closed is finished, and what the call then finds is told alone.

#### How an addition is told

What that call finds stands in your block beside your tasks.

```text
frame-loop · 1 of 1 task passed · 1 addition · 24 s · 3 model calls, 9.1k tokens
  ✓ passed    1  Notes can be searched.
  ◦ addition     «The search now saves each query in the browser.»
                 search.js:2
```

- **Beside your tasks, never against them.** The head counts the additions after the tasks, and each has a row with what
  is new and where. No task passes, fails or opens again by one, as it is the plan that waits.
- **An extra is something else.** Work you agreed to keep stands among your tasks as «Extra». An addition is what nobody
  put to you.
- **A possible addition.** Where the words of an approved row could not be sent, that row may allow what was found. It
  counts as «1 possible addition», and its row reads «not certain».
- **«none found»** stands only where a review looked. Where a part of the work was not reviewed it reads
  «none found in what was reviewed».
- **What was not reviewed** has a row of its own, with why, as a piece «checked by commands alone», a file held back or
  changes too large for one review. Tests and documents go to no such call in any plan, so your block leaves that out.
- **For how long it stands.** Until it is settled, and a possible one until your next plan is approved, also over a new
  session. `/frame-loop` lists what stands.
- **Once it is settled** the next report says so, as «approved» after your yes or «no longer an addition» where the
  reviewer cleared it. Neither is counted any more.
- **A file changed later** says so in its addition's row, as the lines may stand there no longer. With more than one plan
  in the project, each addition names its plan.
- **What the agent hears.** The same rows, in the report it is sent back with or with your next message. One that is not
  its to settle just then reads «not Claude’s to change».

#### Lenses

A lens is one thing a review looks for in a piece's change. Scope, whether the change does what your rows say, is one,
and alone until you tick others as you approve a plan (see [proposing](proposing.md#what-a-review-looks-for)). The
others look for a fault, and what one finds is its finding.

| Lens | Looks for |
| --- | --- |
| Scope | Whether the change does what your rows say, answered as told above. |
| Security | Someone who can now read, change or run what they should not, or a secret or personal data newly logged, stored or sent. |
| Concurrency | Two runs at once, as two requests or two programs, where one spoils or undoes what the other did. |
| Failures | Something a person keeps that is lost or spoiled, where a call fails, a run stops halfway or older data is read. |

- **One finding at most.** For each finished piece each other lens gives the fault that matters most, in one sentence
  with the lines it rests on. It is told to pass over a small waste, a matter of style, and what it could only guess of
  code it does not see.
- **A finding fails nothing.** No row or task moves by it. You read it in your block, and it goes back to the agent
  once.
- **What the agent hears.** Each lens you ticked is named to the agent as in your block, with what it found, that it
  found nothing, or why it read nothing. So where you ask it what the review said, it can tell you.
- **What the agent does with it.** It is told to mend a finding where it judges it right, and the mend small and within
  what you asked. Else it is to change nothing for it and tell you why, and you decide.
- **Once for each version.** A piece mended and declared done again is reviewed again, its new answer in the old one's
  place, but never by a reviewer asked once per step. With nothing changed, a done asks no lens again that has answered.
- **Nothing found** is said of this change alone, never as a word that the work is sound. It says nothing of a file
  held back from the review, which your block names in a line of its own (see [your block](#your-block)).
- **No answer from a lens.** It reads "not reviewed" with the reason, and is asked again at the piece's next done, but
  never where its reviewer is asked once per step. Your rows stand as they were answered.
- **Nothing to read.** Of a piece that changed tests alone, or documents you keep from the lenses, a lens says «no code
  to read», but only where it read nothing else in that turn. So it does with «no lines changed» of a piece whose work
  was written under another, as it reads that work there.
- **A piece checked by commands alone** is reviewed for the lenses you ticked beside Scope, once its commands held. It
  passes by those commands, with Scope or without.
- **Without Scope,** each row a review would answer reads "skipped", never passed. Commands still run and hold their
  pieces, and the plan can finish, but it is never told ready.

#### A reviewer asked once per step

A lens's own reviewer is asked at every version of a piece, or once per step, as you set it (see
[setup](setup.md#how-often-and-at-what-limits)). Asked once per step, it gets one look at the piece. Once what it found
is mended, your rows are reviewed again, and that lens is not.

- **After your rows pass.** It is asked once the piece's commands have held and each of its rows got a yes, in the same
  check. Until then its lens reads «not asked yet», with why, and with Scope off the commands alone decide.
- **Written down, then sent.** frame-loop writes the look down before it sends anything, with none of your code in it,
  and asks once. So a call that failed, ran out of time or was cut off is spent, and only what never left costs nothing.
- **What it found stays.** Its finding is kept with the look, by file, line and version, whatever the piece is mended to.
  After a mend its line says «saw an earlier version only», so nothing reads as if it had seen the mend.
- **One look for a lens, and for a reviewer.** A lens you give to another reviewer later gets no second look at that
  piece. Nor does a reviewer that was there come back for another lens, as that would show it the mend.
- **One more is yours alone to give.** `/frame-loop again` lists each look by a name, with what one more would read and
  may cost. `/frame-loop again <name>` gives it, and it goes out at the next turn's end, with no new done, where the
  piece still passes.
- **Where the record of looks was changed or is gone,** nobody is asked, as it no longer tells who was.
  `/frame-loop again record` begins a new one, with nobody asked yet.

#### Documents, for the lenses

The last tick in the picker's Lenses lets every lens you ticked beside Scope read what a piece changed in documents
too. A new plan starts with it as you set it under Documents in `/frame-loop settings`, off until then, and your rows
are never answered from a document.

- **A design finding.** What a lens finds in a document is told as a «design finding». It says something of what the
  document plans, and nothing of what the software does.
- **A call apart.** Where a piece changed a document, a lens that goes with your rows is asked in a call of its own, so
  no row is answered beside one. The picker counts that call.
- **A piece of documents alone** is then read by the lenses you ticked, and still stands as «documents, not reviewed»,
  as no row of it was. With the tick off it takes no call, and no look of a reviewer asked once per step.
- **Too large together.** Where a piece's code and its documents come to more than a review is sent, no lens reads them,
  and each says «… KB with its documents, limit 256 KB». Your rows are answered on the code all the same.
- **Not measured yet.** The questions of the lenses were tried on code alone, so how well they do on documents is not
  known. The picker says so beside the tick.

#### What counts as a pass

An answer counts for one row of one plan, over one state of the work.

- <a id="n20"></a>**A row passes only on an answer kept on your machine that still stands.** Every review is kept in
  your machine folder, and counts only where its bytes are those frame-loop's own hook wrote. One another program writes
  or changes passes nothing.
- **Only plans still in the frame are read.** A kept review counts only for a plan the frame still names, and each
  finished plan's own records stay on your machine with nothing deleted.
- **About this row and this work.** It counts only where it answered for this row, in this plan, over this piece's work
  as it now stands.
- **A pass from before an upgrade.** A row that passed under an earlier release's check stays passed while its piece's
  work stands as it was done. A row that had not passed is told with «no review kept», and is reviewed at its piece's
  next done.
- <a id="n21"></a>**A task passes once every piece under it has, and a review of its own words said yes.** It falls with
  any of them, as you approved those pieces as what the task needs. Where some of them were not reviewed, it reads "not
  reviewed", never passed.
- **Passed on its own work.** A task reads "passed" only where a row or command of its own passed. Where you closed each
  of its rows, or took them as risks, it reads "closed by you", whatever else its piece shows.
- **A task with a check of its own.** A task a piece also checks, by a command or as one of its rows, needs that check
  to pass too. Where that piece's change is all its plan changed, the answer to the row stands for the task.
- **A task of commands alone.** Where its pieces are checked by commands alone, it passes once those have held, and no
  review reads its words. No model is asked but for a lens you ticked.
- **After a split.** Where a piece too large to review was split, its task also waits until a review read that piece's
  code (see [what a split leaves to be read](proposing.md#what-a-split-leaves-to-be-read)).

---

### What you are told

What a turn's end found goes two ways: back to the agent while it still has the work in hand, and to you in one block.

#### Back to the agent

What goes back, and what the agent does with it.

- <a id="n22"></a>**What does not hold goes back to the agent.** A row or task the reviewer said no to, a piece opened again,
  too large to review or whose command failed, or a contract that broke holds the turn open. So does a path rule broken
  in that turn, and an extra you kept whose own command failed in it, with no task above it.
- **An addition goes back too,** something the work does that you approved nowhere, once the tasks of its plan are
  settled. It shares the two tries below.
- **What holding a turn open means.** The agent goes on by itself with what did not hold. Where you sent a message
  since that turn ended, it is told with that message instead.
- **Twice for a message of yours.** The agent is sent back at most twice for each message you send, whatever the causes,
  so it can never loop. The second time comes only where it changed the work, or where something else is wrong.
- **The same block.** The agent reads the same block you do, the reviewer's sentences in it, and is told with it how to
  settle each state there.
- **What a lens found** goes back the same way, once, though it fails nothing. Where the turn is not held open, the
  agent is told it with your next message.
- **A check owed from before.** A check that could not run at a turn's end is read at the next one, even a turn that
  changed nothing. Where it does not pass then, that turn still goes back to the agent.
- **What the agent does then.** It fixes the work and declares the piece done again, or brings the plan back to you
  (see [proposing](proposing.md#n9)).
- **Under tasks you closed** nothing goes back.

#### When nothing goes back

A turn is held open only for what it did itself, and what the agent can mend.

- **Only what the turn did.** A turn that changed no work, declared no piece done and read no check owed to it holds
  nothing open, whatever stays open from before.
- **What was not reviewed** goes back only where the agent can mend it, as a secret it wrote into the change, or a step
  that changed no line. For any other reason the picker asks you at once.
- **Work in the middle.** A piece the agent carries and has not declared done holds nothing open, since a piece may
  span turns and a turn may end to wait. Its task stands open in the block.
- **Two sessions at once.** What another session changed while this turn ran sends nothing back from here.
- **What you ran with `!`** sends nothing back either. Where it changed a step already done of a plan still open, that
  step is open again, and the agent is told so with your next message.
- **A piece another open session works on** goes back to that session alone, so no two mend it at once. Once that
  session ends, or where this turn's own change opened the piece again, it goes back from here.
- **When nothing goes back.** Nothing is sent back from a turn that changed no work, declared no piece and missed no
  check owed to it. Nor is it while a plan waits in the picker, or where a plan holds no step of work.

#### What the picker asks by itself

So that you never have to pass a failure on by hand, the picker opens by itself for a step, a task or an addition the
agent cannot clear. It asks one question each, with what keeps it from passing under it.

- **What it asks about.** A step or a task no review could answer for, and one that still does not hold once the agent
  was sent back twice or changed nothing. And each addition the agent left ([how it is
  settled](#how-an-addition-is-settled)).
- **«Accept this as it stands, without a review?»** is asked of a step or a task with no review. At your yes it reads
  "not reviewed" for good, never passed, and nothing waits for it any longer.
- **«Keep this row as it stands, closed by you?»** is asked of one the reviewer said no to, or a step whose command
  failed. Your yes closes it, and it counts as closed by you.
- **A no to a step or a task leaves it open.** It is not asked about again, nor sent back to the agent, until its work changes or it fails
  for another reason.
- **Your answers go to the agent at once,** in one message in your voice, as an OK does. It begins with «I answered in
  the picker» and names each step with what you said of it.
- **A step that changed since the question** does not take your answer. The agent reads «changed after the question ·
  answer not used · asked again while open», and a later turn's end asks you anew while the step stands so.
- **Words under a step** go to the agent as your message, and the question stays closed until the check after them.
- **A secret** is told by its file, its line and its kind, never by its text. One the step took out, or that stands in
  the lines around its change, is asked about at once, as the agent cannot take it out.
- **Closed by esc,** or in a window too narrow for the pane, it waits as «a question waits» above the prompt, and
  `/frame-loop` opens it. By itself it opens again only for a step you have not seen in it.
- **A plan comes first.** While a plan waits in the picker nothing new is asked, and one proposed meanwhile stands in
  front of the question.

#### Asked at the end

Some rows no review and no command can settle in one go, as that a file opens in a program nobody here has. The agent
marks such a row, and the plan shows it to you as «Asked at the end».

- **When it is asked.** Once all else of its plan passed or is settled, the picker opens by itself with that row. Until
  then your block shows it under its task as open, with «asked at the end».
- **Your yes closes the row,** and its task passes by its other work. With no other work under it the task reads "closed
  by you", never passed.
- **Your no leaves the row and its plan open.** It is asked about again only once the work of its step changes.
- **It hides nothing.** Whatever else of its step fails is told and goes back to the agent as ever, and the question
  waits until that is mended.
- **In a plan you approved before,** a row it showed as «Stays open» is asked in the same way.
- **With the check off** no such row is asked about.

#### Your block

<a id="n23"></a>**You read the outcome in one small block, one line a task.** A turn's end that read anything, held a
path rule or holds the turn open shows one. So does one where a piece was declared done or opened again:

```text
frame-loop · none of 3 tasks passed · 1 m 40 s · 2 model calls, 12.3k tokens
  · open         1  Notes are listed in the order they came. · done, check still to come
  ✗ failed       2  Notes can be exported.
    ✗ failed        The export writes one file per note.
                    «The changed lines write every note into one file.»
  · open         3  Notes can be searched.
    · not done      A search finds a note by its words.
  ◦ concurrency     «Two exports at once write over each other's file.»
                    notes.py:37, 41
  ◦ security        nothing found in this change
  ✓ held            checks 1 of 1
    review          The list keeps the order notes came in. · 1 model call, 6.1k tokens
                    Notes leave as files. · 1 model call, 6.2k tokens
    reviewer        Opus 5.6 at medium
Claude goes on with these.
```

- **Its head** counts your tasks passed, with the time, the model calls and the tokens where anything was read. Where
  none passed and none failed, it counts what is open, as «1 task open again».
- **Where you closed a task,** the head leads with those settled, passed, closed and of documents alone together, then
  gives each once, as «8 of 8 tasks settled · 4 passed · 4 closed by you».
- **A spend that bought nothing.** Where the check read and none of what it read passed, the head says
  «nothing it read passed» after the spend, so a costly check that settled nothing is plain to see.
- **Only what this turn's end touched.** It lists the tasks whose pieces it checked, reviewed or found opened again,
  while the head counts them all. Where it sends work back to Claude, it lists each task still to settle.
- **Then each task,** numbered as the picker numbered them, with its state: passed, failed, not reviewed, open, skipped
  with the check or Scope off, «documents, not reviewed», or closed by you. A task fails only where the reviewer said no
  to it or to a row under it, or a command failed.
- **Then the rows under it.** Each row of its work that did not hold stands under the task with its own state, and
  nothing stands under one you closed. The reviewer's sentence stands on a line of its own under its row, or under the
  task it said no to.
- **Then the lenses you ticked,** each under `◦`: a finding, with the file and its lines under it, or «nothing found in
  this change». A lens with a reviewer of its own names it last.
- **Then the checks,** commands, path rules and contracts alike: those that held in one count, and each that did not,
  whole.
- **What each review took.** Where two or more were made, a line for each stands after the checks under «review», with
  its own model calls and tokens. The one of your tasks names the first of them, as «… and 2 more», and the one after
  it reads «beyond what you approved».
- **Who reviewed** stands last under «reviewer», as «Opus 5.6 at medium», also where you chose nobody. Where another
  model answered in its place, the line says which and why, and that `/frame-loop settings` is where you pick.

#### What else your block tells

Lines that stand there only where they bear on what you do next.

- **What was held back** has a line there too, whichever lenses you ticked, as «held back .env.py, other.py». It names
  each file that was not sent, or not whole, as git hides it or it may hold a key or a secret.
- **A piece with a file held back** still passes on what was read, so those files are yours to look at. The agent is
  told their names too.
- **A reviewer asked once per step** says there why it was not asked, or that it saw an earlier version only. Its lens is
  never told as having read a version it did not see.
- **A task of documents alone** is listed as «documents, not reviewed», and the head counts it apart from those passed,
  as «1 of 2 tasks passed · 1 of documents alone». It reads passed only where other work passed for it, never for a risk
  you took or a row you closed beside it.
- **What else it found** stands under the tasks, without the tool's name, as «3 files’ changes weren’t linked to a
  task» for work changed while no piece was carried and a task stood open.
- **Until no such line is left.** Those files come back in each later block, and are counted on the band while a task is
  open. It ends once a piece's own work replaced every line changed while no piece was carried, or a plan is approved
  after them.
- **Where the turn is held open,** a last line says so, and is sent to the agent as frame-loop's own message. The agent
  reads this same block with it, or with your message where you sent one since.
- **With nothing checked,** a turn's end shows no block, unless it finds something new, which then stands under the head
  alone.
- **Long lines wrap.** The words of every line start in one column, and a long line goes on under its own words at any
  width. Only a reviewer's sentence is cut, and only past 500 characters.

#### When a check cannot run, or is switched off

Where a piece gets no answer, what happened decides what it reads and when it is reviewed again:

| What happened | The piece reads | Reviewed again |
| --- | --- | --- |
| Every call failed, or none gave a yes or no for every row | not reviewed | at its next done |
| The `claude` command is not installed, or the review itself broke | not reviewed | at its next done |
| Its change holds no code, and no other piece shows its rows | not reviewed | at its next done |
| Nothing of its change may be sent, or git cannot show it | not reviewed | at its next done |
| It changed no line of its own, as where its work lies outside the repository, and no other piece shows its rows | not reviewed, «no lines changed» | at its next done |
| Later pieces rewrote every line it changed, and it had not passed (see [lines taken over](working.md#lines-taken-over)) | not reviewed, unless another piece of the plan shows its rows | once its lines are made again and it is declared done |
| The turn ran out of time, another turn's end held the check, or the session closed on it | not read | at the next turn's end |
| A file of its own cannot be read | not read | at its next done once it can be |
| It was done with the check off | nothing beside its task, which reads skipped | at the first turn's end with the check on |
| You switched the check off while it ran | not read, «no review kept» | at its next done |
| Its code change is over 256 KB | open | never as it is |

- <a id="n24"></a>**A check that could not run is owed to the next turn's end.** Your block says «not read» with why,
  and the band's alert and the agent's next message say «frame-loop: check · not run for 2 rows · … · next turn's end».
  The next turn's end reviews those rows along with its own, where their piece still stands as it was done.
- **Two cases wait for the piece's next done** instead, as the table says: a file nobody can read, and your own off
  while the check ran.
- **A file nobody can read stops nothing else.** It is named, as in «frame-loop: private.key · unreadable · make it
  readable, or have Git ignore it», and everything beside it is checked.
- **The piece it belongs to** does not pass until the file can be read, and is then reviewed at its next done. Where it
  had passed and the file is as it was, it passes again by itself.
- **A folder nobody can open** is named in the same way, and what is made in it meanwhile is seen once it can be opened.
  It counts for the step under whose carry the agent opens it, or for none where another hand does.
- **A piece not reviewed is yours to settle.** It is never said to pass, and its plan stays until you accept it in the
  picker. To have it reviewed after all, ask the agent to declare the piece done again.
- **A piece too large to review.** A code change over 256 KB is not sent, and no model is asked at a later turn's end
  either. The piece stays open until it is split, or you accept it without a review (see
  [proposing](proposing.md#a-piece-too-large-to-review)).

#### Switching it off

With the check off no model is called, and what you ticked to run still runs.

- <a id="n25"></a>**Switching the check off stops it at once, and nothing passes while it is off.** `/frame-loop off`
  turns it off and `/frame-loop on` back on. Only you can type it.
- **What the switch says.** Turned on, it says «frame-loop: check on». Turned off, it says «frame-loop: check off ·
  commands still run».
- **While it is off.** Your commands and path rules still run, and what fails of them still goes back to the agent, but
  nothing is read and no new row passes. A piece done while it is off is reviewed at the first turn's end after you
  turn it on, where it still stands as it was done.
- **What the report counts.** A task whose work is done counts as skipped, as in «1 of 2 tasks open · 1 skipped · check
  off», and one with work still to do stays open. A command that fails still fails its task.
- **Once it is on again.** `/frame-loop` counts such a task as open, in its first line and in its row alike, until a
  turn's end has reviewed it.
- **A plan done while it is off.** Where each of its pieces is done with its commands held, the next plan you approve
  retires it, and it is never read, even once you turn the check on. A plan that had passed before stays passed.
- **Off during a check.** It stops that check where it is, a command that runs and a review alike, with no model call
  after it. Nothing is owed, and a piece it had not reviewed is reviewed at its next done.
- **Off by another hand.** Turned off by any hand but yours, the check stops all the same, and you are told whose off it
  was not. What it had left is reviewed at the next turn's end with the check on.

#### An on or off that waits

The switch is written between calls, so what you type during one is kept until it ends.

- **Typed while a call is out.** The switch is written only between calls, so while a tool call of any session in this
  project runs, yours waits, as «switch off · waits for a Bash call to end». It is carried out by itself once that has
  ended, and your transcript says so.
- **While the agent works,** `/frame-loop` runs at once, and the picker and the settings open. What it says in words,
  Claude Code prints only as the turn moves on.
- **An off while this session's own check runs** stops that check at once. The switch is written then, or, where a call
  of another session is still out, once that has ended.
- **How long it waits.** A call you refused or stopped is let go as its turn ends, so neither your OK in the picker nor
  what you type waits for it. One that an agent still runs holds it off past the turn's end, for up to an hour.
- **Closed or reloaded.** Closing the session drops an answer that waits, and reloading plugins keeps it.
- **Your newest word counts.** Typed again meanwhile in the same project, in this window or another, the older answer is
  let go. An answer is written in the project you typed it in, and what you type in another leaves it as it is.
- **A lock that cannot be opened** makes nothing wait: your answer is refused with «watch.lock cannot be opened for
  writing». The file lies in the project's machine folder (see [trust](trust.md#n35)).

#### The band

One line above the prompt, for what needs you now.

- <a id="n26"></a>**The band above the prompt shows only what bears value.** At rest it draws nothing but what
  needs your eye, and `/frame-loop` counts your tasks, as `1 of 3 tasks passed · 2 open · 2 model calls, 12.3k tokens`.
- **What needs your eye.** The band draws that the check is off where work waits for it. It counts rows open again,
  commands or rules that failed, frame files left out, files not as approved, and files outside the plan where that
  holds no step of work.
- **Files of no task.** It also counts files changed while no piece was carried, as not linked to a task where one stood
  open then, and as outside a task where none did. Once every task has settled, they are left to the block that told
  them.
- **After you approve,** the band says what you approved, dim, for five seconds, and a warning takes its place. It
  counts every task of the plan as it now stands, as the agent is told.
- **While a check runs.** It shows a spinner, what runs and how long it has run, as `running command 3 of 18` while your
  commands run. A review is shown from the moment it starts, as `reviewing 2 of 3`, with the model calls so far, so no
  gap follows the commands.
- **While a plan waits in the picker,** a running check and what it spent are shown all the same, in a row over the one
  that says the plan waits.
- **A plan that waits in another project** has a line of its own, as `frame-loop · a plan waits in notes`, once the
  session has moved on to a second one.
- **A check gone silent.** If a check's hook went silent, it says «ended · no answer».
- **An alert.** A failure or another hand's change takes the band's place until the next session start, prompt or turn's
  end. One a check's end set stays until your next prompt, and that of files changed while a plan waits stays until the
  plan is settled.
- **A fault that stands.** As a check that still fails, it is told at the turn's end where it first shows, then lives on
  the band and on `/frame-loop` until it is mended. Told once, it brings up no block by itself.

#### What `/frame-loop` shows

Typed alone, it tells where the plan stands.

- **`/frame-loop` with no word** shows the counts and what needs your eye, the alert, each fault that stands and what
  runs.
- **Who reviews** stands last once you chose it, a line for each reviewer, as «reviewer · Sonnet 5.6 at medium», with its
  lenses where several review. Who gets the code and who is billed stand in the settings.
- **Each task still to settle** stands there with its state, and why it is so is in the block. Under them stands each
  addition ([how it is told](#how-an-addition-is-told)), counted after the tasks.
- **A task you closed** is never counted as passed. Where you closed any, `/frame-loop` leads with those settled, as
  `8 of 8 tasks settled · 4 passed · 4 closed by you`.
- **A task of documents alone** stands in your block alone: `/frame-loop` neither counts nor lists it.
- **With no plan yet,** `/frame-loop` says «no plan», and «check off» where the check is off. Under it stands each word
  you can type after it, with what it does, and a word it does not know brings the same list.
- **Tab completes the word,** as `s` to `settings` or `of` to `off`. While you type, each word that fits is listed above
  the prompt with what it does.

#### Time and spend

How long a turn's end may take, and where you read what it cost.

- <a id="n27"></a>**A turn's end stays within its time, and tells what it spent.** Everything it does is bounded by the
  540 seconds it has, and each program it runs is stopped at its own bound. What the check spent, in model calls and
  tokens, is told once at the head of your block and added to the session's count in `/frame-loop`.
- **Why a check failed.** The agent is given the last lines a failed command printed, unless they look like a
  secret, so it need not run the command again to see why. Your block tells the failure as before.
- **How long a command should take.** The agent is told to plan commands that end within 30 seconds, and within 60 for
  all of a plan together. It runs a slower suite itself before the step is done, and tells you the result.
- **A slow check fails alone.** Each of your commands may take the time left, less 30 seconds for each one still to
  come, and always at least an even share of it. So a slow one is told as timed out and the rest still run.
- **A check cut short runs once more.** Where the others left it at least 30 seconds more than it had, it runs again
  after them, unless its first run left something running. Where the second run is cut short too, its longer time is
  the one told.
- **The block in the transcript is a view.** It is drawn there once, single-spaced, and a resumed session does not bring
  it back. `/frame-loop` gives the counts and each task still to settle, and `hooks/hand.sh status` every row.
- **Nothing answered is asked again.** Pieces are reviewed one after another, and each answer is kept on your machine as
  it comes. A turn's end that runs out of time leaves only the rest to the next one.

#### While a check runs

What you can do meanwhile, and what the check brings as it ends.

- **It leaves you the prompt.** The check of a turn's end runs behind the prompt, the band saying what runs and how far
  it is. A message you send meanwhile stops your commands and goes in a moment later, never waiting for a review, and a
  new plan opens in the picker at once.
- **Another session's commands run on.** Where your session's check waits behind the command of another session, your
  message goes in all the same. That command is not stopped, and your own steps' commands run at the next turn's end.
- **A turn that ends while the one before it is reviewed.** Its commands run and its work is saved at once, so your next
  message waits for no review. Its own review comes after the earlier one, and you read both reports in that order.
- **A session closed while a check runs.** The check is cut, and each review it had finished is kept. The next turn's
  end in the project makes the rest, and tells of each file changed outside a task that the cut check never told.
- **Plugins reloaded while a check runs.** The check goes on, and its report is shown once the plugin is back.
- **A conversation cleared while a check runs.** The check goes on, but nobody is woken by it. The next conversation is
  told what it found, with your first message there.
- **What reaches the agent.** Your report is shown as the check ends. Where work is left, Claude Code then wakes the
  agent with it, and nothing is sent in your name.
- **A message you sent meanwhile** takes that report to the agent, so it is told once.

#### At rest

When the whole plan may be called ready.

- <a id="n28"></a>**The plan is at rest only when nothing under it is open.** The status and the turn's line say "ready"
  only when every row the frame holds now has passed, is of documents alone or was closed. They never do while one reads
  "not reviewed".
- **Nor while an addition is left** in a plan, or the call about additions is still to come. A possible addition does not
  keep "ready" away.
- **And nothing else is amiss.** Every check must be yours, the plan as you ticked it, no check failing, and no file
  outside the plan, one an earlier turn left there included. Where only such files are left, the status names them.
- **Finished plans are out of it.** What is retired to `.frame/retired/` is kept but never read.

---

### Where things stand

`hooks/hand.sh status` prints the frame whole, run from the project with the plugin's own `hooks/hand.sh`. It gives each
row the frame holds now with its state, each check, and what is not as you ticked it. What is retired to
`.frame/retired/` is not listed.
