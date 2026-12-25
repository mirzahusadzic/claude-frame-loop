# <img src="assets/icon.svg" alt="" width="40" align="top"> frame-loop

[![CI](https://github.com/mirzahusadzic/claude-frame-loop/actions/workflows/ci.yml/badge.svg)](https://github.com/mirzahusadzic/claude-frame-loop/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24902381.svg)](https://doi.org/10.5281/zenodo.24902381)
[![Paper](https://img.shields.io/badge/paper-10.5281%2Fzenodo.24044462-blue)](https://doi.org/10.5281/zenodo.24044462)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B%20%C2%B7%20stdlib%20only-3776ab?logo=python&logoColor=white)
![macOS · Linux](https://img.shields.io/badge/platform-macOS%20%C2%B7%20Linux-lightgrey)
![alpha 0.3.6](https://img.shields.io/badge/status-alpha%200.3.6-e5a50a)

A Claude Code plugin that holds what you asked for against what was built.

<p align="center"><img src="docs/images/frame-loop.gif" alt="A recording of one plan, from the request to the checked work. Someone asks Claude to let them share a note by a link that stops working after a day and can be turned off. A plan opens beside the prompt, with five tabs: Decide, Work, Found, Checks and Lenses. They look through the tabs, tick Security and Concurrency, say yes to three tasks and press OK. Claude builds it. The review says that all three tasks passed, and the concurrency lens found that a link its owner was told is turned off can work again. Claude mends that, and the next review finds nothing."></p>

<p align="center"><em>A real session on a small made-up app, cut and sped up.</em></p>

The agent is asked to restate your request as a plan before it works, and you read it and approve it in a picker beside
the prompt. When a piece of the work is done, the commands you approved for it run at that turn's end, and with the
check on it is reviewed against its rows. The check never approves anything: you do.

With the check off, as it is in every project until you switch it on, frame-loop calls no model and sends nothing to
one. It still runs the commands you approve and the Git filters you trust.

- **A plan asked for first.** The agent is asked to lay your request out as a plan before it works: a plain row for each
  thing you asked for, the pieces of work under them, and the questions only you can answer. frame-loop builds it by
  code, and work done while it waits is told as a failure ([whether a message gets a
  plan](docs/proposing.md#whether-a-message-gets-a-plan)).
- **Your word, approved whole.** You answer the plan's questions in the picker and approve it whole. Your approval is
  kept on your machine, never in the repository.
- **Pieces of work.** The agent says which piece its work is for, and when each is done. A piece is checked once, at
  its done, and opened again when its own lines change; only rows the frame holds now are read.
- **Commands you approve.** What only a run can show carries a command, run on your machine when its piece is done. It
  passes when it ran here and ended well.
- **The check.** With the check on, one fresh call reads each finished piece's code change beside its rows, and answers
  yes or no for each, with one sentence and the changed lines it rests on. The call goes to your own Claude, or to a
  model of your router's where you have one ([who reviews](#who-reviews)).
- **Lenses.** Tick what else that review looks for as you approve a plan: security, concurrency, or what is lost when
  something fails. What a lens finds is told and fails nothing, and each lens can have a
  [reviewer of its own](docs/setup.md#a-reviewer-for-each-lens) ([lenses](docs/checking.md#lenses)).
- **Back to the agent.** What a check finds not holding goes back to the agent by itself as the check ends
  ([what goes back](docs/checking.md#n22)). You read the outcome in one small block.
- **Other hands told.** A change another hand makes to the files frame-loop decides by is told, and your approvals
  and the switch are put back ([the record](docs/trust.md#n31)).

---

### How it works

frame-loop runs inside Claude Code, which these pages call the host. You meet it in the picker, a pane of its own, in
one line above the prompt, the band, and in the `/frame-loop` command.

From your request to the block, it goes in this order:

1. You ask for work, in your own words.
2. The agent lays your request out: what you asked for, what it only assumed, and what it cannot know yet.
3. frame-loop builds the plan from that by code, and opens it in the picker.
4. You answer its questions, change what is wrong, and approve it whole.
5. The agent works, saying which piece its work is for, and when each is done.
6. At the end of a turn that finishes a piece, its commands run. With the check on, the piece is reviewed row by row,
   and a task of yours passes once every piece under it has.
7. You read the outcome in one small block, and what does not hold goes back to the agent.

[Proposing](docs/proposing.md) tells steps 1 to 4, [working](docs/working.md) step 5, and
[checking](docs/checking.md) steps 6 and 7. [Setup](docs/setup.md) tells what frame-loop needs and how each part is
set up, [trust](docs/trust.md) whose word counts and what leaves your machine, and [the words](docs/words.md) what
each of frame-loop's own words means.

---

### Install

Two commands install the plugin from its marketplace:

```sh
claude plugin marketplace add mirzahusadzic/claude-frame-loop
claude plugin install frame-loop@claude-frame-loop
```

To try a copy of this folder for one session without installing it, load it by its path:

```sh
claude --plugin-dir <a copy of this folder>
```

Start Claude Code in a git repository, since frame-loop reads the work through git; outside one it stands aside, and
says so. Beside Claude Code it needs only Python 3.9 or later and git. Until you choose another reviewer, the check runs
your own `claude` command, so it needs nothing more, as [setup](docs/setup.md#what-it-needs) tells.

---

### Switch it on

The check is off in a project until you switch it on there. The switch is yours: only you can type it.

| Command | Does |
| --- | --- |
| `/frame-loop on` | Switches the check on for this project. |
| `/frame-loop off` | Switches it off: nothing is read, and nothing is sent to a model. |
| `/frame-loop settings` | Opens a pane where you choose who reviews your rows and each lens: Opus until you do. |
| `/frame-loop again` | Lists each look a reviewer asked once per step has had, and gives one more by its name. |
| `/frame-loop` | Shows where things stand, and brings back a picker you closed or one that waits. |

With the check off, the picker still opens and you still approve plans. Your commands and path rules still run, but
nothing is read and no row is said to pass.

---

### Who reviews

Claude alone is enough: your own Claude reviews until you choose otherwise, and there is nothing else to set up. A router
is optional. It is a program of yours on this computer, and through it another company's model can review, or Claude on
an API key.

| | Your Claude sign-in | Your router |
| --- | --- | --- |
| Needs | nothing more | [a model router](docs/setup.md#a-model-router) running on this computer |
| Who can review | Opus, Sonnet, Fable or your session's own model | the models it serves, Claude's among them |
| Your code goes to | Anthropic | the provider the router sends it to |
| Who pays | your Claude sign-in | your router's account |

You can use both at once, as Claude for your rows and a router's model for one lens. With a Claude subscription, pick a
Claude model that your router runs on your API key: your subscription builds, while the reviews run on your API account
and leave your subscription's usage alone ([how, and what still counts](docs/setup.md#beside-a-claude-subscription)).

`/frame-loop settings` shows who reviews your rows and each lens, and every model you can pick. With a router, a
[recipe](docs/setup.md#recipes) fills them in for you, and nothing changes until you press Save.

<p align="center"><img src="docs/images/settings.png" width="75%" alt="The settings pane. Scope, which is your rows, is reviewed by a model of the person's router, and Security goes with it as Scope. Concurrency and Failures are each looked at by Opus, once per step. Under them stands every model to pick from, in groups by who gets the code and who pays."></p>

<p align="center"><em>The settings with a router, after the recipe for infrastructure. Without one, the list holds Claude's models
alone.</em></p>

---

### What leaves your computer, and what it cannot promise

With the check off, frame-loop calls no model. With it on, your own `claude` command sends Anthropic each finished
piece's words, its rows and its changed code, cut of anything that looks like a secret, and what it changed in documents
where you tick that. So whoever reviews sees both your rows and the change (see
[trust](docs/trust.md#what-leaves-your-machine)).

Where you choose a model of your router's instead, its provider gets that text, on your router's account. Give a lens a
reviewer of its own, and that one gets the same text too.

What frame-loop cannot promise:

- **A pass on a row read in the work.** The reviewer found that the changed lines do what the row says. But
  nothing ran the software, and a reviewer can be wrong or miss what depends on other files.
- **A pass on a command.** The command ran here and ended well. It says no more than what the command tests.
- **A command's reach.** A command runs from the top of the project, as you, with no sandbox around it. Where something
  it started still holds its output, frame-loop stops it with its group as best it can, and one that leaves its group
  may keep running.
- **Git filters.** Snapshots still run through git with the check off. A Git filter you trusted runs as you at each
  snapshot.
- **Secrets in other forms.** The change is screened for known forms of a secret. A password or token in a form
  frame-loop does not know, or a key split across lines or encoded, is sent with it.
- **Text in the change.** The reviewer is told to read the change as data and to follow nothing in it. No test can
  show that a model always keeps to that.
- **A wall.** An agent with a shell can write any file your user account can. frame-loop tells you of a write
  to what is yours and the agent of any other, and puts your approvals and the switch back. It is a record, not a wall.

---

### Status

frame-loop 0.3.6 is an alpha. It runs on macOS and Linux, and Windows is not supported yet.

The check is the newer part: it is one model's answer, and it can pass or fail a row wrongly. A frame file from a
release before 0.3 is never read, and never written over. One frame file may hold several plans, and a finished plan, or
one done with its commands held while the check is off, is retired whole to `.frame/retired/`, kept but never read.

---

### Develop

The tests use stand-ins and temporary homes alone. They need no network and no model, and the module's plain tests
need Node 22.18 or later.

The first three run the suite, forwards and backwards, and the module's plain tests. The next two run the module under
the host's own test kit and check the manifest. The last makes, from the code, the page of everything the tool says:

```sh
python3 tests/run.py
python3 tests/run.py reverse
node --import ./tests/node/resolve.mjs --test 'tests/node/*.spec.ts'
claude plugin test .
claude plugin validate . --strict --profile directory
python3 scripts/told.py > docs/told.md
```

The lint and the format are Ruff's, and the last line measures branch coverage of the Python, held to 100%:

```sh
uvx ruff@0.17.4 check .
uvx ruff@0.17.4 format --check .
sh scripts/coverage.sh
```

The pages for people, this README and `docs/`, say what frame-loop promises and why. The guide, `AGENTS.md`, is for
working on the code: the rules every change keeps, the commands, where the code is, and what is easy to get wrong.

---

### Cite

The working paper on Zenodo describes the design up to 0.3.6, with the check as it was then. The paper is under
CC BY 4.0 and the code under Apache-2.0. Zenodo resolves the paper's DOI and the software's to the latest of each:

```bibtex
@misc{husadzic2026holdingthread,
  author    = {Husadzic, Mirza},
  title     = {Holding the Thread: An Open Frame for Checking
               an Agent's Work Against the Person's Own Words},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Working paper},
  doi       = {10.5281/zenodo.24044462},
  url       = {https://doi.org/10.5281/zenodo.24044462}
}
```

The software:

```bibtex
@software{husadzic2026frameloop,
  author    = {Husadzic, Mirza},
  title     = {frame-loop},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24902381},
  url       = {https://doi.org/10.5281/zenodo.24902381}
}
```

---

[The words](docs/words.md) · [Setup](docs/setup.md) · [Proposing](docs/proposing.md) · [Working](docs/working.md) ·
[Checking](docs/checking.md) · [Trust](docs/trust.md) · [Known limits](docs/limits.md) ·
[Everything the tool says](docs/told.md) · [Repository guide](AGENTS.md) · [Contributing](CONTRIBUTING.md) ·
[Security](SECURITY.md) · [Apache-2.0](LICENSE)
