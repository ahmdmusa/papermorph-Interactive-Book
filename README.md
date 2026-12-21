# Interactive Book: a builder on the Papermorph engine

Built on [Papermorph](https://github.com/DozenTwelve/Papermorph) — this is an independent builder on the Papermorph engine, not the official Papermorph project. Turn **any book** into an **interactive book** — the same kind of book students actually open on their phones: clean bright-white Apple-style design, Arabic explanations in collapsible dropdowns, hands-on labs (logic-gate simulators, Ohm's-law calculator, number-system converter), quizzes with instant feedback, and a searchable glossary. One single `.html` file, works fully offline.

> Papermorph = "paper that morphs". Write your book once as a simple `book.json`, run one command, get an interactive book.

Thank you to the [Papermorph](https://github.com/DozenTwelve/Papermorph) team for listing this project under "Built on Papermorph" in their README. This builder started because my students needed books that work offline on a phone, and it means a lot to see that recognised upstream. The single-file route stays here, independent, and I will keep it verified and working.

## Live examples

| Book | Open it |
|---|---|
| **Electronics Basics (STEM G1) — Digital Systems Essentials: Interactive Theory Book** | [examples/Electronics-basics_STEM-G1/](examples/Electronics-basics_STEM-G1/) |
| **Electronics Practical (STEM G1) — Practical & Training Interactive Book** (11 lab sessions + smart-room alarm project) | [examples/Electronics-practical_STEM-G1/](examples/Electronics-practical_STEM-G1/) |
| **Physics (STEM G1) — Physical Measurements and Motion** (11 lessons, one interactive figure per lesson) | [examples/Physics_STEM-G1/](examples/Physics_STEM-G1/) |
| Demo book built from `papermorph/example-book.json` (single file) | [example-book.html](example-book.html) |
| Same demo book, built as a **full Papermorph book on the real engine** | [books/demo-switch/](books/demo-switch/) |

The Unit 3 books are finished, display-only examples — open the HTML to view them.

## See it in action — real experiments from the example books

![OR gate on a Tinkercad-style breadboard, with live truth table](examples/Electronics-practical_STEM-G1/screenshots/04-or-gate-breadboard.png)

![Free-fall animation, mid-fall](examples/Physics_STEM-G1/screenshots/04-free-fall.png)

![Mass vs weight — spring balance on the Moon](examples/Physics_STEM-G1/screenshots/06-mass-weight.png)

![Ohm's Law sliders](examples/Electronics-basics_STEM-G1/screenshots/02-ohms-law.png)

![LED circuit on a Tinkercad-style breadboard](examples/Electronics-practical_STEM-G1/screenshots/03-led-breadboard.png)

The examples are live on GitHub Pages at `https://ahmdmusa.github.io/papermorph-Interactive-Book/`.

## Make your own book in 3 steps

```bash
# 1. Copy the example and edit it (title, lessons, sections, quiz)
cp papermorph/example-book.json my-book.json

# 2a. Build it as ONE self-contained HTML file, no internet needed
python3 papermorph/build.py my-book.json

# 2b. …or build it as a full Papermorph book on the real engine:
#     animated SVG-stage chapters with beats, quick checks and a contents
#     page — the same format as papermorph.diamonddoge.org
python3 papermorph/build.py my-book.json --papermorph books/my-book

# 3. Open my-book.html (or books/my-book/index.html) in any browser,
#    or share it (Drive, GitHub Pages, …)
```

No install, no dependencies — Python 3 only. Full guide: [docs/how-to-make-your-own-book.md](docs/how-to-make-your-own-book.md). Field reference: [docs/book-json-reference.md](docs/book-json-reference.md) and the JSON Schema in [papermorph/book.schema.json](papermorph/book.schema.json).

## The engine

This repo is a **modified clone of Papermorph** ([DozenTwelve/Papermorph](https://github.com/DozenTwelve/Papermorph), MIT) with the **full engine** vendored in [`engine/`](engine/) — the real player: 1600×900 SVG stage, beats timeline, drawing API, question types (`choice`, `blanks`, `tap`, `grid`, …), player bar, captions, progress. It is pinned to upstream `engine-v2.17` (re-synced verbatim from the `engine-v2.17` tag on 21 Dec 2026; quiz band card fix, upstream PR #66); see [`engine/README.md`](engine/README.md) for attribution and the "never edit by hand" rule.

Two ways to build on it:

- **Single-file mode** (`build.py book.json`): one `.html` with Papermorph's own generic components inlined — fastest way to share a book anywhere.
- **Papermorph mode** (`build.py book.json --papermorph books/<slug>`): a real Papermorph book — `index.html` contents page (`Contents.book`), a `lib/` copy of the engine with a bright-white Apple-style `book.css`, and one `chNN/index.html` chapter per lesson. Beats are silent (`{ dur }`) so **no MP3 narration is needed**; narration can be added later with upstream `tts.py` (Edge TTS, free). A generated example lives in [`books/demo-switch/`](books/demo-switch/).

## The prompt — build a book with an AI

[`PROMPT.md`](PROMPT.md) is the complete specification for turning **any**
book into an interactive book with this system: every feature, every
interactive form (gate simulators, schematic/breadboard labs, quizzes,
worksheets, checklists, test-case builders…), the design and language
rules, and the verification checklist. Copy the whole file into your AI
assistant together with the book you want to convert, and it will build
the book the Papermorph way.

## What a book can contain

- **Lessons** with objectives, time, and a "I finished this lesson" checkbox — progress is saved on the reader's device and shown as a progress bar.
- **Sections**: text (the book's language, e.g. English), tables, safety notes.
- **شرح مبسط بالعربي** — simple Arabic explanations inside a collapsible dropdown (`"arabic"` field), so the book language stays untouched.
- **Labs** (no code needed, just one field):
  - `lab_gate` — interactive AND / OR / NOT / NAND / NOR / XOR / XNOR simulator with a live truth table.
  - `lab_ohm` — Ohm's-law calculator with sliders (V, R → I, P).
  - `lab_converter` — decimal ↔ binary ↔ hexadecimal converter.
- **Quiz** per lesson with instant feedback, explanation, and a live score.
- **Glossary** with live search.

## Design rules (baked into the template)

- Bright pure-white, Apple-style: white background, near-black text, one restrained blue accent, generous whitespace.
- **No logos, no clutter** — clean and organised.
- **Mobile-first**: everything fits a 360 px phone screen. Tables scroll inside their own box, long words wrap, nothing overflows horizontally. See `papermorph/papermorph.css`.
- Single file output: CSS and JS are inlined, so the book works offline from a laptop, a phone, or a shared Drive link.

## Repo layout

```
papermorph/
  build.py            # the generator: book.json -> single .html, or --papermorph -> full engine book
  papermorph.css      # Apple-white theme + mobile guardrails (single-file mode)
  papermorph.js       # generic interactive components (data-attribute driven)
  book.schema.json    # JSON Schema for book.json
  example-book.json   # tiny demo book: "How a Switch Works"
engine/               # the full upstream Papermorph engine, vendored verbatim (MIT, DozenTwelve)
books/
  demo-switch/        # the demo book built in Papermorph format (contents + ch01 + lib/)
examples/              # finished books, display-only (HTML)
  Electronics-basics_STEM-G1/     # Electronics Basics (STEM G1) — theory book
  Electronics-practical_STEM-G1/  # Electronics Practical (STEM G1) — practical + training book
  Physics_STEM-G1/                # Physics (STEM G1) — measurements & motion book
docs/
  how-to-make-your-own-book.md    # step-by-step guide for students
  book-json-reference.md          # every field, with examples
```

## Contributing

Found a bug, or want a new lab type (e.g. a resistor colour-code decoder, a breadboard view)? Open an issue or a pull request — the labs in `papermorph.js` are small self-contained blocks, and a new one is usually ~30 lines.

## License

MIT — free for students, teachers, and schools. See [LICENSE](LICENSE).
