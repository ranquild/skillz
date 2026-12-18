# Report format

The review's output is one plain Markdown file, `review.md`, at the root of the workspace. `assets/coverage.py check`
reads its section numbers and its `report NN` citations.

## The layout of `review.md`

- One `#` title: `# Code review: <PR title or branch> at <reviewed short sha>`. The report has no introduction:
  the findings follow the title.
- **`## 1. Bugs`**, **`## 2. Regressions`**, **`## 3. Security`**, **`## 4. Bloat`**, **`## 5. Prose`**: the findings,
  by category (`SKILL.md` step 1), each a `### N.M` subsection, the most severe first. A breach of a project rule
  goes under the category of what it breaks. Bloat shows only findings of Medium severity or higher, and Prose only
  findings of High severity; the ledger records each finding left out, with that reason. Leave out a category that
  has no finding, and number the rest on.
- **Further sections**, in this order, where the review has them, numbered on from the last:
  - `Open questions`: each a `### N.M` entry (`references/severity.md`).
  - `Settled`: behaviors chosen on purpose that a reader would otherwise question, each "<who> chose <what>".
  - `Proposals`: for each patch of `proposals/`, its file name, a one-paragraph summary, the findings that it corrects
    (`Section 2.1`), and how it was verified.
  - `Disproven findings`: each with the test or run that disproved it.
  - `Changes to the initial assessment`: the last section of a first round. Statements from the first skim or from
    the coordinator that the review showed to be wrong.
- **The appendix**, last, `## Appendix: files of the review`: the workspace files that a reader may want, each with
  one line on what it holds: the reviewer reports (`reviews/NN-*.md`), the test patch (`tests.patch`), the proposal
  patches, `alternate-design.md` when step 3b ran, and the evidence folders.

## A finding

- **The heading** is `### N.M Title`, the title one sentence by the `clear-communication` skill.
- **The first bullets**:
  - `**Severity:** <High|Medium|Low>. <the worst outcome and the condition under which it happens>.`
  - `**Evidence:** <Test fails|Gap test|Probe run|Code reading>.` For Code reading, say why no run was possible.
  - `**Change:** <NEW|WORSE|SAME|BETTER>. <for WORSE and BETTER, how>.` A finding that the base-commit check could not
    class says why instead.
- **The other bullets**, in this order, where they apply:
  - In a review of several PRs, `**PR:**` (`references/several-prs.md`).
  - In a follow-up round, `**At <short sha>:**` and `**Earlier, at <short sha>:**` (`references/follow-up-round.md`).
  - `**Where:**` each file and line range that the finding is about, one per location, as `` `path:12-34` ``,
    repository-relative, at the commit that the finding describes.
  - `**Current text:**` or `**Current code:**`, when the finding is about a piece of text (a docstring, a comment, a
    message, a spec sentence) or of code: the text or code as it stands, in a fenced code block under the bullet.
  - `**Problem:**` the statement and summary, by the `clear-communication` skill.
  - optional `**Scenario:**`, `**Cause:**`, `**Note:**`.
  - `**Proposed text:**` or `**Proposed code:**`, the replacement in a fenced code block; or `**Possible correction:**`,
    for a fix described in words.
  - `**Test:**` or `**Tests:**`, each test by its name in backticks, and the test file. The test code is in
    `tests.patch`.
  - `**Sources:**` the reviewer reports, as `report NN` or `report NN (finding M)`.
- An open question has `**Who answers:**`, `**Question:**`, and `**The choice:**` (each answer with its cost) in place
  of the first bullets; it gives `**Where:**` and `**Sources:**` like a finding.
- **Show text and code; do not describe them inline.** A quotation or an expression goes in a fenced code block.
- **Keep locations out of sentences.** File and line go in `**Where:**`.
- **One problem per finding.** Two faults in one docstring are two findings, unless one repair fixes both.
- **References:** write `Section 1.3`, `report 04` and `report 04 (finding 2)`. Cite an evidence file by its path in
  the workspace (`reviews/evidence/04/startup-probe.out`).

## The test patch

After the tests (step 3), write the review's test code as one patch, `tests.patch`, in the workspace: the changes of
tracked files (`git -C worktrees/head diff`), followed by each new test file (`git diff --no-index /dev/null <file>`,
run in the worktree, for each file that `git -C worktrees/head ls-files --others --exclude-standard` lists). A later
rerun of the head worktree applies this patch.
