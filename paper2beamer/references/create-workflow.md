# Create Workflow — Phase 0-5 Detailed Rules

This document contains the complete `create [topic]` workflow for the Beamer skill.

---

## Phase 0: Material Analysis (if papers/materials provided)

**Read first, ask later.** Must understand the content before asking meaningful questions.

- Accept `.pdf`, `.md`, or mixed paper/material inputs.
- If Markdown is provided, use it as the primary semantic source for section hierarchy, equations, theorem statements, captions, references, and notation.
- If both Markdown and PDF are provided, use Markdown for structure/text understanding and use the PDF for figures, page context, visual reference, and extraction.
- If only a PDF is provided and parsing loses structure, ask whether the user can provide a Markdown conversion. Do not require or run a specific PDF-to-Markdown converter.
- Read the full paper/materials thoroughly.
- Extract: core contribution, key techniques, main theorems, comparison with prior work.
- Map notation conventions.
- Identify the paper's logical structure and which parts are slide-worthy.
- Internally note: prerequisite knowledge, natural section boundaries, what could be skipped or expanded.

**Do NOT present results or ask questions yet — proceed directly to Phase 1.**

---

## Phase 1: Needs Interview (MANDATORY — informed by Phase 0)

Conduct a **content-driven interview** (via `AskUserQuestion` / interactive prompt). The questions below are the **minimum required set** — you MUST also add paper-specific questions derived from Phase 0.

**Minimum required questions** (always ask):
1. **Duration**: How long is the presentation?
2. **Audience level**: Who are the listeners?
3. **Visual template** (unless user already supplied a custom template): read [templates/index.json](../templates/index.json) (or run `python3 scripts/init_deck.py --list`) and offer 3–4 presets matching the venue/topic (`neo-swiss` is default; full list: `neo-swiss`, `modern-minimal`, `moloch-academic`, `clean-serif`, `terminal`, `neobrutal-lab`, `risograph-zine`, `bauhaus-colorblock`, `industrial-technical`). Never suggest classic Beamer themes (`Madrid`, `Warsaw`, `Berlin`, etc.).

**Optional question** (ask when the talk is a journal club, defense, or user seems to want rehearsal support):
4. **Speaker notes**: Would you like speaker notes in Presenter View? If yes, `\note{}` blocks will be added per frame with telegraphic talking points (key message, transition cue, anticipated questions). Requires `\setbeameroption{show notes on second screen=right}` in preamble.

**Content-driven questions** (derive from Phase 0, ask as many as needed):
- **Prerequisite knowledge**: List concrete technical dependencies identified in Phase 0. Ask which ones the audience knows (e.g., *"The paper builds on sumcheck and polynomial commitments. Should I review these?"* — not *"familiar with basic algebra?"*).
- **Content scope**: Offer the paper's actual components as options. Ask which to emphasize, skip, or briefly mention.
- **Depth vs. breadth**: If the paper has both intuitive overview and detailed constructions, ask which the user prefers.
- **Paper-specific decisions**: E.g., if the paper compares two constructions, ask whether to present both equally or focus on one.

**Guidelines:**
- Options should come from the paper's actual content, not generic templates.
- 3–6 questions total; don't over-ask, don't under-ask.
- If something is obvious from context (e.g., user said "讨论班"), infer rather than ask.

**Slide count heuristic**: ~1 slide per 1.5–2 minutes.

**Timing allocation table:**

| Duration | Total slides | Intro/Motivation | Methods/Background | Core content | Summary/Conclusion |
|----------|-------------|------------------|-------------------|-------------|-------------------|
| 5min (lightning) | 5–7 | 1–2 | 0–1 | 2–3 | 1 |
| 10min (short) | 8–12 | 2 | 1–2 | 4–5 | 1 |
| 15min (conference) | 10–15 | 2–3 | 2–3 | 5–7 | 1–2 |
| 20min (seminar) | 13–18 | 3 | 2–3 | 6–9 | 2 |
| 45min (keynote) | 22–30 | 4–5 | 5–7 | 10–14 | 2–3 |
| 90min (lecture) | 45–60 | 5–6 | 8–12 | 25–35 | 3–4 |

**Talk-type specific tips:**

| Talk type | Key emphasis | Common mistake |
|-----------|-------------|----------------|
| Lightning (5min) | One core message, no background review | Cramming a full talk into 5 minutes |
| Conference (10–20min) | 1–2 key results, fast methods overview | Too much technical detail, no big picture |
| Seminar (45min) | Deep dive OK, but need visual rhythm | Wall-to-wall formulas without examples |
| Defense/Thesis | Demonstrate mastery, systematic coverage | Skipping motivation, rushing results |
| Journal club | Critical analysis, facilitate discussion | Summarizing without evaluating |
| Grant pitch | Significance → feasibility → impact | Too technical, not enough "why it matters" |

**Time distribution principle**: Spend 40–50% of time on core content (results/techniques). Max 3–4 consecutive theory-heavy slides before a worked example or visual break.

---

## Phase 2: Structure Plan (GATE — user must approve before drafting)

Produce a **detailed outline**. For each section:
- Section title
- Number of slides allocated
- Key content points per slide (1–2 lines each)
- TikZ diagrams or figures planned (brief description)
- Notation to introduce

**Present the plan to the user.** Ask: structure OK? Expand/shrink/cut anything?

**Do NOT proceed to drafting until user approves.**

---

## Phase 3: Draft (iterative, batched)

**This phase is the most critical. Follow all sub-rules strictly.**

### 3a. Writing Style

- **Telegraphic keywords**, not full sentences. Exception: one framing sentence per slide to set context.
- **Formulas and analysis interleave tightly** — define a quantity, then immediately state its cost/property/implication on the same slide. Never isolate a formula on one slide and its analysis on the next.
- **No conversational hedging** — never write "wait, not exactly", "actually, let me clarify", or similar. If a point needs qualification, state it precisely from the start.
- **Use `\textbf{}` for key terms** on first introduction; use `\pos{...}` for positive properties, `\con{...}` for drawbacks/limitations, `\HL{...}` for key findings (defined in preamble). **Never** redefine `\neg` (`\renewcommand{\neg}` breaks standard math negation `$\neg$`).

### 3a-2. Opening and Closing Strategies

**Opening slide (pick one strategy):**
- **Surprising statistic** — a counter-intuitive number that challenges assumptions
- **Provocative question** — something the audience cannot immediately answer
- **Real-world failure/problem** — "System X failed because..." → "How do we prevent this?"
- **Visual demonstration** — show the phenomenon before explaining it

The opening should create tension or curiosity that the rest of the talk resolves.

**Closing strategies:**
- **Call-back to opening** — revisit the opening question/problem, now answered (circular narrative)
- **3 key takeaways** — numbered, telegraphic, one slide. The audience remembers the last thing they see.
- **Open question / future direction** — leave the audience thinking, naturally invites Q&A
- **Never end on a bare "Thank You"** — the second-to-last content slide should deliver the lasting impression. The Thank You slide is a courtesy, not the conclusion.

### 3b. Mathematical Slide Patterns

Each math-heavy slide should follow one of these patterns:

**Definition slide:**
```
[Framing sentence: why this definition matters]
[Formal definition in display math]
[Key properties / immediate consequences as 2-3 bullet items]
```

**Construction/Algorithm slide:**
```
[One-line goal statement]
[Core equation / algorithm steps]
[Complexity analysis: prover cost, verifier cost, soundness]
```

**Comparison slide:**
```
[Side-by-side table: prior work vs this work]
[1-2 lines highlighting the key difference]
```

**Insight/Remark slide (adds value beyond the paper):**
```
[Observation the paper doesn't emphasize, or a comparison with related work]
[Why this matters / what it implies]
```

Every slide must have a clear **takeaway** — the one thing the audience should remember.

**Theorem/Proof slide (for formal mathematical statements):**
```latex
[Framing sentence: informal statement of the result]
\begin{theorem}[Optional name]
  [Formal statement in display math]
\end{theorem}
[Key implication or "why this matters" as 1-2 bullets]
```
- Proof on the **next** slide (never cramming theorem + proof on one slide).
- For long proofs: show proof sketch (key steps only), put full proof in backup slides.
- Use `\begin{proof}[Proof sketch]` to signal abbreviated proofs.

**Cross-referencing between slides:**
- Label key slides with `\label{slide:construction}` inside the frame.
- Reference from other slides: `see Slide~\ref{slide:construction}` or clickable `\hyperlink{slide:construction}{\beamerbutton{Back to Construction}}`.
- In backup slides, always hyperlink back to the main slide that motivates them.

### 3c. Content Density Constraints

**Upper bounds (per slide):**
- ≤ 7 bullet points or items
- ≤ 2 displayed equations (more → split)
- ≤ 5 new symbols introduced
- ≤ 2 colored boxes (`alertblock` / `exampleblock` / `block`)

**Lower bounds (per slide):**
- Each slide MUST contain at least one substantive element: a formula, diagram, table, theorem statement, or algorithm
- A slide with only ≤ 3 short text-only bullets is **too sparse** — merge with an adjacent slide or add a formula/diagram
- Pure text-only bullet slides should be ≤ 30% of the total deck

**Density self-check after each batch:**
- Count slides that have zero formulas/diagrams/tables → flag if > 30% of batch
- Count slides with ≤ 3 short items and no math → candidates for merging

### 3d. Batch Workflow

- Initialize the deck from the chosen template first: `python3 scripts/init_deck.py <template-id> path/to/slides.tex` (copies `template.tex` and any companion `.sty` assets without copying preview files).
- *Fallback only if scaffolding is impossible:* start from a frameless `\documentclass[aspectratio=169,10pt]{beamer}` preamble with `\usetheme{default}`, `\setbeamertemplate{navigation symbols}{}`, `\setbeamertemplate{footline}[frame number]`, packages `amsmath,amssymb,amsthm,booktabs,mathtools,stmaryrd,graphicx,hyperref,tikz` (`arrows.meta,positioning,decorations.pathreplacing`), and semantic colors `\pos{}` (`#0173B2`), `\con{}` (`#DE8F05`), `\HL{}` (`#029E73`), `neutral` (`gray 0.55`).
- Work in batches of 5–10 slides, following the approved structure.
- After each batch, **compile** (`xelatex -interaction=nonstopmode`) to catch errors early — fixing 2 issues in a 10-slide batch is far cheaper than fixing 12 issues in a 40-slide deck at Phase 5.
- After each batch, self-check: notation consistency, density constraints, motivation-before-formalism.
- Continue to next batch only after current batch compiles cleanly and passes self-check.

### 3e. Table Best Practices (Alignment & Typography)

- **Always center standalone tables** — wrap every standalone table in `\begin{center}...\end{center}` (or `\centering` inside `table`). Left-aligned standalone tables look misaligned on slides.
- **Never place a table immediately after the frame title** — themes with a colored header bar visually merge with `\toprule`, making the table look stuck to the title. Always insert `\vspace{4pt}` (or introductory framing text) between the frame title and `\toprule`. The compiler emits **zero warnings** for this — it must be checked visually.
- **Booktabs only** — always use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`, `\cmidrule(lr){a-b}`). Never use vertical lines (`|`) or raw `\hline`. Trim outer column padding symmetrically with `@{}` on BOTH edges (`{@{}lrrr@{}}`), never on one edge only.
- **Strict column alignment discipline** (prevents jagged/drifting columns):
  - **Text / row labels → left-aligned (`l`)**; multi-line text columns MUST use `>{\raggedright\arraybackslash}p{W}` (requires `\usepackage{array}`) so words never stretch into ugly justified gaps.
  - **Numbers / metrics / timings → ALWAYS right-aligned (`r`, or `siunitx` `S`)** so digits, decimal points, `%`, `×`, and `±` line up vertically down the column.
  - **Short uniform tokens ONLY → centered (`c`)** (e.g., `✓`/`✗`, `Yes`/`No`, `O(n)`, single-word badges).
  - **Never mix `c` and `r` across peer numeric columns** in the same table.
  - **Match header alignment to column alignment** — avoid overriding a wide `r` column header with `\multicolumn{1}{c}{...}` when it makes the header drift away from the digits; for `siunitx` `S` columns, wrap text headers in `{Header}`.
  - **Consistent numeric precision & tabular numerals** — format all values in a numeric column with the same decimal places (e.g., `77.4`, `81.9`, not `77` vs. `81.92`) and consistent unit notation (put `%` or `ms` once in the header rather than repeating it inconsistently in cells). For bold best numbers alongside plain numbers, prefer tabular lining numerals (`\ttfamily` or `siunitx` with `detect-weight`) so bolding does not shift column widths.
- **Uniform font size & typography across the entire table**:
  - Declare **ONE** font size (`\small` or `\footnotesize`, never `\tiny`) and optional `\setlength{\tabcolsep}{4pt}` / `\renewcommand{\arraystretch}{1.15}` *before* `\begin{tabular}` — applies uniformly to header and every row.
  - **Never mix different font sizes inside individual cells, rows, or columns** of the same table (e.g., normal header with `\scriptsize` cells, or one shrunken column next to normal columns).
  - **Avoid `\resizebox{\textwidth}{!}{...}` on tables** — scaling a tabular silently shrinks its actual point size to an arbitrary odd size (e.g., `6.8pt`), breaking typographic consistency with surrounding text and other tables. Fix wide tables in order: (1) shorten verbose headers/units, (2) drop non-essential columns or split across slides, (3) reduce `\tabcolsep` to `3–4pt`, (4) step down uniformly to `\footnotesize`. Use `\resizebox` only if a table still overflows after all four steps, and verify legibility visually.
- **Size & pagination bounds** — max 6–7 columns, 8–10 data rows per slide. More → split across slides following these rules:
  - Each continuation slide repeats the full header row (`\toprule` + header + `\midrule`).
  - Append " (cont'd)" to the frame title: `\frametitle{Results (cont'd)}`.
  - Split at logical row group boundaries (e.g., between algorithm families, dataset groups) — never mid-group.
  - Last page must have ≥ 3 data rows; if fewer, merge with the previous page.
  - Each page gets its own takeaway line below the table if the subset tells a different story.
- **Highlighting & captions** — highlight key rows/cells with `\cellcolor{positive!15}` or `\textbf{}` (bold the best result in each row/column of comparison tables). Caption below table in `\small`, or use the frame title as the implicit caption.

```latex
% Good: symmetric @{}, left text + right numeric columns, uniform \small, consistent decimals
\vspace{4pt}
\begin{center}
\small\setlength{\tabcolsep}{6pt}
\begin{tabular}{@{}lrrr@{}}
  \toprule
  \textbf{Method} & \textbf{Acc. (\%)} & \textbf{F1 (\%)} & \textbf{Latency (ms)} \\
  \midrule
  Baseline A      & 77.4 & 75.1 & 14.2 \\
  Baseline B      & 79.0 & 77.6 & 11.8 \\
  \textbf{Ours}   & \textbf{82.3} & \textbf{81.0} & \textbf{9.4} \\
  \bottomrule
\end{tabular}
\end{center}
```

### 3f. Algorithm and Code Display

- Pseudocode ≤ 10 lines per slide. If longer, split into "high-level overview" and "key subroutine" slides.
- Highlight the critical line(s): use `escapeinside` in `listings` or `\colorbox` in `algorithm2e`.
- Input/output clearly stated at the top of the algorithm.
- Use consistent naming: variables in math italic (`$x$`), functions in sans-serif or typewriter.
- For code (not pseudocode): `\ttfamily\small`, syntax highlighting via `listings`. Show only the relevant fragment — never dump an entire source file.

### 3g. Layout Balance & Alignment Grid

Good slides feel intentionally composed along a clean grid rather than randomly dropped onto the canvas. Apply these four balance checks on every multi-component slide:

1. **Margin & grid alignment (`onlytextwidth`)**:
   - Always pass `onlytextwidth` to Beamer `columns`: `\begin{columns}[T,onlytextwidth]` or `\begin{columns}[c,onlytextwidth]`. Without `onlytextwidth`, Beamer adds extra outer padding so column edges drift out of alignment with the frame title, framing sentence, and full-width boxes above/below.
   - Keep total column widths in `0.94–0.98\textwidth` (leaving a clean `2–6%` center gutter; never `> 1.0\textwidth`, and avoid `< 0.85\textwidth` which leaves lopsided margins).
2. **Choose `[T]` vs. `[c]` purposefully**:
   - Use **`[T,onlytextwidth]`** for **peer text columns** or **side-by-side equal-height cards** (`\eqboxrow{<id>}`) so baselines/top edges align cleanly.
   - Use **`[c,onlytextwidth]`** when pairing a **tall figure/diagram/table** with a **shorter list or callout** so the shorter side is vertically centered rather than pinned to the top with a glaring empty void underneath.
3. **Left–right & top–bottom visual weight balance**:
   - **Horizontal balance**: adjacent columns should occupy comparable vertical height (roughly within ~1.5× of each other). If one column fills 85% of the frame while the other holds only 2 short bullets (<30% height), rebalance by: adjusting the split ratio (`0.55` + `0.42`), moving the takeaway full-width below both columns, adding a complementary equation/diagram, or switching from left–right to top–bottom layout.
   - **Vertical distribution**: aim for ~60–80% vertical canvas utilization with balanced breathing room top and bottom. Avoid top-heavy slides where all content crowds into the upper half leaving >40% dead whitespace at the bottom, and avoid bottom-crushed slides touching the footline.
   - **Stacked axis consistency**: when stacking a visual/table above a takeaway box or bullets, align their left/right edges (or center both symmetrically) with consistent vertical gaps (`6–10pt`), rather than pairing a narrow off-center table with a full-width box right beneath it.
4. **Same-row symmetry**:
   - Side-by-side cards/boxes MUST match height via `\eqboxrow{<id>}` (tcolorbox `equal height group`); inline stickers/badges/TikZ pipeline nodes on one horizontal row MUST share uniform `text height`/`text depth` or `minimum height`.

---

## Phase 4: Figures

→ **Load [tikz-standards.md](./tikz-standards.md)** for full `figures4papers` house style, `pubplot` / `groupplots` / `fillbetween` / CSV / error-bar `pgfplots` presets, AI/ML/DL TikZ patterns, and the Matplotlib `rcParams` export preset.

Slide-level rules during Phase 4:
- **Tool choice:** Native TikZ for architectures/flowcharts/proof geometry; `pgfplots` (with explicit `width`/`height` and external CSVs) for bars/trends/scatters; Python/Matplotlib (vector PDF or 300–600 DPI PNG) for >500 points, dense heatmaps (>8×8), or complex multi-panel grids.
- **One message per figure:** split dense multi-panel journal figures across slides, or use a wide horizontal 2–3 metric `groupplots` row with one shared legend.
- **Progressive disclosure:** build complex diagrams incrementally across separate slides (never `\pause`).
- **Subfigures:** use `\begin{subfigure}{0.48\textwidth}` (`\usepackage{subcaption}`) for side-by-side panels; max 2 subfigures per slide.

---

## Phase 5: Quality Loop (MANDATORY — iterative)

After completing the full draft, enter the quality loop:

```
┌─→ 5a. Compile (2-pass XeLaTeX) + run scripts/validate.py
│   5b. Self-Review (structure + content + visual)
│   5c. Score (apply rubric)
│   5d. Fix all issues found
└── If score < 90 and round < 3: loop back to 5a
    If score ≥ 90 or round = 3: report to user
```

### 5a. Compilation & Automated Validation
- 2-pass XeLaTeX compilation (run `bibtex` first if using an external `.bib` file).
- Run `python3 scripts/validate.py FILE.tex [DURATION_MIN]` (from the skill directory).
- Check: errors, `Overfull \hbox`, `Overfull \vbox`, undefined references/citations, static hard rules.
- Open PDF for visual inspection.

### 5b. Self-Review & Delivery Checklist

*Compilation & structure:*
- [ ] Passes Verification Protocol (`xelatex` exit 0, no `Overfull \hbox > 10pt` or `\vbox > 5pt`, all citations/refs resolve, `scripts/validate.py` clean)
- [ ] Slide count matches plan (±2 tolerance), logical flow (`motivation → background → technique → results → summary`), transitions between major sections
- [ ] Every definition has motivation + worked example within 2 slides; no >4 consecutive formal slides without an example or visual break
- [ ] References slide present (second-to-last, before Thank You) and `\appendix` backup slides included

*Content density:*
- [ ] No sparse slides (≤ 3 short bullets with no math/diagram); pure text-only slides ≤ 30% of deck
- [ ] Within upper bounds per slide: ≤ 7 bullets, ≤ 2 equations, ≤ 5 new symbols, ≤ 2 colored boxes

*Visuals, tables, layout & cleanliness:*
- [ ] No content overflow inside colored boxes (visual PDF check; ~85% effective width)
- [ ] TikZ diagrams fit remaining height (~70mm on mixed slides), zero overlaps, all marked points/dashed terminations computed via `\pgfmathsetmacro`, fonts ≥ `\footnotesize` (or `\scriptsize` edge labels; never `\tiny`)
- [ ] Tables centered, separated from title bar, `booktabs` only (no `|`), consistent column alignment (`l`/`r`/`S`, matching decimals/headers), one uniform font size (no `\resizebox` distortion)
- [ ] Slide layouts balanced (`onlytextwidth`, `[T]` vs `[c]` chosen purposefully, equal-height same-row cards via `\eqboxrow{<id>}`, balanced left–right weight and vertical whitespace)
- [ ] Notation consistent across deck, `\neg` never redefined, zero unreplaced placeholders (`[name]`, `[TODO]`, `[XXX]`)

### 5c. Quality Score (Canonical 100-Point Rubric)

Start at **100** and deduct per issue (used for both `create` Phase 5 and `excellence`):

| Severity | Issue | Deduction |
|----------|-------|-----------|
| Critical | Compilation failure | -100 |
| Critical | Equation overflow (slide or box-interior) | -20 |
| Critical | TikZ diagram overflows slide boundary (clipped at bottom/right) | -15 per diagram |
| Critical | Undefined control sequence / citation | -15 |
| Critical | `Overfull \hbox` > 10pt or `Overfull \vbox` > 5pt | -10 |
| Major | Content overflow inside colored box (vertical or horizontal, visual-only) | -10 per box |
| Major | TikZ marked points not on curve (hardcoded y-values instead of computed) | -8 per diagram |
| Major | Sparse slide (≤ 3 items, no math/diagram) | -5 per slide |
| Major | TikZ label overlap | -5 |
| Major | Missing references slide | -5 |
| Major | Table `\toprule` visually merged with title bar (no spacing after frame title) | -5 per slide |
| Major | Table column alignment / font inconsistency (mixed `c`/`r` on numbers, vertical `|`, mismatched cell sizes, or `\resizebox` distortion) | -5 per table |
| Major | Slide layout imbalance (lopsided columns, missing `onlytextwidth` drift, unequal same-row box heights, or >40% dead whitespace) | -5 per slide |
| Major | Unreplaced placeholders (`[name]`, `[TODO]`, etc.) | -5 |
| Major | Table not centered (standalone table without `\begin{center}`) | -3 per table |
| Major | Notation inconsistency | -3 |
| Minor | `\vspace` overuse (> 3 per slide) | -1 |
| Minor | Font size reduction (`\footnotesize` etc.) | -1 per slide |

**Thresholds:**
- **≥ 90 (`EXCELLENT`)**: Ready to deliver. Report to user.
- **80–89 (`GOOD`)**: Acceptable. Fix remaining majors if possible, report with caveats.
- **60–79 (`NEEDS WORK`) / < 60 (`POOR`)**: Must fix. Loop back and resolve critical/major issues.

### 5d. Fix

Fix all critical and major issues, re-compile, and re-validate. Exit loop once Score ≥ 90 and the 5b checklist passes (max 3 rounds to avoid infinite loops).
