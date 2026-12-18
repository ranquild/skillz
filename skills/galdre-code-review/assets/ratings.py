#!/usr/bin/env python3
"""Check the rating bullets of a final report and write its generated blocks.

Usage: ratings.py <workspace>/review.md [--rules <priority.json>] [--purpose feature|fix|refactor]

The script reads every finding of Sections 2 and later (references/report-format.md), checks its rating bullets
against the levels of references/axes.md, computes its suggested priority by the rules of assets/priority.json (or of
--rules), and rewrites, in place, the blocks between these markers:

  <!-- ratings:begin --> ... <!-- ratings:end -->  the findings by suggested priority; required, in Section 1.3.
  <!-- status:begin -->  ... <!-- status:end -->   in a follow-up round: the counts by priority and grade, and every
                                                   finding not done. Written only when the markers are present.

It exits 1, naming the finding, on a bullet that it cannot read. Run it after every change of an axis or a grade.
"""
import collections
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent

LEVELS = {
    "Consequence": ["Severe", "Wrong", "Fragile", "Friction", "False", "Unclear", "Untidy"],
    "Reached": ["Always", "Common", "Rare", "Unsupported", "Unknown"],
    "Fix": ["Line", "Local", "Design"],
    "Evidence": ["Test fails", "Gap test", "Probe run", "Code reading"],
    "Change": ["NEW", "WORSE", "SAME", "BETTER"],
}
SENTENCE_AXES = ("Consequence", "Reached", "Fix")
NO_AXES_EVIDENCE = ("Settled", "Disproven")
OPEN_QUESTION, MERGE_ORDER = "Open Question", "Merge Order"
LABELS = (OPEN_QUESTION, MERGE_ORDER)
PURPOSES = ("feature", "fix", "refactor")
GRADES = ("OPEN", "FIXED", "CHANGED", "REFUTED", "UNVERIFIABLE", "DISMISSED")
DONE = ("FIXED", "DISMISSED", "REFUTED")
NOT_GRADED = "Not graded"
RATINGS = ("<!-- ratings:begin -->", "<!-- ratings:end -->")
STATUS = ("<!-- status:begin -->", "<!-- status:end -->")

HEAD_RE = re.compile(r"^(#{2,3})\s+(\d{1,2}(?:\.\d{1,2})?)\.?\s+(.*)$")
LABEL_RE = re.compile(r"^\[([^\]]+)\]\s*(.*)$")
BULLET_KEY_RE = re.compile(r"^- \*\*([^*]+?):\*\*\s*")
GRADE_RE = re.compile(r"^- \*\*At ([0-9a-f]{7,40}):\*\*\s*([A-Za-z]+)\b")
AT_BULLET_RE = re.compile(r"^- \*\*At [^*]*[0-9a-f]{7,40}")


class ReportError(Exception):
    pass


def sections(report):
    """The numbered `##` and `###` sections: dicts with num, depth, label, title and lines."""
    out, cur, in_fence = [], None, False
    for line in report.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        elif not in_fence and re.match(r"^#{1,3} ", line):
            m, cur = HEAD_RE.match(line), None
            if m:
                lm = LABEL_RE.match(m.group(3).strip())
                cur = {"num": m.group(2), "depth": len(m.group(1)), "label": lm.group(1).strip() if lm else None,
                       "title": (lm.group(2) if lm else m.group(3)).strip(), "lines": []}
                out.append(cur)
            continue
        if cur is not None:
            cur["lines"].append(line)
    return out


def finding_sections(report):
    """From Section 2 on: every `###` section, and every `##` section with no `###` section under it."""
    secs = sections(report)
    out = []
    for i, s in enumerate(secs):
        if int(s["num"].split(".")[0]) < 2:
            continue
        nxt = secs[i + 1] if i + 1 < len(secs) else None
        if s["depth"] == 3 or not (nxt and nxt["depth"] == 3):
            out.append(s)
    return out


def top_bullets(lines):
    """`[(key, text)]` for the top-level bullets of a section; key is "" for a bullet with no bold key."""
    items, in_fence = [], False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("- "):
            m = BULLET_KEY_RE.match(line)
            items.append([m.group(1).strip() if m else "", line[m.end():] if m else line[2:]])
        elif items and line.strip():
            items[-1][1] += "\n" + line
    return [(k, re.sub(r"\s+", " ", t).strip()) for k, t in items]


def level_and_sentence(text):
    m = re.match(r"^([^.]*)\.\s*(.*)$", text)
    return (m.group(1).strip(), m.group(2).strip()) if m else (text, "")


def compute_priority(rules, levels, purpose):
    names = rules["levels"]
    row, col = levels["Consequence"], levels["Reached"]
    if col in rules["outside"]:
        return rules["outside"][col]
    base = rules["grid"][row][col]
    values = {**levels, "purpose": purpose}
    holds = lambda cond: all(values.get(k) in v for k, v in cond.items())
    shift = 0
    for a in rules["adjustments"]:
        if not holds(a["when"]) or (a.get("unless") and holds(a["unless"])):
            continue
        if a.get("base_in") and base not in a["base_in"]:
            continue
        shift += a["shift"]
    return names[max(0, min(len(names) - 1, names.index(base) - shift))]


def rate(report, rules, purpose=None):
    """`(ratings, plain)`: ratings maps a finding number to {priority, set, label, title}; plain lists the sections
    without axes (Settled, Disproven, information) with their Evidence, as (num, evidence or None)."""
    ratings, plain = {}, []
    for s in finding_sections(report):
        num, label = s["num"], s["label"]
        where = f"Section {num} ({s['title'][:60]})"
        if label is not None and label not in LABELS:
            raise ReportError(f"{where}: the heading carries the label [{label}]; only [{OPEN_QUESTION}] and "
                              f"[{MERGE_ORDER}] are labels")
        got = {}
        for k, t in top_bullets(s["lines"]):
            if k in LEVELS or k == "Priority":
                if k in got:
                    raise ReportError(f"{where}: two **{k}:** bullets; a finding has one")
                got[k] = t
        if "Evidence" in got:
            m = re.fullmatch(r"([^.*]+)\.(?:\s*\*\*Change:\*\*\s*([^.*]+)\.)?", got["Evidence"])
            if not m:
                raise ReportError(f"{where}: the Evidence bullet must read `**Evidence:** <value>.` or "
                                  f"`**Evidence:** <value>. **Change:** <class>.`, with nothing else in it")
            got["Evidence"] = m.group(1).strip()
            if m.group(2):
                got["Change"] = m.group(2).strip()
        elif "Change" in got:
            got["Change"] = got["Change"].rstrip(".").strip()
        if label is None and got.get("Evidence") in NO_AXES_EVIDENCE:
            extra = [k for k in got if k != "Evidence"]
            if extra:
                raise ReportError(f"{where}: a finding with Evidence {got['Evidence']} carries no other axis; remove "
                                  + ", ".join(f"**{k}:**" for k in extra))
            plain.append((num, got["Evidence"]))
            continue
        if label is None and not got:
            if any(k == "Problem" for k, _ in top_bullets(s["lines"])):
                raise ReportError(f"{where}: a **Problem:** bullet and no axes; give the rating bullets, or "
                                  f"`**Evidence:** Settled.` or `**Evidence:** Disproven.`")
            plain.append((num, None))
            continue
        needed = ["Evidence"] if label else list(SENTENCE_AXES) + ["Evidence"]
        for axis in needed:
            if axis not in got:
                raise ReportError(f"{where}: the **{axis}:** bullet is missing")
        levels = {a: None for a in LEVELS}
        for axis in LEVELS:
            if axis not in got:
                continue
            level, sentence = level_and_sentence(got[axis]) if axis in SENTENCE_AXES else (got[axis], "")
            if level not in LEVELS[axis]:
                raise ReportError(f"{where}: {axis} has no level {level!r}; use one of {', '.join(LEVELS[axis])}")
            if axis in SENTENCE_AXES and not sentence:
                raise ReportError(f"{where}: **{axis}:** {level} has no sentence of fact after the level")
            levels[axis] = level
        if levels["Reached"] == "Unknown" and label != OPEN_QUESTION:
            raise ReportError(f"{where}: Reached is Unknown, and the finding is not an [{OPEN_QUESTION}]")
        r = {"title": s["title"], "label": label, "priority": None, "set": False}
        if label:
            if "Priority" in got:
                raise ReportError(f"{where}: a finding labelled [{label}] has no priority")
        else:
            r["priority"] = compute_priority(rules, levels, purpose)
            r["computed"] = r["priority"]
            if "Priority" in got:
                level, note = level_and_sentence(got["Priority"])
                if level not in rules["levels"]:
                    raise ReportError(f"{where}: **Priority:** {level!r} is not one of {', '.join(rules['levels'])}")
                if not note:
                    raise ReportError(f"{where}: **Priority:** {level} does not say who set it and why")
                r["priority"], r["set"] = level, True
        ratings[num] = r
    return ratings, plain


def name_of(r):
    return r["label"] or r["priority"]


def ratings_block(rules, ratings, plain):
    of = lambda name: [n + (" (set by a person)" if r["set"] else "") for n, r in ratings.items() if name_of(r) == name]
    nums = lambda xs: ", ".join(xs) if xs else "none"
    out = [RATINGS[0], "", "| Suggested priority | Findings |", "|---|---|",
           f"| {OPEN_QUESTION} | {nums(of(OPEN_QUESTION))} |"]
    out += [f"| {lv} | {nums(of(lv))} |" for lv in rules["levels"]]
    if of(MERGE_ORDER):
        out.append(f"| {MERGE_ORDER} | {nums(of(MERGE_ORDER))} |")
    for value in NO_AXES_EVIDENCE:
        xs = [n for n, ev in plain if ev == value]
        if xs:
            out.append(f"| {value} | {nums(xs)} |")
    by_hand = [n for n, r in ratings.items() if r["set"]]
    if by_hand:
        out += ["", "Priorities that a person set, against the priority that the rules compute: "
                + "; ".join(f"{n} ({ratings[n]['priority']}, computed {ratings[n]['computed']})" for n in by_hand)
                + "."]
    return "\n".join(out + ["", RATINGS[1]])


def load_grades(report):
    """`{finding number: grade}` from the bullets `**At <sha>:** <GRADE>.`; the last bullet of a finding wins."""
    grades, num, in_fence = {}, None, False
    for line in report.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        h = HEAD_RE.match(line)
        if h:
            num = h.group(2)
            continue
        if num and AT_BULLET_RE.match(line):
            m = GRADE_RE.match(line)
            if not m or m.group(2) not in GRADES:
                raise ReportError(f"Section {num}: the bullet {line[:60]!r} must read "
                                  f"`**At <sha>:** <GRADE>. <sentence>.` with GRADE one of {', '.join(GRADES)}")
            grades[num] = m.group(2)
    return grades


def status_block(rules, ratings, grades):
    order = [OPEN_QUESTION] + rules["levels"] + [MERGE_ORDER]
    rows = [(n, name_of(r), r["title"], grades.get(n, NOT_GRADED)) for n, r in ratings.items()]
    names = [x for x in order if any(lab == x for _, lab, _, _ in rows)]
    count = collections.Counter((lab, g) for _, lab, _, g in rows)
    gs = [g for g in GRADES + (NOT_GRADED,) if any(g == x for _, _, _, x in rows)]
    out = [STATUS[0], "", "| | " + " | ".join(names) + " | All |", "|" + "---|" * (len(names) + 2)]
    for g in gs:
        cells = [count[(lab, g)] for lab in names]
        out.append(f"| {g} | " + " | ".join(map(str, cells)) + f" | {sum(cells)} |")
    tot = [sum(count[(lab, g)] for g in gs) for lab in names]
    out += ["| Total | " + " | ".join(map(str, tot)) + f" | {sum(tot)} |", "",
            "Findings not done (any grade but " + ", ".join(DONE) + "), by priority:", ""]
    for lab in names:
        rest = [(n, t, g) for n, l2, t, g in rows if l2 == lab and g not in DONE]
        out.append(f"- **{lab}:** " + ("none." if not rest else f"{len(rest)}."))
        out += [f"  - {n} ({g.lower() if g == NOT_GRADED else g}): {t}" for n, t, g in rest]
    return "\n".join(out + ["", STATUS[1]])


def replace_block(text, markers, new):
    a, b = markers
    if text.count(a) != 1 or text.count(b) != 1:
        raise ReportError(f"the report needs exactly one {a} ... {b} block")
    return text[:text.index(a)] + new + text[text.index(b) + len(b):]


def main(argv):
    args = list(argv)
    opts = {}
    for flag in ("--rules", "--purpose"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i:i + 2]
    if len(args) != 1:
        raise SystemExit("usage: ratings.py <workspace>/review.md [--rules <priority.json>] "
                         "[--purpose feature|fix|refactor]")
    purpose = opts.get("--purpose")
    if purpose is not None and purpose not in PURPOSES:
        raise SystemExit(f"--purpose must be one of {', '.join(PURPOSES)}")
    path = Path(args[0])
    rules = json.loads(Path(opts.get("--rules", ASSETS / "priority.json")).read_text())
    text = path.read_text()
    try:
        ratings, plain = rate(text, rules, purpose)
        text = replace_block(text, RATINGS, ratings_block(rules, ratings, plain))
        if STATUS[0] in text:
            text = replace_block(text, STATUS, status_block(rules, ratings, load_grades(text)))
    except ReportError as e:
        print(f"ratings: {e}", file=sys.stderr)
        return 1
    path.write_text(text)
    counts = collections.Counter(name_of(r) for r in ratings.values())
    print("ratings: " + (", ".join(f"{k} {v}" for k, v in counts.items()) or "no rated findings"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
