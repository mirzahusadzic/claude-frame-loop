# Checking: what happens at a turn's end

Every time the agent ends a turn, frame-loop looks at the work as it now stands and holds it against what you approved.
All of it runs inside the host's own limit for that moment: 540 seconds of the 600 the host gives.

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
    read["<b>The reader</b><br/>each part of a piece done, against an account of the change"]
    tasks["<b>Your tasks</b><br/>each one due, read in your own words"]
    rules["<b>Path rules</b><br/>against every change, once the reading is done"]
    back["<b>Back to the agent</b><br/>what did not hold, in the same turn"]
    block["<b>Your block</b><br/>the outcome, in one small block"]

    rows --> work --> snap --> cmds
    cmds -. with the check on .-> read
    read -.-> tasks
    cmds --> rules
    tasks --> rules
    rules --> block
    cmds -. what did not hold .-> back
    read -. what did not pass .-> back
    tasks -. what did not hold .-> back
    back --> work

    classDef yours fill:#e5a50a33,stroke:#e5a50a
    classDef agent fill:#3584e433,stroke:#3584e4
    classDef code fill:#2ec27e33,stroke:#2ec27e
    classDef model fill:#9141ac33,stroke:#9141ac
    class rows,tasks,block yours
    class work,back agent
    class snap,cmds,rules code
    class read model
```

<p align="center"><em>A turn's end, from your rows to your block. The reader runs only with the check on, and what does not hold goes back to the agent.</em></p>

1. **The work is snapshot.** frame-loop records the working tree as it stands, files git tracks, untracked files it
   does not ignore and those only a local ignore rule hides, in a store of its own (see [trust](trust.md#n33)). The
   `.frame` folder is the plan, not the work, and is left out.
2. **The change is found.** It is the difference from the snapshot of the last turn's end, of any session, so work that
   landed between turns counts too. Before any turn's end, it is the difference from this session's prompt.
3. **Commands run** for each piece declared done in this turn, for each piece done before whose files another piece's
   work changed beside its own lines, and for each contract joining one.
4. **Pieces are read**, with the check on: each part seen in the work or settled by you, of each piece done whose
   commands held.
5. **Tasks are read**, with the check on: each task above the pieces that is now due.
6. **Path rules are held** against the change.
7. **What does not hold goes back to the agent**, and you read the outcome in one block.

If the snapshot a change is read from is gone, the change is read against the last commit, or against nothing before the
first commit. The `.frame` folder is left out there too. A line after the turn's line says so.

---

### Who does what

The writer, the reader, Gadfly and frame-loop's own code make a check, and each model is sent only what its job needs.
So no one of them says both what changed and whether it meets a row.

- **The writer.** Your own `claude` command writes the account: one plain line for each thing the change made the
  software do. It never sees your rows.
- **The reader.** A model you choose reads each part against the account's lines, never the change itself. It is Luna
  unless you choose Sonnet (see [setup](setup.md#the-reader)).
- **Gadfly.** It asks the reader each question in fixed trials, and keeps every record on your machine. It reads those
  records again with no model call.
- **Read whole, in parts where it is long.** A long change to one file is read in parts, every line of it. Only a line
  longer than 400,000 characters is not read; its rows stay not read at each turn's end until that line is split or
  the row is checked by a command.
- **frame-loop's code.** It snapshots the work, runs your commands, and settles each outcome by fixed rules. Code builds
  every row you read, from what the agent laid out and from the readings.
- **A reading's pass.** A part passes when the readings found it in the account.
  Nothing ran the software, and an account can be wrong or leave something out.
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
- <a id="n15"></a>**A command holds only by running and exiting with 0.** Otherwise it "failed", or was "not run", and
  why follows its words: "timed out after 3 m", "not started", or "no time was left in the turn". A command the shell
  could not find or execute, exit 127 or 126, is "not started", never failed work.
- **Where and how it runs.** Each command runs from the top of the project, its output read and dropped, with your
  environment and permissions, and with no sandbox around it. It is stopped with its group once the time left in the
  turn runs out.
- **Safe to start over.** A command runs again at each done of its piece, and once more right after it was cut short.
  So each command you approve must be safe to start over from what a run stopped midway left behind.
- **What it writes.** A file a command writes is the commands' own: the turn's end tells it once, as «commands
  wrote 1 file · not read», and it is no piece's work, never told as a change with no piece carried. It opens no piece,
  even where it rewrites lines the piece wrote.
- **What may outlive it.** If it ended but left something it started still holding its output, frame-loop
  stops it with its group as best it can, and tells what is left running. Something that closes its output or leaves
  its group may keep running.
- **Until it holds.** A command that did not hold keeps its piece and the tasks above it open until it holds. It is
  told to you where it first fails, then stands on the band, and the agent is told it at every turn's end.
- <a id="n16"></a>**Path rules hold against every change.** A rule that paths stay untouched is held at every turn's
  end, whichever piece the work was for. A change that touches one of its paths fails it and names the paths, and until
  it holds again the place stays open.
- **How a path is written.** A rule's pattern is read from the top of the project: a leading `./` and repeated
  separators are read as the same path, and a pattern with any `..` step in it is refused.
- **A contract** joins a step whose work other steps use to those steps, with one command. It runs as any piece it
  joins is done, and where it fails, the pieces across it are open again until it holds.

---

### What is read

When the check is on and a piece is declared done, each of its parts that is seen in the work or settled by you is read
on its own. A part is read against an account of the piece's own lines: one plain line for each thing the change makes
the software do, written for that change. Lines another piece or another hand wrote in the same file stand around them,
never as the change.

#### The account

- <a id="n17"></a>**Each piece is checked once, when it is done, and never twice at the same content of its files.** A
  command that already held there is not run again, and a reading that stands there is the part's judgment again. A
  piece is read only once every command of it has held.
- **A mended command runs by itself.** A command you change after its piece was done runs at the next turn's end,
  while the piece's work is as it was done, with no done declared again.
- <a id="n18"></a>**The reader judges an account of the change, never the code's intent.** The account is written by
  `claude-opus-5-5` through your own `claude` command, since the writer is the one step that reads the code. It never
  reads a file whose path marks it as a test, or one the project marks as made by a program.
- **What the writer reads.** Python that parses, with every comment and docstring taken out, and
  other code with its whole-line comments taken out, in the languages it knows. Each page of the documentation it reads on its own, as what that page now tells.
- **Moved code.** Three lines or more of code moved unchanged from one place to another reach the writer as moved,
  with where they came from, so the account does not tell them as new.
- **Files a program made.** A file your project marks `linguist-generated` in its `.gitattributes` is never read
  by the writer, as what makes it is read in its place.
- **What a line of it says.** One thing a person using or running the software could observe. The form faults a line
  that quotes code or a name of the change's code, names a path or a file of the change but in a command a person
  types, or tells how the code was before.
- **A line at fault.** It is named back to the writer once. A line still at fault is dropped and kept only on your
  machine, and your own words from the plan never count as quoted code.

Tests, comments and docs say what someone meant the software to do. An account of the code written with them in would
read the intended behaviour of broken code as if the code did it.

#### The trials

- <a id="n19"></a>**A row passes only when its reading survives its trials.** Gadfly asks the reader the same question
  several ways: as it is, again, with the account's lines cut away, and with the question reversed.
- **The reversal.** It turns the question around: "the work fulfils this requirement" becomes "no line of the account tells this requirement", and your words after it stay whole. frame-loop's code writes it, never a model.
- **What the reader sees beside the lines.** An account of the work as it stood before the piece began, near its
  change, as context no trial cuts. It grows with the change, never with the project.

The answers become one outcome by fixed rules:

| Outcome | When |
| --- | --- |
| passed | the reader firmly said yes, the yes went when the lines were cut, and it turned when reversed |
| failed | the reader firmly said no: no line of what changed tells it |
| not seen | the reader firmly said unclear: nothing in what changed speaks to it yet |
| not sure | anything else, as when the readers did not agree, or the question was not tried reversed |
| not read | the reading could not run, with the reason |

A row whose question was never tried reversed is "not sure" at most, and cannot pass. A yes that stays when the
evidence is cut, or that does not turn when the question does, never rested on the work.

#### What counts as a pass

- <a id="n20"></a>**A row passes only on evidence kept on your machine that still stands.** Every reading keeps
  Gadfly's records in your machine folder, with a digest over them and the question that asked them. A kept reading
  counts only where the digest still matches, and Gadfly read the same outcome from the records alone, once for those
  records and that Gadfly.
- **Only plans still in the frame are read.** A kept reading counts only for a plan the frame still names, and each
  finished plan's own records stay beside the flat ones with nothing deleted.
- **About this row and this work.** It counts only where its question was about this row, its step, this work and
  this piece, asked of the reader you choose now. A line appended to a record by any other hand fulfils nothing.
- **Another reader.** Once you choose another reader, a row that passed is not read until its piece is read again.
- <a id="n21"></a>**A task passes in its own words.** A task above the pieces is read once the work resting on it has
  passed, in your own words, over the work of all its pieces. Unless it has a check of its own, it passes only by
  that reading, never by its pieces alone.
- **A task with a check of its own.** A task a piece also checks, by a command or as one of its rows, passes by that
  check once the work under it has passed, and is not read again in its words.
- **A task of commands alone.** Where its pieces hold no part to read, as pieces checked by commands alone, it is read
  in its own words as they stand.

---

### What you are told

What a turn's end found goes two ways: back to the agent while it still has the work in hand, and to you in one block.

#### Back to the agent

- <a id="n22"></a>**What does not hold goes back to the agent in the same turn.** A part that did not pass, a task whose
  own words did not, a piece opened again or whose command failed, or a contract that broke holds the turn open. So
  does an extra you kept whose own command failed in that turn, with no task above it.
- **The same block.** The agent reads the same block you do, and was told as it started how to settle each state
  there.
- **Work in the middle.** A piece the agent carries and has not declared done holds nothing open, since a piece may
  span turns and a turn may end to wait. Its task stands open in the block.
- **Only what the turn did.** A turn that changed no work, declared no piece done and read no check owed to it holds
  nothing open, whatever stays open from before. A turn the agent went on in by itself holds nothing more.
- **A check owed from before.** A check that could not run at a turn's end is read at the next one, even a turn that
  changed nothing. Where it does not pass then, that turn still goes back to the agent, once.
- **What the agent does then.** It fixes the work and declares the piece done again, or brings the plan back to you
  (see [proposing](proposing.md#n9)).
- **Once a turn.** It is told once a turn, so it can never loop, and a mismatch under tasks you closed is not sent back.
- **When nothing goes back.** Nothing is sent back from a turn that changed no work, declared no piece and missed no
  check owed to it. Nor is it while the picker holds a proposal, or where the plan holds no pieces.

#### Your block

<a id="n23"></a>**You read the outcome in one small block, one line a task.** A turn's end that read anything,
where a piece was declared done or opened again, or that holds the turn open, shows one:

```text
frame-loop · 1 of 3 tasks passed · 1 m 40 s · 12.3k tokens
  ✓ passed  1  Notes are listed in the order they came.
  ✗ failed  2  Notes can be exported.
      ✗ failed  The export writes one file per note.
  · open    3  Notes can be searched.
  ✓ held    commands 1 of 1
Claude goes on with these.
```

- **Its head** counts your tasks passed, with the time and the spend where anything was read. Where none passed
  and none failed, it counts what is open, as «1 task open again».
- **A spend that bought nothing.** Where the check read and none of what it read passed, the head says
  «nothing it read passed» after the spend, so a costly check that settled nothing is plain to see.
- **Where you closed a task,** the head leads with those settled, passed and closed together, then gives each once,
  as «8 of 8 tasks settled · 4 passed · 4 closed by you».
- **Only what this turn's end touched.** It lists the tasks whose own words it read, whose pieces it checked, read
  or found opened again, and where it sends work back to Claude, each task still to settle; the head counts them all. A turn's end that checked nothing shows no block,
  unless it finds something new, which then stands under the head alone.
- **Then each task,** numbered as the picker numbered them, with its state: passed, failed, open, skipped with the
  check off, or closed by you. A task fails only where its work was found missing or a command failed; where a row
  was not seen or not sure, the task stays open. Under a task stands each row of its work that did not hold, with its
  own state, and nothing under one you closed.
- **Then the checks,** those that held in one count, and each that did not, whole.
- **What else it found** stands under the tasks, without the tool's name, as «3 files’ changes weren’t linked to a
  task» for work changed while no piece was carried and a task stood open.
- **Where the turn is held open,** a last line says so, and the agent reads this same block. The band sends it as its
  message to the agent, and that message is where you read it.
- **Until no such line is left.** Those files stay in the block at every later turn's end, and counted on the band,
  until a piece's own work replaces every line changed while no piece was carried, or a plan is approved after them.
- **Nothing is cut.** The state comes first, so a long line wraps rather than hides.

#### When a check cannot run, or is switched off

- <a id="n24"></a>**A check that could not run is a failure, owed to the next turn's end.** The turn says «frame-loop:
  check · not run for 2 rows · … · next turn's end», and the band shows the alert. The next
  turn's end reads those rows along with its own, where their piece still stands as it was done.
- **Why it could not run.** Gadfly may be missing or too old, the writer may not have answered in time, the change may
  hold a secret, the turn may have run out of time, or another turn's end may have held the check.
- **A writer whose every line broke its rules.** That is no failure to wait out: the turn says the same work gives the
  same answer, and asks you to check the row by a command or change the work.
- <a id="n25"></a>**Switching the check off stops it at once, and nothing passes while it is off.** `/frame-loop off`
  turns it off and `/frame-loop on` back on. Only you can type it.
- **Refused while a call is out.** Like a tick, the switch is refused while a tool call of any session in this project
  is out, or a check's command runs, saying which. A background agent's call can hold it off for up to an hour.
- **Turned on, it says what waits.** Where work was done while it was off, it says the next turn's end reads it, and
  about how many reader calls that takes. Turned off, it says your commands still run.
- **While it is off.** Your commands and path rules still run, but nothing is read and no row is said to pass. A piece
  done while it is off is read at the first turn's end after you turn it on, where it still stands as it was done.
- **A plan done while it is off.** Where each of its pieces is done with its commands held, the next plan you approve
  retires it, and it is never read, even once you turn the check on.
- **Off during a check.** It stops that check where it is, with no model call after it, and nothing is owed. Turned off
  by any hand but yours, the check stops all the same, and is told as another hand's off and owed.

#### The band

- <a id="n26"></a>**The band above the prompt shows only what bears value.** At rest it draws nothing but what
  needs your eye, and `/frame-loop` counts your tasks, as `1 of 3 tasks passed · 2 open · 12.3k tokens`.
- **A task you closed** is never counted as passed. Where you closed any, `/frame-loop` leads with those settled, as
  `8 of 8 tasks settled · 4 passed · 4 closed by you`.
- **What needs your eye.** The band draws that the check is off where work waits for it, and the counts of rows open
  again, files outside the plan, files changed outside a task or not linked to one, commands or rules that failed,
  frame files left out, and files not as approved. Once every task has settled, the files changed while no piece was carried are
  left to the block that told them.
- **After you approve,** the band says what you approved, dim, for five seconds, and a warning takes its place.
- **While a check runs.** It shows a spinner, `reading` with its calls so far of about how many, or the calls alone
  once they reach that, and how long it has run, as `⠋ frame-loop · reading · 12 of about 40 calls · 31 s`, or `running 2 commands` while your commands run. It
  says the reading from the moment it starts, so no gap follows the commands. If a check's hook went silent, it says «ended · no answer».
- **An alert.** A failure or another hand's change takes the band's place until the next session start, prompt or
  turn's end. One a check's end set stays until your next prompt, so it never flashes past unread.
- **A fault that stands.** As a check that still fails, it is told at the turn's end where it first shows, then lives
  on the band and on `/frame-loop` until it is mended. A turn's end with nothing new shows you nothing.
- **`/frame-loop` with no word** shows the counts and what needs your eye, each task still open as the block tells it,
  the alert, each fault that stands, and what runs. A task that failed or stays open on a row not seen or not sure says why.
- **With no plan yet,** `/frame-loop` says «no plan», and «check off» where the check is off.

#### Time and spend

- <a id="n27"></a>**A turn's end stays within its time, and tells what it spent.** Everything it does is bounded by the
  540 seconds it has, and each program it runs is stopped at its own bound. What the check spent, in tokens or else in
  model calls, is told once on the turn's line and added to the session's count on the band.
- **Why a check failed.** The agent is given the last lines a failed command printed, unless they look like a
  secret, so it need not run the command again to see why. Your block tells the failure as before.
- **A slow check fails alone.** Each of your commands may take the time left, less 30 seconds for each one still to come
  and never under an even share, so a slow one is told as timed out and the rest still run.
- **A check cut short runs once more.** Where the others left it at least 30 seconds more than it had, it runs again
  after them, unless its first run left something running. Where the second run is cut short too, its longer time is
  the one told.
- **It never holds your prompt.** The check of a turn's end runs behind the prompt, the band saying what runs and how
  far it is. A message you send meanwhile waits only while your commands run, never for a reader, and a new proposal
  waits for the whole check.
- **A session closed while a check runs.** The check is cut, and what it had written is kept. The next session still
  shows the task's earlier pass, and tells that last work as changed while no piece was carried. Ask the agent
  to declare the piece done again, and its check runs.
- **What reaches the agent.** Where the check finds work left, the agent is told with your next message, or, where you
  sent none since that turn ended, it goes on by itself, once. Your block is shown in the transcript as the check ends.
- **The block in the transcript is a view.** It is drawn there once, single-spaced, and a resumed session does not bring
  it back. `/frame-loop` holds it whole.
- **Nothing answered is asked again.** Each answer of the account's writer is kept on your machine by exactly what its
  call was given. A turn's end that runs out of time keeps what the writer already told, and the next one asks only the
  rest.
- <a id="n28"></a>**The plan is at rest only when nothing under it is open.** The status and the turn's line say "ready"
  only when every row the frame holds now has passed or been closed. What is retired to `.frame/retired/` is kept but
  never read. Every check must be yours, every place as you
  ticked it, no check failing, and no file outside every row's place.

---

### Where things stand

`hooks/hand.sh status`, run from the project with the plugin's own `hooks/hand.sh`, prints the frame whole: each row
the frame holds now with its state, each check, and what is not as you ticked it. What is retired to `.frame/retired/` is
not listed.
