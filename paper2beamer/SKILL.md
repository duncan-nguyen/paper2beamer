---
name: paper2beamer
description: |
  paper2beamer — Academic Beamer LaTeX slide workflow: create, compile, review, and polish presentations.
  Use this skill whenever the user works on Beamer .tex slide decks, or asks to create slides,
  make a presentation, prepare a lecture, build a talk, or generate Beamer slides from a paper PDF or Markdown.
  Covers: creation, editing, compilation, proofreading, visual audit, pedagogical review,
  figures4papers-style TikZ/pgfplots diagrams, figure extraction, and comprehensive quality checks.
  Trigger on: paper2beamer, beamer, slides, lecture, presentation, seminar talk, conference talk, defense slides,
  tikz, compile latex, proofread slides, slide review, 讨论班, 论文讲解.
  Do NOT trigger on: powerpoint, pptx, PPT, 做PPT — use the powerpoint-slides skill instead.
argument-hint: "[action] [file] — actions: create, compile, review, audit, pedagogy, tikz, excellence, devils-advocate, visual-check, validate, extract-figures"
allowed-tools: ["Read", "Write", "Edit", "Bash", "Grep", "Glob", "Agent", "AskUserQuestion", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet"]
---

# paper2beamer — Beamer Slide Workflow

Universal skill for academic Beamer presentations. Full lifecycle:
**create → compile → review → polish → verify.**

> **Progressive Disclosure:** Core rules, preamble, and action routing live here. Load the detailed reference file for the active action only when needed:
> - `create` → [references/create-workflow.md](./references/create-workflow.md)
> - `tikz` → [references/tikz-standards.md](./references/tikz-standards.md)
> - `review`, `audit`, `pedagogy`, `excellence`, `devils-advocate`, `visual-check`, `validate`, `extract-figures` → [references/review-actions.md](./references/review-actions.md)
> - Automated scripts → [scripts/init_deck.py](./scripts/init_deck.py) (scaffold from template) & [scripts/validate.py](./scripts/validate.py) (validate `.tex`/`.log`/PDF)
> - Visual templates → [templates/index.json](./templates/index.json) & [templates/README.md](./templates/README.md) (`neo-swiss` default, `modern-minimal`, `moloch-academic`, `clean-serif`, `terminal`, `neobrutal-lab`, `risograph-zine`, `bauhaus-colorblock`, `industrial-technical`)

---

## 0. TEMPLATES & REFERENCE PREAMBLE

Each template lives in its own self-contained folder `templates/<id>/` with `template.tex` + any companion `.sty` assets. Read [templates/index.json](./templates/index.json) to inspect options, and scaffold a new deck in one command:

```bash
python3 scripts/init_deck.py <template-id> path/to/slides.tex
```

| Template ID | Folder | Style & Best Use |
|-------------|--------|------------------|
| **`neo-swiss`** *(Default)* | [templates/neo-swiss/](./templates/neo-swiss/template.tex) | Strict Swiss editorial hairline grid (`beamerthemeneoswiss.sty`), Vermilion Red accent for active paths & Ours (ICLR / ICML / ACL Orals) |
| **`modern-minimal`** | [templates/modern-minimal/](./templates/modern-minimal/template.tex) | Flat white canvas, `Inter`/`Lato` typography, uniform thin-bordered high-contrast cards, bottom progress bar (CS / AI / ML conferences) |
| **`moloch-academic`** | [templates/moloch-academic/](./templates/moloch-academic/template.tex) | Modern Moloch/Metropolis dark-slate header, balanced pastel cards, frametitle progress bar, `[standout]` pivot slides (seminars & defenses) |
| **`clean-serif`** | [templates/clean-serif/](./templates/clean-serif/template.tex) | Academic serif matched to math, understated indigo rules, numbered AMS theorems (pure math & theory lectures) |
| **`terminal`** | [templates/terminal/](./templates/terminal/template.tex) | Retro monospaced B&W window style (`beamerthemeterminal.sty` auto-copied by `init_deck.py`), `tbox`/`pbox`/`ibox`, `\terminalscreen` (systems / security / CLI talks) |
| **`neobrutal-lab`** | [templates/neobrutal-lab/](./templates/neobrutal-lab/template.tex) | Vibrant Neo-Brutalist pop style (`beamerthemeneobrutallab.sty`), `popcard`, `\sticker`, `\hlmark` (energetic Math/AI/ML lectures & conference talks) |
| **`risograph-zine`** | [templates/risograph-zine/](./templates/risograph-zine/template.tex) | Risograph print-studio style (`beamerthemerisograph.sty`), Riso Cream, hard offset shadows, Cobalt + Orange overprint (NeurIPS / ICML Spotlights) |
| **`bauhaus-colorblock`** | [templates/bauhaus-colorblock/](./templates/bauhaus-colorblock/template.tex) | Architectural full-bleed color-blocking (`beamerthemebauhaus.sty`), Ultramarine / Yellow / Vermilion functional coding (CVPR / ICCV Highlights) |
| **`industrial-technical`** | [templates/industrial-technical/](./templates/industrial-technical/template.tex) | Engineering spec-sheet (`beamerthemeindustrial.sty`), 4-corner `+` crosshairs, `specbox`, Signal Blue & Amber (ICML / MLSys / ICSE Orals) |

Always scaffold from `templates/neo-swiss/` (or another modern preset above) via `init_deck.py` — **never use classic Beamer themes** (`Madrid`, `Warsaw`, `Berlin`, `Boadilla`, etc.). Minimal frameless inline fallback only if scaffolding is impossible:

```latex
\documentclass[aspectratio=169,10pt]{beamer}

\usetheme{default}
\usecolortheme{default}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}[frame number]

\usepackage{amsmath,amssymb,amsthm,booktabs,mathtools}
\usepackage{stmaryrd}  % for \llbracket, \rrbracket
\usepackage{graphicx}  % for \includegraphics (extracted figures)
\usepackage{hyperref}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,decorations.pathreplacing}

% Semantic colors — use in BOTH text and TikZ for global consistency
\definecolor{positive}{HTML}{0173B2}       % blue (correct, advantage)
\definecolor{negative}{HTML}{DE8F05}       % orange (limitation, drawback)
\definecolor{emphasis}{HTML}{029E73}       % green (highlight, key finding)
\definecolor{neutral}{gray}{0.55}          % muted context
\definecolor{cbPurple}{HTML}{CC78BC}       % additional accent
\newcommand{\pos}[1]{\textcolor{positive}{#1}}
\newcommand{\con}[1]{\textcolor{negative}{#1}}
\newcommand{\HL}[1]{\textcolor{emphasis}{#1}}
```

**Rules:**
- **Always `10pt`** and **`aspectratio=169`** (produces `453.54 x 255.12 pts`).
- **Default presenter:** ask the user for name/affiliation during Phase 1; if unspecified, use `\author{Presenter: [name]}` / `\institute{[Institution]}` as temporary draft values and remind the user to replace placeholders before delivery.
- **Never redefine `\neg`** (`\renewcommand{\neg}` breaks standard math negation `$\neg$`). Always use `\con{}` for negative semantic color.
- **Fonts & multilingual (XeLaTeX):** add `\usepackage{fontspec}` for custom system fonts (or `\usepackage{xeCJK}` + `\setCJKmainfont{...}` / `\usepackage{ctex}` for Chinese/CJK slides; Latin Modern handles English/Vietnamese well with Unicode input or `fontspec`).
- **Optional packages** (add only when needed):
  - Citations: `\usepackage{natbib}` only if using `\citet`/`\citep`; otherwise use standard `\cite{...}` with `thebibliography`.
  - Algorithms: `\usepackage[ruled,lined]{algorithm2e}` (`\SetAlgoLined`, `\DontPrintSemicolon`), `algorithmic`, or `listings` (max 10 lines/slide; highlight via `escapeinside={(*@}{@*)}`).
  - Data plots & subfigures: `\usepackage{pgfplots}` (`\pgfplotsset{compat=1.18}`) and `\usepackage{subcaption}`.
  - Theorems: Beamer provides `theorem`, `lemma`, `corollary`, `definition`, `example`, `proof` out of the box.

---

## 1. HARD RULES (Non-Negotiable)

1. **No overlays** — never use `\pause`, `\onslide`, `\only`, `\uncover`. Use multiple slides for progressive builds and `\textcolor{neutral}{}` to mute prior items.
2. **Max 2 colored boxes per slide** — more dilutes emphasis. Demote transitional remarks to plain italic.
3. **Motivation before formalism** — every concept starts with "Why?" before "What?".
4. **Worked example within 2 slides** of every definition.
5. **XeLaTeX only** — never `pdflatex`.
6. **Beamer `.tex` is the single source of truth** — TikZ diagrams, content, and notation originate here.
7. **Verify after every task** — compile, check logs (both `Overfull \hbox` and `Overfull \vbox`), validate, and inspect PDF.
8. **Telegraphic style** — keyword phrases (≤ 2 lines / ~15 words per bullet), not full manuscript sentences. Exception: one framing sentence per slide.
9. **Every slide earns its place** — each slide must contain at least one substantive element (formula, diagram, table, theorem, or algorithm). Pure text-only slides ≤ 30% of deck.
10. **Box-interior overflow guard** — `alertblock`/`exampleblock`/`block` add internal padding (~15% less width, ~12–16pt extra height), and **Beamer suppresses overflow warnings inside blocks**. Limit box content to one display equation OR 2–3 short bullets (not both), never use `\qquad` or aggressive `\vspace{-Xpt}` inside a box, and visually verify every box in PDF.
11. **Reference slide** — second-to-last main slide (before Thank You) must be **References** (`\begin{thebibliography}{9}` with `\small`, primary paper + 3–5 key works).
12. **Color and contrast standards** — WCAG AA contrast ≥ 4.5:1. Never use red+green for binary contrasts. Use `\pos{}` (blue), `\con{}` (orange), `\HL{}` (green), and `neutral` (gray). Limit palette to 3–5 colors.
13. **Visual hierarchy in font sizes** — never use `\tiny` for any user-facing content (captions, labels, or plot annotations; use `\footnotesize` or `\scriptsize` minimum).
14. **Backup slides** — after Thank You, include 3–5 backup slides under `\appendix` behind a `Backup Slides` divider. Backup slides do NOT count toward talk timing.
15. **Columns & same-row box alignment** — `\begin{columns}[T]` + `\column{W\textwidth}`: two columns `0.48` + `0.48`, figure+text `0.45–0.55` + `0.40–0.50`, max 3 columns (each `≤ 0.30`). Never nest columns. **Any boxes, cards, flowchart nodes, or inline badges/stickers placed on the same horizontal row MUST share identical height** — use `\eqboxrow{<id>}` for side-by-side cards and fixed `text height`/`text depth` (or `\strut`) for inline pills/stickers. Maintain clear border/tint contrast against the background (no thick left-stripe accent bars).

---

## 2. ACTIONS

Parse `$ARGUMENTS` (or the user's request) to select the action. If unspecified, ask.

### 2.1 `compile [file]`

3-pass XeLaTeX (+ `bibtex` when an external `.bib` file is used):

```bash
xelatex -interaction=nonstopmode FILE.tex
# Run bibtex FILE only if the deck uses \bibliography{...}
xelatex -interaction=nonstopmode FILE.tex
xelatex -interaction=nonstopmode FILE.tex
```

Post-compile checks (or run `python3 scripts/validate.py FILE.tex`):
- Check `.log` for errors, `Overfull \hbox` (> 10pt critical), `Overfull \vbox` (> 5pt critical)
- Check for `Undefined control sequence`, undefined citations/references, `Label(s) may have changed`
- Report: exit status, `Overfull \hbox` & `Overfull \vbox` counts/max, undefined items, page count

### 2.2 `create [topic]`

Collaborative, iterative lecture creation with strict phase gates:
**Phase 0 (Material Analysis) → Phase 1 (Needs Interview) → Phase 2 (Structure Plan — Approval Gate) → Phase 3 (Batched Draft) → Phase 4 (Figures) → Phase 5 (Quality Loop, target ≥ 90).**

→ **Read [references/create-workflow.md](./references/create-workflow.md) before starting `create`.**

Key constraints at a glance:
- Inputs: `.md`, `.pdf`, or both (prefer `.md` for semantic text/equations, `.pdf` for figures/visual layout).
- Slide count heuristic: ~1 slide per 1.5–2 min (5min→5–7, 10min→8–12, 15min→10–15, 20min→13–18, 45min→22–30, 90min→45–60).
- Density bounds: ≤ 7 bullets, ≤ 2 display equations, ≤ 5 new symbols, ≤ 2 colored boxes per slide.
- Tables: always `booktabs`, centered in `\begin{center}...\end{center}`, separated from title bar by `\vspace{4pt}` or framing text.

### 2.3 `review [file]` or `proofread [file]`

Read-only proofreading across 5 categories: **Grammar, Typos (incl. unreplaced placeholders), Overflow, Consistency, Academic quality**.
→ **Read [references/review-actions.md](./references/review-actions.md) for the exact report format.**

### 2.4 `audit [file]`

Read-only visual layout audit (Overflow, Font consistency, Box fatigue, Spacing, Layout) using the spacing-first fix priority.
→ **Read [references/review-actions.md](./references/review-actions.md).**

### 2.5 `pedagogy [file]`

Read-only holistic pedagogical review validating 13 patterns + deck-level checks.
→ **Read [references/review-actions.md](./references/review-actions.md).**

### 2.6 `tikz [file]`

TikZ / `pgfplots` diagram authoring, iterative review, and SVG extraction (styled after `figures4papers`).
- Minimalist publication house style: remove top/right spines (`axis x line*=bottom, axis y line*=left`), frameless legends or direct labels, crisp black-edged bars (`draw=black`) with print-safe hatch/alpha ablations, and dynamic y-limits.
- Compute ALL curve points/intersections via `\pgfmathsetmacro` (never hardcode y-values).
- Estimate bounding box height `(max y - min y) * yscale * 10 mm` against ~70mm usable height on 16:9 mixed slides.
→ **Read [references/tikz-standards.md](./references/tikz-standards.md) before authoring or reviewing TikZ.**

### 2.7 `excellence [file]`

Multi-dimensional review dispatching parallel agents/tasks (Visual audit, Pedagogical review, Proofreading, TikZ review, optional Domain review) and synthesizing one report (`EXCELLENT / GOOD / NEEDS WORK / POOR`).
→ **Read [references/review-actions.md](./references/review-actions.md).**

### 2.8 `devils-advocate [file]`

Challenge slide design with 5–7 targeted pedagogical questions (Ordering, Prerequisites, Gaps, Alternative presentations, Notation conflicts, Cognitive load, Standalone readability).
→ **Read [references/review-actions.md](./references/review-actions.md).**

### 2.9 `visual-check [file]`

Render compiled PDF pages to 200 DPI images (`fitz` or `pdftoppm`, or multimodal PDF read) and systematically inspect every slide for edge overflow, box-interior overflow, TikZ overlaps, and typography.
→ **Read [references/review-actions.md](./references/review-actions.md).**

### 2.10 `validate [file] [duration]`

Run quantitative checks against PDF metadata, `.log` diagnostics (`Overfull \hbox` + `Overfull \vbox`), and `.tex` hard rules:

```bash
python3 scripts/validate.py FILE.tex [DURATION_MIN]
```

Expected 16:9 Beamer page size: **`453.54 x 255.12 pts`** (ratio ≈ 1.778).
→ **Read [references/review-actions.md](./references/review-actions.md) for full rules and report format.**

### 2.11 `extract-figures [pdf] [pages]`

Extract figures from paper PDFs via `pdftoppm` / `pdfimages` (or `pdf-mcp` if configured), save to `figures/fig-<label>.png`, clean up temporary page dumps, and output attributed LaTeX snippets (`\cite{...}`) with `trim`/`clip` guidance.
→ **Read [references/review-actions.md](./references/review-actions.md).**

---

## 3. QUALITY SCORING

Start at **100** (Phase 5 numeric rubric during `create`):

| Severity | Issue | Deduction |
|----------|-------|-----------|
| Critical | Compilation failure | -100 |
| Critical | Equation overflow (slide or box-interior) | -20 |
| Critical | TikZ diagram overflows slide boundary | -15 per diagram |
| Critical | Undefined control sequence / citation / reference | -15 |
| Critical | `Overfull \hbox` > 10pt or `Overfull \vbox` > 5pt | -10 |
| Major | Content overflow inside colored box (visual-only) | -10 per box |
| Major | TikZ marked points not on curve (hardcoded y-values) | -8 per diagram |
| Major | Sparse slide (≤ 3 items, no math/diagram) | -5 per slide |
| Major | TikZ label overlap | -5 |
| Major | Missing references slide | -5 |
| Major | Table `\toprule` visually merged with title bar | -5 per slide |
| Major | Unreplaced placeholders (`[name]`, `[TODO]`, etc.) | -5 |
| Major | Table not centered (standalone table without `\begin{center}`) | -3 per table |
| Major | Notation inconsistency | -3 |
| Minor | `\vspace` overuse (> 3 per slide) | -1 |
| Minor | Font size reduction (`\footnotesize` etc.) | -1 per slide |

**Thresholds:** `≥ 90` Ready | `80–89` Acceptable (with caveats) | `< 80` Must fix.

---

## 4. VERIFICATION PROTOCOL

**Every task ends with verification.** Non-negotiable.

```
[ ] Compiled without errors (xelatex exit code 0)
[ ] No Overfull \hbox > 10pt and no Overfull \vbox > 5pt
[ ] All citations and cross-references resolve
[ ] scripts/validate.py passes (no hard-rule violations)
[ ] Visual spot-check of modified slides (especially colored boxes and TikZ)
```

---

## 5. DOMAIN REVIEW (Template)

For substantive correctness, review through 5 lenses:
1. **Assumption stress test** — all assumptions stated, sufficient, necessary?
2. **Derivation verification** — each step follows? Decomposition sums to whole?
3. **Citation fidelity** — slide accurately represents cited paper?
4. **Code-theory alignment** — code implements exact formula from slides?
5. **Backward logic check** — read conclusion → setup, every claim supported?

Severity: `CRITICAL` = math wrong | `MAJOR` = missing assumption | `MINOR` = could be clearer.

---

## 6. TROUBLESHOOTING

- **`! Undefined control sequence. \llbracket`**: add `\usepackage{stmaryrd}` (or fallback `\newcommand{\llbracket}{[\![}`).
- **`! Undefined control sequence. \citet`**: load `\usepackage{natbib}` or switch to standard `\cite{...}`.
- **`Overfull \vbox` on a slide**: reduce `\vspace` → shorten text / figure height → split slide → `\small` on one element → `\footnotesize` (never `\tiny`).
- **`Font "XXX" not found` or missing CJK glyphs (XeLaTeX)**: check `fc-list | grep "FontName"`; load `fontspec` / `xeCJK` with an installed font or fall back to Latin Modern.
- **Equations overflow slide width**: break with `\begin{align}` → introduce intermediate variables → `\resizebox{\textwidth}{!}{...}` as last resort.
- **PDF images don't render in Quarto/web**: convert via `pdf2svg input.pdf output.svg`.
- **Box-interior overflow with 0 compiler warnings**: Beamer suppresses block overflow warnings. Remove negative `\vspace`, keep box to one equation OR a few short bullets, replace `\qquad` with `\quad`, and verify visually in the compiled PDF.
