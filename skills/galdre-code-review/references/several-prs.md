# A review of several PRs

Read this file at step 0 when the review covers several PRs (a stack, or a set reviewed as one change). It adds to
`SKILL.md` steps 5 and 6, to `references/classification.md`, to `references/report-format.md` and to
`references/follow-up-round.md`.

## Merge Order findings

**Merge Order**, in a review of several PRs merged together: a test, or other code, that is right on its own PR and
fails once another PR is merged under it. Neither PR can carry the fix alone, so the PR that merges second fixes it
when it rebases. The finding names that PR under the author's planned order, and says what changes if the order
changes; with no planned order it names both PRs and says that the second to merge acts. A finding that one PR can fix
by itself is an ordinary finding.

## The report

In a review of several PRs (a stack, or a set reviewed as one change), give every finding its `**PR:**` bullet
("The bullets of a finding" below):
- Attribute a finding by `git blame` of its cited lines at the reviewed commit, never by which PR's diff contains
  the file. Map each blamed commit to its PR: a PR of a stack owns `git rev-list <previous PR's head>..<its head>`;
  for PRs that are not stacked, use the PR's own commits (`gh pr view <n> --json commits`). A blamed commit in no PR
  and an ancestor of the bottom PR's base counts as `master`.
- Then judge each finding. The primary PR is where the cause lives, and blame does not always show that PR: a PR
  can expose a fault in code that no PR of the review wrote, and a cause can lie in lines that the finding does not
  cite. When your judgment departs from blame, say why in the bullet.

## The bullets of a finding

- In a review of several PRs (a stack, or a set reviewed as one change), `**PR:** #<primary> (also #<n>, #<m>).` in
  every section that has a rating bullet: a Settled record, a disproven finding, and a finding that is a whole
  `## N.` section need one too, and a section of information needs none. The primary PR is where the cause lives; an
  "also" PR holds a necessary part of the cause. "The report" above says how to attribute.
  - When the cause is in code that the PRs sit on, which the bullet calls `master`, and a PR only exposes that code,
    write that PR as primary and `master` in the also list: `**PR:** #14 (also master).`
  - When your judgment differs from what `git blame` of the cited lines shows, say why in a clause after a
    semicolon: `**PR:** #13 (also #12); blame gives #12 more lines, but the cost is #13's views.`
- In a Merge Order finding, `**Who acts:**` the PR that updates the code, and what changes if the merge order
  changes.

## The table of PRs

In `### 1.2 Summary`, write a table with one row per PR, bottom of the stack first, with the columns `PR`,
`Stacked on`, `Graded head`, `State`, `Findings not done`, `Reviewer agent's recommendation` and `Decision`:

- `State` is the PR's state on GitHub when you last checked (`gh pr view <n> --json state,headRefOid`), with a note
  when its head has moved past the graded head.
- `Findings not done` counts, by suggested priority, the findings not done that have the PR as primary, and separately
  those that have it as primary or as an "also" PR; use the second count for the Open Questions, each of which bears
  on every PR that it names. A finding is not done while its grade is any but FIXED, DISMISSED or REFUTED.
- `Reviewer agent's recommendation` is your own recommendation for the PR. Write it on your own judgment, without
  asking. At every regrade, write it again for the graded head, or remove it. A stacked PR contains the code of the
  PRs under it, so its recommendation takes account of their findings not done. A PR without one reads "None given."
- `Decision` is the decision that the user made, with the commit at which the user made it:
  "<decision> (decided at `abc1234`)". A PR without one reads "No decision is recorded."

## The decision on a PR

Write a `Decision` cell, with the commit of the decision, only when the user has explicitly ruled on that PR, in the
user's words, and never propose a value for it. A recorded decision stays until the user changes it, whatever the PR's
later commits do: when the PR has moved since, say so in the `State` cell, tell the user, and leave the decision as it
is.

## Several PRs, regraded one at a time

When the review covers several PRs (a stack, or a set reviewed as one change), each PR is regraded at its own new
head, because the author can fix and push PR by PR. Each such regrade is a follow-up round for that PR's findings, and
step 9 of `references/follow-up-round.md` is part of it, not a later cleanup:

- In the same step that records the regrade, add the `**At <short sha>:**` bullet to every finding that the regrade
  graded, with the sha of that PR's graded head, and add every new finding to the report, rated.
- Give every new finding its `**PR:**` bullet, and check the bullets of the regraded findings. Attribute by `git blame`
  of the cited lines at the new head, never by which PR's diff contains the file, then judge ("The report" above). Take a
  finding's citations from the citation table of that file's step 4 when the finding has rows there.
- Then update the PR's row in the table of PRs: its graded head, its state, its counts, and its recommendation for
  the graded head (or remove the recommendation). Run `assets/ratings.py`, and update the opening paragraphs of the
  groups.
- A round's other work goes where the first round's work of the same kind is, in the same step: its test code into
  `tests.patch`, its reports into the coverage ledger, any correction of the review's own earlier work into "Changes
  to the initial assessment", and any change of method (live databases or not, for example) into Section 1.4.
- A grade that exists only in a regrade file, a comment or a chat message is not recorded. The report's FIXED and OPEN
  counts must always describe the latest graded heads.
- Section 1.4 (Method) states, for each PR, what its grades rest on: the review's own tests, a live run, or the
  author's runs. Code that touches a database engine, a driver, isolation or permissions is run against the engine
  (`references/runtime.md`, "Run the code"). A `recommendation` to approve that rests on reading, because no run was
  possible, says why; get an independent second reader of that code before you write the recommendation.
- Before you tell your superior the state of a PR, check just then, and say: whether the host's head is the graded
  head, what the author's latest word on the PR is, and the state of every PR under it.
- A PR that was not regraded since the last round keeps its last grades. Where its author claims a fix that no regrade
  has checked, say so in the finding's latest bullet ("author reports FIXED at <sha>, not verified").
