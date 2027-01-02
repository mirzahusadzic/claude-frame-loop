# Proposing: from your request to a plan

What happens between your request and the first line of work. You ask in your own words, the agent takes the request
apart, and frame-loop builds a plan from it by code. You answer its questions in a picker and approve it whole, and only
then does any work count toward it.

---

### From your request to a plan

You ask for work in your own words. Before the agent plans anything, frame-loop has it take the request apart: what you
asked for, what it only assumed, and what it cannot know yet.

- <a id="n1"></a>**Your request is taken apart before any plan.** The agent's first call for a request keeps nothing. It
  brings back your request and the sieve, the lists to sort it on, and only a call after that can hold a plan.
- **The sieve asks for no plan.** The agent sets down each thing by itself, and says what it is about, what it does in
  the plan, where it came from and how it stands. So it has thought your request through before it settles on a plan.
- **Those labels are the agent's.** Code sorts the rows by them, and never makes one up or changes one for another. A
  row with a label left out goes back to the agent.
- **Once for each request.** A plan sent again with a mistake put right brings the sieve no second time. What you ask
  after an approval does, [a change to approved work](#a-change-to-work-you-approved) too, and [your change to a plan
  that waits](#changing-it) takes it along.
- **With no new message of yours** that asks for a plan, one opens all the same, and the picker asks you each of its
  tasks.
- <a id="n2"></a>**You see a plan built by code.** frame-loop builds it from what the agent laid out, with no model in
  between, and takes no plan the agent put together itself. So what you approve is what will be checked.
- <a id="n4"></a>**Tasks written for you.** Each thing you asked for is a task, a plain row in the agent's words of what
  the software then does, kept apart from what it read into your request. You approve each row in the picker, and
  nothing the agent marks as its own becomes a task of yours.
- **What nothing is planned for is asked of you.** Something you asked for that no work here serves is a row of its own,
  asking whether to leave it for later (see [the questions](#questions-about-the-plan-itself)).
- **A file you want left as it is** stands under Checks as a path rule in the agent's plain words, with nothing asked.
  Where the agent laid it out as a task with a rule of its own under it, the two are made one, and the agent is told.
- <a id="n3"></a>**Each row is to say one thing.** The agent is asked to split a row that says several things. One that
  still says several is kept, never sent back, and you can change it or mark it no.

#### Whether a message gets a plan

Whether a message asks for work is the agent's to judge. Talk and questions get no plan, and nothing stops work done
with no plan.

- **What each session is told first.** As it starts, the agent reads what frame-loop is and when to propose. That is
  before its first change, for a small one too, and without asking you whether to.
- **The sieve before the code.** For new work the agent is asked to get the sieve before it looks into the code, and to
  sort your request on it first. This is asked and never enforced, so it may still look first.
- **With no plan yet,** frame-loop checks nothing. The work is not read, and neither the band nor a turn's end tells
  anything of it.
- **With a plan approved,** work the agent declares for no piece is told as changes not linked to a task. Once every
  task has settled, it is told as files changed outside a task.
- **That work is not read,** and each piece whose own lines it touched is open again.
- **Until it is covered.** While a task is open the band shows that work too, as an alert and then as a count, until
  declared work or a later plan covers it. With every task settled, a turn's end and `/frame-loop` tell it.
- **While a plan waits in the picker,** work done all the same is a failure (see [approving it](#n6)).
- **If you wanted a plan and got none,** ask for one in your next message, as «lay out a plan for this first». Work
  already done is then read only as what stood before the plan's first piece.

#### A new request over an earlier plan

A plan approved for a new request joins the plans before it in the same frame. Each row, check and found item carries
the plan that wrote it, and only what the frame holds now is listed or read.

- **An approval cut short,** as by a crash, is finished by itself at your next message. Where another hand changed one
  of its files meanwhile, it is dropped, and you approve again.
- **An approval that could not be written,** as in a folder nobody may write in, is called off whole. The band says that
  nothing was written, and nothing is until you press OK again.
- **A full frame.** A plan that would make the frame larger than frame-loop reads goes back to the agent before you see
  it. Where the frame grew while the plan waited, OK is refused with how many plans are still open: finish one, or close
  its tasks.
- **More than two plans.** A plan past two open ones never reaches your picker. The agent is told to finish or close one
  of the two first, and how to change one, as a change to an open plan is no third.
- **A second one opened while this one waited.** OK then builds nothing until one of the two ends.
- **A new plan starts fresh.** A plan approved after one left does not take up its rows by their words: the same words
  laid out again are a new row, reviewed again.
- **A task's words stand once while its plan stays.** A task or a piece whose words another plan in the frame already
  holds is sent back to the agent, since a reason names it by them. Parts and commands may repeat.
- **Words taken while a plan waited.** Where a plan approved in another window has a task in the same words, OK writes
  nothing and names them. Ask the agent to propose yours again.

#### When a plan is finished

A plan ends by itself once nothing of it is left to do, and stays in the frame until your next approval.

- **A finished plan is retired whole.** A plan is finished once every numbered row of it has passed, was accepted or
  closed by you, was skipped with Scope off, or is of documents alone. The next approval, of a close too, retires it
  whole into `.frame/retired/`, under a name made from its text; taking on a plan or answering about a step does not.
- **Finished, it stays closed.** Whatever changes its code later, none of its tasks opens again, and its commands run no
  more. A change to what it built is a new plan, and its path rules hold until it is retired.
- **A step nobody reviewed keeps its plan.** The plan stays, and counts as open, until you answer for that step in the
  picker, which asks by itself (see [what it asks](checking.md#what-the-picker-asks-by-itself)).
- **An addition keeps its plan.** What its work added beyond your approval holds it open until that is taken out, found
  to be needed or approved by you (see [how an addition is settled](checking.md#how-an-addition-is-settled)).
- **What is retired** is kept but never read. The line above the prompt says how many plans an approval retired.
- **Finished with the check off.** With the check off nothing passes, so a plan whose pieces are each declared done,
  with every command held, counts as finished too. Nothing of it is said to pass, and retired so it is never read, even
  once you turn the check on.

#### A plan laid out again

What the agent brings back changes its own plan, and nothing you approved leaves without your yes.

- **Laid out again, its own rows alone.** A plan proposed again with a reason replaces only the rows of its own plan,
  leaving other plans as they stand (see [when the check finds a mismatch](#when-the-check-finds-a-mismatch)). A task it
  does not lay out stays as it is with the work that serves it alone.
- **A finished task asks you nothing.** Where the reason is not about it and the plan only repeats it, it stays as it is
  with all its rows, those the agent forgot to repeat too. With the check off, one that passed before still counts so.
- **A step that serves two tasks** keeps its rows and commands for the one the plan leaves alone. If it only loses rows,
  it stays passed, and if it gets new ones, it is to be done again.
- **What it leaves out.** Rows it no longer lays out under a task it lays out again are kept with what left, and the
  picker asks once for all of them.
- **A command left out** is shown by what it ran where a task of the plan has the same words. So it never reads as if
  the task went.
- **A row moved in its own words.** A row of such work laid out again in the same words moves under the task the new
  plan lays out. A step it leaves empty is offered to leave.

#### A change to work you approved

You approved a search, and later you write «Exclude archived messages». The agent gets the sieve again before it can
bring the changed plan, with what you approved and what you sent since kept apart.

- **What you approved.** The tasks of that plan as they stand now, and the request it was approved under. A request may
  hold thanks or other work too, so the agent is told that the tasks say what you approved.
- **What you sent since.** Your messages in this session since your OK on that plan, as many as a request holds. They
  are marked as approved for that plan by nobody.
- **Approved another plan since?** Your messages from before that approval stand apart, as they may belong to the other
  plan. They are still shown, or a wish you sent before it would be lost.
- **The right plan.** The agent names a task of the plan it changes, and the sieve shows no other plan's tasks or
  request. Your messages may be about other work all the same, so it is to sort them, and ask where it cannot tell.
- **No way around it.** A changed plan sent without this sieve, or with one from before your newest message or approval,
  is not kept. A change you send while that plan is open in the picker takes the sieve along by itself.
- **One call more after any message.** A «Thanks!» has the agent sort once more too before it changes a plan, as nothing
  here can tell it from a change. Where you sent nothing since, as when the check found the mismatch, it needs none.
- **What it does not show.** A message you sent in another window, or in a session you closed. Nor a wish that a changed
  plan left out, once you approved that plan.
- **A close needs none.** To close a row, or to change a check for a command, is to sort nothing.

#### What your request is

frame-loop keeps your words as you sent them, as the request any plan must answer.

| Your request | Holds |
| --- | --- |
| Its messages | Each one you sent since your last plan was approved or withdrawn, oldest first, but a change sent while the picker is open. |
| How much | Your newest twenty messages or 4 KB, whichever is less, your newest message always whole, and how many earlier ones were left out. |
| A paste | A message of more than ten lines, blank ones aside, is kept as its first line and how many lines it held. |
| Too much to keep | A request that would make the kept proposal larger than its read limit is sent back, never kept where the picker cannot open it. |
| A plan brought back | It answers the request it was approved under. What you sent since is shown beside that, and never becomes part of it. |

A line of a request counts as yours only where you sent it, and for a new plan none sent before your last approval
counts. With none that counts, the picker asks you each task, since you asked for none of them. The agent's tool gathers
the lines as the table says, and an agent that goes around that tool can send fewer of them, or another order
([trust](trust.md#your-word)).

#### How to read a row

A row's words are to be short and plain, since you read them. None goes back to the agent for its length or its
wording, and each reaches you whole, in the words the agent gave it. Only a question with no question mark at its end
goes back, unless its words are yours.

A few more things make a row easy to judge. The agent is asked for each, nothing holds it to them, and a row that
misses one is worth a change.

- **A row is one plain sentence.** It is to begin with what you get or see, not with a path or an id, and to keep
  clear of frame-loop's own words, such as part or piece.
- **A piece says what will be so.** It is to be named by what its work makes so, not as an activity, such as "Sorting
  the list".
- **A part says what you could see.** It says one thing a person using or running the software could then observe, or
  one thing a page then tells (see [checking](checking.md#n18)).
- **The review reads the row's own words.** What you approve is what the reviewer is asked, word for word.
- **An open choice is asked of you.** It is to be a question in the picker, not the words of a row.

---

### How a plan is built

frame-loop builds the plan from what the agent laid out, with no model in between. The work becomes pieces, each with
its parts and its commands, under the tasks they serve.

| You see | It is |
| --- | --- |
| **Task** | Something you asked for, as a plain row the agent wrote, numbered, with the pieces of work under it. |
| **Piece** | A step of the work, under the task it serves, its parts under `d`. |
| **Question** | A part only you can settle, asked of you. |
| **Extra** | A piece, or a part of one, that rests on nothing you asked for, with "Keep it?". |
| **Asked at the end** | A part that nothing here can check in one go. You settle it by one yes or no, once all else of the plan is settled ([asked at the end](checking.md#asked-at-the-end)). |
| **Risk** | Something nothing here can settle, which you take on by approving, under Risks you take. |
| **Your words** | Something you asked for, in the words you sent, that nothing here is planned for. |
| **Found** | What the agent only found in the project, with the files it names. It is never checked. |
| **Check** | A piece's command, a rule that paths stay untouched held against every change, or a contract joining a step to those that use its work. |

`d` on a row shows a piece's parts and commands, and what found thing the row rests on.

#### What is mended and what goes back

A small mistake in how the agent laid a plan out does not send it back. The form is put right by code before the picker
opens, and the agent is told each mend in a line: the row, and what it is now.

- **What is mended.** An id, a link or a field in the wrong form, a label spelt in another way, words over two lines,
  and the order of the steps. A check whose kind is missing or unknown is read by what it holds, so one with a command
  is a command.
- **Nothing is lost without a word.** A row in no step gets a step of its own, or goes with the last step where its
  words are taken. A command set beside a reviewed row becomes a check of its own.
- **Rows you approved whose words are gone** are asked of you, in one question. The agent is told which commands and
  path rules leave.
- **Sent twice, kept once.** A row that comes twice in the same words, with one check between them, is one row with
  that check and all that either rested on. A link to a row that is not there is dropped, and its other links stay.
- **A reason finds its row.** The agent may name the row by words that differ in form alone, or by its number, handle or
  id. A command or a path rule stands for its step, and a name that fits two rows goes back, naming both.
- **A plan brought back without its task.** A task the new rows still rest on is added as you approved it, and so is
  the task of a step laid out again alone. One that nothing rests on stays as it is.
- **What still goes back.** What would count as a pass is never guessed, so a command check with no command or one over
  two lines goes back. So does a path rule with no path of the project, a contract naming no step, a row with no
  label, and a plan too large as a whole.
- **Words another plan has.** A task or a step in the words of another plan, approved or waiting in the picker, goes
  back before you see it. Your frame holds each such row once, so your OK could not have written it.
- **Never after your OK.** You approve the plan as the picker shows it, and nothing in it is mended from then on.

---

### Two roads

A part of a piece is checked by one of two roads, and a pass says something different on each.
Only the first road goes through the reviewer.

- **The first road: read in the work.** A part to be seen in the work, or one you settled by your answer, is put to the
  reviewer, which reads the piece's changed code (see [checking](checking.md#who-does-what)). When it passes, the
  reviewer found that the changed lines do what the row says.
- **What the first road cannot show.** Nothing ran the software, and a reviewer can be wrong. So
  a row that must be true of the software as it runs takes the second road.
- **What rests on other files.** The reviewer sees the change and the lines near it, not the code the piece left alone.
  So a row that depends on other files is better checked by a command.
- **A fix of a promise.** Work that makes the software keep what it already claimed takes a command that fails on the
  old code. The reviewer sees that the lines changed, not that the promise was broken before.
- **What no review shows.** Your rows and tasks are answered from changed code alone, never from a test, a page or what
  stayed as it was. So a task such as «It comes with a test.» or «Old notes stay.» takes a command as its only check,
  such as the whole suite passing or a count of the notes.
- **Work outside the repository,** as another service's settings, is seen by no review either. A command you approve can
  ask that service.
- **The second road: a command.** A command you approved runs
  on your machine as you at the turn's end that declares its piece done. When it passes, it ran here and ended well,
  exiting with 0.
- **When it runs again.** It does once more as the last piece of its plan is done, since later work may have broken it.
  One that did not hold keeps its piece open, and runs again at the next change to the piece's files.
- **What a command may do.** It runs from the top of the project, with your environment and permissions, and
  with no sandbox around it. It can do whatever you can.
- **What may outlive it.** Where something it started still holds its output after it ends, frame-loop
  stops it with its group as best it can. Something that closes its output or leaves its group may keep running.

---

### The picker

The plan opens in a pane of its own, the picker, the moment it is kept. Its header holds your project at the left, and
at the right the lenses that are on, as `lenses · Scope, Security`. Beside the project it says where the check is off,
or that it is on from your next prompt once you switch it on.

Under the header stand the plan's groups as tabs, each on the digit it shows. A group that holds nothing has none, but
Decide, as OK stands there, so with nothing found Checks is 3. The tab shown stands on a background, and its rows under
a heading.

| Group | Holds |
| --- | --- |
| **Decide** | Only what you must answer: under To answer your questions, under Risks you take what nothing here can settle, and under Taken out of the plan the rows that leave it. Its number is what is left to answer. |
| **Work** | Your tasks, each numbered, and under each the pieces of work that rest on it, in the order they are built. |
| **Found** | What the agent found in the project, each with the files it names. |
| **Checks** | Each command, contract and rule that paths stay untouched. |
| **Lenses** | What the review of each finished piece looks for, each with a tick of yours, who reviews it and who gets the code. |

- **Where it opens.** On Decide where there is anything to answer; where there is not, on Work with the cursor on OK
  under your tasks, so you see them and one enter builds. The last answer in Decide leads there too.
- **OK under every group.** In Decide it stands from the start and says how many rows are left, as «OK, build it · 3
  left to answer». Once none is, it stands under the rows of every group.
- **Review, then Yes.** Each row that asks something shows Review until you answer it, then Yes, in Decide and in Work
  alike. Your tasks ask nothing, whoever worded them, as OK stands under them all and approves them.
- **A plan laid out again.** It opens with «Why it is back», and beside that what it adds, revises and keeps, as «1 task
  added · 3 tasks and 4 commands revised · 2 tasks and 1 command kept». In Checks, a check it held before in the same
  words says Kept, or Replaces with the check it had.
- **The row you are on** has a bar behind it, across the whole pane, and `❯` before it.
- **The last line** holds the keys that act on that row, each as `y: yes`. Once a row is marked no, it says that OK
  sends your change.
- **With little room.** In a short pane the blank lines go first, and only then does the list scroll. In a narrow one the
  lenses of the header stand on the line under it, and `h` still lists each key the last line has no room for.
- **Any script.** Rows in Chinese, Japanese or Korean, or with emoji, fit the pane as Latin rows do. The picker counts
  the columns each character takes on screen, and wraps only between whole characters.
- **Without the keyboard.** Where the pane does not hold the keys, its last line says so, and `ctrl+x tab` gives them to
  it. A line you send at the prompt goes to the agent as your change to the whole plan.
- **No key slips past it.** While the pane holds the keys, each key of the table below is the picker's, also where it
  has nothing to do, but for `space`. An `o` typed straight after another letter is taken as a word begun there by
  mistake, and approves nothing.

The keys, while the pane holds the keyboard:

| Key | Does |
| --- | --- |
| `y` | Answers yes to the row under the cursor, and moves to the next one under review. A no on that row is taken back. |
| `n` | Marks the row under the cursor No: any task, piece, question or check, but not what was found. |
| `enter` | Opens a line under the row. Enter on the empty line confirms a row under review, and words there are your change to the row. |
| `o` | Approves the plan once nothing is left to review, from any group, as enter on OK, build it does. |
| `1` to `5` | Shows a group, the cursor on its first row to answer. |
| `space` | In Lenses, ticks or unticks the lens under the cursor. In any other group it is a word you begin at the prompt. |
| `d` | Shows the row's details: a piece's parts, a check's command, or how a lens's reviewer is asked. |
| `tab`, shift+tab, the arrows | Move between the group's rows and OK, round again at either end. |
| `pgup`, `pgdn` | Move a page. A row taller than the pane is turned page by page before the next one. |
| `h` | Lists the keys, a page at a time in a short pane. |
| `esc` | Closes a typed line, the help or a row's details first; from the list, closes the picker for now with nothing approved, and `/frame-loop` reopens it as you left it. |

#### What a review looks for

The last group, Lenses, holds what the review of each finished piece looks for. Scope, the review of your plan's own
rows, is ticked at first. Beside it stand Security, Concurrency and Failures, each with what it looks for (see
[checking](checking.md#lenses)).

- **`space` ticks one,** as enter or a press does. One always stays ticked, since `/frame-loop off` is what stops every
  review.
- **Who reviews each** stands under it with who gets the code, as «gpt-6-astra · once per step · code sent to OpenAI».
  One reviewed in the same call as your rows says «same as Scope».
- **How they are asked** stands under `d`: how hard the model thinks, your limits, and who is billed.
- **They ask nothing of you.** No lens needs a yes or keeps OK waiting, and OK keeps the ticks with your approval.
- **The last tick** lets the lenses you ticked read documents too (see
  [checking](checking.md#documents-for-the-lenses)). It counts for this plan alone, and a new plan starts with it as
  you set it in the settings, off until then.
- **What they cost** stands under them, as «2 model calls for each finished step», with the most the whole plan can
  take, the calls at its end included. Who makes each call, and when a lens adds one, is yours to set (see
  [setup](setup.md#a-reviewer-for-each-lens)).
- **Over a plan laid out again,** that most counts the steps it keeps too, each that has not passed yet. One that passed
  counts where a reviewer asked once per step has not looked, and one you closed never does.
- **A reviewer asked once per step** may also look at every version for another lens, and so does see the mend. `d` on
  its lens then says so.
- **A step in other words is a new one.** In a plan laid out again, it brings such a reviewer one look more, and the
  picker counts those steps.
- **Where there is nothing to tick.** The picker shows no Lenses where you only close rows, change checks or answer
  about a step.

#### When a tick counts

Your ticks go with your approval, and hold for that plan.

- **They count from the next review.** A piece whose rows were reviewed is not asked about a lens you tick later, until
  its work changes and it is declared done again.
- **When the next done is enough.** In three cases a lens you tick later is asked about at a piece's next done, its work
  as it was. Its reviewer is asked once per step, Scope is off, or commands alone check the piece.
- **Once a plan is approved** its ticks stay, until the agent brings it back with a change for you to approve. That
  picker opens with the plan's own ticks, and you can change them there too.
- **Your next plan** opens with Scope, and with the other lenses as you left them last.

#### Questions about the plan itself

A plan with something missing, or something in its way, opens all the same, and the picker asks you about it. A no goes
back to the agent with OK, as any row you mark No does, but for the last: a no to Git filters is an answer, and builds.

| It asks | At your yes |
| --- | --- |
| «Nothing here is planned for it. Leave it for later?» | The plan goes without it, and keeps it in Found. |
| «Is reading the change enough for this row?» | The review reads the row. The agent had named no check for it. |
| «7 rows you approved. OK?», under Taken out of the plan | They leave the plan. The first four stand under the question, and all of them under `d`. |
| «Nothing is checked unless Git filters run here, as you. Let them run?» | They run at each snapshot of this project from then on. What each runs stands under `d` (see [trust](trust.md#n34)). |

Git filters are asked about once in a project. Your yes covers the commands you were shown, so where one changed before
OK, nothing is trusted and the picker asks again. After a no nothing is checked there until you trust them by hand, and
a turn's end says so where the agent declared a step done.

#### Approving it

One press builds the whole plan, and what it writes is what you were shown.

- <a id="n5"></a>**You answer every question, and approve the plan whole.** OK, build it is offered only once no row is
  left to review, and approving writes every row and every check at once. A piece approved with half its checks would
  pass on the half that remains.
- **With rows marked No,** OK sends them back to the agent as your change, and builds nothing.
- **Turned down whole, it can close by itself.** Where your No covers all that is new in a plan, it leaves the picker
  while an addition is still to settle. With any other change in it, a moved row too, it opens again and waits for you.
- **The agent is told.** It is told in your voice what you approved: the plan in one count, each task by its number in
  the picker, and each other question you said yes to. Where it is at work, it reads this at its next step.
- **A plan changed under the press.** If a plan the approval would retire changes while it is written, nothing is
  written: approve it again from what now stands.
- <a id="n6"></a>**Nothing is to be built toward a plan before you approve it.** While a plan waits in the picker, every
  prompt tells the agent so. Files changed while it waits are told at that turn's end as a failure, which the band shows
  as an alert until the plan is approved or withdrawn.
- **The failure, as it reads.** «frame-loop: … · changed · … in the picker · not approved». Files that hold nothing
  but blank space do not count.

#### An OK that waits

An OK that cannot be written at once is kept until it can be, and is yours to take back until then.

- **While a command runs.** Your approval is written between tool calls, so while one of any session in this project
  runs, your OK is kept and the picker closes. The band says «OK given · goes through once the running command ends», and
  it does so by itself, before the agent's next command starts.
- **To take it back at once,** press `n` right after OK, while the picker still says «writing…». The row you stood on is
  marked No and your OK is gone, but for a plan already written by then, which stays approved.
- **To take a kept OK back,** open the picker again with `/frame-loop`, which works while the agent does, and change an
  answer. What you type at the prompt meanwhile is a message like any other.
- **To drop the plan meanwhile,** say so at the prompt. The agent reads that at its next step, as after the command that
  runs, and by then your OK may have gone through.
- **A drop while the OK is being written** waits for that write to end. The plan is closed if nothing was written, and
  else the agent is told that it is approved.
- **A No or words sent while the OK is being written** wait for that write to end too, and are your change if nothing
  was written. If the plan was written, the No is never sent, your words follow the approval as an ordinary message, and
  what you had not sent yet moves to the prompt.
- **While a line is open under a row,** a kept OK is not tried again. Once you close it with nothing sent, the OK is tried
  again within about two seconds.
- **A kept OK is for the plan you saw.** Where another hand changes that plan meanwhile, or a step you were asked about
  now stands otherwise, your OK is dropped. The picker opens again by itself, and only a new OK counts.
- **Other commands.** A check's command stops for your OK, and runs again at the next turn's end. A command you refused
  holds your OK back no longer than until your next message.

#### An OK with no answer

Your OK has one minute to be written, and after that it can never be written later. An answer can still get lost, as on a
busy computer, so frame-loop then looks up what was saved and never guesses.

- **Until the result is known,** OK keeps showing «writing…». The picker looks up that very plan with your answers, by
  itself, as often as it takes.
- **Your OK was written.** The agent is told that you approved the plan, as after any OK. A No you sent meanwhile is not
  sent, and your words follow as an ordinary message.
- **Nothing was written.** Your No or your words go to the agent as your change. If you sent neither, OK says «nothing
  written · timed out», and you can press it again.
- **Not known after 30 more seconds.** The agent is told just that, and to build nothing toward the plan. Words you sent
  go to it then, whole and with that note, while a No still waits.
- **Known after all.** The agent is told the result then, once.
- **A plan you asked to drop meanwhile** is closed only once it is known that nothing was written.
- **When it stays unknown.** If the tool's own files can't be opened, or its record was lost in that very minute, OK stays
  at «writing…» for the rest of that session. A new session starts free of it and reads the plan as it was saved.

#### Changing it

Your change goes back as you wrote it. What you answered stays answered, since asking twice teaches you to answer
without reading.

- <a id="n7"></a>**Your change goes to the agent, and the plan comes back to you.** A line you type under a row changes
  that row, and a line you send at the prompt while the picker is open changes the whole plan. The picker closes while
  the agent answers, and the agent is told it is your change and that nothing of the plan is approved.
- **Your change is sorted too.** It goes to the agent with your request and the sieve, all in one message, so the
  agent can take the whole apart again. While a plan waits closed by esc, each message of yours goes to it so.
- **Asked, never enforced.** The agent is told to sort first and then propose. frame-loop refuses no plan for having
  skipped that.
- **The plan comes back.** The agent proposes it again, and the new plan takes the old one's place in the picker. If
  your message was not about the plan, the same plan opens again unchanged once the agent's turn ends.
- **Withdrawn only at your word.** The agent can withdraw the open plan only at your newest message since it opened,
  where that asks to drop it and holds no paste. A newer message, or an answer in the picker after it, ends that leave.
- **What it goes by.** The agent has to give that message whole, and to say that it asks for this. frame-loop holds it
  to the first, and what your words mean is the agent's reading, so a line in the transcript tells you each time.
- <a id="n8"></a>**A question you answered is not asked again.** When a plan comes back after your change, a row whose
  words and question are unchanged keeps your yes, and one you marked No keeps your no.
- **Laid out again over a plan you approved,** each question of a part you said yes to and each risk you took shows as
  answered. The part the agent's reason is about is asked again, and so are an extra and a part to be asked at the
  end.
- **An answer is one row's.** Where several rows ask the same in the same words, each keeps its own answer, and all are
  asked again where one of them came or went.
- **A close asks under its reason.** Your yes to close a row goes over to a newer close only where the reason has the
  same words.

#### When more than one plan waits

The picker shows one plan at a time.

- **One open, the rest wait.** A plan kept while another is open waits behind it, and opens once that one is approved or
  withdrawn.
- **What takes a place.** Only a plan about the same thing takes a place: the same plan brought back, the same checks
  changed anew, or a close with every row of an older one. A new plan takes the place of another new one too, as neither
  changes a plan you have.
- **While the agent answers your change,** only a proposal about the plan you are changing takes its place, and any other
  waits behind it. A close is about that plan where it names a task or a step of it.
- **A close that can make room opens first.** Where the plans already open keep the one you read from being
  approved, a close that names a row still open in one of them opens in front of it. Your plan waits behind it with your
  answers and your lens ticks.
- **Never over what you are doing.** Such a close waits while you type, while the agent answers your change, while an OK
  waits or is written, and while the picker is closed by esc.
- **What gives way is told.** The older one is dropped with nothing written, and the agent is told so at once. A plan
  closed with nothing written is told to it at your next prompt.
- **What waits keeps up.** Where the plan you approve takes out a row that a waiting close names, the close opens about
  the rows still there. One with none left is closed with nothing written, and the transcript says why.
- **The next plan is yours to read first.** OK builds nothing in the first second after a plan opens in another's place,
  so a key you meant for the one before never approves it. Where a close opened first, y answers nothing in that second
  either.
- **Two windows of one project** have a picker each, and neither knows the plan in the other. After an approval in one,
  OK in the other may write nothing and show the same plan again, as you left it, and the next OK builds it.
- **Each project has its own picker.** Where the session moves to another project, the plans that wait stay with the one
  they are for, with your answers, and open again as it comes back. The band says meanwhile where a plan waits.

---

### When the check finds a mismatch

When a check at a turn's end finds that a row does not hold, the agent may propose the plan again with a reason. The
reason says what the check found, and the row or part it is about, and the picker shows it above the rows, under
«Why it is back».

- <a id="n9"></a>**A mismatch is settled by you, never waved through by the agent.** The agent can fix the work or bring
  the plan back to you, and only your approval closes a task the work did not bear out. A task closed by you is counted
  as closed by you, never as passed.
- **Reframed, or kept.** A plan proposed again keeps the task exactly as it stands, or reframes it, which lays its rows
  out anew. A reframe replaces what it lays out again, and leaves the rest of the plan as it stands.
- **A step laid out again without its task** stands under that task as you approved it.
- **A check changed for a command.** Where a command of the plan is at fault, or a command can show a row the review
  answers for, the agent sends `amend`. It names each check, a reason and the new command, for one row or for several.
- **What you are asked.** Each change is a row in Decide with a question of its own. Under it stand how the row is
  checked now and what that gave, the reason, and the new command.
- **A review ends only where the change says so.** A command sent for a row the review answers for, without that word,
  goes back to the agent before any picker opens. Where it says so, your question names it: «End the review of this
  row, and check it by the command alone?»
- **Once you approve,** the row's step stays done where it was reviewed, and its other rows keep their answers. The new
  command runs at the next turn's end, and a step with no review kept needs its done again.
- **Where its plan changed meanwhile.** OK then writes nothing: the change is built again on the plan as it stands, and
  the picker asks you anew. Where one of its checks is not the one you were shown, the whole change is dropped and told.

#### Where you think the reviewer is wrong

A no is one model's reading of the change, and it can be wrong. Tell the agent in your own words what you want, and it
brings the plan back for your yes.

- **To take the work as it is,** ask for the row to be closed, as «close the export row as it stands». The picker asks
  you once, and it is counted as closed by you.
- **To have it shown by a run,** ask for a command in place of the review, as «show that row by a command». Your yes
  ends the review of that row, which then passes where the command ends well.
- **To ask it another way,** ask for the row in other words. It is a new row then, and is reviewed at its piece's next
  done.
- **Asking again changes nothing.** An answer stands for as long as the piece's work does. So another reviewer you pick
  reads the piece only once that work has changed.

#### Closed as it stands

What you close is settled by your word, and no check ever says that it passed.

- **Kept as it stands.** The picker then asks you «The check found: …. Keep this row as it stands, closed by you?», and
  approving closes that task as dismissed by you.
- **Closed from the reason alone.** To close tasks or extras as they stand, the agent sends a title and a reason whose
  `about` names them, with no items. frame-loop asks «Keep this row as it stands, closed by you?» of each, leaves one
  that passed as it is, and writes only those closed by you.
- **One row of a step, closed.** The reason alone may also name one row of a step, as one the reviewer said no to and
  you take as it stands. Closed by you, it is never reviewed again, its step stands by its other rows, and nothing in
  the frame file changes.
- **Told as your answer.** Once you approve a close, the agent reads «I answered in the picker» with each row and what
  became of it, «closed» or «accepted without a review». Nothing was planned, so no line says that a plan was approved.
- **A piece closed whole.** The reason alone may also name a piece by its step's words, whatever checks it, as one set
  aside before its commands ran. Closed by you, its commands run no more, and its task no longer waits for it.
- **Risks alone.** Each piece whose parts are all risks you take, with no command of its own, is closed by you as a
  risk as you approve the plan.
- **Closed stays closed.** A row you closed stays so when its code changes later, and no review reads it. Where the
  change opens its step's other rows again, those are asked again without it.
- **Closed beside a command.** Where you closed every row of a step that a command holds too, the step stands
  while it holds. After such a change it runs again as the plan ends.
- **Work under closed tasks.** Once you close every task a piece serves, the piece stays closed too, and no edit opens
  it. Neither its commands nor a review run, the agent is told no more of it, and what they last gave keeps no plan from
  finishing.

#### A piece too large to review

A review is sent at most 256 KB of a piece's code change, and the agent is told so before it lays out a plan. A larger
piece is not sent and stays open, since asking again would change nothing. You settle it in the picker, in one of two
ways:

- **Split it.** The agent proposes smaller pieces in its place, and the picker asks «Split «…» into smaller steps, as it
  is too large to review?». Once you approve, the large piece leaves, and the agent makes each new one's edits under it,
  to be reviewed on its own.
- **Accept it without a review.** The picker asks «Accept this as it stands, without a review?», which suits a change
  such as a lockfile. On your yes the piece reads "not reviewed", never passed, and its plan can finish.

Either way all the plan's changes together may still come to more than one review is sent. Its tasks then read "not
reviewed" as the plan ends, and the picker asks you about each (see
[checking](checking.md#each-task-in-the-words-you-approved)).

#### What a split leaves to be read

A split takes the large piece out of the plan, but no review has read its code yet. So its task stays open while any
line it put in or took out was read by no review, even where each smaller piece passed.

- **What you see.** The task's row says how much and where, as «180 lines of a split step, read by no review ·
  north.py:1-90». A file over 2 MB is named whole, as its lines are not told apart.
- **What the agent does.** It undoes those edits and makes them again under the smaller pieces, so each piece's review
  is given its own part. The task can pass once every such line was read.
- **What is not counted.** A line you or another piece wrote is none of them, and no smaller piece's review is shown it
  as that piece's change.
- **By commands alone.** A smaller piece that only commands check is never reviewed, here either. Once it has made its
  part again, its commands stand for that part.
- **Without a review.** Where that code needs none, close the task as it stands (see
  [closed as it stands](#closed-as-it-stands)).

---

### Plans approved elsewhere

A plan in the frame file that no approval on this machine holds waits apart, so it never gets in the way of yours.

- **What it is.** A plan approved with frame-loop in another agent, through a folder of its own, or one another hand
  wrote into the file.
- **How it waits.** It is not counted, checked or finished, and keeps nothing open. The turn's end says so once, as
  «frame-loop: .frame/frame.json · 1 plan approved elsewhere · waiting · not checked here».
- **Taken on in one press.** Ask the agent to take it on: the picker shows the plan as it stands, and one press makes
  it yours here, with nothing in the file changed. Its work is then carried, done and checked as any plan's.
- **It counts as open once you take it on.** Where as many plans are open as may be, OK builds nothing until one of them
  ends.
- **What a review looks for** is yours to tick there, as for any plan.
- **A reviewer asked once per step** needs your yes, since nobody here knows what it was sent elsewhere. A no leaves it
  out, and takes the plan on all the same.
- **Only as you saw it.** Where the plan changed in the file after the picker showed it, your press approves nothing.
  The picker then shows the plan as it stands now, for you to press again.

---

### Older frames

A frame file an older release wrote is never read as this release's, and never stops you.

- <a id="n10"></a>**A frame from a release before 0.3 is never read, and never written over.** Its form means other
  things now, and reading it as this release's would misread your old ticks. A `.frame/frame.json` of version 1 is
  left out with a sentence saying so.
- **Kept beside your first plan.** Approving your first plan keeps the old file as `.frame/frame-before-0.3.json`, with
  a number added where that name is taken, and writes the plan in its place. One line says where it went.
- **Any other frame left out stays.** A frame file that is not JSON, or of a form no release wrote, is a fault to mend.
  No plan is written over it until you mend it or move it aside.
- **The line at fault.** Where the file is no JSON, or Git left it in a merge conflict, the sentence names the line and
  what settles it: «merge conflict at line 12, to settle with both sides kept».
- **0.2.1's folder.** Its `.frame-loop/` folder is never read, and you can remove it.
- **Approvals kept in an older form.** Approvals and a switch an earlier release kept in a form this one does not read
  start afresh, with the check off, and one line says so. Turn the check on with `/frame-loop on`, and ask for the
  plan again.
