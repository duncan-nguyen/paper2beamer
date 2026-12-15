# Review, Validation & Extraction Actions — Detailed Rules

This document contains the full rules for `review`, `audit`, `pedagogy`, `excellence`, `devils-advocate`, `visual-check`, `validate`, and `extract-figures`.

---

## `review [file]` or `proofread [file]`

Read-only report, no file edits.

### 5 Check Categories

| Category | What to check |
|----------|---------------|
| Grammar | Subject-verb, articles, prepositions, tense consistency |
| Typos | Misspellings, search-replace artifacts, duplicated words, **unreplaced placeholders** (`[name]`, `[collaborators]`, `[TODO]`, `[XXX]`, template remnants) |
| Overflow | Long equations without line breaks/`\resizebox`, too many items per slide, `Overfull \hbox` and `Overfull \vbox` |
| Consistency | Citation format (`\cite` or `\citet`/`\citep` if `natbib` loaded), notation, terminology, box usage, **denominator consistency** across slides |
| Academic quality | Informal abbreviations, missing words, claims without citations, **ambiguous abbreviations** (same abbreviation for different terms), macro clashes (e.g., redefining `\neg`) |

### Report Format per Issue

```markdown
### Issue N: [Brief description]
- **Location:** [slide title or line number]
- **Current:** "[exact text]"
- **Proposed:** "[fix]"
- **Category / Severity:** [Category] / [High|Medium|Low]
```

---

## `audit [file]`

Visual layout audit. Read-only report.

### Check Dimensions

- **Overflow:** Content exceeding boundaries horizontally (`Overfull \hbox`) or vertically (`Overfull \vbox`), wide tables/equations, box-interior overflow
- **Font consistency:** Inline size overrides, inconsistent sizes, `\tiny` violations
- **Box fatigue:** > 2 boxes per slide, wrong box types
- **Spacing:** `\vspace` overuse, tables placed immediately below frame title bar
- **Layout:** Missing transitions, missing framing sentences, uncentered standalone tables

### Spacing-First Fix Principle (priority order)

1. Reduce vertical spacing (structural changes)
2. Consolidate lists
3. Move displayed equations inline
4. Reduce image/table size with `\resizebox` or smaller TikZ/pgfplots `height`
5. **Last resort:** `\footnotesize` (never `\tiny`)

---

## `pedagogy [file]`

Holistic pedagogical review. Read-only report.

### 13 Patterns to Validate

| # | Pattern | Red flag |
|---|---------|----------|
| 1 | Motivation before formalism | Definition without context |
| 2 | Incremental notation | 5+ new symbols on one slide |
| 3 | Worked example after definition | 2 consecutive definitions, no example |
| 4 | Progressive complexity | Advanced concept before prerequisite |
| 5 | Fragment reveals (problem→solution) | Dense theorem revealed all at once |
| 6 | Standout slides at pivots | Abrupt topic jump, no transition |
| 7 | Two-slide strategy for dense theorems | Complex theorem crammed in 1 slide |
| 8 | Semantic color usage | Binary contrasts in same color or red+green |
| 9 | Box hierarchy | Wrong box type for content |
| 10 | Box fatigue | 3+ boxes on one slide |
| 11 | Socratic embedding | Zero questions in entire deck |
| 12 | Visual-first for complex concepts | Notation before visualization |
| 13 | Side-by-side for comparisons | Sequential slides for related definitions |

### Deck-Level Checks

- Narrative arc
- Pacing (max 3–4 theory slides before example)
- Visual rhythm (section dividers every 5–8 slides)
- Notation consistency
- Audience prerequisite assumptions

---

## `excellence [file]`

Comprehensive multi-dimensional review. **Dispatch review agents/tasks in parallel** when supported by your platform.

### Parallel Dispatch

Launch these as concurrent review tasks:

1. **Visual audit** — "Read [file]. Check every slide for: horizontal/vertical overflow, font consistency, box fatigue (>2 boxes), spacing issues, missing transitions, uncentered tables. Report per slide with severity. Follow spacing-first fix principle."
2. **Pedagogical review** — "Read [file]. Validate 13 pedagogical patterns and deck-level checks (narrative arc, pacing, visual rhythm, notation consistency). Report pattern-by-pattern with status."
3. **Proofreading** — "Read [file]. Check grammar, typos, unreplaced placeholders, citation consistency, notation consistency, academic quality. Report per issue with location and fix."
4. **TikZ review** (if file contains `\begin{tikzpicture}`) — "Read [file]. For every TikZ diagram: check label overlaps, geometric accuracy (`\pgfmathsetmacro`), visual semantics, spacing. Report per issue with exact coordinates and fixes."
5. **Domain review** (optional) — "Read [file]. Verify substantive correctness: assumptions, derivations, citation fidelity."

### Combined Report Format

```markdown
# Slide Excellence Review: [Filename]

## Overall Quality Score: [EXCELLENT / GOOD / NEEDS WORK / POOR]

| Dimension | Critical | Major | Minor |
|-----------|----------|-------|-------|
| Visual/Layout | | | |
| Pedagogical | | | |
| Proofreading | | | |
| TikZ (if any) | | | |

### Critical Issues (Immediate Action Required)
### Major Issues (Next Revision)
### Recommended Next Steps
```

### Quality Score Rubric

*(Complements the numeric Phase 5 rubric used during `create`.)*

| Score | Critical | Medium | Meaning |
|-------|----------|--------|---------|
| Excellent | 0–2 | 0–5 | Ready to present (≈ Phase 5 score ≥ 90) |
| Good | 3–5 | 6–15 | Minor refinements (≈ Phase 5 score 80–89) |
| Needs Work | 6–10 | 16–30 | Significant revision (≈ Phase 5 score < 80) |
| Poor | 11+ | 31+ | Major restructuring |

---

## `devils-advocate [file]`

Challenge slide design with 5–7 specific pedagogical questions across these categories:

1. **Ordering** — "Could listeners understand better if X came before Y?"
2. **Prerequisites** — "Does the audience have the background for this?"
3. **Gaps** — "Should we include an intuitive example here?"
4. **Alternative presentations** — "2 other ways to present this concept"
5. **Notation conflicts** — "This symbol conflicts with earlier usage"
6. **Cognitive load** — "Too many new symbols on this slide"
7. **Standalone readability** — "Does this section make sense without verbal hand-waving?"

---

## `visual-check [file]`

**PDF→image systematic visual review.** Converts compiled PDF to images, then reviews each slide visually. Catches issues invisible in source code and suppressed by the compiler (especially box-interior overflow and title-bar/table collisions).

### Workflow

1. **Compile** (if not already compiled):
   ```bash
   xelatex -interaction=nonstopmode FILE.tex
   ```

2. **Convert PDF to images** using PyMuPDF (or `pdftoppm`):
   ```python
   import fitz
   doc = fitz.open('FILE.pdf')
   n = doc.page_count          # cache before iterating or closing
   zoom = 200 / 72             # 200 DPI
   matrix = fitz.Matrix(zoom, zoom)
   for i in range(n):
       page = doc.load_page(i)
       pixmap = page.get_pixmap(matrix=matrix)
       pixmap.save(f'/tmp/slide-{i+1:03d}.jpg', output='jpeg')
   doc.close()
   print(f'Exported {n} slides')
   ```
   Or with poppler:
   ```bash
   pdftoppm -jpeg -r 200 FILE.pdf /tmp/slide
   ```
   **Fallback**: Read the compiled PDF directly page-by-page using a multimodal file-reading tool.

3. **Systematic per-slide inspection** checklist:
   - [ ] No text overflow at any edge (top, bottom, left, right)
   - [ ] No content overflowing inside colored boxes (check every `alertblock`/`exampleblock`/`block`)
   - [ ] All text legible (no tiny captions or unreadable labels)
   - [ ] Tables and equations fit within slide width; tables centered and separated from title bar
   - [ ] TikZ labels not overlapping with lines, dots, boxes, or other labels
   - [ ] Consistent font sizes across similar slide types
   - [ ] Adequate contrast between text and background (no red+green binary contrasts)
   - [ ] No visual clutter

4. **Report** per issue:
   ```markdown
   ### Slide N: [slide title]
   - **Issue:** [description]
   - **Severity:** Critical / Major / Minor
   - **Fix:** [specific recommendation]
   ```

---

## `validate [file] [duration]`

**Automated quantitative validation.** Prefer running the bundled script:

```bash
python3 scripts/validate.py FILE.tex [DURATION_MIN]
```

### Checks Performed (automated by `scripts/validate.py`, or run manually)

1. **Slide count vs. duration** (if duration provided):
   ```bash
   pdfinfo FILE.pdf | grep "Pages:"
   ```
   Compare main-deck slide count (excluding `\appendix` backup slides) against the timing allocation table in [create-workflow.md](./create-workflow.md).

2. **Aspect ratio**:
   ```bash
   pdfinfo FILE.pdf | grep "Page size:"
   ```
   Expected for Beamer `aspectratio=169` (`160mm × 90mm`): **`453.54 x 255.12 pts`** (ratio ≈ `1.778`, i.e., 16:9). Flag if 4:3 (`362.83 x 272.13 pts` / `364.19 x 272.65 pts`, ratio ≈ `1.333`).

3. **File size**:
   - `> 50 MB`: warning (slow to share/email)
   - `> 100 MB`: critical (likely uncompressed images)

4. **Compilation health** (from `.log` file):
   ```bash
   grep -E "Overfull \\\\hbox" FILE.log
   grep -E "Overfull \\\\vbox" FILE.log
   grep -c "Undefined control sequence" FILE.log
   grep -c "Citation.*undefined" FILE.log
   grep -c "Reference.*undefined" FILE.log
   grep -c "multiply defined" FILE.log
   ```
   Flag `Overfull \hbox > 10pt` and `Overfull \vbox > 5pt` as critical.

5. **Source code static checks** (from `.tex` file):
   - Count `\pause` / `\onslide` / `\only` / `\uncover` → must be `0` (Hard Rule 1)
   - Count slides with `> 2` colored boxes (`block` / `alertblock` / `exampleblock`) → must be `0` (Hard Rule 2)
   - Count `\tiny` usage → must be `0` (Hard Rule 13)
   - Check `\renewcommand{\neg}` → must be `0` (use `\con{}` instead)
   - Check unreplaced placeholders (`[name]`, `[collaborators]`, `[TODO]`, `[XXX]`) → must be `0`
   - Check for `\begin{thebibliography}` or `\bibliography` / `\printbibliography` → warn if missing (Hard Rule 11)
   - Check for `\appendix` backup section → warn if missing (Hard Rule 14)
   - Check standalone `\begin{tabular}` wrapped in `\begin{center}` → warn if uncentered (Rule 3e)

### Report Format

```markdown
# Validation Report: [Filename]

| Check | Result | Status |
|-------|--------|--------|
| Slide count | N main (+ M backup) / Xmin | OK / WARNING |
| Aspect ratio | 453.54 x 255.12 pts (16:9) | OK / FAIL |
| File size | X.X MB | OK / WARNING |
| Overfull hbox | N warnings (max X.Xpt) | OK / CRITICAL |
| Overfull vbox | N warnings (max X.Xpt) | OK / CRITICAL |
| Undefined references/citations | N | OK / CRITICAL |
| Overlay commands | N found | OK / VIOLATION |
| Box fatigue violations (>2/slide) | N slides | OK / VIOLATION |
| `\tiny` usage | N found | OK / VIOLATION |
| Unreplaced placeholders | N found | OK / WARNING |
| Macro clash (`\renewcommand{\neg}`) | N found | OK / VIOLATION |
| References slide | Present / Missing | OK / WARNING |
| Backup slides (`\appendix`) | Present / Missing | OK / WARNING |

Overall: PASS / PASS WITH WARNINGS / FAIL
```

---

## `extract-figures [pdf] [pages]`

**Extract figures from a paper PDF and prepare them for inclusion in Beamer slides.**

Use when the user wants to reuse figures from an existing paper (their own or a cited work) instead of redrawing in TikZ.

### Workflow

1. **Identify target figures** — if the user doesn't specify pages, inspect the PDF (via native multimodal PDF reader or `pdf-mcp` if installed) to locate figures. Ask the user which figures to extract if ambiguous.

2. **Extract images** from specified pages with `poppler-utils`:
   ```bash
   mkdir -p figures
   # Render each target page to a high-res PNG (300 dpi), saved to figures/
   pdftoppm -png -r 300 -f PAGE -l PAGE PDF_PATH figures/page
   # Or extract raw embedded bitmap objects directly (best for single clean figures):
   pdfimages -png -f PAGE -l PAGE PDF_PATH figures/img
   ```
   *(If `pdf-mcp` is configured, you may also use its file-based image extraction tool.)*

3. **Rename to descriptive names** and remove unused temporary page renders:
   ```bash
   mv figures/page-3.png figures/fig-LABEL.png
   ```
   Naming convention: `fig-<descriptive-label>.png` (e.g., `fig-architecture.png`, `fig-results.png`). Never leave unused `page-*.png` dumps in `figures/`.

4. **Generate LaTeX snippet** — uses standard `\cite{...}` (compatible with the default preamble; switch to `\citet{...}` only if `\usepackage{natbib}` is loaded):

   *Full-width figure:*
   ```latex
   \begin{frame}{Frame Title}
     \begin{center}
       \includegraphics[width=0.85\textwidth]{figures/fig-LABEL.png}
     \end{center}
     \vspace{-4pt}
     {\small Source: Author et al.~\cite{author2024paper}}
   \end{frame}
   ```

   *Figure + text side-by-side (columns layout):*
   ```latex
   \begin{frame}{Frame Title}
     \begin{columns}[T]
       \column{0.50\textwidth}
         \includegraphics[width=\textwidth]{figures/fig-LABEL.png}
         {\small Source: Author et al.~\cite{author2024paper}}
       \column{0.45\textwidth}
         Key observations:
         \begin{itemize}
           \item Point 1
           \item Point 2
         \end{itemize}
     \end{columns}
   \end{frame}
   ```

   *Two figures side-by-side (`subcaption` package required):*
   ```latex
   \begin{frame}{Frame Title}
     \begin{figure}
       \begin{subfigure}{0.48\textwidth}
         \includegraphics[width=\textwidth]{figures/fig-LEFT.png}
         \caption{(a) Description}
       \end{subfigure}\hfill
       \begin{subfigure}{0.48\textwidth}
         \includegraphics[width=\textwidth]{figures/fig-RIGHT.png}
         \caption{(b) Description}
       \end{subfigure}
     \end{figure}
   \end{frame}
   ```

5. **Cropping guidance** — remove surrounding margins or adjacent text using `trim` and `clip`:
   ```latex
   \includegraphics[width=0.85\textwidth, trim=LEFT BOTTOM RIGHT TOP, clip]{figures/fig-LABEL.png}
   ```
   - Units are in `bp` (big points). Check image pixel dimensions cross-platform via Python or ImageMagick:
     ```bash
     python3 -c "from PIL import Image; print(Image.open('figures/fig-LABEL.png').size)"
     # Or with ImageMagick: identify -format "%wx%h\n" figures/fig-LABEL.png
     ```
   - Common case: `trim=50 200 50 100, clip` to remove page margins and surrounding text.
   - **Always visually verify** after compilation — cropping coordinates are estimates.

### Rules

- **Always attribute** — include `{\small Source: ...}` (or `\footnotesize`, never `\tiny`) below every extracted figure unless it is the user's own paper.
- **Prefer vector** — for complex multi-figure pages, consider redrawing the key figure in TikZ for better quality and consistency.
- **Resolution check** — if extracted image width < 800px, warn the user that it may appear pixelated on a projector.
- **Don't extract tables** — tables from PDF rasterize poorly. Always recreate tables in LaTeX using `booktabs`.
- **Preamble dependency** — ensure `\usepackage{graphicx}` is in the preamble (and `\usepackage{subcaption}` if using subfigures).
