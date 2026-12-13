# Setup: what frame-loop needs, and how each part is set up

frame-loop is one Claude Code plugin. Planning and holding your word need only Python and git, and the check also needs
three programs outside the plugin: your `claude` command, Gadfly and the unified model router. This page names each,
and tells how it is set up.

---

### Install

Two commands install the plugin from its marketplace:

```sh
claude plugin marketplace add mirzahusadzic/claude-frame-loop
claude plugin install frame-loop@claude-frame-loop
```

Then start Claude Code in a git repository. `/frame-loop` shows where things stand, and `/frame-loop on` turns the check
on; it is off until you turn it on.

- **Off deletes nothing.** Turning the check off deletes nothing frame-loop kept. A project's kept readings are
  checked when you open it again with the check on, and at each prompt after, with no model call.
- <a id="n41"></a>**frame-loop needs nothing beyond the programs this page names.** It installs no packages, and opens
  no connection of its own. Every call to a model goes through your `claude` command or Gadfly.

---

### What it needs

Three programs are needed for everything, and three more for the check alone.

| Program | What frame-loop uses it for | Needed for |
| --- | --- | --- |
| Claude Code | runs frame-loop, and draws its picker | everything |
| Python 3.9 or later | every part of frame-loop | everything |
| git | snapshots of the work, and the changes between them | everything |
| the `claude` command | Claude Code run once more, apart from your session, to write the account of each change | the check |
| Gadfly 0.17.2 or later | asks the reader each question, and reads its records again | the check |
| the unified model router | serves the reader's model to Gadfly | the check |

#### Python and git

- **Python.** frame-loop uses the first `python3` on your `PATH` if it is 3.9 or later, else the first `python` if that
  is. With neither, its hooks stand aside in silence, and `/frame-loop` says it could not run.
- **Kept apart from the project.** Python runs isolated from your own Python settings and from the project's files, so
  a file of the project can never stand in for the standard library.
- **git.** frame-loop needs git on the `PATH`. Outside a git repository, or where git cannot be run, it stands aside
  and says which.

#### Your `claude` command

The `claude` command is Claude Code's own, which frame-loop runs once more, apart from your session, signed in as you
are. The account of each change is written through it by `claude-opus-5-5`, run with flags that load none of your
plugins, hooks or settings (see [trust](trust.md#n37)). Without it, a reading says the writer could not start.

#### Gadfly

Gadfly asks the reader each question frame-loop sends it, in the trials that make a reading, and reads its records again
with no call. It comes as the `gadfly` command of the `midwife` package:

```sh
uv tool install midwife
gadfly --version
```

frame-loop asks for Gadfly 0.17.2 or later, and refuses to read with an older one or one that gives no version. Its own
documentation is at <https://mirzahusadzic.github.io/gadfly/>.

#### The unified model router

Gadfly's reader reaches its model only through the unified model router, a program that runs on your machine and
answers on its loopback address, `127.0.0.1:18766`. The router holds the keys to the providers it serves, and frame-loop
neither reads nor sends them. Install it, with its keys, as its own README describes:
<https://github.com/mirzahusadzic/unified-model-router>.

What frame-loop needs of it:

- **The Luna reader.** frame-loop asks it for `openrouter/openai/gpt-6-luna` with no reasoning, and needs it to send
  the call to OpenAI's own endpoint alone, with data collection denied. Every reading uses it unless you choose Sonnet.
- **The Sonnet reader.** For Sonnet only, frame-loop asks it for `anthropic/claude-sonnet-5-5` on Anthropic's own API,
  with no reasoning and no fallback to another provider.
- **No training.** frame-loop needs it to keep its deny data policy for every call, and no question frame-loop sends
  gives consent to train on what it reads.
- **Asked once more.** Where it refuses every call for now, with a 429 or a 5xx, frame-loop waits five seconds and asks
  again, once, where the turn has time for it.

#### What a check costs

A check spends on two sides, and both are yours.

- **The writer** runs through your own `claude` command, so its calls count against your sign-in as any call of yours
  does.
- **The reader** runs through the router, so each provider bills the key the router holds for it.
- **Told before and after.** Before you approve a plan, the picker says about how many reader calls its check makes.
  After each check, the turn's line and the band tell what it spent (see [checking](checking.md#n27)).

#### Without them, and where it runs

- <a id="n42"></a>**Without the check's programs, frame-loop still holds what it can.** The picker, your ticks, the
  telling of another hand's change, path rules and commands all work as ever. Only the readings cannot run, and each
  says why and is owed to the next turn's end.
- <a id="n43"></a>**frame-loop runs on macOS and Linux.** Windows is not supported yet.

---

### The reader

The variable `FRAME_LOOP_READER`, in the environment Claude Code runs in, chooses the reader. Beside it, frame-loop
reads one other setting, `CLAUDE_RECOIL`, which keeps [the history for Crossings](#the-history-for-crossings).

| Variable | Value | The reader |
| --- | --- | --- |
| `FRAME_LOOP_READER` | unset, empty or `luna` | `luna`, the Luna reader: `openrouter/openai/gpt-6-luna`, on OpenAI's own endpoint alone |
| `FRAME_LOOP_READER` | `sonnet` | the Sonnet reader: `anthropic/claude-sonnet-5-5`, on Anthropic's own API |
| `FRAME_LOOP_READER` | any other value | none: every reading stops, with a line that names the value |

- **No reasoning.** Both read with no reasoning at all, since a reader that reasons talks itself out of a firm answer.
- **A reading counts only under the reader that made it.** Once you choose the other reader, a row that passed is not
  read until its piece is read again (see [checking](checking.md#n20)).
- **Set before Claude Code starts.** frame-loop reads the variable from the environment Claude Code started in, so
  start Claude Code again after you change it.

---

### The history for Crossings

The variable `CLAUDE_RECOIL`, in the environment Claude Code runs in, decides whether frame-loop keeps a short history
of its checks for Crossings. Set to `memory` or `ask`, each reading adds a row of ids and labels to `recoil-v1.json` in
the project's machine folder, and Crossings recalls from it by the same setting. Unset, empty or any other value keeps
nothing, and leaves what was kept before.

- **Off is off.** A run with recoil off leaves no row, so nothing it did is recalled once recoil is on again.
- **The check goes on either way.** A row that does not pass goes back to the agent with the lines it was read
  against, whatever the setting says.
- **Set before Claude Code starts.** As with the reader, start Claude Code again after you change it.

---

### Your own hand, from a terminal

The plugin's `hooks/hand.sh` is frame-loop's command line, and you can run it yourself from the project. `claude plugin
list --json` gives the plugin's folder as its `installPath`.

- **`hooks/hand.sh status`** prints the frame whole: each row the frame holds now with its state, and each check. What is retired to `.frame/retired/` is not listed.
- **`hooks/hand.sh filters on` or `off`** trusts or refuses the project's Git filters (see
  [trust](trust.md#n34)).
  Once trusted, Git filters still run at each snapshot, even with the check off.
- **`hooks/hand.sh where`** names the project's machine folder.
- **Approving and switching are the picker's and `/frame-loop`'s.** `hooks/hand.sh approve` and `switch`, which the
  band calls, write them too where you run them yourself, outside a call; frame-loop puts back a write of your ticks
  or switch that it did not make (see [trust](trust.md#n32)).
