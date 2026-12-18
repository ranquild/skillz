# Rating findings

A finding carries no verdict on the change. It carries a severity, how the review knows, and how the reviewed commit
compares with the base commit.

## Settle the context first

Gather these facts before the reviewers start (`SKILL.md` step 1), and give them to every reviewer in
`reviews/COMMON-CONTEXT.md`:

- **What the change is for:** a new feature, a fix of a known problem, a refactor or a move. A change that ships a new
  feature is expected to ship it without defects; one that narrows an old problem is not expected to remove the whole
  problem.
- **How the product is deployed:** one process or several nodes, whether an instance is upgraded in place or replaced,
  the supported versions and engines, who the users are.
- **For code about isolation, permissions or data safety, the threat model:** who the adversary is (a careless caller
  or agent, or one that someone steers on purpose), and whether reads count as well as writes and deletes.

Look for each fact first in the repository and in the change's description. Ask your superior for what you cannot
find. A fact that nobody can give yet is an open question (below). Write the context into Section 1 of the report.

## Severity

Judge the severity from two facts, and state both in the severity sentence: the worst outcome that the evidence shows,
and the condition under which it happens. Name the condition ("needs two nodes that write at the same moment"), and
give no probability.

| Severity | Typical findings |
|---|---|
| **High** | Data that the product is trusted with is lost, corrupted, or shown to someone who must not see it; a security boundary fails; the service is down for its users; a feature gives a wrong result in normal use; formal documentation (docstrings of production code, setting descriptions, API specs, error messages that give advice, customer-facing docs) states something the code does not do. |
| **Medium** | A wrong result that needs an unusual configuration, order of steps, timing or failure; nothing is wrong today but a later change can break the behavior unnoticed (no test pins it, a guard holds only by convention); formal documentation that is true but can be read two ways. |
| **Low** | Code that costs more to read, change, test or run than it needs to, with no wrong result; duplication; faults in test comments and names, and other text that no reader acts on as on code; style. |

- A failure that the operator sees at once and ends by correcting an input (a refused start on a bad setting, a
  request refused with a clear error) is not High on that ground alone. The same mistake accepted in silence, with
  data then written to the wrong place, is High.
- A problem in a state that the product does not support is Low, and the severity sentence names the source that says
  it is not supported (a document, the deployment facts, or the user's statement).
- A false text is false for every reader of it: judge it by the table, not by the product state in which the reader's
  mistake would matter.
- **When code and a text disagree** and it is not clear which is wrong, raise one finding that states the mismatch and
  says that either the code or the documentation is to be corrected.
- **A breach of a rule of the project** is judged by what the rule protects. When you cannot tell, it is Medium.
- A problem that existed before the change is reported like any other, and keeps its severity.
- A reviewer does not withhold a finding because its fix is large.

## Evidence

How the review knows, one of:

- **Test fails**: a repository test asserts the correct behavior and fails on the reviewed commit.
- **Gap test**: a repository test passes on the reviewed commit and fails with the step it pins removed. It belongs to
  a finding of the form "no test pins this behavior".
- **Probe run**: code that is not a repository test ran and showed the behavior.
- **Code reading**: traced in the code, or read in the text, and not run, because a run is impossible; the finding says
  why.

A trace disproves a finding only where a run is impossible; the finding then gives the reason.

## Change against the base commit

Every finding says whether its problem is the change's own. Where the base-commit check ran
(`references/baseline-brief.md`), it gives the class. Where it did not, set NEW from the diff when the thing at fault
is plainly the change's own. A finding whose class the diff does not plainly give needs the check, and so does every
finding whose fault lies in code that the change did not add. A finding that the check could not class says why.

First ask of the thing at fault (the code, the guard, the guarantee, the text): did it exist at the base commit?

- **NEW**: the thing at fault did not exist at the base commit, or it existed and the problem does not occur there. A
  flaw in something that the change adds is NEW: a feature that does not do what it is meant to do, a guard with a
  hole, a guarantee that the change states and does not keep. This holds even when the product was worse off without
  the thing: compare the problem at the two commits, never the product with and without the feature.
- **WORSE**: the thing at fault existed at the base commit with the same problem, and the change makes the problem
  more frequent, more severe, or reachable by more routes.
- **SAME**: the thing at fault existed at the base commit, and the problem occurs there in the same way.
- **BETTER**: the thing at fault existed at the base commit with the problem in a wider form, and the change narrows
  the problem without removing it. BETTER is never the class of a flaw in what the change adds.

Name this PR's specific comparison when you brief the check. For example, a PR that added a new type of record to an
existing export asked: "does the problem occur only for the new type, or is it worse for the new type than for the
types that already existed?"

For a finding about a text: NEW when the change wrote the text, made a true text false, rewrote a false text and left
it false, or changed the code that the text describes and did not correct the text; SAME only when the text was
already false and the change touched neither the text nor the code that it describes.

## Open questions, settled behavior and disproven findings

**Open question.** Nobody yet knows whether the current behavior is acceptable: whether it is a defect or intended,
whether a risk can be accepted, or whether the state occurs at all. The review cannot answer it, and a person must. The
entry names who answers (the author, the product owner, a security reviewer), states the question, and gives each
answer with its cost and any specification rule that bears on it. Open questions go in their own section of the
report.

Do not use an open question for a choice already made. When the change does a thing on purpose (a docstring states it,
a test pins it), or the owner has answered, the behavior is **settled**:

- if the review agrees, it is not a finding; where a reader would otherwise ask, record it in the report's settled
  section as "<who> chose <what>";
- if the review argues that the choice is wrong, it is a finding like any other, with the owner's reasons quoted.

When an open question is answered, it becomes fixed (the code changed to the chosen behavior), settled (the current
behavior was the choice), or a finding.

**Disproven** findings go in the report's "Disproven findings" section, each with the run that disproved it.

## Prose findings

Before you rate a prose finding, read the cited text and the code that it describes, and decide whether you agree. A
prose finding that you do not agree with stays in the report, as Low: state that a reviewer raised it and why you
disagree.

## Showing the severities to your superior

Do not ask your superior about severities before the report exists. Write `review.md`, and then ask, in one message:

1. the context that the review assumed, in two or three sentences;
2. the severities that you doubt, each with the full context needed to decide and the fact that would settle it. When
   a case turns on a standard or on client behavior that your superior may not know, give the rule, its link, and
   what each kind of client does;
3. the open questions, each with who can answer.

Never ask finding by finding. Your superior's severities are final: record them in the report, and do not change them
without asking. A doubted severity that your superior cannot settle becomes an open question for the PR's author.
