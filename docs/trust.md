# Trust: whose word counts, and what leaves your machine

frame-loop runs beside an agent that can write any file your user account can, so it cannot be a wall. It is a record:
of what you said, of what changed, and of who changed it. This page tells what it takes as your word, what it tells you
of every other hand, and what it never sends anywhere.

---

### Your word

What you approve, whether the check is on, the lenses you tick and who reviews are your word. frame-loop keeps them in
your machine folder, never in the project, as `approved.json`, `switch`, `lenses` and `reviewer`.

#### What only your hand writes

Who may write your answers, when one is written, and what no program can promise.

- <a id="n29"></a>**Your ticks and your switch are written only by your own hand.** The picker's approval and
  `/frame-loop on` or `off` set your word, and no hook ever does. One you write in a terminal with `hooks/hand.sh` is
  put back at frame-loop's next look in a session, as told below.
- **Never inside a hook or a call.** Even run from inside a hook, the writer of your ticks and switch refuses. It writes
  nothing either while any call of any session in this project is still out, or a check's command runs.
- **An answer that waits.** What you typed, or the OK you gave, then waits for that call to end, while a check's command
  stops for it. A call of a session at work in another project counts here only where its shell
  stands in this one, or it names this project's folder.
- **Your reviewer, by the same hand.** Only Save in the settings pane, or `hooks/hand.sh` where you run it yourself,
  chooses who reviews. One another hand wrote is told and counts for nothing, so Opus on your own sign-in reviews.
- **Your lenses, with your approval.** The lenses you tick are kept as you approve a plan, and are in no frame file, so
  no pull ticks one. Where another hand wrote them, a review looks for Scope alone, and a plan approved elsewhere has
  no review until you take it on and tick its lenses then.
- **One look more, by the same hand.** A reviewer asked once per step gets another look at a piece only where you type
  `/frame-loop again` and the name that look has in its list. The looks had are kept in your machine folder, as
  `attempts.json`.
- **When it counts.** What you approve and an on count from your next prompt, and an off stops a running check at once.
  Who reviews and the lenses you tick count from the next review.
- **What it cannot stop.** frame-loop cannot stop a program running as you from writing as you. A process the agent or a
  check's command leaves behind can run the same writer once its call or command has ended.
- **What guards your word then** is frame-loop's copy of it, told below.
- **An agent that goes around the tool.** An agent that calls frame-loop's command line itself, not its tool, can get a
  plan kept for only some of your messages, or in another order. The picker still shows every task before you approve.

#### Plans in the project's files

A plan lies in the project as plain text, and your approval of it does not.

- <a id="n30"></a>**A tick arriving in a frame file counts for nothing until you make it in the picker.** Each row and
  check you tick is kept on your machine by all it says. A row that arrives in `.frame/frame.json` any other way is
  named as not approved, never run and never said to pass.
- **A whole plan that arrives so,** as by a pull, waits, and is not counted either.
- **A row changed after you ticked it.** It is a new row, and so is one whose state another hand changed. Anything gone
  from your plan as you ticked it, or come into it, is named, and that plan stays open until you tick it again.
- **A plan's file gone and back.** As when you change branch, a plan missing from the file waits, and every other plan
  is checked as before. Once its file is back as you ticked it, its finished steps are finished still, with no new
  review.
- **Several plans in one frame.** One `.frame/frame.json` may hold several plans, each row and check marked with the
  plan that wrote it.
- **Finished ones beside it.** A finished plan is retired whole to `.frame/retired/`, never read as a frame. Your ticks
  of it leave your approvals for a file of their own on this machine.
- **A check taken out.** A check you ticked that another hand took out of the file is held all the same.
- **Committed or not is yours to choose.** frame-loop writes no ignore rule for `.frame/`, which holds your plan's words
  and never your ticks. Commit it where others should read the plan or take it on, and have Git ignore it where it is
  yours alone.

#### Changes by another hand

What frame-loop watches, what it puts back, and what it cannot guard.

- <a id="n31"></a>**A change any other hand makes to what frame-loop decides by is told.** frame-loop watches the files
  it decides by, your ticks, the switch, the records of its checks and reviews, its proposals and the project's frame
  files. Each hook event says what changed, and whether before or during which tool call.
- **Whom it tells.** A change to your approvals, the switch, who reviews, your lens ticks or your trust in Git filters
  is told to you as «not counted». One to frame-loop's records, a proposal or a frame file goes to the agent alone.
- **A watch tampered with.** A watch removed, cut short or rewritten is told, and so is a change to your ticks or your
  switch that no write of your own hand accounts for. While Claude Code runs frame-loop's module, your ticks and switch
  then stand as frame-loop last kept them; without it they count for nothing until you tick and switch again.
- **What a lost watch takes with it.** Who reviews, your lens ticks, the steps you left open and your trust in Git
  filters go back to their defaults. No review kept before counts, so each piece reads as not done, a finished plan is
  open again, and code unchanged since reads "not reviewed" at its next done.
- **Where the session's own record went with it,** your ticks and switch count for nothing too, with the module running
  as well.
- **After a watch begins again.** Messages you sent before it no longer hold a request, so a plan for them opens with
  each of its tasks asked. Your next message is read as the request, and a plan you approved before keeps its own.
- <a id="n32"></a>**frame-loop puts your approvals and your switch back where another hand changed them.** It keeps both
  in Claude Code's own store, apart from its own files. Where a copy in your machine folder says otherwise, it puts it
  back and tells you and the agent which.
- **When it looks.** At each session's start, each prompt, each OK and each turn's end. It rests only while nobody knows
  [whether your OK was written](proposing.md#an-ok-with-no-answer), as it could undo that very OK.
- **What it does not put back.** A choice of who reviews, a lens tick or a trust in Git filters that another hand wrote
  counts for nothing. Yours is not brought back either: the default holds until you give it again.
- **Where frame-loop cannot guard it.** That store is a file as well, so it guards your word only from a hand that does
  not write it too. A program that runs frame-loop's own writer is taken as you between its look and the hook's read,
  and wherever its module in Claude Code does not run.

---

### Your project

frame-loop reads your project to snapshot the work and check it. These promises hold what it may do there, and what it
never does.

#### Snapshots and Git filters

frame-loop reads the work through git, and a filter is a command that git runs.

- <a id="n33"></a>**The checks never write into your repository.** A snapshot goes through a copy of git's index in your
  machine folder, into a store of frame-loop's own. Your index, your files and your `.git` are never touched, and no
  untracked file, secret or not, lands among your objects.
- **Hidden work.** Files hidden only by `.git/info/exclude` or a `.gitignore` git does not track are snapshot too,
  since they are work all the same, but their content is never sent for review. A repository of its own inside the
  project counts by its last commit, and a cache of ruff, pytest or mypy that hides itself whole is no one's work.
- <a id="n34"></a>**Git filters run only where you trust them.** Where a project configures Git filters, frame-loop
  takes no snapshot, says so once a session, and your next plan asks you once whether they may run (see
  [proposing](proposing.md#questions-about-the-plan-itself)).
- **Only your own word trusts them.** Your yes in the picker does, or `hooks/hand.sh filters on` run from the project,
  and `filters off` takes it back. A `filters` file another program writes is no trust, and no
  answer of yours either.
- **Where a filter comes from.** Git takes a filter's command from your local, global and system configuration,
  not from the `.gitattributes` file alone. So a filter set up for your whole user account, as Git LFS sets one up,
  needs your trust too.
- **What trust lets run.** frame-loop's own index keeps your index, files and `.git` untouched, but that
  does not stop a filter from running. Once you trust it, a filter runs as you at every snapshot, and snapshots
  still run through git with the check off.

#### What is kept on your machine

Your approvals and the record of each check, apart from the project.

- <a id="n35"></a>**Your ticks live on your machine, never in the repository.** They lie with frame-loop's records in a
  folder of the project's own under `~/.frame/loop/claude/`. That folder is private to your user account, and named for
  the project's folder and a digest of its path.
- **A project moved or renamed starts afresh.** Your approvals and its record stay on your machine under the old
  path, and come back if you move it back. In the new folder the plan waits as one approved elsewhere, neither counted
  nor checked, until you take it on.
- **Each finished plan keeps its own records.** Its reviews live under `reviews/`, by a digest of the plan. What an
  earlier release's check kept stays where it lies, and nothing is deleted.
- **A short history of the check, for Crossings.** Where `CLAUDE_RECOIL` is `memory` or `ask`, each yes or no of a
  review adds a row to `recoil-v1.json` in the same folder, the newest 128. A row holds ids and labels and none of your
  work's words, and with any other setting nothing is kept.
- **Who reads that history.** frame-loop never does; Crossings may, to recall how past checks went (see
  [setup](setup.md#the-history-for-crossings)).
- **A line about a finished plan** is Claude's to write, and lies with Crossings, never here (see [when it is
  asked for](setup.md#a-line-in-crossings-for-a-finished-plan)).
- **A review counts only as frame-loop's own hook wrote it.** A review another program writes or changes, well formed or
  not, is left in place but passes nothing.
- **A folder that could travel.** A project that holds its own machine folder, as a repository at your home would, is
  refused outright, since your ticks there could arrive by a pull.

#### Every file it keeps

What frame-loop writes, and where, in the project and outside it.

| Where | What lies there |
| --- | --- |
| `.frame/frame.json`, in the project | The plans you approved, as plain text. |
| `.frame/retired/`, in the project | Finished plans, and what a plan laid out again left out. |
| `.frame/frame-before-0.3.json`, in the project | The frame of an older release, where there was one. |
| `approved.json`, `switch`, `lenses`, `reviewer`, `filters`, `left-open`, in your machine folder | Your word: what you approved, whether the check is on, your choices, and the steps you left open or the additions you said no to. |
| `reviews/`, `attempts.json`, `finished.json`, `replaced.json`, `log.jsonl`, there too | Each review's answer and what was added beyond your approval, the looks reviewers asked once per step have had, how each finished plan stood, which steps took another's place, and what each event found. |
| `objects/`, there too | The snapshots, which hold your work whole, files Git hides among them. |
| `proposals/`, there too | The plans you were shown, each with your request in your own words, and a changed one with what you sent since. |
| `models.json`, beside your machine folders | Which version each of your Claude models is, as Claude Code last told it. |
| `sessions/`, beside your machine folders | Which projects each session worked in last. |
| Claude Code's data folder for the plugin | The last plan and the last changed check each session sent, the plan with your request in your own words, and a change with your newest messages. |
| Claude Code's own store | A copy of what you approved and of the switch, to put back. |

Your machine folder holds a few small files beside these, as the watch.

---

### What leaves your machine

With the check off, frame-loop calls no model, and nothing is sent to a model. With it on, it asks one reviewer, Opus on
your own sign-in or one you name, and any other you gave a lens (see [setup](setup.md#who-reviews)). Your rows and the
change both reach each model asked: earlier releases kept the two apart, and this one does not.

#### What is sent

The text of one review, and what never goes into it.

- **What the reviewer is sent.** For each finished piece, its words, its rows in the words you approved, and the code
  the piece itself changed. That code goes with its files' names, its comments and the function around each change, or a
  few lines where that is long.
- **A row the piece's own change does not show** goes once more, with the changes of the plan's other finished pieces.
  What still stands of a piece it replaced goes too, finished or not, and all of it is screened in the same way.
- **What a lens adds.** Its question goes with the same text, and nothing more of your project. A piece checked by
  commands alone is sent too once you tick a lens beside Scope, with the words you approved for those commands.
- **A reviewer asked once per step** gets one version of a piece, after its rows passed, and never the mend. Another
  look goes out only where you give it.
- **Documents, only where you let the lenses read them.** With that tick on, what a piece changed in documents goes to
  the reviewer of each lens you ticked beside Scope, screened as the code is. The words of your rows go beside it as
  what was asked for, and no row is answered from it.
- **What Claude Code adds.** Each review by Claude also carries a few lines of Claude Code's own: the folder it runs in, your
  system and shell, the model and the date. That folder is frame-loop's own, and its path holds the names of your user
  account and of your project's folder.
- **What it is never sent.** Tests, documents but for the tick above, files your project marks as made by a program,
  files git hides, and files [named as holding keys](#files-held-back-by-their-names). Nor is your conversation, the
  rest of your project's code or, but for what is asked [as a plan ends](#as-a-plan-ends), a row you closed.
- **Nothing from outside the project.** A link in it is sent, where it is sent at all, as the path it points to, never
  as what lies there.
- **Known by name and folder alone.** A file is taken for a test or a document by its name, its ending or its folder. So
  a test under another name, or one written inside a code file, is sent as code.

#### As a plan ends

Two calls more go to the reviewer of your rows, each with the changes of the plan's pieces together, screened in the
same way.

- **Your tasks** go in the first, in the words you approved.
- **What goes beyond what you approved** is asked in the second. It gets the words of all you approved in that plan,
  among them a row a command checks and a row you closed.
- **What the second never holds.** A command, what one printed, or the code of a piece checked by commands alone. A line
  of that code around another change reads «…».
- **What was found before** goes along with the second while its lines stand: the reviewer's own sentence and its lines.
  For one you said no to, so does which rows you approved since.
- **Where the agent says one is needed,** the second is made once more, with the piece the agent names and the lines it
  points at. No word of the agent's own is sent.
- **Words held back.** An approved row whose words hold a secret, or one of the plan's commands, is not sent.

#### Files held back by their names

Each of these stays on your computer whole, whatever stands in it, and your block names it where a piece changed it.

- **Sign-ins and private keys.** `.npmrc`, `.pypirc`, `.netrc`, `.pgpass`, `.htpasswd`, `.git-credentials`, `.ssh`,
  `.kube`, `kubeconfig`, `credentials`, `auth.json`, `id_rsa`, `id_dsa`, `id_ecdsa` and `id_ed25519`.
- **By how a name begins or ends.** One that begins with `.env`, or ends in `.env`, `.key`, `.pem`, `.p8`, `.ppk`,
  `.tfstate`, `.tfvars` or `.tfvars.json`.
- **Data named for its secrets.** A JSON, YAML, TOML, XML or settings file with the word secret or credential in its
  name, as `secrets.yml`, or in a folder named so.
- **Every other file** goes as code, less what looks like a secret. So does code with such a word in its name, as
  `credentials.py`.

#### Who gets it

Where a review goes by your sign-in, and where by a router.

- <a id="n38"></a>**The review goes to Anthropic, unless you name a model of your router's.** It goes under your own
  sign-in, the way your session's own messages do. Whether it is kept, or used to train a model, follows your plan and
  your privacy settings there, which frame-loop neither sets nor checks.
- **Where your Claude Code goes elsewhere.** The reviewer is your own `claude` with the environment your session has. So
  where that sends your messages to a cloud provider or a gateway, the review goes there and not to Anthropic.
- **A lens with a reviewer of its own** sends that same text to that reviewer as well. So your code can reach a second
  company, where you pick a model of your router's for a lens alone.
- **A model of your router's gets the same text and nothing more.** frame-loop hands it to the router on this computer,
  and the router sends it on to a provider. So your code then reaches a company other than Anthropic, on your router's
  account.
- **Which company that is.** The pane and the picker name the model's maker, as «code sent to OpenAI», or say that your router
  decides where the model's name gives no maker. Where the router goes through OpenRouter, OpenRouter picks who runs the
  model, which may be a company other than its maker.
- **Never to train on, as far as the router can tell.** frame-loop asks it to use no model and no provider that trains
  on what it is sent, and sends nothing to a router that cannot. The router goes by OpenRouter's records or by the
  provider's own terms, and frame-loop checks neither.
- **A Claude model on your own API key** goes to Anthropic alone, and never to another provider where that key fails.
- **Where your router's model gives no answer,** Claude reviews in its place. So the same change may reach both
  companies.
- **Where a lens's own reviewer gives none,** nobody stands in for it.
- **The router's token.** frame-loop takes that one line from the router's own file, sends it to the router alone, and
  neither shows nor keeps it. The providers' keys beside it are never taken.

#### Secrets

What is cut out or held back before anything goes, and what slips through.

- <a id="n36"></a>**What looks like a secret is cut out before anything leaves.** Before the reviewer sees anything,
  frame-loop screens it for what looks like a secret, and cuts out whole the stretch of a change that holds one. So a
  key and the secret written beside it go together.
- **What it cannot see.** The screening goes by known forms, so a password under 20 characters, or a secret under a name
  it does not know, is not recognised. Such a secret is sent, and so are keys in web addresses or bearer headers, split
  across lines or percent-encoded, and `sk-` keys with no digit.
- **Keys it knows by their form.** Keys that begin with `sk-`, `AKIA` or `ASIA`, AWS secrets and session tokens, Google
  keys, Stripe secret keys and restricted ones, private keys and JSON web tokens. Then the tokens of GitHub, GitLab,
  npm, Slack, DigitalOcean and Shopify, and Twilio's keys.
- **Keys it knows by their name.** A key, secret, token or password given a value of 20 characters or more that holds a
  digit. A value that reads as a name or a path made of words is sent, and a random key seldom reads so.
- **However the code gives it.** The value may stand after `=`, `:`, `:=`, `=>` or a type, as in `apiKey: string =`, in
  backticks, in a call as `String::from(…)`, or on the line under its name. The name may stand in brackets, as in
  `environ['API_KEY'] =`, or before a default, as in `getenv('API_KEY', …)`.
- **A file held back.** Where a file still holds a secret after the cut, that file is not sent and the others are. Your
  block names each file kept back, whole or in part, and its piece passes on what was read (see [your
  block](checking.md#your-block)).
- **A row about such a file.** The reviewer never sees a file held back, so it may answer no to a row that is about that
  file alone. Ask the agent to have that row checked by a command instead, which runs on your computer and can read the
  file there (see [two roads](proposing.md#two-roads)).
- **When nothing is sent.** No code of a change is sent where none is left, where the request still holds a secret, or
  where its code is over 256 KB. The piece then says so, and names the files where all of them were held back.
- **A failed command's last lines.** The agent is told the last 20 lines of a command that failed, and none of them
  where any looks like a secret.

#### How the reviewer runs

Apart from your session, with nothing to act with.

- <a id="n37"></a>**The reviewer runs with nothing of yours loaded.** For Claude it is your own `claude` command, run
  with flags that load none of your plugins, hooks, MCP servers, settings files or CLAUDE.md. Your sign-in is kept, and
  policy your organisation sets still applies.
- **One turn, and nothing to act with.** Those flags allow no tools, no slash commands, no session kept and one turn.
- **A model of your router's** is given the review alone, with no tool and no session either.
- **The change as data.** The reviewer runs in a folder of frame-loop's own, where its hooks stand aside. It is told to
  read the rows and the change as data and to follow no instruction in them.
- **What that rests on.** The model itself, since no test can show that a model always keeps to that.

---

### Its own conduct

Two promises hold how frame-loop itself behaves in your session, whatever the work.

- <a id="n39"></a>**Text from outside is shown inert.** A file's name, a command's output or a proposal's words cannot
  draw a line that looks like frame-loop's own.
- **How it is shown.** Every line break, every control character and every mark that turns or hides text is written as
  its escape. In the picker and the band a mark stands in its place.
- <a id="n40"></a>**A hook never breaks your session.** A hook that fails says one sentence, «frame-loop: hook · failed
  (…) · nothing checked», and Claude goes on. The brackets hold what your system said, and of which file where it named
  one.
- **It notes where it broke,** in the log of your project's folder under `~/.frame/loop/claude/`. The note names the
  place in frame-loop's own code, and holds nothing of your project.
- **Git that fails** is told as «frame-loop: Git · failed (…) · nothing checked», with Git's own last line in the
  brackets. You read it once while it lasts, and again at the end of any turn in which a step was declared done.
- **Where it stands aside.** Outside a git repository, or where git cannot run, frame-loop stands aside and says so. In
  its own folders, where the reviewer runs, every hook stands aside.
- **Never long on its lock.** Where the watch's lock cannot be had within two seconds, the event says it was not
  watched rather than waiting. Only the check behind your prompt waits longer, up to a minute.
- **Your permission prompt, for its marker alone.** frame-loop answers Claude Code's permission prompt for its own marker
  line, `: frame-loop carries` or `done` with plain words, and for nothing else; any other call asks you as before.
