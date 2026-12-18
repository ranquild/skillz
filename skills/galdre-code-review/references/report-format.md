# Report format

The review's output is one plain Markdown file, `review.md`, at the root of the workspace. `assets/ratings.py` reads
the rating bullets in the form below and refuses a finding that it cannot read; when it refuses, fix the report, not
the script. `assets/coverage.py check` reads the section numbers and the `report NN` citations.

## The layout of `review.md`

- One `#` title: `# Code review: <PR title or branch>`.
- **Section 1** is `## 1. Scope`. It opens with a one-paragraph summary: what was reviewed and what the review found
  at the highest priorities. Then the details: the reviewed commit, the base commit, the diff base, the file count,
  and any part of the change that the review did not read. Then four subsections:
  - `### 1.1 Terms`: a table with the header `| Term | Meaning |`. List the terms that are particular to this review,
    then copy the rows of "The standard terms" below. In a follow-up round, add the rows of
    `references/follow-up-round.md` ("The report of a round").
  - `### 1.2 Summary`: the number of findings in each section. In a follow-up round, the status block
    (`references/follow-up-round.md`); in a review of several PRs, the table of PRs (`references/several-prs.md`).
    Write no grade and no count of grades in Section 1 by hand: the generated blocks state them.
  - `### 1.3 Context and ratings`: the context that the review assumed (what the change is for, `feature`, `fix` or
    `refactor`; how the product is deployed; the threat model), who set the ratings, and any priority rules that your
    superior changed for this review. Place the markers `<!-- ratings:begin -->` and `<!-- ratings:end -->` there
    once: `assets/ratings.py` writes between them a table of the findings by suggested priority. Apart from a
    `**Priority:**` bullet that your superior set, write no priority anywhere else in the report.
  - `### 1.4 Method`: how the review was done ("The method" below).
- **Sections 2 and later** are `## N. Topic`. A section whose next heading is `### N.M ...` is a group: open it with
  one short paragraph that names the patterns its findings share, and refers to each finding as `Section N.M`. A
  section with no subsections is standalone: a finding if it has rating bullets, otherwise information.
- **Further sections**, after the findings and in this order, where the review has them:
  - `## N. Open Questions`, when they are not already a group of their own (`references/classification.md`).
  - `## N. Proposals`: for each patch of `proposals/`, its file name, a one-paragraph summary, the findings that it
    corrects (`Section 3.2`), and how it was verified.
  - `## N. Disproven findings`. Their bullets say which test disproved them.
  - `## N. Changes to the initial assessment`: the last section of a first round. Statements from the first skim or
    from the coordinator that the review showed to be wrong.
- **The appendix**, as the last section, `## Appendix: files of the review`: a list of the workspace files that a
  reader may want, each with one line on what it holds: the reviewer reports (`reviews/NN-*.md`), the test patch
  (`tests.patch`), the proposal patches, `alternate-design.md` when step 3b ran, and the evidence folders.

## A finding

- **The heading** is `### N.M Title`, the title one sentence by the `clear-communication` skill. It carries no label,
  with two exceptions: `### N.M [Open Question] Title` and `### N.M [Merge Order] Title`. `ratings.py` refuses any
  other bracketed label.
- **The rating bullets** come first, in this order:
  - `**Consequence:** <Level>. <one sentence>.`
  - `**Reached:** <Level>. <one sentence>.`
  - `**Fix:** <Level>. <one sentence>.`
  - `**Evidence:** <value>. **Change:** <class>.` The bullet holds nothing but the Evidence and the Change. Evidence
    is one of the values below, with no qualification. Change is NEW, WORSE, SAME or BETTER.
  - optional `**Priority:** <level>. <who set it, and the reason>.`, written only on your superior's word.

  The levels are those of `references/axes.md`. Some findings carry fewer bullets:
  - A Settled or a Disproven finding has one rating bullet, `**Evidence:** Settled.` or `**Evidence:** Disproven.`
  - An Open Question and a Merge Order finding need only `**Evidence:**`. `ratings.py` validates Consequence, Reached
    and Fix when they are given; `references/classification.md` ("Findings without a priority") says which of them an
    Open Question carries.
  - A finding that the base-commit check could not class (UNDETERMINED) leaves `**Change:**` out, and says in a
    `**Note:**` bullet why the check could not decide.
- **The other bullets**, in this order, each starting with a bold key:
  - In a review of several PRs, `**PR:**` (`references/several-prs.md`).
  - In a follow-up round, `**At <short sha>:**`, `**Rating changed:**` and `**Answer:**`, and
    `**Earlier, at <short sha>:**` as the last bullet (`references/follow-up-round.md`, "The report of a round").
  - In an Open Question, `**Who answers:**` the person or role who decides (the author, the product owner, a security
    reviewer). Its `**Problem:**` states the question, and a later bullet (for example `**The choice:**`) gives each
    answer with its cost.
  - In a Merge Order finding, `**Who acts:**` (`references/several-prs.md`).
  - `**Where:**` each file and line range that the finding is about, one per location, as `` `path:12-34` ``,
    repository-relative, at the commit that the finding describes. An entry may say what kind of location it is, and
    says it in a finding about a text:
    - ``Text: `path:12-14` ``, a location of text that the finding quotes;
    - ``Cause: `path:30-38` ``, code that is the defect, or that makes the quoted text wrong.
  - `**Current text:**` or `**Current code:**`, when the finding is about a piece of text (a docstring, a comment, a
    message, a spec sentence) or of code: the text or code as it stands, in a fenced code block indented under the
    bullet. When Where has several `Text` entries, quote each of them, in the order of Where, each under a sub-bullet
    that names its location.
  - `**Problem:**` the statement and summary, by the `clear-communication` skill.
  - optional `**Result:**`, `**Cause:**`, `**Scenario:**`, `**Note:**`.
  - `**Proposed text:**` or `**Proposed code:**`, the replacement in a fenced code block indented under the bullet; or
    `**Possible correction:**`, for a fix described in words.
  - `**Test:**` or `**Tests:**`, each test by its name in backticks (`` `namespace/test-name` ``), and `**File:**`, the
    test file, the first time that a file appears. The test code is in `tests.patch`.
  - `**Source:**` or `**Sources:**`, with `report NN` references to the reviewer reports.
- **Show text and code; do not describe them inline.** A quotation or an expression goes in a fenced code block under
  its bullet. Inline code is for a single name, such as a function, a key or a setting.
- **Keep locations out of sentences.** File and line go in `**Where:**`. A sentence in `**Problem:**` names code by
  its name, with no path or line number in parentheses.
- **One problem per finding.** Two faults in one docstring are two findings, unless one repair fixes both.
- **References:** write `Section 2.3`, `report 04` and `report 04 (finding 2)`. Cite an evidence file by its path in
  the workspace (`reviews/evidence/04/startup-probe.out`).

## Evidence values and Change classes

The Evidence values:

- `Test fails`: a repository test asserts the correct behavior and fails on the reviewed commit.
- `Gap test`: a repository test passes on the reviewed commit and fails with the step it pins removed.
- `Probe run`: code that is not a repository test ran and showed the behavior.
- `Code reading`: traced in the code, or read in the text, and not run, because a run is impossible; the finding says
  why.
- `Settled`: the owner has chosen the behavior, and the review agrees with the choice; the finding says who chose what.
- `Disproven`: a run showed that the suspected problem does not occur.

The Change classes are NEW, WORSE, SAME and BETTER (`references/classification.md`, "Evidence and Change").

A trace disproves a finding only where a run is impossible; the finding then gives the reason. A gap test belongs to a
finding of the form "no test pins this behavior".

## The standard terms

Copy these rows into the table of `### 1.1 Terms`, after the review's own terms. A row of the review with the same term
replaces the standard one.

```markdown
| Consequence | The worst outcome. Code: Severe, Wrong, Fragile, Friction. Prose: False, Unclear, Untidy. |
| Reached | The condition under which the outcome happens: Always, Common, Rare, Unsupported, Unknown. |
| Fix | The smallest correction: Line, Local, Design. |
| Test fails | A repository test asserts the correct behavior and fails on the reviewed commit. |
| Gap test | A repository test passes on the reviewed commit and fails with the step it pins removed. |
| Probe run | Code that is not a repository test ran and showed the behavior. |
| Code reading | Traced in the code, or read in the text, and not run, because a run is impossible; the finding says why. |
| Settled | The owner has chosen the behavior, and the review agrees with the choice. |
| Disproven | A run showed that the suspected problem does not occur. |
| NEW | The thing at fault did not exist at the base commit, or the problem does not occur there. |
| WORSE | The problem occurs at the base commit, and the change makes it more frequent, more severe, or reachable by more routes. |
| SAME | The problem occurs at the base commit in the same way. |
| BETTER | The problem occurs at the base commit in a wider form, and the change narrows it. |
| Suggested priority | High, Medium, Low or Minimal, computed from Consequence, Reached and Change by the rules of the review skill's `assets/priority.json`. A rank of what to look at first, not a verdict. |
```

## The method

`### 1.4 Method` says how the review was done: each perspective and its report number, the model of each reviewer, the
runtime in which each reviewer ran code, which databases or services ran live and which were only read, what could not
be run and why, the test writers, the lead audit, the base-commit check, any follow-up rounds and their method, and who
set the ratings. One short paragraph or list per item; this is a record, not an argument.

## The test patch

After the tests (step 3), write the review's test code as one patch, `tests.patch`, in the workspace: the changes of
tracked files (`git -C worktrees/head diff`), followed by each new test file (`git diff --no-index /dev/null <file>`
for each file that `git -C worktrees/head ls-files --others --exclude-standard` lists). A later rebuild of the head
worktree applies this patch.
