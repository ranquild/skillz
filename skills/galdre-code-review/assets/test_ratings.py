"""Tests of ratings.py: the reading of rating bullets, the suggested priority and the generated blocks."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import ratings

RULES = json.loads((Path(__file__).resolve().parent / "priority.json").read_text())

REPORT = """# Review

## 1. Scope

### 1.3 Context and ratings

<!-- ratings:begin -->
<!-- ratings:end -->

## 2. Findings

### 2.1 The lock leaks.

- **Consequence:** Severe. Two writers corrupt the table.
- **Reached:** Rare. Needs two nodes writing at once.
- **Fix:** Local. Hold the lock in a finally block.
- **Evidence:** Test fails. **Change:** NEW.
- **Problem:** The lock is not released.

### 2.2 A docstring is wrong.

- **Consequence:** Unclear. The docstring can be read two ways.
- **Reached:** Always. Every reader reads it.
- **Fix:** Line. Reword it.
- **Evidence:** Code reading. **Change:** SAME.

### 2.3 [Open Question] Is the retry wanted?

- **Evidence:** Code reading.
- **Who answers:** the author.

### 2.4 The cache is not stale.

- **Evidence:** Disproven.
"""


class RatingsTest(unittest.TestCase):
    def test_priority_comes_from_the_grid_and_the_adjustments(self):
        got, plain = ratings.rate(REPORT, RULES)
        self.assertEqual("High", got["2.1"]["priority"])
        # Unclear, Always is Medium on the grid; Change SAME moves it one level down.
        self.assertEqual("Low", got["2.2"]["priority"])
        self.assertEqual("Open Question", ratings.name_of(got["2.3"]))
        self.assertEqual([("2.4", "Disproven")], plain)

    def test_a_person_set_priority_is_kept_and_marked(self):
        text = REPORT.replace("- **Evidence:** Code reading. **Change:** SAME.",
                              "- **Evidence:** Code reading. **Change:** SAME.\n"
                              "- **Priority:** High. Set by the owner: the docstring is public.")
        got, plain = ratings.rate(text, RULES)
        self.assertEqual("High", got["2.2"]["priority"])
        self.assertIn("2.2 (High, computed Low)", ratings.ratings_block(RULES, got, plain))

    def test_bad_bullets_are_refused(self):
        for old, new in [("Severe. Two", "Awful. Two"), ("**Fix:** Local. Hold the lock in a finally block.", ""),
                         ("Rare. Needs two nodes writing at once.", "Unknown. Nobody knows."),
                         ("Rare. Needs two nodes writing at once.", "Rare."),
                         ("[Open Question]", "[Blocker]")]:
            with self.subTest(new=new), self.assertRaises(ratings.ReportError):
                ratings.rate(REPORT.replace(old, new, 1), RULES)

    def test_main_writes_the_ratings_and_status_blocks(self):
        text = REPORT.replace("### 1.3", "### 1.2 Summary\n\n<!-- status:begin -->\n<!-- status:end -->\n\n### 1.3")
        text = text.replace("- **Problem:** The lock", "- **At abc1234:** FIXED. The lock is released now.\n"
                                                       "- **Problem:** The lock")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "review.md"
            path.write_text(text)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, ratings.main([str(path)]))
            out = path.read_text()
        self.assertIn("| High | 2.1 |", out)
        self.assertIn("| Low | 2.2 |", out)
        self.assertIn("| Disproven | 2.4 |", out)
        self.assertIn("| FIXED | 0 | 1 | 0 | 1 |", out)
        self.assertIn("  - 2.2 (not graded): A docstring is wrong.", out)

    def test_a_malformed_grade_is_refused(self):
        bad = REPORT.replace("- **Problem:**", "- **At abc1234:** GONE. It went.\n- **Problem:**")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "review.md"
            path.write_text(bad.replace("<!-- ratings:end -->", "<!-- ratings:end -->\n<!-- status:begin -->\n"
                                                                  "<!-- status:end -->"))
            with redirect_stderr(io.StringIO()):
                self.assertEqual(1, ratings.main([str(path)]))


if __name__ == "__main__":
    unittest.main()
