#!/usr/bin/env python3
"""Tests for verify.py and its wiring into build.py. Stdlib only.

Run: python3 -m unittest papermorph.test_verify  (from repo root)
 or: python3 papermorph/test_verify.py
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify  # noqa: E402

EXAMPLE = json.loads((HERE / "example-book.json").read_text(encoding="utf-8"))


def book_with(section=None, quiz=None):
    book = {"title": "T", "lessons": [{"title": "L", "sections": [], "quiz": []}]}
    if section is not None:
        book["lessons"][0]["sections"] = [section]
    if quiz is not None:
        book["lessons"][0]["quiz"] = [quiz]
    return book


class ExampleBookTest(unittest.TestCase):
    def test_example_book_passes_clean(self):
        errors, warnings = verify.verify_book(copy.deepcopy(EXAMPLE))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])


class ArithmeticClaimsTest(unittest.TestCase):
    def test_wrong_claim_caught(self):
        book = book_with(section={"body": "<p>Current: 5 ÷ 1000 = 0.05 A.</p>"})
        errors, _ = verify.verify_book(book)
        self.assertTrue(any("wrong arithmetic" in e and "0.05" in e for e in errors), errors)

    def test_correct_claims_pass(self):
        body = ("<p>I = V ÷ R = 5 ÷ 1000 = 0.005 A = 5 mA. "
                "Also 3 x 4 = 12, 10 - 4 = 6, 2 + 3 = 5, 1 / 3 = 0.33.</p>")
        errors, warnings = verify.verify_book(book_with(section={"body": body}))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_wrong_claim_in_quiz_explain_caught(self):
        quiz = {"q": "What is 6 × 7?", "options": ["42", "41"], "correct": 0,
                "explain": "6 × 7 = 41."}
        errors, _ = verify.verify_book(book_with(quiz=quiz))
        self.assertTrue(any("quiz 1 explain" in e for e in errors), errors)

    def test_chained_equality_not_false_positive(self):
        body = "13 = 8 + 4 + 1 = 1101 in binary. I = V ÷ R = 5 ÷ 1000 = 0.005 A."
        errors, warnings = verify.verify_book(book_with(section={"body": body}))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_division_by_zero_caught(self):
        errors, _ = verify.verify_book(book_with(section={"body": "5 / 0 = 0"}))
        self.assertTrue(any("division by zero" in e for e in errors), errors)

    def test_double_equals_caught(self):
        errors, _ = verify.verify_book(book_with(section={"body": "I = = 5 mA"}))
        self.assertTrue(any("= =" in e for e in errors), errors)


class QuizIntegrityTest(unittest.TestCase):
    def test_bad_correct_index_caught(self):
        quiz = {"q": "Q?", "options": ["a", "b"], "correct": 2, "explain": "x"}
        errors, _ = verify.verify_book(book_with(quiz=quiz))
        self.assertTrue(any("out of range" in e for e in errors), errors)

    def test_duplicate_options_caught(self):
        quiz = {"q": "Q?", "options": ["5 mA", "5  mA", "50 mA"],
                "correct": 0, "explain": "x"}
        errors, _ = verify.verify_book(book_with(quiz=quiz))
        self.assertTrue(any("duplicate options" in e for e in errors), errors)

    def test_missing_explain_warns(self):
        quiz = {"q": "Q?", "options": ["a", "b"], "correct": 0}
        errors, warnings = verify.verify_book(book_with(quiz=quiz))
        self.assertEqual(errors, [])
        self.assertTrue(any("explain" in w for w in warnings), warnings)


class StructureTest(unittest.TestCase):
    def test_table_row_mismatch_caught(self):
        sec = {"table": {"headers": ["A", "B", "Y"], "rows": [["0", "1", "0"], ["1", "1"]]}}
        errors, _ = verify.verify_book(book_with(section=sec))
        self.assertTrue(any("table row 2" in e for e in errors), errors)

    def test_invalid_gate_caught(self):
        sec = {"lab_gate": {"gate": "XAND", "title": "t"}}
        errors, _ = verify.verify_book(book_with(section=sec))
        self.assertTrue(any("invalid gate" in e for e in errors), errors)

    def test_unknown_section_key_warns(self):
        errors, warnings = verify.verify_book(book_with(section={"video": "x.mp4"}))
        self.assertEqual(errors, [])
        self.assertTrue(any("unknown section key" in w for w in warnings), warnings)

    def test_missing_title_and_lessons(self):
        errors, _ = verify.verify_book({})
        self.assertTrue(any("title" in e for e in errors), errors)
        self.assertTrue(any("lessons" in e for e in errors), errors)


class ExplicitChecksTest(unittest.TestCase):
    def test_checks_pass(self):
        sec = {"body": "x", "checks": [{"expr": "5 / 1000", "expect": 0.005},
                                        {"expr": "2 ** 8", "expect": 256}]}
        errors, _ = verify.verify_book(book_with(section=sec))
        self.assertEqual(errors, [])

    def test_checks_fail(self):
        quiz = {"q": "Q?", "options": ["a", "b"], "correct": 0, "explain": "x",
                "checks": [{"expr": "9 / 3000", "expect": 0.03}]}
        errors, _ = verify.verify_book(book_with(quiz=quiz))
        self.assertTrue(any("checks[1]" in e for e in errors), errors)

    def test_checks_reject_non_arithmetic(self):
        sec = {"checks": [{"expr": "__import__('os').getcwd()", "expect": 0}]}
        errors, _ = verify.verify_book(book_with(section=sec))
        self.assertTrue(any("cannot evaluate" in e for e in errors), errors)


class BuildWiringTest(unittest.TestCase):
    def run_build(self, book, *flags):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "book.json"
            out = Path(td) / "book.html"
            src.write_text(json.dumps(book), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(HERE / "build.py"), str(src), str(out), *flags],
                capture_output=True, text=True)
            return proc, out.exists()

    def test_build_example_end_to_end(self):
        proc, exists = self.run_build(copy.deepcopy(EXAMPLE))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(exists)

    def test_build_aborts_on_error(self):
        book = book_with(section={"body": "2 + 2 = 5"})
        proc, exists = self.run_build(book)
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse(exists)
        self.assertIn("wrong arithmetic", proc.stderr)

    def test_no_verify_flag_skips(self):
        book = book_with(section={"body": "2 + 2 = 5"})
        proc, exists = self.run_build(book, "--no-verify")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(exists)

    def test_strict_aborts_on_warning(self):
        quiz = {"q": "Q?", "options": ["a", "b"], "correct": 0}  # no explain
        proc, exists = self.run_build(book_with(quiz=quiz), "--strict")
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse(exists)


if __name__ == "__main__":
    unittest.main()
