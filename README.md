# skillz

Skills for Claude Code. A skill is a folder of instructions, references and scripts that an agent loads when a task
calls for it. Each folder under `skills/` is one skill.

## The skills

**`galdre-code-review`** reviews a pull request, a branch or a commit with several agents. Each reviewer takes one
perspective, such as security or blast radius, and runs the code in a runtime of its own. A finding is proven or
disproven by a test where a test can be written. Each finding is rated on five axes of fact, and a script
computes a suggested priority from them. The result is one plain Markdown file.

**`clear-communication`** guides an agent in writing prose that a reader cannot misread, and in repairing prose that
can be misread. It names the kinds of ambiguity, gives principles, and works through faulty sentences and passages.

**`interpreting-instructions`** guides an agent in deciding what its superior's words require in the case at hand:
what binds, what only advises, when to act, when to ask, and when to stop. It also covers passing those words on to
another agent unchanged.

**`writing-tests`** is about tests whose result means something. A test proves a claim only if it could have come
out the other way. The skill covers what to assert, how to show that a test can fail, the traps that give a false
pass, and how to use a test as evidence.

**`docstrings`** gives rules for docstrings and code comments. A docstring is the caller's contract. A comment earns
its place by giving a local reason.

**`chokepoint-audit`** answers "is X impossible in this code?" for code that already exists. The agent lists every
primitive that can break the property, traces every call site, and finds the one place that no path bypasses. It can
stop at the audit, or go on to enforce the property.

**`machine-resources`** keeps the machine and the agents' session alive when agents start memory-heavy processes, or
many processes. It caps each process and limits how many run at once. It supports Linux with systemd, and macOS.

**`clojure-nrepl`** is for work at a Clojure REPL. The agent starts, uses and tears down an nREPL of its own, runs
tests there, and learns how a warm REPL misleads.

**`abstraction-discovery`** finds duplication that is worth removing: code that is one algorithm with different
details, and code that does one job in different ways. It finds the first kind mechanically and the second by
directed reading. Its tools read Clojure and TypeScript.

**`precis`** condenses a text that already exists, such as a subagent's report, into a faithful summary that keeps
the source's logic, order and emphasis.

**`concise-prose`** is for new prose that outlives the session: documentation, comments, commit messages, reports.
It keeps the text short and free of commentary about itself.

**`legacy-refactoring`** improves tangled code through small moves that preserve behavior. Each move is verified
mechanically and committed alone. Its tools work on Clojure and TypeScript.

**`design-doc`** says how to write a design, a review or a report that someone else reads and acts on: the design
first, then the choices with one recommendation each, then the reasons and the evidence.

## Install

The skills load one another by name. So install the whole set, with every folder beside the others:

```bash
git clone https://github.com/ranquild/skillz.git
cd skillz
mkdir -p ~/.claude/skills
for d in skills/*; do ln -s "$PWD/$d" ~/.claude/skills/; done
```

Copying the folders works too: `cp -R skills/* ~/.claude/skills/`. A link follows a later `git pull`, and a copy
does not.

## What the skills need

- Claude Code, for every skill.
- Python 3, for `galdre-code-review`, `machine-resources` and `legacy-refactoring`.
- Node and `npx`, for the TypeScript tools of `abstraction-discovery` and `legacy-refactoring`.
- `git`, for `galdre-code-review` and `legacy-refactoring`, and `gh` for a review of a pull request on GitHub.
- For Clojure work: the Clojure CLI, and for `legacy-refactoring` also clojure-lsp, clj-kondo and clj-surgeon.

Each skill's own files say what it needs in more detail.

## Start a review

Ask Claude Code for a code review of a pull request, or type `/galdre-code-review`.
`skills/galdre-code-review/README.md` describes the review.

## Problems

Report a problem at https://github.com/galdre/skillz/issues.

## License

MIT. See `LICENSE`.
