#!/usr/bin/env python3
"""Papermorph — turn a book.json into a single self-contained interactive HTML book.

Usage:
    python3 build.py my-book.json            # writes my-book.html next to it
    python3 build.py my-book.json out.html   # writes out.html

The book is verified before building (structure, quiz integrity, tables,
labs, arithmetic claims in the text, explicit "checks" — see verify.py).
Errors abort the build; warnings are printed and the build continues.
Flags: --no-verify skips verification, --strict makes warnings abort too.

The book.json format (see papermorph/example-book.json and
docs/book-json-reference.md):
    title, subtitle, author, lessons[] with sections[].
Section keys are optional and composable:
    body (HTML), arabic (simple Arabic explanation, collapsible),
    alert {kind, text}, table {headers, rows},
    lab_gate {title, hint, gate}, lab_ohm {title, hint}, lab_converter {title, hint}
A lesson may also carry quiz[]: {q, options[], correct (0-based), explain}.

Output is one .html file: Papermorph CSS + JS inlined, no network needed,
works offline, fits a phone screen (see papermorph.css guardrails).
"""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_asset(name):
    return (HERE / name).read_text(encoding="utf-8")


def gate_table(gate):
    """Truth table rows for a gate, as (a, b, y) strings."""
    rows = {
        "AND": [("0", "0", "0"), ("0", "1", "0"), ("1", "0", "0"), ("1", "1", "1")],
        "OR": [("0", "0", "0"), ("0", "1", "1"), ("1", "0", "1"), ("1", "1", "1")],
        "NAND": [("0", "0", "1"), ("0", "1", "1"), ("1", "0", "1"), ("1", "1", "0")],
        "NOR": [("0", "0", "1"), ("0", "1", "0"), ("1", "0", "0"), ("1", "1", "0")],
        "XOR": [("0", "0", "0"), ("0", "1", "1"), ("1", "0", "1"), ("1", "1", "0")],
        "XNOR": [("0", "0", "1"), ("0", "1", "0"), ("1", "0", "0"), ("1", "1", "1")],
        "NOT": [("0", "-", "1"), ("1", "-", "0")],
    }
    return rows.get(gate.upper(), rows["AND"])


def render_table(table):
    headers = "".join(f"<th>{escape(h)}</th>" for h in table.get("headers", []))
    body_rows = ""
    for row in table.get("rows", []):
        body_rows += "<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in row) + "</tr>"
    return f'<div class="table-scroll"><table><thead><tr>{headers}</tr></thead><tbody>{body_rows}</tbody></table></div>'


def render_gate_lab(lab):
    gate = lab.get("gate", "AND").upper()
    rows = ""
    for a, b, y in gate_table(gate):
        rows += f'<tr data-a="{a}" data-b="{b}"><td>{a}</td><td>{b}</td><td>{y}</td></tr>'
    b_btn = "" if gate == "NOT" else '<button data-in="b">B = 0</button>'
    return f"""
<div class="lab gate" data-gate="{escape(gate)}">
  <h4>{escape(lab.get("title", gate + " gate"))}</h4>
  <p class="hint">{escape(lab.get("hint", "Tap A and B to try every input combination. The LED is the output Y."))}</p>
  <div class="switch"><button data-in="a">A = 0</button><span>A</span></div>
  {f'<div class="switch">{b_btn}<span>B</span></div>' if b_btn else ""}
  <div style="margin:12px 0"><span class="led" data-out></span> <strong data-y>Y = 0</strong></div>
  <div class="table-scroll"><table data-truth>
    <thead><tr><th>A</th><th>B</th><th>Y</th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
</div>"""


def render_ohm_lab(lab):
    return f"""
<div class="lab ohm">
  <h4>{escape(lab.get("title", "Ohm's Law calculator"))}</h4>
  <p class="hint">{escape(lab.get("hint", "Move the sliders. Current I = V ÷ R, power P = V × I."))}</p>
  <label class="field">Voltage: <span data-v-label>5 V</span></label>
  <input type="range" data-v min="1" max="12" step="0.5" value="5">
  <label class="field">Resistance: <span data-r-label>1000 Ω</span></label>
  <input type="range" data-r min="100" max="10000" step="100" value="1000">
  <div class="readout" data-out></div>
</div>"""


def render_converter_lab(lab):
    return f"""
<div class="lab converter">
  <h4>{escape(lab.get("title", "Number-system converter"))}</h4>
  <p class="hint">{escape(lab.get("hint", "Type in any box — the other two update instantly."))}</p>
  <label class="field">Decimal</label><input type="number" data-dec value="13">
  <label class="field">Binary</label><input type="text" data-bin value="1101">
  <label class="field">Hexadecimal</label><input type="text" data-hex value="D">
  <div class="readout" data-out></div>
</div>"""


def render_section(sec):
    parts = []
    if sec.get("heading"):
        parts.append(f"<h3>{escape(sec['heading'])}</h3>")
    if sec.get("body"):
        parts.append(sec["body"])  # author-supplied HTML, trusted
    if sec.get("arabic"):
        parts.append(
            '<details class="ar"><summary>شرح مبسط بالعربي</summary>'
            f'<div class="ar-body">{escape(sec["arabic"])}</div></details>'
        )
    if sec.get("alert"):
        a = sec["alert"]
        parts.append(f'<div class="alert {escape(a.get("kind", "blue"))}">{escape(a.get("text", ""))}</div>')
    if sec.get("table"):
        parts.append(render_table(sec["table"]))
    if sec.get("lab_gate"):
        parts.append(render_gate_lab(sec["lab_gate"]))
    if sec.get("lab_ohm"):
        parts.append(render_ohm_lab(sec["lab_ohm"]))
    if sec.get("lab_converter"):
        parts.append(render_converter_lab(sec["lab_converter"]))
    return "\n".join(parts)


def render_quiz(quiz):
    if not quiz:
        return ""
    items = []
    for i, q in enumerate(quiz, 1):
        opts = ""
        for j, opt in enumerate(q["options"]):
            opts += f'<button data-correct="{"1" if j == q["correct"] else "0"}">{escape(opt)}</button>'
        explain = q.get("explain")
        fb = f'<details class="ans"><summary>Why?</summary><div class="ans-body">{escape(explain)}</div></details>' if explain else ""
        items.append(
            f'<div class="q"><p>Q{i}. {escape(q["q"])}</p><div class="opts">{opts}</div>'
            f'<div class="fb"></div>{fb}</div>'
        )
    return f'<div class="quiz"><h3>Check yourself</h3>{"".join(items)}<p class="score" data-score></p></div>'


def render_lesson(lesson, idx):
    lid = lesson.get("id", f"lesson-{idx}")
    meta_bits = [b for b in (lesson.get("time"), lesson.get("place")) if b]
    meta = f'<p class="meta">{" · ".join(escape(b) for b in meta_bits)}</p>' if meta_bits else ""
    objectives = ""
    if lesson.get("objectives"):
        objectives = "<ul>" + "".join(f"<li>{escape(o)}</li>" for o in lesson["objectives"]) + "</ul>"
    sections = "\n".join(render_section(s) for s in lesson.get("sections", []))
    quiz = render_quiz(lesson.get("quiz", []))
    done = f'<label style="display:block;margin-top:20px"><input type="checkbox" class="done-toggle" data-lesson="{escape(lid)}"> I finished this lesson</label>'
    return (
        f'<section class="lesson" id="{escape(lid)}"><h2>Lesson {idx}: {escape(lesson.get("title", ""))}</h2>'
        f"{meta}{objectives}{sections}{quiz}{done}</section>"
    )


def render_glossary(glossary):
    if not glossary:
        return ""
    items = "".join(
        f'<dt>{escape(g["term"])}</dt><dd>{escape(g["definition"])}</dd>' for g in glossary
    )
    return f"""
<section class="lesson glossary"><h2>Glossary</h2>
<input type="text" placeholder="Search a term…" aria-label="Search glossary">
<dl>{items}</dl></section>"""


def build(book):
    css = read_asset("papermorph.css")
    js = read_asset("papermorph.js")
    lessons = book.get("lessons", [])
    nav = "".join(
        f'<a href="#{escape(l.get("id", f"lesson-{i}"))}">Lesson {i}</a>'
        for i, l in enumerate(lessons, 1)
    )
    body = "\n".join(render_lesson(l, i) for i, l in enumerate(lessons, 1))
    glossary = render_glossary(book.get("glossary", []))
    slug = escape(book.get("slug", "book"))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(book.get("title", "Interactive Book"))}</title>
<style>{css}</style>
</head>
<body data-book="{slug}">
<div class="wrap">
<header class="hero">
  <div class="kicker">Papermorph · Interactive Book</div>
  <h1>{escape(book.get("title", "Interactive Book"))}</h1>
  <p class="sub">{escape(book.get("subtitle", ""))}</p>
  <div class="progress"><div id="progress-bar"></div></div>
  <div class="progress-label" id="progress-label"></div>
  <nav class="lessons">{nav}</nav>
</header>
{body}
{glossary}
<footer>Built with Papermorph — github.com/ahmdmusa/papermorph · {escape(book.get("author", ""))}</footer>
</div>
<script>{js}</script>
</body>
</html>
"""


def _load_verify():
    import importlib.util
    spec = importlib.util.spec_from_file_location("papermorph_verify", HERE / "verify.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    flags = {"--no-verify", "--strict"}
    args = [a for a in argv[1:] if a not in flags]
    if not args:
        print("Usage: python3 build.py book.json [output.html] [--no-verify] [--strict]",
              file=sys.stderr)
        print("       python3 build.py book.json --papermorph outdir/", file=sys.stderr)
        return 2
    src = Path(args[0])
    book = json.loads(src.read_text(encoding="utf-8"))
    if "--no-verify" not in argv:
        verify = _load_verify()
        errors, warnings = verify.verify_book(book)
        if errors or warnings:
            print(verify.format_report(errors, warnings, src.name), file=sys.stderr)
        if errors or ("--strict" in argv and warnings):
            print("Build aborted: fix the verification problems above "
                  "(or pass --no-verify to skip).", file=sys.stderr)
            return 1
    if "--papermorph" in args:
        outdir = Path(args[args.index("--papermorph") + 1])
        pm_build(book, outdir)
        print(f"Wrote Papermorph book to {outdir}/ ({len(book.get('lessons', []))} chapters)")
        return 0
    out = Path(args[1]) if len(args) > 1 else src.with_suffix(".html")
    out.write_text(build(book), encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB, {len(book.get('lessons', []))} lessons)")
    return 0


# ---------------------------------------------------------------------------
# Papermorph-format output (--papermorph)
#
# Emits a real Papermorph book that runs on the vendored upstream engine
# (engine/): a contents page (Contents.book), a lib/ copy of the engine with
# a white Apple-style book.css, and one chNN/index.html chapter per lesson.
# Every beat is silent ({ dur }) — no MP3 narration needed; narration can be
# added later with the upstream tts.py (Edge TTS, free). Question beats use
# the engine's own quiz()/choice() API. Verified against upstream
# engine.md, questions.md and site/elementary-algebra/ch01/index.html.
# ---------------------------------------------------------------------------
import re
import shutil

ENGINE_DIR = HERE.parent / "engine"
ENGINE_FILES = ["engine.js", "engine.css", "math.js", "contents.js", "contents.css",
                "units.js", "units.css", "volume.js", "volume.css"]

PM_BOOK_CSS = """/* This book's own settings — bright pure-white Apple style, after the
   upstream book.css template. The engine files next to this one are the
   same in every book; this file is this book's. */
:root {
  --page: #ffffff; --board: #ffffff; --panel: #ffffff; --edge: #e5e5ea;
  --chalk: #1d1d1f; --dim: #6e6e73; --faint: #aeaeb2;
  --task: #0071e3; --quiz: #0071e3; --good: #1d9e57; --bad: #d92d20;
  --on-fill: #ffffff; --vignette: rgba(0, 0, 0, .04); color-scheme: light;
  --rule: #f5f5f7; --track: #f5f5f7; --track-ask: #e8f2fd;
  --bar-edge: #e5e5ea; --hover: #f5f5f7; --veil: #ffffff;
}
"""


def _plain(html_text):
    text = re.sub(r"<[^>]+>", " ", html_text or "")
    text = (text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            .replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " "))
    return " ".join(text.split())


def _wrap(text, width=58):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines or [""]


def _js(s):
    return json.dumps(s, ensure_ascii=False)


def _minutes(time_str):
    m = re.search(r"(\d+)", time_str or "")
    return int(m.group(1)) if m else 10


def _text_beat(beat_id, title, heading, lines, dur=10, arabic=None):
    """A silent beat that draws heading + wrapped text lines on the stage."""
    draw = [f"const p = panel(0);",
            f"header(p, {_js(heading)}, .2);"]
    y = 300
    for line in lines[:8]:
        draw.append(f"show(T(p, {_js(line)}, {{ x: 800, y: {y}, size: 32, anchor: 'middle', o: 0 }}), .4, .6);")
        y += 54
    if arabic:
        draw.append(f"show(T(p, {_js('شرح مبسط بالعربي')}, {{ x: 800, y: {y + 10}, size: 26, fill: COL.dim, anchor: 'middle', o: 0 }}), .6, .6);")
        y += 64
        for line in _wrap(arabic, 52)[:3]:
            draw.append(f"show(T(p, {_js(line)}, {{ x: 800, y: {y}, size: 30, anchor: 'middle', o: 0 }}), .8, .6);")
            y += 48
    body = "\n    ".join(draw)
    return f"['{beat_id}', {_js(title)}, (m, D) => {{\n    {body}\n  }}, {{ dur: {dur} }}]"


def _choice_q(qid, prompt, options, right, why, wrong_why=None):
    opts = ", ".join(_js(o) for o in options)
    wrongs = ", ".join(_js(wrong_why or "Not quite — check the lesson above.") for _ in options)
    return ("{ id: " + _js(qid) + ", prompt: [" + _js(prompt) + "], "
            f"build: choice([{opts}], {right}, {_js(why)}, [{wrongs}]) }}")


def _ask_beat(beat_id, title, questions, dur=120):
    qs = ",\n      ".join(questions)
    return (f"['{beat_id}', {_js(title)}, () => {{}}, {{ dur: {dur}, "
            f"ask: done => quiz(BAND, [\n      {qs}\n    ], done) }}]")


def _pm_chapter(book, lesson, idx, total):
    n = idx + 1
    nxt = f"{{ next: '../ch{n + 1:02d}/' }}" if n < total else "{}"
    nxt_line = f", next: '../ch{n + 1:02d}/'" if n < total else ""
    beats = []
    beats.append(
        "['intro', 'Title', (m, D) => {\n"
        "    const p = panel(0);\n"
        f"    show(T(p, {_js(lesson.get('title', ''))}, {{ x: 800, y: 400, size: 84, weight: 600, anchor: 'middle', o: 0 }}), .4, .8);\n"
        f"    show(T(p, {_js('Lesson ' + str(n) + ' · ' + (lesson.get('time') or ''))}, {{ x: 800, y: 500, size: 34, fill: COL.dim, anchor: 'middle', o: 0 }}), .8, .6);\n"
        "  }, { dur: 6 }]"
    )
    for si, sec in enumerate(lesson.get("sections", []), 1):
        lines = _wrap(_plain(sec.get("body", "")), 58)
        if sec.get("table"):
            t = sec["table"]
            lines = ["  |  ".join(t.get("headers", []))] + ["  |  ".join(str(c) for c in r) for r in t.get("rows", [])]
        beats.append(_text_beat(f"s{si}", sec.get("heading") or lesson.get("title", ""),
                                sec.get("heading") or lesson.get("title", ""), lines,
                                dur=10, arabic=sec.get("arabic")))
        if sec.get("lab_gate"):
            gate = sec["lab_gate"].get("gate", "AND").upper()
            qs = []
            for ri, (a, b, y) in enumerate(gate_table(gate), 1):
                opts = ["0", "1"]
                qs.append(_choice_q(f"c{n}-g{si}-{ri}",
                                    f"{gate} gate: A = {a}, B = {b} — what is Y?",
                                    opts, int(y),
                                    f"From the {gate} truth table: A = {a}, B = {b} gives Y = {y}.",
                                    f"Check the {gate} truth-table row for A = {a}, B = {b}."))
            beats.append(_ask_beat(f"q-gate{si}", f"{gate} gate — quick check", qs, dur=120))
        if sec.get("lab_ohm"):
            qs = [
                _choice_q(f"c{n}-ohm1", "A 5 V battery drives a 1000 Ω resistor. What is the current?",
                          ["5 mA", "50 mA", "0.5 mA"], 0,
                          "I = V ÷ R = 5 ÷ 1000 = 0.005 A = 5 mA."),
                _choice_q(f"c{n}-ohm2", "A 9 V battery drives a 3000 Ω resistor. What is the current?",
                          ["3 mA", "30 mA", "0.3 mA"], 0,
                          "I = V ÷ R = 9 ÷ 3000 = 0.003 A = 3 mA."),
            ]
            beats.append(_ask_beat(f"q-ohm{si}", "Ohm's Law — quick check", qs, dur=120))
        if sec.get("lab_converter"):
            qs = [
                _choice_q(f"c{n}-conv1", "What is 13 in binary?",
                          ["1101", "1011", "1110"], 0,
                          "13 = 8 + 4 + 1 = 1101₂."),
                _choice_q(f"c{n}-conv2", "What is 26 in hexadecimal?",
                          ["1A", "2A", "16"], 0,
                          "26 = 16 + 10, and 10 is A in hex, so 26 = 1A₁₆."),
            ]
            beats.append(_ask_beat(f"q-conv{si}", "Number systems — quick check", qs, dur=120))
    quiz = lesson.get("quiz", [])
    if quiz:
        qs = []
        for qi, q in enumerate(quiz, 1):
            qs.append(_choice_q(f"c{n}-q{qi}", q["q"], q["options"], q["correct"],
                                q.get("explain") or "That is the correct answer.",
                                ("Not quite. " + q["explain"]) if q.get("explain") else None))
        beats.append(_ask_beat("q-final", "Check yourself", qs, dur=180))
    wrap_lines = _wrap(" ".join(lesson.get("objectives", []) or ["Lesson complete."]), 58)
    beats.append(_text_beat("wrap", "Takeaways", "Takeaways", wrap_lines[:4], dur=6))
    beats_js = ",\n  ".join(beats)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(lesson.get('title', ''))} — {escape(book.get('title', ''))}</title>
<link rel="stylesheet" href="../lib/engine.css">
<link rel="expect" href="#bar" blocking="render">
</head>
<body>
<script src="../lib/engine.js"></script>
<script>
'use strict';
const CHAPTER = {{ number: {n}, title: {_js(lesson.get('title', ''))}, minutes: {_minutes(lesson.get('time', ''))}{nxt_line} }};
const BEATS = [
  {beats_js}
];
boot();
</script>
</body>
</html>
"""


def _pm_contents(book):
    lessons = book.get("lessons", [])
    units = ",\n    ".join(
        "[" + _js(l.get("title", "")) + ", " + str(_minutes(l.get("time", ""))) + "]"
        for l in lessons
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(book.get('title', ''))} — Papermorph</title>
<meta name="description" content="{escape(book.get('subtitle', ''))}">
<link rel="stylesheet" href="lib/units.css">
<link rel="stylesheet" href="lib/contents.css">
<script src="lib/units.js"></script>
<script src="lib/contents.js"></script>
<link rel="expect" href="#ch01" blocking="render">
</head>
<body>
<section id="cover">
  <div class="chalk" aria-hidden="true"></div>
  <svg class="mascot draw" id="guide" width="210" height="147" aria-hidden="true"></svg>
  <h1>{escape(book.get('title', ''))}</h1>
  <p class="kicker">An interactive Papermorph book</p>
  <p class="lede">{escape(book.get('subtitle', ''))}</p>
  <div class="acts">
    <a class="btn go" href="#contents" data-t="open">Open the book<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 2.5 11.5 8 6 13.5 4.6 12.1 8.7 8 4.6 3.9z"/></svg></a>
    <a class="btn quiet" id="resume" hidden></a>
  </div>
  <p class="meta" id="meta"></p>
</section>
<main id="contents">
  <header class="top">
    <a class="home" href="#book" aria-label="Back to the cover" data-t-label="toCover"><svg class="mascot" id="guideSmall" width="52" height="36" aria-hidden="true"></svg><strong>{escape(book.get('title', ''))}</strong></a>
    <span class="prog" id="prog"></span>
  </header>
  <div id="units"></div>
</main>
<script>
Contents.book({{
  start: {{ unit: 1, chapter: 1, label: 1 }},
  units: [
    ['Lessons', [{units}]]
  ],
  hues: ['#0071e3', '#30d158', '#0a84ff', '#ff9f0a', '#af52de'],
}});
</script>
</body>
</html>
"""


def pm_build(book, outdir):
    outdir = Path(outdir)
    lib = outdir / "lib"
    lib.mkdir(parents=True, exist_ok=True)
    for name in ENGINE_FILES:
        src = ENGINE_DIR / name
        if src.exists():
            shutil.copyfile(src, lib / name)
    (lib / "book.css").write_text(PM_BOOK_CSS, encoding="utf-8")
    (outdir / "index.html").write_text(_pm_contents(book), encoding="utf-8")
    for i, lesson in enumerate(book.get("lessons", [])):
        ch = outdir / f"ch{i + 1:02d}"
        ch.mkdir(parents=True, exist_ok=True)
        (ch / "index.html").write_text(
            _pm_chapter(book, lesson, i, len(book["lessons"])), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
