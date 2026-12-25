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
  of work under it has passed, or by a check of its own where it has one ([a task above its pieces](checking.md#n21)).
- **A piece.** A step of the work, under the task it serves. It is checked once, when the agent declares it done
  ([a piece checked once](checking.md#n17)).
- **A part.** One thing a piece makes so: one thing a person using or running the software could then see, or one thing
  a page then tells. The review answers yes or no for each part on its own ([how to read a
  row](proposing.md#how-to-read-a-row)).
- **Stays open.** A part that cannot be checked in one go. It never passes, so its task stays open until a plan proposed
  again lays it out as rows that can each be checked ([how a plan is built](proposing.md#how-a-plan-is-built)).
- **A risk.** Something nothing here can settle, which you take on by approving. A piece of risks alone, with no
  command, is closed by you as you approve the plan
  ([when the check finds a mismatch](proposing.md#closed-as-it-stands)).
- **Extra.** Work that rests on nothing you asked for, asked of you with «Keep it?» before you approve. It never
  becomes a task of yours ([tasks written for you](proposing.md#n4)).
- **Layer and status.** Two labels the agent gives each thing: its layer, the kind of thing it is, as `architecture`,
  and its status, how it stands, as `established`; the picker shows neither. They decide no row's state, but they are
  part of what you tick, so a change to one by another hand unticks its row.

---

### Checks

How the work is held to the plan, and who tells what.

#### What holds the work

What can show that a piece does what its rows say.

- **A check.** What holds the work to a plan: a command, a rule that paths stay untouched, or a contract. A row read in
  the work is checked by the review instead ([in order](checking.md#in-order)).
- **A command.** A check that runs on your machine, as you, when its piece is declared done. It holds only by ending
  well, with exit 0 ([a command holds only by running](checking.md#n15)).
- **A path rule.** A rule that some paths stay untouched, held against every change, whichever piece the work was for
  ([path rules](checking.md#n16)).
- **A contract.** A command that joins a step whose work other steps use to those steps. It runs as any piece it joins
  is done, and where it fails, the pieces across it are open again until it holds ([what runs](checking.md#what-runs)).

#### The review and who makes it

Who reads the work, by which way, and what else they look for.

- **The review.** A fresh call to a model for each finished piece, with the check on, and one more for each other
  reviewer you gave a lens. It reads the piece's
  code change beside its rows, and answers yes or no for each ([the review](checking.md#the-review)).
- **The reviewer.** The model that makes the review, seeing nothing of the conversation: Opus until you choose another
  ([who reviews](setup.md#who-reviews)).
- **Your Claude sign-in.** The way a review goes until you choose otherwise: through your own `claude` command, to
  Anthropic, and counted as any call of yours is ([your sign-in](setup.md#your-claude-sign-in)).
- **Your router.** The other way a review can go, and optional. It is a program of yours on this computer that sends the
  review to another company's model, or to Claude on an API key ([a model router](setup.md#a-model-router)).
- **A lens.** One thing a review looks for in a piece's change, ticked by you as you approve a plan: Scope, which is
  your plan's own rows, Security, Concurrency or Failures ([lenses](checking.md#lenses)).
- **A finding.** The fault a lens beside Scope tells of, one at most for a piece, with the lines it rests on. It fails
  nothing, and one in a document is a design finding ([documents](checking.md#documents-for-the-lenses)).
- **Once per step.** How often a lens's own reviewer may be asked: one look at each piece, and never at its mend
  ([one look](checking.md#a-reviewer-asked-once-per-step)).
- **A recipe.** A set of reviewers the settings pane fills in for you, to change and save or not
  ([recipes](setup.md#recipes)).

#### How work is told

What a row or a piece reads where it neither passed nor failed, and where you see it.

- **Not reviewed.** No review could be made of a piece, and the reason says why. It is never a pass and it holds
  nothing, and the piece's next done reviews it again
  ([each case](checking.md#when-a-check-cannot-run-or-is-switched-off)).
- **Not read.** The review had no time or was cut short, or the check was off. A later turn's end with the check on
  makes it ([when a check cannot run](checking.md#n24)).
- **Open again.** A piece already done whose own work, beyond its tests and documents, a later change touched. It is
  checked again once it is declared done again ([a piece's own lines](working.md#n13)).
- **The band.** The one line above the prompt, where frame-loop shows only what bears value
  ([the band](checking.md#the-band)).
