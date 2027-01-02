# Working: pieces of the work

Once you approve a plan, its pieces are the units of work. A piece is worked, checked and judged as one. This page tells
how the agent says which piece its work is for, and how frame-loop knows a piece's work again later.

---

### Which piece the work is for

The agent says, as it works, which piece its work is for and when each piece is done. You may see it in the transcript
as shell calls that do nothing, such as `: frame-loop carries 019d87` and `: frame-loop done 019d87`.

#### The agent's markers

What a marker takes in, and what comes back where one is not read.

- <a id="n11"></a>**The agent says which piece its work is for, and when the piece is done.** A piece declared done has
  its checks run at that turn's end. The agent's word is taken only from a call that ran nothing else and ended well, so
  it cannot be slipped into another command.
- **A marker that is not read says why,** with one cause and the way on.
- **Why one is not read.** It was sent beside another command, its call failed or was not watched, or its name fits no
  step or several. A name that fits none is answered with the steps' handles.
- **A step of a finished plan** is taken up by no marker, and the answer says that a change to it is a new plan.
- **Edits made before a marker** count for the step named next. The agent's `carries` or `done` takes in what its own
  calls changed since its marker before, in that turn or an earlier one, and its answer names the files.
- **A step named by mistake** is put right by naming another before any more is edited: what the first took in goes to
  that one.
- **A third marker,** `needs`, says which approved piece cannot work without an addition, and takes up no piece. The
  reviewer then decides (see [checking](checking.md#how-an-addition-is-settled)).
- **A piece named for nothing.** Where the agent names a piece and the turn then changes none of its work, that is told
  too, as «carried · nothing changed».

#### Work for no piece

Files changed with no piece carried are told, so nothing is built beside the plan in silence.

- <a id="n12"></a>**Work declared for no piece is told.** When a turn changes the work of an approved plan while no
  piece is carried, one line says how many files. While a task of the plan stands open it reads «3 files’ changes
  weren’t linked to a task», and with every task settled «3 files changed outside a task».
- **The first words stay.** While a task is open the band shows that line, first as an alert and then as a count. Each
  file keeps the words it was first told by, so a task settled later never rewords it, and the agent alone is told that
  no piece was carried.
- **Told in the call.** An edit or a shell call made while no piece is carried is told so in its own result, with the
  files it changed. A carry lasts into later turns until the piece's done or the next carry.
- **What no step takes in.** Your own edits between turns or between the agent's calls, another session's, and what a
  pull or a change of branch brought go to no step. Nor does work from before a plan's approval, or from an earlier turn
  once another session's turn has ended since.
- **What git brought in,** by a pull, a merge or a change of branch, is nobody's work here and is not told, a merge of
  another worktree's commits included. A file of it that is changed again here is told like any other.
- **Work before the turn.** Work that changed between turns, before this turn began, is counted in the same line. What
  changed while no session was at work is told by the first turn to end after it, whichever session's, and by no other.
- **Beside a step's lines.** Work of no step stands around a piece's lines as context when it is reviewed, never as its
  change.
- **Until no such line is left.** The line comes back at each later turn's end that shows a block, and the band counts
  those files while a task is open. It ends once a piece's own work replaced every line changed while no piece was
  carried, or a plan is approved after them.
- **A file put back** as it stood before, but for the lines a step has changed since, leaves nothing to tell. It leaves
  the line and the count at once, whoever put it back, and putting it back is not told as a change of its own.

#### Other sessions and worktrees

More than one session can work in a project at once, and each keeps its own steps.

- **Two sessions at work in one project** each keep their own steps. A change goes to the session whose call made it,
  and a step one of them finished stays finished as the other's turn ends.
- **A plan approved in one session** is known in every other open in the project: each is told the plan's steps with
  your next message there.
- **Another worktree inside the project,** as Claude Code makes one for an agent to work in, is no change of the
  project's. A submodule or any other repository inside is one each time its newest commit moves.
- **A session that moves into a worktree** midway is checked there from then on, by the plan you approve there. A step
  declared done right before the move is checked once the session is back.
- **What it cannot tell apart.** A file you change while a call of the agent's runs counts as the agent's. So do your
  lines in a file its next call edits, and a file you delete beside it.
- **Where that shows.** The marker's answer names each file it took in, to the agent alone. Ask it which files its step
  has.
- **Nor always two sessions.** It cannot tell them apart in a file both write in the same instant, or where shell
  commands of both write at once. A file one session writes just as the other's command ends may count for the other
  too.

#### A session that ends in mid-turn

A session can be closed, cleared or killed while the agent is still at work on a piece. What it did until then is kept
for that piece.

- **Its lines are the piece's.** What the agent changed in that turn counts for the piece it was working on. The next
  session goes on from there, and nothing has to be written again.
- **Settled with your next message,** in whichever session you send it, or as another session's turn ends. Nothing is
  run or reviewed at that moment, so your message does not wait for a check.
- **A piece it had declared done** has its commands run and its rows reviewed at the next turn's end.
- **What you change after it ended** counts for no piece, in the same files too. So does what you change once you have
  stopped a turn, where you then close the session.
- **A session that was killed,** as by a crash or a restart of the computer, counts as ended once its process is surely
  gone. Where that cannot be told, as on another computer, it counts as still at work.
- **What a kill can lose.** Of a killed session, a file written again after its last recorded act counts for no piece.
  The piece then reads not reviewed or lacks those lines: ask the agent to make them again under it.

---

### A piece's own lines

The lines the agent changes between a piece's `carries` and its next marker are that piece's own, and frame-loop follows
them through later changes. This is how a piece is known again later.

#### Which lines are its own

What counts as a piece's work, from its first line to its last change.

- **Lines of no piece.** A line changed before its plan is approved, or by another hand while no piece is carried,
  belongs to none, whichever piece is carried later. A later change made outside every piece's work opens only a
  piece whose own lines it changes or comes between.
- **Code it deleted** is its work too, so a piece that only deletes code is reviewed like any other. A review shows a
  deletion to no piece but the one that made it.
- **A piece that owns no line** and deleted none leaves nothing of its own to review, so its rows are looked for in the
  plan's other pieces (see [checking](checking.md#what-its-own-change-does-not-show)). Where none shows them, it reads
  «not reviewed · no lines changed»: ask for a command that shows work outside the repository.
- **Where its lines went to another step,** its rows are looked for there in the same way. Where they do not show there,
  ask the agent to make them again under this one, or close this one as it stands.
- **A file held whole** counts as work of the piece that last changed it.
- **Followed through later changes.** A line left as it was keeps its piece. A file that is not text or is larger than
  2 MiB cannot be followed line by line, so the piece whose work changed it last holds it whole.
- **Known again.** A piece is known by its rows, its plan, and the text of its own lines. So the same lines under the
  same rows of the same plan are the same piece.

#### What opens it again

A pass says something only about the work it read, so it no longer stands once that work changes. A change elsewhere
does not open work it did not touch, unless a check of that work then fails. All of this holds while the plan is open: a
finished one stays closed ([when a plan is finished](proposing.md#when-a-plan-is-finished)).

- <a id="n13"></a>**A piece's work is known by its own lines, and a change to them ends its pass.** What follows depends
  on who made the change.
- **Another finished piece changed them.** At the end of that turn the piece's rows are reviewed again by themselves, on
  the code as it stands then. Its commands run once more as the plan ends.
- **Anyone else changed them,** as you did by hand, or a piece that is not done yet. Then the piece is "open again", with
  the files that moved it, and its rows wait for it to be declared done once more.
- **After a no there,** the agent is told to undo nothing that you asked for since. Where the row can no longer be true,
  the picker asks you to close it.
- **Code that comes back.** Any line a piece deleted or replaced counts as a change to it once later work puts it back,
  while other code in its place does not. After a no, deleting more has it reviewed again.
- **A line that stands elsewhere too.** Code put back is known by its lines, and one that also stands elsewhere in the
  file, as a common `return`, says nothing by itself. So a piece may stay done where only such lines are back.
- **A change beside it.** When a change touches other lines of its files, in another piece's work or in none, the piece
  is not opened again. Its commands run once more as the plan ends, since a change beside a piece's lines may still
  break it.
- **Its tests or documents alone.** When a change touches only the tests or the documents of a piece that was done, the
  piece is not opened again, as no row is ever answered from either. Its commands run once more as the plan ends, since
  they may read them.
- **A file held whole,** such as a PDF built again after each edit, passes to the piece whose work changes it next. A
  piece that held it before stays done, unless its own work changes the file again.
- **What is told of it.** The turn's end tells how many files held whole were replaced. It also tells how many pieces
  that passed with them keep their pass, with no review made again.

#### Lines taken over

Later work can replace every line a piece had, and what then stands for the piece depends on whether it had passed.

- **A piece that passed keeps its pass** while the plan still has work to do, once the pieces that replaced every line of
  it are done.
- **It is checked once more as its plan ends.** One review reads the code that took its place, for all such pieces of
  the plan together, and its commands run once more too. A yes keeps the pass, and a no fails the row and names the
  pieces that replaced its code.
- **One line of its own left** is enough for the usual review instead, at the turn's end that changed the piece. A line
  of brackets or signs alone is no line of its own here, nor is one in its tests or documents.
- **Where that last check gives no answer,** the plan stays open and the next turn's end asks again. Where nothing of
  the new code may be sent, the piece reads not reviewed and the picker asks you about it.
- **Not asked twice.** That answer stands, a no too, while the code it read stays the same, also where the agent only
  declares the piece done again.
- **Only finished pieces count.** Where your own edit, or a piece not done yet, took one of those lines, the piece is
  open again.
- **A piece that had not passed** has its rows looked for in the plan's other pieces, at the end of that same turn. Where
  none shows them, it reads not reviewed and names the pieces that took its lines over.
- **It counts as settled.** Its lines are the later pieces' now, and those are reviewed, so nothing is asked of
  you.
