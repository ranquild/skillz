# An alternate design

Read this file at `SKILL.md` step 3b, which is optional: when several findings come from one design choice, and your
superior wants the alternative worked out. It becomes `alternate-design.md` in the workspace: a proposal for
discussion, not a finding.

1. Early, while reviewers or test writers still run, a rough sketch: a short design note, a small pure-function
   prototype in its own runtime, and checks of the prototype against the rule that it implements.
2. After the reviews (or with the test writers, if your superior asks), the full version: a design document, a
   prototype with checks, what the design closes and costs, the open questions, and a path from the PR as it stands.
   It must answer the specification rules of `SKILL.md` step 1.
3. After `review.md` is numbered, the design document cites report sections ("closes Section 3.2") only where it bears
   on a finding.

The prototype and its checks go outside the worktree, in `proposals/alt-design/`. The document opens by saying that it
is a proposal, not a finding, and `review.md` lists it in its appendix.
