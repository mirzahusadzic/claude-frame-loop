# <img src="assets/icon.svg" alt="" width="40" align="top"> frame-loop

[![CI](https://github.com/mirzahusadzic/claude-frame-loop/actions/workflows/ci.yml/badge.svg)](https://github.com/mirzahusadzic/claude-frame-loop/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24902381.svg)](https://doi.org/10.5281/zenodo.24902381)
[![Paper](https://img.shields.io/badge/paper-10.5281%2Fzenodo.24044462-blue)](https://doi.org/10.5281/zenodo.24044462)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B%20%C2%B7%20stdlib%20only-3776ab?logo=python&logoColor=white)
![macOS · Linux](https://img.shields.io/badge/platform-macOS%20%C2%B7%20Linux-lightgrey)
![beta 0.4.0](https://img.shields.io/badge/status-beta%200.4.0-e5a50a)

A Claude Code plugin that holds what you asked for against what was built.

<p align="center"><img src="docs/images/frame-loop.gif" alt="A recording of one plan, from the request to the checked work. Someone asks Claude to let them share a note by a link that stops working after a day and can be turned off. A plan opens beside the prompt, with four tabs: Decide, Work, Checks and Lenses. They look at the work, the checks and the lenses, which Opus 5.6 reviews, and tick Security and Concurrency. They mark the first task no and take that back, say yes to a question and to a risk, and press OK. Claude builds it. The review says that all three tasks passed, and the concurrency lens found a fault. Where two requests overlap, a link that was turned off can work again, or a new one can be lost. Claude mends it, and the next review finds nothing."></p>

<p align="center"><em>A real session on a small made-up app, cut and sped up.</em></p>

The agent is asked to restate your request as a plan before it works, and you read it and approve it in a picker beside
the prompt. When a piece of the work is done, the commands you approved for it run, and a fresh reviewer reads its
change against your plan. The review is off until you switch the check on, and until then frame-loop calls no model.

- **A plan in plain rows.** You see what you asked for, the pieces of work under it, and the questions only you can
  answer.
- **Commands you approve.** What only a run can show is checked by a command, which passes when it ran here and ended
  well.
- **One review a piece.** A reviewer that saw nothing of the conversation says yes or no to each row, with the changed
  lines it rests on.
- **Lenses.** The same review can also look for faults in security, concurrency and failures, and [what it
  finds](docs/checking.md#lenses) is told and fails nothing.
- **Back to the agent.** What does not hold, or goes beyond what you approved, [goes back to the
  agent](docs/checking.md#n22) by itself, twice at most, and what it cannot clear the picker asks you.

---

### How it works

frame-loop runs inside Claude Code. You meet it in the picker, in one line above the prompt, and in the `/frame-loop`
command.

1. You ask for work, and the agent lays your request out as a plan.
2. You answer the plan's questions, change what is wrong, and approve it whole.
3. The agent works, saying which piece its work is for, and when each is done.
4. At the end of a turn that finishes a piece, its commands run and its change is reviewed. As the plan ends, a last
   review holds each task, in the words you approved, against all the plan's changes, and looks for anything beyond them.

[Proposing](docs/proposing.md) tells steps 1 and 2, [working](docs/working.md) step 3, and
[checking](docs/checking.md) step 4. [Setup](docs/setup.md) tells what frame-loop needs, [trust](docs/trust.md) whose
word counts, and [the words](docs/words.md) what each of its own words means.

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
nothing is read and no new row passes.

---

### Who reviews

Claude alone is enough: your own Claude reviews until you choose otherwise, and there is nothing else to set up. A
router is optional. It is a program of yours on this computer, and through it another company's model can review, or
Claude on an API key.

| | Your Claude sign-in | Your router |
| --- | --- | --- |
| Needs | nothing more | [a model router](docs/setup.md#a-model-router) running on this computer |
| Who can review | Opus, Sonnet, Fable or your session's own model | the models it serves, Claude's among them |
| Your code goes to | Anthropic | the provider the router sends it to |
| Who is billed | your Claude sign-in | your router's account |

You can use both at once, as Claude for your rows and a router's model for one lens. With a Claude subscription, pick a
Claude model that your router runs on your API key. Your subscription builds, while the reviews run on your API account
and leave your subscription's usage alone ([how, and what still counts](docs/setup.md#beside-a-claude-subscription)).

`/frame-loop settings` opens a pane with a tab for each lens, where you pick who reviews it. Your plan's own rows are
under Scope. With a router, a [recipe](docs/setup.md#recipes) from the last tab fills in every tab for you, and nothing
changes until you press Save.

<p align="center"><img src="docs/images/settings.gif" alt="A recording of the settings, tab by tab. Scope is reviewed by Opus 5.6 at medium effort, new plans start with documents off, and Security, Concurrency and Failures share its reviewer. The tab Recipes lists five, and the one for infrastructure is picked. Scope then goes to a model of the person's router, and Concurrency and Failures to Opus 5.6, once per step. The lists of how often a lens reviews, and of its limits, open in turn. Last, three changes are saved, and the new reviewers are named."></p>

<p align="center"><em>Every tab of the settings, with a router, and the recipe for infrastructure.</em></p>

---

### What leaves your computer, and what it cannot promise

With the check off, nothing is sent to a model. With it on, a reviewer gets each finished piece: its words, its rows and
its changed code, cut of what looks like a secret. Documents go only where you tick that.

The reviewer is reached through your own `claude` command, at Anthropic, or at the provider of the model you chose
instead. [Trust](docs/trust.md#what-leaves-your-machine) tells what is sent, what never is, and to whom.

What frame-loop cannot promise:

- **That a pass is right.** A reviewer reads the change, and nothing ran the software, so its yes can be wrong. A
  command says no more than what it tests.
- **That a command is harmless.** It runs from the top of the project, as you, with no sandbox around it. So does a Git
  filter you trust, with the check off too.
- **That nothing else touches its files.** An agent with a shell can write any file you can. frame-loop tells of it and
  puts your approvals back: it keeps [a record](docs/trust.md#n31), not a wall.

---

### Status

frame-loop 0.4.0 is a beta. It runs on macOS and Linux, and Windows is not supported yet. [Known
limits](docs/limits.md) tells where it has been tried and what it cannot hold.

---

### Develop

The tests need no network and no model, and one command runs the suite:

```sh
python3 tests/run.py
```

The [repository guide](AGENTS.md) has the other commands, the rules every change keeps, and where the code is.

---

### Cite

The working paper on Zenodo describes the design as of 0.3.0, and the check has changed since. The paper is under CC BY
4.0 and the code under Apache-2.0. Zenodo resolves the paper's DOI and the software's to the latest of each:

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
