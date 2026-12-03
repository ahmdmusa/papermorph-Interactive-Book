# How to make your own interactive book

You need: a computer with **Python 3** (already on Mac and Linux; on Windows get it from python.org) and a text editor. No installs, no accounts, no internet needed to build.

## Step 1 — Copy the demo book

```bash
cp papermorph/example-book.json my-book.json
```

Open `my-book.json`. It is a small book — "How a Switch Works" — with one lesson, one gate lab, one Ohm's-law lab, and a quiz. That is the whole format: you only ever edit this one file.

## Step 2 — Write your book

A book is this shape:

```json
{
  "title": "My Book Title",
  "subtitle": "One line about the book",
  "author": "Your name",
  "slug": "my-book",
  "lessons": [
    {
      "id": "lesson-1",
      "title": "Lesson title",
      "time": "45 min",
      "objectives": ["What the student will be able to do"],
      "sections": [ ... ],
      "quiz": [ ... ]
    }
  ],
  "glossary": [ { "term": "LED", "definition": "..." } ]
}
```

### A section

Each section is a small object. Use only the keys you need:

```json
{ "heading": "What is a circuit?",
  "body": "<p>A circuit is a <strong>complete loop</strong> ...</p>",
  "arabic": "الدايرة هي طريق مقفول بيمشي فيه التيار.",
  "alert": { "kind": "red", "text": "Never do X — it is dangerous." },
  "table": { "headers": ["A", "B", "Y"], "rows": [["0","0","0"], ["1","1","1"]] } }
```

- `body` is HTML — bold, lists, `<code>`, whatever you need. Keep the book's language here (English in our books).
- `arabic` is the simple Arabic explanation. It appears as a **collapsible dropdown** ("شرح مبسط بالعربي") so the book stays in its own language.
- `alert` kinds: `red` (safety), `blue` (note), `green` (tip).

### A lab — no code, just one field

```json
{ "heading": "Try it", "lab_gate": { "gate": "OR", "title": "OR gate simulator" } }
{ "heading": "Calculate", "lab_ohm": { "title": "Ohm's Law calculator" } }
{ "heading": "Convert", "lab_converter": { "title": "Number-system converter" } }
```

Gates: `AND`, `OR`, `NOT`, `NAND`, `NOR`, `XOR`, `XNOR`. The simulator has tappable A/B switches, an LED output, and a truth table that highlights the current row.

### A quiz question

```json
{ "q": "What is 5 V across 1000 Ω?",
  "options": ["5 A", "0.005 A", "5000 A"],
  "correct": 1,
  "explain": "I = V ÷ R = 5 ÷ 1000 = 0.005 A." }
```

`correct` is the index of the right option, starting at 0. `explain` is optional — it shows under "Why?" after answering.

## Step 3 — Build

```bash
python3 papermorph/build.py my-book.json
# Wrote my-book.html (42 KB, 3 lessons)
```

That is it. `my-book.html` is a **single file** — open it in any browser, on a laptop or a phone, online or offline. Share it like any file: upload it to Google Drive, send it on WhatsApp, or publish it on GitHub Pages.

### The full-engine build (optional)

For the animated Papermorph experience — a contents page and chapters that
play as animated lessons on the 1600×900 SVG stage, with quick checks inside
the picture — build in Papermorph format instead:

```bash
python3 papermorph/build.py my-book.json --papermorph books/my-book
# Wrote Papermorph book to books/my-book/ (3 chapters)
```

That creates `books/my-book/` with:

- `index.html` — cover + contents page
- `lib/` — a copy of the real Papermorph engine, with a bright-white
  Apple-style `book.css`
- `ch01/index.html`, `ch02/index.html`, … — one chapter per lesson. Each
  section becomes a beat on the stage; each lab and quiz becomes a question
  beat using the engine's own `quiz()` / `choice()`.

Open `books/my-book/index.html` and press play. Beats are silent by
design — no MP3 narration is needed — and the player still works
(play/pause, seek, speed, fullscreen, `?beat=N&t=S` frozen frames). If you
want narration later, the upstream `tts.py` (Edge TTS, free) generates the
MP3s and `timings.js` for each chapter.

## Step 4 — Check it on a phone

Open the HTML on your phone (or shrink the browser to 360 px wide) and scroll through every lesson. Nothing should scroll sideways. If a table is too wide, Papermorph puts it in its own scrolling box automatically — but check anyway, especially the first and last lessons.

## Step 5 — Publish it (optional)

- **Google Drive**: upload the `.html`, share the link. Anyone can open it in a browser.
- **GitHub Pages**: put the `.html` in a public repo (like this one — see `examples/`), enable Pages in Settings → Pages, and share the `https://<you>.github.io/<repo>/` link.

## Tips

- One lesson = one idea. Short sections, one lab per idea.
- Write the quiz **after** the lesson — every question should test something the lesson actually taught.
- Keep Arabic in the `arabic` field only. That keeps the book's language consistent and the Arabic easy to find.
- Rebuild after every edit: `python3 papermorph/build.py my-book.json` — the HTML is regenerated from scratch each time.
