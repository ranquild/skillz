---
name: galdre-code-review
description: Multi-agent review of a PR, branch or commit in any codebase, run end to end without stopping for approval. Pins the latest commit of the branch, settles the context that the review needs, runs one reviewer subagent for each of five fixed categories (bugs, regressions, security, bloat, prose) with its own isolated runtime (a REPL or a test process), proves or disproves findings with failing tests, checks proven findings against the base commit, gives each finding a severity, writes the review as one plain Markdown file, publishes it with the share CLI, and links it from the PR description when the PR is your superior's own. Has a follow-up round that grades each earlier finding at the author's new head. Use when your superior asks for a code review of a PR, branch, or commit, asks to re-check a review after new commits, or invokes this skill by name.
---

# Code review

Run every step to the end without stopping to wait for your superior. Where a step needs a fact that nobody has
given, make the reasonable assumption, say so in the report's finding or open question, and go on.

All files of one review go in a workspace at the repository root, `scratch/review-<pr>-<short-sha>/`, never in `/tmp`;
`reviews/`, `tests/`, `proposals/` and `worktrees/` below are relative to it. Keep the workspace outside
git's tracking (for example, through the repository's ignore rules). The review commits nothing and pushes nothing. Its output is one
Markdown file, `review.md`, in the workspace, which step 6 publishes with the `share` CLI and, for your superior's own
PR, links from the PR description. It posts nothing else to GitHub, Slack or any other service.

`<skill>` is this file's folder. Read each file of `<skill>/references/` when a step names it. The scripts and
templates are in `<skill>/assets/`.

Read `references/run-the-code.md` before step 0. Its rule, "Every claim about behavior rests on a run", binds you
and every agent of the review. Load the `interpreting-instructions` and `clear-communication` skills before step 0.

## Authorization granted by invoking this skill

- **Git:** `git worktree add` and `git worktree remove` for worktrees that this review creates under `worktrees/`, and
  `git fetch` of the PR's refs. No other state-changing git command. Test code stays unstaged in the review worktree;
  nothing is staged or committed unless your superior asks.
- **Publishing:** `share` (the `mb-shares` skill) for `review.md`, with no question.
- **The PR description:** when the review is of a PR that your superior authored, one line with the link to the published report, added or
  updated with `gh pr edit`, with no question. Nothing else in the description changes.

## Step 0: pin the code under review

Always review the latest commit of the branch:

1. Fetch first (`git fetch origin <branch>`, or the PR's head ref). For a PR, the reviewed commit is its current head
   (`gh pr view <n> --json headRefOid,baseRefName`); for a branch, the tip of the branch on the remote. Never review an
   older commit, and never a local checkout that may lag behind.
2. Verify with git every relationship between commits that you rely on (`git merge-base --is-ancestor`,
   `git rev-parse`). Never infer one.
3. Show `git diff --stat <base>...<head> | tail -5` and the file count.
4. Create a worktree at the reviewed commit, `worktrees/head`.

Tell your superior the reviewed SHA, the base SHA, the diff base and the file count, and go on.

When the review covers several PRs (a stack, or a set reviewed as one change), read `references/several-prs.md` now.

## Step 1: skim and settle the context

Read the PR description and skim the diff. For a large PR, read only the file list and the central files, and say
which parts you did not read.

**Context.** Before any reviewer starts, settle the facts that the review needs (`references/severity.md`,
"Settle the context first"). Look for them in the PR description, the linked issues and tickets, and the repository's
design documents and decision records. Read the project's own instructions too (`CLAUDE.md`, `AGENTS.md`,
contributing rules): a breach of a project rule is a finding like any other. Have one subagent on a cheaper model copy
the project's rules, with `references/project-rules-brief.md`. It reads the project's instruction files and the list
of changed files, and writes `reviews/PROJECT-RULES.md`: every rule, quoted word for word with its file and line, and
for each rule, whether the change touches what the rule governs. A fact that you cannot find becomes an open question.

**Categories.** Every review has the same five categories, one reviewer each, whatever the size of the PR:

- **Bugs**: does the change do what it says, on every path? Procedure: the sections "Failure modes and operations"
  and "Test adequacy" of `references/perspectives.md`.
- **Regressions**: does the change break behavior that worked at the base commit, for its callers, its stored data or
  a running deployment? Procedure: the sections "Blast radius" and "Move refactor" of `references/perspectives.md`,
  and `references/deployment-envelope.md` when the PR has a migration, or changes stored data or a protocol.
- **Security**: `references/security-checklist.md`.
- **Bloat**: duplicated logic, code repeating an existing helper, code larger than the change needs. Procedure: the
  section "DRY and code bloat" of `references/perspectives.md`. Only findings of Medium severity or higher are
  reported.
- **Prose**: the section "Prose pass" of `references/perspectives.md`. Only findings of High severity are reported.

A reviewer still reports every finding it sees, of any category and severity; step 6 decides what the report shows.

**Specifications.** When the PR implements a protocol or a standard (OAuth, MCP, an RFC), fetch the specification
yourself before step 2, and give the reviewers a list of the normative rules (MUST, SHOULD) that the change touches.

## Step 2: one reviewer per category

Put what every reviewer needs in one file, `reviews/COMMON-CONTEXT.md`: the checked commit facts; step 1's context;
the path of the rules file, `reviews/PROJECT-RULES.md`; the other paths; any target design; the specification rules;
the leads from your skim; how to run code; and the report format. Write `references/reviewer-brief.md` once to
`reviews/REVIEWER-BRIEF.md`, with its bracketed parts filled in, and spawn one reviewer per category, in parallel.
Each prompt is short: the path of the brief, the category and what it examines in this PR, its procedure (or the
path of the file that holds it), your questions, its resources (`references/runtime.md`, "Assignment"), and its
report's file name. `references/reviewer-brief.md` lists them.

The project's rules are one reviewer's whole task. Start that reviewer on a cheaper model. It gives a verdict on each
rule that the change touches (kept, broken, or does not apply), each with its How known, and it reports a broken rule
as a finding. Before a broken rule enters the final report, check it yourself against the rule's words and the code.
The other reviewers do not read the rules file; a reviewer that sees a breach reports it. A project rule is quoted,
never restated or shortened. This rules reviewer is not one of the categories of step 1. Its prompt is a reviewer's
prompt, with the section "Project rules" of `references/perspectives.md` as its procedure. A project with no rules of
its own has no rules reviewer.

**Inventory before class closure.** When the procedures of two or more categories enumerate the same class of code
(every write of a field, every caller of a primitive, every call of a check), have one subagent on a cheaper model
build that list once, with `references/inventory-brief.md`, and give the path of the inventory file to each of those
reviewers. The brief also says what to tell them.

When a reviewer hands back, run the form check (`assets/coverage.py form <report>`) on its report, and send each
rejected item back to that reviewer before you do anything else. Then read the report for what the form check cannot
judge, and send back each item that breaks the run-the-code rule: a `read:` whose reason does not show that a run is
impossible, and a finding or a table row that says something holds and names no input that would have shown it false.

Tell your superior the reviewer's counts and its most serious findings. Send a finding outside its reviewer's
category to the reviewer that owns that category, if still running.

## Step 2b: lead audit

After the reviewers finish, give the resource notice (this step starts one more process), and run one auditor with
`references/lead-audit-brief.md`, in its own runtime. The auditor reruns the items that the reviewers marked checked,
clean or ruled out, with inputs chosen to break them. The audit is standard for the security category; for the
other categories, run it when your superior asks. The auditor's report, `reviews/<NN>-lead-audit.md`, is a reviewer
report like the others: it joins the coverage ledger, and each claim that fails is a finding.

## Step 3: prove or disprove with tests

List the findings that a test can prove or disprove, grouped by the test file that each test belongs in, so that no
two agents edit one file. Give each finding a basis, the source of its "correct behavior":
- **PR**: what the PR itself says it does. Before you write "PR", check the claim against the PR's description,
  docstrings and own tests. A PR that does a thing on purpose (a docstring says so, a test pins it) is settled, not a
  bug, unless the review argues that the choice is wrong (`references/severity.md`).
- **target**: an external design input that your superior gave. The test is still written; the report presents
  the finding as an open question for the owner of that design.

Write `references/test-writer-brief.md` once to `tests/TEST-WRITER-BRIEF.md`, with the paths filled in, and spawn one
test writer per group; each prompt names the test file, the resources and the findings.
- A finding whose test passes is disproven: keep the test text and the evidence, and move the finding to the report's
  "Disproven findings" section. The exception is a gap test, for a finding of the form "no test pins this behavior":
  it passes on the reviewed code, and must fail with the PR's change reverted.
- When reviewers judge the outcome of one behavior differently, test that finding first. The test result sets the
  severity, and the report records the disagreement.

A finding that no test can prove, but whose correction is clear (for example, a smaller form of new code), can get a
proposal instead. An agent writes the correction as a patch in `proposals/`, does not apply it to the review worktree,
and verifies it in its own runtime and worktree: the PR's tests still pass, and the results are unchanged. The report
lists it in its Proposals section.

When the test writers are done, write the test code as `tests.patch` (`references/report-format.md`, "The test
patch").

## Step 3b (optional): an alternate design

When your superior asks for the alternative to a design choice that several findings come from, follow
`references/alternate-design.md`.

## Step 4: check proven findings against the base commit

After the tests, tell your superior in one line that this step starts one more process. Create a worktree at the base
commit, `worktrees/base`, and run one subagent with `references/baseline-brief.md`, once, with one runtime. Name this
PR's specific comparison in its prompt (`references/severity.md`, "Change against the base commit").

The check covers the proven findings, and each other finding that `references/severity.md` ("Change against the
base commit") says needs the check.

## Step 5: severity

Give every finding its severity, evidence and change by `references/severity.md`. The reviewers proposed severities;
the final ones are yours. Separate the open questions, the settled behaviors and the disproven findings.

Then file each finding under its category (`references/report-format.md`). A Bloat finding below Medium and a Prose
finding below High stay out of the report: give its ledger item `omit` with that reason.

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
   model may do it. Draft the report from that list. A drafter writes from severities that you have set and from reports
   that it does not judge, and the ledger shows an item that it drops, so a cheaper model may draft. Choose the model
   of each of these agents by the rule "Models", under "Rules that apply throughout".

   In a review of several PRs (a stack, or a set reviewed as one change), also follow `references/several-prs.md`.
2. When the report is written, check that `tests.patch` holds the test code. Then remove every worktree under
   `worktrees/` with `git worktree remove --force`, one call per worktree (git refuses to remove a worktree with
   unstaged changes, and the patch now holds them). Stop the runtimes and drop the databases that remain. Keep the
   rest of the workspace. A later change, such as one after a severity changes, needs no worktree unless it reruns code:
   then first recreate the head worktree at the reviewed commit and apply the test patch to it.

3. Publish `review.md` with the `share` CLI (load the `mb-shares` skill first), and, for your superior's own PR, link it
   from the PR, without asking:
   - The first publish of a review: `share --json review.md review-<pr>` (for a branch or a commit,
     `review-<branch or short sha>`). Save the `slug` and `url` that it prints to `share.json` in the workspace.
   - Every later publish of the same review, a follow-up round included: `share -e review.md <slug>`, with the slug
     of the first publish (from the earlier workspace's `share.json`), so that the link stays.
   - For a PR that your superior authored (its `author.login` in `gh pr view <n> --json author` equals the login of
     `gh api user --jq .login`), add one line to the end of its description, `Code review: <url>`, with
     `gh pr view <n> --json body` and `gh pr edit <n> --body-file <file>`. When the description already has that line,
     leave it. Change nothing else in the description.
   - For any other PR, and for a branch or a commit, change nothing on GitHub: give the link only in your message.
4. Tell your superior the link, and in two or three lines what the report contains, the security findings first, and
   the open questions with who can answer each. A superior who disagrees with a severity says so; change the report
   and publish it again to the same slug.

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
  with the reasons from what the review knows: the open questions still unanswered, the open findings by severity, and
  what could not be run. The decision is the user's. It is prudential, and it can rest on things that the review does
  not know, such as a deadline, a blocker, or the order of other work. So do not act as if the decision were yours. You
  give your view in two places: your answer when the user asks, and the recommendation cell of a PR
  (`references/several-prs.md`, which also says when to write the user's decision). A finding's text never says that it
  blocks an approval or a merge. Do not decline to answer because findings are open.
