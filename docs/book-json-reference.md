# book.json reference

The full schema is in `papermorph/book.schema.json`. This page explains every field with a short example.

## Top level

| Field | Required | What it is |
|---|---|---|
| `title` | yes | Book title, shown in the hero and the browser tab |
| `subtitle` | no | One line under the title |
| `author` | no | Shown in the footer |
| `slug` | no | Short id (letters/digits/dash). Reading progress is saved under this id on the reader's device — give each book its own slug |
| `lessons` | yes | Array of lessons, in reading order |
| `glossary` | no | Array of `{ "term", "definition" }` — rendered as a searchable glossary at the end |

## Lesson

| Field | Required | What it is |
|---|---|---|
| `id` | yes | Unique anchor, e.g. `lesson-1`. Used for the navigation pills and progress saving |
| `title` | yes | Lesson title |
| `time` | no | e.g. `"45 min"` — shown under the title |
| `place` | no | e.g. `"Electronics Lab"` |
| `objectives` | no | Array of strings, rendered as a bullet list |
| `sections` | yes | Array of sections (below) |
| `quiz` | no | Array of questions (below) |

## Section

All keys optional, composable in one section:

| Key | What it renders |
|---|---|
| `heading` | An `<h3>` sub-heading |
| `body` | HTML paragraph(s). The book's language lives here |
| `arabic` | Simple Arabic explanation in a collapsible "شرح مبسط بالعربي" dropdown |
| `alert` | `{ "kind": "red" \| "blue" \| "green", "text": "..." }` — safety note / note / tip |
| `table` | `{ "headers": [...], "rows": [[...], ...] }` — scrolls inside its own box on phones |
| `lab_gate` | `{ "gate": "AND" \| "OR" \| "NOT" \| "NAND" \| "NOR" \| "XOR" \| "XNOR", "title", "hint" }` — interactive gate simulator with live truth table |
| `lab_ohm` | `{ "title", "hint" }` — Ohm's-law calculator, sliders for V and R |
| `lab_converter` | `{ "title", "hint" }` — decimal ↔ binary ↔ hex converter |

## Quiz question

```json
{ "q": "Question text",
  "options": ["first", "second", "third"],
  "correct": 1,
  "explain": "Optional explanation, shown under 'Why?'" }
```

`correct` is the 0-based index of the right option. Feedback is instant; the score (`x / n correct`) updates live.

## Minimal complete book

```json
{
  "title": "My First Book",
  "slug": "my-first-book",
  "lessons": [
    { "id": "lesson-1", "title": "Hello",
      "sections": [
        { "heading": "Start", "body": "<p>Hello, world.</p>",
          "arabic": "أهلاً بالعالم." } ],
      "quiz": [
        { "q": "Is this a book?", "options": ["Yes", "No"], "correct": 0 } ] }
  ]
}
```
