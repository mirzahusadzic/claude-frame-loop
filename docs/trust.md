# Trust: whose word counts, and what leaves your machine

frame-loop runs beside an agent that can write any file your user account can, so it cannot be a wall. It is a record:
of what you said, of what changed, and of who changed it. This page tells what it takes as your word, what it tells you
of every other hand, and what it never sends anywhere.

---

### Your word

What you approve and whether the check is on are your word. frame-loop keeps both in your machine folder, never in the
project: your ticks in `approved.json` and the check's switch in `switch`.

- <a id="n29"></a>**Your ticks and your switch are written only by your own hand.** The picker's approval and
  `/frame-loop on` or `off` set your word, as does `hooks/hand.sh` where you run it yourself, and no hook ever does.
- **Never inside a hook or a call.** Even run from inside a hook, the writer of your ticks and switch refuses. It
  refuses too while any call of any session in this project is still out, or a check's command runs, and says which.
- **When a write counts.** A write made between calls counts from your next prompt, or at once where no turn is under
  way.
- **What it cannot stop.** frame-loop cannot stop a program running as you from writing as you: a process the agent or
  a check's command leaves behind can run the same writer once its call or command has ended. What guards your word
  then is frame-loop's copy of it, below.
- **An agent that goes around the tool.** An agent that calls frame-loop's command line itself, in place of the tool
  it is given, can get a plan kept for some of your messages, or for them in another order. The picker still shows
  every task before you approve.
- <a id="n30"></a>**A tick arriving in a frame file counts for nothing until you make it in the picker.** Each row and
  check you tick is kept on your machine by all it says. A row that arrives in `.frame/frame.json` any other way is "the
  project's, not ticked by the person": counted, never run, never said to pass.
- **A row changed after you ticked it.** It is a new row, and so is one whose state another hand changed. Anything gone
  from your plan as you ticked it, or come into it, is named, and that place stays open until you tick it again.
- **Several plans in one frame, finished ones beside it.** One `.frame/frame.json` may hold several plans, each row
  and check marked with the plan that wrote it, and a finished plan is retired whole to `.frame/retired/`, never read
  as a frame. Your ticks of it leave your approvals for a file of their own on this machine.
- **A check taken out.** A check you ticked that another hand took out of the file is held all the same.
- **Committed or not.** frame-loop writes no ignore rule for `.frame/`, so whether it goes into your repository is
  yours. It holds your plan's words and never your ticks, so a plan that arrives by a pull counts for nothing here.
- <a id="n31"></a>**A change any other hand makes to what frame-loop decides by is told.** frame-loop watches the files
  it decides by, your ticks, the switch, the records of its checks, its proposals and the project's frame files, and
  holds the records of each Gadfly run by a digest instead. Each
  hook event says what changed, and whether before or during which tool call. A change to your approvals, the switch
  or their record is told to you too, with what to do; one to frame-loop's records, a plan or a frame file goes to the
  agent alone, as nothing of it counts.
- **A watch tampered with.** A watch removed, cut short or rewritten is told, and so is a change to your ticks or your
  switch that no write of your own hand accounts for. Your ticks and switch then stand as frame-loop last kept them, and
  where the watch's own record was lost too, they count for nothing until you tick and switch again.
- **After a watch begins again.** Messages you sent before it no longer hold a request, so a plan for them is refused
  once. Your next message is read as the request.
- <a id="n32"></a>**frame-loop puts your word back where another hand changed it.** It keeps your word in Claude Code's
  own store, apart from its own files. At each session's start, each prompt and each turn's end it puts the copies in
  your machine folder back wherever they say otherwise, and you and the agent are told what was put back. The watch's
  own record is never changed by that look.
- **Where frame-loop cannot guard it.** That store is a file as well, so it guards your word only from a hand that
  does not write it too. A write between its look and the hook's read, or where its module in Claude Code does not run,
  is taken as yours.

---

### Your project

frame-loop reads your project to snapshot the work and check it. These promises hold what it may do there, and what it
never does.

- <a id="n33"></a>**The checks never write into your repository.** A snapshot goes through a copy of git's index in your
  machine folder, into a store of frame-loop's own. Your index, your files and your `.git` are never touched, and no
  untracked file, secret or not, lands among your objects.
- **Hidden work.** Files hidden only by `.git/info/exclude` or a `.gitignore` git does not track are snapshot too,
  since they are work all the same, but their content is never read for an account. A repository of its own inside the
  project counts by its last commit, and a cache of ruff, pytest or mypy that hides itself whole is no one's work.
- <a id="n34"></a>**Git filters run only where you trust them.** Where a project configures Git filters, frame-loop
  stops before any snapshot and says why, until you run `hooks/hand.sh filters on` from the project. A `filters` file
  another program writes is no trust, and `filters off` takes yours back.
- **Where a filter comes from.** Git takes a filter's command from your local, global and system configuration,
  not from the `.gitattributes` file alone. So a filter set up for your whole user account, as Git LFS sets one up,
  needs your trust too.
- **What trust lets run.** frame-loop's own index keeps your index, files and `.git` untouched, but that
  does not stop a filter from running. Once you trust it, a filter runs as you at every snapshot, and snapshots
  still run through git with the check off.
- <a id="n35"></a>**Your ticks live on your machine, never in the repository.** Everything frame-loop keeps for a
  project, but what its module keeps in Claude Code, lives in a folder of its own under `~/.frame/loop/claude/`, named
  for the project's folder and a digest of its path, private to your user account.
- **A project moved or renamed starts afresh.** Your approvals and its record stay on your machine under the old
  path, and come back if you move it back; in the new folder the plan's rows count as the project's, not yours, until
  you approve the plan again.
- **Each finished plan keeps its own records.** Its readings live under `readings/`, by a digest of the plan, and its
  accounts under `accounts/`; the joined plan's records stay flat, and nothing is deleted.
- **A short history of the check, for Crossings.** Where `CLAUDE_RECOIL` is `memory` or `ask`, each reading adds a
  row of ids and labels, none of your work's words, to `recoil-v1.json` in the same folder, the newest 128. Otherwise
  nothing is kept, and frame-loop never reads it back; Crossings may, to recall how past checks went (see
  [setup](setup.md#the-history-for-crossings)).
- **An account counts only as frame-loop's own hook wrote it.** An account another program writes or changes, well
  formed or not, is left in place but never read, and the change is told again by the writer.
- **A folder that could travel.** A project that holds its own machine folder, as a repository at your home would, is
  refused outright, since your ticks there could arrive by a pull.

---

### What leaves your machine

With the check off, frame-loop calls no model, and nothing is sent to a model or a router. With it on, each of the two
models it asks is sent only what its job needs.

- **The writer** is sent the change between two snapshots, and the work as it stood near it, cut as below, with the
  content of hidden files left out. Your rows never reach it.
- **The reader** is sent a row's words, the account's lines and the names of the files that changed. The change itself
  never reaches it.
- <a id="n36"></a>**What looks like a secret is cut out before anything leaves.** Before the writer or Gadfly sees
  anything, frame-loop screens it for what looks like a secret, and cuts out whole the stretch of a change that holds
  one. So a key and the secret written beside it go together.
- **What it cannot see.** The screening goes by known forms, so a short password, or a secret under a name it does not
  know, is not recognised. Neither is a key split across lines or percent-encoded, nor an `sk-` key with no digit, and
  such a secret is sent with the change.
- **What it looks for.** API keys, AWS keys and session tokens, GitHub, GitLab, npm, Slack, DigitalOcean, Shopify and
  Twilio tokens, Stripe secret keys, Google keys, private keys, JSON web tokens, and a key, secret, token or password
  assigned a long value in code.
- **When nothing is sent.** If a secret is left after cutting, or nothing of the change is left, nothing of it is sent,
  and the reading says so. Gadfly withholds the same patterns, and every string of every question is screened again.
- **The log.** Lines of a program's error output that look like a secret or the environment are held back from it.
- <a id="n37"></a>**The writer runs with nothing of yours loaded.** It is your own `claude` command, run with flags that
  load none of your plugins, hooks, MCP servers, settings files or CLAUDE.md, and allow no tools, no slash commands,
  no session kept and one turn. Your sign-in is kept, and policy your organisation sets still applies.
- **The change as data.** The writer runs in a folder of frame-loop's own, where its hooks stand aside, and the change
  reaches it only between two fence lines that name it as data. So text inside the change reaches it as data,
  though no test can show that a model always keeps to the fence.
- <a id="n38"></a>**The reader trains on nothing it reads, where the router keeps its policy.** Every reading goes
  through the reader you choose, through the unified model router (see [setup](setup.md#the-reader)), and no question
  frame-loop sends gives consent to train on it. Where a call goes, and that nothing of it is kept to train on, is the
  router's policy, which frame-loop needs and cannot check.

| Reader | Model | The router must send it to | Reasoning | Trains on what it reads, by the router's policy |
| --- | --- | --- | --- | --- |
| Luna, the default | `openrouter/openai/gpt-6-luna` | OpenAI's own endpoint alone, with data collection denied | None | No |
| Sonnet | `anthropic/claude-sonnet-5-5` | Anthropic's own API | None | No |

By default the account of a change goes to the Luna reader, which the router sends to OpenAI's endpoint. Sonnet, chosen with
`FRAME_LOOP_READER=sonnet`, goes to Anthropic instead. Any value of the variable but `luna` or `sonnet` stops every
reading, and says why.

---

### Its own conduct

Two promises hold how frame-loop itself behaves in your session, whatever the work.

- <a id="n39"></a>**Text from outside is shown inert.** A file's name, a command's output or a proposal's words are
  shown with every line break, control character, and mark that turns or hides text written as its escape. So no text
  can draw a line that looks like frame-loop's own.
- <a id="n40"></a>**A hook never breaks your session.** A hook that fails says one sentence, «frame-loop: hook · failed
  (…) · nothing checked», and Claude goes on.
- **Where it stands aside.** Outside a git repository, or where git cannot run, frame-loop stands aside and says so. In
  its own folders, where the writer runs, every hook stands aside.
- **Never waiting on its lock.** Where the watch's lock cannot be had within two seconds, the event says it was not
  watched rather than waiting.
- **Your permission prompt, for its marker alone.** frame-loop answers the host's permission prompt for its own marker
  line, `: frame-loop carries` or `done` with plain words, and for nothing else; any other call asks you as before.
