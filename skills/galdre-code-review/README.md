# galdre-code-review

A Claude Code skill for an interactive, multi-agent review of a PR, a branch or a commit, in any codebase. The prefix
in its name keeps it apart from Claude Code's built-in `/code-review` command.

## What it does

1. Pins the reviewed commit and the base commit.
2. Settles the context that the ratings need, and agrees the review perspectives with the superior. Security, a prose
   pass, and DRY and code bloat are always included.
3. Runs one reviewer per perspective, each with its own isolated runtime. When the project has rules of its own, one
   more reviewer judges the change against them.
4. Proves or disproves findings with failing tests, and checks the proven findings against the base commit.
5. Rates each finding on five axes of fact: its consequence, the condition under which it is reached, the size of the
   fix, the evidence, and the change against the base commit.
6. Writes the review as one plain Markdown file, `review.md`, in the review's workspace. A script computes the
   suggested priority of each finding from the consequence, the condition and the change.

A follow-up round grades each earlier finding at the author's new head.

The review commits nothing, pushes nothing and publishes nothing.

## What it needs

- Claude Code with subagents, `git`, and `python3`. `gh` for a PR on GitHub.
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
  writer and the base-commit check; the procedures of the perspectives; the rating of findings; the follow-up round;
  the report format; the coverage ledger; runtime isolation. Each is read when a step of `SKILL.md` names it, except:
  - `run-the-code.md`, the rule that every claim about behavior rests on a run: the coordinator reads it at the
    start, and the briefs of the reviewer, the lead auditor, the test writer and the base-commit check send their
    agents to it.
  - `axes.md`, the five axes of a finding and their levels: every reviewer reads it from its brief, and the
    coordinator reads it with `classification.md` when it rates.
  - `several-prs.md`, what differs in a review of several PRs (a stack, or a set reviewed as one change): the
    coordinator reads it at step 0 of such a review, and only then.
  - `alternate-design.md`, the optional alternate design (step 3b).
- `assets/`: the coverage ledger (`coverage.py`), the check of the rating bullets and the computation of the suggested
  priority (`ratings.py`), the rules of the suggested priority (`priority.json`), and their tests.

Check the ratings and write the priority table: `python3 assets/ratings.py <workspace>/review.md`. Check that every
reviewer item is placed: `python3 assets/coverage.py check <workspace>`.
