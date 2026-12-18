---
name: galdre-code-review
description: Interactive, multi-agent review of a PR, branch or commit in any codebase. Skims the change, settles the context that the ratings need, agrees review perspectives with your superior (security, a prose pass, and DRY and code bloat are always included), runs one reviewer subagent per perspective with its own isolated runtime (a REPL or a test process), proves or disproves findings with failing tests, checks proven findings against the base commit, rates each finding on five axes of fact (consequence, how it is reached, fix, evidence, change against the base commit) from three of which a script computes a suggested priority, and writes the review as one plain Markdown file. Has a follow-up round that grades each earlier finding at the author's new head. Use when your superior asks for a code review of a PR, branch, or commit and wants the full process, asks to re-check a review after new commits, or invokes this skill by name.
---

# Code review

Stop at every **Checkpoint** and wait for your superior. Never treat your own proposal as your superior's decision.

All files of one review go in a workspace at the repository root, `scratch/review-<pr>-<short-sha>/`, never in `/tmp`;
`reviews/`, `tests/`, `proposals/` and `worktrees/` below are relative to it. Keep the workspace outside
git's tracking (for example, through the repository's ignore rules). The review commits nothing, pushes nothing, and
posts nothing to GitHub, Slack or any other service. Its output is one Markdown file, `review.md`, in the workspace.

`<skill>` is this file's folder. Read each file of `<skill>/references/` when a step names it. The scripts and
templates are in `<skill>/assets/`.

Read `references/run-the-code.md` before step 0. Its rule, "Every claim about behavior rests on a run", binds you
and every agent of the review. Load the `interpreting-instructions` and `clear-communication` skills before step 0.

## Authorization granted by invoking this skill

- **Git:** `git worktree add` and `git worktree remove` for worktrees that this review creates under `worktrees/`, and
  `git fetch` of the PR's refs. No other state-changing git command. Test code stays unstaged in the review worktree;
  nothing is staged or committed unless your superior asks.

## Step 0: pin the code under review

First, ask your superior where the project records the context that a review needs (decision logs, tickets in the
project's tracker, architecture decision records, design documents), and how to reach each of these sources of
context. Pin the code while you wait for the answer:

1. Find the PR's head and base commits (`gh pr view <n> --json headRefOid,baseRefName,mergeCommit`).
2. Verify with git every relationship between commits that you rely on (`git merge-base --is-ancestor`,
   `git rev-parse`). Never infer one.
3. Show `git diff --stat <base>...<head> | tail -5` and the file count.
4. Create a worktree at the reviewed commit, `worktrees/head`.

Tell your superior the reviewed SHA (the one that the final report names), the base SHA, the diff base and the
file count. Do not wait for a confirmation of these facts.

When the review covers several PRs (a stack, or a set reviewed as one change), read `references/several-prs.md` now.

Before step 1, wait for the answer about the sources of context.

## Step 1: skim and propose perspectives

Read the PR description and skim the diff. For a large PR, read only the file list and the central files, and say
which parts you did not read.

**Context.** Before any reviewer starts, settle the facts that the ratings need (`references/classification.md`,
"Settle the context first"). Read what bears on the change in the sources of context that your superior named at
step 0. Read the project's own instructions too (`CLAUDE.md`, `AGENTS.md`, contributing rules): a breach of a project
rule is a finding like any other. Have one subagent on a cheaper model copy the project's rules, with
`references/project-rules-brief.md`. It reads the project's instruction files and the list of changed files, and
writes `reviews/PROJECT-RULES.md`: every rule, quoted word for word with its file and line, and for each rule, whether
the change touches what the rule governs. At the checkpoint below, ask your superior for each fact that neither the
sources of context nor the repository gives.

**Perspectives.** Propose a list scaled to the PR (a small PR needs few), with one line on what each perspective
examines. **Always include `security`, `prose pass`, and `DRY and code bloat`** (duplicated logic, code repeating an
existing helper, code larger than the change needs). Further candidates:
- **Failure modes and operations**, when the PR writes state in more than one step, calls other services, or runs on
  more than one node.
- **Blast radius**, when the PR changes a shared function, a shared shape, or a stored format.
- **Test adequacy**, when the PR adds or changes tests: do its own tests fail with the change reverted?
- **Move refactor**, when the PR moves code between files or modules.
- **Against a target design**, when your superior brings someone else's statement of how the change should work. Save
  it verbatim in the workspace (`<topic>-target.md`), and give it to the reviewers as input, not as settled fact.
- **Architectural simplicity** ("Simple Made Easy": concepts intertwined that could be separate, concepts defined in
  more than one place, stored state that could be derived). The reviewer writes the PR's model formally, with its
  inputs and case counts.
- **Deployment envelope** (upgrade, downgrade, rolling deploy), when the PR has a migration, or changes stored data or
  a protocol.

A perspective's procedure goes into its reviewer's prompt at step 2: the path of `references/security-checklist.md` or
`references/deployment-envelope.md`, or, for the prose pass, DRY and code bloat, failure modes, blast radius, test
adequacy and move refactor, its section of `references/perspectives.md`, copied.

**Specifications.** When the PR implements a protocol or a standard (OAuth, MCP, an RFC), fetch the specification
yourself before step 2, and give the reviewers a list of the normative rules (MUST, SHOULD) that the change touches.

**Checkpoint:** give your superior the context found, your questions about the context not found, the list of
perspectives, and how many processes step 2 will start ("Resources" below). Your superior edits the list. Start no
reviewer until your superior approves it.

## Step 2: one reviewer per perspective

Put what every reviewer needs in one file, `reviews/COMMON-CONTEXT.md`: the checked commit facts; step 1's context;
the path of the rules file, `reviews/PROJECT-RULES.md`; the other paths; any target design; the specification rules;
the leads from your skim; how to run code; and the report format. Write `references/reviewer-brief.md` once to
`reviews/REVIEWER-BRIEF.md`, with its bracketed parts filled in, and spawn one reviewer per perspective, in parallel.
Each prompt is short: the path of the brief, the perspective and what it examines in this PR, its procedure (or the
path of the file that holds it), your questions, its resources (`references/runtime.md`, "Assignment"), and its
report's file name. `references/reviewer-brief.md` lists them.

The project's rules are one reviewer's whole task. Start that reviewer on a cheaper model. It gives a verdict on each
rule that the change touches (kept, broken, or does not apply), each with its How known, and it reports a broken rule
as a finding. Before a broken rule enters the final report, check it yourself against the rule's words and the code.
The other reviewers do not read the rules file; a reviewer that sees a breach reports it. A project rule is quoted,
never restated or shortened. This rules reviewer is not one of the perspectives of step 1. Its prompt is a reviewer's
prompt, with the section "Project rules" of `references/perspectives.md` as its procedure. A project with no rules of
its own has no rules reviewer.

**Inventory before class closure.** When the procedures of two or more perspectives enumerate the same class of code
(every write of a field, every caller of a primitive, every call of a check), have one subagent on a cheaper model
build that list once, with `references/inventory-brief.md`, and give the path of the inventory file to each of those
reviewers. The brief also says what to tell them.

When a reviewer hands back, run the form check (`assets/coverage.py form <report>`) on its report, and send each
rejected item back to that reviewer before you do anything else. Then read the report for what the form check cannot
judge, and send back each item that breaks the run-the-code rule: a `read:` whose reason does not show that a run is
impossible, and a finding or a table row that says something holds and names no input that would have shown it false.

Tell your superior the reviewer's counts and its most serious findings. Send a finding outside its reviewer's
perspective to the reviewer that owns that perspective, if still running.

## Step 2b: lead audit

After the reviewers finish, give the resource notice (this step starts one more process), and run one auditor with
`references/lead-audit-brief.md`, in its own runtime. The auditor reruns the items that the reviewers marked checked,
clean or ruled out, with inputs chosen to break them. The audit is standard for the security perspective; for the
other perspectives, run it when your superior asks. The auditor's report, `reviews/<NN>-lead-audit.md`, is a reviewer
report like the others: it joins the coverage ledger, and each claim that fails is a finding.

## Step 3: prove or disprove with tests

List the findings that a test can prove or disprove, grouped by the test file that each test belongs in, so that no
two agents edit one file. Give each finding a basis, the source of its "correct behavior":
- **PR**: what the PR itself says it does. Before you write "PR", check the claim against the PR's description,
  docstrings and own tests. A PR that does a thing on purpose (a docstring says so, a test pins it) is Settled, not a
  bug, unless the review argues that the choice is wrong (`references/classification.md`).
- **target**: an external design input, such as step 1's target design. The test is still written; the report presents
  the finding as an Open Question for the owner of that design.

**Checkpoint:** show your superior the grouping, the file ownership, each finding's basis, and how many processes the
test writers will start.

Write `references/test-writer-brief.md` once to `tests/TEST-WRITER-BRIEF.md`, with the paths filled in, and spawn one
test writer per group; each prompt names the test file, the resources and the findings.
- A finding whose test passes is disproven: keep the test text and the evidence, and move the finding to the report's
  "Disproven findings" section. The exception is a gap test, for a finding of the form "no test pins this behavior":
  it passes on the reviewed code, and must fail with the PR's change reverted.
- When reviewers rate the Consequence of one behavior at different levels, test that finding first. The test result
  sets the Consequence, and the report records the disagreement.

A finding that no test can prove, but whose correction is clear (for example, a smaller form of new code), can get a
proposal instead. An agent writes the correction as a patch in `proposals/`, does not apply it to the review worktree,
and verifies it in its own runtime and worktree: the PR's tests still pass, and the results are unchanged. The report
lists it in its Proposals section.

When the test writers are done, write the test code as `tests.patch` (`references/report-format.md`, "The test
patch").

## Step 3b (optional): an alternate design

When several findings come from one design choice, and your superior wants the alternative worked out, follow
`references/alternate-design.md`.

## Step 4: check proven findings against the base commit

After the tests, tell your superior in one line that this step starts one more process. Create a worktree at the base
commit, `worktrees/base`, and run one subagent with `references/baseline-brief.md`, once, with one runtime. Name this
PR's specific comparison in its prompt (`references/classification.md`, "Evidence and Change").

The check covers the proven findings, and each other finding that `references/classification.md` ("Evidence and
Change") says needs the check before it gets a class. The same section says how each finding then gets its Change.

## Step 5: rate

Rate every finding by `references/axes.md` and `references/classification.md`. The reviewers proposed levels; the final
ratings are yours. For each ordinary finding, as `references/classification.md` defines it ("Evidence and Change"),
write the sentence and level of Consequence, Reached and Fix, the Evidence (from step 3), and the Change. Mark the Open
Questions, the Settled behaviors and, in a review of several PRs merged together, the Merge Order findings
(`references/several-prs.md`). Write no priority: `assets/ratings.py` computes it.

Ask your superior nothing about ratings in this step: you ask at step 6's checkpoint, when the report is written.

## Step 6: the report

`references/report-format.md` defines `review.md`. Follow it exactly.

1. Write `review.md`. Place every item of every reviewer report with the coverage ledger (`references/coverage.md`):
   run `python3 <skill>/assets/coverage.py init <workspace>`, give each item its disposition in `coverage.json`, and
   repeat `python3 <skill>/assets/coverage.py check <workspace>` until it prints `complete`. When the check names an
   item with no How known, a run whose evidence file is missing, or a read without a reason, send the item back to its
   reviewer; do not write its How known yourself.

   You may give the placing of ledger items to helper agents, and the drafting of the report to agents when you
   cannot draft it yourself. When the reviewers' reports are more than you can hold, have one agent merge them first
   into a list of distinct entries. Each entry states one thing, names every item of the reports that says it, and
   records where the reports disagree. The merge can be checked (every item stands in exactly one entry), so a cheaper
   model may do it. Draft the report from that list. A drafter writes from ratings that you have set and from reports
   that it does not judge, and the ledger shows an item that it drops, so a cheaper model may draft. Choose the model
   of each of these agents by the rule "Models", under "Rules that apply throughout".

   In a review of several PRs (a stack, or a set reviewed as one change), also follow `references/several-prs.md`.
2. Open each group section with a short paragraph that names the patterns its findings share.
3. Write Section 1.4, the method (`references/report-format.md`, "The method").
4. Run `python3 <skill>/assets/ratings.py <workspace>/review.md --purpose <feature|fix|refactor>` (add
   `--rules <file>` when your superior changed the priority rules). It checks the rating bullets and writes the
   ratings block. When it refuses a finding, fix the finding; do not weaken the check.
5. When the report is written, check that `tests.patch` holds the test code. Then remove every worktree under
   `worktrees/` with `git worktree remove --force`, one call per worktree (git refuses to remove a worktree with
   unstaged changes, and the patch now holds them). Stop the runtimes and drop the databases that remain. Keep the
   rest of the workspace. A later change, such as one after a rating changes, needs no worktree unless it reruns code:
   then first recreate the head worktree at the reviewed commit and apply the test patch to it.

**Checkpoint:** give your superior the path of `review.md`, and say what it contains, including any security findings.
In the same message, ask about the ratings (`references/classification.md`, "Showing the ratings to your superior").
When your superior answers, change the report and run `ratings.py` again.

## Follow-up round

When the author pushes new commits after a review, run `references/follow-up-round.md`.

## Rules that apply throughout

- **Report every bug that the review finds**, including one that existed before the PR.
- **Run the code** (`references/run-the-code.md`). Engine, driver, isolation and permission code is run against the
  real engine (`references/runtime.md`, "Run the code"). A claim that could not be run says why, and has the Evidence
  `Code reading` (in a follow-up round, the grade UNVERIFIABLE). Write in the report that the claim was not run, and
  tell your superior.
- **Resources.** Load the `machine-resources` skill before you start agents that run code, and before each batch compute
  the budget that it defines, the number of runtimes that may run at once, never more than 6. Measure the available
  memory (`memory_pressure` on macOS, `free -g` on Linux) and list the processes already running (for JVM runtimes,
  `pgrep -x java`); their memory is already out of the available memory, so do not subtract it twice. Start at most that
  many, and each of the rest when an earlier one has torn down. Agents that only read code do not count.
- **The resource notice.** Before each batch, tell your superior the numbers: the available memory, the reserve, the
  cap, the budget, how many agents start now and how many wait, and the processes already running, naming any that
  another review started. When your superior asks for fewer at once, start the agents in smaller batches.
- **Models.** Name a model on every agent that you start. Unless your superior said otherwise, an agent that judges
  (e.g., a reviewer, the lead auditor) should tend toward stronger models, but for some tasks that may be a waste.
- **Batch independent tool calls.** Every turn re-reads your whole context. Put calls that do not need each other's
  results in one turn: several reports read together, several agents started together, a file write and an unrelated
  read.
- **Worktrees.** You create every worktree, under `worktrees/`, and name it in the prompt of the agent that uses it.
  An agent that must edit production code or run another build gets its own worktree. An edit that exists only in an
  agent's runtime, such as a REPL redefinition, needs none.
- **Processes.** Never stop a process that this review did not start. Stop one that it started as
  `references/runtime.md` says: confirm the pid with `ps` in one tool call, then one plain `kill <pid>` in another,
  with no chain, pipe, `pkill`, `killall` or `xargs kill`.
- **Checked facts.** Every subagent prompt states the reviewed SHA as a checked fact. If a premise that you gave to
  subagents proves wrong, tell your superior at once and send every affected agent a correction.
- **Two skills.** You and every subagent of the review load the `interpreting-instructions` and `clear-communication`
  skills before anything else, except three kinds of subagent that only copy, list or scan, which load only
  `interpreting-instructions`: the inventory agent, the agent that copies the project's rules, and a helper that places
  ledger items. Each brief of `references/` begins with the
  instruction to load its agent's skills, and a prompt that you write without a brief begins with it too.
- **Reports.** Save every subagent report to a file, in full, before you summarize it. A summary never replaces the
  report.
- **Plain words.** No metaphors, no undefined shorthand labels, no bare internal ids in messages to your superior.
- **When the user asks whether the change is ready to approve**, answer the question. Say yes or no, as your own view,
  with the reasons from what the review knows: the Open Questions still unanswered, the open findings by priority, and
  what could not be run. The decision is the user's. It is prudential, and it can rest on things that the review does
  not know, such as a deadline, a blocker, or the order of other work. So do not act as if the decision were yours. You
  give your view in two places: your answer when the user asks, and the recommendation cell of a PR
  (`references/several-prs.md`, which also says when to write the user's decision). A finding's text never says that it
  blocks an approval or a merge. Do not decline to answer because findings are open.
