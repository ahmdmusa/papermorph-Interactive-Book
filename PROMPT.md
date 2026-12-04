# Papermorph Prompt — Turn Any Book Into an Interactive Book

> Copy this whole file into your AI assistant (or follow it yourself) together
> with the book you want to convert. It describes **everything** the
> Papermorph system can do: every feature, every interactive form, and the
> rules that keep a book faithful, clean, and usable on a phone.
>
> Short version: `python3 papermorph/build.py my-book.json` builds a book
> from `book.json`. This prompt is the full specification behind that file.

---

## 1. The goal

Turn a source book (PDF, text, slides, or notes) into an **interactive
book** a student actually opens on their phone:

- One book = one readable, navigable HTML experience (single file, or a
  Papermorph-format book — see §9).
- The student reads, **tries things**, answers questions, and tracks
  progress — they never just scroll through static text.
- It works **fully offline**, on laptop and phone, with no account and no
  internet.

## 2. Inputs — what you need before you start

1. **The source**: the book PDF / text / slides. Read it fully. The book
   is the only authority for facts, numbers, formulas, and examples.
2. **The audience**: who reads it (age, level, language). Write it down in
   one line, e.g. "15-year-old students, Grade 1, English".
3. **The book's own language**: keep it. If the source is English, the book
   stays English. If it is Arabic, it stays Arabic.
4. **What to leave out**: instructor-only material (answer keys, rubrics,
   facilitator scripts, marking schemes) is **never** put in a student book.

If a fact, number, or formula is missing from the source, **do not invent
it**. Leave a visible gap ("Not in the source") instead of guessing.

## 3. Design rules (non-negotiable)

- **Bright pure-white, Apple-style**: white background (`#ffffff`),
  near-black text (`#1d1d1f`), generous whitespace, one restrained blue
  accent (`#0071e3`). One accent colour only; green for correct, red for
  wrong, amber for warnings.
- **No logos, no clutter**: no watermarks, no decorative images, no
  banners. Clean and organised. Every element must earn its place.
- **Typography**: system font stack, 16–17 px body, line-height ~1.65,
  headings with tight letter-spacing. Code/formulas in monospace.
- **Mobile-first**: the book must fit a **360 px phone screen**. Nothing
  may overflow horizontally — the page itself never scrolls sideways.
  Tables scroll inside their own box; long words, file names, and equations
  wrap; header chips stay short.
- **Single-file output** (default mode): all CSS and JS inlined, zero
  external references (no CDN, no fonts, no images from the internet), so
  the file works from a laptop, a phone, or a shared Drive link, offline.
- **Accessibility**: real buttons and inputs (not clickable divs), visible
  focus, labels on every input, contrast that passes on white, keyboard
  usable (Tab / Enter / number keys for quiz options).

## 4. Language rules

- **Book language stays exactly as the source.** Do not translate the book.
- **Arabic only in added simple explanations**, each inside a collapsible
  dropdown titled `شرح مبسط بالعربي` that opens and closes. Arabic text is
  RTL, with its own line-height (~1.9).
- **Never mix languages in one paragraph.** English in the body, Arabic in
  the dropdown — never both in the same sentence.
- Keep the student's level in mind: short sentences, one idea per
  paragraph, worked numbers shown step by step.

## 5. Content rules — fidelity first

- **Every fact, number, and formula comes from the source.** If two sources
  disagree, show both in a visible **conflict box** and say which one the
  book follows — never silently pick one.
- **Fix source errors; don't reproduce them.** If the source prints a wrong
  pin number, a wrong formula, or a copied table, correct it and say so in
  one line ("Source prints X; corrected to Y because …").
- **Worked examples show every step** with real numbers, and every number
  in an answer is re-computed (never copied from the source unchecked).
- **No filler.** If a section has nothing to teach, cut it. A short book
  that is all real content beats a long one padded with summaries.
- **Structure per lesson**: objectives first, then short sections (one idea
  each), then a lab or worked example, then a quiz. End with a chapter
  check.
- **Study-system extras (optional, for exam books)**: source tags
  `[S/V/R]`, Verified / Lecturer-only / Unconfirmed badges, Predict →
  Explain → Lab → Derive → Worked example → Exam traps → Arabic note →
  Chapter check per chapter, problem sets, cheat sheet, blank-paper test,
  Anki export, and a review queue (1 / 3 / 7 / 14 days) saved on-device.

## 6. Book structure (every book has this skeleton)

```
Hero: title, one-line subtitle, progress bar (lessons done)
Navigation: pills linking to every lesson
Lesson N: title, time, place (if any), objectives, sections, quiz,
          "I finished this lesson" checkbox (saves progress on-device)
Glossary: searchable, at the end
Footer: built with Papermorph + author
```

- Progress is saved on the reader's device (localStorage, best-effort) and
  restored when the page reopens. A JSON export/import is a backup only,
  never the only way progress survives.
- Lessons are numbered in reading order; navigation between them works
  offline (anchor links, no server).

## 7. Interactive forms — the complete catalog

Use the right form for the idea. **Prefer acting on the picture over
choosing text**: a student who moves a switch, drags a value, or fills a
table learns more than one who picks A/B/C. Every interactive element must
respond immediately and visibly.

### 7.1 Always available

| Form | What it does | When to use it |
|---|---|---|
| Collapsible Arabic explanation | `شرح مبسط بالعربي` dropdown, RTL | After any section that needs a plain-language explanation |
| Safety / note / tip box | Red = safety, blue = note, green = tip | Warnings, common mistakes, exam traps |
| Scrollable table | Wide table inside its own scrolling box | Truth tables, comparisons, test-case tables |
| Progress checkbox + bar | Lesson done state, saved on-device | Every lesson |
| Glossary search | Live-filter terms as you type | End of book |

### 7.2 Labs — hands-on simulators (no code needed, one field each)

| Lab | Interaction | Example |
|---|---|---|
| Logic-gate simulator | Tap A/B switches, LED output lights, truth table highlights the live row | AND, OR, NOT, NAND, NOR, XOR, XNOR |
| Schematic + breadboard views | Two synced SVG views of the same circuit; toggle between them | Battery → resistor → LED; DIP-14 IC with real pins, numbered breadboard rows, red/blue rails, coloured jumper wires, animated current flow |
| Ohm's-law calculator | Sliders for V and R → I and P update live | `I = V ÷ R`, `P = V × I` |
| Number-system converter | Type in decimal / binary / hex — the others update instantly | `13₁₀ = 1101₂ = D₁₆` |
| Resistor colour-code decoder | Pick bands → value + tolerance | 4-band, 5-band, SMD |
| Adder / MUX / DEMUX / decoder / encoder | Switches + live outputs, truth table | Half adder `Sum = A⊕B`, `Carry = A·B`; full adder; 2-to-1 MUX |
| Empathy map builder | Fill-in fields: Says / Thinks / Feels / Does + pains, opportunities, insights | Design-thinking / capstone books |
| POV + HMW worksheet | Fill-in fields compose the POV statement live; HMW question field | "… needs … because …" |
| SDG picker | Tap SDGs, each with a justification box for impact evidence | Capstone / project books |
| KPI setter | Baseline → target fields per indicator | Project books |
| FR / NFR checklists | Tickable requirements with progress bars | Prototype / SRS books |
| Test-case builder | Add rows (ID, description, steps, test data, expected / actual results, Pass/Fail) | Testing / capstone books |
| UAT mini-form | 2–3 task scenarios, acceptance criteria per KPI, pass/fail, dated sign-off | Capstone books |
| Evidence-pack checklist | Tickable deliverables + data-governance note builder (source/license, anonymization, retention, takedown contact) | Capstone books |
| Storyboard | 4-step sequence the student fills in order | Ideation / project books |

### 7.3 Quizzes — instant feedback, always

- **Multiple choice**: one right answer; wrong options each get their own
  explanation ("Not quite — …"), the right answer is highlighted after a
  wrong try.
- **True / False, Complete-the-sentence, Matching, Typed answer**: same
  instant feedback, same live score.
- Every question has an explanation shown under "Why?" after answering.
- **Score updates live** (`x / n correct`), per lesson and for the whole
  book. First-try results are what count.
- Questions must test something the lesson actually taught — write the
  quiz **after** the lesson, never before.
- A **self-check quiz** closes the book; a **blank-paper test** (questions
  with answers hidden until the student tries) closes an exam book.

### 7.4 Papermorph-engine forms (full-engine mode, §9)

- **Beats**: each lesson is an animated chapter on a 1600×900 SVG stage;
  a beat is one idea, drawn with `panel()` / `T()` / `G()` and timed
  tweens; every beat is silent (`{ dur }`) unless narration MP3s exist.
- **Quick checks inside the picture**: `choice`, `blanks`, `tap`,
  `grid`, `sorter` — the question is asked about the picture the student
  is looking at, not about a paragraph.
- **Player**: play/pause (Space), previous/next beat (←/→), speed,
  fullscreen, `?beat=N&t=S` frozen frames for review.
- **Narration is optional**: beats run on wall-clock time with no audio;
  narration can be added later (free Edge TTS) as MP3 + `timings.js`.

## 8. How to apply this prompt to a new book (workflow)

1. **Read the source fully.** List the lessons/chapters and, for each,
   the facts, formulas, worked examples, and assessments it contains.
2. **Decide the shape.** One book per source. If the source has a practical
   part and a theory part, they may be two books — say so before building.
3. **Write `book.json`** (see `papermorph/book.schema.json` and
   `docs/book-json-reference.md`). One lesson per idea; sections in reading
   order; a lab where the idea is hands-on; a quiz per lesson; Arabic only
   in the `arabic` field; glossary at the end.
4. **Build it.**
   ```bash
   python3 papermorph/build.py my-book.json            # single-file HTML
   python3 papermorph/build.py my-book.json --papermorph books/my-book
   ```
5. **Verify before delivery** (the QA gate — do not skip it):
   - Open the file at **360 px** and scroll every chapter: zero page-level
     horizontal overflow. Open every table, lab, quiz, and dropdown at
     that width.
   - Click/tap every interactive element once: switches, sliders, quiz
     options, checklists, fill-in fields. Each one must respond.
   - Reload the page: progress and saved answers must still be there.
   - Re-compute every number in every answer by hand.
   - Check the first chapter and the last chapter first — overflow there
     reaches the reader immediately.
   - Fix overflow at its source (narrow the element); never hide it with
     `overflow-x: hidden` on the page.
6. **Publish**: share the single HTML file (Drive, WhatsApp, …) or publish
   the repo on GitHub Pages. Never publish instructor-only material, and
   never publish a source PDF the student should not have.

## 9. The two build modes

| Mode | Command | Output | Best for |
|---|---|---|---|
| Single-file | `build.py book.json` | One `.html`, CSS+JS inlined, works anywhere offline | Sharing a finished book fast |
| Full engine | `build.py book.json --papermorph books/<slug>` | Contents page + `lib/` engine copy + one `chNN/` chapter per lesson, on the real Papermorph engine | Animated lessons, beats, quick checks in the picture |

The engine is vendored in `engine/` (upstream Papermorph, MIT, pinned to
`engine-v2.16` — see `engine/README.md`). Never edit it by hand; a book's
own settings live in its own `lib/book.css`.

## 10. Checklist before you call a book done

- [ ] Every fact/number/formula traces to the source (or is marked as a gap)
- [ ] Source errors corrected and noted, conflicts shown, nothing invented
- [ ] English (or the book's language) exact; Arabic only in dropdowns
- [ ] White Apple theme, no logos, no clutter
- [ ] 360 px: no page overflow; every table/lab/quiz/dropdown checked
- [ ] Every interactive element responds; progress survives reload
- [ ] Every quiz question tests the lesson; every answer re-computed
- [ ] No external references; file works offline
- [ ] No instructor-only material in a student book; no source PDFs published
