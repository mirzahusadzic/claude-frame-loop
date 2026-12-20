# Repository guide

This file is for the maintainers and agents who change frame-loop: the rules every change keeps, the commands, what must stay true and the code that keeps it, where the code is, and what is easy to get wrong. People read the [README](README.md) and `docs/`, which say what the tool promises; this file ties those promises to the code, and holds the contracts with programs outside it and the formats it keeps. Keep the code no bigger than the idea, with plain words and small functions.

The pages and this file together are meant to be enough to build the tool again: the pages fix what a person meets, and this file the parts, their contracts, the formats on disk and the rules between them. An entry stays here only where it protects something it names: a promise of the pages, a contract, or a failure it prevents. What was once decided and kept for no other reason goes to its commit or a release's notes, and an entry whose ground is not yet found waits under [Not yet justified](#not-yet-justified).

---

### Standing rules

These hold for every change.

| Rule | Detail |
| --- | --- |
| Standard library | Python 3.9 or later, nothing installed; the band is TypeScript the host loads, with no package. `host.py` alone branches on the system, and no module imports Gadfly's `midwife`: frame-loop runs the `gadfly` command. No module opens a connection, so every model is reached through the `claude` or `gadfly` program it runs ([nothing beyond them](docs/setup.md#n41)). |
| Every system | macOS and Linux keep their POSIX forms; Windows uses its account profile, byte locks, reparse-point-safe handles, ACLs and system tools. The pages promise macOS and Linux alone, as the pipeline runs on no Windows ([where it runs](docs/setup.md#n43)). |
| House rules | Ruff 0.17.4 reads the Python as 3.9, with lines at 120 and `E`, `W`, `F`, `I` and `B` selected (`ruff.toml`). Branch coverage of `frameloop/` stays at 100%, the hooks' own processes included (`.coveragerc`). |
| No settings | No name of the environment is read as a setting but four: `machine.PIN`, `machine.IN_HOOK`, `FRAME_LOOP_READER` in `reading.chosen`, and `CLAUDE_RECOIL` in `history.keeping`, and the host's `CLAUDE_PROJECT_DIR` is read as its contract (`hooks._host_project`). The rest passes to Git children as it is, less Git's pointer names (`work._git_env`). |
| One module of words | Every sentence the session or the person meets is made in `frameloop/words.py`, and the band's fixed words are in `hooks/band/labels.ts`. `scripts/told.py` makes `docs/told.md` from both, and `tests/test_words.py` holds their count under `SENTENCES_BOUND`, which only the person moves. |
| Plain words | What the person reads keeps the words of [What the person reads](#what-the-person-reads); code, frame files and state names keep their own. |
| Nothing by colour alone | Every state is told by its words and glyphs, and a test reads the picker with every tone taken away (`view.plain`). |
| A hook never breaks the session | A hook catches every error and says `words.failed` (`hooks.main`, [never breaks your session](docs/trust.md#n40)); with no Python 3.9, `hooks/run.sh` stands aside in silence. |
| The person's own hand | Ticks, the switch and filter trust are written only through `hooks/hand.sh`, at the person's press or typed command; no hook calls the writers. |
| Deletes | The tool deletes only files it named itself in the machine folder, and nothing recursive, in code or in tests; an approval deletes its own journal once the watch seals it, or recovery finds it cannot finish or was not sealed. |
| No write through a link | Every folder on the way is held open while it is used, so a folder swapped for a link is not followed. |
| No model in a test | `tests/bin` holds a `claude` and a `gadfly` that call nothing. |
| One rule for a reading | Every reader of the readings goes through `reading.stands`, over the plans the frame still names (`machine.readings`, `account.current`). |
| Tests stay home | Tests write only into temporary folders, this repository and a home pinned by `tests/pinned_home.py`. |
| A test with every change | A change in behaviour comes with a test that fails on the old code and passes after. |
| Commits | One concern a commit, said in plain words, its subject at most 72 characters. No names of people or sessions, no dates, no clock times. |
| Docs | Who reads which page, and how a page is written and checked, are in [Docs](#docs). |

---

### Commands

Each runs from the top of the repository. On Windows, Git Bash runs the two `.sh` launchers, and each `python3` below may be run as `py -3` or `python`.

```sh
python3 tests/run.py
python3 tests/run.py reverse
python3 tests/test_<name>.py
python3 -m unittest tests/test_<name>.py
node --import ./tests/node/resolve.mjs --test 'tests/node/*.spec.ts'
claude plugin test .
python3 tests/journey.py <journey>
python3 tests/journey.py --write
python3 tests/test_git_once.py --write
python3 tests/test_contract.py --write
python3 scripts/told.py > docs/told.md
python3 scripts/make-light.py docs/images/cross-cut-dark.svg docs/images/cross-cut-light.svg
python3 scripts/frame_schema.py <frame.schema.json> <frame>...
python3 scripts/with_gadfly.py
python3 scripts/accounts.py <project folder>
claude plugin validate . --strict --profile directory
uvx ruff@0.17.4 check .
uvx ruff@0.17.4 format --check .
sh scripts/coverage.sh
hooks/hand.sh status
```

| Command | Notes |
| --- | --- |
| `python3 tests/run.py` | The whole suite in its own order; `reverse` runs it backwards. |
| `python3 tests/test_<name>.py` | One file alone, which pins the home itself; `python3 -m unittest` runs it the same way, as `tests/__init__.py` puts the folder on the path. |
| `node … 'tests/node/*.spec.ts'` | The band's plain tests: its functions under Node 22.18 or later, with no host. |
| `claude plugin test .` | The band's shell, `tests/band.test.tsx`, under the host's own kit, and its half of each journey, `tests/journeys.test.tsx`. |
| `python3 tests/journey.py` | Walks one journey through the real hooks and command line and prints what they show, as a storyboard would say it. With `--write`, makes the journeys' record again after any change to what the person sees. |
| `python3 tests/test_git_once.py --write` | Makes the golden files of `tests/git-once/` again from the records, only after a change meant to move what the chain, the pieces or the person's lines give. |
| `python3 tests/test_contract.py --write` | Writes `contract/MANIFEST` again, only after a change to the shared cases, with `contract/VERSION` raised. |
| `python3 scripts/told.py > docs/told.md` | Makes the page again after any change to `words.py` or `labels.ts`. |
| `python3 scripts/make-light.py docs/images/cross-cut-dark.svg docs/images/cross-cut-light.svg` | Makes the README's light drawing from the dark one, the drawing that is drawn, after any change to it. |
| `python3 scripts/frame_schema.py` | Checks frames against Gadfly's `midwife/frame.schema.json` with no `jsonschema`, and refuses a keyword it does not read. Run it on the frames a real run leaves in `runs/`. |
| `python3 scripts/with_gadfly.py` | Checks every kind of frame the tool sends with the installed Gadfly's `check-frame` and `plan`. It calls no model, and needs `gadfly` on the path. |
| `python3 scripts/accounts.py` | Each current account kept for a project: its two trees in short, the lines it kept and dropped, and each dropped line's fault. It calls no model and writes nothing. |
| `claude plugin validate . --strict --profile directory` | Checks the manifest, the hooks and the band's module, and fails on a warning. |
| `uvx ruff@0.17.4 …` | The lint and the format check, at the version `ruff.toml` is written for. |
| `sh scripts/coverage.sh` | Branch coverage of `frameloop/` under the whole suite, held to `fail_under = 100`. It installs coverage in a venv of its own under `tests/.work/`, and needs `uv`. |
| `hooks/hand.sh` | The command line's verbs, as [the band's contract](#the-bands-contract) gives them. Run it from the project: it puts this folder on Python's path itself. |

---

### Design invariants

What must stay true, with the code that keeps it. A part whose lead names a page keeps what that page promises; a part that names none keeps a rule the pages do not tell yet.

#### What a person is shown

The plan is the document, and what the person sees and what the session is told are two views of it: a view never shows another view's text. The person's view holds what they approved and what they can act on, and the session's may say more. Every line of the person's follows [clig.dev](https://clig.dev).

- **Say just enough.** A success is one short line, and a turn's end with nothing to say prints nothing.
- **A change of state says the new state,** as «The check is on.» (`words.switched`).
- **The state and its cause.** `/frame-loop` and the band show where things stand, and a task's row says its state and cause, never advice: one no piece rests on says `words.BLOCK_NO_PIECE`. With no plan `/frame-loop` says to ask for work (`line.ts`'s `noPlanText`); the status tells each task as the block does (`hooks._task_rows`).
- **An error says what went wrong and what to do,** the fix last, in the one fault shape (`words.FAULT`). A fault with nothing the person can do goes to the session alone (`hooks.Aside`).
- **Nothing only a developer understands.** Pieces, parts, trials and accounts stand under `d`, and no line names a file of the tool's own.
- **A long task shows progress,** a spinner with a count that moves (`words.NOW_CALLS`), and the way out is on screen, as `esc close`.
- **One word for one thing.** The person meets five nouns: plan, task, command, the check and reader calls.
- **A row they cannot read is refused** by the form (`ledger._readable`), and the reader is given the check's words, never shaping the row's (`reading.read_words`).
- **Two views, never mixed.** A stop's reason is the person's block alone, the band and its alerts are drawn from the person's lines, and a row's words are theirs while the reader is given its check's.
- **Keys that act.** The picker's last line holds only the keys that act at the cursor, and with the pane holding the keys they fit one row of 81 columns. Without the keys and with words in the prompt, it first says what enter sends and how to reach the keys, and may take a second row, each piece whole (`view.footPieces`).

#### The parts and how they talk

frame-loop is three programs the host starts and two it calls, around one folder of its own on the machine. They talk through files and the JSON a command answers, never through a shared process.

- **The hooks.** `hooks/run.sh` starts `frameloop.hooks.main` in isolated Python, one function a hook event. They snapshot the work, keep the watch, run and judge the pieces declared done, and write the band's line.
- **The band.** `hooks/band.tsx` is the hooks module the host loads: the picker, the line above the prompt, `/frame-loop`, and the `propose`, `amend` and `withdraw` tools. Every write it makes goes through `hooks/hand.sh`.
- **The command line.** `frameloop/__main__.py`, started by `hooks/hand.sh` without the hook's mark, keeps proposals and writes what the person approved, answering in JSON. In a session the band is its only caller.
- **The files.** All but the frame files lie in the machine folder, `~/.frame/loop/claude/<name>-<hash16>/` (`machine.py`); the frame file lies in the project's `.frame/`, a retired plan lies in `.frame/retired/`, and the person's word in the host's store.
- **Git.** Each snapshot is committed into a git store of the tool's own beside the project's (`work.py`), and a piece's work is read back from that chain alone.
- **The writer.** `account.py` asks the person's own `claude -p` to tell a change, holds its lines to a form in code, and keeps them under the plan's own folder of accounts (`account._name`).
- **Gadfly.** `reading.py` runs the `gadfly` command on a frame it writes, which asks the reader through the router on this machine and keeps every record to read again with no call, each plan's under its own `readings/<digest>.jsonl` (`machine.keep_reading`).
- **The watch.** Each hook event and each write of the command line is held against `watch.json`, so a change to a file the tool decides by is told with whose hand made it (`watch.py`).

#### What the person reads

These keep what [the block](docs/checking.md#n23) and [inert text](docs/trust.md#n39) promise of the screen. What the tool shows and says follows clig.dev, as [what a person is shown](#what-a-person-is-shown) sets out, so a person, a script and another model read it alike, and `tests/test_words.py` holds the words.

| Say | Not |
| --- | --- |
| passed | fulfilled |
| missing | a gap |
| not sure | a doubt |
| not seen | silent |
| not read | not checked |
| open again | changed since its last check |
| extra | not asked for |
| what changed | the account of the work |
| the check | the reading |
| checked | examined |
| closed by you | put to rest |

- **One word a state** in the block, the turn's line, the status and the band alike, with why after the row's words (`words.AS_WHY`).
- **One shape a fault.** Every fault and refusal reads «frame-loop: <thing> · <reason>» (`words.FAULT`), declared whole in `words.FAULTS`, which `tests/test_faults.py` holds to the shape. A turn's end tells its faults last (`hooks._turn_faults`).
- **One colon a line.** No line the tool prints holds more than one colon, outside code spans, «quoted words» and slots (`tests/test_one_colon.py`). A piece set inside a line takes no colon and no dot of its own, and the writer's and reader's prompts stand apart, as a change to them asks every account and reading again.
- **"Claim" never reaches the person.** The picker says "row", and a count needs no noun.
- **Spend and time, one rule each:** `words.tokens` with `line.ts`'s `tokensShort`, and `words.duration` with `view.ts`'s `duration`.
- **The session's own channel.** What the session alone needs goes as context, or in a tool's result the band hides from the transcript; else one plain line serves both.
- **A new key,** or a new meaning for a known one, says why no known pattern fits.

#### Lengths and cuts

Four rules hold for every length, width and cut the tool makes. The screen's standard tells people the first three: their own words are never cut (1), the tool's own are shortened only where they cannot fit (2), and a failure is never cut (3).

- **A width from the screen (4)** where the code can know it; where it cannot, the state comes first and free text after it wraps by itself.
- **The block** (`words.pieces_block`) knows no width: its state first, each task's or row's words whole, nothing padded after.
- **The picker** is the pane's `bodyColumns` wide, at most `view.MAX_WIDTH`, and all in it wraps under its own first word. `view.fit` windows a long list, counting what is out of view (2), the cursor's row first where one fits.
- **Measured in cells.** Every width, pad, cut and wrap of the picker, and the block's column of states, counts a terminal's cells by one table on both sides (`cells.ts`, `frameloop/cells.py`), never `.length` or `len`. A wide character or emoji takes two, a cut falls between whole characters, and a row's `ledger.ROW_CHARS` still counts characters.
- **The band** is cut at its end by the host: a warning wraps (3), a row to each of its lines (`view.shownLines`), and every other line puts its state and counts before any quoted words (2).
- **A list stops at five** in a line the person reads (`words.listed`, `words.SHOWN`), and so do the rows not as ticked. A line the session alone reads may keep the whole list.
- **What a row was read against** goes to the session alone, cut past `reading.HINT_LINES` with how many more: an account's median length on this machine is told whole, and a page told whole is cut.
- **The request, cut by the person's choice.** Against rule 1, it keeps their newest messages and folds a long paste to one line (`frameloop.requestOf`, `folded`), a bound the person chose, and says what was left out.
- **Found's files** take at most a third of the picker's width, a path cut from the left at a slash, several as the first and «+N» (`view.filesIn`); `d` shows them whole (2).
- **A new length, width or cut** names the rule that allows it, in a comment beside it and in this list.

#### The person's word and their own hand

These keep [your ticks and your switch](docs/trust.md#n29) and [your word put back](docs/trust.md#n32): only the person's own press or typed command approves, switches or trusts a filter.

- **The writers,** `proposal.tick`, `machine.approve`, `machine.set_switch` and `machine.set_filters`, are called by the command line alone, and each write is recorded in the watch (`watch.hand`).
- **Where they refuse.** `approve`, `switch` and `filters` refuse inside a hook, which marks every command it runs with `FRAME_LOOP_IN_HOOK`, and while a call is out, looked for again under the watch's lock (`watch.hand` with `strict`). A check's command is a call out while it runs (`watch.commanding`), so one that takes the mark out of what it starts writes nothing either.
- **A call let go.** A call whose later hook never comes is let go as its turn ends, or after `watch.CALL_SECONDS` for an agent's (`watch.AGENTS`).
- **The word.** The band keeps the text of `approved.json` and the switch under `word:<folder>` in the host's store, as `approve` and `switch` answer it. It looks as a session starts, at each prompt, before each turn's end hook and as each main turn completes.
- **A look** waits for any write of the band's own under way (`band.tsx`'s `inTurn`), then puts back each copy that differs from the word, never the watch's record, and tells which (`words.restored`). The record heals only through a hook's recorded hand, the band's look, or an anchor the watch can still check.
- **A look the lock refuses,** as a hook's write holds it a moment, is asked again `LOOK_TRIES` times, `LOOK_WAIT` apart (`band.tsx`, the `look` verb's `locked`). One still refused tells no one, as the next look puts back what it would.
- **A first look** takes the copies as the word only where the digests under `kept-digests:<folder>` are theirs; else the word is nothing, and the copies are emptied.
- **A word no longer read** is set aside (`words.WORD_SET_ASIDE`), and the band takes one afresh as a first look does.
- **A frame of a release before 0.3** (`claims.earlier`) is kept beside the first plan the person approves (`machine.keep_aside`, `claims.EARLIER_ASIDE`): a second name through the held folder, never over a file there, nothing deleted, and told in the approval's answer. Any other frame left out is still refused, so an agent cannot break a frame to have the person's press retire its rows.
- **What the watch tells whom.** Each change it finds is told to the session, and one to what is the person's own (`words.OWN_THINGS`, the watch) to them too, in their words with what to do. A record of the tool's, a proposal or a frame file goes to the session alone (`hooks.Aside`), and a file only an older release watched is no change (`watch.FRAME_FILE`, `machine.watched`).

#### What counts as the person's

These keep [only what you ticked is run](docs/checking.md#n14): the watch decides which writes count as the person's, and the band undoes the rest.

- **What counts is what the watch took** from the person's own writer, with no call out, at the next prompt or session start (`watch.trust`, `__main__.check_on`). A write made while a call was out never counts.
- **A tick written in a turn** by another hand is gone before that turn's end reads it, and a hold's command runs only on a tick taken at the session's last prompt. Its tick is read again right before it runs (`hold.done`, given `ticked`).
- **What a turn's end tells** after its reading takes the watch again (`watch.trust`). So an approval made in the picker while the check ran is the person's in that block; what ran before it ran on what the prompt took.
- **Where a forgery still counts.** Written between the band's look and the hook's read; where no band runs; or where the host's own store file is written too.
- **Off by default.** A switch absent or not read as `on` is off, and so is filter trust (`machine.SWITCH_TEXT`).
- **A plan retired by either tool** is retired here too: the rows and holds of each plan beside the frame under `claims.RETIRED` leave the sets drift is read against, at a turn's end and at an approval alike (`claims.retired_rows`, `approval.less_retired`). While every plan of the root waits apart, no work is told outside the plan, nor counted by the band or the status (`hooks._all_apart`, `hooks._holes`).
- **A plan approved elsewhere.** A plan of the root the approval record names nowhere, by a row's words in its set or a tick, waits apart (`approval.unnamed`, `hooks._apart`), and no approval here takes it into its set. Every reader sees the tree without it, so it is not counted, finished or in the way of ready, and `words.APPROVED_APART` tells it once as a standing fault.

#### What leaves the machine

These keep [what leaves the machine](docs/trust.md#what-leaves-your-machine), [what is cut](docs/trust.md#n36), [the writer with nothing loaded](docs/trust.md#n37), [the reader training on nothing](docs/trust.md#n38) and [what is kept](docs/checking.md#n20). Each model is sent only what its job needs, so no one of them says both what changed and whether it meets a row.

- **The writer** is sent the cut change, never the person's rows (`account.make`), and runs as their `claude -p` in `writer/`, where every hook stands aside, with no tools, servers, settings or saved session (`account._write`).
- **The reader** of a part or a task is sent its words, the account's lines and the changed files' names, never the change (`reading.read`).
- **The cut comes first.** `screen.cut` takes out each stretch holding a known secret, `screen.secret_in` sends nothing where one remains, and Gadfly withholds the same patterns (`screen.withheld`).
- **With the check off** nothing is sent to a model or a router (`__main__.check_on`), but snapshots still run through git.
- **The reader chosen.** `reading.chosen` alone reads `FRAME_LOOP_READER`, Luna unless it names Sonnet, neither training on what it is sent, and both with reasoning none, since a reader that reasons talks itself out of a firm answer.
- **The reader by name** is passed into isolated Python by `hooks/run.sh` and named in a frame's battery, so a kept reading counts only under the reader chosen now (`reading._of`).
- **No write through a link.** Every folder on the way is held open as a descriptor (`host.open_folder`); on Windows a link, junction or reparse point raises `machine.Linked`, and the writer refuses whole.
- **The machine's own folder.** The home comes from the account (`host.home`), never from `HOME`, and the older releases' `~/.frame/claude` is neither read nor written.

#### The frame file

These keep [the frame files](docs/trust.md#n30): what the person approved lies in the project as plain JSON, and their approval of it lies on the machine alone.

- **Where it lies.** One file, the root's `.frame/frame.json` of version 2 (`claims.PIECES`), written in its canonical text with its bound measured on it (`claims.canonical`), holds every plan: its keys `claims.KEYS` and maybe `found` (`claims.FOUND`). The `.frame` folder is in no snapshot, so a change to the rows is never work.
- **Marked by its plan.** Each row, hold and found item carries `plan`, the plan that wrote it (`claims.plan_of`), absent for the joined plan. A finished plan is retired beside the frame under `claims.RETIRED` (`proposal._left_texts`); a plan laid out again leaves only what it drops under a task it lays out again (`proposal._omitted`), and nothing left is read or deleted.
- **A row** holds `words`, `of`, `narrows`, `owner`, `step`, `predicts` (`fulfilled` or `open`) and `state` (`open` or `rest`), with `ground` and `whose` (`person`) where closed and its `ledger` labels (`claims.check_claim`). A piece is a row of its work whose `narrows` is null, with the rows that narrow it.
- **A task** is a row owned by `parts` with `narrows` null: a commitment the person declared, above the pieces.
- **A hold** holds `words` and a `command` naming its `piece`, or `untouched`, a path rule; a contract names the pieces it joins, each in its own plan (`claims.check_hold`, `claims._unpieced`).
- **A path rule's paths** are written from the top of the project, never absolute nor climbing out with `..`. A pattern with `.` or empty steps, or `\\`, is read in git's one form so it can meet a path (`claims.path_pattern`, `hold._untouched`).
- **Found items** are never read and in no tick; an id twice anywhere is a fault, and every rest names an id in its own plan (`claims._unpieced`).
- **Known by place, words and plan.** A row's id is the digest of its place, words and plan (`claims.row_id`, `claims.plan_of`); the joined plan keeps no `plan` key and its old id (`claims.claim_id`). A step's digest covers its reversal (`claims.step_digest`).
- **What a tick covers:** the whole row with its labels and the version, or the whole hold (`claims.ticks`), so a state another hand sets, or a version set back, ticks nothing.
- **Left out whole.** A file out of its form, or past `claims.FRAME_BYTES`, is left out with one sentence why, though a null `split` or an empty `open` of the builds before the release is read as absent (`claims.SET_ASIDE`). A version 1 file is left out too (`claims.earlier`), and no plan is written over it (`proposal._written`, [a frame before 0.3](docs/proposing.md#n10)).
#### The shared cases

These keep the frame file one format for every client that reads or writes it. `contract/` holds cases that fix what each must make of a frame, and its README tells another client how to run them.

- **Two commands.** `hooks/hand.sh contract check <file>` answers `{"ok", "fault"}` on one line by `claims.contract_fault`, and `contract canon <file>` prints `claims.canonical`. Neither needs a project nor writes anything (`__main__.contract`).
- **The writer held to them.** An approval writes no frame whose very bytes fail `claims.contract_fault` (`proposal._framed`), so each test that approves a plan holds the writer to the shared check.
- **A case** is a folder of `contract/cases/`: `frame.json` in, `expect.json` out, and `canonical.json` where the text written back differs. `tests/test_contract.py` runs each in process and through both commands.
- **Words compared** only for the faults `NAMED` in `tests/test_contract.py`, which the README lists. Any other refusal counts as refused alone, as another client words it its own way.
- **A change** starts as cases, before either client is changed. `VERSION` rises, and `python3 tests/test_contract.py --write` writes `MANIFEST` again, the digest another client pins its copy by.
- **No other client named.** No case, nor the README, names another client, so the cases stay as public as this repository.
- **The round trip.** `tests/test_round_trip.py` passes every case, and this checkout's own frame, through the client `FRAME_CONTRACT_CLIENT` names, both ways byte for byte. With none named it skips with a notice, so it binds where both clients are installed, as before a release.

#### Words from outside

A frame's words and the names the tool shows come from outside it, and are held to one line.

- **One line a sentence.** Every string in a frame file is one line (`claims.one_line`), so every sentence filled with it stays one line.
- **Names in a sentence** go through `words.inert`, and a fault begins with the tool's words, never a name.
- **What shows nothing** is one list, `words.UNSHOWN` with stray variation selectors (`words.STRAY`), which `words.inert` escapes and the band's `view.shown` replaces; a selector after a letter outside ASCII shapes it and stays. A test holds both sides to one list.

#### A ledger and the plan it builds

The session never writes a plan: `propose` builds it by code from the ledger the session answers the band's prompt with. The ledger stays inside the proposal it built, so the digests the picker shows bind both. These keep [your request taken apart](docs/proposing.md#n1) and [each row saying one thing](docs/proposing.md#n3).

- **A ledger** is a draft with no `kind`: `title`, `items`, `order` and `reason`, an absent one read as null (`__main__._laid`), with the band's `asked` and `laid`. A plan is in its form only where its ledger builds it (`proposal._piece`).
- **Seen, then laid out.** With no request, or one no message the watch vouches for holds (`ledger.sent`), `propose` refuses before the lay and the form (`words.no_request`), so it lays out nothing a later call would refuse. That refusal carries `afresh`, and the band takes the person's next line as the request; else a title alone, unlaid, gets the prompt `words.LAY_OUT`, and a whole answer is built at once, its faults coming back with that prompt (`__main__._RULES`).
- **Its form.** One answer names every fault (`ledger.form_faults`), its line references held to the project as it stands. The rules go beside the brief, in `words.LAY_ANSWER`, since the brief stays the person's.
- **The way `rests` points.** Work rests on the commitment it serves, so a declared commitment's rest on a proposed item is dropped before the form reads it, and the session told (`ledger.served`, `words.REST_DROPPED`).
- **No task without work.** A declared commitment with no check that no item a step carries rests on, at any depth, is a fault (`uncarried`, as an item to work no step carries), since nothing could ever pass it.
- **Words that stand alone.** Words that name an item by its id are a fault (`words-alone`, `ledger._names_an_id`).
- **Tasks the agent words.** A declared commitment is the session's own plain row of what the person asked, held to `ledger._readable` like any row (`words.LAY_ANSWER`). In the picker it asks the person «… OK?» unless its words stand whole in their request (`view.quotes`), so only their own words stand unasked.
- **Words a person reads.** An item's and a step's words, and a question's, are held to `ledger._readable`: at most `ledger.ROW_CHARS` characters, one sentence, no path first, none of `ledger.OWN_WORDS`, and a question ending on its one question mark. Words that stand whole in the person's request, and a word of those they used, are spared.
- **What the prompt asks.** `words.LAY_OUT` and `words.LAY_ANSWER` ask for a step as one claim, a row's words short and plain, a seen item's check as an account's line, and an open choice as a question. Past the form, the reader of the finished work checks these, no code.
- **The request that stands.** `hooks.prompts` gives the messages recorded after the newest approval where any stands later, by the boundary the watch keeps (`watch.request_boundary`); `ledger.sent` holds a new plan's `asked` to them. Before the person's next message the approved request may still be laid out, and a plan brought back with a reason may answer the request it was approved under.

#### What propose holds a plan to

Beyond its form, a plan is held to the frame it goes into, by whichever road it comes.

- **A task closed as it stands.** A reason alone names tasks or extras in `about`, with no items, and `proposal.closing` builds their close from the frame, each asking `words.CLOSE_ASK` alone, as the reason stands once above. Its approval writes only each named task's state, ground and whose (`proposal._closed_frame`), so nothing under it moves or owes a reading; pieces without the task are refused by `words.reason_alone`.
- **A plan taken on as it stands.** A reason alone naming rows of one plan the approval record names nowhere builds a take-on (`proposal.taking`, `__main__._waiting_plan`): every row, check and item found of that plan, asking nothing. Its approval writes the frame as it stood and ticks the plan whole (`proposal._ticks`), retiring nothing.
- **A row of a piece closed.** A reason alone may name a part of a piece's row by its words, asked as a row of its own (`proposal._parts`). Its approval leaves the frame as it was and ticks the part on the machine (`claims.part_tick`), so it is never read again, its piece stands by its other parts, and the task above counts it settled (`recoil.holding`).
- **What a close takes.** A task or an extra the person kept, by its words; one that passed is left as it is, and the answer says so (`words.CLOSE_PASSED`), and where every row named passed, nothing is kept. An extra not named is no part of a close (`proposal._resting` with `linked`).
- **Words stand once while a plan stays.** A row's or part's words another plan in the frame holds are refused (`ledger.words_once`), in a plan laid out again as in a new one; commands may repeat. A reason in words rows or parts of more than one plan hold binds none and is refused (`__main__._about_plans`).
- **One claim a row.** A row that looks like several claims is named beside the faults of a plan sent back for its form (`words.several_row`, `proposal.several`), and never sends a plan back on its own.
- **A task one command shows.** A declared commitment with no check of its own, under exactly one item, a command, is kept as written and read in its own words. The lay prompt asks every task that says what the software does for a reading beside its commands, never dropped for a pass, and a command alone only for one no line of an account could show (`words.LAY_ANSWER`).
- **Tried before it is offered.** `propose` sets the whole plan into the frame under its plan id as the writer would (`proposal.left_out`), a new plan under zeros, and refuses any while the frame is left out, but one before 0.3. A plan that would leave it out comes back as a fault of the form (`words.ledger_left_out`); where the frame moved since, the writer refuses with the plan to ask for again (`words.plan_left_out`), never a file to mend.
- **Kept only when readable.** `proposal.keep` writes no proposal whose own bytes would pass `proposal.PROPOSAL_BYTES`, and `propose` names its size in the form's one fault, so nothing is kept that `proposal.read` cannot open.
- **A plan sent whole.** A proposal of pieces sent to `propose` with its ledger goes through the ledger's own road, so it meets every guard a draft does.

#### What the build makes

These keep [tasks written for you](docs/proposing.md#n4): from a ledger in its form, the plan is made by code alone.

- **A short answer.** An item may give only its id, words, check, rests and kind, and `ledger.expanded` fills in its kind's labels (`ledger.KINDS`), no opening, and with no order one step in the title's words, before the form reads it.
- **The build.** `ledger.build` makes each step of the order a piece, and each item it carries a command or a part: seen, asked, needing opening, or a risk the person takes.
- **Its step** is made by code from its parts (`ledger._step`); a piece its commands alone show has none, and is never read.
- **Above and beside.** A declared commitment is a task, carried by a step or not (`ledger.above_ask`), a path rule the root's, and every other item found. Work that rests on no declared commitment is asked as extra (`words.LEDGER_EXTRA`).
- **One walk.** `ledger._acyclic` marks cycles in one walk of the draft, and `ledger._roots` keeps a one-reference chain's roots once (`ledger.build`), so proposal work grows with its rows, not their square.
- **Where a ledger goes.** An id another plan in the frame holds is renamed in the draft to the first `<id>.<n>` no plan holds, with each rest and step that names it (`ledger.expanded`). One the frame still gives to other words is refused (`ledger.taken`).
- **Nothing read before approval.** A part's question goes to the picker alone, never into the frame file, and no model reads the plan before it is approved.

#### Approving a plan

These keep [after OK](docs/proposing.md#n5), and [a changed proposal](docs/proposing.md#n8): nothing is approved but the bytes the person was shown, and nothing is half-written.

- **Ticked whole.** A plan is written at the root alone, into a frame of pieces or a root with none yet, with `--ticked` naming every item (`proposal.tick`). It carries its plan id, from the proposal or the shown bytes, and moves each other plan that still stands finished, read again under the same lock, beside the frame (`proposal._composed`).
- **Only what was shown.** `approve` reads the proposal once under the watch's lock, writes nothing unless its digest is the one `--shown` names, and holds the lock until the ticks are recorded.
- **Nothing half-written.** Where a frame file the writing touches would be left out, nothing is written or ticked, and `said` names the fault. Before any write, the journal records each file's state and text after, and the watch seals it; the next approval or event finishes it under the lock, or drops it if another hand moved it, and removes only the journal.
- **A frame changed meanwhile.** Before writing, it reads the frame again, sets the plan anew on what is there up to `proposal.AGAIN` times, and writes nothing (`words.UNWRITTEN`) if a finished plan changed meanwhile or a frame was left out.
- **A command gives way** only to one of the same words and the same piece (`proposal._hold`).
- **The ticks and the sets.** `approved.json` keeps the holds as ticked, with their `piece` and labels (`approval.parse`), and each place's rows and holds as a set (`approval.set_of`). A member gone or come opens the place, and a ticked hold gone from its file still runs.
- **Its sentence** is `words.plan_approved`, in the person's voice, counting the finished plans it retired, and the answer's `retired` (`words.retired`) ends the band's closing line; each piece's handle goes to the session alone.

#### What an approval keeps and refuses

These keep [a new request over an earlier plan](docs/proposing.md#a-new-request-over-an-earlier-plan): what the person settled before stays settled, and a frame never holds more open than it can carry.

- **A risk taken.** A piece of unknowns alone, with no command, is written closed by the person (`proposal._risks`, `words.RISK_TAKEN`), once they said yes to each.
- **Closed stays closed** where a plan proposed again lays the row out in the same words (`proposal.tick`).
- **Answered before.** A plan laid out again shows answered each question said yes to before in that plan, but each part its reason names, alone or in a list (`proposal.settled`). The writer reads none of it.
- **A full frame.** An approval whose frame would pass `claims.FRAME_BYTES` with other plans still in it is refused with how many are open (`words.frame_full`).
- **Two plans at most.** A third open plan beside `proposal.OPEN_PLANS`, the finished and the waiting left out, is kept offering a close of each open one (`proposal.closes_offered`). It is written only where the person said yes to one, which leaves as a finished plan does (`--closes`), else `words.frame_full`; with no close to offer, as for the joined plan, it is refused (`words.plans_full`).
- **A piece closed whole.** A reason alone may name a piece by its step's words, whatever checks it (`proposal._pieces`), and its approval writes that row's state, ground and whose. Its commands are then due no more (`hold.due`), what they last gave keeps no plan from finishing (`hooks.finished`), and the task above stops waiting for it (`recoil.holding`), so a plan held open by paused commands can still retire.

#### Holds and the person's commands

These keep the command's road of [two roads](docs/proposing.md#two-roads), [a command held by exit 0](docs/checking.md#n15) and [path rules against every change](docs/checking.md#n16). A command the person approved runs on the machine as them, at a turn's end, until it holds.

- **A hold's command** runs from the top of the project as the person, with no sandbox around it (`work.run`), and holds only where it exits 0 (`hold._run`); the shell's 126 and 127 are not started, never failed (`hold.NOT_STARTED`). A child that closes its output or leaves its group may outlive the stop by group.
- **A command's run is a call out** of no session in the watch, with the hook's process id, so `watch._age` lets it go once that hook is gone. A run the watch's lock refuses is not started.
- **A rise from a hold.** A check that did not hold stays in `holds.json` (`machine.RISES`) and keeps its own piece open, never its place (`hooks.see`); a path rule keeps its place open.
- **A path rule** is held against every change at every turn's end, whichever piece the work was for (`hold.checks`).
- **A failed command's last lines** go to the session alone, under its check's line (`work.TAIL_LINES`, `hold.TAILS`, `words.failed_tails`), none that look like a secret (`screen.secret_in`).
- **Run once more.** A command cut short runs again after the others, once, where it may now take `hold.RESERVE` longer than it had and left nothing running (`hold._again`). A second run that came to no result of its own, as one the person stopped, leaves the first result standing.
- **The time told.** The seconds a command had stand in its check alone (`words.given`), for that turn's line and row. `holds.json` keeps none, so its shape stands, and a later turn says «timed out» with no time.
- **A command mended.** A command never run where its piece's work still stands as last done runs at the next turn's end, the piece judged as at that done (`piece.mended`).
- **Another hand.** A change to `holds.json` by another hand makes every result there unknown.
- **With the check off** no row of a piece passes, but commands, path rules and contracts still run.

#### The turn's end

These keep [when the check cannot run](docs/checking.md#n24), [what holds without the check's programs](docs/setup.md#n42), [the plan at rest](docs/checking.md#n28) and [nothing is built while a proposal waits](docs/proposing.md#n6).

- **Never turn by turn.** A piece is judged once, at its done, and a task once it is due; no row is read for its turn alone.
- **Not read, and why.** Each row not read is counted with its reason (`hooks._why_unread`), and a piece's row not done as waiting (`words.NOT_READ_UNDONE`). The status tells such a row's reason beside it: not done, the next turn's end where owed, or the pieces that took it over (`hooks._status_why`).
- **A check that could not run is a failure** (`words.failed_check`): told, the band's alert, and owed to the next turn's end (`reading.owed_of`), as is a piece done with the switch off.
- **The session's own.** What is for the session alone goes under the turn row's `aside`, told at its next prompt, never in the person's `systemMessage` or the band's line.
- **The person's block** is `words.pieces_block`, one line a task (`hooks._task_state`) and under it each row that did not hold, as the ledger's reach places it (`hooks._pieces_block`). Its head says `words.NOTHING_BOUGHT` where a check spent and none of what it read passed, and pieces and parts stand under `d`, never in it.
- **What it lists.** The tasks the turn's end touched (`hooks._touched`), and where the turn is held open each it sends back; the head counts all, and a task the person closed is one line. What else it tells stands under them without the name (`words.alerted`).
- **Nothing checked.** A turn's end that touched no task and ran no check gives no block, unless it tells something for the first time, which then stands under the head alone.
- **The way to close, the session's.** Each task or extra that failed, is in doubt (told open) or has no piece (`words.BLOCK_NO_PIECE`) is told to the session aside as `words.CLOSE_WAY`: fix it, or propose the reason alone.
- **Work while a proposal waits.** Files changed while the session's newest look names a waiting proposal (`watch.waiting`) lead the turn's line and alert (`words.unapproved_work`). The band draws them, as `unapproved` (`hooks._band`), only while its picker holds one of those proposals.
- **Ready is the whole work's.** The frame is told ready only where no row it holds is open
  (`recoil.ready`) and no file lies in no row's place (`hooks._holes`), a blank file being no work (`work.blank`). What left is kept but never read.
- **In the tests.** `scene.turn` and `scene.ended` give a turn's end's sentences, and `scene.person` what the person read.

#### Pieces: the footprint and the address

These keep [a piece's own lines](docs/working.md#n13): which work is a piece's own.

- **The footprint** is every path a piece's turns changed, each turn read from its session's prompt in the chain, else from the snapshot before it (`piece.footprint`). Its turns are those that declared it or its done.
- **Where a turn begins** is its session's first prompt since its last turn's end (`hooks._began`), so a prompt in mid-work moves nothing.
- **The address** is the piece's claim id, each row's id and step digest, and each path of its footprint that is its own (`piece.address`, `claims.row_id`): the same content under the same question of the same plan, the same address.
- **Its own lines.** Each noted `carries` or `done` marker keeps a snapshot (`hooks._window`), and the turn's end gives each stretch between them to the piece carried there, under `owners` (`piece.turn_owners`).
- **A path in it** is the text of the piece's own lines, run by run, and one where it owns no line, or a link, whose text is where it points, is not in it (`piece.address`). A file past `work.TEXT_BYTES`, not text or out of step is held whole by the window that last changed it, and each address holds it as its own window last left it (`work.Whole`).
- **Never declared late.** A line changed while no piece is carried is `piece.UNSAID`, and no piece carried later takes it; work before an approval with no later prompt stays outside at its proposal tree (`piece._approved_base`). An owner tagged `piece.PENDING`, or a turn's `adopted`, that an earlier release kept is still read as it was (`piece._nobody`, `piece.adopted_base`).
- **Outside the plan for good.** A line no window changed (`piece.UNSAID`) is no piece's, whichever piece is carried or done later, and a piece that owns no line, or blank lines alone, has no work to read (`piece.own_paths`, `piece._blank_only`). A reading takes each turn as `piece.own_step` cuts it for the pieces read: every other line, a sibling's or one of none, stands on both sides as context, never as change.
- **A change beside it,** to other lines of a shared file in a sibling's window or in none, or to its test files alone, leaves a piece where it was, its commands run again (`piece.unmoved`, `piece.tested_only`). A line put between two of its own, or any other change to them, opens it.
- **Kept with the done.** A piece declared done has its address committed under `addresses` beside `done` (`piece.done_addresses`), and where a turn's commands moved it from there, the address they left it at under `left`. An earlier done's pair by that release and this one is kept in `addresses.json`, newest `machine.ADDRESSES_KEEP`, read only where the watch vouches for its bytes (`piece._translated`, `watch.own`), so a pair another hand writes is worked out again.
- **Open again, and overlaps.** A turn's end tells each piece done before whose address its change moved, and each overlap, files two pieces hold whole with no owner known, as past a chain begun again (`piece.told`). A file passed to another window or to none opens no former owner (`piece._passed`), and an overlap is the session's alone.

#### A piece judged once

These keep [a piece checked once](docs/checking.md#n17) and [a pass that survives its trials](docs/checking.md#n19): a piece is judged at its done, once, and a row of it stands with its piece.

- **Its commands first,** at the turn's end that declares it done, before its turn is committed (`hold.done`), which keeps the work as they left it, each line they changed no piece's, opening none (`piece.left_by_commands`), and told once (`hooks._commands_wrote`, `words.COMMANDS_WROTE`). Each result is kept under `checked` by its tick and address, so one that held there holds again unrun (`piece.kept`), and one that failed stays in `holds.json`.
- **One turn's end at a time** runs commands and commits under `machine.COMMANDS_LOCK`, then reads the chain and each done's commands again once it holds the lock. A done at the same tree keeps its last address, so a waiting turn runs no command the first held; one without the lock in time runs none, spent until the next done (`hooks._commanding`, `hooks.stop`).
- **One commit at a time.** Every snapshot's commit and the head's write take `machine.MARK_LOCK`, waited for `hooks.MARK_SECONDS`, so a prompt's and a turn's end's never leave one out of the chain.
- **Then its parts.** Where all its commands held, each part a person could see or settled is read once, on its own (`reading._judged`, `reading.part_claims`); else the piece is told not judged (`piece.judged`).
- **Read in one turn.** A part is read against the account with no step between, under `words.TURN_INSTRUCTION`, its question turned around by code (`reading.reversed_of`). Its trials' answers are judged by fixed rules (`reading.verdict`), and the piece takes the worst of its parts (`reading.WORST`).
- **In its check's words.** A part seen in the work is read in its check's words (`reading.read_words`) and named by its own, so the person reads a row's words and the reader an account's line; `d` shows both.
- **Bound to its address.** A part's frame has `sides` of `{"piece": <address>}` (`reading.stands`), and a kept reading counts only where it was read in one turn (`reading._of`).
- **Its body** is the work before the piece's first turn and each of its turns: its own files as they stand, its own lines the change (`reading.piece_body`, `piece.own_paths`, `account.Scope`); a task above reads its pieces' lines as one (`reading._bodies`).
- **Reused.** A kept reading that stands at that address, step and prediction is its judgment again, with nothing asked.
- **Owed.** A row whose judgment could not run, or whose piece was done with the check off, is judged at the next turn's end with the check on, a turn that changes nothing too. Its piece must still be at its last done's address, its commands held there (`piece.owed`).

#### How a piece's row stands

A row of a piece stands with its piece at the address the work holds now, and is counted for the band only where it is the person's own.

- **How a row stands.** With its piece, never by itself (`recoil.piece_standing`, from `reading.pieces_now`).
- **Passed.** Its piece is done, every command held there, and its reading at the address now rests. A piece with no step passes on its commands where it has one, and with the check off no row of a piece passes.
- **Closed whole.** A row whose every part the person closed, its piece with no command, stands closed by them however the work stands. With no snapshot, as with the check off, the ticks alone give it (`reading.closed_alone`).
- **Spent.** A row of a piece whose every task it serves the person closed stands closed however its work moves (`recoil.spent`). Its commands run no more, it is read and told open again no more, and what its commands gave keeps no plan from finishing (`piece.closed`, `hooks.finished`).
- **Its tension** in `/frame-loop`'s line counts the person's own rows alone, as the picker numbers them (`hooks._tasks`).
- **Settled, where any is closed.** `/frame-loop`'s count (`line.ts`'s `tensionText`) and the block's head (`words._tasks_head`) then lead with those settled, passed and closed together, and give each part once, so a closed task is never read as passed.
- **Numbered once.** `piece.numbered` indexes the root's task ids and piece positions once, so the status and band number rows without a scan for every task.
- **Finished with the check off.** No row passes with the check off, so a plan counts as finished for retiring where each piece is closed by the person, or done and unmoved with its commands held (`hooks._done_off`). Retired so, it is never read.

#### A task above its pieces

These keep [a task in its own words](docs/checking.md#n21): the person's own commitment, read in their words once the work under it has passed.

- **Due** where one item or more rests on it, at any depth, and each passed (`recoil.due`, `ledger.reach`); then it is read at its pieces' addresses as one (`reading._aboves_due`, `reading.above_address`).
- **An item passed** is a part read at its piece's done, or a command held there, the piece not moved since and no command of it failing (`recoil.holding`). A part that needs opening never passes, and a risk taken holds nothing.
- **Whole, where no item reaches it.** A task a piece rests on through no item of its own waits for every row of that piece.
- **Its reading** is its own words, in one turn, over all its pieces' work (`reading.above_claim`, `recoil.above_standing`), read once due, at a piece's done, at the task laid out again, or after a reading that could not run.
- **Never by its pieces alone.** Where its pieces hold no part to read, its own words are its one line, so what its commands show is never taken for them.
- **A task with a check of its own.** An ask a step carries is its task and that piece's part or command at once, one id in two places, which the frame counts once (`claims`). Due, it is fulfilled by that check, no reading of its words counts, one kept from a plan that read it before among them, and none is made (`ledger.self_checked`, `recoil.above_standing`, `reading.pieces_now`, `reading._aboves_due`).

#### The recoil of a plan

These keep [what goes back to the agent](docs/checking.md#n22) and [a mismatch settled by the person](docs/proposing.md#n9). What did not pass holds the turn open once, by the Stop hook's `decision` `block` (`hooks._holds_open`), the host marking the turn that goes on `stop_hook_active`.

- **One text at a stop.** The reason is the person's block, which the host shows them and the session reads too, its last line `words.BLOCK_GOES_ON`. Nothing stands beside it, since the host prints every field of a stop.
- **How to settle,** each state the block can show, is told the session once as it starts (`words.SETTLE`), never at a stop.
- **Only the turn's own act.** A turn holds open only where it changed the work, declared a piece done, or read now a check owed to it that does not pass (`hooks._owed_miss`). A carry, said or left standing, is no act, nor a miss kept from before (`hooks._holds_open`).
- **What holds it open** (`hooks._recoil`): a part judged now that did not pass, a task whose own words did not, or an extra whose own command did not hold in that turn. So does a piece opened again, failed or unchecked that holds a task open, never one carried and not yet done, a kept reading that does not pass (`hooks.KEPT_MISSES`), or a broken contract.
- **With the check off,** only a piece, an extra or a contract whose command did not hold in that turn, since nothing a reader said holds a turn open then.
- **Settled in the picker.** The worker fixes the work, or proposes the plan again with the mismatch as its `reason`, displacing each row, piece, check and found item of its own plan it names again by its id (`proposal._displace`). A row in the words of work under no task it lays out again moves from that work's step, which leaves once nothing is left in it (`proposal._moved`).
- **Its own plan's rows.** Its reason may name several rows of one plan (`ledger.abouts`), and it may give any id of its own plan new words or a new check, the picker asking each again (`ledger.taken`). An id of that work given other words is named anew, free in every plan, so that work stays whole (`ledger.stranded`, `ledger.kept_work`).
- **Dismissed.** A plan proposed again about a task, all that rests on it as it was (`ledger.stands`), asks the person to keep it closed (`words.RECOIL_DISMISS`, `proposal._dismissed`); a closed task recoils no more.
- **Shown by commands alone.** Pieces done in the turn that their commands alone show are told as a block all the same, in a turn that changed no work too.

#### Amending one check

These keep [a reading given way to a command](docs/proposing.md#when-the-check-finds-a-mismatch): one call changes one check of an approved plan, and only the person's press approves it.

- **One call, one check.** `amend` takes a check's handle (`reading.check_handles`), a reason and a command, and nothing else (`__main__.amend`). The plan is rebuilt from the proposal it was approved from (`proposal.approved_of`), under its approved request, through every guard a ledger meets (`__main__._built`).
- **Only a reading becomes a command.** Its target is a check read in the work of an open row of a plan approved here. Every other target is refused alike (`words.AMEND_TARGET`), so no other project's rows are told.
- **Every fault at once.** Its fields' faults and its target's come in one answer, and nothing is kept while any stands (`__main__._amend_faults`).
- **The same amend once.** Sent again as it was, it answers the proposal it made (`__main__._kept_already`).
- **The new command's id.** It is the old id with `.amend` and a number, `replaces` naming the old on its item in the plan's ledger alone (`ledger.REPLACES`). So the frame keeps the shape every release reads, and the hooks know the command by its id (`hooks.AMENDED`).
- **Its base.** Its plan's own rows, checks, items found and the person's ticks of them (`proposal.amend_base`). Approval writes nothing where they moved (`words.AMEND_STALE`), and another plan's approval leaves it standing.
- **Its piece opens again.** The reading was part of its piece's step and address, so the piece's done stands no more. The session is told so with the piece's handle at each prompt until it is declared done again (`hooks._amended`).
- **The handle told.** Each check read in the work now that did not pass is told to the session aside with its handle (`hooks._amend_ways`, `words.AMEND_WAY`).
- **One row in the picker.** The band draws an amend as one row in Decide, its command the first line under it, so a changed command is another answer and asks yes again (`view.rowsOf`, `view.answerKey`). Only the amend just before it, the same in every field, keeps a yes, so a command that comes back after another asks again too (`picker.sameAmend`).
- **A reason's separator.** A reason may hold « · », and every line that sets it in draws it as a dash (`claims.reason_line`, `words.unseparated`, `view.unseparated`).

#### Contracts between pieces

These keep the contracts of [the plan built by code](docs/proposing.md#n2): one command that checks the pieces whose work another's uses.

- **What joins them.** A ledger item checked `contract` names the providing step and those that use it (`ledger.CONTRACT_KEYS`), built as a hold of the root naming the pieces it joins, in its plan.
- **When it runs.** At the done of any piece it joins, once a turn, at the addresses of the pieces done (`hold.pacts`, `hold.done`).
- **Across it.** One that did not hold opens the pieces across it, under `across` in `holds.json` (`hold.across`, `recoil.Piece.across`), and every task they reach stays open.
- **Told** as its own failing row of the block, which holds the turn open in the same turn.

#### The account

These keep the writer's part of [who does what](docs/checking.md#who-does-what), and the rules an account is kept under in [the work and its check](docs/checking.md#n18).

- **What it is.** Numbered lines from `claude -p` telling a change in a place between two snapshots (`account.make`), each one thing it makes the software do, asked as `words.WRITER_EXAMPLES` shows.
- **The form.** `account.formed` holds each line to its form, by patterns that can drop a true line or pass a noisy one. A line at fault is asked once more, then kept under `dropped` with its fault, and each line of a first answer sent back is kept under `sent` with the rule it broke.
- **Nothing new.** A change that makes the software do nothing new is one line beginning `words.NOTHING_NEW`, numbered or not (`account._numbered`).
- **Whole, in parts.** A stretch of a file's change that would pass `account.LIMIT` is cut at a line into parts no larger, a writer's call each, so every line is read (`account._sections`). One line past it is never cut: the account is refused as a secret's is (`words.change_too_large`), owed as it is, and no reading rests on part of a file.
- **Failed, not seen, not sure.** Where a part or a task read now does not pass so, the session alone is given the account's lines it was read against, once a piece or a task under one lead (`reading._against`, `words.READ_AGAINST`). Nothing of the readings goes with them, and the person's block stays as it was.

#### Moved code

- **Told once.** Three or more consecutive non-trivial lines one file loses and another gains, or the same file loses and gains elsewhere, are told once as moved (`words.MOVED`); an edited line or copy stays told as it is (`account._apart`, `tests/test_moves.py`).

- **The person's words are never a fault.** The form check alone is given the words the person approved (`reading.asked_at`), so a word of theirs is no `quotes` fault and their negation no `negative` one (`account._spared`).
- **Code by its signs.** A word that begins with a dash is an option a person types, and a file of the change run as a program is a command (`account._ran`).
- **The writer never sees them,** so the check never reads its echo, and the cut for secrets runs before the check. The words are those approved when the account was written.
- **Its rules.** `account.FORM` is raised with every change to what `faults` or `formed` find, pinned by `tests/test_account.py`. `account.RULES` hashes the writer's asks, the move sentence, model and `FORM`, and names the account's file.
- **Other rules.** Only an account of the rules that stand now is read, of the joined plan or of a plan in the frame (`account.current`); another is left in place, never deleted, and written again when a reading needs it.
- **The writer's own bytes.** An account or a part's answer is read only where its bytes are those a hook's write left (`watch.own`), kept by name apart from the chain (`watch.CONTENT`). Another hand's is never read, and the writer is asked again; an older release's watch adopts its accounts at its first write, and with no watch, as a measure's folder, every account counts.

#### Notices and markers

These keep [the markers](docs/working.md#n11) of `carries` and `done`, and [work declared for no piece](docs/working.md#n12).

- **Markers after the call.** A marker is read only as the whole command of a shell call, in the hook after it (`hooks.MARKER`), so a denied call declares nothing. One joined to more (`hooks.SHELL`) is told it was not read.
- **The marker's permission.** The hook before a call answers the host's permission prompt with `allow` only where the whole command is the marker line in its strict form (`hooks.ALLOWED`): single spaces, words of letters, digits and `.,:_-`, one line. Every other call gets no answer, and `tests/test_marker_allow.py` holds the hostile lines.
- **A marker's writes** go through `watch.kept` before the call is let go, so the person's own hand refuses until it ends. Where the hook before could not take the watch, no marker runs, and the hook after says so.
- **Handles** go to the session alone, at the prompt that first finds a piece ticked (`words.handles_now`, `reading.handles`). A marker naming a piece's row or part by its words is its piece's (`reading._named`, `claims.piece_of`).
- **Done.** The turn's end commits its session's `done` rows with its snapshot. A carry lasts into later turns until its done or the next carry (`piece.carried_on`, `hooks._carried_before`).
- **Work while no piece is carried.** A turn in a root of pieces gets one line for the files it changed while no piece was carried, the band's alert too (`hooks._undeclared`, `piece.turn_owners`). It is `words.not_linked` where a task stood open (`hooks._open_tasks`), else `words.outside_plan`, and the precise reason and how to declare go to the session alone (`words.strayed`, `words.UNDECLARED_HOW`).
- **A marker's answer** is the session's alone, a done's with about how many reader calls its check makes (`hooks._done_reads`); the person sees after the call only what another hand changed.
- **Told in the call.** After an edit or a shell call (`hooks.EDITS`) that changed the plan's work while its session carries no piece in this turn, `hooks._strayed` tells `words.strayed` in that call's result. It logs a `stray` row with the snapshot, so the next call tells only its own change, and a shell call made outside the project is told there too (`hooks._shell_elsewhere`).
- **Told while outside.** The turn's row keeps those files under `outside`, with the plan's pieces then and those told as not linked, and each later turn's end tells each again in its first words (`hooks._outside_kept`, `hooks._unlinked_kept`). A file stays while it holds work no piece took, or is gone (`piece.outside`), until a plan approved after them, a piece the row did not know, covers all; nothing read turns on them.
- **Whose change.** A change before the prompt is no turn's (`hooks._turned`), counted in the same line, though a piece whose own lines it touched is told open again.

#### The snapshot and the chain

These keep [the checks never write into the repository](docs/trust.md#n33) and [filters run only where trusted](docs/trust.md#n34): the tool never commits, and writes nothing into the person's `.git`.

- **The person's index.** `git status` rewrites the index, so the snapshot works on the tool's own index in the machine folder. It keeps that index between events and reads it again only where the watch vouches for its bytes, else it starts from a copy of the person's; untracked and hidden paths are still found against the person's current index.
- **Never another repository.** Every git child runs without what the shell exported to point git elsewhere (`work.ELSEWHERE`), the person's own git settings kept.
- **The snapshot's store.** Git runs on snapshots with `GIT_OBJECT_DIRECTORY` set to `objects/` and the project's objects as an alternate.
- **Hidden work.** The snapshot clears assume-unchanged and skip-worktree in its copy, and adds what `.git/info/exclude` or an untracked `.gitignore` leave out, kept under `hidden/`, but a known tool's cache ignoring itself whole (`work.CACHES`, `work._tools_cache`). A repository of its own counts by its HEAD.
- **The chain.** Each prompt's and turn's end's snapshot is committed on the one before (`work.mark`), its head in `snapshots`, and a piece's work is rebuilt from it alone. A lost chain reads against the head called `work.fallback`, with the root's `.frame` left out as every snapshot leaves it.
- **Past the chain.** Work further back than `work.CHAIN_COMMITS`, or a head no commit here answers to, is not followed, and is told after the turn's line (`words.BASE_LOST`).
- **No log row adds work,** nor any bound of the watch's entries; the base of a turn's end is the chain's.
- **One reader an event.** Each object lookup goes to one long-lived `git cat-file --batch` or `--batch-check`, and each answer of object ids alone is kept until the next event's `work.root` (`work.git`, `work._pure`, `work.forget`). A reader that ends or is stuck past `work.GIT_SECONDS`, a submodule, and a path git would rewrite leave the question to git itself (`work._served`).
- **Filter commands.** Git takes a filter's command from its local, global and system configuration, not from the versioned `.gitattributes` alone (`work.FILTER_CONFIG`), so a filter runs as the person.
- **Filter trust:** a snapshot refuses before `git add` where a clean or process filter is configured, a global one too, and trust is not the person's: `filters` says `on` and the watch took it from their hand (`machine.filters_on`, `watch.Trust.filters`). The alert `words.FILTERS_UNTRUSTED` gives `hooks/hand.sh filters on` with the `installPath` of `claude plugin list --json`.

#### The head of the chain

These keep the newest snapshot to the bytes the hooks wrote.

- **A head the watch kept.** `work.head` still gives a foreign head's commit in its form, while `work._only_trusted` empties every decision it carries and the next `work.mark` starts a lost chain rather than making it a parent.

#### The watch

These keep the watch of [the record](docs/trust.md#n31): a change by another hand is told, and never counts as the person's.

- **Hands apart by records.** A hook's own writes are recorded by that hook, so another session's rows are no change; a write of the person's writer outside the picker is told by the band's witness.
- **What it covers.** Each file `machine._hashes` names, by `machine._digest`: the flat records and each plan's own `readings/<digest>.jsonl` and `accounts/<digest>/*.json` (`machine.watched`). Only the plans the frame still names are kept (`watch._active`); one's records gone since are no change, and a run folder is not among them (`watch._changed`).
- **A hook's own write** goes through `watch.kept`, recorded only where the file stood as the watch last left it. The plain `machine.log` records nothing, as another hand's append would.

#### What the watch vouches for

These keep a record's decisions to the bytes its own hook wrote.

- **Records by bytes.** The readings, `holds.json`, the chain head and a session's project file are read only where `watch.own(..., strict=True)` finds the bytes a hook's `watch.kept` left (`machine.vouched`, `_session_held`). A foreign reading or head supplies no result; a foreign `holds.json` makes every ticked check unknown rather than empty (`machine._unknown_lasts`); and a foreign row is not kept beside the next reading.
- **A watch before the bytes.** An older watch takes each record unchanged from its files state once, without a read taking the lock. A machine folder copied whole moves every machine file's entry together; the next hook write records those bytes.
- **Rows by digest.** A log row is told, or taken as a marker, only where the watch recorded its digest (`watch.ROWS`). A log anchor is read only where that row's digest was recorded.
- **No look.** A hook's entry is no look, so `watch.close` takes no change it finds as the event's own.
- **The band's look** is silent to the hooks, puts the copies back but never the record, and keeps under `waiting` the proposals its picker held.
- **A broken watch,** gone, cut short or rewritten, is told and never a first look. Its ticks and switch count for nothing from a live file or a log row alone; the band's look records the copies again (`watch._looked`), and with no watch at all the first look takes copies but never filter trust.

#### The watch's word and its bounds

These keep what the watch may still vouch for, and how long it keeps it.

- **The word borne out.** Each entry keeps the digest of the word kept after it under `word`, and a hook's look names the writes it took under `took`. Past the newest anchor the word changes only where a look took the person's write, the band's look set it, or the entry after that look carries it (`watch._licensed`); else the watch is broken.
- **A write inside a call** is never taken, whatever its `during` says, where the chain shows the call begun and not ended or the calls kept show it out (`watch._in_call`).
- **The chain's bound.** It keeps the last `watch.KEEP` entries, never dropping the person's hand or the band's look before a hook takes it, nor a write the newest look took.
- **One event, one watch parse.** Each turn's end and each listing of current accounts opens one `watch.event`; every account read there uses its parsed copy (`watch.own`), and a write of the event replaces that copy (`watch._write`). Another event reads the file again.

#### What runs now

These keep [the line above the prompt](docs/checking.md#n26) while a check runs, and [the off of the switch](docs/checking.md#n25) that stops one.

- **The run's `now`.** A turn's end reading runs inside `now.running` (`hooks.stop`), as do the person's commands where any will run (`hold.to_run`), one clock from the hook's start.
- **Shown from its start.** A turn's end reading that has calls to make writes its line as it begins (`hooks._reads`), so no gap follows the commands' line.
- **How it writes.** By `machine.set_now`, an optional write of `watch.kept`, never while this process holds the lock, between `now.NOW_SECONDS` and `now.BEAT_SECONDS` apart (`now.ticking`).
- **Its counts.** Writer calls as each `claude -p` starts, reader records and tokens from Gadfly's records (`now.py`). A reading carries `about`, the calls `reading.cost` expects, and `line` says its records against it until they reach it (`words.NOW_CALLS`), then the records alone, as a reading asked again can pass it.
- **Off stops a run.** A run begun with the check on halts once its copy reads off (`now.halted`), and `work.ask` stops the call in flight; each row left is `words.STOPPED`, never owed.
- **Whose off.** An off the chain does not show as the person's (`watch.trust`) leaves each row owed (`words.STOPPED_OTHER`), and the alert names another hand.
- **A `now` left behind** by a killed hook is kept only where its process lives, is not this one, and is within its `until` (`machine.set_live`).
- **Ended without a word.** The band draws a run as ended past `line.ts`'s `STALE_SECONDS`, held above three beats by a test, or past its `until` (`words.NOW_PAST`, `words.NOW_STOPPED`).
- **The propose call answers at once,** and any work it starts runs after the answer (`dispatch` with `later`).

#### Time

These keep [a turn's end within its time](docs/checking.md#n27). Each hook has the time `hooks/hooks.json` gives it, and what runs in it shares that time in order; `tests/test_turn.py` holds each limit. A git call has its own `work.GIT_SECONDS`, and the watch's lock is waited for `machine.LOCK_SECONDS`.

| Hook, and its limit | What runs, and the time each part may take |
| --- | --- |
| `Stop`, 600 s | Run behind the prompt by the band (below), the host's own hook answering at once. One deadline, `hooks.STOP_SECONDS`, in order: the snapshot, then under `commands.lock` the done pieces' commands, each taking what is left less `hold.RESERVE` for each one still to come, never under an even share (`hold.share`), one cut short run once more after them (`hold._again`), and the commit. Then under `reading.lock`, waited for until 60 s before it: the writer's calls, each 180 s or what is left, `account.WRITERS` at once and none asked again once late; each Gadfly run, asked once more after 5 s where the router refused every call; what holds. A part with no time left is told as not read, and the last 60 s are for git, the lock and the turn's row. |
| `PreToolUse`, 600 s | The watch alone. |
| `PostToolUse`, 600 s | A shell call's marker, which calls no model; then the watch. |
| `SessionStart`, 30 s | The watch and the snapshot, and kept evidence read again in `hooks.SEE_SECONDS`. |
| `UserPromptSubmit`, 660 s | The watch, the snapshot and its commit, the prompt's row, and the evidence read again. First it waits while its session's turn's end behind the prompt touches the work, its commands and commit, never while it reads (`hooks._wait_behind`). |
| `PostToolUseFailure`, `SessionEnd`, 30 s | The watch alone. |

#### A turn's end behind the prompt

The band runs each turn's end's check itself, so the host never holds the prompt for it.

- **Passed on marked.** The band's `classic.Stop` passes the turn's end on with `hooks.BEHIND`, so every settings hook beneath runs and frame-loop's own answers at once.
- **Run as the band's child.** It then runs `hooks/run.sh` with the event as it came (`$.process.spawn`): the hook's own code, with the hook's mark, one at a time, a turn's end that comes meanwhile after it.
- **Nothing new on the work meanwhile.** The marked turn's end leaves `behind/<session>.json`, which the band's child owns by its process id and takes out once the turn's work is committed, before any reading (`hooks.stop`). The session's prompt hook waits while that mark stands (`machine.marked`), its own `waiting/<session>.json` beside it, and the propose tool refuses while the whole check runs (`LABELS.checkRuns`).
- **Where a turn's end began.** As the mark goes, the turn's end logs an `ended` row, and its own row after the reading says `ended`, so what the next turn logs meanwhile stays its own (`machine.turn_start`).
- **Its block.** One row the band places and draws itself (`$.ui.place`, `Placed`), a `Text` a line, kept in the session's state (`blocks`). Where no row can stand, it goes by `$.ui.log` a line a call.
- **Its way on** is kept under the turn row's `way` and told with the session's next prompt. The band sends it as its own message only where no prompt came since that turn ended (`prompts`), and else places it as a row.
- **Held once.** A turn the band's own way on started holds nothing more: the band marks its end `stop_hook_active`, and the turn's end finds it in its log as well, its prompt the last way on (`hooks._goes_on`).
- **The person's off.** While a check runs, `/frame-loop off` first asks `hand.sh stop <session>`, a mark (`machine.STOP`) that no command's window refuses and `now.halted` takes as the person's own. A command it stops is told not run (`hold._run`); then the switch is written.
- **Its life.** The child dies with the module, at a session's end, a reload or an update; a turn's end cut while it read owes what its `ended` row named (`reading.cut`). One cut before its commit has its commands and commit run at the next turn's end of any session here, its rows owed to that one's reading (`machine.left_behind`, `hooks._replay`).
- **Where no band runs,** the host runs the hook itself and holds the prompt as before.

#### The band's contract

The band runs `hooks/hand.sh <verb>` from the project's folder, reads the JSON it answers, and reads the machine folder's files; [how it works](README.md#how-it-works) gives people the same three parts. A verb whose answer has a sentence from `words.py` carries it under `said`; a refusal always does, with exit code 1, and other answers carry the fields the table names.

| Verb | Takes, and answers |
| --- | --- |
| `where` | `{"folder", "rules"}`, the machine folder's path and the rules a ledger is held to (`words.lay_rules`); outside a git repository `{"folder": null, "said"}`. Asked as a session starts, and again only while unanswered. |
| `amend <file>` | A check's handle, a reason and a command. The plan rebuilt around that one change and kept as `proposals/<id>.json`, answered as `propose` answers; the same amend sent again answers the proposal it made. |
| `propose <draft>` | A ledger. A title alone, unlaid, `{"lay", "laid", "said"}`; else the plan built and kept as `proposals/<id>.json`, and `{"id", "path", "faults", "said"}`, `id` and `path` null where nothing was kept, with `rules` and `laid` beside the faults of one sent unlaid; refused for no request seen, `afresh` too. |
| `show <id or path>` | `{"proposal", "shown", "check", "settled", "leaves", "revision", "reads"}`: the proposal, its bytes' digest, the switch (`__main__.check_on`), `proposal.settled`, the rows it would leave (`proposal.leaving`), what it revises (`proposal.revision`), and what its check reads (`reading.cost`). |
| `approve <id or path> --ticked <n,…> --shown <digests> [--closes <plans>]` | Writes and ticks the items, only where the files are the bytes `--shown` names, and answers `{"written", "approved", "said", "word"}`; refused while a call is out or the lock held, it adds `busy`, and the picker's OK waits. |
| `switch on\|off`, `filters on\|off` | `{"switch", "said", "word"}` and `{"filters", "said"}`; `switch on` says what the owed pieces read (`hooks.owed_pieces`). |
| `look [--session <id> --waiting <ids>]` | With the word on its input, `{"restored", "said"}`; with nothing, `{"copies", "digests"}`, writing nothing. |
| `line <session id>` | `{"line", "tension", "flags", "alert", "now", "spent", "units", "unapproved", "parts", "faults", "tasks", "check", "waits"}` where the watch recorded the live file; where none is written yet, the same as the frame stands with no sentence (`hooks.as_it_stands`), writing nothing; else `{"line": null}`. Spend comes said (`words.spent_said`) and time in `units` (`words.TIME_UNITS`), so the band words neither, and `check`, the person's own switch at once, is said only where there is no row (`__main__._check_said`). |
| `stop <session id>` | `{"stopping"}`: where the session's check runs behind the prompt, the mark it halts at as at the person's off; never refused while a call is out. |
| `contract check\|canon <file>` | The shared check of one frame file, `{"ok", "fault"}` on a line and exit 1 where it fails, or its canonical text. Run from anywhere, as another client runs it ([the shared cases](#the-shared-cases)). |
| `status` | The whole frame as text, every row with its state, and a task not passed with why and the way on. |

- **Digests.** The band works out a digest only to see that a proposal changed, and asks `show` again where it did; the writer is held to `show`'s.
- **The rules, read first.** The band registers `propose` once, after `where` answers or `WHERE_WAIT` passes, its description `LABELS.tool` and the rules `where` gave, so a session reads them before its first call (`tests/propose-rules.txt`).
- **The tool's schema.** `SCHEMA` in `labels.ts` asks for `title` alone, its lists held to `ledger.py` by a test. Its descriptions tell each rule a row's words meet, the way rests point and a command's time, so a first send can meet them (`tests/test_short_answers.py`).
- **The band's gate.** Each ledger carries `asked`, the person's request, and `laid`, the digest `propose` last answered for it, to a title alone or beside a whole answer's faults (the `laid` atom); a change to an open proposal keeps `asked`.
- **The request** is every message since the last plan was approved or withdrawn, or since `propose` answered `afresh`, a long paste folded (`frameloop.folded`, `frameloop.requestOf`). A plan proposed again with a reason goes under the request it was approved under (`approvedAsked`), until an `afresh` answer clears it, and its prompt says so (`LABELS.laidUnderApproved`).
- **Sent again.** The band keeps a draft's fields by session (`frameloop.fieldsText`), and `propose` reads an older band's `--again` as no flag, since no plan it could keep is sent back.

#### The live file

What the hooks write for the band at each event, and what `line` answers from it.

- **The live file** is the hooks' own write at each event (`machine.set_live`): `line`, `tension`, `flags`, `alert` with `checked`, `at` and `watch`, with `spent` and `unapproved` kept through every write.
- **The run's fields.** While a run goes on it holds `now`: `said`, `began`, `at`, `until`, `pid`, `writer`, `records` and `tokens`.
- **Its line** is the last turn's end's own (`hooks._said`), so no other event's sentence or other hand's line is carried on.
- **A plan's parts** (`hooks._parts`) tell the band the root is a plan, so it counts tasks; it names no piece or part, and says the switch once where work waits on it (`LABELS.offWaits`).
- **Its flags** are `hooks.FLAGS`.
- **A standing fault** reaches the person's message once, where it first shows or its words change, kept under the turn row's `standing` (`hooks._standing`, `hooks._fresh`). The session is told it every time, and the live file keeps it under `faults` for `/frame-loop`.
- **The alert** is the first thing an event told that the tool could not do or another hand did, else a turn that declared no piece. A start and a prompt set it anew, a turn's end keeps one a turn's end set (`checked`); a call that told nothing leaves it, but `line` drops another hand's switch once the person's own stands since (`words.foreign_switch`, `watch.switched_since`).
- **What is the person's own** (`words.OWN_THINGS`), changed by another hand, is one sentence, `words.FOREIGN_OWN`; the switch's ends with the check as the person set it, in the switch's own words (`words.foreign`).
- **Null where there is none.** `line` gives `alert`, `now` and `unapproved` as null where there is none, and a dead run's `now` with `ended`. The band asks again whenever the file's text changes and after its own switch, which writes no live file; switched on, a task written skipped is told open (`__main__._switched`).

#### The picker and the band's line

These keep [the picker and its keys](docs/proposing.md#the-picker) and [a change at the prompt](docs/proposing.md#n7); the page tells what each shows, and these the code that keeps it.

- **The picker is pure.** `picker.ts` is `(state, event) -> (state, effects)`, `band.tsx` carries the effects out, and `view.ts` draws plain pieces, each made safe to draw (`view.paneScreen`).

#### What the picker shows

How a plan is laid out in the pane, row by row, and what its rows ask.

- **A plan as the person reads it.** A row a task, each piece under it, then each question a part puts (`view.rowsOf`); a piece counts the parts its check reads (`Part.read`), and one resting on nothing asked is extra. The pieces and questions are indexed by their task once, so building the rows grows with the rows, never tasks times pieces.
- **A rest chain is walked once.** `frameloop.restingOn` keeps the first row above a single-successor chain, so later parts that enter it read the answer already found rather than walk the chain again.
- **Where it opens.** On Decide where anything asks, else on Work with the cursor on OK (`view.firstGroup`, `view.openCursor`), so no plan is approved with no task seen, and one enter builds it.
- **In four groups.** `view.groupRows` puts Decide, Work, Found and Checks in that order, the digits counting up the tabs shown with no gap, and Decide draws OK, as every group does once nothing is left to answer (`view.okShown`). The bar leaves out an empty group (`view.groupsOf`).
- **Layer, role, provenance and status** decide no state, and the picker shows none of them. A row's tick covers its labels all the same (`claims.claim_tick`), so another hand's change to one unticks the row.
- **What was found** stands in Found alone, and under `d` of each row that rests on it (`frameloop.proposalOf`). A declared item nothing rests on asks as `Your words: …`.
- **Its counts.** The bar counts what is left to answer in Decide, the pieces in Work and the rows elsewhere, with no naught (`view.groupCount`), and the closing line the tasks (`view.tasksOf`).
- **Answers kept.** A proposal that takes another's place keeps each `Yes` whose row's words and question stand, without the picker's number in its key (`picker.keptKey`).
- **A plan laid out again.** Each row it would leave out stands in Decide under what the person takes on, answered yes like a risk (`view.rowsOf`, `proposal.leaving`). The header counts what it adds, revises and carries, and Checks marks a check the plan held in the same words Kept or with the one it replaces (`proposal.revision`, `view.beforeOf`).
- **One line under a row.** Enter opens one `Input` (`Open.changing`): an empty Enter on a row under review answers yes, words go through the band's own submit, and esc or the ring moved off sends nothing.

#### The picker's queue and its close

How proposals wait, how one closes, and what the session and the band's line say meanwhile.

- **The queue.** One proposal is open, the rest wait, and a re-proposal for the same place and kind, or any while the person's change stands, takes the older one's place.
- **A change.** A line sent while the picker is open reaches the session as the person's change (`picker.changeTold`), and the picker is closed until the main turn ends (`turned`). `withdraw` works only while that change stands.
- **Closing.** OK, a change and esc close it, esc first backing out one layer (`regain`); closed by esc, it waits with its answers until `/frame-loop` (`Open.aside`).
- **What each prompt says** once a session has proposed: what the picker holds, that nothing of it is approved, and to build nothing toward it. The band's own submit of a change sends the person's words alone, with `asUser`, and its `classic.UserPromptSubmit` hook adds the rest for that prompt alone, as a plugin's own `prompt.submit` hook does not see its own submit.
- **The band's line** draws the first state that applies, or nothing: what runs, a warning, the approval's line dim for `CLOSING_SECONDS`, then the flags that ask for the person's eye (`restFlags`). It never draws the counts or the spend, which `/frame-loop` gives, and the `propose` call is one quiet line in the transcript (`ToolUse`).
- **A settled plan** leaves the files changed while no piece was carried, and that notice as an alert, to the block that told them (`alertOf`).
- **A row marked no.** n marks any row but what was found No (`declined`), and y takes it back. OK then submits the rows marked no as the person's change to the whole proposal and builds nothing (`picker.declineText`, the band's `sendDeclined`), and a plan sent again about such a row is read as a fresh one (`__main__._fresh`).
- **An early OK** builds nothing while rows are still to answer, and how many are left stands under it until none is (`picker.ts`'s `early`, `LABELS.okLeft`).
- **o in every state.** The band's `ui.key` hook takes o whenever the pane holds the keys and no change line is open (`picker.paneKey`), so an o pressed while no Button draws it never hands the keys to the host's prompt.
- **OK waits** where `approve` answered `busy`, as a call was out or the lock held, drawn dim with why (`Open.waits`). The band sees no call end, so OK is offered again after `WAIT_AGAIN_MS`, and a press during the call waits once more.

#### Gadfly and the writer

These are the contracts with the two programs the check calls; [what it needs](docs/setup.md#what-it-needs) tells people what to install.

- **Gadfly's commands.** `reading.py` runs `gadfly firm` on a frame in a run's folder, with the unified battery and no maker, and reads evidence again with `gate` and `report`, an exit 0 alone (`reading._gadfly`).
- **Whole runs.** Gadfly reads again no run cut short, so a reading asks whole runs, and a test keeps one only through `scene.keep`.
- **Read again once.** What `gate` and `report` give from a kept reading's records is kept in `stood.json` by their digest and Gadfly's version, read only where the watch vouches for its bytes (`reading._kept_of`, `watch.own` with `strict`). Records that moved, a new Gadfly, or a row claiming another outcome are read again, so a pass still counts only on evidence that stands.
- **Its floor.** A Gadfly older than `reading.FLOOR`, or none, is refused (`words.NO_GADFLY`); its schema at the floor is `tests/gadfly/frame.schema.json`, held by `scripts/with_gadfly.py`.
- **The one rule for a reading.** A kept row counts only where `reading.stands` holds it: its runs
  in a run's own folder, its records that folder's digest, and its frame the row's own, read among the plans the frame names (`machine.readings`, `account.current`). With the check on, it reads again to its outcome.
- **The writer's calls.** Code up to `account.SECTION_CHARS` is one call, else a call a file, and a page a call, or one a section past that size; `account.WRITERS` run at once.
- **A line of one file** is read only for a piece whose own work is in it, shown with the file's name (`words.PAGED`).
- **The context before** a piece's first turn is no trial's to cut, and is told near the change alone (`account.Scope`, `account.REGION_LINES`). In Python every top-level statement that is no function or class stands in it, its imports among them (`account._python_spans`).
- **Status at start.** A session is told the frame as `status` prints it, with how to propose, cut to `hooks.START_CHARS`.
- **Luna's question** carries no fallback setting, Claude's models' alone (`reading.py`).
- **The writer** is the person's own `claude -p` with `--tools`, `--safe-mode`, `--setting-sources`, `--settings`, `--strict-mcp-config`, `--disable-slash-commands`, `--no-session-persistence` and `--max-turns 1` (`account._write`); on Windows a batch file runs through its PowerShell script, or not (`host.program`).

#### Formats kept on disk

Each file the tool keeps, in the machine folder or beside the frame, as a rebuild must read and write it; [where your ticks live](docs/trust.md#n35) tells people where the folder lies.

| File | Holds |
| --- | --- |
| `approved.json` | `{"version": 1, "ticked", "sets"}` (`approval.text_of`); past `approval.TICKS_BYTES` it is no ticks. |
| `approval-journal.json` | One approval cut short: each file it writes with the digest before and text after, the aside, and the hand entry's names, ticks, sets and unticked ticks, and when (`proposal.journal`). Written before the first write and removed once the watch seals it or recovery finds it cannot finish. |
| `switch`, `filters` | `on` or `off` and a newline; anything else is off. |
| `proposals/<id>.json` | A plan as `ledger.build` makes it: `id`, `kind` `piece`, `place` `""`, `title`, `items`, `holds`, `reason`, `found` and the `ledger` whole, with `plan` where laid out again, and for an amend `amend`: its target, the id it replaces and the one it gives, the row and its base. For a plan past the open ones, `closes`: each open plan it may close, by `plan` and `words`. Ids count up from 1. |
| A ledger, in a plan | `ledger.KEYS`, an item `ledger.ITEM_KEYS` with values from `ledger.ROLES`, `ledger.PROVENANCE`, `ledger.STATUSES` and `ledger.CHECKS`; a step of the order holds `words` and `carries`. |
| `readings.jsonl`, `readings/<digest>.jsonl` | A reading a line: claim, step, prediction, tree, outcome (`machine.OUTCOMES`), trials, and the evidence `runs` and `records`, the flat file holding the joined plan's and each other file its plan's (`machine.plan_folder`). |
| `accounts/`, `accounts/<digest>/` | An account by its place's two ids and its scope's and rules' first twelve hex: version 2, the rules whole, the writer's `calls`, the lines with their `pages`, `dropped` and `sent` as `{line, fault}`, and `scope`, the flat folder holding the joined plan's and each other folder its plan's (`account._name`). `part-<digest>.json` keeps each writer call's answer, with what it sent back, for a turn's end out of time. |
| `runs/` | A folder each Gadfly run: its frame, named for the claim, step, tree and sides, each span with its two trees, and its records under `runs` or `runs-again`. |
| `log.jsonl` | A JSON row a line: each prompt's snapshot, each turn's end with its line, the watch's head and `owed`, the `carries`, `done`, `marker`, `stray` and `gadfly` rows, and `ended` where a turn's end began, with the rows it is about to read, its process and the cut turn's ends it took. Past 4 MiB it keeps its last 1 MiB. |
| `snapshots`, `objects/` | The chain's newest commit, and the git store of every snapshot (`work.mark`). |
| `index` | The tool's git index between snapshots, kept whole through `watch.kept` and read only where `watch.own` vouches for its bytes; an index gone, empty, cut short or written by another hand is replaced from the person's. |
| `starts.json` | By row, the chain's commit at which the hooks first found it ticked. |
| `holds.json` | The last result of each check that did not hold (`machine.RISES`), with `across` for a contract. |
| `.frame/retired/<hash>.json` | A plan retired from the frame whole: `version`, `place`, `plan`, `claims`, `holds` and `found`, named by its text's digest (`proposal._left_texts`). Never read as a frame. |
| `hidden/` | The paths a snapshot holds though git hides them; not watched. |
| `retired/<hash>.json` | The person's ticks of a retired plan, out of `approved.json`, under the name of its file in `.frame/retired/`. Never read by the check. |
| `live/<session id>.json` | The band's line, as the live file gives it. |
| `behind/<session id>.json`, `waiting/<session id>.json` | A turn's end whose check the band runs behind the prompt, due and then owned by its process; and the session's prompt that waits for it. Each taken out by its owner. |
| `stood.json` | The outcome Gadfly read again from a kept reading's records, by those records and its version, the newest `reading.STOOD_KEEP`; a hook's own write, its bytes in the watch. |
| `addresses.json` | Each done's address by the release before and this one, by a digest of the form, commit, place, words, rows and paths (`piece._translated`), the newest `machine.ADDRESSES_KEEP`; a hook's own write, its bytes in the watch. |
| `recoil-v1.json` | The history for Crossings: `version` 1, `project` the machine folder's name, and `rows`, the newest `history.ROWS` readings made now while `CLAUDE_RECOIL` is `memory` or `ask` (`history.keeping`), each its row's id, the run's folder, its records' digest, `task` or `part`, the prediction, the outcome, and the baseline's and repeat's levels or null (`history.row`). A hook's own write, its bytes in the watch, and one another hand wrote is never taken on; nothing of frame-loop reads it back. |
| `watch.json` | Each event's entry, the files' states, the calls out, what counts as the person's, the newest approval's number, the digests of the last `watch.ROWS` log rows, and of the bytes each hook write of an account, a reading, `holds.json`, the chain head or a session file left. |
| `watch.lock`, `commands.lock`, `mark.lock`, `reading.lock` | The watch's lock, held through a write; the commands', held while a turn's end runs commands and commits its turn; the mark's, held while any snapshot is committed and the head written; and the reading's, held while it reads. Never deleted. |
| `writer/`, `withhold.json` | Where the writer runs, and the patterns Gadfly withholds. |
| `~/.frame/loop/claude/sessions/<session id>.json` | The last `machine.SESSION_PROJECTS` projects a session worked in, latest last, and under `started` the one its last start was in. Every later event of the session takes the repository of the host's `CLAUDE_PROJECT_DIR`, which no shell moves and the band's calls run in (`hooks._host_project`); where the host names none, it takes `started`, only where the bytes in a project's watch are the file's own (`machine._session_held`). |
| `drafts/<session id>.json`, in the host's data folder | The session's last ledger's fields, with the request and the prompt's digest, for `propose`; never deleted. |
| The host's store | `word:<folder>`, the person's word; `kept-digests:<folder>`, read once to take the word from the copies. |

- **The format.** `machine.FORMAT` numbers the form of the records in the machine folder, and `machine.root_of` gives each format its root. Format 1 keeps `~/.frame/loop/claude/`, as released, and a later format a root of its own, so no two formats share a folder.
- **Two shapes pinned.** `tests/test_format.py` reads `watch.json` and a session's file as one session's events write them, and fails where either shape changes while the number stays; a key only another event writes is outside it. Every other record here is held to the number by this rule alone: a change to its shape raises `machine.FORMAT` too.
- **A released shape** is never edited: a later format pins its own beside it.
- **A raised number** starts on an empty root, with no approval or record kept, unless its release brings the old folders across.

---

### Source map

Which file holds what, and the names to look for.

| Path | Holds |
| --- | --- |
| `frameloop/__init__.py` | The package, with its docstring alone. |
| `frameloop/words.py` | Every sentence, as a template; `TOLD` sets them out in order. |
| `frameloop/cells.py` | Text measured in a terminal's cells, as the band's `cells.ts` measures it: the table of wide characters, the characters a person sees, and a cut between them. |
| `frameloop/host.py` | The system's forms: the home, held folders, no-follow reads, locks, processes, shells, whole replacement, Windows ACLs. |
| `frameloop/claims.py` | The frame file read and checked; ids, digests and ticks; the tree by place. |
| `frameloop/ledger.py` | The ledger: its prompt, its form, the plan built from it, and what a task reaches. |
| `frameloop/proposal.py` | Proposals checked, kept and found; the writer of the frame file and its ticks. |
| `frameloop/approval.py` | Reads what the person ticked; never writes it. |
| `frameloop/work.py` | The root, the snapshot and its store, the chain, a change's paths, a line's owners, the programs run, and the event's batch reader with the answers it keeps. |
| `frameloop/hold.py` | Commands, path rules and contracts run, a piece's at its done, and what a failed contract opens. |
| `frameloop/piece.py` | A piece from the chain: its turns, footprint, address and owners, and which are judged, owed or open again. |
| `frameloop/recoil.py` | How a piece's row and a task stand, when a task is due, and what holds it open. |
| `frameloop/screen.py` | The secret patterns, and the cut of a change. |
| `frameloop/intent.py` | What the writer must not read · a path's kind (test, doc or code), and code with its comments and docstrings taken out. |
| `frameloop/account.py` | The writer, and the account's form and rules. |
| `frameloop/reading.py` | The reader chosen, a piece's body, each part and task read in one turn, and the evidence. |
| `frameloop/history.py` | The history for Crossings: a row for each reading made now while the person's recoil keeps it, the newest `ROWS`, never read back. |
| `frameloop/machine.py` | The machine folder: the pinned home, the copies of the person's word, and every record. |
| `frameloop/now.py` | What runs now, its counts from Gadfly's records, and the session's `spent`. |
| `frameloop/watch.py` | The watch, a hook's own writes, the band's look, and what counts as the person's. |
| `frameloop/hooks.py` | One function a hook event, from `main`: markers, the block and the recoil. |
| `frameloop/__main__.py` | The command line the band calls, with the person's own hand in it. |
| `hooks/band.tsx` | The band's shell: host events, effects, the pane and the line, the tools, and the look. |
| `hooks/band/picker.ts` | The picker as `(state, event) -> (state, effects)`. |
| `hooks/band/view.ts` | What the picker shows: `paneScreen`, `groupRows`, `groupCount`, `groupsOf`, `fit`, `pageTo`, `heightOf`, `plain`. |
| `hooks/band/cells.ts` | Text measured in a terminal's cells: `cells`, `chars`, `tailIn`, `padTo`, and the table `frameloop/cells.py` holds too. |
| `hooks/band/line.ts` | The line above the prompt, and the `/frame-loop` command. |
| `hooks/band/frameloop.ts` | Each verb's arguments, and each answer and file read back. |
| `hooks/band/labels.ts` | Every fixed word of the band, and the `propose` tool's schema. |
| `types/index.d.ts` | The band's state, as the manifest names it. |
| `hooks/hooks.json`, `hooks/run.sh`, `hooks/hand.sh` | Every event to `run.sh`, which starts `frameloop.hooks.main` with the hook's mark; `hand.sh` starts `frameloop.__main__` without it. |
| `.claude-plugin/plugin.json`, `CITATION.cff` | The manifest and the citation, each with the version. |
| `contract/` | The shared frame cases every client answers alike, with their `VERSION`, `MANIFEST` and README. |
| `tests/bin/` | The stand-in `claude` and `gadfly`, with `.cmd` and `.ps1` forms that keep Windows arguments data. |
| `tests/pinned_home.py`, `tests/scene.py`, `tests/run.py` | The pinned home; a project scene; the suite in its order. |
| `tests/node/`, `tests/band.test.tsx` | The band's plain tests, and its shell under the host's kit. |
| `tests/journeys/`, `tests/journey.py`, `tests/test_journeys.py`, `tests/journeys.test.tsx` | The journeys: each storyboard, the walk through the real hooks and command line that holds what they show and makes the record, and the kit's replay of that record against the band. |
| `tests/gadfly/frame.schema.json`, `tests/frames.py` | Gadfly's schema at the floor, and the frames gathered for it. |
| `scripts/` | `told.py`, `coverage.sh`, `accounts.py`, `frame_schema.py`, `with_gadfly.py` and `make-light.py`, as Commands gives them. |
| `.github/workflows/ci.yml` | The pipeline, which pins the Claude Code version the host's kit tests the band with. The pages name no version of it. |

---

### Gotchas

What is easy to get wrong, and what breaks when it is.

| Area | What to know |
| --- | --- |
| Isolated mode | `python3 -I` puts neither the script's folder nor the current one on `sys.path`. Both launchers add the plugin root by hand, so a project's own `json.py` never stands in for the standard library's, nor its `frameloop/` for the tool. |
| The band runs the launcher alone | `python3 -m frameloop` from the project's folder loads a project's own `frameloop/` or `json.py` first, whatever `PYTHONPATH` says. A test plants one and holds `hooks/hand.sh` to the plugin's. |
| Windows launchers | Git Bash receives Windows paths, so both launchers turn `\\` into `/` before `dirname`. They skip the Windows Store alias and fall back from `python3` and `python` to `py -3`. |
| Exec, never a child | `hooks/run.sh` replaces itself with Python (`exec`), so the host stopping a hook stops its Python too. Run as a child, a killed hook would leave Python running on, its `now` alive (`tests/test_now.py`). |
| Modules at first use | `hooks.py` imports `hold`, `ledger`, `piece`, `reading`, `recoil` and `now` at their first use (`hooks._Later`), and `claims.Tree` and `work.Whole` are plain classes, so a tool call's hooks load only what the watch needs. A test patches the module itself. |
| A refusal is an answer | Exit code 1, with its sentence under `said`. The band shows that sentence, and stderr only where no answer came. |
| The band's words | `scripts/told.py` gathers each text of `labels.ts` written in single quotes, and the words test fails on a text written any other way. |
| The pin comes first | Each test module imports `pinned_home` before anything else, and a test of the suite holds that. Its guard raises `Reached`, which no `except Exception` swallows. |
| The hook's mark | It is no setting: only `__main__.py` reads `IN_HOOK`, and a test holds that nothing else is read from the environment. |
| Writing in the machine folder | Every write a hook makes goes through `watch.kept`; a plain `machine.log` or file write would be told as another hand's at the next event. |
| The snapshot's git | Ask git about a snapshot with `GIT_OBJECT_DIRECTORY` set to `objects/`, and compare the person's index only with `--no-optional-locks`. |
| An event's kept answers | A test that drives several events in one process gets fresh answers only past `work.root`, and one that patches `work.git` passes by the kept answers and the batch reader alike. |
| A clean filter | A filter that hangs holds git until `work.GIT_SECONDS`, which fails the snapshot; a trusted one runs as the person. |
| A child of a command | A child that closes its output or leaves its group may outlive the command, as the stop by group cannot reach it. |
| Several claims | `proposal.SEVERAL` is patterns, not a reading: a row with a list in it, "x, y and z", may say one thing, so it is only named beside other faults, never a send back of its own. Only `propose` runs it. |
| The account's form | A change to `faults` or `formed`, or to anything they use, fails `tests/test_account.py` until `account.FORM` is raised. |
| The stand-in writer | With `obeys`, `tests/bin/claude` writes whatever "write this line:" its input holds, fenced or not. So a test holds what keeps a steering notice out of the account, and only a real writer shows the fence holds. |
| The schema copy | Copy `tests/gadfly/frame.schema.json` again whenever the Gadfly floor moves. |
| The groups' keys | The host gives a pane no left or right key, so the groups take the digits, as the numbered tabs of a terminal's tools, each a Button of the bar, which the host draws as `1: Decide`, its own colon. A row's number is a name and never a key, which a plain test holds. |
| The keyboard and the pane | The host grants `focus` only while the prompt has the keys over an empty composer, so a pane opened from a press, from ctrl+x tab or over text in the prompt opens without them (`seat` `unheld`). A typed `/frame-loop` opens it with them, and a key that is no hotkey hands them to the prompt with no event (`Pane.isFocused`). |
| The ring | A `$.ui.focus` asked inside a `ui.focus` hook does not land, so `ringTo` asks again after `$.clock.sleep(60)`. The host keeps its place by position, so every `focus` effect waits for a drawing made after its event, and `h` or `d` takes the same road. |
| A tall pane | The arrows move the host's ring only while the drawing fits the pane's body, else they raise `ui.scroll`. So `view.fit` never draws more than `bodyRows`, counting the wrapped header and keys line (`footPieces`), and the `ui.scroll` hook turns arrows, a wheel and page keys into moves. |
| Esc in the line | An `Input` hands the keys back at esc, and `closeOnEscape` makes that the person's close. The `ui.close` hook answers `{ value: undefined }` to keep the pane, and `regain` opens it again with `focus`. |
| The keys gone with a line open | The band's clock finds the pane placed but not holding the keys, and dispatches `blurred`, which closes the line with nothing sent and asks no keys back. |
| The pane's rows | An open asked inside a move of the host's waits on that move, so the band's clock opens the pane again where it wants more rows (`paneNow` with `grow`). |
| Drawing is pure | A `ui.render` hook may read state, never write it, and every `read` of one dispatch reads one moment, so an effect carries what it needs. |
| The prompt's hint | The prompt box takes no plugin's hint safely, so the hint is the pane's last line, which says what enter sends once `prompt.edit` finds text there (the `drafted` atom). |
| A text's width | `.length` counts UTF-16 units and `len` code points, never the cells a terminal draws. Measure with `cells` and cut with `tailIn` or `head_in`, or a Chinese row runs past the pane and an emoji is split. |
| Blank lines and padding | A blank line is drawn as a space, as an empty Text takes no row, and each stop is padded to the picker's width for the host's focus look. |
| The band's clock | The `beat` atom moves only while a run goes on, so nothing is drawn again at rest. |
| The host's kit | It raises no `ui.close` of the person's and lands no `$.ui.focus`, so its tests stand a pane gone from `ui.panes` for a close, hold `autoFocus` drawn, and take `{ plugin: '*' }` for the host's move. |

---

### Docs

The README is the short way in, and `docs/` holds the detail for people. A page tells the reader what a thing is, when to care, and what happens; code names, internal procedures and what a test guarantees stay in this file. What a run showed is kept beside the release, and no page holds it.

| Page | Shape |
| --- | --- |
| `README.md` | `# frame-loop` with the icon, badges, a lead, the drawn schematic with its alt text and caption, four to eight bold-label bullets; then `###` sections under `---` rules in a fixed order, and a footer that maps every page of `docs/`, this file, `CONTRIBUTING.md`, `SECURITY.md` and the licence |
| `docs/words.md` | Each of the tool's own words in a line or two, with a link to where a page tells it in full |
| `docs/setup.md` | What the tool needs and how each part is set up, the reader and its variable, and the person's own hand from a terminal |
| `docs/proposing.md` | The sieve and the ledger, the two roads, the picker and its keys, a mismatch, finished plans, and older frames |
| `docs/working.md` | Which piece the work is for, work declared for none, and a piece's own lines |
| `docs/checking.md` | The loop chart, a turn's end in order, who does what, what runs, what is read, and what the person is told |
| `docs/trust.md` | The person's word, their project, what leaves the machine with each reader, and the tool's own conduct |
| `docs/limits.md` | Where it runs and what it cannot hold, and nothing else. A fault is no limit, nor is what a test or a real run can settle |
| `docs/told.md` | Made by `scripts/told.py` from `words.py` and `labels.ts`, never by hand |
| `AGENTS.md` | Rules, commands, the invariants and contracts, where the code is, and what is easy to get wrong |
| Release notes | A few sentences of what the release is and what moving to it asks, then its commits since the last tag, a line each by hash and subject. No limits, install or citing: the pages hold those |

The layout rules, as `tests/test_pages.py` holds them on every page above but `docs/told.md`:

- **Limits.** A paragraph or a lead holds three sentences at most, a bullet two, and a sentence forty words. A code span and a «quoted sentence of the tool» count as one word.
- **Plain words.** A sentence holds one thought, in short plain words, about 25 of them. No marketing words.
- **Shape.** A page starts with `# Title` and a lead, and every `###` section stands under a `---` rule and opens with a lead, never a heading, table, list or code block. Parts are `####`.
- **The README.** Its sections come in a fixed order, it holds no Mermaid chart, and its footer names exactly the pages of `docs/`, this file, `CONTRIBUTING.md`, `SECURITY.md` and the licence.
- **Links.** Every relative link of a page and of this file leads to a file and a heading that exist.
- **The loop chart** in `docs/checking.md` keeps the house style: `layout: elk`, `look: neo`, the wrapping width and padding, `themeCSS`, a title and a detail in every node, a dashed optional path, translucent fills by role, and a caption.
- **Who reads.** Trust and setup name the two readers and `FRAME_LOOP_READER`, both training on nothing, and no page names a tier or a name that allows training.
- **No one person.** No page, nor this file, tells a thing about one person. The person is "the person" or "they", never a pronoun of one sex.
- **Long lists.** A run of more than ten bullets in this file is split under `####` parts.
- **Home paths.** No page names a folder of the home but the tool's own `~/.frame/...`.

How a page is written:

- **Tables** are only for lookup, a cell a sentence or two. Run-in lists hold other facts, and an ordered list holds an order.
- **Code blocks.** Explain before a code block, and put no comments inside it.
- **Alerts and links.** One alert is the most in a section. A link appears once per page, links to different anchors counting as different, and the README's footer repeats the body's links.
- **Move text, never drop it.** Where a page and the code disagree, the code wins and the page is mended.
- **Checking a change.** Count a docs change first, in paragraphs, sentences, cells and links, then check it against the page before, fact by fact. Before a release, a reader with no context answers questions from the pages alone, and the answers are checked against the code.
- **Tests for a docs change.** A docs-only change runs the tests that read a page, including `tests/test_pages.py`; `tests/test_words.py` is run for `docs/told.md`. A code change still runs the full suite.
- **This file.** An entry names what it protects: a page's heading, a contract, or the failure it prevents, with the code that keeps it. One that names none goes under [Not yet justified](#not-yet-justified) until it does or is dropped.

---

### Tests and the pipeline

The tests use stand-ins and temporary homes alone, with no network and no model. The pipeline, `.github/workflows/ci.yml`, runs on each push to a branch but `main`, each pull request and by hand, its actions pinned to their releases' commits. Since `main` moves only by fast-forward to a commit it passed, neither `main` nor a tag runs it again.

- **Tests stay home.** Each test module imports `pinned_home` first, which pins a home in `tests/.work`, puts `tests/bin` first on PATH, and stops any other child of those names. No test touches the real `~/.frame`, the host's or the system's configuration, or writes in the home outside this repository, the temporary folder and Python's bytecode cache.
- **Links on Windows.** A link test skips where Windows denies the test account a link.
- **The band's tests touch no file.** The host's kit fakes every file, process and the store, and the plain tests read none.
- **What no journey shows is owed.** `tests/journeys/unshown.txt` names each sentence of `docs/told.md` no journey shows yet (`journey.shown`), with the journey to show it. The journeys' test holds the list to the count, so a sentence newly shown or made is taken out or entered.
- **A journey's record is made.** `tests/journeys/records.ts` holds what the real command line answered at each frame, each folder named as the kit names it. `tests/test_journeys.py` fails until it is made again, and the kit fails wherever the band asks otherwise.
- **The suite.** On Ubuntu and macOS, Python 3.9 to 3.15: Ruff's lint and format check, then `tests/run.py` forwards and in reverse.
- **Coverage.** On Ubuntu with Python 3.13, `scripts/coverage.sh`, held to its floor of 100.
- **The band.** On Ubuntu and macOS, with the Claude Code version the docs are tested with: the plain tests, `claude plugin validate . --strict --profile directory`, and `claude plugin test .`.
- **Gadfly.** On Ubuntu, with `midwife` at the floor and at the newest: `scripts/with_gadfly.py`.

---

### Releases

A release is the commit `version: X.Y.Z` and an annotated tag `vX.Y.Z` on it, and each GitHub release is archived under a DOI, so it cannot be redone quietly. A commit before it holds one change, its subject saying that change, as the notes list the subjects. The history is kept as it was made, and commits are not joined before a push.

1. **In vivo first.** Every change that ships runs once for real before the tag, with real answers, a real install or a real session, not only against the stand-ins. A moment too short to reach by hand is made long from outside, the code untouched, and run on the new code and on the code before it.
2. **Both sides.** A feature asked of Gadfly runs for real here against Gadfly's unreleased commit, and Gadfly tags it only after that run passes.
3. **The pages.** Each page's claims are checked against the code and mended, and a reader with no context answers questions from the pages alone (Docs, above). Every known fault is mended and every change has run in a real session before the version commit, and neither is written as a limit.
4. **The version.** The commit `version: X.Y.Z` changes `.claude-plugin/plugin.json`, `CITATION.cff` and the README's status badge, which a test holds to one another.
5. **The tag.** Its message is the title `frame-loop vX.Y.Z`, a blank line, one line of what the release is, and then `Fixed:` and `Added:`, each item a line of its own.
6. **Pushed first.** The branch and the tag are pushed, and the GitHub release, named `frame-loop vX.Y.Z`, is made only when the pipeline's runs on both have ended green.
7. **Its notes.** A few sentences of what the release is and what moving to it asks, with what a session is told now that it was not before (`git diff vX.Y.Z.. -- docs/told.md`), then its commits since the last tag (`git log --format='- %h %s' vX.Y.Z..`). They name no limits, as `docs/limits.md` holds them, and go into the release, never as a file in `docs/`.
8. **What is archived stays.** A release once archived is never moved; a mistake is mended by the next one.

---

### Not yet justified

Entries whose ground is not yet found, each kept until a page, a contract or a failure it prevents is named, or it is dropped.

- **The trials of a part read in one turn.** Today `reading.read` asks a part again, cut, and turned around by code; the removal of the old road's trials may or may not reach them.
- **The watch grows.** The proposals and accounts the watch keeps grow with use, with no bound and no failure named.
