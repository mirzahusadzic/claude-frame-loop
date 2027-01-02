# The words

What each of frame-loop's own words means, in a line or two, with a link to where it is told in full. The pages use
some plain words in a sense of their own, and a reader meets most of them before the page that tells them. Nothing here
is a rule of its own: the section each word links to holds the rule.

---

### A plan and its rows

What you approve, and what it is made of.

- **A plan.** Your tasks, the pieces of work under them, and their checks, built by code from your request as the agent
  laid it out ([a plan built by code](proposing.md#n2)). One frame file may hold several plans, and a finished one is
  retired whole to `.frame/retired/`, never read.
- **The picker.** The pane beside the prompt where you read a plan, answer its questions, and approve it whole
  ([the picker](proposing.md#the-picker)).
- **A row.** One line of a plan that says one thing: a task, a piece, or a part of a piece. The agent is asked to
  split a row that says several things ([each row says one thing](proposing.md#n3)).
- **A task.** Something you asked for, written by the agent as a plain row that you approve. It passes once every piece
  of work under it has, and a review of its own words said yes as its plan ended ([a task above its
  pieces](checking.md#n21)).
- **A piece.** A step of the work, under the task it serves. It is checked once, when the agent declares it done
  ([a piece checked once](checking.md#n17)).
- **A part.** One thing a piece makes so: one thing a person using or running the software could then see, or one thing
  a page then tells. The review answers yes or no for each part on its own ([how to read a
  row](proposing.md#how-to-read-a-row)).
- **Asked at the end.** A part that nothing here can check in one go. Its task stays open until you answer one yes or no
  about it, once all else of the plan is settled ([asked at the end](checking.md#asked-at-the-end)).
- **A risk.** Something nothing here can settle, which you take on by approving. A piece of risks alone, with no
  command, is closed by you as you approve the plan ([closed as it stands](proposing.md#closed-as-it-stands)).
- **Extra.** Work that rests on nothing you asked for, asked of you with «Keep it?» before you approve. It never
  becomes a task of yours ([tasks written for you](proposing.md#n4)).
- **The sieve.** The lists the agent sorts your request on before any plan, which give each thing its layer, role,
  provenance and status ([taken apart](proposing.md#n1)). The picker shows none of these labels, but they are part of
  what you tick, so a change to one by another hand unticks its row.

---

### Checks

How the work is held to the plan, and who tells what.

#### What holds the work

What can show that a piece does what its rows say.

- **A check.** What holds the work to a plan: a command, a rule that paths stay untouched, or a contract. A row read in
  the work is checked by the review instead ([in order](checking.md#in-order)).
- **The check.** What a turn's end does with your work, the review first of all. The review is what `/frame-loop on` and
  `off` switch: with it off your commands, path rules and contracts still run ([switching it
  off](checking.md#switching-it-off)).
- **A command.** A check that runs on your machine, as you, when its piece is declared done. It holds only by ending
  well, with exit 0 ([a command holds only by running](checking.md#n15)).
- **A path rule.** A rule that some paths stay untouched, held against every change, whichever piece the work was for
  ([path rules](checking.md#n16)).
- **A contract.** A command that joins a step whose work other steps use to those steps. It runs as any piece it joins
  is done, and where it fails, the pieces across it are open again until it holds ([what runs](checking.md#what-runs)).

#### The review and who makes it

Who reads the work, by which way, and what else they look for.

- **The review.** A fresh call to a model for each finished piece, with the check on, and one more for each other
  reviewer you gave a lens. It reads the piece's code change beside its rows, and answers yes or no for each ([the
  review](checking.md#the-review)).
- **The reviewer.** The model that makes the review, seeing nothing of the conversation: Opus until you choose another
  ([who reviews](setup.md#who-reviews)).
- **Your Claude sign-in.** The way a review goes until you choose otherwise: through your own `claude` command, to
  Anthropic, and counted as any call of yours is ([your sign-in](setup.md#your-claude-sign-in)).
- **Your router.** The other way a review can go, and optional. It is a program of yours on this computer that sends the
  review to another company's model, or to Claude on an API key ([a model router](setup.md#a-model-router)).
- **An addition.** What a plan's work newly makes the software do that you approved nowhere in that plan. One call looks
  for it as the plan ends ([beyond what you approved](checking.md#what-goes-beyond-what-you-approved)), and the plan
  stays open until it is [settled](checking.md#how-an-addition-is-settled).
- **A possible addition.** One that a row you approved may allow, as the words of that row could not be sent to the
  reviewer ([how it is told](checking.md#how-an-addition-is-told)).
- **A lens.** One thing a review looks for in a piece's change, ticked by you as you approve a plan: Scope, which is
  your plan's own rows, Security, Concurrency or Failures ([lenses](checking.md#lenses)).
- **A finding.** The fault a lens beside Scope tells of, one at most for a piece, with the lines it rests on. It fails
  nothing, and one in a document is a design finding ([documents](checking.md#documents-for-the-lenses)).
- **Once per step.** How often a lens's own reviewer may be asked: one look at each piece for that lens, and none at its
  mend ([one look](checking.md#a-reviewer-asked-once-per-step)).
- **A recipe.** A set of reviewers the settings pane fills in for you, to change and save or not
  ([recipes](setup.md#recipes)).

#### How work is told

What a row or a piece reads where it neither passed nor failed, and where you see it.

- **Not reviewed.** No review could be made of a piece, and the reason says why. It is never a pass, and its next
  done reviews it again or you accept it, unless later pieces took over all its lines ([each
  case](checking.md#when-a-check-cannot-run-or-is-switched-off)).
- **Not read.** The review is still to come, as it had no time or was cut short, or a file of the piece cannot be read.
  The next turn's end with the check on makes it, or in two cases the piece's next done ([when a check cannot
  run](checking.md#n24)).
- **Skipped.** No review was asked for, as the check was off or Scope was not ticked. It never counts as passed.
- **Open again.** A piece already done whose own lines your hand or an unfinished piece changed, or that a failed
  contract joins. It is checked again once it is declared done again, or once the contract holds ([a piece's own
  lines](working.md#n13)).
- **The band.** The one line above the prompt, where frame-loop shows only what bears value
  ([the band](checking.md#the-band)).

---

### Words met on the way

What the pages say in passing, about the work as it goes and about what frame-loop keeps.

#### As the work goes

From the agent's first edit to what you read of it.

- **The frame.** Where the plans you approved lie: one file, `.frame/frame.json`, in the project ([plans in the
  project's files](trust.md#plans-in-the-projects-files)).
- **Carried.** Said of the piece the agent is working on, from when it names that piece until it is done or another is
  named ([the agent's markers](working.md#the-agents-markers)).
- **Done.** The agent's word that a piece is finished, which is what has it checked. A piece's "next done" is the next
  time the agent says so ([which piece the work is for](working.md#n11)).
- **A handle.** The short name frame-loop gives a piece, as `019d87`, for the agent to name it by. You meet it in the
  transcript and in `hooks/hand.sh status` ([work for no piece](working.md#work-for-no-piece)).
- **A turn's end.** The moment Claude stops and the prompt is yours again. frame-loop then looks at the work
  ([checking](checking.md)).
- **Your block.** The few lines you read after a turn's end that checked something ([your block](checking.md#n23)).
- **Settled.** Said of a task that asks nothing more of you or of the agent: it passed, you closed it, or its work is
  documents alone ([where things stand](checking.md#what-frame-loop-shows)).

#### What frame-loop keeps

Its records, and the parts of it that write them.

- **Your machine folder.** The folder under `~/.frame/loop/claude/` where frame-loop keeps your approvals and its
  records for one project ([what is kept](trust.md#what-is-kept-on-your-machine)).
- **A snapshot.** The work as it stood at one moment, kept in a store of frame-loop's own ([snapshots](trust.md#n33)).
- **The watch.** The record of whose hand changed what frame-loop decides by ([changes by another hand](trust.md#n31)).
- **A call that is out.** A tool call of any session in the project that has begun and not ended. Your answers are
  written between calls, so one that is out has them wait ([an on or off that
  waits](checking.md#an-on-or-off-that-waits)).
- **A hook, and the module.** The two ways Claude Code runs frame-loop. Hooks run at set moments, as a turn's end, and
  the module draws the picker and the band ([its own conduct](trust.md#its-own-conduct)).
- **Crossings.** Another Claude Code plugin, which keeps what was said in a project past each cut of the context.
  frame-loop can keep a short history for it ([the history](setup.md#the-history-for-crossings)), and asks Claude for a
  line there about each finished plan ([the line](setup.md#a-line-in-crossings-for-a-finished-plan)).
