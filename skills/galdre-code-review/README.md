# galdre-code-review

A Claude Code skill for an interactive, multi-agent review of a PR, a branch or a commit, in any codebase. The prefix
in its name keeps it apart from Claude Code's built-in `/code-review` command.

## What it does

1. Pins the latest commit of the branch and the base commit.
2. Settles the context that the review needs. The categories are always the same: bugs, regressions, security,
   bloat (reported from Medium severity) and prose (reported at High severity only).
3. Runs one reviewer per category, each with its own isolated runtime. When the project has rules of its own, one
   more reviewer judges the change against them.
4. Proves or disproves findings with failing tests, and checks the proven findings against the base commit.
5. Gives each finding a severity (High, Medium or Low), its evidence, and whether the problem is new or existed at
   the base commit.
6. Writes the review as one plain Markdown file, `review.md`, in the review's workspace, with the findings by
   severity.

A follow-up round grades each earlier finding at the author's new head.

The review commits nothing and pushes nothing. It publishes `review.md` with the `share` CLI. On your own PR it adds the
link to the PR description; otherwise it only gives you the link.

## What it needs

- Claude Code with subagents, `git`, and `python3`. `gh` for a PR on GitHub. The `share` CLI and the `mb-shares`
  skill (https://app.shares.metabase.fyi/_token) for publishing.
- For code that is run against a database engine, a container runtime.
- These skills, installed beside it: `clear-communication`, `writing-tests`, `docstrings`, `chokepoint-audit`,
  `abstraction-discovery`, `machine-resources`, `interpreting-instructions`,
  and, for a Clojure project, `clojure-nrepl`.

## Install

Link the folder into the skills folder of Claude Code:

```bash
ln -s <repository>/skills/galdre-code-review ~/.claude/skills/galdre-code-review
```

Invoke it by asking Claude Code for a code review of a PR, or with `/galdre-code-review`.

## Contents

- `SKILL.md`: the process, its checkpoints, and what invoking it authorizes.
- `references/`: the briefs for the reviewer, the project-rules agent, the inventory agent, the lead auditor, the test
  writer and the base-commit check; the procedures of the categories; the severity of findings; the follow-up round;
  the report format; the coverage ledger; runtime isolation. Each is read when a step of `SKILL.md` names it, except:
  - `run-the-code.md`, the rule that every claim about behavior rests on a run: the coordinator reads it at the
    start, and the briefs of the reviewer, the lead auditor, the test writer and the base-commit check send their
    agents to it.
  - `severity.md`, the context, the severity, the evidence and the change against the base commit: every reviewer
    reads its "Severity" section from its brief, and the coordinator reads it when it rates.
  - `several-prs.md`, what differs in a review of several PRs (a stack, or a set reviewed as one change): the
    coordinator reads it at step 0 of such a review, and only then.
  - `alternate-design.md`, the optional alternate design (step 3b).
- `assets/`: the coverage ledger (`coverage.py`) and its tests.

Check that every reviewer item is placed in the report: `python3 assets/coverage.py check <workspace>`.
