# Page template for the tradition sections

Read this before you write a page. Copy the skeleton and the components exactly.
The stylesheet and the script already exist in every section folder. Do **not** edit them.

## Folders

| Folder | Public URL | Canonical base |
| --- | --- | --- |
| `apologetics/` | `https://apologetics.rootedapp.space/` | hub, method, origins, canon |
| `catholic/` | `https://catholic.rootedapp.space/` | Protestant / Catholic |
| `judaism/` | `https://judaism.rootedapp.space/` | Tanakh, Talmud |
| `islam/` | `https://islam.rootedapp.space/` | Qur'an, Tawrat, Zabur, Injil |
| `bahai/` | `https://bahai.rootedapp.space/` | Kitáb-i-Aqdas, Báb, Bayán, ʻAbdu'l-Bahá |
| `lds/` | links out to `https://lds.rootedapp.space/` | Book of Mormon and other LDS scripture |

Each folder is served as the **root of its own subdomain** and also as
`https://llt.rootedapp.space/<folder>/`. Therefore:

- Files are **flat** inside the folder: `catholic/compare-tobit.html`, never `catholic/x/y.html`.
- Links inside a section are **relative**: `href="canon.html"`, `href="assets/compare.css"`. No leading `/`.
- Links to another tradition are **absolute**: `https://judaism.rootedapp.space/`.
- Links to a Bible chapter are absolute: `https://llt.rootedapp.space/bible/genesis/1/`.

## Page skeleton

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PAGE TITLE | SECTION NAME</title>
<meta name="description" content="One sentence, 150 characters or fewer.">
<link rel="canonical" href="https://SECTION.rootedapp.space/FILE.html">
<meta property="og:title" content="PAGE TITLE | SECTION NAME">
<meta property="og:description" content="One sentence.">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400..700;1,400..700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/compare.css">
</head>
<body>
<div class="container">

  <header class="site-header">
    <a class="logo" href="index.html"><span class="dot"></span>SECTION NAME</a>
    <nav class="site-nav" aria-label="Section">
      <a href="index.html">Home</a>
      <a href="PAGE.html" class="here">This page</a>
      <a href="https://apologetics.rootedapp.space/">All traditions</a>
    </nav>
  </header>

  <nav class="crumb" aria-label="Breadcrumb">
    <a href="https://apologetics.rootedapp.space/">Apologetics</a><span>›</span>
    <a href="index.html">SECTION NAME</a><span>›</span>
    <strong>PAGE TITLE</strong>
  </nav>

  <main>
    <h1>PAGE TITLE</h1>
    <p class="lede">One or two sentences. Say what the reader will learn.</p>

    <!-- content -->

    <div class="pager">
      <a href="index.html">← SECTION NAME</a>
      <a href="NEXT.html">NEXT TITLE →</a>
    </div>
  </main>

  <footer class="site-footer">
    <span>Rooted Apologetics · <a href="https://apologetics.rootedapp.space/">all traditions</a></span>
    <span>Scripture quotations from the Living Legacy Translation.</span>
  </footer>
</div>
<script src="assets/compare.js" defer></script>
</body>
</html>
```

## Component: side-by-side comparison

One `.row` per matched pair. `data-key` must be unique on the page (used to save highlights).
Each cell carries `data-side="<short label>"` for the mobile layout.

```html
<div class="legend">
  <span class="legend-item"><span class="swatch s-agree"></span> Agreement</span>
  <span class="legend-item"><span class="swatch s-interpret"></span> Different reading</span>
  <span class="legend-item"><span class="swatch s-significant"></span> Serious difference</span>
  <span class="legend-item"><span class="swatch s-contradiction"></span> Cannot both be true</span>
  <span class="legend-item"><span class="swatch s-extra"></span> Added book or teaching</span>
</div>

<div class="compare">
  <div class="col-head"><div>Protestant · LLT</div><div>Catholic · Douay-Rheims</div></div>

  <div class="row lv-interpret" data-key="isaiah-7-14">
    <div class="cell" data-side="Protestant">
      <span class="ref">Isaiah 7:14</span>
      <span class="txt">Therefore the Lord himself will give you a sign. Behold, the virgin will conceive…<button class="fn" data-note="almah" aria-label="Footnote 1">1</button></span>
    </div>
    <div class="cell" data-side="Catholic">
      <span class="ref">Isaiah 7:14</span>
      <span class="txt">Therefore the Lord himself shall give you a sign. Behold a virgin shall conceive…<button class="fn" data-note="almah" aria-label="Footnote 1">1</button></span>
    </div>
  </div>
</div>
<p class="mark-hint">Tap a line to highlight it. Your marks stay on this device.</p>
```

Level classes: `lv-agree`, `lv-interpret`, `lv-significant`, `lv-contradiction`, `lv-extra`.
Use the mildest level the evidence supports. Never mark a difference as "contradiction" unless both
claims cannot be true at the same time.

## Component: footnotes

Markers are numbered in order on the page. Every marker must resolve to a note with the same id.
Notes are always visible on the page, so the content works without JavaScript.

```html
<section class="notes">
  <h3>Notes</h3>
  <ol class="note-list">
    <li class="note" id="note-almah" data-kind="context">
      <span class="note-tag">Context</span>
      <p>The Hebrew word is <em>almah</em>, a young woman of marriageable age…</p>
      <p class="cite">Hebrew lexicons BDB and HALOT; <a href="https://www.sefaria.org/Isaiah.7.14">Sefaria, Isaiah 7</a>.</p>
    </li>
  </ol>
</section>
```

`data-kind`: `agreement`, `contrast`, `context`, `caution`.

## Component: single-tradition verses

```html
<div class="verse-block">
  <div class="v"><span class="num">12:9</span><span class="t">For almsgiving delivers from death…<button class="fn" data-note="tobit-12-9" aria-label="Footnote 2">2</button></span></div>
</div>
```

## Other components

- Cards: `<div class="grid"><a class="card" href="x.html"><span class="step">Step 1</span><h3>Title</h3><p>Text.</p></a></div>`
- Callout: `<div class="callout"><h4>Title</h4><p>Text.</p></div>` (add `warn` or `plain`).
- Table: wrap in `<div class="table-wrap"><table>…</table></div>`.
- Timeline: `<ul class="timeline"><li><span class="when">1517</span><span class="what">Luther posts the 95 Theses.</span></li></ul>`; add `class="other"` to a marker for another tradition.
- Badge: `<span class="badge gold">Canonical</span>`, also `red`, `blue`, `gray`.
- Sources block at the bottom of every page: `<div class="sources"><h3>Sources</h3><ul><li>…</li></ul></div>`.

## Writing rules

1. **Tone.** Warm, fair, plain. Write as a teacher, not a prosecutor. No mockery, no "they are deceived",
   no guilt by association. Say what a tradition teaches in its own words first, then say where you differ.
   The reader is learning to speak with dignity and respect (1 Peter 3:15–16).
2. **Accuracy.** Quote exactly, or paraphrase and say so. Give the source for every claim about another
   tradition (catechism paragraph, council, tractate, sura, official website). If you are not sure of a
   quotation, describe the teaching and cite the document instead of inventing words.
3. **Christian text.** Use the Living Legacy Translation from `json/llt/<book-slug>/<chapter>.json`.
   Copy the verse text exactly, including punctuation. Do not paraphrase it.
4. **Other texts.** Public-domain translations only: Douay-Rheims (Challoner, 1899) for Catholic,
   KJV Apocrypha (1611), Sefaria's public domain English for Talmud, and your own plain-English rendering
   for the Qur'an (say so in the note). Keep quotations short and always give chapter and verse.
5. **Levels.** Agreement = same claim. Different reading = same text, different interpretation.
   Serious difference = a doctrine one side must hold and the other rejects. Contradiction = both cannot be true.
   Added book or teaching = one side has a source the other does not accept.
6. **No politics, no prediction, no attacks on people.** Describe systems of belief, not the motives of believers.
7. **Length.** Each page: 700–1,400 words of body text, 5–8 comparison rows, 4–8 notes.
8. **Accessibility.** Every `<button>` needs an `aria-label`. Use real `<h2>`/`<h3>` order. No inline colours.
9. **Facts to state carefully.** Dates, councils, and names must be right. When unsure, use a range
   ("around 90 CE") and say it is debated.

## Check your work

```bash
python3 scripts/check_sections.py            # links, ids, footnote markers, head tags
```
