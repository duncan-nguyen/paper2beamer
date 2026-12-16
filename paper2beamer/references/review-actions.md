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

Static visual/layout audit of `.tex` source (read-only report). Shares the **Visual, Table & Layout Checklist** below with `visual-check`.

### Shared Visual, Table & Layout Checklist

- **Overflow:** Content exceeding slide boundaries horizontally (`Overfull \hbox`) or vertically (`Overfull \vbox`), wide equations, and silent box-interior overflow inside `alertblock`/`exampleblock`/`block`
- **Font consistency:** Inline size overrides (especially inside tables), inconsistent sizes across similar slide types, `\tiny` violations, `\resizebox`-distorted table typography
- **Table hygiene & alignment:** Centered standalone tables, `\toprule` separated from title bar, `booktabs` only (no `|`), numeric columns right-aligned (`r`/`S`) with aligned decimal points/units, no mixed `c`/`r` across numeric columns, matching header alignment, `>{\raggedright\arraybackslash}` on `p{...}` columns, uniform font size across all cells
- **Layout balance & alignment grid:** `columns` using `onlytextwidth` (flush margins), `[T]` vs. `[c]` chosen appropriately (figure+short-text vertically centered), balanced left–right column visual weight (no tall column beside a mostly empty one), equal height on same-row cards/boxes (`\eqboxrow`), no >40% dead whitespace void, aligned axes on stacked components
- **Box fatigue & contrast:** ≤ 2 colored boxes per slide, right box type, WCAG AA contrast ≥ 4.5:1 (no red+green binary contrasts)
- **Spacing, TikZ & transitions:** No `\vspace` overuse, even vertical gaps, no TikZ label/curve/node overlaps, framing sentences and section transitions present, no visual clutter

### Spacing-First Fix Principle (priority order)

1. Reduce vertical spacing (structural changes)
2. Consolidate lists
3. Move displayed equations inline
4. For figures, reduce height/width; for tables, trim verbose headers, reduce `\tabcolsep` (`3–4pt`), use uniform `\footnotesize`, or split columns/rows (avoid `\resizebox` on tables because it distorts font size)
5. **Last resort:** `\footnotesize` on body text (never `\tiny`)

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

1. **Visual audit** — "Read [file]. Check every slide for: horizontal/vertical overflow, font consistency, table alignment & typography uniformity (no `|`, consistent `l`/`r`/`S` numeric alignment, uniform cell font size, no `\resizebox` distortion), layout balance & grid alignment (`onlytextwidth`, `[T]` vs `[c]`, left–right/top–bottom visual weight, equal-height same-row cards), box fatigue (>2 boxes), spacing issues, missing transitions, uncentered tables. Report per slide with severity. Follow spacing-first fix principle."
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

Use the canonical **100-point rubric** in [create-workflow.md](./create-workflow.md#5c-quality-score):
`≥ 90` **EXCELLENT** (ready to present) · `80–89` **GOOD** (minor refinements) · `60–79` **NEEDS WORK** (significant revision) · `< 60` **POOR** (major restructuring).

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

## Domain Review (5 Lenses)

For substantive correctness (standalone or as optional agent 5 in `excellence`):
1. **Assumption stress test** — all assumptions stated, sufficient, necessary?
2. **Derivation verification** — each step follows? Decomposition sums to whole?
3. **Citation fidelity** — slide accurately represents cited paper?
4. **Code-theory alignment** — code implements exact formula from slides?
5. **Backward logic check** — read conclusion → setup, every claim supported?

Severity: `CRITICAL` = math wrong | `MAJOR` = missing assumption | `MINOR` = could be clearer.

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

3. **Systematic per-slide inspection:** verify every rendered slide against the **Shared Visual, Table & Layout Checklist** under `audit` above, paying special attention to issues the compiler suppresses:
   - Silent horizontal/vertical overflow inside `block`/`alertblock`/`exampleblock`
   - Table `\toprule` visually colliding with the frame title bar, drifting numeric decimals, or `\resizebox`-shrunk text
   - Lopsided columns, dead whitespace voids (>40%), unequal same-row card heights, and TikZ label/curve overlaps

4. **Report** per issue:
   ```markdown
   ### Slide N: [slide title]
   - **Issue:** [description]
   - **Severity:** Critical / Major / Minor
   - **Fix:** [specific recommendation]
   ```

---

## `validate [file] [duration]`

**Automated quantitative validation** via the bundled script (`--compile` runs 2-pass XeLaTeX in a temp directory):

```bash
python3 scripts/validate.py FILE.tex [DURATION_MIN] [--compile]
```

### Checks Automated by `scripts/validate.py`

1. **Slide count vs. duration** (when duration given) — compares main-deck frames (excluding `\appendix`) against the timing table in [create-workflow.md](./create-workflow.md).
2. **Aspect ratio & base font** — verifies `aspectratio=169` (`453.54 x 255.12 pts`, ratio ≈ `1.778`) and `10pt`; flags 4:3 (`362.83 x 272.13 pts`).
3. **PDF file size** — `> 50 MB` warning, `> 100 MB` critical.
4. **Compilation & `.log` health** — fatal errors, `Overfull \hbox` (`> 10pt` critical), `Overfull \vbox` (`> 5pt` critical), undefined control sequences/citations/references, multiply-defined labels.
5. **Source static hard-rule checks**:
   - Overlays (`\pause`/`\onslide`/`\only`/`\uncover`), box fatigue (`> 2` boxes/slide), `\tiny`, `\renewcommand{\neg}`, unreplaced placeholders, red+green contrast, TikZ/`pgfplots` missing libraries, References slide & `\appendix` backup section
   - **Tables (Rule 16):** uncentered standalone `tabular`/`tabularx`, vertical rules `|`, `\hline` / missing `booktabs`, inline cell font-size overrides, `\resizebox` wrapping a table, un-ragged `p`/`m`/`b` columns, mixed `c`/`r` or non-right-aligned numeric columns, inconsistent decimal precision, > 7 cols or > 10 data rows
   - **Layout & columns (Rule 15):** missing `onlytextwidth`, width sum `> 1.0\textwidth` (violation) or `< 0.85\textwidth` (warning), > 3 columns or nested columns, side-by-side cards lacking `\eqboxrow`, lopsided 2-column text density

*(The script outputs a Markdown table with `OK` / `WARNING` / `VIOLATION` / `CRITICAL` statuses and an `Overall: PASS / PASS WITH WARNINGS / FAIL` verdict.)*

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
     \begin{columns}[c,onlytextwidth]
       \column{0.50\textwidth}
         \includegraphics[width=\textwidth]{figures/fig-LABEL.png}
         {\small Source: Author et al.~\cite{author2024paper}}
       \column{0.46\textwidth}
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
