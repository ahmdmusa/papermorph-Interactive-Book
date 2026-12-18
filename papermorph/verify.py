#!/usr/bin/env python3
"""Verify a Papermorph book.json before building it.

Usage:
    python3 papermorph/verify.py book.json [--strict]

Checks structure, quiz integrity, tables, labs, simple arithmetic claims
written in the text (``a op b = c``), and explicit ``checks`` entries.
Exits non-zero when there are errors (or warnings too, with --strict).

Explicit checks: any section or quiz question may carry

    "checks": [{"expr": "5 / 1000", "expect": 0.005},
               {"expr": "2 ** 8", "expect": 256, "tol": 0}]

``expr`` is evaluated with a small AST walker (arithmetic only, plus the
constants ``pi`` and ``e``) — never ``eval``. ``tol`` is an optional
absolute tolerance; without it, the result must match ``expect`` to the
precision ``expect`` is written with.
"""
import ast
import json
import math
import re
import sys
from html import unescape
from pathlib import Path

GATES = {"AND", "OR", "NAND", "NOR", "XOR", "XNOR", "NOT"}
SECTION_KEYS = {"heading", "body", "arabic", "alert", "table",
                "lab_gate", "lab_ohm", "lab_converter", "checks"}
ALERT_KINDS = {"red", "blue", "green"}

_NUM = r"-?\d[\d,]*(?:\.\d+)?(?:[eE][+-]?\d+)?"
# a op b = c, not glued to a preceding word/number (avoids v2.16-style text)
CLAIM_RE = re.compile(
    r"(?<![\w.])(" + _NUM + r")\s*([+\-*/x×÷])\s*(" + _NUM + r")\s*=\s*(" + _NUM + r")(?!\d)(?!\.\d)"
)
DOUBLE_EQ_RE = re.compile(r"=\s*=")
TAG_RE = re.compile(r"<[^>]+>")


def _num(text):
    return float(text.replace(",", ""))


def _tolerance(written, value):
    """Allow rounding to the precision the result is written with."""
    mantissa = written.replace(",", "").split("e")[0].split("E")[0]
    decimals = len(mantissa.split(".")[1]) if "." in mantissa else 0
    return 0.5 * 10 ** (-decimals) + 1e-9 * max(1.0, abs(value))


def _apply(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op in ("*", "x", "×"):
        return a * b
    if op in ("/", "÷"):
        return a / b
    raise ValueError(op)


def plain_text(text):
    return unescape(TAG_RE.sub(" ", text or ""))


def check_text_claims(text, where, errors, warnings):
    """Verify every simple 'a op b = c' claim written in one text field."""
    plain = plain_text(text)
    if DOUBLE_EQ_RE.search(plain):
        errors.append(f"{where}: broken formula pattern '= =' in text")
    if "=" in plain and any(ch.isdigit() for ch in plain):
        if plain.count("(") != plain.count(")"):
            warnings.append(f"{where}: unbalanced parentheses in text with a formula")
    for m in CLAIM_RE.finditer(plain):
        # Skip a match that starts mid-expression ("13 = 8 + 4 + 1 = 1101"
        # must not be read as "4 + 1 = 1101"); a preceding '=' is fine
        # ("I = V / R = 5 / 1000 = 0.005" should still be checked).
        before = plain[:m.start()].rstrip()
        if before and before[-1] in "+-*/×÷":
            continue
        a_s, op, b_s, c_s = m.groups()
        a, b, c = _num(a_s), _num(b_s), _num(c_s)
        claim = m.group(0).strip()
        if op in ("/", "÷") and b == 0:
            errors.append(f"{where}: division by zero in claim '{claim}'")
            continue
        got = _apply(op, a, b)
        if abs(got - c) > _tolerance(c_s, got):
            errors.append(
                f"{where}: wrong arithmetic '{claim}' "
                f"({a_s} {op} {b_s} = {got:g}, not {c_s})"
            )


# --- explicit checks -------------------------------------------------------

_BINOPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
           ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
           ast.FloorDiv: lambda a, b: a // b, ast.Mod: lambda a, b: a % b,
           ast.Pow: lambda a, b: a ** b}
_CONSTANTS = {"pi": math.pi, "e": math.e}


def eval_expr(expr):
    """Evaluate an arithmetic expression safely (no eval, no names but pi/e)."""
    tree = ast.parse(expr, mode="eval")

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = walk(node.operand)
            return v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
            return _BINOPS[type(node.op)](walk(node.left), walk(node.right))
        raise ValueError(f"unsupported expression element: {type(node).__name__}")

    return walk(tree)


def check_explicit_checks(owner, where, errors, warnings):
    checks = owner.get("checks")
    if checks is None:
        return
    if not isinstance(checks, list):
        errors.append(f"{where}: 'checks' must be a list of {{expr, expect}}")
        return
    for i, chk in enumerate(checks, 1):
        at = f"{where} checks[{i}]"
        if not isinstance(chk, dict) or "expr" not in chk or "expect" not in chk:
            errors.append(f"{at}: each check needs 'expr' and 'expect'")
            continue
        if not isinstance(chk["expect"], (int, float)) or isinstance(chk["expect"], bool):
            errors.append(f"{at}: 'expect' must be a number")
            continue
        try:
            got = eval_expr(str(chk["expr"]))
        except Exception as exc:  # syntax, unsupported node, div by zero
            errors.append(f"{at}: cannot evaluate expr {chk['expr']!r} ({exc})")
            continue
        tol = chk.get("tol")
        if tol is None:
            tol = _tolerance(repr(chk["expect"]), got)
        if abs(got - chk["expect"]) > tol:
            errors.append(
                f"{at}: {chk['expr']} = {got:g}, expected {chk['expect']:g}"
            )


# --- structure -------------------------------------------------------------

def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_lab(lab, kind, where, errors, warnings):
    if not isinstance(lab, dict):
        errors.append(f"{where}: {kind} must be an object")
        return
    if kind == "lab_gate":
        gate = lab.get("gate", "AND")
        if not isinstance(gate, str) or gate.upper() not in GATES:
            errors.append(
                f"{where}: invalid gate {gate!r} "
                f"(expected one of {', '.join(sorted(GATES))})"
            )
    # Optional numeric settings, if an author adds them, must be sane.
    for key, value in lab.items():
        if key in ("title", "hint", "gate"):
            continue
        if _is_number(value):
            if key in ("voltage", "resistance", "value", "start") and value < 0:
                errors.append(f"{where}: {kind}.{key} must not be negative ({value})")
            if key in ("min", "max") and value < 0:
                warnings.append(f"{where}: {kind}.{key} is negative ({value})")
        elif key not in ("checks",):
            warnings.append(f"{where}: unknown {kind} key {key!r}")
    if _is_number(lab.get("min")) and _is_number(lab.get("max")) \
            and lab["min"] >= lab["max"]:
        errors.append(f"{where}: {kind}.min must be below {kind}.max")


def check_section(sec, where, errors, warnings):
    if not isinstance(sec, dict):
        errors.append(f"{where}: section must be an object")
        return
    for key in sec:
        if key not in SECTION_KEYS:
            warnings.append(f"{where}: unknown section key {key!r}")
    for field in ("heading", "body", "arabic"):
        if field in sec:
            if not isinstance(sec[field], str):
                errors.append(f"{where}: '{field}' must be text")
            else:
                check_text_claims(sec[field], f"{where} {field}", errors, warnings)
    alert = sec.get("alert")
    if alert is not None:
        if not isinstance(alert, dict) or not isinstance(alert.get("text", ""), str):
            errors.append(f"{where}: alert must be {{kind, text}}")
        else:
            if alert.get("kind", "blue") not in ALERT_KINDS:
                warnings.append(f"{where}: unknown alert kind {alert.get('kind')!r}")
            check_text_claims(alert.get("text", ""), f"{where} alert", errors, warnings)
    table = sec.get("table")
    if table is not None:
        if not isinstance(table, dict):
            errors.append(f"{where}: table must be {{headers, rows}}")
        else:
            headers = table.get("headers", [])
            rows = table.get("rows", [])
            if not isinstance(headers, list) or not isinstance(rows, list):
                errors.append(f"{where}: table headers/rows must be lists")
            else:
                for ri, row in enumerate(rows, 1):
                    if not isinstance(row, list):
                        errors.append(f"{where} table row {ri}: must be a list")
                        continue
                    if headers and len(row) != len(headers):
                        errors.append(
                            f"{where} table row {ri}: {len(row)} cells, "
                            f"headers have {len(headers)}"
                        )
                    for cell in row:
                        check_text_claims(str(cell), f"{where} table row {ri}",
                                          errors, warnings)
                for h in headers:
                    check_text_claims(str(h), f"{where} table header", errors, warnings)
    for kind in ("lab_gate", "lab_ohm", "lab_converter"):
        if kind in sec:
            check_lab(sec[kind], kind, where, errors, warnings)
            if isinstance(sec[kind], dict):
                for field in ("title", "hint"):
                    if isinstance(sec[kind].get(field), str):
                        check_text_claims(sec[kind][field], f"{where} {kind} {field}",
                                          errors, warnings)
    check_explicit_checks(sec, where, errors, warnings)


def check_quiz_item(q, where, errors, warnings):
    if not isinstance(q, dict):
        errors.append(f"{where}: quiz item must be an object")
        return
    if not isinstance(q.get("q"), str) or not q["q"].strip():
        errors.append(f"{where}: quiz item needs a non-empty 'q'")
    else:
        check_text_claims(q["q"], f"{where} q", errors, warnings)
    options = q.get("options")
    if not isinstance(options, list) or len(options) < 2:
        errors.append(f"{where}: quiz needs at least 2 options")
        options = options if isinstance(options, list) else []
    seen = {}
    for oi, opt in enumerate(options):
        if not isinstance(opt, str):
            errors.append(f"{where}: option {oi} must be text")
            continue
        check_text_claims(opt, f"{where} option {oi}", errors, warnings)
        norm = " ".join(opt.split()).casefold()
        if norm in seen:
            errors.append(
                f"{where}: duplicate options {seen[norm]} and {oi} ({opt!r})"
            )
        seen.setdefault(norm, oi)
    correct = q.get("correct")
    if not isinstance(correct, int) or isinstance(correct, bool):
        errors.append(f"{where}: 'correct' must be a 0-based integer index")
    elif options and not 0 <= correct < len(options):
        errors.append(
            f"{where}: correct index {correct} out of range "
            f"for {len(options)} options"
        )
    if not q.get("explain"):
        warnings.append(f"{where}: no 'explain' for this quiz item")
    elif isinstance(q["explain"], str):
        check_text_claims(q["explain"], f"{where} explain", errors, warnings)
    check_explicit_checks(q, where, errors, warnings)


def verify_book(book):
    """Return (errors, warnings): lists of located message strings."""
    errors, warnings = [], []
    if not isinstance(book, dict):
        return ["book: top level must be an object"], warnings
    if not isinstance(book.get("title"), str) or not book["title"].strip():
        errors.append("book: missing or empty 'title'")
    lessons = book.get("lessons")
    if not isinstance(lessons, list) or not lessons:
        errors.append("book: 'lessons' must be a non-empty list")
        lessons = lessons if isinstance(lessons, list) else []
    seen_ids = {}
    for li, lesson in enumerate(lessons, 1):
        where = f"lesson {li}"
        if not isinstance(lesson, dict):
            errors.append(f"{where}: lesson must be an object")
            continue
        if lesson.get("title"):
            where = f"lesson {li} ({lesson['title']})"
        else:
            errors.append(f"{where}: missing lesson 'title'")
        lid = lesson.get("id")
        if lid is not None:
            if lid in seen_ids:
                warnings.append(f"{where}: duplicate lesson id {lid!r} "
                                f"(also lesson {seen_ids[lid]})")
            seen_ids.setdefault(lid, li)
        sections = lesson.get("sections")
        if not isinstance(sections, list):
            errors.append(f"{where}: 'sections' must be a list")
            sections = []
        elif not sections:
            warnings.append(f"{where}: lesson has no sections")
        for si, sec in enumerate(sections, 1):
            check_section(sec, f"{where} section {si}", errors, warnings)
        quiz = lesson.get("quiz", [])
        if not isinstance(quiz, list):
            errors.append(f"{where}: 'quiz' must be a list")
        else:
            for qi, q in enumerate(quiz, 1):
                check_quiz_item(q, f"{where} quiz {qi}", errors, warnings)
        check_explicit_checks(lesson, where, errors, warnings)
    glossary = book.get("glossary", [])
    if not isinstance(glossary, list):
        warnings.append("book: 'glossary' should be a list")
    else:
        for gi, g in enumerate(glossary, 1):
            if not isinstance(g, dict) or not g.get("term") or not g.get("definition"):
                warnings.append(f"glossary {gi}: needs 'term' and 'definition'")
    return errors, warnings


def format_report(errors, warnings, source="book"):
    lines = [f"ERROR {e}" for e in errors]
    lines += [f"WARNING {w}" for w in warnings]
    lines.append(
        f"Verification of {source}: {len(errors)} error(s), "
        f"{len(warnings)} warning(s)"
    )
    return "\n".join(lines)


def main(argv):
    args = [a for a in argv[1:] if a != "--strict"]
    strict = "--strict" in argv[1:]
    if len(args) != 1:
        print("Usage: python3 papermorph/verify.py book.json [--strict]",
              file=sys.stderr)
        return 2
    src = Path(args[0])
    try:
        book = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR cannot read {src}: {exc}", file=sys.stderr)
        return 1
    errors, warnings = verify_book(book)
    print(format_report(errors, warnings, src.name),
          file=sys.stderr if errors or (strict and warnings) else sys.stdout)
    if errors or (strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
