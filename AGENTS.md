# Repository guide

This file is for the maintainers and agents who change frame-loop: the rules every change keeps, the commands, what must stay true and the code that keeps it, where the code is, and what is easy to get wrong. People read the [README](README.md) and `docs/`, which say what the tool promises; this file ties those promises to the code, and holds the contracts with programs outside it and the formats it keeps. Keep the code no bigger than the idea, with plain words and small functions.

The pages and this file together are meant to be enough to build the tool again: the pages fix what a person meets, and this file the parts, their contracts, the formats on disk and the rules between them. An entry stays here only where it protects something it names: a promise of the pages, a contract, or a failure it prevents. What was once decided and kept for no other reason goes to its commit or a release's notes, and an entry whose ground is not yet found waits under [Not yet justified](#not-yet-justified).

---

### Standing rules

These hold for every change.

| Rule | Detail |
| --- | --- |
| Standard library | Python 3.9 or later, nothing installed; the band is TypeScript the host loads, with no package. `host.py` alone asks which system it is, and `claims`, `machine` and `work` branch on its `WINDOWS`. No module opens a connection but `router.py`, to the person's own model router on this computer; every other model is reached through the `claude` command ([nothing beyond them](docs/setup.md#n41)). |
| Every system | macOS and Linux keep their POSIX forms; Windows uses its account profile, byte locks, reparse-point-safe handles, ACLs and system tools. The pages promise macOS and Linux alone, as the pipeline runs on no Windows ([where it runs](docs/setup.md#n43)). |
| House rules | Ruff 0.17.4 reads the Python as 3.9, with lines at 120 and `E`, `W`, `F`, `I` and `B` selected (`ruff.toml`). Branch coverage of `frameloop/` stays at 100%, the hooks' own processes included (`.coveragerc`). |
| No settings | No name of the environment is read as a setting but three: `machine.PIN`, `machine.IN_HOOK` and `CLAUDE_RECOIL` in `history.keeping`, and the host's `CLAUDE_PROJECT_DIR` (`hooks._host_project`), `CLAUDE_PID` (`unfinished.runs_in`) and `CLAUDE_PLUGIN_DATA` (`band.tsx`) are read as its contract. The rest passes to Git children as it is, less Git's pointer names (`work._git_env`). |
| One module of words | Every sentence the session or the person meets is made in `frameloop/words.py`, and the band's fixed words are in `hooks/band/labels.ts`. `scripts/told.py` makes `docs/told.md` from both, and `tests/test_words.py` holds their count under `SENTENCES_BOUND`, which only the person moves. |
| Plain words | What the person reads keeps the words of [What the person reads](#what-the-person-reads); code, frame files and state names keep their own. |
| Nothing by colour alone | Every state is told by its words and glyphs, and a test reads the picker with every tone taken away (`view.plain`). |
| A hook never breaks the session | A hook catches every error and says `words.broke`, with what the system said of it (`hooks.main`, [never breaks your session](docs/trust.md#n40)), and notes where it broke (`hooks._note_broke`); with no Python 3.9, `hooks/run.sh` stands aside in silence. |
| The person's own hand | Ticks, the switch, filter trust, who reviews, the lens ticks and one more attempt are written only through `hooks/hand.sh`, at the person's press or typed command; no hook calls the writers. |
| Deletes | The tool deletes only files it named itself in the machine folder, and nothing recursive, and a test removes whole only the temporary folders it made itself; an approval deletes its own journal once the watch seals it, its writing failed, or recovery finds it cannot finish or was not sealed. |
| No write through a link | Every folder on the way is held open while it is used, so a folder swapped for a link is not followed. |
| No model in a test | `tests/bin` holds a `claude` that calls nothing, and the pin stops any other child of that name and a connection to the model router's own port. |
| One rule for an answer | What stands for a row is read through `steps.answered` alone: the kept review at its step's address with what other steps showed (`wider.there`), or a pass an older release kept there. The rows of a finished plan stand as `finished.json` kept them (`finish.taken`). |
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
python3 tests/live/run.py [<walk> …]
python3 tests/live/run.py --covered
python3 tests/live/texts.py --write
python3 tests/test_git_once.py --write
python3 tests/test_contract.py --write
python3 scripts/told.py > docs/told.md
python3 scripts/reviews.py <project folder>
python3 scripts/reach.py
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
| `python3 tests/live/run.py` | Walks each case of `tests/live/walks/` through the real Claude Code in a real terminal, and holds its screen to what the case expects. A stand-in answers for the API, so no model is called; it needs `claude`, `tmux` and `git`. |
| `python3 tests/live/run.py --covered` | Whether the last such run holds for the code as it stands: every case of every walk passed since the code last changed, and since that walk did. |
| `python3 tests/live/texts.py --write` | Makes `tests/live/texts.txt` again after a whole live run: each text of `docs/told.md` with the walk that shows it or tells it to Claude, or the reason none does, which a hand writes beside the test that holds its words. |
| `python3 tests/test_git_once.py --write` | Makes the golden files of `tests/git-once/` again from the records, only after a change meant to move what the chain, the pieces or the person's lines give. |
| `python3 tests/test_contract.py --write` | Writes `contract/MANIFEST` again, only after a change to the shared cases, with `contract/VERSION` raised. |
| `python3 scripts/told.py > docs/told.md` | Makes the page again after any change to `words.py` or `labels.ts`. |
| `python3 scripts/reviews.py` | Each review kept for a project, the oldest first: who answered it and what it took, or why there is none, then its answer for each row and each lens, what each plan's work added with what was not reviewed of it, and last each attempt of a reviewer asked once a step. It calls no model and writes nothing. |
| `python3 scripts/reach.py` | Starts one real session, a stand-in answering for the API, and holds each text of the band's tools, as sent, to `labels.ts`. It calls no model, and needs `claude` and `node`. |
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
- **A change of state says the new state,** as «frame-loop: check on» (`words.switched`).
- **The state and its cause.** `/frame-loop` and the band show where things stand, and a task's row says its state and cause, never advice: one no piece rests on says `words.BLOCK_NO_PIECE`. With no plan `/frame-loop` says to ask for work (`line.ts`'s `noPlanText`); the status tells each task as the block does (`hooks._task_rows`).
- **An error says what went wrong and what to do,** the fix last, in the one fault shape (`words.FAULT`). A fault with nothing the person can do goes to the session alone (`hooks.Aside`).
- **Nothing only a developer understands.** Pieces and parts stand under `d`, and a line names a file of the tool's own only where the person has to act on it, as `watch.lock` (`words.hand_unopened`).
- **A long task shows progress,** a spinner with a count that moves (`words.now_command`, `words.now_review`, `words.spent_said`), and a pane has its way out on screen, as `esc close`.
- **One word for one thing.** The nouns the person meets are those `docs/words.md` tells, each by one name everywhere. A piece of the code is a step in every text, for the session too, but where `contract/` fixes the words (`tests/test_session_wording.py`).
- **No row goes back for its length.** The tool asks for short ones (`SCHEMA`), and each reaches the person whole, in the words it came in. The reviewer is asked the row's own words, so what the person approves is what is answered.
- **Two views, never mixed.** A stop's reason is the person's block alone, and the band and its alerts are drawn from the person's lines.
- **Keys that act.** The picker's last line holds the keys that act at the cursor, each as `y: yes` in one colour, never without its word (`band.tsx`'s `keyDrawn`), and with the pane holding the keys they fit one row of 81 columns. Without the keys it first says what a line typed at the prompt is, or what enter sends once words stand there, and how to reach the keys, and may take a second row, each piece whole (`view.footPieces`).

#### The parts and how they talk

frame-loop is three programs the host starts and one it calls, around one folder of its own on the machine. They talk through files and the JSON a command answers, never through a shared process.

- **The hooks.** `hooks/run.sh` starts `frameloop.hooks.main` in isolated Python, one function a hook event. They snapshot the work, keep the watch, run and judge the pieces declared done, and write the band's line.
- **The band.** `hooks/band.tsx` is the hooks module the host loads: the picker, the line above the prompt, `/frame-loop`, and the `propose`, `amend` and `withdraw` tools. Every write to the project or the machine folder goes through `hooks/hand.sh`, or through `hooks/run.sh` where it tells the hooks what the host raises no event for (`hookTold`); itself it writes only the session's drafts and the host's store.
- **The command line.** `frameloop/__main__.py`, started by `hooks/hand.sh` without the hook's mark, keeps proposals and writes what the person approved, answering in JSON. In a session the band is its only caller, but for `status`, which a text cut short names to the session (`words.MORE_LINES`).
- **The files.** A project's records lie in its machine folder, `~/.frame/loop/claude/<name>-<hash16>/` (`machine.py`); the frame file lies in the project's `.frame/`, a retired plan lies in `.frame/retired/`, and the person's word in the host's store. A session's own file lies under `~/.frame/loop/claude/sessions/`, and its drafts in the host's data folder.
- **Git.** Each snapshot is committed into a git store of the tool's own beside the project's (`work.py`), and a piece's work is read back from that chain alone.
- **The reviewer.** `review.py` asks who reviews once for each finished step, through the person's own `claude -p` or their router (`router.py`), with the step's change beside its rows, and keeps the answer at the step's address (`review.name_of`). A lens with a reviewer of its own is one call more, and so are the lenses that read documents, and a plan's look in its other steps (`wider.ask`).
- **What stands.** `steps.py` puts that answer, what another step showed or an older release's pass on each row, and `recoil.py` makes the tasks above stand by the steps under them, with nothing asked.
- **The watch.** Each hook event and each write of the command line is held against `watch.json`, so a change to a file the tool decides by is told with whose hand made it (`watch.py`).

#### What the person reads

These keep what [the block](docs/checking.md#n23) and [inert text](docs/trust.md#n39) promise of the screen. What the tool shows and says follows clig.dev, as [what a person is shown](#what-a-person-is-shown) sets out, so a person, a script and another model read it alike, and `tests/test_words.py` holds the words.

| Say | Not |
| --- | --- |
| passed | fulfilled |
| failed | a gap |
| not read | not checked |
| open again | changed since its last check |
| extra | not asked for |
| the check, for all a turn's end does | the review, which is one step's |
| checked | examined |
| not reviewed | unverified, skipped |
| skipped, for a row no review was asked about | not reviewed |
| closed by you | put to rest |

- **One word a state** in the block, the turn's line, the status and the band alike, with why after the row's words (`words.TENSIONS`, `words.TASK_STATES`).
- **One shape a fault.** Every fault and refusal reads «frame-loop: <thing> · <reason>» (`words.FAULT`), declared whole in `words.FAULTS`, which `tests/test_faults.py` holds to the shape. A turn's end tells its faults last (`hooks._turn_faults`).
- **One colon a line.** No line the tool prints holds more than one colon, outside code spans, «quoted words» and slots (`tests/test_one_colon.py`). A piece set inside a line takes no colon and no dot of its own, and the reviewer's instruction stands apart, as its answers were measured with it word for word.
- **"Claim" never reaches the person.** The picker says "row", and a count needs no noun.
- **A reviewer by name.** A model of their sign-in that one word names is written with a capital, as «Sonnet», and any other as whoever serves it writes it (`words.model_said`). The verb takes either spelling, and the file keeps the command's.
- **A version beside a name.** Such a name stands with the version Claude Code tells of it, as «Opus 5.6» (`models.known`), and in a report with the one the answer names (`words.answered_by`). Without it nobody could tell from a report which Opus had read their work.
- **Where the version is from.** Claude Code's own list of its models is asked as a session starts and as the settings open, with no model run and nobody waiting (`models.ask`, `band.tsx`'s `versions`). An answer that did not come leaves what was kept, and with none kept the name stands alone.
- **Spend and time, one rule each.** `words.spent_said` words the spend, for the band too. `words.duration` and `line.ts`'s `duration` word time by the same templates (`words.TIME_UNITS`).
- **The session's own channel.** What the session alone needs goes as context, or in the result of `propose`, which the band hides from the transcript; else one plain line serves both. There «closed by you» reads «closed by the person», or the session takes «you» for itself, and a switch told after the start says «check now on» (`words.to_session`).
- **A new key,** or a new meaning for a known one, says why no known pattern fits.

#### Lengths and cuts

Four rules hold for every length, width and cut the tool makes. The screen's standard tells people the first three: their own words are never cut (1), the tool's own are shortened only where they cannot fit (2), and a failure is never cut (3).

- **A width from the screen (4)** where the code can know it; where it cannot, the state comes first and free text after it wraps by itself.
- **The block** (`words.pieces_block`) knows no width: its state first, each task's or row's words whole, nothing padded after, and the words of every line start in one column (`words._laid`). A reviewer's sentence stands there on a line under its row, in guillemets, cut past `words.SENTENCE_CHARS` (2) (`words.sentence`).
- **The picker** is the pane's `bodyColumns` wide, at most `view.MAX_WIDTH`, and all in it wraps under its own first word. In a pane too short for it all the blank lines go first (`view.tight`), then `view.fit` windows the list and counts what is out of view (2), the cursor's row first or a page of it.
- **Measured in cells.** Every width, pad, cut and wrap of the picker, and the block's column of states, counts a terminal's cells by one table on both sides (`cells.ts`, `frameloop/cells.py`), never `.length` or `len`. A wide character or emoji takes two and a cut falls between whole characters.
- **The band** is cut at its end by the host: a warning wraps (3), a row to each of its lines (`view.shownLines`), and every other line puts its state and counts before any quoted words (2).
- **A list stops at five** in a line the person reads (`words.listed`, `words.SHOWN`), and so do the rows not as ticked. A line the session alone reads may keep the whole list.
- **The request, cut by the person's choice.** Against rule 1, it keeps their newest messages and folds a long paste to one line (`frameloop.requestOf`, `sentMore`, `folded`), a bound the person chose, and says what was left out.
- **Found's files** take at most a third of the picker's width, a path cut from the left at a slash, several as the first and «+N» (`view.filesIn`); `d` shows them whole (2).
- **Counted or cut too (2):** the rows left out under their question (`view.LEAVES`), the value a fault got and a finished plan's first task (`words.GOT_CELLS`), an attempt's name (`words.AGAIN_CHARS`) and each text of an event, the person's too (`hooks.TOLD_CHARS`). A last line with too little room leaves out whole the tabs' digits, then its page keys (`view.inFewRows`).
- **A new length, width or cut** names the rule that allows it, in a comment beside it and in this list.

#### The person's word and their own hand

These keep [your ticks and your switch](docs/trust.md#n29) and [your word put back](docs/trust.md#n32): only the person's own press or typed command approves, switches or trusts a filter.

- **The writers,** `proposal.tick`, which writes `approved.json`, `machine.set_switch`, `machine.set_filters`, `machine.set_reviewer`, `machine.set_lenses`, `machine.set_documents`, `machine.set_left_open`, `once.give` and `once.anew`, are called by the command line alone, and each write is recorded in the watch (`watch.hand`).
- **Where they refuse.** `approve`, `switch`, `filters`, `reviewer` and `again` refuse inside a hook, which marks every command it runs with `FRAME_LOOP_IN_HOOK`, and while a call is out, looked for again under the watch's lock (`watch.hand` with `strict`). A check's command is a call out while it runs (`watch.commanding`), so one that takes the mark out of what it starts writes nothing either.
- **Another project's calls.** A session is watched in each project it worked in, but a call it begins elsewhere is out
  here only where its shell stands here or it names this project's folder or machine folder (`hooks._touches`). Else a
  long command there would keep the person's OK waiting here.
- **A worktree inside** the project is such a place too, though its folder lies below this one
  (`hooks._worktree_inside`). A call begun there is out here only where it names a path outside that worktree by this
  project's name, or steps up by `..`, or each long test run there would keep their OK waiting here.
- **A session that moved.** The host goes on naming the folder a session began in once it entered a worktree, so the
  band names the one it works in now with each event it passes on (`band.tsx`'s `rooted`, `hooks.ROOT`). Before a call
  the host passes nothing added on, so that event goes where the session's last one went (`hooks._works_in`).
- **A call let go.** A call whose later hook never comes is let go as its turn ends and at its session's next prompt, or
  after `watch.CALL_SECONDS` (`watch._less_ended`, `watch._age`). When that turn ended goes with the event (`hooks.ENDED`), so a check
  that ends once the next turn runs lets no call of that one go.
- **A crashed session's call.** No event ever says that it ended, so each prompt, each turn's end and each write of
  the person's own hand first lets such calls go (`unfinished.let_go`). Only a session whose process is gone for sure
  loses them (`host.gone`); where the host named none, or the session began again since its last message, they stay.
- **An agent's call** stays out past both while its agent runs, so their OK waits for what that agent still does. The
  band names those agents (`band.tsx`'s `agentsOn`), a workflow's by the turns it heard begin, as no list of the host's
  has them, and where nobody names any, each agent's call stays.
- **A turn with no turn's end hook.** One the person stopped, or ended by refusing a call, raises none, so the band tells the hooks at once (`band.tsx`'s `stopTold`), or their OK would wait for a message they had no reason to send. The calls begun before it ended go (`watch.stopped`), but those of each agent still running.
- **Said again with each prompt.** Each carries the same moment (`hooks.ENDED`), for where the lock was held then (`watch._calls`). One sent while a turn runs carries the end of the turn before it, and lets none of its calls go.
- **The word.** The band keeps the text of `approved.json` and the switch under `word:<folder>` in the host's store, as `approve` answers it, and the switch's half alone as `switch` does (`band.tsx`'s `keepSwitch`). It looks as a session starts, at each prompt, before each turn's end hook, as each main turn completes, and right before an approval is written, so no other hand's change goes into the word with it.
- **A look** waits for any write of the band's own under way (`band.tsx`'s `inTurn`), then puts back each copy that differs from the word, never the watch's record, and tells which (`words.restored`). The record heals only through a hook's recorded hand, the band's look, or an anchor the watch can still check.
- **A look the lock refuses,** as a hook's write holds it a moment, is asked `LOOK_TRIES` times in all, `LOOK_WAIT` apart (`band.tsx`, the `look` verb's `locked`). One still refused, or cut at `LOOK_MS` as their message waits for it, tells no one, as the next look puts back what it would (`frameloop.letBe`).
- **A first look** takes the copies as the word only where the digests under `kept-digests:<folder>` are theirs; else the word is nothing, and the copies are emptied.
- **A word no longer read** is set aside (`words.WORD_SET_ASIDE`), and the band takes one afresh as a first look does.
- **A frame of a release before 0.3** (`claims.earlier`) is kept beside the first plan the person approves (`machine.keep_aside`, `claims.EARLIER_ASIDE`): a second name through the held folder, never over a file there, nothing deleted, and told in the approval's answer. Any other frame left out is still refused, so an agent cannot break a frame to have the person's press retire its rows.
- **What the watch tells whom.** Each change it finds is told to the session, and one to what is the person's own (`words.OWN_THINGS`, the watch) to them too, in their words with what to do. A record of the tool's, a proposal or a frame file goes to the session alone (`hooks.Aside`), and a file only an older release watched is no change (`watch.FRAME_FILE`, `machine.watched`).

#### What counts as the person's

These keep [only what you ticked is run](docs/checking.md#n14): the watch decides which writes count as the person's, and the band undoes the rest.

- **What counts is what the watch took** from the person's own writer, with no call out, at the next prompt or session start (`watch.trust`, `__main__.check_on`). A write made while a call was out never counts.
- **A tick written in a turn** by another hand is gone before that turn's end reads it, and a hold's command runs only on a tick taken at the session's last prompt. Its tick is read again right before it runs (`hold.done`, given `ticked`).
- **What a turn's end tells** after its reviews takes the watch again (`watch.trust`). So an approval made in the picker while the check ran is the person's in that block; what ran before it ran on what the prompt took.
- **Where a forgery still counts.** Written between the band's look and the hook's read; where no band runs; or where the host's own store file is written too.
- **A reviewer named** counts as its hand leaves it, not from the next prompt: `machine.reviewers` reads it as each review is asked, so it counts from the next one in any open plan. It counts by the very bytes the watch recorded of that hand (`watch.ANSWERS`), so one another hand wrote is told and leaves the default.
- **Off by default.** A switch absent or not read as `on` is off, and so is filter trust (`machine.SWITCH_TEXT`).
- **A plan retired by either tool** is retired here too: the rows and holds of each plan beside the frame under `claims.RETIRED` leave the sets drift is read against, at a turn's end and at an approval alike (`claims.retired_rows`, `approval.less_retired`). While every plan of the root waits apart, no work is told outside the plan, nor counted by the band or the status (`hooks._all_apart`, `hooks._holes`).
- **A plan approved elsewhere.** A plan of the root the approval record names nowhere, by a row's words in its set or a tick, waits apart (`approval.unnamed`, `hooks._apart`), and no approval here takes it into its set. Every reader sees the tree without it, so it is not counted, finished or in the way of ready, and `words.APPROVED_APART` tells it once as a standing fault.

#### An answer that waits

These keep [an on or off typed while a call is out](docs/checking.md#n25), and [an OK given then](docs/proposing.md#an-ok-that-waits), until it can be written, and only where and while it is the person's newest.

- **An answer that waits.** Refused for a call out or the lock alone, `switch`, `filters`, `reviewer` and `again` answer `busy` with `waits`, what it waits for (`__main__._by_hand`). The band keeps the newest by each verb, and by the lens or the attempt it names, and asks again every `WAIT_AGAIN_MS` until it is written (`waits.ts`, `band.tsx`'s `handed`), and at a terminal the verb waits itself.
- **An OK is kept in the picker,** not among the answers (`Open.given`), as it is of the very bytes shown. The band asks `approve` again every `WAIT_AGAIN_MS` until it is written (`band.tsx`'s `okLater`), over a reload too.
- **Of the bytes it was pressed on.** A plan read again with other bytes while its OK waits is asked for by the old digest alone, so the writer refuses it and says why, the picker opens, and only a new OK builds it (`picker.ts`'s `reshown`). `approve` looks at the digest before any wait, or a plan another hand changed would be kept for later (`__main__.approve`).
- **As a call ends** the band asks for a kept OK before Claude's next one can start, since calls in a row held it back for a whole turn (`band.tsx`'s `okNow`). That end waits for the write alone, `OK_HOLDS_MS` at most, as the message an approval sends enters the turn only after it, and one attempt never lets another go (`okAgain`).
- **The command runs in mid-turn.** `/frame-loop` is registered `immediate`, or the host holds it back to the turn's end, too late to take back an OK that waits or to stop that turn's check. The host still prints its text only as the turn moves on.
- **A lock that cannot be opened** at all makes nothing wait, as no wait would ever have it (`machine.Unopened`, `words.hand_unopened`).
- **An older answer never undoes a newer one.** One asked again carries `--given`, when the person gave it, which the hand's entry in the watch keeps as `given`. Where they gave a later one, from any window, `watch.hand` raises `Answered`, and the answer says how it stands, with no `word`.
- **Of the same lens alone.** A lens's reviewer gives way only to a later one of that lens, which the hand's entry names under `of`, as it does the attempt one more was given for.
- **An answer is its project's,** written from the root it was typed in, its word kept under that folder, and only a newer one there lets it go (`waits.keyOf`). The band asks `where` again once the session's root moved, so no look takes one project's word to another (`band.tsx`'s `here`).
- **Kept over a reload.** What waits stands in the `answers` atom, which the module takes up as it starts (`takenUp`), and ends with the session.

#### What leaves the machine

These keep [what leaves the machine](docs/trust.md#what-leaves-your-machine), [what is cut](docs/trust.md#n36), [the reviewer with nothing loaded](docs/trust.md#n37), [where the review goes](docs/trust.md#n38) and [what is kept](docs/checking.md#n20). Each model asked is sent both what changed and the rows, so the pages say so and no page says the two are kept apart.

- **The reviewer** is sent a finished step's words, each of its rows' own words, the step's own code change with the lines around it, and each lens's question (`review.request`), and nothing of the session. It runs as the person's `claude -p` in `writer/`, where every hook stands aside, with no tools, servers, settings or saved session (`review.bare`).
- **The change of more than one step** goes out for a row looked for in the plan's other steps, each that is done and one it replaced, held back and cut as in that step's own review (`wider._changes`). So it does as a plan ends, with its tasks' words, then in [a call of its own](#what-goes-beyond-an-approval) with every description the person approved in it.
- **A router's model the person named** is sent the same request and nothing more, by the router at `router.HOST` and `router.PORT` on this computer, which sends it to that model's provider. Each call tells the router to use no model or endpoint that trains on it, and an `anthropic/` model, or a request that may go out once, to go to no other provider (`router.headers`).
- **Who gets the code** is told by the maker a model's name gives (`router.maker`), never by a road of the router's own, which is no company.
- **What is left out.** Tests, documents, files marked `linguist-generated` in the snapshot the step left (`work.marked`) and files named as keys (`review._keyed`) never reach a request (`review._sent`, `intent.kind`). Nor does a row the person closed, but among what they approved as its plan ends, and documents reach the lenses alone, where the person ticked that for the plan ([documents, for the lenses](#documents-for-the-lenses)).
- **What git hides.** A path a snapshot's list holds (`work.hidden`), or one the person's own rules hide as they stand now (`work.hides`), is not sent, so a list gone or rewritten sends nothing more. A file past a link or in a submodule is held to each of those rules but a `.gitignore`'s, and where git cannot say, the step reads not reviewed.
- **The cut comes first.** `screen.cut` takes out each stretch holding a known secret (`review._file`), and nothing is sent where one remains in the request (`review._secret`). Each text is searched as it was written, since its sent form joins its lines and hides a quoted key, and a change without its marks too, which part a key from the name above it (`screen._sides`).
- **With the check off** nothing is sent to a model (`hooks.see`, `now.halted`), but snapshots still run through git.
- **No write through a link.** Every folder on the way is held open as a descriptor (`host.open_folder`), and a link, or on Windows a junction or reparse point, raises `machine.Linked`. The review is then owed, found before any call is paid for.
- **The machine's own folder.** The home comes from the account (`host.home`), never from `HOME`, and the older releases' `~/.frame/claude` is neither read nor written.

#### The frame file

These keep [the frame files](docs/trust.md#n30): what the person approved lies in the project as plain JSON, and their approval of it lies on the machine alone.

- **Where it lies.** One file, the root's `.frame/frame.json` of version 2 (`claims.PIECES`), written in its canonical text with its bound measured on it (`claims.canonical`), holds every plan: its keys `claims.KEYS` and maybe `found` (`claims.FOUND`). The `.frame` folder is in no snapshot, so a change to the rows is never work.
- **Marked by its plan.** Each row, hold and found item carries `plan`, the plan that wrote it (`claims.plan_of`), absent for the joined plan. What leaves goes beside the frame under `claims.RETIRED` (`proposal._left_texts`): a finished plan whole, what one laid out again drops (`proposal._omitted`), and a split step (`proposal.split_off`), read there to know drift and which steps are gone (`claims.retired_rows`, `claims.dropped_rows`, `claims.retired_steps`).
- **A row** holds `words`, `of`, `narrows`, `owner`, `step`, `predicts` (`fulfilled` or `open`) and `state` (`open` or `rest`), with `ground` and `whose` (`person`) where closed and its `ledger` labels (`claims.check_claim`). A piece is a row of its work whose `narrows` is null, with the rows that narrow it, and a part may keep the pairs of facts an earlier release wrote.
- **A task** is a row owned by `parts` with `narrows` null: a commitment the person declared, above the pieces.
- **A hold** holds `words` and a `command` naming its `piece`, or `untouched`, a path rule; a contract names the pieces it joins, each in its own plan (`claims.check_hold`, `claims._unpieced`).
- **A path rule's paths** are written from the top of the project, never absolute nor climbing out with `..`. A pattern with `.` or empty steps, or `\\`, is read in git's one form so it can meet a path (`claims.path_pattern`, `hold._untouched`).
- **Found items** are never read and in no tick; an id twice anywhere is a fault, and every rest names an id in its own plan (`claims._unpieced`). One another hand gives a task's id and words hides none of the work under that task (`ledger._items`).
- **Known by place, words and plan.** A row's id is the digest of its place, words and plan (`claims.row_id`, `claims.plan_of`); the joined plan keeps no `plan` key and its old id (`claims.claim_id`). A step's digest covers its reversal (`claims.step_digest`).
- **What a tick covers:** the whole row with its labels and the version, or the whole hold (`claims.ticks`), so a state another hand sets, or a version set back, ticks nothing.
- **Left out whole.** A file out of its form, or past `claims.FRAME_BYTES`, is left out with one sentence why, though a null `split` or an empty `open` of the builds before the release is read as absent (`claims.SET_ASIDE`). A version 1 file is left out too (`claims.earlier`), until the first approval keeps it aside and writes the plan in its place (`machine.keep_aside`, [a frame before 0.3](docs/proposing.md#n10)).

#### The shared cases

These keep the frame file one format for every client that reads or writes it. `contract/` holds cases that fix what each must make of a frame, and its README tells another client how to run them.

- **Two commands.** `hooks/hand.sh contract check <file>` answers `{"ok", "fault"}` on one line by `claims.contract_fault`, and `contract canon <file>` prints `claims.rewritten`, the text of the frame as this release reads it, and nothing for a file past the bound or with no JSON in it. Neither needs a project nor writes anything (`__main__.contract`).
- **The writer held to them.** An approval writes no frame whose very bytes fail `claims.contract_fault` (`proposal._framed`), so each test that approves a plan holds the writer to the shared check.
- **A case** is a folder of `contract/cases/`: `frame.json` in, `expect.json` out, and `canonical.json` where the text written back differs. `tests/test_contract.py` runs each in process and through both commands.
- **A file with nothing left.** Another client may leave the file with no row, hold or found item once its last plan is finished, and `claims.load` reads it as no file, so a new plan goes over it. One with no row that still holds either is left out as any file out of its form.
- **Words compared** only for the faults `NAMED` in `tests/test_contract.py`, which the README lists. Any other refusal counts as refused alone, as another client words it its own way.
- **A change** starts as cases, before either client is changed. `VERSION` rises, and `python3 tests/test_contract.py --write` writes `MANIFEST` again, the digest another client pins its copy by, the README's words among what it covers.
- **No other client named.** No case, nor the README, names another client, so the cases stay as public as this repository.
- **The round trip.** `tests/test_round_trip.py` passes every case, and this checkout's own frame, through the client `FRAME_CONTRACT_CLIENT` names, both ways byte for byte. With none named it skips with a notice, so it binds where both clients are installed, as before a release.

#### Words from outside

A frame's words and the names the tool shows come from outside it, and are held to one line.

- **One line a sentence.** Every string in a frame file is one line (`claims.one_line`), so every sentence filled with it stays one line.
- **Names in a sentence** go through `words.inert`, and a fault begins with the tool's words, never a name.
- **A frame file's line at fault.** Where the file is no JSON or no text, or git left it in conflict, the sentence names the line (`words.AT_LINE`, `words.CONFLICT`), and the shared check of a frame names none (`claims.contract_fault`).
- **Git's own last line,** quoted, is the cause where git fails or a repository cannot be read (`work.GitFailed`, `work.root`, `words.git_failed`). It is said once while it stands (`hooks._git_failed`), and again at a turn's end with a step declared done or a marker lost to it.
- **What shows nothing** is one list, `words.UNSHOWN` with stray variation selectors (`words.STRAY`), which `words.inert` escapes and the band's `view.shown` replaces; a selector after a letter outside ASCII shapes it and stays. A test holds both sides to one list.

#### What a session reads first

These keep [a plan before work](docs/proposing.md#whether-a-message-gets-a-plan) from hanging on whether the session has met the tool before.

- **Before the plan as it stands.** Each session's start opens on `words.PROPOSE`, in sentences: what the tool is, and to propose before the first edit, for a small change too. As a row of the next-act table alone, it was read by a new session that then worked with no plan, until the person said so.
- **One plan, in the picker.** The host asks in a note of its own, where a message speaks of a plan, that one be put in a file for the person's comments, with a start of its own. The first words say the picker meets that note, or a session writes a second plan beside it, for the person to read twice.
- **When a review reads.** They say it reads a finished step once the turn ends, and with the check off that none does, which the last message is to say, or the person takes such work as reviewed. Measuring, trying and pushing need no plan, as no code change shows them.
- **Within what the host passes on.** Of a text past `hooks.TOLD_CHARS` the host gives the model its
  beginning alone and a file's path, so a start over a long plan would end after its first steps. So a start leaves out first
  what nothing is left to do for, then the plan's last steps, and counts them with the command that tells all
  (`hooks._fitted`).
- **The rest when it is of use.** With no plan in the project they are all a session is told (`hooks.told`). The markers come with the first plan it finds, once, as its own `briefed` row keeps since its last start (`hooks._to_brief`).
- **What a state asks, with that state.** Where the band runs, each act of `words.NEXT_ACTS` stands under the lines that show its state, as a session starts and at each prompt, one that wakes it after a check too (`words.acts`). Told whole at an approval, sixteen acts were read by every new session, which then met one or two of them.
- **Told whole with no band,** as nothing comes back to the session there but the stop itself (`hooks._banded`, `words.briefing`). A new act has its sign in `words.ACT_SIGNS`, in the table's order, or no session with the band is ever told it.
- **The tool says the same** of small work (`LABELS.tool`), as a session may look at its tools and not at its start.
- **The sieve before the code.** For new work a session is asked to get the sieve before it looks into the code, in `words.PROPOSE`, `LABELS.tool` and `words.LAY_ANSWER` alike (`tests/test_sieve.py`), or it may have a plan in mind by the time it sorts the request. This is asked and never enforced, as code holds a plan to having met the sieve, never to when.
- **The switch, told again.** Where the person switched the check after the session's last start or message, their next message tells it (`watch.switched_untold`, `hooks.prompt`). Else the start's «check off» stood in the session beside the person's own on, and it told them that no review read the work.

#### The sieve

These keep [your request taken apart](docs/proposing.md#n1) before any plan: the agent sorts the request on the lists of `words.LAY_OUT`, and code builds the plan from what it sorted. Taken for an answer to skip, the lists gave plans of the agent's first idea.

- **The first call keeps nothing,** whatever it holds, and answers with that prompt and its guide, `words.LAY_ANSWER` (`__main__._laid`). A whole plan sent at once meets it too, and a title alone brings it again each time.
- **Once a request.** A request runs from one approval or withdrawal to the next, known by the watch's boundary (`watch.request_boundary`), so what the person adds before their yes has no call answered with the prompt again. A kept plan names it by its words too (`ledger.laid_of`), so that plan comes back with none where nothing was sent since its approval.
- **A change to approved work** is sorted on more than a new request, and has [rules of its own](#a-change-sorted-with-what-was-approved).
- **A change takes it along.** `show` gives the picker each plan's own request with the sieve under it
  (`__main__._sieve_of`), and the band sends it beside each change, so none needs a call more. With a plan closed by
  esc it goes beside every message of the person's, as code cannot tell a change from a question
  (`picker.ts`'s `sortedAgain`).
- **Asked, never held to.** A change proposed without sorting it again is kept like any other, since the agent has the
  lists by then and a refusal would cost it the whole matrix once more.
- **None where nothing was sorted.** A close, a changed check and an ask have no request of their own, and a plan no
  message asked for has the lists alone.
- **The band holds what it gave.** The `laid` atom keeps for its session the digest of each such answer and of each kept plan's request, and sends them all with each ledger. A withdrawal empties it, as Python hears of none.
- **The labels are the agent's.** Each item needs its four (`ledger.LISTS`), and one left out, or of no list, sends the plan back. Made up by code from a kind of row, they said what the build needed and nothing the agent had thought.
- **A label is only spelt right,** where it came in another case or with a space or a dash (`mends._labels`), and the agent is told.
- **The sieve's text** stays as it is, byte for byte, and what else a session has to know of it stands in the guide.
- **With no message of theirs** since the newest approval the plan's `asked` is empty and every task asks the person. `words.NO_REQUEST` then stands in the request's place, and under the sentence of the kept plan.

#### A change sorted with what was approved

These keep [a change to approved work](docs/proposing.md#a-change-to-work-you-approved) sorted beside what was approved. Laid out under the old request alone, a wish like «Exclude archived messages» stood nowhere, and a title alone showed the wish without the plan it changes.

- **What the sieve shows.** `words.brought_back` stands in the request's place: the plan's tasks as they stand and the request it was approved under (`__main__._approved`), then what was sent since, marked as approved by nobody. Those from before another plan's approval stand apart (`__main__._sorted_on`).
- **Which plan.** The one the reason is about, or, for the sieve before any row is written, the one a task of which `change` names (`__main__._change_laid`). A `change` with no rows closes nothing, whatever stands beside it, and one with rows and no reason goes back, as it would be read as new work.
- **Known by that text alone.** Its digest is what the band has to hold, so any message since, another plan's approval or a changed task brings the sieve anew. A title alone, an older sieve and a whole plan sent first are all of another text.
- **But a change typed to that very plan** in the picker took the sieve along with it, so the text as each such message found it counts too, the newest first.
- **The approved request stays.** The plan's `asked` is the request it was approved under and never a word more. What was sent since goes beside it into the ledger under `since` (`ledger.SINCE`), and `show` makes the sieve of an open change from it (`__main__._sieve_of`).
- **What the band keeps.** The `since` atom holds by project the newest messages, each with the plan it was typed to, and by each plan approved how many there were (`frameloop.sentMore`, `okPressed`, `okWritten`). The count is taken at the press of OK, so one sent while that OK waits comes after it.
- **Where a new plan has no room,** the refusal says how one of those open is changed (`words.CHANGE_ONE`). Told only to finish or close one, an agent closes the plan it was to change.
- **Held to the watch.** A message counts only where `hooks.prompts` knows it, and any other is counted as left out (`words.left_out`). The band's own copy is bounded as a request is.
- **Of one session.** Another window's messages and a closed session's are in no atom here, and so in no sieve.
- **No sieve for a close,** a changed check or a take-on, as none lays rows out again (`__main__._close_draft`).

#### A ledger and the plan it builds

The session never writes a plan: `propose` builds it by code from the ledger the session answers the band's prompt with. The ledger stays inside the proposal it built, so the digests the picker shows bind both. These keep [a plan built by code](docs/proposing.md#n2) and [each row saying one thing](docs/proposing.md#n3).

- **A ledger** is a draft with no `kind`: `title`, `items`, `order` and `reason`, an absent one read as null (`__main__._laid`), with the band's `asked` and `laid`, and `change` and `since` for approved work. A plan is in its form only where its ledger builds it (`proposal._piece`).
- **Its form.** One answer names every fault of what the mends left, a fault of the whole or of an item's own form before the faults between items (`ledger.form_faults`). The guide, `words.LAY_ANSWER`, goes beside the brief, since the brief stays the person's.
- **No task without work.** A task the plan would leave open with no work under it could never pass (`proposal.unserved`). So it goes among what was found, as the person's words, and the picker asks whether to leave it for later (`ledger.later`, `ledger.put_off`).
- **A task only a rule holds.** One with no work but a path rule or a contract under it becomes that check in its own words, asking nothing, and the rule's own row goes (`ledger.ruled`).
- **Taken up again.** A plan laid out again that gives such a task work makes it a task once more (`proposal._put_found`).
- **Tasks the agent words.** A declared commitment is the session's own plain row of what the person asked (`LABELS.tool`). OK alone approves it, as it stands in full above OK, and it asks «… OK?» only in a plan that answers no message of theirs (`view.rowsOf`).
- **Words a person reads** go back for no length and no wording, and a question alone is held to its question mark (`ledger._question`). What bounds a plan is the size of its items and order (`claims.FRAME_BYTES`, `__main__._past_bound`) and of the whole (`proposal.PROPOSAL_BYTES`), and `tests/test_row_words.py` holds the wordings no longer refused.
- **Each rule in one place.** A rule nothing else holds, as that each behaviour keeps an item checked seen, stands in the tool's own text (`LABELS.tool`), and one about a field in that field (`SCHEMA`). A rare one stands in the guide (`words.LAY_ANSWER`), and one the tool mends or tells of after the call stands in none (`tests/test_propose_text.py`).
- **The request that stands.** `ledger.standing` keeps of a new plan's `asked` only the messages `hooks.prompts` gives, those recorded after the newest approval by the boundary the watch keeps (`watch.request_boundary`). So a finished request never becomes the next plan's mandate, and only a plan brought back with a reason may answer the request it was approved under.

#### What a draft is mended of

These keep [what is mended and what goes back](docs/proposing.md#what-is-mended-and-what-goes-back): a mistake in form costs no turn, and what counts as evidence is never guessed.

- **Before the form reads it.** `mends.mended` takes the draft once in `__main__._built`, then `ledger.expanded` and the form read what it gives. A sound draft comes back as it was sent, a second look at a mended one finds nothing, and nothing runs once the person approved (`tests/test_mends.py`).
- **Told, each in one line.** `words.mended` names the row and what it is now, one of `words.MENDS`, under the kept plan's sentence, and so is each command and path rule the plan takes out (`proposal.left_by`). A mend added with no line of its own is a change nobody sees, but a risk no step carries, as nobody works on it (`mends._taken_in`).
- **A row sent twice** is kept once, as the one that asks the person more, with every link of both, each name either was sent under and the check either names (`mends._once`, `mends._asks`). Two with different checks stay two, as do a risk or a row left open and one a command shows (`mends._alike`).
- **Rows and links.** An id is made again wherever it is named (`mends._idents`), and a link is read by the row, file or words it names (`mends._links`). A task sent resting on work is turned, the work resting on it (`mends._turned`), and a loop loses the link that closes it (`mends._unlooped`).
- **Steps.** Each row to work stands in one step, in the later of two (`mends._carried`), or in one of its own at the end (`mends._taken_in`). Steps stand in the order their rows rest, a task's own check apart, as it waits for the work under it (`mends._ordered`).
- **Checks.** One of a known kind keeps it, and one whose kind is missing or unknown is read by what it holds (`mends._how`). A command beside a reviewed row is work of its own (`mends._beside`), and a command is never written, joined or cut.
- **Work with no check,** or one of an unknown kind, is read in the change where the person says that is enough (`mends._unchecked`, `words.READ_ASK`). One that needs opening loses that mark beside a check, which answers for it, and an unknown so marked is a risk the approval settles (`mends._check`, `mends._risked`).
- **What a reason is about.** `mends.reasoned` finds the row its name fits before the request of its plan is looked for, and one that fits two goes back (`words.reason_two`). A check's words or id stand for its step (`mends._step_of`), and a path rule no step serves keeps its own.
- **A task left out.** One of the plan brought back that a row rests on is added from the frame with its own check (`mends._with_tasks`), and one nothing rests on stays, as does one the draft only lists (`mends._only_listed`) or, finished, only repeats (`mends._less_finished`). A step laid out again without the task it stood under stands under it as approved (`mends._as_served`), and to close a task the reason names it alone.
- **An amend** has its changes alone mended, each command and each reason (`mends.amended`), as its plan was in its form when the person approved it.

#### What propose holds a plan to

Beyond its form, a plan is held to the frame it goes into, by whichever road it comes.

- **A task closed as it stands.** A reason alone names tasks or extras in `about`, with no items, and `proposal.closing` builds their close from the frame, each asking `words.CLOSE_ASK` alone, as the reason stands once above. Its approval writes only each named task's state, ground and whose (`proposal._closed_frame`), so nothing under it moves or owes a review.
- **A plan taken on as it stands.** A reason alone naming rows of one plan the approval record names nowhere builds a take-on of every row, check and item found of it, asking nothing (`proposal.taking`, `__main__._waiting_plan`). Its approval ticks that plan whole, writing and retiring nothing, but one changed since it was shown (`proposal.BASE`) is ticked nowhere and built again for the picker (`__main__._again`).
- **A row of a piece closed.** A reason alone may name a part of a piece's row by its words, asked as a row of its own (`proposal._parts`). Its approval leaves the frame as it was and ticks the part on the machine (`claims.part_tick`), so it is never read again, its piece stands by its other parts, and the task above counts it settled (`recoil.holding`).
- **What a close takes.** A task or an extra the person kept, by its words; one that passed is left as it is, and the answer says so (`words.CLOSE_PASSED`), and where every row named passed, nothing is kept. An extra not named is no part of a close (`proposal._resting` with `linked`).
- **A task's and a step's words stand once** in the frame and among the plans that stay in the picker beside it (`ledger.words_once`), as a reason names them by those words. A row under a step and a command may repeat another plan's, and in one plan a task, a row and a check are told apart by their kind, and two checks by what they run (`ledger._told_apart`).
- **A reason's words name a task or a step first,** then a row under a step (`ledger.named_plans`). Words that rows of more than one plan hold bind none and are refused, the field named (`proposal.close_faults`), and a close ticks no other plan's row in its words (`proposal._ticks`).
- **A task one command shows.** A declared commitment with no check of its own, under exactly one item, a command, passes once that command holds. The tool's text asks every task about what the software does for an item seen beside its commands, and a command alone only for what no code change shows (`LABELS.tool`).
- **Tried before it is offered.** `propose` sets the whole plan into the frame under its plan id as the writer would (`proposal.left_out`), a new plan under zeros, and refuses any while the frame is left out, but one before 0.3. A plan that would leave it out comes back as a fault of the form (`words.ledger_left_out`); where the frame moved since, the writer refuses with the plan to ask for again (`words.plan_left_out`), never a file to mend.
- **Kept only when readable.** `proposal.keep` writes no proposal whose own bytes would pass `proposal.PROPOSAL_BYTES`, and `propose` names its size in the form's one fault, so nothing is kept that `proposal.read` cannot open.
- **A plan sent whole.** A proposal of pieces sent to `propose` with its ledger goes through the ledger's own road, so it meets every guard a draft does.

#### What the build makes

These keep [tasks written for you](docs/proposing.md#n4): from a ledger in its form, the plan is made by code alone.

- **A short answer.** An item may leave out what it rests on, its check and its opening, and with no order the plan is one step in the title's words, as `ledger.expanded` fills in before the form reads it. A doubt or a limit the person takes is an item of the role `unknown` with no check.
- **A check's words** may be left out, and are then the item's own with nothing told (`ledger.expanded`, `mends._check_words`), but a question's, which goes back. A step digest is made from a seen check's as every release made it (`steps.part_claims`, `ledger.made_step`), so an older pass is still found.
- **The build.** `ledger.build` makes each step of the order a piece, and each item it carries a command or a part: seen, asked, needing opening, or a risk the person takes.
- **Its step** is made by code from its parts (`ledger._step`); a piece its commands alone show has none, and is never read.
- **Above and beside.** A declared commitment is a task, carried by a step or not (`ledger.above_ask`), a path rule the root's, and every other item found. Work that rests on no declared commitment is asked as extra (`ledger.EXTRA`).
- **What a row asks.** `ask` holds a question's own words where the person reads them, else a mark, `ledger.OPENS`, `ledger.RISK` or `ledger.EXTRA`, which the picker words itself (`view.rowsOf`). A plan an earlier release kept holds a sentence there, and is drawn alike.
- **One walk.** `ledger._acyclic` marks cycles in one walk of the draft, and `ledger._roots` keeps a one-reference chain's roots once (`ledger.build`), so proposal work grows with its rows, not their square.
- **Where a ledger goes.** An id another plan holds, in the frame or waiting in the picker (`ledger.beside`), is renamed in the draft to the first `<id>.<n>` no plan holds, with each rest and step that names it (`ledger.expanded`). One the frame still gives to other words is refused (`ledger.taken`).
- **Nothing read before approval.** A part's question goes to the picker alone, never into the frame file, and no model reads the plan before it is approved.

#### Approving a plan

These keep [after OK](docs/proposing.md#n5), and [a changed proposal](docs/proposing.md#n8): nothing is approved but the bytes the person was shown.

- **Ticked whole.** A plan is written at the root alone, into a frame of pieces or a root with none yet, with `--ticked` naming every item (`proposal.tick`). It carries its plan id, from the proposal or the shown bytes, and moves each other plan that still stands finished, read again under the same lock, beside the frame (`proposal._composed`).
- **Only what was shown.** `approve` reads the proposal once under the watch's lock, writes nothing unless its digest is the one `--shown` names, and holds the lock until the ticks are recorded. The answer about Git filters and the lens ticks are written before the plan, and stand where it is then refused.
- **A step shared with a task left alone** keeps, as approved, each row and command that serves such a task alone, and what the plan lays out in its words goes beside them (`proposal._shared`, `ledger.step_with`). Taken out with the rest, they left a finished task with no work, and the picker asked whether to leave it for later.
- **What was found stays** where work the plan keeps rests on it, at any depth (`proposal._omitted`). Taken out with the task laid out again, it had the whole plan refused for a row it never named.
- **A command gives way** only to one of the same words and the same piece, and never to another of its own proposal (`proposal._put_holds`). One whose place no command of the new plan takes leaves, and is asked (`proposal._prior`).
- **The ticks and the sets.** `approved.json` keeps the holds as ticked, with their `piece` and labels (`approval.parse`), and each place's rows and holds as a set (`approval.set_of`). A ticked hold gone from its file still runs.
- **Against the set.** A member gone or come opens its own plan alone (`proposal.adrift`), a row gone being of the plan a kept proposal shows it ticked in (`proposal._laid_in`), and of every plan where none does. One come whose tick stands is no drift where the set holds nothing of its plan (`claims.drift`), and an older version of a row they replaced keeps its tick and is told, by the order of their ticks (`proposal.outdated`).
- **Its sentence** is `words.plan_approved`, in the person's voice, counting the finished plans it retired; each piece's handle goes to the session alone. The band sets under it each other question they said yes to, never a row it already holds, the words of both in one column (`picker.answersTold`, `inOneColumn`).
- **Sent at once.** An approval, a change and a no enter the turn that runs, at its next step (`frameloop.sentNow`). Left to wait for that turn's end, each stood queued under the prompt while the session already worked on what it said.
- **The band's closing line** is the answer's `counted` (`words.approved_count`), the tasks as that sentence counts them, and ends on its `retired` (`words.retired`).

#### How an approval is written

These keep [an approval cut short, and one that could not be written](docs/proposing.md#a-new-request-over-an-earlier-plan): it is written whole or not at all, and what the person is told of it stays so.

- **Nothing half-written.** Where a frame file the writing touches would be left out, nothing is written or ticked, and `said` names the fault. Before any write, the journal records each file's state and text after, and the watch seals it; the next approval or event finishes it under the lock, or drops it if another hand moved it, and removes only the journal.
- **One that failed is called off.** Where a write fails, the journal goes at once, so no later event finishes what the person was told was not written (`proposal._written`). The frame's text is on disk before `approved.json` changes and moves into place after it (`machine.write_after`), so a failure leaves both as they were.
- **Worked out before the lock.** Which plans are finished is worked out before the watch's lock is taken, as that reads the whole history and a check beside it needs the lock meanwhile (`proposal.tick`). Under the lock its records must stand as they did (`proposal._finished_by`), else it is worked out again, up to `proposal.AGAIN` times, and past them the OK waits, or is refused where the frame moved (`words.FRAME_MOVED`).
- **A frame changed meanwhile.** Before writing, it reads the frame again and sets the plan anew on what is there, up to `proposal.AGAIN` times. It writes nothing where the frame still moved, a finished plan changed (`words.FRAME_MOVED`) or a frame was left out.
- **Each refusal its own reason.** `words.UNWRITTEN` is said only where the writing itself failed, and a step the picker asked about that changed since says so (`words.CLOSE_STALE`).
- **What leaves with a close.** Its approval takes each plan finished before it out of the frame, as a plan's own does, but never one that holds a row it names (`proposal._composed`). One that finishes by the close itself leaves at the next approval.
- **A close whose rows moved.** A plan approved before it, or another window, may take out a row it names or close it. So `show` and a refused OK build it again about the rows still open, under a new id (`__main__._close_now`), and the band sets that one in its place (`remade`).
- **Ids another window took.** No window knows the ids in another's picker, so a plan may find its own in one approved since. `show` and a refused OK then build it again from its own ledger with free ones, nothing else of it moved (`ledger.freed`, `__main__._free_now`).
- **Never one no OK can approve.** Where nothing a close, an amend or a take-on names is left, the answer says why under `gone`. The band lets it go, with that in the transcript and for the session (`picker.closedTold`), and the next plan opens, as it held back all behind it.
- **OK refused over what moved.** After any refused OK the band asks `show` again. Where the rows left out, why it waits, the Git filters or who reviews are others now, the picker shows them as they are (`band.tsx`'s `moved`).

#### What an approval keeps and refuses

These keep [a new request over an earlier plan](docs/proposing.md#a-new-request-over-an-earlier-plan): what the person settled before stays settled, and a frame never holds more open than it can carry.

- **A risk taken.** A piece of unknowns alone, with no command, is written closed by the person (`proposal._risks`, `words.RISK_TAKEN`), once they said yes to each. One no task needs is asked once, under the risks alone, and counts as no task (`view.rowsOf`, `piece.numbered`), as no risk counts as a step of a turn's line (`recoil.borne`).
- **Closed stays closed** where a plan proposed again lays the row out in the same words (`proposal.tick`).
- **Answered before.** A plan laid out again shows answered each question of a part, and each risk, said yes to before in that plan, but each part its reason names, alone or in a list (`proposal.settled`). The writer reads none of it.
- **A full frame.** An approval whose frame would pass `claims.FRAME_BYTES` with other plans still in it is refused with how many are open (`words.frame_full`).
- **Two plans at most.** One that would be open past `proposal.OPEN_PLANS` is refused before anything is laid out or kept, by `propose` and `amend` alike (`__main__._full`), and at an OK, before a write (`__main__._one_more`). The answer names each open one by a task still to do (`hooks.open_beside`, `words.third_plan`).
- **What counts as one more** is a new plan, one approved elsewhere taken on, and one brought back that finished or left since. A plan open already is changed, split or closed beside as many as there are, so a root from before the limit can still end what it holds.
- **What counts as open** is a plan with a task or an extra that is not finished (`hooks.finished`), one that waits for the person's word alone too. One approved elsewhere waits apart and is none, and so is one of path rules alone, which nothing could end.
- **In the picker** a plan kept while there was room says under OK which are open (`full` of `show`, `view.isFull`). OK is asked all the same, and the band asks `show` again as a turn ends, so the line goes with the plan it waits for (`band.tsx`'s `tick`).
- **A plan with a step nobody reviewed stays,** though nothing more is asked of its work, until the person accepts that step, its work is reviewed again (`hooks.finished`), or another step's change shows its rows (`wider.settled`). One whose lines later work took keeps no plan (`review.TAKEN`), and one whose review an older release kept has no cause beside it, so its plan leaves as it did (`hooks._unsettled`).
- **A piece closed whole.** A reason alone may name a piece by its step's words, whatever checks it (`proposal._pieces`), and its approval writes that row's state, ground and whose. Its commands are then due no more (`hold.due`), what they last gave keeps no plan from finishing (`hooks.finished`), and the task above stops waiting for it (`recoil.holding`), so a plan held open by paused commands can still retire.

#### Holds and the person's commands

These keep the command's road of [two roads](docs/proposing.md#two-roads) and [a command held by exit 0](docs/checking.md#n15). A command the person approved runs on the machine as them, at a turn's end, until it holds.

- **A hold's command** runs from the top of the project as the person, with no sandbox around it (`work.run`), and holds only where it exits 0 (`hold._run`); the shell's 126 and 127 are not started, never failed (`hold.NOT_STARTED`). A child that closes its output or leaves its group may outlive the stop by group.
- **A command's run is a call out** of no session in the watch, with the hook's process id, so `watch._age` lets it go once that hook is gone. A run the watch's lock refuses is not started.
- **A rise from a hold.** A check that did not hold stays in `holds.json` (`machine.RISES`) and keeps its own piece open, never its place (`hooks.see`); a path rule keeps its place open.
- **A failed command's last lines** go to the session alone, under its check's line (`work.TAIL_LINES`, `hold.TAILS`, `words.failed_tails`), and none at all where one looks like a secret (`screen.secret_in`).
- **Run once more.** A command cut short runs again after the others, once, where it may now take `hold.RESERVE` longer than it had and left nothing running (`hold._again`). A second run that came to no result of its own, as one the person stopped, leaves the first result standing.
- **The time a plan may count on,** as `propose` tells it, is within 30 seconds for each command, and within 60 for all of a plan together. So the real tests of the work fit, where a shorter bound had plans that only searched a test file for a name (`tests/test_command_time_told.py`).
- **The time told.** The seconds a command had stand in its check alone (`words.given`), for that turn's line and row. `holds.json` keeps none, so its shape stands, and a later turn says «timed out» with no time.
- **A command mended.** A command never run where its piece's work still stands as last done runs at the next turn's end, the piece judged as at that done (`piece.mended`).
- **Another hand.** A change to `holds.json` by another hand makes every result there unknown.
- **With the check off** no row of a piece passes, but commands, path rules and contracts still run. A task whose every step is done counts as skipped, or a finished plan reads as one with work left, but stays open where the off was another hand's (`hooks._done_unread`, `tests/test_skipped_when_off.py`).

#### When a command runs

These keep [a turn's end short](docs/checking.md#commands) however much was built before it, and [when a command runs again](docs/proposing.md#two-roads).

- **Its step's turn alone.** A turn's end runs the commands of the steps finished in it (`hold.due`), and puts off those of a step done before whose files this turn changed (`hold.put_off`). Run again each time, they made each turn's end longer than the one before.
- **Once more as the plan ends.** As a turn declares the last step of a plan done, the commands of its earlier ones run again (`piece.ending`), but where the work and that done are as they were. One a person's close ends runs none.
- **Till then as it was.** One put off counts as it held at its step's done, at the address of one taken as done again too (`piece.judged`), and is in no count of the turn's checks. One that did not hold, never ran there or gave way is never put off.

#### What changes while commands run

These keep [what changes while a command runs](docs/checking.md#commands) told once, by one check, and out of every step.

- **From the first command on.** What changed is read from the work as it stood right before the first command (`hooks._stands_now`). What a hand changed while the check waited for another's is left out of the turn, so the next turn's end tells it like any change between turns, and it opens the step whose lines it touched.
- **A hand's edit meanwhile** counts with what they wrote, as nothing says who wrote it. Another session's own call does say so, and a path those calls alone changed is told there (`beside.theirs_alone`).
- **Once across sessions.** The turn's commit names the paths under `wrote`, and a turn's end that overlapped it tells none that stands as that commit has it (`hooks._still_as_told`). It goes by content, so a file changed again since is told.
- **Taken on by the next commit.** A turn that ended before those files stood so, and is saved after them, is kept with them as that check left them (`hooks._commands_wrote`). Else the next turn's end would take them for new.
- **What git hides of it** stays known as hidden in the work kept so (`work.joined`), as for a turn its session never finished. Without that list a review would be sent such a file once its rule was gone.

#### Commands that give way

These keep [the person first](docs/checking.md#commands): no command of a check holds up an OK, an answer or a message of theirs.

- **Asked by a mark.** The person's own hand (`watch.cleared`) and the prompt's hook (`hooks._wait_behind`) write `give-way/<pid>.json` for the process whose commands run. `work.run` stops the one that runs, and `hold._run` starts none after it (`now.commands_stop`).
- **Only where it helps.** While a session's own call is out too, the person's hand stops no command, as the answer would wait for that call all the same, but a message stops its own session's whatever is out (`hooks._wait_behind`). The hand waits `watch.GIVE_SECONDS` at most, then answers `busy` as for any call.
- **Behind another's command.** A check that waits for the commands of another session's lets its own message go at once: it commits its turn and leaves its commands to the next turn's end (`hooks._commanding`, `now.waited_for`). The other's command runs on, as one stopped would begin again and do twice whatever it had done (`tests/test_queued_check.py`).
- **No result.** A command stopped so has none, and fails nothing (`hold.GAVE_WAY`). The turn keeps it under `later`, by its tick and the addresses it was to run at.
- **Run next time.** The next turn's end runs it where its piece's work still stands there (`piece.resumed`), one that held there before too. A piece done again, or moved since, has its commands run by its own done.
- **Reviewed then too.** A piece a command of which never ran at its done is judged in the turn's end that runs it, whatever else brings its commands up again there (`piece.mended`). Else one whose plan ended in that turn, or with a change beside it, read «not read» for good.
- **Its piece meanwhile** has its check still to come, as `words.BLOCK_TO_RUN` says, so it sends nobody back and is asked about by nobody (`piece.to_come`, `hooks._recoil`).
- **A command that forges the hand** stops itself so, and with it all it started, before anything is written (`tests/test_hand_forge.py`).

#### Path rules

These keep [path rules against every change](docs/checking.md#n16): a rule follows the files themselves, whichever piece the work was for.

- **Broken until put back.** A turn's end keeps with its turn, under `rules`, each file a rule of the person's holds that stands otherwise than they left it, with the entry it should have (`hold.broken`, `work.Snap.rules`). So one left broken stays failed whatever else a later turn changes, and one put back holds in that same turn, whoever does it.
- **As the person left it.** What changed after the last turn's end and before the next prompt is their own change, and is what the rule holds from then on, as is what a turn with no prompt found at its first call. What a turn's own commands write at its end breaks nothing.
- **Read from its own beginning.** Where another session's turn ended while this one ran, or the host sent this one on with no prompt, this turn's changes are read from where it began too (`hooks._ruled`). A rule approved since the last turn's end is held from the prompt that took it (`hold._taken_at`).
- **Sent back where it breaks.** A file newly broken holds the turn open, with the check off too, and one broken before does not (`hooks._recoil`).
- **Where git cannot say,** as for a tree gone, a rule is held to that turn's change alone, and what was broken is carried on.

#### The turn's end

These keep [when the check cannot run](docs/checking.md#n24), [what holds without the check's programs](docs/setup.md#n42), [the plan at rest](docs/checking.md#n28) and [nothing is built while a proposal waits](docs/proposing.md#n6).

- **Never turn by turn.** A piece is judged once, at its done, and a task once it is due; no row is read for its turn alone.
- **Not read, and why.** Each row not read is counted with its reason (`hooks._why_unread`), and a piece's row not done as waiting (`words.NOT_READ_UNDONE`). The status tells such a row's reason beside it (`hooks._status_why`): not done, its check still to come, a file of it unreadable, owed to the next turn's end, taken over, or no review kept, which only its next done brings.
- **A check that could not run is a failure** (`words.failed_check`): told, the band's alert, and owed to the next turn's end (`steps.owed_of`), as is a piece done with the switch off. A step no review could answer for is none: it is told «not reviewed» with why, holds nothing and is not owed.
- **The session's own.** What is for the session alone goes under the turn row's `aside`, told at its next prompt, never in the person's `systemMessage` or the band's line.
- **The person's block** is `words.pieces_block`, one line a task (`hooks._task_state`) and under it each row that did not hold, as the ledger's reach places it (`hooks._pieces_block`). Its head says `words.NOTHING_BOUGHT` where a check spent, nothing it read passed and no lens answered, one count of checks holds the commands, path rules and contracts that held (`words.BLOCK_CHECKS`), and pieces and parts stand under `d`, never in it.
- **What it lists.** The tasks the turn's end touched (`hooks._touched`), and where the turn is held open each it sends back, never what another session has in hand (`hooks._theirs_to_mend`); the head counts all, and a task the person closed is one line. What else it tells stands under them without the name (`words.alerted`).
- **Nothing checked.** A turn's end that touched no task and ran no check gives no block, unless it tells something for the first time, which then stands under the head alone.
- **The way to close, the session's.** Each task or extra that failed in a turn not held open, that a split step's unread code keeps open there (`hooks._unmade`), or that has no piece (`words.BLOCK_NO_PIECE`), is told to the session aside as `words.CLOSE_WAY`. What to do with it stands beside it (`words.acts`).
- **Work while a proposal waits.** Files changed while the session's newest look names a waiting proposal (`watch.waiting`) are the alert and the first line under the block's tasks (`words.unapproved_work`), but never for one proposed while that turn's check ran. The band draws them, as `unapproved` (`hooks._band`), only while its picker holds one of those proposals.
- **Ready is the whole work's.** The frame is told ready only where no row it holds is open
  (`recoil.ready`) and no plan waits for what its work added (`hooks._at_rest`). Nor is it while a file lies in no row's
  place (`hooks._holes`), a blank file being no work (`work.blank`), or outside the plan since an earlier turn
  (`hooks._outside_kept`), and what left is kept but never counted.
- **In the tests.** `scene.turn` and `scene.ended` give a turn's end's sentences, and `scene.person` what the person read.

#### Pieces: the footprint and the address

These keep [a piece's own lines](docs/working.md#n13): which work is a piece's own.

- **The footprint** is every path a piece's turns changed, each turn read from its session's prompt in the chain, or from the earlier prompt whose edits it took in (`piece.adopted_base`), else from the snapshot before it (`piece.footprint`). Its turns are those that declared it or its done.
- **Where a turn begins** is its session's first prompt since its last turn's end (`hooks._began`), so a prompt in mid-work moves nothing. With no prompt kept, as where its hook failed or another plugin's Stop hook sent the session on, it is the last snapshot before the turn's first call, so what another session finished stays finished (`piece.began`, `tests/test_turn_without_prompt.py`).
- **The address** is the piece's claim id, each row's id and step digest, and each path of its footprint that is its own (`piece.address`, `claims.row_id`): the same content under the same rows of the same plan, the same address. What it took out is in it too, until any line of it is put back there (`piece._taken`), so deleting more after a no has it asked again and code put back opens it, but other code there does not.
- **Fewer rows, the same answers.** A piece that only lost rows since its done, as a plan laid out again took them out or an amend gave them to a command, stays at that done's address while its lines do. It counts so only where the review kept there was asked every row it has now, and each command it has held there (`piece._less_since`).
- **Its own lines.** Each noted `carries` or `done` marker keeps a snapshot (`hooks._window`), and the turn's end gives each stretch between them to the piece carried there, under `owners` (`piece.turn_owners`).
- **A path in it** is the text of the piece's own lines, run by run, and one where it owns no line, or a link, whose text is where it points, is not in it (`piece.address`). A file past `work.TEXT_BYTES`, not text or out of step is held whole by the window that last changed it, and each address holds it as its own window last left it (`work.Whole`).
- **Whose a deletion is.** A line taken out is the change of the piece whose window took it, and one put back is none, as a review follows each line through the turn's `windows` (`piece.Owners`, `piece._woven`). A turn that changed nothing is passed over (`piece._windows`), and one an earlier release kept has none and is cut as that release cut it (`piece._mine`).
- **What a piece took out** is kept with the turn, by path, as its place now and where it stood before (`work.Cut`). One the piece put other lines in the place of is no work of its own, and enters the address only while another window has a line of it back (`Owners.back`).
- **Of a retired plan** nothing taken out is kept, so the chain does not grow with old plans, but for what left its file gone. One whose file is only away keeps its own (`piece.stored_cuts`).
- **Kept with the done.** A piece declared done has its address committed under `addresses` beside `done` (`piece.done_addresses`), and where a turn's commands moved it from there, the address they left it at under `left`. An earlier done's pair by that release and this one is kept in `addresses.json`, newest `machine.ADDRESSES_KEEP`, read only where the watch vouches for its bytes (`piece._translated`, `watch.own`), so a pair another hand writes is worked out again.

#### A line two steps changed

These keep [a step's own lines](docs/checking.md#n18) in a review where two steps of a turn change the same place. Git's diff and the tool's may each call another line the one that moved, so a new line stood as unchanged in both reviews and its task passed.

- **Moved by a later step.** A line one step wrote and a later one took out and made again is the later step's, and stands in its review as added alone (`piece._woven`). It is no other step's by then, so no other review would show it (`tests/test_every_line_read.py`).
- **One no step wrote** stays on both sides however it was moved, so a review shows it as moved and never as new. So does one a hand wrote or moved, which is told as changed outside the plan.

#### A large file, line by line

These keep [a file followed through later changes](docs/working.md#n13) where it is large. Held whole past the size a review may read, one that two steps of a turn changed let neither pass, and no split of a step helped.

- **Followed up to `work.TEXT_BYTES`.** That bound stands well over `review.LIMIT_BYTES`, so each step's own part of such a file can be cut out for its review (`tests/test_large_file.py`).
- **Compared within a bound.** Past `compare.FINE` two texts are matched by the lines that stand once in each, and only a stretch between them within `compare.GAP` goes to `difflib`. Given a large text of lines that repeat, `difflib` alone took over a minute.
- **A long stretch taken again.** One past that bound is matched by itself, `compare.DEEP` times at most, as a line that repeats in the file may stand once there (`compare._between`). Called replaced whole, two edits far apart took over each line another step wrote between them.
- **An ordinary file as before.** Up to `compare.FINE` a change is told as every release told it, so no owner or address there is worked out in another way.
- **One held whole before** is followed again as a turn ends, each line its last window's, once every step that held it left with its plan (`piece._by_lines`). Where one held it unknown it waits until no step of the frame was done before, so no done step opens by it.

#### Edits made before a piece is named

These keep [edits made before a marker](docs/working.md#n12) to the step they were made for, and any other hand's change to none.

- **Taken in by the next marker.** What the session's own calls changed while no piece was carried is the piece's its next `carries` or `done` names, since its marker before and the newest approval (`piece.waiting`, `piece._named_next`). A carry with nothing edited under it hands it on.
- **Whose a call's change is.** After each such call `hooks._strayed` keeps two snapshots in its `stray` row, `from` the work with other hands' changes alone and `tree` as it stands. The disk's own times against the call's start tell them apart, and git's log of HEAD what a pull or a change of branch brought (`work.by_calls`, `watch.since`).
- **A merge still open** brought each file that stands as the other side has it, as git's log says nothing of it before its commit (`work._merging`).
- **When a call's change began.** The host runs one agent's calls that write in turn, so an older call still out was refused or stopped. A change counts from the start of the call that ended, or of another agent's newest call, each subagent's marked `agent` in the watch (`watch.since`).
- **An earlier turn's edits** are taken in too, where every turn ended since is the session's own: the lines are followed again from where that turn began (`piece._taken_up`). The commit that turn began at is kept with the turn's end under `adopted`, which every step's span in that turn begins at (`piece.walked_from`, `review.spans`).
- **Told at the marker.** A marker's answer names the files its piece took in (`hooks._took_in`, `words.took_in`), so edits meant for another are seen as they are named.
- **No piece's.** Any other line changed while no piece is carried is `piece.UNSAID`; work before an approval with no later prompt stays outside at its proposal tree (`piece._approved_base`). An owner tagged `piece.PENDING` that an earlier release kept is still read as it was (`piece._nobody`).
- **Outside the plan for good.** A line no window changed (`piece.UNSAID`) is no piece's, whichever is carried or done later, and a piece that took none out and owns none but blank ones has no work to review (`piece.own_paths`, `piece._blank_only`). A review takes each turn as `piece.own_step` cuts it: every other line, a sibling's or one of none, stands on both sides as context, never as change.

#### Two sessions in one project

These keep [two sessions' steps apart](docs/working.md#which-piece-the-work-is-for) where their turns overlap: a change is the session's whose call made it, by what the hook after each call keeps (`beside.py`).

- **What a call keeps.** While another session is at work (`beside.others`), each call's `stray` row holds the work less its own change, `before`, and the number of the watch's entry it began at, `begun` (`beside.own_change`). Nothing is told of it.
- **A turn walked by them.** `beside.parted` leaves out of a turn's rows what only the other changed, and follows a file both changed call by call, under `shared`. The other's line is `piece.BESIDE` until its own turn's end, and its files are told there, never here (`Owners.beside`).
- **A call still out** of the other session, found by `watch.elsewhere` as the turn ends, counts its change so far as that session's too (`beside._so_far`).
- **Changed before any of them began.** Where others are at work as this turn began, what changed since the last turn's end and before the first prompt still open is no session's, so whichever ends first tells it (`piece._unattended`). Left to the others, each would leave it to the next, and a file the person changed by hand would never be told.
- **A turn that ended inside this one** has settled its lines: each it left a piece, and that still stands, stays that piece's (`piece._ended_since`, `piece._settled`), so no done is undone by the turn that ends after it.
- **A session that ended** with its turn unfinished and no step in hand, or went on in another project (`watch.left`),
  tells nothing more here, so the next turn's end of another tells its files (`Parted.left`).
- **A turn with no prompt kept** leaves a `stray` row at its first change, whatever it carries (`hooks._strayed`), so its end knows where it began. What others at work had changed before that is theirs (`piece._found_at`).
- **Told while this one still reviews,** the files another turn's end left outside the plan are kept by this one's row
  too, whichever was saved first (`hooks._outside_since`, `tests/test_two_windows_outside.py`). Every reader takes the
  newest row alone, so a file the other found was forgotten and the plan read ready with it still there.
- **A step in another's hands,** as the newest marker that names it is another session's still open, holds no turn open here, or two would mend it at once (`hooks._in_others_hands`). One this turn's own change opened again does, and so does any once that session has ended or the watch keeps no entry of it (`watch.still_open`).

#### A turn its session never finished

These keep [a step's work when its session ends in mid-turn](docs/working.md#a-session-that-ends-in-mid-turn) (`unfinished.py`). A session closed, cleared or killed there raises no turn's end, so its lines were no step's, and the next session had to touch them again to have them reviewed.

- **What it leaves.** As such a session closes, or its turn is stopped, a `left` row keeps the work as it stands (`unfinished.leave`), so what the person changes after that is none of its own. One closed after a stop leaves no second, unless an agent of its own went on.
- **Only with a step in hand:** one it carries, or declared done in that turn (`unfinished._in_hand`). Any other such turn is told by the next turn's end of another session (`Parted.left`).
- **Settled by the next event.** A prompt of any session settles each such turn before its own snapshot, and a turn's end before its own work (`unfinished.settle`). It is a turn's end of that session at the work as it was left (`hooks._stop` with `left_at`), under `watch.SETTLED`, so no line in this session's turn can take it for its own.
- **No command and no review there,** as a message waits: its commands are left to the next turn's end as if they gave way (`now.running` with `later`), and its reviews are owed to that one. What the watch told meanwhile goes to the event that settles it (`watched`).
- **Another check's commands** run on beside it, as it takes the turns' lock alone and never theirs (`unfinished._settled`). Waited for, they held the message as long as they ran; where that lock is not had within `unfinished.SETTLE_SECONDS`, the turn is left to the next event.
- **Once.** The session's own `behind/<session id>.lock` is held for it too, and what waited looks again. One that breaks leaves the turn as it was for the next event, and one whose check was cut is left to `hooks._replay`.
- **Until when it worked** is its last call's end, or, with a call out, when it was stopped or closed (`watch.worked_until`). Where no `left` row holds the work, each file the disk shows touched since stands as the newest snapshot before that has it, what git hides still known as hidden (`unfinished._as_left`, `work.joined`).
- **A session killed** has no word of its end, so each prompt's row keeps under `host` the process its session runs in, by its number, its beginning and its computer (`unfinished.runs_in`). It is gone once no process has that number, or one with another beginning has (`host.gone`).
- **Never by a time alone.** Where the host names no process, on another computer, on Windows or for another account's process, the session counts as at work still.
- **After its last event** nothing is known as a killed session's own, a call still out then included, so a file written since counts for no step. No grace is given for what a hook of the host's still formats, as it claimed an edit the person made right after.

#### When a done piece opens again

These keep [open again](docs/working.md#n13) to a piece whose own work a hand or a step not done changed, have one that done steps changed reviewed by itself, and tell whose the lines are now.

- **Taken as done again.** A piece done in an earlier turn whose address only the windows of steps done now or before moved since is taken as done at this turn's end (`piece.renewed`, `piece.moved_by`). So its rows are reviewed, with no marker for it: else each later step in the same lines left one more step for the agent to declare again.
- **When it is asked.** Only where the turn declared a step done or changed a file of the one moved, and never of a step still carried or closed. Where the one that changed it was changed itself, each must be done or taken so too, and one of a plan that left counts as done.
- **Kept as an address alone.** The turn's end keeps that address under `addresses` with no `done` beside it, which `piece.last_done` reads as a done, so the chain's form stays and no footprint grows by it.
- **A change beside it,** to other lines of a shared file in a sibling's window or in none, or to its tests or documents alone, leaves a piece where it was, its commands put off (`piece.unmoved`, `piece.tested_only`). A line put between two of its own, or any other change to them, moves its address.
- **Open again, and overlaps.** A turn's end tells each piece done before whose address its change moved, and each overlap, files two pieces hold whole with no owner known, as past a chain begun again (`piece.moved`). A file passed to another window or to none opens no former owner (`piece._passed`), and an overlap is the session's alone.
- **Back in its place.** A line is known whatever its indentation, and one that also stands elsewhere in the file counts only where the stretch holds no other (`piece._still_out`). The place grows over what is put there and the blank lines around it (`piece._place`, `piece._wide`).
- **Written over.** A piece that passed (`steps.passed_at`) stands so once steps that are done wrote over or took out each line of code of it (`piece.written_over`), and is [checked once more as its plan ends](#code-that-later-steps-replaced). A line of its own still there with a letter or a digit, or one it took out itself, has it reviewed again, and one that a hand or a step not done changed opens it.
- **Taken over.** Any other piece whose every line later pieces rewrote, took out or put back reads not reviewed at that turn's end where no other step shows its rows, by the words of those that did (`piece.taken_by`, `words.taken_over`).
- **Put away and brought back.** Work the session itself put away and brought back on its way to the next step has not changed, as two stretches in a row of one step are one (`piece._stretches`).
- **Put away by another hand** and landed again under the next step's carry, it is that step's, and the first opens; under its own carry it is its own again, its pass back with no call (`tests/test_put_away.py`). A step carried over work that left its place as it was is told so (`steps.idles`).

#### A piece judged once

These keep [a piece checked once](docs/checking.md#n17), [the review of the change itself](docs/checking.md#n18) and [a row's yes or no](docs/checking.md#n19): a piece is judged at its done, once, and a row of it stands with its piece.

- **Its commands first,** at the turn's end that declares it done, before its turn is committed (`hold.done`), which keeps the work as they left it, each line they changed no piece's, opening none (`piece.left_by_commands`), and told once (`hooks._commands_wrote`, `words.COMMANDS_WROTE`). Each result is kept under `checked` by its tick and address, so one that held there holds again unrun (`piece.kept`), and one that failed stays in `holds.json`.
- **Then its review.** Where all its commands held, one review answers for each part a person could see or settled (`steps._reviewed`, `steps.part_claims`); else the piece is told not judged (`piece.judged`). A piece whose own work is documents alone is never judged nor owed, so its done calls no model but for lenses that read documents (`piece.documents`, `steps._papered`).
- **Its answer stands.** The reviewer's yes or no is the row's, and no code weighs or overrules its sentence (`review.said`). The piece takes the worst of its rows (`steps.worst`).
- **Only what lacks an answer.** A row with a yes or a no at the address is not asked again, nor one the person closed, and the rest go in one request (`steps._reviewed`). A change past the limit is not asked again either, as it would be past it again.
- **Bound to its address.** A review is kept under the piece's address, its plan's own folder first (`review.name_of`), and counts only where the watch vouches for its bytes (`review.kept`).
- **An older release's pass.** A row that release's check passed at this address, against this step, stays passed (`steps._passed_before`), so its readings are kept and read. Any other answer of its is none, so the row reads `words.NO_REVIEW_KEPT` until the piece's next done, which reviews it.
- **Owed.** A row whose review had no time, was cut or was stopped by another hand is reviewed at the next turn's end with the check on, and so is one done with it off. Its piece must still be at its last done's address, its commands held there (`piece.owed`).

#### How a turn is committed

These keep [a piece checked once](docs/checking.md#n17) where two turns' ends meet, and [a message out of their way](docs/checking.md#while-a-check-runs): no command runs twice for it, and no turn is told over another it knows nothing of.

- **One turn's end at a time** runs commands under `machine.COMMANDS_LOCK`, but one whose session's message waits, and reads the chain and each done's commands again once it holds the lock. A done at the same tree keeps its last address, so a waiting turn runs no command the first held; one without the lock in time runs none, spent until the next done (`hooks._commanding`, `hooks.stop`).
- **One turn committed at a time.** Whose each line is and the turn's commit stand under `machine.TURN_LOCK`, a moment's hold (`hooks._committing`). Where a turn was committed while the commands ran, all is told again from the newest snapshot, and a command only that turn left due waits for the next turn's end.
- **Once more, where that turn ended the plan.** What ran here ran before that turn's step was done, so it runs again at the next turn's end (`piece.ending` with `here`). Its step counts as it held meanwhile (`piece.to_come`).
- **One commit at a time.** Every snapshot's commit and the head's write take `machine.MARK_LOCK`, waited for `hooks.MARK_SECONDS`, so a prompt's and a turn's end's never leave one out of the chain. Held longer than that by another, it commits all the same, after any that became the newest meanwhile (`hooks._mark`).
- **A snapshot not recorded.** Where the watch's lock or the turns' cannot be had, the head stays as it was, as one no hook recorded would empty the history before it. That turn has not ended then: its row says `unkept`, its steps read «not read» as due at the next turn's end, which is no failed check, and that one finds each as it was declared (`machine.turn_start`, `tests/test_lock_held.py`).
- **What held in such a turn** stands in its row under `held`, and is not run again while the step's work is the same, nor as the plan ends while all the work is (`hooks._held_unkept`). A row the watch could not record counts for nothing, so there each command runs again: twice is told, and a pass nobody vouches for would not be.

#### What another step shows

These keep [what its own change does not show](docs/checking.md#what-its-own-change-does-not-show) (`wider.py`): work is often written under another step than the one whose row it makes so, and the person is not asked to settle what the plan's own work already did.

- **Which rows.** Each a step's own review answered no, and those of a step that has no change of its own to read, as later work took its lines, nothing was changed for it or no code of it is left (`wider.lacks`). Its commands held and it stands as at its done; no row past a size limit, held back for a secret or in a file nobody can read is looked for.
- **One call a plan,** in the measured form, for all such rows of it at one turn's end, with the changes of each step of the plan that is done, in that order, their lines numbered on (`wider.ask`). Past `review.LIMIT_BYTES` a step's change is left out, the lacking steps' own taken first.
- **It passes, and never fails.** A yes counts where a line of another step is among those it names (`wider._on`), and where a step with no change of its own is asked and the answer names none. Any other answer leaves the row as its own review left it, so nothing is outvoted but a pass [read in code that is gone](#code-that-later-steps-replaced).
- **Its no gives the reason.** Where both said no, the row tells the sentence of this look, which had the other steps in view (`review.said`), and an amend shows that one too (`amends.stood`). With the first one's alone, a report read as if nobody had looked further, and a check was changed for a command with its real fault unread.
- **On what it rests.** The record keeps under `wider` the addresses it was looked for in, and by row those it passed on. It stands while each of those steps stands as at its done, or was closed by the person (`wider.there`, `review.said`); else the row reads `words.BLOCK_TO_RUN`, since the step that changed is to be done again.
- **When it is asked again** (`steps._lacking`). Once a step was done that it was not looked for in, or, where what it rested on is gone for good, once every other step stands; after a call that gave no answer, at the next turn's end.
- **What a replaced step had built** is looked in for the step that took its place, and for no other, while a line of
  it still stands (`wider.handed`). That step's own change is only what it added, so without it a row whose code was
  there already failed, and the agent touched the same lines again to have it read.
- **Which took its place** is noted as the hooks first find it gone from a plan that stands (`wider.given`): each step
  first found ticked then under a task it served, or one there with a row of it now. So no draft counts that nobody
  approved, and no step a later approval adds.
- **Read only then.** The record names the steps the frame held too, so the plans in `.frame/retired/` are read only once
  one of those is gone. Read at each event, they made it slower with every plan that ever finished.
- **A step too large to review** hands nothing on, as [its edits are made again](#a-step-too-large-to-review).
- **By its lines alone.** Its change is one from its first turn up to now (`review.spans` with `left`), so no line that
  is gone is sent. Its address holds its lines and no row (`piece.address_left`), so a pass that rests on them ends
  once one of them changes.
- **Before anything is told.** It is made after the steps' own reviews and before a reviewer asked once a step, so no turn is sent back, and no person asked, for a row that another step shows (`steps._widened`).

#### Code that later steps replaced

These keep [a passed piece whose lines were taken over](docs/working.md#lines-taken-over) from standing on code that is gone: a later step that reversed what an earlier one did left both passed, and the plan finished with its first task undone.

- **Which steps.** Each that held code at a done of its own, none of which stands now by the lines or, of a file held whole, by its text (`piece.emptied`). One that keeps a line of code gets the review of any step whose lines moved, and one left with tests or documents alone counts as replaced.
- **A pass that leans on one** counts too: a row another step's change passed is looked for once more where that step's code is gone (`wider.last`).
- **When.** Its commands are put off to the plan's end, and it is looked at once every step of the plan stands as done and nothing else keeps it open, as the code may change again until then (`wider.gone`, `steps._lacking`). So a plan takes one call more, in the measured form of a look in other steps, and one with no such step takes none.
- **Beside a row that just failed.** Where another step's own review answered a row no in that very turn's end, a look in the plan's other steps goes out for it anyway, and the last look shares that one call.
- **What is shown.** The change of each step whose code stands in the place of what is gone, taken first. Where one of them cannot be shown, whole or in a file the gone code stood in, nothing is asked, as a no would then say nothing (`wider._unshown`).
- **Its answer counts,** a no too (`review.said`): the record marks each such row `over`, with the words of the steps that replaced it, and a no reads with them (`words.replaced`). With no answer the row reads `words.BLOCK_TO_RUN`, and the next turn's end asks again.
- **Nothing to read.** Its row keeps `why` in place of an answer and stands `unreviewed`, its plan open until the person settles it in the picker (`wider.shut`, `settle.cause`).
- **Once for the same code.** A step only declared done again beside the very same work keeps that answer with no call (`wider.repeated`), or a second look could turn a no into a yes with nothing mended.
- **No lens** and no reviewer asked once a step takes part. With Scope off no row is asked about, and with the check off nothing is.
- **A file held whole** that a later step replaced says nothing of whose lines stand, so where no text of it can be read its step is left as it passed.

#### How a piece's row stands

A row of a piece stands with its piece at the address the work holds now, and is counted for the band only where it is the person's own.

- **How a row stands.** With its piece, never by itself (`recoil.piece_standing`, from `steps.pieces_now`). Its tension in `/frame-loop`'s line counts the person's own rows alone, as the picker numbers them (`hooks._tasks`).
- **Passed.** Its piece is done, every command held there, and each of its rows was answered yes at the address now. A piece with no step passes on its commands where it has one, and with the check off no row of a piece passes.
- **Open for the person.** One that would pass stands open while a row of it that needs opening waits for them, which hides nothing else of it: whatever `predicts` holds, it is held to `recoil.PLANNED`.
- **Not reviewed.** Done and held, where no review could be made, it stands `unreviewed`: never passed and holding no turn (`recoil.SETTLED`), its plan kept until the person answers, but where later work took its lines (`review.TAKEN`). Work is never ready with one (`recoil.ready`).
- **Documents.** A piece done, not moved, its commands held there and its own work documents alone stands `documents`, never read and never passed, one its commands alone show that owns no line, as a commit, by what its turns changed (`piece.documents`). Like closed, it keeps no plan from finishing (`recoil.CLOSED`, `hooks.finished`), and the band's counts and the open tasks leave it out.
- **Nothing done for it.** One a review answers for that never changed a line is no piece of documents, whatever else its turn changed (`piece._changed_any`). Taken for one, a step of code nobody had begun ended with the pages written beside it.
- **Done, its check still to come.** A piece declared done has no answer until its turn's end reviewed it, and says so wherever its state is told, by the log's rows of that session (`steps.ToRun`, `words.BLOCK_TO_RUN`). Told as not done, a check that was cut or still ran read as work nobody did, and an agent did it again.
- **Numbered once.** `piece.numbered` indexes the root's task ids and piece positions once, so the status and band number rows without a scan for every task.
- **Finished with the check off.** No row passes with the check off, so a plan counts as finished for retiring where each piece is closed by the person, or done and unmoved with its commands held (`hooks._done_off`). Retired so, it is never reviewed.
- **For a plan brought back** with the check off, which tasks are finished is read by the answers kept before, held to the work as it stands (`hooks._as_answered`). It asks no model and is shown nowhere, and a step nobody reviewed has no answer there, so its task is laid out and asked about.

#### A finished plan

These keep [a finished plan closed](docs/proposing.md#when-a-plan-is-finished) from the moment a hook finds it finished until an approval takes it out of the frame (`finish.py`). Read by its work alone, it opened again with each later change in the same files, and an agent mended steps nobody had asked about.

- **Noted once.** At a turn's end and at each prompt `finish.note` keeps in `finished.json` each plan `hooks.finished` names: each row's state, each step's address, whether the check was on, and where what its work added is kept. A record another hand wrote counts for nothing.
- **Not while it is worked on.** None is noted while an open session was sent back, or carries or names a step of it since its turn's end. Nor is one a command of which gave way, or a review of which is owed (`finish._settled`).
- **It stands as it stood.** `finish.taken` puts those plans under `Tree.over`, which `recoil.standings` reads for their rows and `steps.pieces_now` for their steps. `piece.unfinished` leaves them out of what is moved or taken as done again.
- **Its commands** run no more, nor its contracts (`hold.due`, `hold.pacts`). Its path rules hold until it leaves the frame, and while one is broken no approval takes it out (`hooks.over`).
- **No marker takes up a step of it** (`steps._take_up`). One that names such a step is told that its plan is finished and a change to it is a new plan (`words.carries_finished`), and what is edited then counts for no step.
- **What a lens found** can still be mended. The turn's row names the steps as `lensed`, and their plan is not noted before the session's next turn has ended, or is let go where the person's own word sent that look (`finish._looked_at`).
- **By its rows and checks.** An entry holds only while the frame has the plan in the same rows and checks (`finish._digest`). So a plan laid out again is open, and so is one another hand changed.
- **With the check off** a plan that passed stays passed. One that finished while it was off is closed until it is on again, when its steps are owed their review if the frame still holds it.
- **In the tests,** `scene.never_finished` keeps a plan from being noted, where a test holds how a done step stands while its plan is open.

#### A line in Crossings for a finished plan

These keep [the one ask for a line](docs/setup.md#a-line-in-crossings-for-a-finished-plan) to a plan that finished, to one message, and to a project where Crossings is on.

- **Logged as it is noted.** `finish.note` logs a `finished` row in the very write of `finished.json`, with each plan's tasks and how each ended, and how many additions its work held. By the next prompt the plan may be out of the frame.
- **Taken up once.** The first prompt since logs `brought-up`, and looks again under the watch's lock that notes it (`finish.brought_up`). So of two sessions whose prompts read the same rows one alone asks, and what cannot be logged is not asked.
- **Whose it is.** A prompt takes up what its own session finished and what a session that has ended left, never what one still open did. A plan that is open again waits until it finishes.
- **Handed to the band.** The prompt's hook leaves the ask in the live file as `keeps`, for that one event, only where the session began in this project (`hooks._began_here`). Crossings' door stands where the session began, so an ask from elsewhere would put a line into another project's store.
- **Only where it is on.** The band asks the door for the `status` of the home a person's projects share, which it gives as no failure only where Crossings is on (`band.tsx`'s `keepsOf`). Anything but `isError` false, or no answer within `DOOR_MS`, lets the ask go, and what the door said goes nowhere.
- **An ordinary message** reads the live file and does no more: no program is run for it and no door asked (`frameloop.keepsAt`).
- **Named by its first task,** cut past `words.GOT_CELLS`, as a task may be of any length and the ask stands before what the session has to do (`words.plan_ended`).

#### What the person closed

These keep [one row of a step closed, and work under closed tasks](docs/proposing.md#closed-as-it-stands): what the person closed is left alone, whatever its code becomes.

- **Closed whole.** A row whose every part the person closed, its piece with no command, stands closed by them however its lines change, as the first thing `recoil.piece_standing` reads. With no snapshot, as where Git filters wait for trust, the ticks alone give it (`steps.closed_alone`).
- **Closed beside a command.** Where a command holds a piece whose every row the person closed, no change of its lines moves it: its commands are put off to the plan's end, as after a change to its tests alone. While they hold, it stands where its done left it (`piece.tested_only`).
- **Closed beside other rows.** A closed row settles the tasks above it whatever its piece does next (`recoil.holding`). So where the other rows open the piece again, it is told under their tasks and never under one it serves by closed rows alone (`recoil.let_go`).
- **Spent.** A row of a piece whose every task it serves the person closed stands closed however its work moves (`recoil.spent`). Its commands run no more, it is reviewed and told open again no more, and what its commands gave keeps no plan from finishing (`piece.closed`, `hooks.finished`).
- **Told as an answer.** What a close sends is `words.steps_answered`, each row it names once with what became of it (`proposal._closes`), and the line above the prompt says closed (`view.closingOf`). Told as «I approved the plan: 1 task», it read as a plan to begin.
- **Settled, where any is closed.** `/frame-loop`'s count (`line.ts`'s `tensionText`) and the block's head (`words._tasks_head`) then lead with those settled, passed and closed together, the block's with those of documents alone too. Each part is given once, so a closed task is never read as passed.

#### A task above its pieces

These keep [a task above its pieces](docs/checking.md#n21): the person's own commitment, which can pass only with the work under it, and then by [its own words](#a-task-in-its-own-words).

- **How it stands by its items.** Passed where an item or more rests on it, at any depth, and each passed (`recoil.above`, `ledger.reach`), since the person approved those items as what the task needs. What was said of its own words is laid over that (`whole.laid`).
- **An item passed** is a part answered yes at its piece's done, or a command held there, the piece not moved since and no command of it failing (`recoil.holding`). A part that needs opening holds until the person closed it, a risk taken holds nothing, and a part of a piece of documents alone holds nothing.
- **Proof of its own.** It is told passed only where an item that rests on that very task passed (`recoil._shown`), and never by a command held on documents alone (`tests/test_documents_no_proof.py`). Where all under it is settled by the person, a row closed or a risk taken, it stands `rest`, told «closed by you» whatever the switch says, as another task's row in a shared step proves nothing of it (`tests/test_own_proof.py`).
- **Whole, where no item reaches it.** A task a piece rests on through no item of its own waits for every row of that piece.
- **Not reviewed.** Where only rows no review could answer for, or a step accepted without one, keep it from passing, it stands `unreviewed`, never open and never passed. Where only rows skipped with Scope off do, it stands `skipped` (`recoil.above`).
- **Documents alone.** A task with a piece of documents alone, and nothing of its own passed, stands `documents` whatever the switch says, as no switch has a document answer a row (`recoil.standings`), and is never told passed. The status and the block tell it as `words.DOCUMENTS`, and the block's head counts it apart (`words.COUNT_DOCUMENTS`): left out, a plan read as if it had no such task (`tests/test_documents_counted.py`).
- **A task with a check of its own.** An ask a step carries is its task and that piece's part or command at once, one id in two places, which the frame counts once (`claims`). It passes by that check and the rest of what rests on it.

#### A task in its own words

These keep [each task asked about in the words the person approved](docs/checking.md#each-task-in-the-words-you-approved) (`whole.py`): a plan whose rows asked for less than its task passed whole, and so did one where a later step undid a part in another file.

- **Which tasks.** Each open one whose items passed with a review's yes among them, where the check and Scope are on (`whole.looks`, `whole._reviewed`). One its commands alone show, one of documents alone, and one with a row or step the person closed stand by their items as before; a risk they took closes nothing.
- **When.** As the turn's end finds every step of the plan done or settled, by its frame after the reviews and with the person's word taken anew (`hooks._ask_whole`, `whole.near`, `whole.due`). Before that each reads `words.BLOCK_TO_RUN`, so one call answers for all.
- **Beside which work.** The changes of all the plan's steps, each as in its own review, with what still stands of the steps it was laid out without (`whole._shown`). What anyone else wrote is on both sides as context.
- **Never shown in part.** Past `review.LIMIT_BYTES` in all, where git cannot show a step, or where anyone but the plan's steps changed a file held whole (`whole._mixed`), no task is asked about and each stands `unreviewed`. A yes would say nothing of the rest, or credit another's line; what is held back as a key or a secret alone stays out, its file named in the block (`review.held_back`).
- **A yes names a line of the change,** or it is `words.WHOLE_UNNAMED` and stands `unreviewed` (`whole._counted`), one kept from before too. The instruction lets a yes name none where nothing had to change, as the rows of a step may need; for a whole task that is a pass on nothing, and a command alone under the task is the way.
- **Never twice for the same.** The answer is kept at an address of the plan's steps and what stands of them (`whole._look`), and words asked about before beside the very same lines keep that answer, a no before a yes (`whole._known`).
- **What a no does.** It sends the agent back for that task alone, within the two tries, and then `settle.ask` asks about it, as about one `unreviewed` at once (`whole.turned_down`). A yes closes that task alone, a no is kept by the address the answer is of.
- **With no answer,** no time or no lock the tasks stay open, and the next turn's end asks (`whole._todo`). Who is asked, how often and who stands in are as in any review.
- **A plan an older release ended** stays as it was: each turn's end since says so in its snapshot (`whole` of `work.Snap`), and a plan whose steps were all done before one is asked nothing (`whole._older`).
- **The request is the review's own,** its `task` and `items` the tasks' words (`review.Step`), so `tests/review/case.json` still pins it. No measured run holds whole tasks yet.

#### What goes beyond an approval

These keep [what a plan's work added beyond what the person approved](docs/checking.md#what-goes-beyond-what-you-approved) (`added.py`) apart from whether its tasks are done. A plan whose software newly saved each search passed with nothing said of the saving.

- **What counts as approved** (`added.approved`) is each task, step, row and part of the plan as the frame holds it now, with the person's tick on it, a command's or a contract's row and one they closed among them. A risk taken, an item found and a path rule allow nothing, and another plan's rows are none of this one's.
- **Beside which work.** The plan's steps a review reads, shown as for its tasks (`whole._shown` with `apart`). A step its commands alone check goes to nobody, and its lines around another change, or taken out by one, read `words.ADDED_HIDDEN` (`added._theirs`, `added._less`).
- **What is sent of the approval.** Each description once, and never a command. One that holds a secret or any command of the plan stays here whole, its step alone named in the record under `kept` (`added._told`).
- **A finding names an added line.** One that cites none is `words.ADDED_UNNAMED`, never nothing found (`added._found`). While a description was not sent each finding is kept with `certain` false, as that row may allow it.
- **What was not reviewed is said.** The record names each step under `unread`, each file under `left` with why, and why there is no answer under `why`, with `added` null. `scripts/reviews.py` lists them beside the findings (`words.reviews_added`).
- **Never twice for the same.** The answer is kept at an address of the approved words and the steps' work (`added._look`), and the same words beside the same lines keep it at another address too (`asked`). A call that failed is not made again there; one with no time, or stopped, is (`review.LATER`).
- **A request of its own** (`added.request`, `words.ADDED_ASK`), known by its `approved`, sent as any review is. No real review has measured its words yet, so nothing says how often it is right.

#### When additions are looked for

These keep [the one call about them](docs/checking.md#what-goes-beyond-what-you-approved) to the moment the agent is done with a plan, whether its work passed or stays failed.

- **When.** Once every step of a plan was declared done or settled, after its tasks were asked about, where the check and Scope are on (`added.near`, `added._ending`). A plan the person's own answer ended is asked about at the next turn's end, and one an older release ended never (`whole._older`).
- **Once, as nothing of it goes back any more.** A plan with a cause in what this turn's end sends the agent back for is passed over, whichever cause that is, and so is one with a cause while the picker holds a plan (`hooks._going`, `added._todo`). Asked at each try, a task turned down again and again took a call every time and had the same addition told anew.
- **Work that stays failed** is asked about too: a step that did not pass but sends nobody back counts as over for this call alone (`whole.due` with `stays`). So does one that only a path rule left broken holds open, and an extra whose command failed, but not while its work is being changed again (`tests/test_additions_left.py`).
- **The lock only to ask.** After its steps' reviews a turn's end takes the reviews' lock again only for a plan it has something to ask of (`whole.ask`, `hooks._ask_added`). Else a window with nothing left to ask held its report back until another window's reviews were over (`tests/test_two_windows_outside.py`).
- **By plan.** A cause names its plan by the words of its step, task, row or contract, and one that names none, as a path rule, holds every plan back (`hooks._plans_named`). So a plan that is done has its additions told while another goes back.
- **Silent while the agent mends.** A plan with no record is told as still to be checked only where the next turn's end asks about it, never while an open session was sent back for something of it (`added._awaited`). So the report, `/frame-loop` and the session say nothing of additions until the agent is done with that plan.

#### An addition that holds its plan

These keep [an addition settled before its plan passes](docs/checking.md#how-an-addition-is-settled), so that no plan passes with something in its work that nobody agreed to. Only told, an addition was left to a message the person had to think of, and the plan counted as finished with it.

- **The plan waits, never a task.** `hooks.finished` takes each plan whose work is over (`hooks.worked_out`) and leaves out those `added.holding` names. No task, step or tick reads any of it, so a task that passed stays passed.
- **What holds it:** an addition the reviewer is certain of, until [the person approves it](#an-addition-the-person-is-asked-about), and a look still to come. So does a call that gave no answer or named no added line, its record with `cause` `review.ASKED`, until they do without it.
- **Told and no more:** one that is «not certain», and code known before any call to be too large, secret or checked by commands alone. With the check or Scope off nothing is looked for, so nothing holds either.
- **Once all else is settled.** `added.left` names an addition only in a plan nothing else keeps open, but a row asked at the end. Beside work that is mended, or that stays failed, it is told and no more.
- **Sent back in the same report** (`hooks._recoil`, kind `hooks.ADDITION`), by the plan and the addition's id. One in no turn that went back yet goes at once, also where the turn that found it changed nothing (`hooks._unheard`), within [the two turns](#how-often-the-agent-is-sent-back) all causes share.
- **Known by an id of its own** (`added.ident`), made of its plan, the work it was found in, its words and its place. So of two in the same words each has its own.
- **Mend it, name what needs it, or ask for it.** The act under each tells these three ways alone (`words.NEXT_ACTS`): take its code out, [say which step needs it](#an-addition-the-agent-says-is-needed), or propose it as a row checked `person`, which the picker asks about. As a row checked `seen` it would stand under `d` alone, and their OK would cover what they never read.
- **Not another session's.** A plan whose newest marker is another open session's is that one's to settle (`hooks._plans_away`).
- **Closed by the person.** One they ended by closing what was open waits for no first look where no step passed but those they closed, by themselves or with their tasks (`added._passed`), as they took its work as it stands. Any other waits, or an approval made meanwhile took it out of the frame with its additions never looked for.
- **Once one had begun,** each later change of that work waits for the next (`added._waits`), or an edit let an addition they said no to leave unseen, or a look that gave no answer be forgotten.

#### An addition the agent says is needed

These keep the reviewer the only one that clears an addition (`earlier.py`): the agent names a step and lines, and no word of its own goes along, or it could talk its own work through.

- **The marker.** `: frame-loop needs <addition> <step> <file>:<line>` names the addition by its handle, a step of its plan, and lines of the work as it stands (`earlier.say`). One with no such addition, step or line is told why, and nothing is kept of it.
- **A claim and no evidence.** The request names the finding in its first words, its lines, and the step by the id of its approved description (`added._entry`). `words.ADDED_BEFORE` says so, and a no clears the addition only where it cites a numbered line (`added._allowed`).
- **Read once beside the same code** (`added._ask_again`), as the record keeps it under `answered`. Said again there it is kept for the next look, and the marker's answer says so.
- **Each by its own verdict.** Once the code changed the whole plan is asked about anew, and every addition found before whose lines still stand goes along under an id, needed ones too (`earlier.still`). So none is cleared by an edit beside it, and each keeps its first words and its id.
- **Followed by its lines.** Those are found again in the work as it is now (`earlier.moved`), and each numbered line of a change too, as a later step may have moved it (`earlier.placed`). Taken where the change has them, one addition came back as two.
- **Two that read alike.** A new finding is an earlier one only in the same words at the same place, where that one stands now (`added._judged`). Any other has an id of its own, also on a line another addition cites.
- **A look that fails takes nothing away.** What was found before stands beside «not reviewed» (`added._stood`), and so does what a reply out of form named rightly.
- **No longer one, told once.** One the reviewer clears, as the plan asks for it or needs it now or the code does it no more, has a row in that report alone, and no count (`words.ADDED["needed"]`).

#### An addition the person is asked about

These keep [the question about each addition left](docs/checking.md#how-an-addition-is-settled) to one yes or no, which holds for that addition and for nothing beside it.

- **When.** Each addition left is asked about once nothing goes back to the agent any more, in the one ask beside the steps and rows nobody else can settle (`settle.additions`). It stands under the step that made its lines, in the reviewer's words, with its place.
- **By its id.** An answer is kept by the addition's own id (`claims.addition_tick`, `proposal.ADDITION`), never by its words or its step. By those a yes to one of two that read the same cleared both.
- **A yes** approves that one for its plan alone. It is told as approved and counted no more, and each later look gets it as an approved item that allows its own lines (`words.ADDED_AGREED`).
- **A no stands while its line does** (`settle.refused`), whatever else changes, and is asked about no more. It goes back to the agent once whatever the turn did, and then like any other (`added.Left.key`), to be taken out alone: no claim of the agent's is taken for it (`words.NEEDS_REFUSED`).
- **Undone by what they approve later, alone.** With the no stands what was approved of the plan by then (`added.agreement`), and the reviewer clears it only by the id of an item approved since (`added._allowed`, `words.ADDED_REFUSED`). By its verdict alone, a comment put above the line let the plan pass with what they had turned down.
- **A look that gave no answer** is a question of its own (`added.missed`), known by the work and the approval it was of (`added.without`). To do without it is no yes to an addition found before.

#### How an addition is told

These keep [an addition told beside the tasks](docs/checking.md#how-an-addition-is-told) for as long as it holds. Nothing here asks a model.

- **What stands** is one reading for every place it is told (`added.standing`). Of a finished plan it is the record its entry in `finished.json` names under `added`.
- **Ended by a repair.** Of any other plan only the record at the address its work and approval have now stands, also where a step of it stays failed. So a repair or a changed approval ends what was found before it, nothing deleted, and the next look asks about what still stands.
- **A plan asked about only since,** as one the person's own answer ended, is noted with that record afterwards (`finish.note`). Its own report comes before that note, so `standing` works the address out until then.
- **In the block.** The head counts every addition that stands (`words.added_count`), and the plans asked about in this turn's end have a row each for what was found and what was not reviewed (`words.added_rows`, `hooks._ask_added`). A turn's end that only asked about additions shows a block for that alone, with what the call took and who answered (`whole.took`).
- **Never clean where nobody looked.** «none found» is said only where the call answered, and otherwise beside a part it was not given. A file the same block names as held back is named once, and tests and documents never (`added.UNSENT`).
- **One word for it.** «Addition» is never «extra», which is work the person agreed to keep, and what was not looked at is «not reviewed» as everywhere.
- **Which plan, and since when.** Where the frame holds more than one plan each row names its own by its first task. One whose file differs from the snapshot in the record's `tree` says so (`added._moved`).
- **For `/frame-loop`** the live file keeps the count and the rows under `added` (`hooks._beyond`), written anew by a marker as the open tasks are, and carried on where an event saw no frame. The line above the prompt says nothing of them.
- **The session hears the same rows,** in its next message, or in the block where the turn is held open (`words.added_told`). One it is sent back for it is told by its handle and the step that made it (`added.ways`), and what to do about it.
- **By the handle alone.** `words.acts` reads nothing else of a line about an addition, as a reviewer's sentence with a place reads like a lens's finding. In a block that sends Claude back, each addition it is not for ends on `words.ADDED["theirs"]`.

#### The recoil of a plan

These keep [what goes back to the agent](docs/checking.md#n22) and [a mismatch settled by the person](docs/proposing.md#n9). What did not pass holds the turn open, by the Stop hook's `decision` `block`, the host marking the turn that goes on `stop_hook_active`.

- **One text at a stop.** The reason is the person's block, which the host shows them and the session reads too, its last line `words.BLOCK_GOES_ON`. Nothing stands beside it, since the host prints every field of a stop.
- **How to settle** each state the block shows is told the session alone, with the prompt the check wakes it by (`words.acts`), never in the block, which the person reads. That of a failed row says to undo nothing the person asked for since, or a review made again after later work would have that work taken back (`words.NEXT_ACTS`).
- **Only the turn's own act.** A turn holds open only where it changed the work itself, never by what another session changed meanwhile, declared a piece done, or read now a check owed to it that does not pass (`hooks._owed_miss`). A carry, said or left standing, is no act, nor a miss kept from before, and nothing goes back while the picker holds a plan (`hooks._sends_back`).
- **What holds it open** (`hooks._recoil`): a row answered no now or a change too large to review, an extra whose own command did not hold in that turn, or a path rule broken in it. So does [an addition left](#an-addition-that-holds-its-plan), a piece opened again, failed or unchecked that holds a task open, never one carried and not yet done, a kept no of the review (`steps.MISSED`), or a broken contract.
- **What was not reviewed** goes back only for what the work can mend, a secret in a line the step added, nothing changed for it at all, or a file nobody can read (`hooks._held_back`). Any other reason holds nothing open and is asked of the person, and what was skipped holds nothing either.
- **With the check off,** only a path rule broken in that turn, and a piece, an extra or a contract whose command did not hold in it, since nothing a review said holds a turn open then.
- **Settled in the picker.** The worker fixes the work, or proposes the plan again with the mismatch as its `reason`, displacing each row, piece, check and found item of its own plan it names again by its id (`proposal._displace`). A row in the words of work under no task it lays out again moves from that work's step, which leaves once nothing is left in it (`proposal._moved`).
- **Its own plan's rows.** Its reason may name several rows of one plan (`ledger.abouts`), and it may give any id of its own plan new words or a new check, the picker asking each again (`ledger.taken`). An id of that work given other words is named anew, free in every plan, so that work stays whole (`ledger.stranded`, `ledger.kept_work`).
- **Dismissed.** A plan proposed again about a task, all that rests on it as it was (`ledger.stands`), asks the person to keep it closed (`words.RECOIL_DISMISS`, `proposal._dismissed`); a closed task recoils no more.
- **Shown by commands alone.** Pieces done in the turn that their commands alone show are told as a block all the same, in a turn that changed no work too.

#### How often the agent is sent back

These keep the count of [what goes back to the agent](docs/checking.md#n22): the agent mends by itself twice, and no plugin or message nobody typed ever gives it more.

- **Twice for a message of theirs** (`hooks.REPAIRS`), over all causes together. A turn's end counts those that sent the agent back since the session's newest own message, by the `way` in their rows (`hooks._sent`).
- **A row the watch never recorded** counts too, so a lock not had never sends the agent back without end. A message it never recorded begins no count.
- **Again only for something.** The second goes out only where the turn before changed the work, or where something else is wrong than what its row kept under `sent` (`hooks._sends_back`).
- **What a lens found** sends the agent back once, and the second is for the other causes alone.
- **Whose message.** The host's notice of a check, which holds what it sent back for, begins no count, nor does one marked `hooks.AUTOMATIC`, which the prompt's row keeps as `automatic`. The band marks each whose `origin` is no person's, as a background task's ending, a check that wakes the agent, a schedule or another session (`band.tsx`'s `BY_HAND`).
- **Sent on by another plugin,** with none sent back before, a turn is sent back by none here.
- **A command the person runs by `!`** begins a turn with no prompt. What changed before the first call of such a turn is theirs, so it is told and sends nobody back (`piece.found`, `hooks._turned`, `tests/test_own_command.py`).

#### What the person is asked by itself

These keep [what the picker asks by itself](docs/checking.md#what-the-picker-asks-by-itself) (`settle.py`): a step declared done, or a task turned down, that nothing more by the agent can clear is the person's to settle. So nobody has to pass a failure on by hand. So is [an addition left](#an-addition-the-person-is-asked-about), in the same ask.

- **When it is asked.** At a turn's end that does not send the agent back, about each step with no review the agent can mend, and each this turn would be sent back for once more (`settle.ask`). A review out of time is owed, and is never asked about.
- **A secret told.** The step's row names each file and line with the kind of secret, never the secret (`review._secrets`, `words.secrets_at`). One in a line the step took out, or in the lines around its change, is nothing the agent can take out, so the person is asked.
- **What says why.** A review's record keeps, beside its reason, its `cause`: a secret, nothing changed, later work that took its lines, which is never asked about, or any other (`review.MENDABLE`). A change too large has none and is asked about once it was sent back; an older release's record has none and is not.
- **What is left out.** A step skipped, not done, under tasks the person closed, or in another open session's hands, and any the person left open as it still stands. Nothing new is asked while the picker holds a plan, which may settle it (`watch.waiting`).
- **An ask is a proposal** of `kind` `settle`, one for all such steps, built from the frame by `proposal.settling`, and a session can send none.
- **Kept until answered.** The turn's row and the live file name it as `asks`. It stays asked while a step of it stands so, and the next session takes on what an ended one left (`settle._before`).
- **Its two questions.** One no review answered for asks `words.ACCEPT_ASK`, any other `words.CLOSE_ASK`, each under what keeps it from passing (`settle._told`). The picker heads them `LABELS.decideSteps`, and a row asked at the end `decideAsks`, as that failed nothing.
- **A yes** closes that step or task alone, as accepted without a review or closed by them, and moves nothing else of the plan (`proposal._settled_frame`). It is never told as passed.
- **A no** keeps the digest of how the step stood in `left-open` (`settle.mark`), so it is neither asked about nor sent back until its work or the reason changed. Only the person's own hand writes it (`machine.set_left_open`).
- **One that changed since it was shown** is left as it is, and the answer says so (`settle.still`).

#### A row asked at the end

These keep [asked at the end](docs/checking.md#asked-at-the-end): a row nothing here can check is settled by the person, once, so no plan stays open for good and nobody is asked while work is still to do.

- **Which rows.** Each part whose check is neither `seen` nor `person`, but a risk taken, an unknown that is no line of its step (`ledger.marked`). So one approved under «Stays open», an unknown too, is asked, and the frame's form is as it was.
- **When.** Its step is done and not moved, and with each such row taken as closed its plan would be finished (`settle.rows`). Until they answered, no plan with one counts as finished, one in an extra step included (`hooks._unsettled`).
- **In the same ask** as the steps nobody but the person can settle, its item a part of its step, its question `words.CLOSE_ASK` and its state `words.AT_END` (`proposal.settling`).
- **A yes** ticks that part alone on the machine and leaves the frame as it was (`claims.part_tick`), so its step stands by its other rows and its task by [proof of its own](#a-task-above-its-pieces).
- **A no** is kept in `left-open` under a digest of the step and the row (`settle.name`), beside those of whole steps. The block then says «left open» of it (`hooks._at_end`), and it sends nobody back.
- **Nothing beside it is hidden.** A step that `predicts` `open` goes back like any other for what else of it failed (`hooks._recoil`): passed over, a command that failed beside such a row was told to nobody (`tests/test_plan_closes.py`).
- **With the check off** none is asked, and its plan may finish as skipped.

#### Changing a check for a command

These keep [a check changed for a command](docs/proposing.md#when-the-check-finds-a-mismatch): one call changes one check of an approved plan or several, and only the person's press approves it (`amends.py`).

- **One call, its changes.** `amend` takes `changes`, or the fields of one alone, each a `target`, a `command` and a `reason` (`amends.FIELDS`). The plan is rebuilt from what it was approved from (`proposal.approved_of`), under its approved request, through every guard a ledger meets (`__main__._built`).
- **What gives way is said in the call.** Of a row a review reads, `ends_review` is true; of a row a command checks, `now` is that very command, whole. Neither is read out of a field that is missing, so a command meant for another check goes back before any picker and ends no review, whatever would be answered (`amends.faults`).
- **Which check it names** is by its handle, or by its row's own words where one check alone has them (`amends.named`). Its row is open, ticked by the person and of a plan approved here, all of one plan (`amends.allowed`), and any other is refused with no other project's rows told.
- **Every fault at once.** The faults of each change and of its target come in one answer, and nothing is kept while any stands. The same amend sent again answers the proposal it made (`__main__._kept_already`).
- **Of a plan laid out in part.** No one proposal holds such a plan whole, so each item is taken from the newest that laid it out as the frame holds it. One in none kept refuses the amend (`words.AMEND_UNBOUND`).
- **The new command's id.** It is the old id with `.amend` and a number, `.asked` before it where the person had answered the row, and `replaces` naming the old on its item in the plan's ledger alone (`ledger.REPLACES`). So the frame keeps the shape every release reads, and the hooks know the command by its id (`ledger.AMENDED`).

#### A changed check, once shown

These keep what the person sees of [a check changed for a command](docs/proposing.md#when-the-check-finds-a-mismatch), and what their yes does to the work already reviewed.

- **What is lost stands beside it.** Each change keeps under `was` how its check stands and what that gave, with the review's own sentence, and what the checks before it gave (`amends.stood`). Once approved, the status tells them under the new command, so what a review objected to stays in sight (`amends.before`).
- **A row a change.** The band draws each as a row in Decide with its own question, `words.AMEND_ENDS` or `words.AMEND_SWAPS`, its command under it (`view.rowsOf`). Only the amend just before it, the same in every field, keeps a yes (`picker.sameAmend`).
- **Its base.** Its plan's own rows, checks, items found and the person's ticks of them (`proposal.amend_base`), so another plan's approval leaves it standing. Where they moved, or a check answered since, nothing is written and it is built again for the picker (`amends.stale`, `__main__._again`).
- **Never turned to another check.** It is built again only where each check is the very one shown: of that plan, that step, those words, that kind and that command (`amends.again`). Where one is not, as after its plan left and another took its words, the whole amend goes, told by `words.AMEND_STALE`.
- **The step stays done** where its review was asked every row it has now (`piece._less_since`), so the other rows keep their answers and the new command runs at the next turn's end (`piece.mended`). With no such review the done stands no more, and the session is told so with the step's handle at each prompt (`hooks._amended`).
- **The handle told.** Each check that did not pass now, a row the review answered no or a command that did not hold, is told to the session aside with its handle (`hooks._amend_ways`, `words.AMEND_WAY`).
- **A reason's separator.** A reason may hold « · », and every line that sets it in draws it as a dash (`claims.reason_line`, `words.unseparated`, `view.unseparated`).

#### A step too large to review

These keep [a piece too large to review](docs/proposing.md#a-piece-too-large-to-review): a change past `review.LIMIT_BYTES` is never sent, and the step stays open until the person settles it.

- **A step split.** A reason about one step held as too large (`hooks.too_large`), with the task it serves and smaller steps, is a split (`proposal.splits`), asked in one row by the band (`LABELS.splitStep`). Its approval takes out that step and its commands alone, into `.frame/retired/` (`proposal.split_off`).
- **Its edits made again.** A line of a step taken out of a plan that still stands (`claims.dropped_steps`) is the step's that set it aside and made it again. It goes line by line, so a sibling's put away with it stays the sibling's, but for one that reads as one of a split step's.
- **Split, or only replaced.** A step counts as split where the review kept at the newest address it was done at says it was too large (`piece.split_steps`), and what it did is then undone as if never done (`piece._undone`). Of any other only the lines set aside go (`piece._less`), so a line the new step wrote over stands in its review as taken out.
- **Done again in the turn of its split,** a step keeps no address there, as it had left the plan by that turn's end. So that done takes no refusal back (`piece.too_large`, `tests/test_split_done_again.py`): read as one that was only replaced, its whole code passed with nobody having read it.
- **Set aside under the carry.** A carry that begins with such a line in the work marks its row `split`, and each call under it keeps a `stray` row with nothing told (`hooks._split_left`). So what is set aside there counts as what is set aside before it.
- **A step accepted.** The reason alone about such a step asks `words.ACCEPT_ASK`, and its yes writes the step closed by the person with the ground `words.ACCEPTED`. By that ground it is told «not reviewed», never closed or passed (`recoil.accepted`), and its plan may finish.

#### Code of a split step no review read

These keep [what a split leaves to be read](docs/proposing.md#what-a-split-leaves-to-be-read). Without them one small edit under each smaller step had the task pass, with the large change read by nobody.

- **Held by the lines themselves.** `wider.unmade` works out at each look which lines of a step split as too large still stand, and which it took out are still out (`piece.left_of`). The task it served then stands open, whatever passed under it (`hooks._unmade`), but with the check off.
- **Which task.** That of the same plan and id; where the plan has it no more, those of the steps that came after the split one (`wider._tasks`).
- **What is none of it.** A line a hand or another step wrote over, one of its own the step took out again (`piece._its_own`), and a file no review is sent (`review.readable`).
- **Made again.** Where a stretch of the work undid what the split step had done, the owners are worked out as if that step had never done it (`piece._undone`). So what the stretch puts in or takes out again is its own step's, and the review reads it by the window kept under `piece.BACK`.
- **By commands alone.** A step no review reads takes the lines it makes again like any other, and its commands then stand for them.
- **Lines that read the same.** One that comes back is back for one removal alone, the split step's first, at any place it may be from between lines like it (`piece._put_back`). Else two braces taken out counted as back with one, or one that was read stayed held.
- **A sibling's like it.** One that was set aside too and reads as one of the split step's counts as set aside with them, or as many lines of the next step went unread. A hand's stays where it was.
- **Done again at the same work,** a step is asked again where it made another's lines its own meanwhile (`piece.gained`), as its pass never saw them.
- **Begun and ended without it.** A path a step only took out again changes in none of its turns, and is in its footprint all the same (`piece._took_again`).
- **Told** beside the task, with its files and lines (`words.split_left`). It sends the agent back as any step not passed does (`hooks._recoil`).

#### Contracts between pieces

These keep the contracts of [the plan built by code](docs/proposing.md#n2): one command that checks the pieces whose work another's uses.

- **What joins them.** A ledger item checked `contract` names the providing step and those that use it (`ledger.CONTRACT_KEYS`), built as a hold of the root naming the pieces it joins, in its plan.
- **When it runs.** At the done of any piece it joins, once a turn, at the addresses of the pieces done (`hold.pacts`, `hold.done`). One that failed runs again once a piece it joins has its files changed.
- **Across it.** One that did not hold opens the pieces across it, under `across` in `holds.json` (`hold.across`, `recoil.Piece.across`), and every task they reach stays open.
- **Gone with a step.** One that joins a step the plan laid out again no longer has leaves with it, and the picker asks so (`proposal._unjoined`). Kept, it would name no step, and no split of that step could be approved.
- **Told** as its own failing row of the block, which holds the turn open in the same turn.

#### The review

These keep [the reviewer](docs/checking.md#who-does-what) and [what it is given](docs/checking.md#n18): one call a finished step, whose form was measured before it was built and is not changed without measuring it again.

- **The request.** The step's words, each row's own words, and the step's change with each line added or removed numbered. `review.request` makes that one form, pinned to the byte by `tests/review/case.json`, with `words.REVIEW_INSTRUCTION`.
- **What the change is.** The step's own lines from git with the whole function around each, its turns joined where one begins at the work the last one left, and from the first whose work another step changed since (`review.spans`, `review.change`). Past `review.WIDE_BYTES` a file or `review.NEAR_BYTES` in all, it has three lines of context.
- **When no call is made.** A change with no code, one past `review.LIMIT_BYTES`, one with a secret still in it, one git cannot show, or a step that owns no line now (`review._review`). Each is kept with its reason, a step whose every file was held back by their names (`words.review_held_back`), and only the change too large holds the step open.
- **Who answers.** `router.DEFAULT`, Opus at medium effort, until the person chooses another, or the session's own as the turn's end event names it (`review.reviewer`), held to `review.NAMED` so it never reads as an option. Where the API answers 404 for the one chosen, the session's own is asked, and after a 404 for that one none is named, so the person's default answers.
- **The call** is the person's own `claude -p` with `--tools`, `--safe-mode`, `--setting-sources`, `--settings`, `--strict-mcp-config`, `--disable-slash-commands`, `--no-session-persistence` and `--max-turns 1` (`review.bare`). On Windows a batch file runs through its PowerShell script, or not (`host.program`).
- **A model of the router's** is asked first, through a child that runs `router.py` alone, so the time and an off end it as they end `claude` (`review._routed`). Where asking again may not mend it, as after an answer that ran to its limit, the session's own Claude is asked, and the record given back says why under `instead`, which is never kept.
- **Each model twice at most.** A call that fails, or an answer without a yes or no for each row, is asked once more, then of the model that stands in, and kept as not reviewed where none does (`review._asked`). One with no time left, or stopped, is no failure and is owed or let go as [what runs now](#what-runs-now) says.
- **Never the turn's end.** A review that breaks is kept as not reviewed with what broke (`review.step`), and a link on the way or a lock not had leaves it owed.
- **Nothing beside it.** No rule here filters the sentence or asks again for a firmer answer, and a look in the plan's other steps passes a row only by a line the first call was not shown ([what another step shows](#what-another-step-shows)). The answer is told as it came, one line and inert (`words.sentence`).
- **What it took** stands in the person's block after the checks, a line a step, only where two or more were reviewed and add up to the head's spend, «review» before the first.

#### The lenses

These keep [the lenses](docs/checking.md#lenses): a question of its own a review answers beside the rows, or without them, and what it finds fails nothing. The words of the questions, and of the paragraph that asks them, were measured on a Claude and an OpenAI model, and are not changed without measuring again.

- **Asked in one call.** The lenses ticked stand in the data as `lenses`, each its name and question (`words.LENSES`), and their paragraph follows the instruction of the rows (`words.lenses_beside`). With Scope off there are no `items`: the rows' words go as `context`, under an instruction of their own (`words.lenses_alone`).
- **Pinned to the byte.** `tests/review/lenses.json` holds one made-up change asked both ways. With no lens ticked but Scope, the request is the one `tests/review/case.json` pins.
- **What a lens answers.** One finding, its lines and a sentence, or no line and an empty one. `lens.places` gives each numbered line its file and its line there, and the record keeps them under `lenses` as `at`.
- **Out of form.** A sentence with no line, or a line the change has not, is no finding: that lens reads not reviewed, the rows stand, and no call is made again for it (`lens.answers`, `review._taken`).
- **An earlier answer stays.** A lens not asked now keeps what it said at the same address (`review._keep`), and one that answered is not asked again there unless its question has other words since (`lens.unanswered`).
- **No answer, asked again.** One that was asked there and gave none is asked at the step's next done, by itself where every row is answered, as `words.NEXT_ACTS` says of any review not made (`steps.Looks.missed`).
- **Ticked at the approval.** `show` gives the picker each lens offered, and `approve` keeps those ticked by the plan's id, just before the plan is written (`machine.set_lenses`). They are in no frame file, so no pull ticks a lens, and one another hand wrote counts for nothing (`watch.ANSWERS`).
- **Where a plan starts.** A new plan opens with Scope and the others as last ticked, and a plan laid out again with its own, Scope alone where none are kept for one the frame holds (`lens.starts`). A take-on starts as a new one, as nobody ticked any for it here; a close and an amend offer none, and a plan approved with none given has Scope alone (`__main__._lensed`).
- **Read as each review is asked** (`steps._lenses`), so a tick counts from the next one, and a row is asked with Scope on alone. A step whose rows were reviewed is not asked again for it, but with Scope off, or shown by commands alone, it is at its next done (`steps._reviewed`, `steps._to_look`).
- **With Scope off** a row with no answer is kept as skipped, and is asked at its next done once Scope is ticked again (`steps.answered`). It stands `skipped`, never passed and settled for its plan like one not reviewed, and its commands run and hold it as ever (`recoil.UNANSWERED`).

#### Who reviews a lens

These keep [a reviewer for each lens](docs/setup.md#a-reviewer-for-each-lens): the person's own hand gives a lens one beside Scope's, for the project and never for one plan, and it counts from the next review.

- **Kept beside Scope's.** The `reviewer` file holds each under the lens's name, none meaning as Scope, and a choice for one leaves every other as it is (`machine.set_reviewer`).
- **A reviewer of its own.** Lenses reviewed as Scope is share its one call, and each other reviewer makes one more, for the lenses it was given that are asked as often, in the form with no items (`lens.apart`, `review._once`). One given the very reviewer Scope has goes with the rows (`lens.own`), but where it is asked once a step or has limits.
- **Nobody stands in.** Where a lens's own reviewer gives no answer, that lens alone reads not reviewed, with why and who, and no other model is asked for it (`review._asked` with `alone`). A step is owed for it only where nothing else of the step was asked.
- **Who reviewed it** ends the line of a lens with a reviewer of its own (`by` in the record), whatever it found.
- **The calls it takes.** `show` names who reviews a lens only where it is a call more, so the picker counts the reviewers of what is ticked (`view.callsOf`).

#### A reviewer asked once a step

These keep [a reviewer asked once per step](docs/checking.md#a-reviewer-asked-once-per-step): it sees one version of a step, after the rows passed, and never the mend. Who was asked of what is written down before anything is sent (`once.py`), so no restart, other session or mend earns a second look.

- **When it goes out.** Last of its own step's calls, where every command of the step held and each row was answered yes or skipped with Scope off (`steps._once_a_step`, `steps._passed`). Until then its line says what it waits for (`steps._waits`, `steps.waiting`).
- **Written down first.** `once.begin` adds the attempt to `attempts.json` through `watch.kept` and looks at what it wrote before the call is made. A record that is not as a hook's own write left it, or one that cannot be written, sends nothing (`once.Unsure`, `watch.as_left`).
- **Spent from then on.** No answer, one out of its form and a call cut short are never asked again, and nothing under it tries twice (`review._own_call`, `review.ONCE`). Only one that never left this computer is taken back (`once.unsent`).
- **Not begun where it would be lost.** With less than its whole time left, the router away or the run stopped, nothing is written down, and the look is still the person's (`review._unable`).
- **Which look was spent.** `once.spent` goes by the newest attempt about that lens, whoever had it, else by the newest its reviewer now had there about others, a reviewer being a model and its effort. So another reviewer named midway, or a lens given to one who was there, earns no look at the mend.
- **By the step's own id,** never its address, so a mend is no new step. A plan laid out again keeps the looks of each step whose words stay, and the picker counts the steps that bring one more (`__main__._ticked_told`).
- **What it found stays.** The answer is kept with its attempt and told by one turn's end, marked `told` only once that turn's row holds it, so one cut before is told by the next (`once.told`). A later version is told that it «saw an earlier version only» (`steps._seen_once`), and the status gives what was found (`hooks._attempts`).
- **What is let go.** No attempt of an open plan is, and of the others the newest `once.KEEP` stay. None holds any of the code, only the digest of what was sent.

#### One more attempt

These keep [one more, theirs alone to give](docs/setup.md#your-own-hand-from-a-terminal): only the person's own hand gives a reviewer another look at a step.

- **The verb.** `again <name> yes` marks the attempt whose id begins so (`once.give`), written as the switch is. `again` alone lists the attempts, each with what one more would take as its step stands, and asks no model (`hooks.again_told`, `review.forecast`).
- **When it goes out.** The next turn's end looks at that step again where it still stands done, and asks that reviewer alone (`steps.given_again`). One that could not be sent then, but for want of time or a stop, is marked `tried`, so no later turn's end says why again, and it goes out at the step's next done (`once.tried`).
- **A record begun again.** `again record yes` empties a record that is not as a hook left it, and refuses one that is (`once.anew`). Everyone may then be asked as if never asked, and each amount of money is whole.

#### Documents, for the lenses

These keep [documents, for the lenses](docs/checking.md#documents-for-the-lenses): what a step changed in documents goes to the lenses ticked where the person ticked that for the plan, and never to a row.

- **Never beside a row.** Where a step changed documents, the lenses that go with the rows get a call of their own to the same reviewer (`review._review`). `review.request` sends `documents` only where no row is asked.
- **One count of lines.** The documents' lines are numbered on from the code's (`review._papers`), so a finding names its place in either. One that rests on documents alone is kept as `design`, and told as a design finding (`lens.answers`).
- **Held back as code is.** Hidden files, files named as keys and stretches with a secret are left out of them by the same rules (`review._sent`). Where they and the code are past `review.LIMIT_BYTES`, the lenses say so with no way out offered (`words.PAPERS_TOO_LARGE`), and the rows are answered all the same.
- **For one plan.** The tick is kept among the plan's lenses as `documents` (`lens.documents`), and is that plan's alone. A new plan starts with it only where the person set so in the settings (`Ticks.documents`, `machine.set_documents`), and one taken on never does.
- **A step of documents alone** stands `documents` as ever, and its lenses are asked by themselves (`steps._papered`, `steps._looks_alone`).
- **Asked anew.** A lens's question is kept by one digest with documents and by another without (`lens.digest`), so a tick changed since asks a lens again at the step's next done.

#### What a lens's own reviewer may use

These keep [the person's limits](docs/setup.md#how-often-and-at-what-limits): each is held before a request leaves, so one past it costs nothing, and nothing of the change is cut to fit (`limits.py`, `lens.Terms`).

- **Tokens in** are told as one for every two bytes of the whole request, more than any measured took, and `limits.CLAUDE_CODE` more where Claude Code makes the call (`limits.about`, `limits.over`).
- **Tokens out** go to the router as they are. `claude` is told a quarter of them (`limits.cap`), as it goes on with an answer that ran to its cap in up to three more.
- **Money** is limited only where a router's price bounds a call (`limits.most`); the verb refuses it for any other reviewer. The most a call can cost is set aside in the write that notes the call, asked once or not, and settled by what its answer says it took (`once.begin`, `limits.paid`, `once.settle`).
- **What is left** for a plan takes off each call of that reviewer or about its lenses (`once.left`), so another reviewer named midway has no money of its own again.
- **Lenses that share a call** are held to the lowest of each limit any of them has (`lens.apart`).

#### Recipes

These keep [the recipes](docs/setup.md#recipes): arrangements of who reviews that fill in the settings pane, and write nothing.

- **By family.** `recipes.RECIPES` names a model of the router's by its family, and the newest the router serves is taken (`recipes.offered`), so no recipe names a model that is gone.
- **Where one is not served,** the recipe says which and gives nothing to fill in, so none is taken in part.
- **On screen alone.** `settings.ts` fills in each check a recipe says, gives every other lens back to Scope's reviewer, and leaves the writing to Save. Under the recipes stands who reviews each lens, and beside that who would (`settings.whoOf`), on the same pages where the pane is short.

#### What a turn's end tells of the lenses

These keep [what a lens tells](docs/checking.md#lenses): what it found goes to the person and to the agent, once for each version of a step, and no row or task moves by it.

- **A line a lens,** after the tasks (`words.lens_lines`): a finding first, in its own words and under them each file once with its lines (`words.places`), then a lens that gave no answer, with why. One that found nothing says so of this change alone, never that the work is sound, and only where that lens has no other line.
- **Files held back.** One line names each file kept whole or in part from what was reviewed now, as a key, hidden or holding a secret (`review.held_back`), with Scope alone too. Its step passes on what was read, since the person decided that a file named is enough, and the agent is told the names at its next prompt (`words.told_back`).
- **No code to read.** A change with no code says so for each lens, and so does a step of documents alone where the lenses read none, which no request is made for (`steps.unlooked`). That comes last, and only from a lens with no other line in the turn, or it would read as one that never looked (`words.lens_lines`).
- **No change of its own.** So does a step whose rows passed by another's change or by its commands, or beside other work the lens read in that turn (`hooks._lenses`). Told «not reviewed», it hid what the lens said of that work, and had the agent make the change once more.
- **A review that failed** is told by its step's own row, never again a line a lens (`hooks._looked`). With no such row, as with Scope off, or where the lens had a call of its own, it says «not reviewed» with why.
- **The turn held open.** A finding of a review made now holds the turn open as a no does, but once alone for a message of the person's (`hooks._recoil`, `hooks._found`), so the agent reads it in the block. Where the turn is not held, its next prompt tells it (`words.lens_told`).
- **What each lens came to, told to both.** Where the turn is not held, the agent's next prompt says of every lens what the block says, one line for all that came to the same (`words.lens_told`, `tests/test_lens_session.py`). A silence there reads as a lens never asked, or as one that passed the step.
- **Never past what was asked.** The session is told, with what each state asks, to mend a finding only where its mend is small and within the request, and else to leave it to the person (`words.NEXT_ACTS`). Without that a true finding grows the change, and each mend gives the lens a smaller one.
- **Once a version.** A lens is asked once at an address, so a step declared done again unchanged tells nothing of it again.
- **A step its commands alone show** is read by the lenses ticked, with its commands' words as what was asked for (`steps._to_look`, `review.Step.shown`). It stands by its commands all the same.

#### Notices and markers

These keep [the markers](docs/working.md#n11) of `carries` and `done` to the step they name.

- **Markers after the call.** Markers are read only in a shell call that runs nothing else, each in its order, in the hook after it (`hooks._markers`), so a denied call declares nothing.
- **Not read, one cause.** Each marker not read has one of `words.MARKER_WHY` and what to do, and a name no step has is answered with the handles there (`steps.known_handles`, `words.carries_unknown`).
- **Text about a marker.** One that runs beside another command (`hooks.JOINED`) is told it was not read, as nobody can tell which edits it covers. Text that only holds one, quoted, in a heredoc or a comment (`hooks.QUOTED`), is told nothing.
- **A marker's name** is read out of its quotes, after the word `handle`, in either case, and by its handle where its words follow (`steps._named`). One that names two steps is told both, and takes neither.
- **The marker's permission.** The hook before a call answers the host's permission prompt with `allow` only where the whole command is marker lines in their strict form (`hooks.ALLOWED`): single spaces, words of letters, digits and `.,:_-`, a line each. Every other call gets no answer, and `tests/test_marker_allow.py` holds the hostile lines.
- **A marker's writes** go through `watch.kept` before the call is let go, so the person's own hand refuses until it ends. Where the hook before could not take the watch, no marker runs, and the hook after says so.
- **Handles** go to the session alone, as it starts and at its next prompt once a plan is approved, in whichever
  session's picker (`words.handles_now`, `steps.untold`), and `status` shows them. A marker naming a piece's row or part
  by its words is its piece's (`steps._named`, `claims.piece_of`).
- **Told again.** That prompt gives the handle of every step still to do (`hooks._to_do`), since a plan brought back
  keeps the words of steps told long before.
- **Done.** The turn's end commits its session's `done` rows with its snapshot. A carry lasts into later turns until its done or the next carry (`piece.carried_on`, `hooks._carried_before`).
- **One more marker,** `needs`, is about [an addition](#an-addition-the-agent-says-is-needed) and carries nothing, so it bounds no step's lines (`hooks._window`). In it alone a slash is allowed unasked, for the folders of a path.
- **A marker's answer** is the session's alone; the person sees after the call only what another hand changed. A done's says its check is still to come, or that with the check off nobody reads it (`words.check_comes`), or the session tells the person the work was checked.

#### Work while no piece is carried

These keep [work declared for no piece](docs/working.md#n12) told once, in the call and at the turn's end, and never as a piece's.

- **One line a turn.** A turn in a root of pieces gets one line for the files it changed while no piece was carried, the band's alert too (`hooks._undeclared`, `piece.turn_owners`). It is `words.not_linked` where a task stood open (`hooks._open_tasks`), else `words.outside_plan`, and the precise reason and how to declare go to the session alone (`words.UNDECLARED_HOW`).
- **Told in the call.** After an edit or a shell call (`hooks.EDITS`), one that failed too, that changed the plan's work while its session carries no piece in this turn, `hooks._strayed` tells `words.strayed` in that call's result. It logs a `stray` row, so the next call tells only its own change, and a shell call made outside the project is told there too (`hooks._shell_elsewhere`).
- **Told while outside.** The turn's row keeps those files under `outside`, with the plan's pieces then and those told as not linked, and each later turn's end that shows a block tells each again in its first words (`hooks._outside_kept`, `hooks._unlinked_kept`). A file stays while it holds work no piece took (`piece.outside`), one gone or blank leaving at once, until a plan approved after them, a piece the row did not know, covers all; nothing read turns on them.
- **Put back.** With those files the row keeps under `before` how each stood before its first change for no piece, until a step takes it (`hooks._stood`, `piece.Owners.stood`). One that stands so again holds no work, so neither the call nor the turn that put it back tells it, and the band counts it no more (`hooks._put_back`, `hooks._outside_kept`).
- **Put back beside a step's lines.** Where a step changed other lines of it since, it is held line by line: each line put in since is a piece's, and each one gone is one a piece took out there (`piece.as_stood`). Whatever is left over, or cannot be read as lines, is told as before.
- **What git brought in** is in no such line: each path a move of HEAD brought since the snapshot this turn is read from, and that stands as it did, by git's own log (`work.brought_since`, `hooks._stop`). Where that log goes past the `work.MOVES` read, all is told, as a commit made here may be among them.
- **Whose change.** A change before the prompt is no turn's (`hooks._turned`), counted in the same line, though a piece whose own lines it touched is told open again.

#### The snapshot and the chain

These keep [the checks never write into the repository](docs/trust.md#n33): the tool never commits, and writes nothing into the person's `.git`.

- **The person's index.** `git status` rewrites the index, so the snapshot works on the tool's own index in the machine folder. It keeps that index between events and reads it again only where the watch vouches for its bytes, else it starts from a copy of the person's; untracked and hidden paths are still found against the person's current index.
- **Never another repository,** and a store of its own. Every git child runs without what the shell exported to point git elsewhere (`work.ELSEWHERE`), the person's own git settings kept, and on snapshots with `GIT_OBJECT_DIRECTORY` set to `objects/` and the project's objects as an alternate.
- **Hidden work.** The snapshot clears assume-unchanged and skip-worktree in its copy, and adds what `.git/info/exclude` or an untracked `.gitignore` leave out, kept under `hidden/`, but a known tool's cache ignoring itself whole (`work.CACHES`, `work._tools_cache`).
- **A repository inside** counts by its HEAD, or by an empty commit's id where it has none yet (`work._no_commit`), in the place of what the kept index still holds there. Another worktree of the project's own repository, as Claude Code makes one for an agent, is no work of the project and is left out (`work._own_worktree`, `tests/test_worktree_inside.py`).
- **Which are hidden, asked whole.** Each name goes to git from the project's top, so none is read as a sign of git's own, and one past a link is not asked (`work._rules`, `work._beyond`). A refusal by git is a snapshot that failed, never one with nothing hidden.
- **The chain.** Each prompt's and turn's end's snapshot is committed on the one before (`work.mark`), its head in `snapshots`, and a piece's work is rebuilt from it alone. A lost chain reads against the head called `work.fallback`, with the root's `.frame` left out as every snapshot leaves it.
- **Read in part.** Who changed which line is nearly all of a long history's text, so each snapshot keeps it unread until it is asked for (`work.Kept`), or every prompt would wait for all of it. Its record is cut by the keys beside it, in the order `work.mark` writes them, and read whole where that cut is no JSON (`work._record`).
- **Past the chain.** Work further back than `work.CHAIN_COMMITS` is not followed. A head no commit here answers to, or one gone that a hook wrote (`work._headed`), is told after the turn's line, with what the change was read against (`words.BASE_GONE`).
- **No log row adds work,** nor any bound of the watch's entries; the base of a turn's end is the chain's.
- **One reader an event.** Each object lookup goes to one long-lived `git cat-file --batch` or `--batch-check`, and each answer of object ids alone, with what is worked out from them (`work.once`), is kept until the next event's `work.root` (`work.git`, `work._pure`, `work.forget`). A reader that ends or is stuck past `work.GIT_SECONDS`, a submodule, and a path git would rewrite leave the question to git itself (`work._served`).

#### A file nobody can read

These keep [a file nobody can read](docs/checking.md#n24) from stopping anything else, and a step from passing with a change of its own unread.

- **A file nobody can read** stands as it was last read, under one line of `work.SHUT` with when it was written where it was written since (`work._closed`). So writing it again changes the work, each line keeps its owner, and that first line is the window's that last wrote it.
- **Once it is read,** what is new in it is that window's piece's, whoever opened it (`piece._writer`), and a review reads it as it was first read since (`piece._until_read`).
- **Only opened.** To make such a file readable is no change of it (`hooks._only_opened`), so neither the call that does
  nor the turn's end tells it as changed for no step. A marker's answer names it only where no step had written it.
- **A pipe, a socket or a device** in the place of a file git knows is that file gone (`work._no_file`), as git keeps none of them and would refuse all the work beside it.
- **A folder nobody can look into** is named as git warns of it (`work._closed_folders`), and its files stand as they were last read. What was made in it while it was closed is the step's under whose carry the session opens it, and no step's where another hand does.
- **Its piece** reads not read, no call made, while a file of its own a review would be sent cannot be read (`review.unread`, `steps._none_passes`), a no as it was. Each such file is named as a standing fault (`words.SHUT`).

#### Git filters

These keep [filters run only where trusted](docs/trust.md#n34): a filter is a command of git's that runs as the person at each snapshot, and only their own word lets it.

- **Filter commands.** Git takes a filter's command from its local, global and system configuration, not from the versioned `.gitattributes` alone (`work.FILTER_CONFIG`), so a filter runs as the person.
- **Filter trust:** a snapshot refuses before `git add` where a clean or process filter is configured, a global one too, and trust is not the person's: `filters` says `on` and the watch took it from their hand (`machine.filters_on`, `watch.Trust.filters`). After a no, the alert `words.FILTERS_UNTRUSTED` gives `hooks/hand.sh filters on` with the `installPath` of `claude plugin list --json`.
- **Filters nobody answered for** cost no message and no plan. The prompt's row is kept with no snapshot (`hooks.prompt`), and a plan is built over the frame with the work not looked at (`hooks.see_anyway`).
- **Told once a session.** Until the picker asked, `words.FILTERS_ASKED` goes to the person with their first message, and again only at the end of a turn with a step declared done (`hooks._filtered`). `/frame-loop` tells it all along, since a filter for a whole account, as Git LFS sets one up, meets projects with no plan.
- **Asked once.** The picker asks with the next plan, each command under `d` (`__main__._filters_to_ask`), and `approve` writes the answer by the person's own hand before the plan (`--filters`). A no is an answer, so OK builds with it (`view.noesOf`), and it is kept as `off`, so no later plan asks (`machine.filters_answered`).
- **What a yes covers.** It carries the very commands the picker showed, and with others configured since nothing is trusted or written (`__main__._answer_filters`). The approval's `said` then ends on `words.FILTERS_TRUSTED`, never on the question, which would read as work left to the agent.
- **A no beside another no.** Where OK sends a row marked no as a change, nothing is approved, so the band writes the no to filters first (`unfiltered`, `filters off`).
- **Whose no.** Only an `off` whose bytes the person's own hand left counts (`machine.filters_refused`), so one another hand wrote is asked about again.
- **Told after a no.** The session is told at each prompt, and the band keeps the alert. The person's message says it only at a turn's end where a step was declared done, as silence there would read as a pass (`hooks._filtered`).

#### The head of the chain

These keep the newest snapshot to the bytes the hooks wrote.

- **A head the watch kept.** `work.head` still gives a foreign head's commit in its form, while `work._only_trusted` empties every decision it carries and the next `work.mark` starts a lost chain rather than making it a parent.

#### The watch

These keep the watch of [the record](docs/trust.md#n31): a change by another hand is told, and never counts as the person's.

- **Hands apart by records.** A hook's own writes are recorded by that hook, so another session's rows are no change; a write of the person's writer outside the picker is told by the band's witness.
- **What it covers.** Each file `machine._hashes` names, by `machine._digest`: the flat records and each plan's own `readings/<digest>.jsonl` and `reviews/<digest>/*.json` (`machine.watched`). Only the plans the frame still names are kept (`watch._active`); one's records gone since are no change, nor is one back with the very bytes a hook left there (`watch._changed`).
- **A hook's own write** goes through `watch.kept`, recorded only where the file stood as the watch last left it. The plain `machine.log` records nothing, as another hand's append would.
- **A stop in mid-write,** as the host sends half a second before it kills when a session closes, waits until the file and its record are both written, then ends the process (`machine._locked`, `host.stop_after`). So no write of the tool's own is told as another hand's.

#### What the watch vouches for

These keep a record's decisions to the bytes its own hook wrote.

- **Records by bytes.** The reviews, an older release's readings, `holds.json`, the chain head and a session's project file are read only where `watch.own(..., strict=True)` finds the bytes a hook's `watch.kept` left (`machine.vouched`, `_session_held`). A foreign review, reading or head supplies no result; a foreign `holds.json` makes every ticked check unknown rather than empty (`machine._unknown_lasts`); and a foreign answer is not kept beside the next review.
- **A watch before the bytes.** An older watch takes each record unchanged from its files state once, without a read taking the lock. A machine folder copied whole moves every machine file's entry together; the next hook write records those bytes.
- **A watch begun again.** One begun where it was deleted holds an empty digest of the chain's head (`watch._empty`), so it is never read as an older release's, and no record beside it is taken as a hook's (`machine._adoptable`).
- **Rows by digest.** A log row is told, or taken as a marker, only where the watch recorded its digest (`watch.ROWS`). The chain is held to the last row's anchor whoever wrote it, and the word is put back only from one whose digest was recorded (`watch._anchored`).
- **No look.** A hook's entry is no look, so `watch.close` takes no change it finds as the event's own.
- **The band's look** is silent to the hooks, puts the copies back but never the record, and keeps under `waiting` the proposals its picker held. Another hand's change it finds and does not put back is told by the next hook (`watch._opened`).
- **A broken watch,** gone, cut short, rewritten, or begun by the band's looks alone beside records they did not write (`watch._begun_by_look`), is told and never a first look. Its ticks and switch count for nothing from a live file or a log row alone; the band's look records the copies again (`watch._looked`), and with no watch at all the first look takes copies but never filter trust.

#### The watch's word and its bounds

These keep what the watch may still vouch for, and how long it keeps it.

- **The word borne out.** Each entry keeps the digest of the word kept after it under `word`, and a hook's look names the writes it took under `took`. Past the newest anchor the word changes only where a look took the person's write, the band's look set it, or the entry after that look carries it (`watch._licensed`); else the watch is broken.
- **A write inside a call** is never taken, whatever its `during` says, where the chain shows the call begun and not ended or the calls kept show it out (`watch._in_call`).
- **The chain's bound.** It keeps the last `watch.KEEP` entries, never dropping the person's hand or the band's look before a hook takes it, nor a write the newest look took.
- **One event, one watch parse.** The reviews of a turn's end open one `watch.event`, and so does each telling of the steps as they stand. Every record read there uses its parsed copy (`watch.own`), which a write of the event replaces (`watch._write`).

#### What runs now

These keep [the line above the prompt](docs/checking.md#n26) while a check runs, and [the off of the switch](docs/checking.md#n25) that stops one.

- **The run's `now`.** A turn's end's reviews run inside `now.running` (`hooks.stop`), as do the person's commands where any will run (`hold.to_run`), one clock from the hook's start.
- **Shown from its start.** A turn's end with a step to review writes its line as it begins (`now.running`, `hooks.owed_pieces`), so no gap follows the commands' line, then which step of how many it is at (`words.now_review`).
- **How it writes.** By `machine.set_now`, an optional write of `watch.kept`, never while this process holds the lock, between `now.NOW_SECONDS` and `now.BEAT_SECONDS` apart (`now.ticking`). What another living check of the session shows there stays, so a review is on screen while the next turn's commands run.
- **Its counts.** Each call of a model as it starts, `claude -p` or the router's (`now.called`), and the tokens its own answer gives (`now.answered`), so nothing is counted that no call told.
- **Off stops a run.** A run begun with the check on halts once its copy reads off (`now.halted`), and `work.ask` stops the call in flight; each row left is `words.STOPPED`, never owed.
- **Whose off.** An off the chain does not show as the person's (`watch.trust`) leaves each row owed (`words.STOPPED_OTHER`), and the alert names another hand.
- **A `now` left behind** by a killed hook is kept only where its process lives, is not this one, and is within its `until` (`machine.set_live`).
- **Ended without a word.** The band draws a run as ended past `line.ts`'s `STALE_SECONDS`, held above three beats by a test, or past its `until` (`words.NOW_PAST`, `words.NOW_STOPPED`).
- **The propose call answers at once,** as nothing of a plan is read before it is approved.

#### Time

These keep [a turn's end within its time](docs/checking.md#n27). Each hook has the time `hooks/hooks.json` gives it, and what runs in it shares that time in order; `tests/test_turn.py` holds each limit. A git call has its own `work.GIT_SECONDS`, and the watch's lock is waited for `machine.LOCK_SECONDS`, or by a check behind the prompt up to `machine.PATIENT_SECONDS` in all (`machine.patient`), but for the band's line.

| Hook, and its limit | What runs, and the time each part may take |
| --- | --- |
| `Stop`, 600 s | Run behind the prompt (below), the hook the host waits for answering at once; the one in the background has a longer limit, so the check before it can end. One deadline, `hooks.STOP_SECONDS`, in order: the snapshot, then under `commands.lock` the done pieces' commands, each taking what is left less `hold.RESERVE` for each one still to come, never under an even share (`hold.share`), one cut short run once more after them (`hold._again`), and under `turn.lock` the commit. Then under `reading.lock`, waited for until 60 s before it: each done step's review, one after another, `review.CALL_SECONDS` a try, `router.CALL_SECONDS` for a model of the router's, or what is left, and what holds. A step with no time left is told as not read, and the last 60 s are for git, the lock and the turn's row. |
| `PreToolUse`, 600 s | The watch alone. |
| `PostToolUse`, 600 s | A shell call's marker, which calls no model; then the watch, and a snapshot after a call that edits with no piece carried. |
| `SessionStart`, 30 s | The watch and the snapshot, and the kept reviews held to the work. |
| `UserPromptSubmit`, 660 s | Each turn a session never finished, the watch, the snapshot and its commit, the prompt's row, and the kept reviews held to the work. First it has the commands of its session's turn's end behind the prompt give way, and waits for that one's commit, never while it reviews (`hooks._wait_behind`). |
| `PostToolUseFailure`, 30 s | As `PostToolUse`, but it runs no marker. |
| `SessionEnd`, 30 s | The watch, and a snapshot where the session ends in mid-turn with a step in hand. |

#### A turn's end behind the prompt

The host runs each turn's end's check in the background, by a hook of ours that wakes its agent, so it never holds the prompt for it and no reload of the plugins ends it.

- **Two hooks.** The band's `classic.Stop` passes the turn's end on with `hooks.BEHIND`, and `hooks.json` gives it two of ours. The one the host waits for marks the check due and answers at once, and the one beside it, `run.sh behind` with `asyncRewake`, checks (`hooks.behind`).
- **It wakes the agent.** Where the turn is held open it ends with exit code 2, its report on stderr, and the host begins a turn with it, `stop_hook_active` set. No message is sent for it, as one stood in the transcript as the person's prompt (`tests/test_woken.py`).
- **One at a time to the commit.** A check holds `behind/<session>.lock` until its turn is committed, as its mark stands, so the session's next turn's end commits its own turn though this one still reviews (`hooks.stop`). Held for the whole run, it had a third message wait `machine.BEHIND_GRACE` out, and what the person changed after that message went in with the turn before it (`tests/test_next_turns_check.py`).
- **The next prompt waits for the work, a plan for nothing.** The mark `behind/<session>.json` is the check's by its process id, taken out once the turn's work is committed, before any review (`hooks.stop`). The session's prompt hook asks that check's commands to give way and waits while the mark stands (`machine.marked`), its own `waiting/<session>.json` beside it, while `propose` and `amend` keep and show a plan as ever.
- **Where a turn's end began.** As the mark goes, a turn's end behind the prompt logs an `ended` row, and its own row after the reviews gives that one's commit under `ended`, so what the next turn logs meanwhile stays its own (`machine.turn_start`). By that commit a check is over only by its own row or a later one's (`steps._over`).
- **The person's off.** While a check runs, `/frame-loop off` first asks `hand.sh stop <session>`, a mark (`machine.STOP`) that no command's window refuses and `now.halted` takes as the person's own. A command it stops is told not run (`hold._run`); then the switch is written.
- **Its life.** It ends with the session; a turn's end cut while it reviewed owes what its `ended` row named (`steps.cut`), through any turn's end with the check off. One cut before its commit has its commands and commit run at the next turn's end of any session here, its rows owed to that one's reviews (`machine.left_behind`, `hooks._replay`).
- **Where no band runs,** the turn's end comes unmarked, so the hook in the background stands aside and the host's own checks and holds the prompt as before.

#### What a check behind the prompt tells

These keep [what a check that ends brings](docs/checking.md#while-a-check-runs): each is told of it once.

- **Told in the turns' order.** Once its turn is committed, a check waits until each earlier one of its session has told what it found (`hooks._after_earlier`, `steps.reviewing`), its time moved on by that long. It then works out anew what was told, sent back, asked and kept outside the plan (`tests/test_told_in_order.py`).
- **Their reports too.** A check gives the band its report once the process of each earlier one has ended, which is a moment after that one's row (`steps.checks_before`, `tests/test_reports_in_order.py`). One that died holds up none, and no message waits for it.
- **A step finished meanwhile** in another turn is no step opened again, so what stands is told by the newest snapshot where a turn was committed since (`hooks._newest_work`).
- **What a check that died had not told.** Its `ended` row holds the files changed outside the plan as its turn left them, and the next turn's end tells those once (`steps.died`, `hooks._never_told`, `tests/test_check_died.py`).
- **Its report** goes into the live file under `reports` as the check ends (`machine.add_report`), and `line` gives it until the band says `drawn`. So one that ended during a reload is drawn once the plugin is back.
- **The person first.** The check waits up to `hooks.DRAWN_SECONDS` for that word before it wakes the agent, so the report stands above what the agent does with it.
- **One row,** which the band places and draws itself (`$.ui.place`, `Placed`), kept in the session's state (`blocks`), each long line going on under its own words (`line.hung`). Where no row can stand, it goes by `$.ui.log` a line a call.
- **Told the agent once.** What it goes on with stands under the turn row's `way`. A prompt sent meanwhile carries it in and says so under `carried`, and the agent is then not woken (`hooks._carried`); the host's own notice holds it, so that prompt adds none.
- **A session cleared meanwhile** is not woken, as its conversation holds nothing of the work (`watch.closed`). The next one is told what that check found at its first prompt (`hooks._ended_since`).

#### The band's contract

The band runs `hooks/hand.sh <verb>` from the project's folder, reads the JSON it answers, all but `status` and `contract canon` answering so, and reads the machine folder's files; [how it works](README.md#how-it-works) gives people the same three parts. A verb whose answer has a sentence from `words.py` carries it under `said`; a refusal always does, with exit code 1, and other answers carry the fields the table names.

| Verb | Takes, and answers |
| --- | --- |
| `where` | `{"folder"}`, the machine folder's path; outside a git repository `{"folder": null, "said"}`. Asked as a session starts, and again only while unanswered or once the session's root moved. |
| `amend <file>` | `changes`, each a check's handle, a reason and a command, with `now` or `ends_review`. The plan rebuilt around them and kept as `proposals/<id>.json`, answered as `propose` answers; the same amend sent again answers the proposal it made. |
| `propose <draft> [--waiting <ids>]` | A ledger, and the proposals that stay in the picker beside it. A title alone, one with a `change`, or the first ledger of a request, `{"lay", "laid", "said"}`, with `id` and `path` null and no `faults`; else the plan built and kept as `proposals/<id>.json`, and `{"id", "path", "faults", "said"}`, `id` and `path` null where nothing was kept, and `laid`, what its request is known by, beside a kept one. One that would be a third plan open is not kept, with why under `said` alone and exit code 1. |
| `models` | `{"changed"}`: whether Claude Code tells another version of a model than the one kept, which is then kept ([a version beside a name](#what-the-person-reads)). Asked in the background, and where it changed, an open settings pane and the picker are read again. |
| `show <id or path>` | `{"proposal", "shown", "check", "settled", "leaves", "revision", "full", "blocking", "filters", "lenses", "ticked", "sieve"}`: the proposal, its bytes' digest, the switch (`__main__.check_on`), `proposal.settled`, the rows it would leave (`proposal.leaving`), what it revises (`proposal.revision`), why it cannot be approved while as many plans are open as may be, else empty (`full`), then the rows still open in those plans (`blocking`, `hooks.open_rows`), and the Git filters nobody answered for, which the picker asks about beside its rows. A close whose rows moved, an amend whose plan did, or a plan an id of which another took, comes as built again, its id in the proposal; one with none left gives `{"proposal": null, "gone", "said"}` and exit code 1. Each of `lenses` has its `name`, `asks`, whether it is `on`, `by`, who reviews it and who gets the code (`words.lens_reviewer`), and `papers`, the same with documents. `more` holds the lines of its details, effort, limits and who is billed (`words.lens_details`); `who`, a word that tells reviewers apart; `once`; and `apart`, where it takes a call more. The tick for documents is last, with its `note`. `sieve` is the request with the sieve under it, as [a change to the plan](#the-sieve) takes it along. `ticked` holds the lines on what the ticks may take, for the band to set its numbers in, with `kept` and `looks`, how many of the steps it keeps still count (`__main__._ticked_told`). |
| `approved <id or path> --ticked … --shown … [--filters …] [--lenses …] --until <seconds>` | What became of an `approve` with those very words that gave no answer, with the band's word on its input: what `approve` answers where it was written; else exit code 1 with `unwritten`, and nothing of it can be written any more, or with `unknown`, and it is asked again. |
| `approve <id or path> --ticked <n,…> --shown <digest> [--filters off\|<commands>] [--lenses <names>] [--until <seconds>]` | Writes and ticks the items by the time `--until` names, only where the proposal is the bytes `--shown` names, and answers `{"written", "approved", "counted", "retired", "said", "word"}`; refused while a call is out or the lock held, it adds `busy`, and the band keeps the OK. A yes to filters is the JSON list of the commands shown, and the lenses the names ticked, one or more; an amend whose plan moved, a close whose rows did, or a take-on whose plan changed, is built again and answered as `propose` answers, with exit code 1, or with why under `gone` where nothing it names is left. So is a plan an id of which another took, with `why` for the line under OK. Of an ask, the items ticked are those they said yes to, each of the others is kept as left open, and `said` holds a line a step (`__main__._settled`). |
| `switch on\|off [--given <seconds>]`, `filters on\|off [--given <seconds>]` | `{"switch", "said", "word"}` and `{"filters", "said"}`; refused while a call is out or the lock held, each adds `busy` and `waits`, what the person reads of an answer that waits. |
| `reviewer [<lens>] [scope\|session\|<model> [<effort>] [once] [reads <n>] [writes <n>] [usd <n>] [--given <seconds>]]` | `{"reviewer", "said"}`, `reviewer` null for the session's own model, else the `model` by its name, a slash in it for one of the router's, with its `effort` or null; refused as `switch` is. A lens named first takes the choice alone and is answered under `lens`, and `scope` gives it back to whoever reviews the rows, `reviewer` then `scope`; `once` and the limits are taken for a lens alone, `usd` only for a model of the router's. With no words, who reviews as it stands with `choices`, each its `model`, `who`, `costs`, `said`, `efforts` and whether it is `priced`, `same`, that choice of a lens, `at`, how a model and its effort read, `thinks`, the name of the row of efforts, `lenses`, each with its `name`, what it `asks`, `reviewer`, `who`, `said`, `once` and its limits, `often` and `limits`, what the lists of those offer, `limited`, the name of the row of limits, `recipe` and `recipes`, `documents`, the tick each new plan starts with or without, its `name`, what it `asks`, whether it is `on` and the words `said` for either, and `router`, why the router offers none; writing nothing. |
| `reviewer documents on\|off [--given <seconds>]` | `{"documents", "said"}`, whether each new plan starts with the documents ticked, as it now stands; refused as `switch` is. |
| `again [<name>\|record yes [--given <seconds>]]` | `{"said"}`. Alone, each attempt of a reviewer asked once a step of an open plan, by the name that gives it one more; with a name, one more is given, and with `record` a record nobody can trust is begun again; refused as `switch` is. |
| `look [--session <id> --waiting <ids> [--refused <ids>]]` | The proposals that wait in the picker and those of them they turned down whole. With the word on its input, `{"restored", "said"}`, with `dropped` for a word in an older form and `locked` where a hook's write holds the lock a moment; with nothing, `{"copies", "digests"}`, writing nothing. |
| `line <session id>` | `{"line", "tension", "flags", "alert", "now", "spent", "units", "unapproved", "parts", "faults", "tasks", "added", "check", "reports", "reviewers", "asks"}` where the watch recorded the live file; where none is written yet, the same as the frame stands with no sentence (`hooks.as_it_stands`), writing nothing; else `{"line": null}`. Spend comes said (`words.spent_said`) and time in `units` (`words.TIME_UNITS`), so the band words neither, and `check`, the person's own switch at once, is said only where there is no row (`__main__._check_said`). `tasks` ends on a row for each addition that stands and `added` says how many do, in the block's own words, with `left` beside them, true, only while one is to settle. `reviewers` holds each reviewer the person chose, its `lenses` by name, none named where one has them all, and `said`, who it is and no more, Scope's first; empty where they chose nobody (`__main__._reviewers_told`). `asks` is the proposal the picker opens by itself, null where none of its steps is left to answer for (`settle.standing`). `keeps`, the ask for a line in Crossings, is there only as a prompt just left one. `reports` holds what each check that ended told the person, as `said` and `at`, until the band has drawn it. |
| `drawn <session id> <at>` | `{"drawn"}`: the band has drawn each report up to the one told at that time. |
| `stop <session id>` | `{"stopping"}`: where the session's check runs behind the prompt, the mark it halts at as at the person's off; never refused while a call is out. |
| `contract check\|canon <file>` | The shared check of one frame file, `{"ok", "fault"}` on a line and exit 1 where it fails, or its canonical text. Run from anywhere, as another client runs it ([the shared cases](#the-shared-cases)). |
| `status` | The whole frame as text, every row with its state, and a task not passed with why and the way on. |

- **Digests.** The band works out a digest only to see that a proposal changed, and asks `show` again where it did; the writer is held to `show`'s.
- **A text that arrives whole.** The host hands the model the first 4,096 characters of a tool's description and cuts the rest with nobody told, while its fields' descriptions arrive whole. So `propose` is registered with `LABELS.tool` alone, held under that length (`tests/node/told.spec.ts`) and to what a real session sends (`scripts/reach.py`).
- **The tool's schema.** `SCHEMA` in `labels.ts` asks for `title` alone, and for the words and four labels of each item, its lists held to `ledger.py` by a test. Its descriptions tell each rule that sends a plan back, so a first send can meet them (`tests/test_propose_text.py`).
- **The band's gate.** Each ledger carries `asked`, the person's request, and `laid`, the digests of [the sieve](#the-sieve) that `propose` answered the session with. A change to an open proposal keeps both.
- **The request** is every message since the last plan was approved or withdrawn, a long paste folded (`frameloop.folded`, `frameloop.requestOf`). A plan proposed again with a reason keeps the request its own plan was approved under, read only where a row of it stands as ticked, and is [sorted with what was sent since](#a-change-sorted-with-what-was-approved).
- **The words after the command** stand once, in `LABELS.usage`, which the answer to an unknown word lists and the host's `prompt.autocomplete` offers by the letters typed (`line.completions`). The list opens on a heading, as the host puts the command's name before an answer's first line, which would break its columns.
- **At a person's own terminal** a verb prints what they read alone, its sentence with each fault, the folder, or who reviews and who could (`__main__._read`), and its JSON to anything else.
- **Cut at its time.** A verb that gave no answer in its time is told by `LABELS.noAnswer`, never by the host's own error (`frameloop.lostOf`).
- **Sent again.** `propose` reads an older band's `--again` as no flag, since no plan it could keep is sent back.

#### The live file

What the hooks write for the band at each event, and what `line` answers from it.

- **The live file** is the hooks' own write at each event (`machine.set_live`): `line`, `tension`, `flags`, `parts`, `faults`, `tasks`, `added` where an addition stands or work was not reviewed for one, `alert` with `checked`, `at` and `watch`. `spent` is kept through every write, `reports` until the band has drawn each, `asks` until the next turn's end, and `unapproved` while its proposal waits.
- **The run's fields, and one event's.** While a run goes on it holds `now`: `said`, `began`, `at`, `until`, `pid`, `calls` and `tokens`. `keeps`, the ask for [a line in Crossings](#a-line-in-crossings-for-a-finished-plan), is left out by the very next write.
- **Its line** is the last turn's end's own (`hooks._said`), so no other event's sentence or other hand's line is carried on.
- **A plan's parts** (`hooks._parts`) tell the band the root is a plan, so it counts tasks; it names no piece or part, and says the switch once where work waits on it (`LABELS.checkOff`).
- **Its flags** are `hooks.FLAGS`.
- **Its open tasks** and what stands of the additions, `added`, are written anew by a marker that declares a step done, or takes one up again (`hooks._tasks_marked`). So `/frame-loop` tells a check still to come in the very turn that did the step, before its turn's end.
- **A standing fault** reaches the person's message once, where it first shows or its words change, kept under the turn row's `standing` (`hooks._standing`, `hooks._fresh`). The session is told it every time, and the live file keeps it under `faults` for `/frame-loop`.
- **The alert** is the first thing an event told that the tool could not do or another hand did, else a turn that declared no piece. A start and a prompt set it anew, a turn's end keeps one a turn's end set (`checked`); a call that told nothing leaves it, but `line` drops another hand's switch once the person's own stands since (`words.foreign_switch`, `watch.switched_since`).
- **What is the person's own** (`words.OWN_THINGS`), changed by another hand, is one sentence; the switch's ends with the check as the person set it, in the switch's own words (`words.foreign`).
- **Null where there is none.** `line` gives `alert`, `now` and `unapproved` as null where there is none, and a dead run's `now` with `ended`. The band asks again whenever the file's text changes and after its own switch, which writes no live file; switched on, a task written skipped is told open (`__main__._switched`), and counted so by its row (`__main__._counted_on`).

#### The picker and the band's line

These keep [the picker and its keys](docs/proposing.md#the-picker) and [a change at the prompt](docs/proposing.md#n7); the page tells what each shows, and these the code that keeps it.

- **The settings pane** is a pane of its own beside the picker's, by `/frame-loop settings` and the person's hand alone (`band.tsx`'s `settingsOpen`). Pure functions hold it (`settings.ts`), and its title says it is for this project alone.
- **A tab for each lens** and one for the recipes, each on its digit, drawn as the picker's groups are (`settings.barOf`, `band.tsx`'s `barOf`). The bar stands first in every state, however short the pane, since a digit acts only while its Button is drawn, and a lens with a reviewer of its own bears a mark.
- **The tab shown** stands on a background (`band.tsx`'s `TAB`), and under the bar its name is a heading in bold, in both panes, so no colour alone tells it.
- **The row under the cursor** has a background across the whole pane, in both (`band.tsx`'s `rowOf`, `ROW`), beside the `❯` before it. The settings pane keeps the row the host's ring moved to, as its `ui.focus` hook hears it (`settingsAt`, `Offer`'s `ring`).
- **One column.** Whatever a tab holds starts where the names of the recipes start (`settings.COLUMN`), and an open list
  two cells further in. The tabs and the last line alone stand further out.
- **Its last line** holds the keys that act, and while the host's prompt has the keyboard how to give it to the pane
  (`settingsScreen`'s `focused`), never a key that would do nothing.
- **Documents in new plans** is one row of Scope's tab, set apart under who reviews, as it is one choice for all the lenses (`settings.papersRow`). It has the name and the words of the picker's tick, and no recipe moves it.
- **Nothing before Save.** Opening it asks the verb `reviewer` with no words, and a pick changes the pane alone. Only Save gives the verb an answer, once for each choice changed, and it is drawn only while something is, with how much (`settings.saves`).
- **A saved one that waits is shown.** While a call keeps it from being written the verb still answers the one before, so the pane draws the pick `answers` holds, with why it waits and nothing left to save (`settings.waited`). Once it is written or refused for good the open pane asks the verb again, and what they picked since stays (`settings.renewed`, `band.tsx`'s `settingsAgain`).
- **Saved where it was opened.** The pane keeps the project it was opened in (`Offer`'s `place`), and Save writes there though the session has moved to another since. The transcript then names that project (`band.tsx`'s `inProject`).

#### The settings pane's lists

How a list opens in the pane and takes the keys, and where who reviews is told outside it.

- **Every list its own,** a Button a row, opened under the row it belongs to (`settings.rowsOf`), since the host's own takes every key while the ring is on it and shows about nine rows at any height. While one is open nothing stands under it but the keys.
- **Esc in a list** closes it alone, as `settingsFolded` opens the pane again to take the keys back (`ui.close`), and a pick or another tab closes it too.
- **Where the rows are too few,** as inline, where the host gives a pane about a third of the terminal, blank lines go first and then what the lens asks. A list shows a page at a time, at first the one of what is picked, its last row saying how many stand above and below (`settings.listIn`).
- **The keys go with it:** to what is picked in a list that opens, back to its row as it closes (`settingsScreen`'s `first`), once the pane is drawn anew (`settingsRing`).
- **Who reviews is named** in the picker's tab Lenses alone, under each lens, the default too, as its header says which lenses are on and not who has them. A turn's end's block ends on who reviewed, the default too, or on who did in its place and why (`words.reviewed_by`).
- **`/frame-loop`** ends on each reviewer once they chose any, with the lenses it has, so no lens is left to guess (`line.ts`'s `commandText`). With none chosen it names nobody, and who gets the code and who is billed stay in the pane.
- **The picker is pure.** `picker.ts` is `(state, event) -> (state, effects)`, `band.tsx` carries the effects out, and `view.ts` draws plain pieces, each made safe to draw (`view.paneScreen`).

#### The picker's header, tabs and headings

What stands around the rows of a plan, and where the person first lands.

- **The header** holds the project, the check where it is off, and the lenses that are on by name, and nothing else (`view.headOf`). Names that have no room beside the project go on a line of their own under it.
- **In five groups.** `view.groupRows` puts Decide, Work, Found, Checks and Lenses in that order, the digits counting up the tabs shown with no gap. Every group draws OK once nothing is left to answer or a row is marked no, and Decide always, so it alone stays in the bar when empty (`view.okShown`, `view.groupsOf`).
- **Under headings.** Decide sets what it asks under `LABELS.decideAsks`, `decideRisks` and `decideLeaves`, in that order (`view.headingOf`). No row says again what its heading does, but the session, which sees none, is told it with the row.
- **Where it opens.** On Decide where anything asks, else on Work with the cursor on OK (`view.firstGroup`, `view.openCursor`). The last answer in Decide leads there too (`picker.ts`'s `onward`), so no plan is approved with no task seen, and one enter builds it.
- **Its counts.** The bar counts what is left to answer in Decide, the pieces in Work, the ticks in Lenses and the rows elsewhere, with no naught (`view.groupCount`). The closing line counts what `approve` answered, as a plan laid out again keeps tasks it does not list (`view.closingOf`).

#### What the picker shows

How a plan is laid out in the pane, row by row, and what its rows ask.

- **A plan as the person reads it.** A row a task, each piece under it, then each question a part puts (`view.rowsOf`); a piece resting on nothing asked is extra. The rows are built indexed by task, never tasks times pieces.
- **A rest chain is walked once.** `frameloop.restingOn` keeps the first row above a single-successor chain, so later parts that enter it read the answer already found rather than walk the chain again.
- **Layer, role, provenance and status** decide no state, and the picker shows none of them, though role and provenance say what a row is, as a task, an extra or a risk. A row's tick covers all four (`claims.claim_tick`), so another hand's change to one unticks the row.
- **What was found** stands in Found alone, and under `d` of each task, extra or piece that rests on it (`frameloop.proposalOf`). A declared item no task or work rests on, through what else was found too, asks whether to leave it for later, led by `Your words: ` only where its words stand whole in the request (`view.theirs`).
- **Answers kept.** A proposal that takes another's place keeps each `Yes` of that one alone, and each row marked no, whose words and question stand, without the picker's number in its key (`picker.keptKeys`, `keptNoes`). Rows that say the same are told apart by their place and their count, an amend keeps either only of the same amend, and a close a yes only under a reason in the same words.
- **A plan laid out again.** The rows whose words it leaves out, whatever has their ids now, ask one yes in Decide, a check whose words stay with what it ran (`view.rowsOf`, `proposal.leaving`). Beside `LABELS.again`, over its reason, stands what it adds, revises and keeps (`view.countsOf`), and Checks marks a check the plan held in the same words Kept or with the one it replaces (`proposal.revision`, `view.beforeOf`).
- **A row taller than the window** keeps the cursor while the page keys turn it, and they go on to the next row once its last line was shown (`view.pageTo`, `view.fit`'s `paged`). Drawn from its first line alone, its end was on no screen, and an OK covered words nobody could read.
- **One line under a row.** Enter opens one `Input` (`Open.changing`): an empty Enter on a row under review answers yes, words go through the band's own submit, and esc or the ring moved off sends nothing.

#### The picker's queue and its close

How proposals wait, how one closes, and what the session and the band's line say meanwhile.

- **The queue.** One proposal is open and the rest wait. One takes an older one's place only where both are new or about the same plan of the frame, an amend with every check the older one changes and a close with every row that one names (`picker.ts`'s `takes`).
- **One for each project.** `Picker.at` names the project it is of, and those the session left are put away whole under `away`, taken up again as its root comes back (`picker.arrived`). An answer that comes late goes to the picker it was asked for (`picker.stepOf`), an approval is written where its plan was shown, and the band says where a plan waits (`picker.elsewhere`).
- **A waiting plan nobody can read** is asked of `show` `LOOK_TRIES` times in all, `LOOK_WAIT` apart. One still unread is told to the person's transcript and to the session as closed with nothing written (`picker.closedTold`).
- **The answer to a change.** While the person's change to the open one stands, only what is about the same plan takes its place, or a new plan where that one is new, and any other waits behind it (`picker.ts`'s `answers`). A close is about it where it names a task or a step of its plan, or a row the open close names too, never by a row under a step, as another plan may have its words.
- **A change.** A line sent while the picker is open reaches the session as the person's change (`picker.changeTold`), and the picker is closed until the main turn ends (`turned`).
- **Closing.** OK, a change and esc close it, esc first backing out one layer (`regain`); closed by esc, it waits with its answers until `/frame-loop` (`Open.aside`).
- **What each prompt says** once a session has proposed: what the picker holds, that nothing of it is approved, and to build nothing toward it. The band's own submit of a change sends the person's words alone, with `asUser`, and its `classic.UserPromptSubmit` hook adds the rest for that prompt alone, as a plugin's own `prompt.submit` hook does not see its own submit.
- **The band's line** draws the first state that applies, or nothing: what runs with what it spent, a warning, the approval's line dim for `CLOSING_SECONDS`, then the flags that ask for the person's eye (`restFlags`). While a proposal is open it draws a warning, what runs with what it spent, and where the picker waits, a row each (`waitingRows`).
- **What it leaves to others.** The counts and the session's spend are `/frame-loop`'s to give, and the `propose` and `amend` calls are one quiet line each in the transcript (`ToolUse`).
- **A settled plan** leaves the files changed while no piece was carried, and that notice as an alert, to the block that told them (`alertOf`).

#### A close that can make room

These keep [a close that opens first](docs/proposing.md#when-more-than-one-plan-waits): behind a plan that the open ones hold back, the close that would let it be approved was never reached.

- **Which one.** The oldest close that waits and names a row still open in a plan that holds it back, by its words in `blocking` of `show` (`picker.inFront`). Nothing else changes its place, and with none the plan stays as it is.
- **When it does not.** While anything of the person's on that plan is under way: a line, a change, an OK, or what waits for one to end. Nor over a picker they closed by esc, nor with text at the host's prompt (`band.tsx`'s `closeInFront`).
- **One look at a time.** The pane's drawing and the clock may both ask for it, so the first takes its claim before it awaits anything (`waits.oneAtATime`), and a close nobody can read is told once. While another event is still carried out, the swap is left to the next tick.
- **A key meant for the plan before.** Within `SEEN_MS` of the swap a y or an empty line answers nothing, as an OK builds nothing (`band.tsx`'s `saysYes`).
- **What the plan behind keeps** is all they answered and ticked in it, under `Waiting.was`, each yes only while its bytes are the ones they read (`picker.back`). A new plan that takes its place there starts without them, and a message sent before the swap withdraws it no more.

#### A plan dropped at the person's word

These keep [withdrawn only at your word](docs/proposing.md#changing-it): the session's `withdraw` closes the open plan at a message that asks for that, and takes nothing else.

- **At the newest message, whole.** The call gives the message as the person typed it, and `withdrawable` holds its digest to the one `Open.said` keeps of their newest since the plan opened (`frameloop.markOf`). A part of one, an older one, or one they acted after in the picker is refused.
- **While their OK is being written** the call waits for that write, and nothing else does (`Open.drop`). The very step that ends the write closes a plan it left unwritten, before its OK is asked for again (`picker.dropped`), and of a written one the session is told that it is approved (`band.tsx`'s `builtHere`).
- **What ends such a drop** is a newer message or answer of theirs, which leaves the plan as it stands, or `DROP_MS` with no answer of the write, which ends the call's own wait alone. A plan built again meanwhile of the one they dropped is never opened.
- **What code cannot tell** is what a message asks for. The session says so itself, as `asks_to_drop`, and no list of words stands in for its reading.
- **Nothing of theirs is kept.** `Open.said` is a digest, and none of a message that holds a paste, which withdraws nothing.
- **Settled where the plan is.** The reducer looks at the plan's id and the message in the project the call was made in (`picker.ts`'s `withdrawn`). The line in the transcript, the answer to the session and the new request follow only from what it let go, so a late call takes no other plan and starts no request afresh.

#### The question the picker opens by itself

These keep [the question's place in the picker](docs/checking.md#what-the-picker-asks-by-itself): how the ask of [what the person is asked](#what-the-person-is-asked-by-itself) stands beside the plans, and what closes it.

- **An ask stands behind every plan.** The band opens the one `line` names under `asks` with nothing typed (`band.tsx`'s `askedOf`). A plan proposed meanwhile comes in front, and the ask keeps its answers until it is back (`Waiting.was`).
- **An ask is no plan.** A line typed at the prompt while it is open is a message like any other, and the session can neither change nor withdraw it (`frameloop.isAsk`, `picker.withdrawable`). Words typed under a step go to the session with that step, and it stays closed until the check after them has ended (`checked`).
- **Opened by itself,** its OK is no OK within `SEEN_MS`, as for a plan drawn in another's place. Closed by esc, it opens again by itself only for a step the person has not seen, or where an OK of theirs waited, which a step asked about anew never takes over (`picker.askedAnew`).
- **Its answers are sent at once,** as an approval is, a no too (`words.steps_answered`, `sentNow`). Left for the person's next message, a session at rest went on knowing nothing of a step they had closed.
- **A step that changed since the question** takes no answer (`settle.still`), and the message says so with what follows (`words.ANSWERS`). As «changed after shown» alone, it told the session neither that the yes was not used nor that it is asked again.
- **Who answered** stands in the first words of that message alone, and each step reads «closed» or «left open». As «closed by you» the session would take it for its own act.

#### The picker's keys and its OK

What the picker does with each key the pane hears, and when OK builds.

- **A row marked no.** n marks any row but what was found No (`declined`), and y takes it back, answering yes at once where the row asks. OK then sends those rows as the person's change, each in its words, or with its question where they say nothing alone, and builds nothing (`picker.declineText`, `sendDeclined`).
- **A no to all that is new** leaves nothing of a proposal to approve (`view.turnedDown`). While an addition, or a look with no answer, is to settle (`left` of `line`), such a one leaves as that no goes out (`Open.over`, `sendDeclined`), or it would count as waiting and keep that addition back.
- **With none to settle yet** it opens again like any other, and each look names it under `--refused` (`picker.refusedIn`). So the check that finds the first addition is not kept quiet by it (`settle.busy`), and the band then lets it go (`letGo`), until they answer something in it anew.
- **What is new in it** is each row the plan in the frame does not hold in the same step, for the same tasks and by the same check (`proposal._stands`), and what it would leave out or close. So a moved row that nobody answered keeps it, and so does a wish: a no to what they approved before, to leaving out words of theirs or to how a row is checked, and a tick on a lens.
- **Sent again about such a row,** a plan is read as a fresh one (`__main__._fresh`).
- **The lenses,** a row each with its tick, take no yes, no nor words, and never keep OK waiting; the tab says how many
  calls a finished step takes. Space or a press ticks one, and the last tick stays (`Open.lastLens`).
- **What the ticks may take** stands under the lenses, for a whole plan and for a step done again (`view.mostOf`), the calls of a plan's end in both with Scope on. The plan's holds each step one laid out again keeps as it stands and not passed yet, and of one that passed the look a reviewer asked once has not had there (`__main__._still_to_come`).
- **A reviewer asked once a step** says so under its lens, with who gets the code, and its limits and who pays stand under `d`. One that also sees every version for another lens says that there too (`view.laterOf`).
- **A plan taken on** that has such a reviewer ticked asks one question more, as nobody here knows what looks it had elsewhere. A no leaves those lenses out and builds the plan (`e0` in `view.rowsOf`, `frameloop.ticksOf`).
- **The ticks are the person's,** so they stay on screen whatever plan takes the open one's place (`picker.ticksKept`).
- **The list of keys** (`h`) is broken into pages where the pane is too short for it, as inline, each with its last line: h turns the page, then closes it (`view.helpPaged`, `Open.helpAt`).
- **An early OK** builds nothing while rows are still to answer, and OK says from the start how many are left, dim until none is (`LABELS.okLeft`).
- **Its keys in every state.** The band's `ui.key` hook takes each of the picker's keys while the pane holds them and no change line is open (`picker.paneKey`). So one pressed while no Button draws it never hands the keys to the host's prompt.
- **An OK not meant** builds nothing: an o within `TYPING_MS` of another letter, as in a word begun by mistake, and any OK within `SEEN_MS` of a plan drawn in another's place, as one meant for that other. The same holds of a picker that opened again as an OK that waited was dropped.
#### An OK kept or taken back

These keep [an OK that waits](docs/proposing.md#an-ok-that-waits) theirs until it is written: what comes after it, up to that moment, counts.

- **An OK is kept** where `approve` answered `busy`, as a call was out or the lock held (`Open.given`). The picker closes, so a line typed next is a message and no change, and the line above the prompt says so (`LABELS.okGiven`).
- **A kept OK taken back.** A no, a tick, words of theirs or a plan in its place drop it, during a try too (`Open.again`), up to the moment the writer starts (`picker.stands`), or a no goes unheard and the plan is approved. What the writer then writes stands, told as it was given, and an OK refused for good, or that asks something new, opens the picker again.
- **The same plan with other ids** keeps all they answered, ticked and wrote in it, and stays closed where esc closed it (`picker.ts`'s `renamed`). An OK that waited never moves to it, as the writer is asked by the one it was pressed on.
- **An n right after OK** is a no to the row they stood on as they pressed it, though Decide is drawn by then, and takes that OK back as one kept is (`Open.from`). No other key acts while the plan is written, and with no such row the OK stands.
- **A no or words sent while the writer has the plan** wait in `Open.sends`, and go out in the very step that ends that write, only where nothing was written (`picker.sent`). Sent at once, a no stood beside the approval of the same plan, and Claude had both.
- **Words that wait so** outlast a turn's end, a check and a line typed after them, and the picker stays closed on them, the line above the prompt at «writing…», until they went out (`picker.wordsWait`). Opened again before that, a no or more words took their place, and the first never reached Claude.
- **Words that follow an approval** go as a message of their own, with nothing said of a change (`follow`, `sendWords`). They open the next request, as `meanwhile` keeps what was sent since that OK.
- **Words not sent yet** as the plan was written under their line go to the host's prompt, before what they typed on there, and to the transcript where it takes none (`band.tsx`'s `atPrompt`). They were lost with the pane, a whole paragraph where the writer was slow.
- **While a line is open under a row** a kept OK is asked for not once more, and an attempt under way does not begin to write (`picker.stands`). The clock goes on asking (`okLater`), and an empty line left open in a project the session has left is closed there (`picker.arrived`).

#### An OK with no answer

These keep [an OK with no answer](docs/proposing.md#an-ok-with-no-answer) from being told on a guess: the writer may have written the plan though its answer was lost, so what became of it is looked up.

- **Written by its time, or never.** `approve` is given `--until`, and past it the watch refuses that attempt's writes in the lock's own hold (`watch.no_later`). So one found not written can never be written later.
- **An attempt is known by all they answered.** Its id is made of the plan, its digest, the ticks, the filters, the lenses and its time (`__main__._try`), and each entry its hand leaves in the watch names it under `journal`. A frame or a tick that matches proves nothing, as another attempt or another window may have left it.
- **What counts as no answer** is a run cut at its time, one that broke, and one with nothing to read, but never one that could not be started (`frameloop.isUnsure`). Of all the verbs `approve` alone says `broke` beside its reason, as it may have written before.
- **No entry is no proof,** but where the chain goes back to before that attempt. In a chain begun since, only files last written before the attempt show that it wrote none (`proposal.entry_of`), and else the answer is `unknown`.
- **Looked up again and again** by the verb `approved`, every `WAIT_AGAIN_MS`, whatever fails on the way (`band.tsx`'s `lookedUp`). What it finds goes on by the same road as an answer of the writer (`became`).
- **No look meanwhile.** While nobody knows, the band makes no look in that project (`unsure`), past the notice too, as it would put back what that OK wrote. It looks again once the word holds what was found (`saved`).
- **The word** goes to `approved` as the band holds it from before that OK, and comes back with what the attempt's own entry added (`__main__._worded`). So no other hand's change goes into it.
- **Told once each.** After `UNSURE_MS` more the session is told that nobody knows (`LABELS.unknownTold`), their words go to it with that, and a no waits on. The result follows once it is known (`Open.follows`).
- **Over a reload** the attempt stands in the picker as `Open.tried`, and is looked up and never made again (`takenUp`).

#### Formats kept on disk

Each file the tool keeps, in the machine folder or beside the frame, as a rebuild must read and write it; [where your ticks live](docs/trust.md#n35) tells people where the folder lies.

| File | Holds |
| --- | --- |
| `approved.json` | `{"version": 1, "ticked", "sets"}` (`approval.text_of`), the ticks in the order they were approved (`approval.ordered`), an addition they approved by its id among them (`claims.addition_tick`); past `approval.TICKS_BYTES` it is no ticks. |
| `approval-journal.json` | One approval cut short: each file it writes with the digest before and text after, the aside, and the hand entry's names, ticks, sets and unticked ticks, and when (`proposal.journal`). Written and sealed in the watch before the first write, and removed once the watch holds the approval, a write of it failed, or recovery finds it cannot finish. |
| `switch`, `filters` | `on` or `off` and a newline; anything else is off. |
| `lenses` | The person's lens ticks: under `plans` the names by each plan's id, `documents` among them where they read those too, and under `last` where the next plan starts, with `documents` beside them, true, only where each new plan starts with those ticked (`lens.written`). With no file, or one whose bytes their own hand did not leave, Scope alone is ticked. |
| `left-open` | The steps the person left open when the picker asked, a JSON object: by each open plan's id, by the step's id, or for a row asked at the end by a digest of its step and words (`settle.name`), the digest of how it stood then (`settle.mark`); by an addition's id, what was approved of its plan then, each description by a short digest (`added.agreement`). With no file, or one whose bytes their own hand did not leave, none is. |
| `reviewer` | Who reviews, a JSON object by check, `review` the plan's rows and each lens with a reviewer of its own under its name: null for the session's own model, else `model` and `effort`, that null where the model is left to itself (`router.written`), and for a lens how it is asked where that is said, `once`, `reads`, `writes` and `usd` (`lens.terms`), beside a null `model` where the session's own is asked so. With no file, one in no form, or one whose bytes the person's own hand did not leave, `router.DEFAULT` reviews. |
| `attempts.json` | `{"version": 1, "attempts"}`, the oldest first, each call of a lens's own reviewer that is asked once a step or whose money is limited (`once.Attempt`): its `id` and when, `at`; the `plan`, the `step` by its id and its `words`; `model`, `effort` and `lenses`; the `address` and the digest of what was sent, `patch`; `once`; and `most`, what was set aside for it in the router's unit, or null. Once answered, what it took, `cost` and its `answers`, and later the marks `told`, `again` and `tried`. Written before the call, and read only as a hook's or the person's own write left it. |
| `finished.json` | `{"version": 1, "plans"}`, each finished plan the frame still holds, by its id (`finish.note`): `plan`, the digest of its rows and checks; `on`, whether the check was; under `rows` each row's state by its id; under `steps` each step's address at its last done, or null; and `added`, the address what its work added is kept at, only where that was asked. A hook's own write, its bytes in the watch. |
| `replaced.json` | `{"version": 1, "steps", "stands"}` (`wider.given`): under `steps`, by the id of each step taken out of a plan that still stands, the ids of the steps that took its place, none where none did; under `stands` the ids of the person's steps the frame held, and of one gone whose place is not settled yet. Begun at the first plan the hooks find, with none told of a step out by then. A hook's own write, its bytes in the watch. |
| `proposals/<id>.json` | A plan as `ledger.build` makes it: `id`, `kind` `piece`, `place` `""`, `title`, `items`, `holds`, `reason`, `found` and the `ledger` whole, with `plan` where laid out again, and for an amend `amend`: its `base`, and under `changes` what each change is and stood for (`proposal.CHANGE_KEYS`). A split adds `split`, the words of the step too large. A take-on, `kind` `take`, keeps its `plan` and its `base`, and a close, `kind` `close`, what it closes, neither with a ledger. An ask, `kind` `settle`, holds under `asks`, beside each item, how that step stood: its `plan`, its `step` by its id, its `state` with `why`, its `address` and the lines `told`, and for an addition its id under `addition` with what was approved then under `agreed`. Ids count up from 1. |
| A ledger, in a plan | `ledger.KEYS`, an item `ledger.ITEM_KEYS` with values from `ledger.ROLES`, `ledger.PROVENANCE`, `ledger.STATUSES` and `ledger.CHECKS`; a step of the order holds `words` and `carries`. A plan brought back may hold `since`, two texts: what was sent since its approval, before another plan's and after (`ledger.SINCE`). |
| `readings.jsonl`, `readings/<digest>.jsonl` | What a release before this one's check gave, kept and never written now, a reading a line: claim, step, prediction, tree, `sides`, outcome (`machine.OUTCOMES`), trials, and the evidence `runs` and `records`, the flat file holding the joined plan's and each other file its plan's (`machine.plan_folder`). Its passes alone are read (`steps._passed_before`), where the watch vouches for its bytes. |
| `reviews/<address>.json`, `reviews/<digest>/<address>.json` | A step's review by its address, the flat folder holding the joined plan's and each other folder its plan's (`review.name_of`): `version` 1, `why` null or the reason there is none, its `cause` where there is none, but for a change too large (`review.TAKEN` and those beside it), the `step`, its `address` and its `rows`, each with its words and the review's `lines`, `sentence` and `verdict`, or a `why` where Scope was off; where lenses were asked, `lenses`, each by its name with its `lines`, `sentence` and `at`, and `design` where it rests on documents alone, none of them where it found nothing, or its `why`, the digest of its `question`, and `by`, who answered, where it has a reviewer of its own. Where rows were looked for in the plan's other steps, `wider`: the addresses `among` which, and its `rows`, each with its answer and the addresses it rests `on`, empty where it passed nothing, with what that call took. A row looked at as its plan ended has `over` too, the words of the steps that replaced the code it had passed on, and `why` in place of an answer where nothing could be read. The review of a plan's tasks in their own words stands among them with `whole` true, under an address of all the plan's steps, its `rows` the tasks. So does what its work added, with `added`, each with its `sentence`, `lines`, `at` and whether it is `certain`, null where nothing says, its `rows` empty, the steps `unread`, the steps whose description was `kept` back, `asked`, the digest of what it was asked beside, and `tree`, the snapshot it was asked of. Each addition keeps its `id`, those the plan needs stand under `needed`, and `answered` holds by id what the agent said of one that was read, its `step`, `at` and `tree`, with `why` where no answer came. Beside them the files `left` out and why, how many `lines` were numbered, the `patch` as a digest alone, and the `documents` where lenses read them, `large` in bytes where past the limit, and the `tries`, `model`, `effort`, `served`, `seconds`, `tokens` and `cost_usd`, null where a call told no price. A hook's own write, its bytes in the watch, and one another hand wrote answers nothing. |
| `accounts/`, `runs/`, `stood.json`, `cache-rates.json`, `withhold.json` | What an earlier release's check left. Neither read, written, watched nor deleted now. |
| `log.jsonl` | A JSON row a line: each prompt's snapshot, each turn's end with its line, the watch's head and `owed`, the `carries`, `done`, `marker` and `stray` rows, a `needs` one with the addition, the step and the lines a session named, a `left` one with the work as a session left it in mid-turn, the process a prompt's session runs in as `host`, a `briefed` one where a session was told what to do with a plan, a `stray` one with the work before its call's own change, the files changed outside the plan under a turn's `outside`, a turn's `way` on with what it was `sent` back for, the ask it left as `asks`, the steps a lens found something in or gave no answer about as `lensed`, a prompt nobody sent by hand as `automatic`, a `finished` row with each plan noted as finished, its tasks and how each ended, and under `added` how many additions its work held, a `brought-up` one with the plans a prompt took up since, a `proposal` row with the work as each plan was kept, `ended` where a turn's end began, with its snapshot's commit, its process and when that began, the rows it is about to review, the files changed `outside` the plan and the cut turn's ends it took, and `broke` where a hook failed: the event, the kinds of the error, and its way through the tool's own code, each step a file, a line and a function, with no value of the project's. A turn's row says `unkept` where no history holds its snapshot, with the commands that `held` in it, each by its tick and address, and the work they held at as `held_at`. Past 4 MiB it keeps its last 1 MiB. |
| `snapshots`, `objects/` | The chain's newest commit, and the git store of every snapshot (`work.mark`), a turn's end's marked `whole` since tasks are asked about in their own words. |
| `index` | The tool's git index between snapshots, kept whole through `watch.kept` and read only where `watch.own` vouches for its bytes; an index gone, empty, cut short or written by another hand is replaced from the person's. |
| `starts.json` | By row, the chain's commit at which the hooks first found it ticked. |
| `holds.json` | The last result of each check that did not hold (`machine.RISES`), with `across` for a contract. |
| `.frame/retired/<hash>.json` | A plan retired from the frame whole: `version`, `place`, `plan`, `claims`, `holds` and `found`, named by its text's digest (`proposal._left_texts`). Never read as a frame. |
| `hidden/` | The paths a snapshot holds though git hides them; not watched. |
| `retired/<hash>.json` | The person's ticks of a retired plan, each version of it, out of `approved.json`, under the name of its file in `.frame/retired/`. Never read by the check. |
| `live/<session id>.json` | The band's line, as the live file gives it. |
| `behind/<session id>.json`, `waiting/<session id>.json` | A turn's end whose check runs behind the prompt, due and then owned by its process; and the session's prompt that waits for it. Each taken out by its owner. |
| `give-way/<process id>.json` | The person's OK, answer or message, asked of the process whose commands run, by that one's id. Taken out as a turn's end begins and ends. |
| `behind/<session id>.lock` | Held by a check of the session behind the prompt until its turn is committed, or while a turn it never finished is settled, so the next waits. Never deleted. |
| `drawn/<session id>.json` | When the newest report the band has drawn was told, under `at`. |
| `stop/<session id>.json` | The person's off, asked of a check that runs behind the prompt before the switch is written. |
| `addresses.json` | Each done's address by the release before and this one, by a digest of the form, commit, place, words, rows and paths (`piece._translated`), the newest `machine.ADDRESSES_KEEP`; a hook's own write, its bytes in the watch. |
| `recoil-v1.json` | The history for Crossings: `version` 1, `project` the machine folder's name, and `rows`, the newest `history.ROWS` answers of reviews made now while `CLAUDE_RECOIL` is `memory` or `ask` (`history.keeping`), each its row's id, a source of its own, the review's digest under `records`, `part`, the prediction, the outcome, the yes or no under `baseline`, and `repeat` null (`history.row`). A hook's own write, its bytes in the watch, and one another hand wrote is never taken on; nothing of frame-loop reads it back. |
| `watch.json` | Each event's entry, the files' states, the calls out, what counts as the person's, the newest approval's number, the digests of the last `watch.ROWS` log rows, and of the bytes each write of the tool's own left, a hook's in a record it decides by or the person's hand in an answer of theirs, and of an older release's readings. |
| `watch.lock`, `commands.lock`, `turn.lock`, `mark.lock`, `reading.lock` | The watch's lock, held through a write; the commands', held while a turn's end runs commands and commits its turn; the turns', held while one tells whose each line is and commits its turn; the mark's, held while any snapshot is committed and the head written; and the reading's, held while it reviews. Never deleted. |
| `writer/` | Where a review's call runs, empty, so every hook stands aside there. |
| `~/.frame/loop/claude/sessions/<session id>.json` | The last `machine.SESSION_PROJECTS` projects a session worked in, latest last, and under `started` the one its last start was in. An event before a call goes where the session's last one went (`hooks._works_in`), and every other, a start after a cut too, takes the repository of the folder the band names with it, else of the host's `CLAUDE_PROJECT_DIR`, which no shell moves (`hooks._host_project`); where neither names one, a start takes its shell's folder and a later event `started`, only where the bytes in a project's watch are the file's own (`machine._session_held`). |
| `~/.frame/loop/claude/models.json` | By the short name of each Claude model, the whole id Claude Code last told it means (`models.ask`). It decides only how a name reads, never who is asked, so the watch does not hold it, and one in no form is read as none. |
| `drafts/<session id>.json`, `drafts/<session id>-amend.json`, in the host's data folder | The session's last ledger's fields, with the request and the digests of the newest prompts it was answered with, for `propose`, for a change with `since`, the messages the band keeps of that project, and its last amend; never deleted. |
| The host's store | `word:<folder>`, the person's word; `kept-digests:<folder>`, read once to take the word from the copies. |

- **The format.** `machine.FORMAT` numbers the form of the records in the machine folder, and `machine.root_of` gives each format its root. Format 1 keeps `~/.frame/loop/claude/`, as released, and a later format a root of its own, so no two formats share a folder.
- **Two shapes pinned.** `tests/test_format.py` reads `watch.json` and a session's file as one session's events write them, and fails where either shape changes while the number stays; a key only another event writes is outside it. In every other record a key added beside the others keeps the number, and one whose meaning changes raises `machine.FORMAT` too, by this rule alone.
- **A released shape** is never edited: a later format pins its own beside it.
- **Saved pairs.** The pairs of facts an earlier release put beside a part are held to the form that release gave them (`ledger._paired`), stay in the frame and under its tick byte for byte, and are read by nothing. A plan sent now with `observations` has them left out, never refused (`ledger.PAIRS`).
- **A raised number** starts on an empty root, with no approval or record kept, unless its release brings the old folders across.

---

### Source map

Which file holds what, and the names to look for.

| Path | Holds |
| --- | --- |
| `frameloop/__init__.py` | The package, with its docstring alone. |
| `frameloop/words.py` | Every sentence, as a template; `TOLD` sets them out in order. |
| `frameloop/cells.py` | Text measured in a terminal's cells, as the band's `cells.ts` measures it: the table of wide characters, the characters a person sees, and a cut between them. |
| `frameloop/compare.py` | What changed between two texts as `difflib`'s opcodes, and a large text's within a bound on its time. |
| `frameloop/host.py` | The system's forms: the home, held folders, no-follow reads, locks, processes and when each began, shells, whole replacement, Windows ACLs. |
| `frameloop/claims.py` | The frame file read and checked; ids, digests and ticks; the tree by place. |
| `frameloop/ledger.py` | The ledger: its prompt, its form, the plan built from it, and what a task reaches. |
| `frameloop/mends.py` | What a draft is mended of before its form is read, and the row a reason means. |
| `frameloop/amends.py` | The changes of an amend: which check each names, how that check stands, and the plan rebuilt around them. |
| `frameloop/proposal.py` | Proposals checked, kept and found; the writer of the frame file and its ticks. |
| `frameloop/approval.py` | Reads what the person ticked; never writes it. |
| `frameloop/work.py` | The root, the snapshot and its store, the chain, a change's paths, a line's owners, the programs run, and the event's batch reader with the answers it keeps. |
| `frameloop/hold.py` | Commands, path rules and contracts run, a piece's at its done, and what a failed contract opens. |
| `frameloop/piece.py` | A piece from the chain: its turns, footprint, address and owners, and which are judged, owed, taken over or open again. |
| `frameloop/recoil.py` | How a piece's row and a task stand, and what holds a task open. |
| `frameloop/finish.py` | The finished plans the frame still holds: when each is noted, how it stood then, when it counts no more, and the one prompt that takes it up for a line in Crossings. |
| `frameloop/settle.py` | What nobody but the person can settle: the steps, rows and additions a turn's end asks about, how each stands, and what they left open. |
| `frameloop/beside.py` | Two sessions at work at once: what each call changed itself, and which paths of a turn are whose. |
| `frameloop/unfinished.py` | A turn its session never finished: the work as it was left, whether the session is gone for sure, and that turn settled for its step. |
| `frameloop/screen.py` | The secret patterns, and the cut of a change. |
| `frameloop/intent.py` | A path's kind, test, doc or code, by its folder, name and ending. |
| `frameloop/steps.py` | The handles, what the session declares, what stands for each row of a step, what is owed, and each turn's end's reviews. |
| `frameloop/review.py` | The review: a step's change numbered, the one request, its call, and its record. |
| `frameloop/lens.py` | The lenses: how a review asks them, the form of their answers, and where each numbered line of a change stands. |
| `frameloop/once.py` | The record of each call of a lens's own reviewer that may go out once or whose money is limited: written before it is sent, settled after, and one more given by the person. |
| `frameloop/limits.py` | What a lens's own reviewer may use: a request's size, the most a call can cost, and what it cost. |
| `frameloop/recipes.py` | The arrangements of who reviews that the settings pane can fill in. |
| `frameloop/models.py` | Which version each Claude model of the person's sign-in is now, asked of Claude Code, kept, and read by every place that names a reviewer. |
| `frameloop/router.py` | The person's own model router: its token, whether it can be asked, and one review asked of a model they named, run by itself as a child. |
| `frameloop/wider.py` | What a step's own change does not show, looked for in the other finished steps of its plan, and in what is left of a step whose place it took; and what of a split step no review read. |
| `frameloop/whole.py` | Each task asked about in the words the person approved, once its plan ends: when it is due, beside which work, what counts as a yes, and how the task then stands. |
| `frameloop/added.py` | What a plan's work added beyond what the person approved of it: what counts as approved, what of it and of the work is sent, what the record keeps, and what of it still stands. |
| `frameloop/earlier.py` | An addition after it was found: what the agent says needs it, and where it stands once the work changed. |
| `frameloop/history.py` | The history for Crossings: a row for each answer of a review made now while the person's recoil keeps it, the newest `ROWS`, never read back. |
| `frameloop/machine.py` | The machine folder: the pinned home, the copies of the person's word, and every record. |
| `frameloop/now.py` | What runs now, its model calls and tokens, and the session's `spent`. |
| `frameloop/watch.py` | The watch, a hook's own writes, the band's look, and what counts as the person's. |
| `frameloop/hooks.py` | One function a hook event, from `main`: markers, the block and the recoil. |
| `frameloop/__main__.py` | The command line the band calls, with the person's own hand in it. |
| `hooks/band.tsx` | The band's shell: host events, effects, the pane and the line, the tools, and the look. |
| `hooks/band/picker.ts` | The picker as `(state, event) -> (state, effects)`. |
| `hooks/band/view.ts` | What the picker shows: `paneScreen`, `groupRows`, `groupCount`, `groupsOf`, `fit`, `pageTo`, `heightOf`, `plain`. |
| `hooks/band/cells.ts` | Text measured in a terminal's cells: `cells`, `chars`, `tailIn`, `padTo`, and the table `frameloop/cells.py` holds too. |
| `hooks/band/line.ts` | The line above the prompt, and the `/frame-loop` command. |
| `hooks/band/settings.ts` | The settings pane: who reviews each lens, how often and at what limits, the lists under its rows and their pages, the recipes, and the words Save gives the hand. |
| `hooks/band/waits.ts` | The person's on, off, filters or reviewer answer, or one more attempt they gave, that waits for a call to end, asked again until it is written; and work that several may ask for, done once at a time. |
| `hooks/band/frameloop.ts` | Each verb's arguments, and each answer and file read back. |
| `hooks/band/labels.ts` | Every fixed word of the band, and the `propose` tool's schema. |
| `types/index.d.ts` | The band's state, as the manifest names it. |
| `hooks/hooks.json`, `hooks/run.sh`, `hooks/hand.sh` | Every event to `run.sh`, which starts `frameloop.hooks.main` with the hook's mark; `hand.sh` starts `frameloop.__main__` without it. |
| `.claude-plugin/plugin.json`, `CITATION.cff` | The manifest and the citation, each with the version. |
| `contract/` | The shared frame cases every client answers alike, with their `VERSION`, `MANIFEST` and README. |
| `tests/bin/` | The stand-in `claude`, with `.cmd` and `.ps1` forms that keep Windows arguments data. |
| `tests/pinned_home.py`, `tests/scene.py`, `tests/run.py` | The pinned home; a project scene; the suite in its order. |
| `tests/node/`, `tests/band.test.tsx` | The band's plain tests, and its shell under the host's kit. |
| `tests/drawn.ts` | A row and the bar of tabs as the band drew them, read back as lines, for the kit's tests and the journeys. |
| `tests/journeys/`, `tests/journey.py`, `tests/test_journeys.py`, `tests/journeys.test.tsx` | The journeys: each storyboard, the walk through the real hooks and command line that holds what they show and makes the record, and the kit's replay of that record against the band. |
| `tests/live/` | The live run: `terminal.py`, a desk of its own in a real terminal with its keys and its screen; `api.py`, the stand-ins for the API and the router; `run.py`, which walks `walks/`, each case with its screen written first, over the plans in `plans/`; `crossings/`, a stand-in for the plugin Crossings as far as frame-loop meets it; and `texts.py`, which makes `texts.txt`, held to the walks by `tests/test_live_cases.py`. |
| `tests/review/case.json`, `tests/review/lenses.json` | The made-up cases that pin a review's request to the byte, with Scope alone and with every lens. |
| `tests/routed.py` | A stand-in for the person's model router, on a port of its own, for the tests of a review asked through it. |
| `tests/reviewed.py` | A plan of two steps and the reviewer's answers, for the tests of a turn's end. |
| `tests/splits.py` | A step too large to review, split in two, and a count by line of what each smaller step's review was given of it. |
| `tests/desk.py` | A project two sessions work in at once, for the tests of whose each change is, and of a turn one of them never finished. |
| `tests/midturn.py` | A turn the hooks of v0.3.6 left open, as `tests/records/mid-turn` keeps it, for the tests of an update and of an older miss. |
| `scripts/` | `told.py`, `coverage.sh`, `reviews.py` and `reach.py`, as Commands gives them. |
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
| Modules at first use | `hooks.py` imports `hold`, `ledger`, `piece`, `recoil`, `proposal`, `review`, `steps`, `settle`, `once`, `now`, `beside`, `finish`, `amends`, `unfinished`, `wider`, `whole`, `added` and `earlier` at their first use (`hooks._Later`), and `claims.Tree` and `work.Whole` are plain classes, so a tool call's hooks load only what the watch needs. A test patches the module itself. |
| A refusal is an answer | Exit code 1, with its sentence under `said`. The band shows that sentence, and stderr only where no answer came. |
| The band's words | `scripts/told.py` gathers each text of `labels.ts` written in single quotes, and the words test fails on a text written any other way. |
| The pin comes first | Each test module imports `pinned_home` before anything else, and a test of the suite holds that. Its guard raises `Reached`, which no `except Exception` swallows. |
| The hook's mark | It is no setting: only `__main__.py` reads `IN_HOOK`, and a test holds that nothing is read from the environment but the names [Standing rules](#standing-rules) give. |
| Writing in the machine folder | Every write a hook makes to a file the watch keeps goes through `watch.kept`; a plain `machine.log` or file write would be told as another hand's at the next event. |
| The snapshot's git | Ask git about a snapshot with `GIT_OBJECT_DIRECTORY` set to `objects/`, and compare the person's index only with `--no-optional-locks`. Never name to `git add`, as left out, a path a rule hides: git leaves it out by itself, and refuses the whole call where it is told to. |
| An event's kept answers | A test that drives several events in one process gets fresh answers only past `work.root`, and one that patches `work.git` passes by the kept answers and the batch reader alike. |
| A clean filter | A filter that hangs holds git until `work.GIT_SECONDS`, which fails the snapshot; a trusted one runs as the person. |
| A child of a command | A child that closes its output or leaves its group may outlive the command, as the stop by group cannot reach it. |
| The measured request | The reviewer's answers were measured on one form of the request, down to the bytes. A change to `words.REVIEW_INSTRUCTION`, `review.request` or `review.change` fails `tests/test_review_request.py`, and is a new measurement, not a mend of the case. |
| The stand-in reviewer | `tests/bin/claude` answers as the scene tells it (`tests/reviewed.py`), whatever the change says. So a test shows what is sent and what an answer does, and only a real call shows that the reviewer reads a change as data. |
| An older pass | A step digest must be made as the release before made it, `ledger.made_step` and `words.NOT_SO` byte for byte, or every row that passed there is asked again. `tests/records/` holds folders that release left. |
| The groups' keys | The host gives a pane no left or right key, so the groups take the digits, as the numbered tabs of a terminal's tools, each a Button of the bar, which the host draws as `1: Decide`, its own colon. A row's number is a name and never a key, which a plain test holds. |
| The keyboard and the pane | The host grants `focus` only while the prompt has the keys over an empty composer, so a pane opened from a press, from ctrl+x tab or over text in the prompt opens without them (`seat` `unheld`). A typed `/frame-loop` opens it with them, and a key that is no hotkey hands them to the prompt with no event (`Pane.isFocused`). |
| A list and letters | A host's `Select` opens as the ring lands on it, and takes the arrows and every letter, past any hotkey and any `ui.key` hook. So the settings pane draws none, and each of its lists is its own Buttons. |
| A type's name | A name in `declare module 'claude-code'` is the host's own first, so a type of ours called `Settings` read as the host's there. Name it otherwise. |
| The ring | A `$.ui.focus` asked inside a `ui.focus` hook does not land, so `ringTo` asks again after `$.clock.sleep(60)`. The host keeps its place by position, so every `focus` effect waits for a drawing made after its event, and `h` or `d` takes the same road. |
| A tall pane | The arrows move the host's ring only while the drawing fits the pane's body, else they raise `ui.scroll`. So `view.fit` never draws more than `bodyRows`, counting the wrapped header and keys line (`footPieces`), with the field typed in shown where a row is taller than the window, and the `ui.scroll` hook turns arrows, a wheel and page keys into moves. |
| Esc in the line | An `Input` hands the keys back at esc, and `closeOnEscape` makes that the person's close. The `ui.close` hook answers `{ value: undefined }` to keep the pane, and `regain` opens it again with `focus`. |
| The keys gone with a line open | The band's clock finds the pane placed but not holding the keys, and dispatches `blurred`, which closes the line with nothing sent and asks no keys back. |
| The pane's rows | An open asked inside a move of the host's waits on that move, so the band's clock opens the pane again where it wants more rows (`paneNow` with `grow`). |
| Drawing is pure | A `ui.render` hook may read state, never write it, and every `read` of one dispatch reads one moment, so an effect carries what it needs. |
| The prompt's hint | The prompt box takes no plugin's hint safely, so the hint is the pane's last line, which says what enter sends once `prompt.edit` finds text there (the `drafted` atom). |
| A text's width | `.length` counts UTF-16 units and `len` code points, never the cells a terminal draws. Measure with `cells` and cut with `tailIn` or `head_in`, or a Chinese row runs past the pane and an emoji is split. |
| Blank lines and padding | A blank line is drawn as a space, as an empty Text takes no row, and each stop is padded to the picker's width, so the background of the row under the cursor crosses the pane. |
| A row and the ring | The host turns round the colours of a Button that holds text alone while its ring is on it, each piece by itself, so a row of several tones shows as patches. One that holds a box it leaves as drawn, with a bar in a column of its own at the left, so every row is such a box (`rowOf`). |
| A theme's names | `KEY`, `TAB` and `ROW` are names of the host's own theme that its documented list does not hold. One the host does not know draws no colour and breaks nothing, so a release of the host's that drops one takes a colour away and no more. |
| The name `on` | The host reads the module by itself and refuses one that gives `on` another meaning, as a `const on` inside a function. `tsc` says nothing of it; `claude plugin validate` and a live reload do. |
| The band's own calls of a tool | The host runs our hooks around a call the band makes to a server too, before it and after. So each writes the live file anew, and `keepsOf` reads what it needs there before it asks the door. The kit runs no such hooks: its stand-in for `mcp.call` in `tests/band.test.tsx` takes `keeps` out by hand. |
| The band's clock | The `beat` atom moves only while a run goes on, so nothing is drawn again at rest. |
| The host's kit | It raises no `ui.key`, so what a key comes to with no Button drawn for it is held by the plain tests and a live run. It raises no `ui.close` of the person's and lands no `$.ui.focus`, so its tests stand a pane gone from `ui.panes` for a close, hold `autoFocus` drawn, and take `{ plugin: '*' }` for the host's move. |

---

### Docs

The README is the short way in, and `docs/` holds the detail for people. A page tells the reader what a thing is, when to care, and what happens; code names, internal procedures and what a test guarantees stay in this file. What a run showed is kept beside the release, and no page holds it.

| Page | Shape |
| --- | --- |
| `README.md` | `# frame-loop` with the icon, badges, a line of what it is, the recording with its description and caption, a lead, five bold-label bullets of one sentence each; then `###` sections under `---` rules in a fixed order, and a footer that maps every page of `docs/`, this file, `CONTRIBUTING.md`, `SECURITY.md` and the licence. It holds 1,300 words at most, and what it leaves out stands on another page |
| `docs/words.md` | Each of the tool's own words in a line or two, with a link to where a page tells it in full |
| `docs/setup.md` | What the tool needs, how each part is set up and how it is removed, who reviews and what a check costs, the one variable, and the person's own hand from a terminal |
| `docs/proposing.md` | The sieve and the ledger, the two roads, the picker and its keys, a mismatch, a piece too large, finished plans, and older frames |
| `docs/working.md` | Which piece the work is for, work declared for none, and a piece's own lines |
| `docs/checking.md` | The loop chart, a turn's end in order, who does what, what runs, what the review reads and answers, the lenses, and what the person is told |
| `docs/trust.md` | The person's word, their project, every file the tool keeps, what leaves the machine with a review, and the tool's own conduct |
| `docs/limits.md` | Where it runs and what it cannot hold, and nothing else. A fault is no limit, nor is what a test or a real run can settle |
| `docs/told.md` | Made by `scripts/told.py` from `words.py` and `labels.ts`, never by hand |
| `AGENTS.md` | Rules, commands, the invariants and contracts, where the code is, and what is easy to get wrong |
| Release notes | A few sentences of what the release is and what moving to it asks, then its commits since the last tag, a line each by hash and subject. No limits, install or citing: the pages hold those |

The layout rules, which `tests/test_pages.py` holds, all but the plain words, on every page above but `docs/told.md`:

- **Limits.** A paragraph or a lead holds three sentences at most and a bullet two, and a sentence thirty words on a page for people and forty here. A code span and a «quoted sentence of the tool» count as one word.
- **Plain words.** A sentence holds one thought, in short plain words, about 25 of them. No marketing words.
- **Shape.** A page starts with `# Title` and a lead, and every `###` section stands under a `---` rule and opens with a lead, never a heading, table, list or code block. Parts are `####`, and on a page for people each opens with a sentence too.
- **The README.** Its sections come in a fixed order, it holds no Mermaid chart, and its footer names exactly the pages of `docs/`, this file, `CONTRIBUTING.md`, `SECURITY.md` and the licence. Its two recordings, drawn at one size, are of the real tool with no word in them changed, and `tests/test_pictures.py` keeps the words they show, so one renamed means the recording is made again.
- **Links.** Every relative link of a page and of this file leads to a file and a heading that exist. No page for people links twice to one place.
- **The loop chart** in `docs/checking.md` keeps the house style: `layout: elk`, `look: neo`, the wrapping width and padding, `themeCSS`, a title and a detail in every node, a dashed optional path, translucent fills by role, and a caption.
- **Who reviews.** Trust says the review goes to Anthropic under the person's own sign-in until they name a model of their router's, and that keeping or training follows their plan there, which the tool neither sets nor checks. It says what the router is asked of training and that the tool cannot check it, and no page promises more, nor names a setting that is gone.
- **No one person.** No page, nor this file, tells a thing about one person. The person is "the person" or "they", never a pronoun of one sex.
- **Long lists.** A run of more than ten bullets, on a page or in this file, is split under `####` parts.
- **Home paths.** No page names a folder of the home but the tool's own `~/.frame/...`.

How a page is written:

- **Tables** are only for lookup, a cell a sentence or two. Run-in lists hold other facts, and an ordered list holds an order.
- **Code blocks.** Explain before a code block, and put no comments inside it.
- **Alerts and links.** One alert is the most in a section. A link appears once per page, links to different anchors counting as different, and the README's footer repeats the body's links.
- **Held to the code.** Each number, key, command, file and recipe a page or this file names is held to the code by `tests/test_page_facts.py`. A number with a unit that no line there makes from the code fails, so none is written from memory.
- **Move text, never drop it.** Where a page and the code disagree, the code wins and the page is mended.
- **Checking a change.** Count a docs change first, in paragraphs, sentences, cells and links, then check it against the page before, fact by fact. Before a release, a reader with no context answers questions from the pages alone, and the answers are checked against the code.
- **Tests for a docs change.** A docs-only change runs the tests that read a page, `tests/test_pages.py` and `tests/test_page_facts.py` among them; `tests/test_words.py` is run for `docs/told.md`. A code change still runs the full suite.
- **This file.** An entry names what it protects: a page's heading, a contract, or the failure it prevents, with the code that keeps it. One that names none goes under [Not yet justified](#not-yet-justified) until it does or is dropped.

---

### Tests and the pipeline

The tests use stand-ins and temporary homes alone, with no network and no model. The pipeline, `.github/workflows/ci.yml`, runs on each push to a branch but `main`, each pull request and by hand, its actions pinned to their releases' commits. Since `main` moves only by fast-forward to a commit it passed, neither `main` nor a tag runs it again.

- **Tests stay home.** Each test module imports `pinned_home` first, which pins a home in `tests/.work`, puts `tests/bin` first on PATH, and stops any other child of those names. No test touches the real `~/.frame`, the host's or the system's configuration, or writes in the home outside this repository, the temporary folder and Python's bytecode cache.
- **Links on Windows.** A link test skips where Windows denies the test account a link.
- **The band's tests touch no file.** The host's kit fakes every file, process and the store, and the plain tests read only files of this repository, as `tests/records/`.
- **What no journey shows is owed.** `tests/journeys/unshown.txt` names each sentence of `docs/told.md` no journey shows yet (`journey.shown`), with the journey to show it or the test that draws it, and `python3 tests/journey.py --unshown` makes it again. The journeys' test holds the list to the count, so a sentence newly shown or made is taken out or entered.
- **A journey's record is made.** `tests/journeys/records.ts` holds what the real command line answered at each frame, each folder named as the kit names it. `tests/test_journeys.py` fails until it is made again, and the kit fails wherever the band asks otherwise.
- **The suite.** On Ubuntu with Python 3.9 to 3.15, and on macOS with 3.9 and 3.15: Ruff's lint and format check, then `tests/run.py`. On Ubuntu with 3.13 it runs in reverse too.
- **Coverage.** On Ubuntu with Python 3.13, `scripts/coverage.sh`, held to its floor of 100.
- **The band.** On Ubuntu and macOS, with the Claude Code version the docs are tested with: the plain tests, `claude plugin validate . --strict --profile directory`, and `claude plugin test .`.

---

### Releases

A release is the commit `version: X.Y.Z` and an annotated tag `vX.Y.Z` on it, and each GitHub release is archived under a DOI, so it cannot be redone quietly. A commit before it holds one change, its subject saying that change, as the notes list the subjects. The history is kept as it was made, and commits are not joined before a push.

1. **In vivo first.** Every change that ships runs once for real before the tag, with real answers, a real install or a real session, not only against the stand-ins. A moment too short to reach by hand is made long from outside, the code untouched, and run on the new code and on the code before it.
2. **A real review.** A release that changes what is sent for review, or what an answer does, has real reviews behind it, their count and price said before they are asked.
3. **The pages.** Each page's claims are checked against the code and mended, and a reader with no context answers questions from the pages alone (Docs, above). Every known fault is mended and every change has run in a real session before the version commit, and neither is written as a limit.
4. **The version.** The commit `version: X.Y.Z` changes `.claude-plugin/plugin.json`, `CITATION.cff` and the README's status badge, which a test holds to one another.
5. **The tag.** Its message is the title `frame-loop vX.Y.Z`, a blank line, one line of what the release is, and then `Fixed:` and `Added:`, each item a line of its own.
6. **Pushed first.** The branch and the tag are pushed, and the GitHub release, named `frame-loop vX.Y.Z`, is made only when the pipeline's run on the branch, at the tag's own commit, has ended green, as no tag runs it.
7. **Its notes.** A few sentences of what the release is and what moving to it asks, with what a session is told now that it was not before (`git diff vX.Y.Z.. -- docs/told.md`), then its commits since the last tag (`git log --format='- %h %s' vX.Y.Z..`). They name no limits, as `docs/limits.md` holds them, and go into the release, never as a file in `docs/`.
8. **What is archived stays.** A release once archived is never moved; a mistake is mended by the next one.

---

### Not yet justified

Entries whose ground is not yet found, each kept until a page, a contract or a failure it prevents is named, or it is dropped.

- **The watch grows.** The proposals and reviews the watch keeps grow with use, with no bound and no failure named.
