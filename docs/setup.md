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

- **Off deletes nothing.** Turning the check off deletes nothing frame-loop kept. With it on again, the reviews kept are
  held against the work as it now stands, at each session's start and each prompt, with no model call.
- <a id="n41"></a>**frame-loop needs nothing beyond the programs this page names.** It installs no packages, and asks
  for a review through your `claude` command or your router. The one connection it opens itself is to a [model
  router](#a-model-router) on this computer, where you have one.

#### Removing it

To stop only the reviews, `/frame-loop off` is enough. To remove the plugin whole:

```sh
claude plugin uninstall frame-loop@claude-frame-loop
```

- **What stays.** Your approvals and the records of every project stay under `~/.frame/loop/claude/`, and each project's
  plans in its `.frame/` folder. Installed again, it goes on from them where Claude Code still holds its copy of your
  word, and else you approve and switch on anew.
- **What goes with it.** Claude Code deletes the plugin's data folder, where the last plan each session sent lies with
  your request. `--keep-data` keeps that folder.
- **What you may delete.** Both, once the plugin is gone and you want nothing of them back (see [every file it
  keeps](trust.md#every-file-it-keeps)).

---

### What it needs

Three programs are needed, and nothing else has to be installed. The check runs the first of them, Claude Code, once
more.

| Program | What frame-loop uses it for |
| --- | --- |
| Claude Code | runs frame-loop, draws its picker, and makes each review by Claude through its `claude` command |
| Python 3.9 or later | every part of frame-loop |
| git | snapshots of the work, and the changes between them |

#### Python and git

frame-loop finds both on your `PATH`, and needs no setting for either.

- **Python.** frame-loop uses the first `python3` on your `PATH` if it is 3.9 or later, else the first `python` if that
  is. With neither, its hooks stand aside in silence, and `/frame-loop` says it could not run.
- **Kept apart from the project.** Python runs isolated from your own Python settings and from the project's files, so
  a file of the project can never stand in for the standard library.
- **git.** frame-loop needs git on the `PATH`. Outside a git repository, or where git cannot be run, it stands aside
  and says which.

#### Your `claude` command

The `claude` command is Claude Code's own. With the check on, every review by your Claude sign-in goes through it:
Claude Code run once more, apart from your session and signed in as you are. It is run with flags that load none of your
plugins, hooks or settings (see [trust](trust.md#n37)).

Without the command, a piece Claude was to review reads "not reviewed", with the reason.

#### Without a review, and where it runs

What still works where a review cannot be made, and on which systems.

- <a id="n42"></a>**Where no review can be made, frame-loop still holds what it can.** The picker, your ticks, the
  telling of another hand's change, path rules and commands all work as ever. Only the review is missing: its piece
  reads "not reviewed" with the reason, and the picker asks whether you accept it.
- <a id="n43"></a>**frame-loop runs on macOS and Linux.** Windows is not supported yet.

---

### Who reviews

There are two ways to review: by your Claude sign-in, which needs nothing more, and by your router, which is optional.
Until you choose, Opus reviews each finished piece at medium effort, by your sign-in, whatever model your session works
with. Type `/frame-loop settings` to choose another.

| | Your Claude sign-in | Your router |
| --- | --- | --- |
| Needs | nothing more | a model router running on this computer |
| Who can review | Opus, Sonnet, Fable or this session's own model | the models it serves, Claude's among them |
| Your code goes to | Anthropic | the provider your router sends it to |
| Who is billed | your Claude sign-in | your router's account |
| Recipes | none | every one |
| A limit on cost | no | for a lens's own reviewer, where the router tells a price |
| With no answer for your rows | asked once more, then the piece reads "not reviewed" | your sign-in reviews in its place |

You can use both at once: Claude for your rows and a router's model for one lens, or the other way round.

#### Your Claude sign-in

A review goes through your own `claude` command, signed in as you are, so your code goes where your session's own
messages go.

- **Which version.** frame-loop asks for `opus`, and Claude Code decides which version that is. It tells frame-loop as
  a session starts, so each place that names your reviewer shows it, as «Opus 5.6».
- **After an update of Claude Code,** a session already open may show the older version until you open the settings.
  Your block names the version that answered.
- **Your session's own model** thinks as hard as your session does.
- **Where your sign-in does not have the model,** your session's own reviews in its place. Where Claude Code does not
  name that one, or your sign-in lacks it too, the model your `claude` command starts with does.

#### A model router

A router is optional. It lets a model of another company review, or a Claude model on an API key of your own. frame-loop
works with one, [unified-model-router](https://github.com/mirzahusadzic/unified-model-router), running on this computer.

- **Found by itself.** The pane lists the router's models after your own Claude ones, but only those the router says are
  kept from training on what they read. With no router, the pane says so and offers your Claude models alone.
- **Where it is looked for.** In its usual place in your home and on its usual port, even where `CODEX_HOME` names
  another folder.
- **Where it gives no answer,** Claude reviews in its place, so no piece waits for a router (see
  [checking](checking.md#the-answer)).
- **Where it does not take its token,** the pane says «wrong token, run its installer again», and so does your block
  where Claude reviewed for it. The router's file then holds another token than the one it runs with.

#### Beside a Claude subscription

Where you work on a Claude subscription, a review by your sign-in counts against it too. With a router the reviews can
run on an API account of yours instead, and leave the subscription's usage to your work.

- **Claude on an API key.** Give your router an Anthropic API key, as
  [its page tells](https://github.com/mirzahusadzic/unified-model-router#keys), then pick a model whose name starts with
  `anthropic/`, as `anthropic/claude-opus-5-6`. The review goes to Anthropic on that key, and to no other provider.
- **Claude through OpenRouter.** A name that starts with `openrouter/anthropic/` is Claude too, but on your OpenRouter
  account.
- **OpenAI's models.** Their names start with `openrouter/openai/`, but where your router has an OpenAI API key, the
  review goes to OpenAI itself, on that key. Without one it runs on your OpenRouter account.
- **Where OpenAI refuses the key,** as with its credits used up, your router sends the review to OpenRouter instead,
  paid from your OpenRouter account. A review by an `anthropic/` model never moves, nor does a lens asked once per step.
- **What still counts.** Where the router gives no answer for your rows, your sign-in reviews in its place, and that
  call counts against your subscription. So does each call of a lens you gave to `opus` or another model of your
  sign-in.
- **Credits that come with a plan.** Some Claude plans bring API credits each month. What those cover is Anthropic's to
  say, on [its own
  page](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans).

#### In the settings pane

`/frame-loop settings` opens a pane with a tab for each lens and one for the [recipes](#recipes): Scope, which is your
plan's own rows, Security, Concurrency, Failures and Recipes. `1` to `5` open them, and the one shown stands on a
background, as in the picker. Nothing changes until you press Save.

- **A lens's tab** says what its review looks for, who reviews it, who gets the code and who is billed. A dot after a
  lens's name marks one with a reviewer of its own.
- **Reviewer** lists every model you can pick, by who gets the code and who is billed, and **Effort** says how hard it
  thinks. At «model default» the model decides that.
- **Documents,** on Scope's tab, sets whether each new plan starts with the last tick of the picker's Lenses, which
  lets them read [documents](checking.md#documents-for-the-lenses). It is off until you set it, and no recipe changes it.
- **A list opens under its row** at enter, one at a time. A pick, esc or another tab closes it.
- **With little room,** as in a narrow terminal, a list shows a page at a time. Its last row says how many more stand
  above and below, and enter there shows the next page.
- **Save** is there once something is changed, in every tab, and counts what it writes, as «Save 3 changes».
  While a call runs, your choice is written once that ends, and the pane shows it with what it waits for.
- **While your prompt has the keyboard,** the pane's last line says «ctrl+x tab to use this pane». Its digits and other
  keys act once the pane has it.
- **It counts from the next review,** in plans already open too, and Documents from your next plan. The choice is for
  this project alone, and each project keeps its own.
- **Where the session moved** to another project with the pane open, Save still writes for the one you opened it in, and
  says which.
- **You read who it is.** The picker names who reviews each lens, in its tab Lenses, and `/frame-loop` each reviewer
  with its lenses once you chose any. Your block at a turn's end names who reviewed, the default too.

#### A reviewer for each lens

Each [lens](checking.md#lenses) is reviewed by whoever reviews your rows, in the same call, until you give it a reviewer
of its own. Open the lens's tab in the settings pane, pick who reviews it under Reviewer, and Save writes every reviewer
you changed.

- **«same as Scope»** is what each lens says at first: whoever reviews your plan's own rows reviews the lens too. Pick
  it again to give a lens back.
- **A call of its own.** Each reviewer beside that of your rows makes one call more, which the lenses you gave it share.
  The picker names who reviews such a lens, and says how many calls a finished piece takes, before you approve.
- **Asked once per step, or with a limit,** a lens takes a call apart even from the reviewer of your rows. One other
  reviewer that is asked once for one lens and every time for another makes a call for each.
- **Nobody stands in for a lens's own reviewer.** Where it gives no answer, or your sign-in does not have it, that lens
  reads "not reviewed" with the reason. Your rows are not touched by it.
- **Kept for the project,** as the reviewer of your rows is, and in every plan. It is asked only where its lens is
  ticked.

#### How often, and at what limits

The tab of a lens with a reviewer of its own has two rows more: **Frequency**, how often it is asked, and **Limits**,
what it may use. At «no limit» there is none but the one on a router's answer, told below. Input tokens and cost are
held before a request leaves, so one past them is never sent and costs nothing.

- **«every revision» or «once per step».** Every version of a piece goes to it, or one look and never the mend of what
  it found (see [checking](checking.md#a-reviewer-asked-once-per-step)).
- **Input tokens per call.** The whole request counts, at about one token for every two bytes, and on your sign-in 2,000
  more for what Claude Code adds. One too large is not sent, and nothing is cut from it to make it fit.
- **Output tokens per call.** This holds the answer with the thinking before it. Claude Code may go on with a long
  answer in up to three more, so on your sign-in each of the four gets a quarter of it.
- **An answer from your router's model** takes at most 16,000 tokens where you pick no limit, for your rows too. One
  that runs to its limit is paid all the same and answers nothing.
- **Cost per plan.** The most a call can cost is set aside before it is sent, and settled by what its answer says it
  took. With no answer it stays set aside, and a plan laid out again tells what is left.
- **Where cost can be limited.** Only for a model of your router's whose price bounds what a call costs. Your sign-in
  tells no price before a call, so there the tokens alone can be held.
- **Lenses that share a reviewer,** asked as often, share its call under the lowest limit of any of them.
- **Past a limit of input tokens or of cost,** the lens reads "not reviewed" with what the call needs and what you
  allow. Your plan can finish without it.

#### Recipes

A recipe fills in the pane for you: who reviews your rows, and which lens has a reviewer of its own. Every recipe needs
a router, as each names at least one model of a router's. Nothing changes until you press Save, and you can change any
of it before.

| Recipe | Reviews every revision | Reviews once per step |
| --- | --- | --- |
| Everyday | Astra | nobody |
| Sensitive data | Opus | Astra, for Security |
| Infrastructure | Astra | Opus, for Concurrency and Failures |
| Economy | Flash | nobody |
| Pre-release | Astra | Opus, for Security and Failures, with limits |

- **Which model a name means.** Astra is OpenAI's model and Flash is DeepSeek's, each the newest of its kind your router
  serves. Opus is your own sign-in's in each recipe but pre-release, where it is your router's, so that its cost can
  be limited.
- **At what effort.** Astra and Opus review at medium effort, and Flash at «model default».
- **What you see before you save.** Under the recipes stands who reviews each lens now, and after an arrow who would,
  with how often and each limit.
- **Every lens a recipe does not name** goes back to «same as Scope». A reviewer or a limit you gave it is gone once you
  save.
- **The limits of pre-release.** Opus gets at most 32,000 input tokens and 16,000 output tokens for a call, and $2 for a
  plan. Where your router tells no price for it, its tokens alone are held.
- **Where your router lacks one,** or you have no router, the recipe says which, and picking it changes nothing.
- **Your ticks are the picker's.** A recipe ticks no lens: a reviewer it names is asked only where you tick its lens as
  you approve a plan.

#### What a check costs

The check makes one model call for each finished piece that changed code, one for each other reviewer of a lens, and two
as a plan ends. It makes a piece's calls again where a later piece changed its lines. A plan takes one more where a
piece's own change does not show a row, or where later pieces replaced all its code.

The check spends your own Claude usage, or your router's account where you picked one of its models.

- **On your sign-in.** A review by Claude runs through your own `claude` command, so its calls count against your
  sign-in as any call of yours does.
- **Opus costs more than a smaller model.** Where you work with a cheaper one, a review by Opus costs more than one by
  your session's model would. Pick that model in the pane to spend less.
- **Two calls at most for one model.** A call that fails where a second may mend it, or gives no yes or no for every
  row, is made once more. Where Claude is then asked in place of the reviewer you chose, it has two calls as well.
- **One call alone** for one whose money you limit, and for a reviewer asked once per step, however often the piece is
  mended.
- **A lens adds no call** while the reviewer of your rows reviews it too, though that call then takes a little more.
- **Documents** take up to one call more for a piece that changes code and documents, where you let the lenses read
  them. A piece of documents alone then takes one for each reviewer of a lens you ticked.
- **A piece checked by commands alone** takes no call, until you tick a lens beside Scope.
- **Two calls as a plan ends:** one for your tasks, again after each mend, and one for what goes beyond your approval,
  once the agent mends nothing more. Each reads all the plan's changes together, so it takes more tokens than the review
  of one piece.
- **Told after.** After each check the head of your block tells what it spent, and `/frame-loop` what the session has
  (see [checking](checking.md#n27)).
- **Nothing while it is off.** The check is off until you turn it on, and with it off no model is called.

---

### The history for Crossings

The variable `CLAUDE_RECOIL`, in the environment Claude Code runs in, decides whether frame-loop keeps a short history
of its checks for [Crossings](https://github.com/mirzahusadzic/claude-crossings). That is another Claude Code plugin,
which keeps what was said in a project past each cut of the context. Unset, empty or any value but `memory` and `ask`
keeps nothing, and leaves what was kept before.

- **What is kept.** With `memory` or `ask`, each yes or no of a review adds a row of ids and labels to `recoil-v1.json`
  in the project's machine folder. Crossings recalls from it by the same setting.
- **Off is off.** A run with the variable off leaves no row, so nothing it did is recalled once it is on again.
- **The check goes on either way.** A row that does not pass goes back to the agent with the reviewer's sentence,
  whatever the setting says.
- **Set before Claude Code starts.** frame-loop reads it from the environment Claude Code started in, so
  start Claude Code again after you change it.
- **The only variable.** frame-loop reads no other variable as a setting, and one left over from an earlier release
  changes nothing.

---

### A line in Crossings for a finished plan

Where Crossings is on in your project, Claude is asked once to keep a line there about each finished plan. It says what
the plan was for and how it ended, so a later session knows. The ask goes with your first message after the plan finished.

- **Only where Crossings is on.** frame-loop asks Crossings itself, with that message, whether it is on for the project.
  Where it is off, is not installed or gives no answer within two seconds, nothing is said, and no later message asks.
- **What the line tells.** Tasks that passed, that you closed and that were not reviewed are told apart. It rests on your
  own messages about the plan, and Claude writes none where it finds none.
- **What the plan's work added** is counted in the ask, as «1 addition», where it held any as the plan finished. What
  was added is not said there.
- **What frame-loop does not do.** It reads none of your conversations, passes on nothing Crossings answers, and never
  switches it on or off.
- **Nothing waits for the line.** The plan closes as ever, no turn starts for it, and the ask itself is never on your
  screen.
- **Which session is asked.** The one that finished the plan, or the next one in the project once that has ended. A
  session you began in another project is asked nothing.

---

### Your own hand, from a terminal

The plugin's `hooks/hand.sh` is frame-loop's command line, and you can run it yourself. Stay in your project's folder
and name the script by its whole path, in the folder `claude plugin list --json` gives as the plugin's `installPath`:

```sh
<installPath>/hooks/hand.sh status
```

Each verb below is typed the same way, after that path.

- **`hooks/hand.sh status`** prints the frame whole: each row it holds now with its state, and each check, with nothing
  that is retired. `where` names the project's machine folder.
- **`hooks/hand.sh filters on` or `off`** trusts or refuses the project's Git filters, as your answer in the picker does
  (see [trust](trust.md#n34)). Once trusted, Git filters still run at each snapshot, even with the check off.
- **Typed while a call is out,** an answer waits in your terminal until the call has ended.
- **`hooks/hand.sh reviewer <model> <effort>`** names who reviews, as Save does in the pane, also a Claude model the
  pane does not list, as `claude-opus-5-6`. With no effort named, the model decides it, and `Sonnet` is read as `sonnet`.
- **`hooks/hand.sh reviewer session`** picks your session's own model, and `reviewer` alone prints who reviews now and
  who could.
- **`hooks/hand.sh reviewer <lens> <model> <effort>`** does the same for one lens, as `reviewer security opus high`.
  `reviewer security scope` gives it back to the reviewer of your rows.
- **How a lens's own reviewer is asked** follows the model there, as `once`, `reads 32000`, `writes 16000` or `usd 2`,
  each as in the pane. What you leave out is every revision, or no limit.
- **`hooks/hand.sh reviewer documents on` or `off`** sets whether each new plan starts with the lenses' documents
  ticked.
- **`hooks/hand.sh again`** lists the looks reviewers asked once per step have had, and `again <name> yes` gives one
  more, as `/frame-loop again <name>` does.
- **Approving and switching are the picker's and `/frame-loop`'s,** and `hooks/hand.sh approve` and `switch` are how
  they write it. Run by yourself, either is put back at frame-loop's next look in an open session (see
  [trust](trust.md#n32)).
