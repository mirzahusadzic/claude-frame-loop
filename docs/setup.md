# Setup: what frame-loop needs, and how each part is set up

frame-loop is one Claude Code plugin. Beside Claude Code it needs Python and git, and the check needs nothing more. This
page names each, and tells how it is set up.

---

### Install

Two commands install the plugin from its marketplace:

```sh
claude plugin marketplace add mirzahusadzic/claude-frame-loop
claude plugin install frame-loop@claude-frame-loop
```

Then start Claude Code in a git repository. `/frame-loop` shows where things stand, and `/frame-loop on` turns the check
on; it is off until you turn it on.

- **Off deletes nothing.** Turning the check off deletes nothing frame-loop kept. A project's kept reviews are
  checked when you open it again with the check on, and at each prompt after, with no model call.
- <a id="n41"></a>**frame-loop needs nothing beyond the programs this page names.** It installs no packages, and opens
  no connection of its own. Every call to a model goes through your `claude` command.

---

### What it needs

Three programs are needed, and nothing else has to be installed. The check runs the first of them, Claude Code, once
more.

| Program | What frame-loop uses it for |
| --- | --- |
| Claude Code | runs frame-loop, draws its picker, and makes each review through its `claude` command |
| Python 3.9 or later | every part of frame-loop |
| git | snapshots of the work, and the changes between them |

#### Python and git

- **Python.** frame-loop uses the first `python3` on your `PATH` if it is 3.9 or later, else the first `python` if that
  is. With neither, its hooks stand aside in silence, and `/frame-loop` says it could not run.
- **Kept apart from the project.** Python runs isolated from your own Python settings and from the project's files, so
  a file of the project can never stand in for the standard library.
- **git.** frame-loop needs git on the `PATH`. Outside a git repository, or where git cannot be run, it stands aside
  and says which.

#### Your `claude` command

The `claude` command is Claude Code's own. With the check on, frame-loop reviews each finished piece through it: Claude
Code run once more, apart from your session and signed in as you are. It is run with flags that load none of your
plugins, hooks or settings (see [trust](trust.md#n37)).

- **Which model reviews.** Your session's own model, at the session's own effort. So the model you choose for the work
  also reviews it, and no setting names another yet.
- **Your default model.** Where Claude Code does not name the session's model, or your sign-in does not have that model,
  your own default answers in its place.
- **Without the command,** a piece reads "not reviewed", with the reason.

#### What a check costs

The check makes one model call for each finished piece that changed code, and it spends your own Claude usage.

- **On your sign-in.** Each review runs through your own `claude` command, so its calls count against your sign-in as
  any call of yours does.
- **Two calls at most.** A call that fails, or gives no yes or no for every row, is made once more. A task above the
  pieces takes no call of its own.
- **Told after.** After each check, the turn's line and the band tell what it spent (see [checking](checking.md#n27)).
- **Nothing while it is off.** The check is off until you turn it on, and with it off no model is called.

#### Without a review, and where it runs

- <a id="n42"></a>**Where no review can be made, frame-loop still holds what it can.** The picker, your ticks, the
  telling of another hand's change, path rules and commands all work as ever. Only the review is missing, and its piece
  reads "not reviewed" with the reason, and holds nothing.
- <a id="n43"></a>**frame-loop runs on macOS and Linux.** Windows is not supported yet.

---

### The history for Crossings

The variable `CLAUDE_RECOIL`, in the environment Claude Code runs in, decides whether frame-loop keeps a short history
of its checks for Crossings. Set to `memory` or `ask`, each yes or no of a review adds a row of ids and labels to
`recoil-v1.json` in the project's machine folder, and Crossings recalls from it by the same setting. Unset, empty or any
other value keeps nothing, and leaves what was kept before.

- **Off is off.** A run with recoil off leaves no row, so nothing it did is recalled once recoil is on again.
- **The check goes on either way.** A row that does not pass goes back to the agent with the reviewer's sentence,
  whatever the setting says.
- **Set before Claude Code starts.** frame-loop reads it from the environment Claude Code started in, so
  start Claude Code again after you change it.
- **The only setting.** frame-loop reads no other variable as a setting, and one left over from an earlier release
  changes nothing.

---

### Your own hand, from a terminal

The plugin's `hooks/hand.sh` is frame-loop's command line, and you can run it yourself from the project. `claude plugin
list --json` gives the plugin's folder as its `installPath`.

- **`hooks/hand.sh status`** prints the frame whole: each row the frame holds now with its state, and each check. What is retired to `.frame/retired/` is not listed.
- **`hooks/hand.sh filters on` or `off`** trusts or refuses the project's Git filters, as your answer in the picker
  does (see [trust](trust.md#n34)).
  Once trusted, Git filters still run at each snapshot, even with the check off. Typed while a call is out, it waits in
  your terminal until the call has ended.
- **`hooks/hand.sh where`** names the project's machine folder.
- **Approving and switching are the picker's and `/frame-loop`'s.** `hooks/hand.sh approve` and `switch`, which the
  band calls, write them too where you run them yourself, outside a call; frame-loop puts back a write of your ticks
  or switch that it did not make (see [trust](trust.md#n32)).
