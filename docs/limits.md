# Known limits

Where frame-loop runs, and what it cannot hold. frame-loop is a beta. A fault is no limit: it is mended before a
release, and what a test or a real run can settle is settled before one.

[Trust](trust.md) says whose word counts and what leaves your machine.

---

### Where it runs

frame-loop has been tried in few places so far.

- **macOS and Linux only.** Windows is not supported yet.
- **Linux, by its tests.** The tests pass on Linux, and it has not been loaded in a session there yet.
- **One machine so far.** Every real session has been on one Mac.
- **Claude Code, and plans between tools.** This plugin runs in Claude Code. A plan can pass to and from another tool
  that keeps the same frame file, and that road has run for real with one such tool so far.
- **One reviewer for your rows.** One model reviews the rows of every piece of a project, and you choose which; only a
  lens can have another. Another company's model reviews only through one model router, running on this computer (see
  [setup](setup.md#a-model-router)).
- **A project kept by its path.** Your approvals and its record lie under the project's path, so a project moved or
  renamed starts afresh. They come back if you move it back.

---

### What it cannot hold

Where frame-loop records and checks, and cannot enforce.

#### What a review cannot tell

A review is one model's reading of a change.

- **A review is a judgement, not a proof.** A row passes when the reviewer, a model, found that the changed lines do what
  it says, so what must hold as the software runs takes a command. The reviewer can pass a row the work misses or fail
  one it meets, and a row failed wrongly closes by its reason in one press.
- **The change, not the code around it.** The reviewer sees a piece's change and the lines near it, not the code that
  did not change. What depends on other files is better checked by a command.
- **One answer.** A row stands on one yes or no, not on several askings. The reviewer is by default of the same family
  of model that wrote the code, so it can miss what the agent missed, unless you choose one of another.
- **A lens reads one piece at a time.** A fault that takes two pieces to see, as a value logged in one and filled with
  an address in another, is seen by no lens. Nor is one that shows only in code the piece did not change.
- **A task is asked about beside its own plan's work.** What a change outside that plan, or a later plan, breaks in it
  is seen by no review.
- **What goes beyond what you approved is a judgement too.** The reviewer can name work a task needed, miss
  an addition, or take a row you approved later for a yes to one you turned down. It never looks for what was taken away
  or changed, and the agent, which settles one first, can take out something you would have kept.
- **Your own edits can count as the plan's.** What you change by hand while the agent works on a piece is taken as that
  piece's, so it can pass a task or be kept as an addition.
- **A lens can be wrong both ways.** It is a model's judgement, so it can miss a fault or tell one that is none. That is
  why what it finds fails nothing (see [checking](checking.md#lenses)).
- **A refused request may leave more than once.** Where the API refuses a request, Claude Code sends it again by
  itself, even for a reviewer asked once per step. It goes to the same place, and a refused one is not paid.
- **Looks and money are counted here alone.** Who was asked once per step, and what of a limit is spent, is kept on this
  computer. A plan taken on from elsewhere starts with nothing counted.

#### How much, and how long

Bounds of size and time that a piece of work has to fit.

- **256 KB of code a piece.** A larger change is not sent for review: it is split, or you accept it without one (see
  [proposing](proposing.md#a-piece-too-large-to-review)).
- **540 seconds a turn's end.** frame-loop gives a turn's end 540 seconds, to fit the 600 Claude Code gives its hook,
  and its commands share them. The wait for an earlier check of the same session is not counted.
- **A slow command.** One cut short runs once more where the time left allows it longer. One that needs longer than that
  too is told as timed out, and runs again once its piece's files change or the piece is done again.
- **A command that hangs.** It may take both its runs whole, up to all of those 540 seconds. What was to be reviewed
  then waits for the next turn's end.

#### What the record cannot stop

frame-loop keeps a record of whose hand changed what, and it holds no lock.

- **The watch tells, it cannot lock.** Everything frame-loop decides by lies in files your own account owns. A change by
  another hand is told, and frame-loop puts your ticks and the switch back as you gave them.
- **What it cannot stop.** A program running as you that rewrites the kept checks together with the watch over them is
  neither stopped nor told.
- **Your word is a file too.** frame-loop keeps your word in Claude Code's store, a file as well, so a hand that writes
  that too is taken as yours. So is one that runs frame-loop's own writer between its look and the hook's read, or where
  its module does not run.
- **An agent that goes around the tool.** An agent that calls frame-loop's command line itself, not its tool, can get a
  plan kept for only some of your messages, or in another order. The picker still shows every task before you approve.
- **Secrets by their known forms.** A short password, or a secret whose name or form the screening does not know, as
  split across lines or encoded, is not recognised. Such a secret goes to the reviewer with the change.
