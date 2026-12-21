# engine/ — the upstream Papermorph engine, vendored verbatim

These files are copied **verbatim, unmodified**, from the Papermorph project:

- **Source:** https://github.com/DozenTwelve/Papermorph — folder `engine/` at `main`
  (the engine is versioned by tags `engine-v2`, `engine-v2.1`, …; the
  compatible release named by the skill is currently `engine-v2.17`).
  **Pinned:** re-synced verbatim from the `engine-v2.17` tag on 21 Dec 2026
  (quiz band card fix, upstream PR #66; only `engine.css` changed vs v2.16,
  every other file verified byte-identical to the tag), so this vendoring
  is `engine-v2.17`.
- **License:** MIT — see `LICENSE-UPSTREAM` in this folder (copyright
  (c) 2026 TedKaczynski). The MIT license allows copying, modifying and
  redistributing, provided the copyright and permission notices are kept.
  `vendor/mathjax/` carries its own license (`vendor/mathjax/LICENSE`,
  Apache 2.0, MathJax).
- **Rule from the upstream docs:** never edit these copies by hand. Fix a
  bug at the upstream source, then re-sync. A book's own settings live in
  its own `lib/book.css`, not here.

## What is in here

| File | What it is |
|---|---|
| `engine.js`, `engine.css` | The player: 1600×900 SVG stage, beats timeline, drawing API, question types, player bar, captions, progress |
| `math.js` | Lesson mathematics: math parts (`M()`), LaTeX, number line, `pickPoint`, `sorter` |
| `contents.js`, `contents.css` | Cover + contents page (`Contents.book({ start, units, hues })`) |
| `units.js`, `units.css` | Unit header sketches on the contents page |
| `volume.js`, `volume.css` | Volume/series page helpers |
| `book.css` | Default book settings template (a book copies it to its own `lib/book.css` and overrides the palette there) |
| `vendor/mathjax/` | MathJax `tex-svg-full.js` — only needed for books that use `TX()` LaTeX |
| `check_find.py`, `check_latex.py`, `check_i18n.py`, `check_volume.py` | Upstream check scripts (findability, LaTeX, translations, volume pages) |

## How a book uses it

Each book keeps its own copy in its `lib/` folder (see the upstream
`engine.py` sync script, `.claude/skills/papermorph/scripts/engine.py`).
A chapter page loads `../lib/engine.js` (+ `math.js` if it uses maths),
defines `CHAPTER` and `BEATS`, and calls `boot()`.

See the parent repo's `docs/` for how our generic `build.py` emits
Papermorph-format chapters on top of this engine.
