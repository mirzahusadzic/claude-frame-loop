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

The agent is asked to restate your request as a plan before it works, and you read it and approve it in a picker
beside the prompt. At each turn's end the commands you approved run, and with the check on, each part of the work is read
against what changed. The check never approves anything: you do.

With the check off, as it is in every project until you switch it on, frame-loop calls no model and sends nothing to a
model or a router. It still runs the commands you approve and the Git filters you trust.

<p align="center">
  <a href="docs/images/cross-cut-dark.svg">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/images/cross-cut-dark.svg">
      <img src="docs/images/cross-cut-light.svg" width="830" alt="A cross-cut of the loop. Your sentence goes down as a plan you approve whole, laid out before any code. Your request is taken apart into what you asked, what was assumed and what is unknown; then come your tasks in plain words, the pieces of the work with their parts and commands, and what only you decide. A change of yours lays the plan out again. Each turn the work becomes code, and the change is told in plain lines. When a piece is done your commands run first, and with the check on, the reader, shown only those lines, checks it in fixed trials through Gadfly. What does not hold goes back to the agent in the same turn and rises to you with its reason, and a pass is a mark.">
    </picture>
  </a>
</p>
<p align="center"><em>The loop: down as your plan, round through the code, up as the check, and back to your words.</em></p>

- **A plan asked for first.** The agent is asked to lay your request out as a plan before it works: your tasks in your
  words, the pieces of work under them, and the questions only you can answer. frame-loop builds it by code, and work
  done while it waits is told as a failure ([whether a message gets a plan](docs/proposing.md#whether-a-message-gets-a-plan)).
- **Your word, approved whole.** You answer the plan's questions in the picker and approve it whole. Your approval is
  kept on your machine, never in the repository.
- **Pieces of work.** The agent says which piece its work is for, and when each is done. A piece is checked once, at
  its done, and opened again when its own lines change; only rows the frame holds now are read.
- **Commands you approve.** What only a run can show carries a command, run on your machine when its piece is done. It
  passes when it ran here and ended well.
- **The check.** With the check on, a writer tells each change in plain lines, and the reader holds each part against
  them in fixed trials.
- **Back in the same turn.** What a check finds not holding goes back to the agent in the same turn
  ([back to the agent](docs/checking.md#n22)). You read the outcome in one small block.
- **Other hands told.** A change another hand makes to the files frame-loop decides by is told, and your word is put
  back ([the record](docs/trust.md#n31)).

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
6. At the turn's end the commands you approved run. With the check on, each part of a piece done is read against an
   account of the change, then each task of yours in your own words.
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
says so. Planning in the picker needs only Python 3.9 or later and git. The check also needs your `claude`
command, Gadfly and the unified model router, and [setup](docs/setup.md#what-it-needs) tells how each is set up.

---

### Switch it on

The check is off in a project until you switch it on there. The switch is yours: only you can type it.

| Command | Does |
| --- | --- |
| `/frame-loop on` | Switches the check on for this project. |
| `/frame-loop off` | Switches it off: nothing is read, and nothing is sent to a model. |
| `/frame-loop` | Shows where things stand, and brings back a picker you closed or one that waits. |

With the check off, the picker still opens and you still approve plans. Your commands and path rules still run, but
nothing is read and no row is said to pass.

---

### What leaves your computer, and what it cannot promise

With the check off, frame-loop calls no model. With it on, the writer is sent the change and the work near it, cut of
anything that looks like a secret. The reader is sent a row's words, the account's lines and the changed files' names,
never the change itself (see [trust](docs/trust.md#what-leaves-your-machine)).

What frame-loop cannot promise:

- **A pass on a row read in the work.** The readings found the row in an account of the change. But
  nothing ran the software, and an account can be wrong or leave something out.
- **A pass on a command.** The command ran here and ended well. It says no more than what the command tests.
- **A command's reach.** A command runs from the top of the project, as you, with no sandbox around it. Where something
  it started still holds its output, frame-loop stops it with its group as best it can, and one that leaves its group
  may keep running.
- **Git filters.** Snapshots still run through git with the check off. A Git filter you trusted runs as you at each
  snapshot.
- **Secrets in other forms.** The change is screened for known forms of a secret. A password or token in a form
  frame-loop does not know, or a key split across lines or encoded, is sent with it.
- **The writer's fence.** The change reaches the writer as data between two fence lines, but no test can show that a
  model always keeps to them.
- **A wall.** An agent with a shell can write any file your user account can. frame-loop tells you of each such write
  to what it decides by, and puts your word back, but it is a record, not a wall.

---

### Status

frame-loop 0.3.6 is an alpha. It runs on macOS and Linux, and Windows is not supported yet.

The check is the newer part: it is strict, and it can fail a part the work meets. A frame file from a release before
0.3 is never read, and never written over. One frame file may hold several plans, and a finished plan, or one done
with its commands held while the check is off, is retired whole to `.frame/retired/`, kept but never read.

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

The working paper on Zenodo describes the design. The paper is under CC BY 4.0 and the code under Apache-2.0; and
Zenodo resolves the paper's DOI and the software's to the latest version of each:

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

The method, Gadfly's paper:

```bibtex
@misc{husadzic2026loadbearing,
  author    = {Husadzic, Mirza},
  title     = {When Meaning Is Load-Bearing: Testing Whether
               a Decision Rests on Its Declared Evidence},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Working paper},
  doi       = {10.5281/zenodo.23962158},
  url       = {https://doi.org/10.5281/zenodo.23962158}
}
```

---

[The words](docs/words.md) · [Setup](docs/setup.md) · [Proposing](docs/proposing.md) · [Working](docs/working.md) ·
[Checking](docs/checking.md) · [Trust](docs/trust.md) · [Known limits](docs/limits.md) ·
[Everything the tool says](docs/told.md) · [Repository guide](AGENTS.md) · [Contributing](CONTRIBUTING.md) ·
[Security](SECURITY.md) · [Apache-2.0](LICENSE)
