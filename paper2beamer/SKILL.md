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

> **Progressive Disclosure:** Core rules and routing live here. Load the detailed reference file for the active action only when needed:
> - `create` → [references/create-workflow.md](./references/create-workflow.md) (Phase 0–5, density, tables, layout balance, Quality Scoring rubric)
> - `tikz` → [references/tikz-standards.md](./references/tikz-standards.md) (`figures4papers` TikZ/`pgfplots`/Matplotlib standards & AI/ML/DL patterns)
> - `review`, `audit`, `pedagogy`, `excellence`, `devils-advocate`, `visual-check`, `validate`, `extract-figures`, domain review → [references/review-actions.md](./references/review-actions.md)
> - Scripts & templates → [scripts/init_deck.py](./scripts/init_deck.py), [scripts/validate.py](./scripts/validate.py), [templates/index.json](./templates/index.json)

---

## 0. TEMPLATES & PREAMBLE RULES

Scaffold every new deck from a bundled modern preset (automatically copies `template.tex` and companion `.sty` assets):

```bash
python3 scripts/init_deck.py <template-id> path/to/slides.tex   # --list to inspect all presets
```

**Presets** (canonical metadata in [templates/index.json](./templates/index.json), visual gallery in [templates/README.md](./templates/README.md)):
`neo-swiss` *(default)* · `modern-minimal` · `moloch-academic` · `clean-serif` · `terminal` · `neobrutal-lab` · `risograph-zine` · `bauhaus-colorblock` · `industrial-technical`.
**Never use classic Beamer themes** (`Madrid`, `Warsaw`, `Berlin`, `Boadilla`, etc.). Minimal frameless inline fallback lives in [references/create-workflow.md](./references/create-workflow.md#3d-batch-workflow).

**Preamble rules:**
- **Always `10pt`** and **`aspectratio=169`** (produces `453.54 x 255.12 pts`).
- **Presenter metadata:** ask for name/affiliation in Phase 1; if unspecified, use `\author{Presenter: [name]}` / `\institute{[Institution]}` temporarily and remind the user to replace before delivery.
- **Never redefine `\neg`** (`\renewcommand{\neg}` breaks math `$\neg$`). Use semantic macros `\pos{}` (blue `#0173B2`), `\con{}` (orange `#DE8F05`), `\HL{}` (green `#029E73`), and `neutral` (`gray 0.55`).
- **Fonts & multilingual (XeLaTeX):** `\usepackage{fontspec}` for custom fonts (`xeCJK`/`ctex` for CJK; Latin Modern handles English/Vietnamese cleanly).
- **Optional packages** (add only when needed): `natbib` (only for `\citet`/`\citep`; else standard `\cite{...}`), `algorithm2e`/`algorithmic`/`listings` (≤ 10 lines/slide), `pgfplots` (`\pgfplotsset{compat=1.18}`), `subcaption`, `siunitx`/`array` (aligned tables).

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
13. **Visual hierarchy in font sizes** — never use `\tiny` for any user-facing content (use `\footnotesize` or `\scriptsize` minimum).
14. **Backup slides** — after Thank You, include 3–5 backup slides under `\appendix` behind a `Backup Slides` divider. Backup slides do NOT count toward talk timing.
15. **Layout balance & grid alignment** — always align multi-column slides to the text margins with `\begin{columns}[T,onlytextwidth]` (text+text or equal-height cards) or `\begin{columns}[c,onlytextwidth]` (figure/table paired with shorter text so neither side hangs with dead space below). Two columns `0.48 + 0.48`, figure/table+text `0.45–0.55` + `0.40–0.50` (sum `0.94–0.98\textwidth`, never `> 1.0`), max 3 columns (each `≤ 0.30`); never nest columns. **Any boxes, cards, flowchart nodes, or inline badges/stickers on the same horizontal row MUST share identical height** (`\eqboxrow{<id>}` for side-by-side cards; fixed `text height`/`text depth` or `\strut` for inline pills/stickers). Keep visual weight balanced left-to-right and top-to-bottom (no column filling ~85% height next to a <30% column; no top-heavy slide with >40% dead whitespace at the bottom; consistent horizontal axes for stacked components). Maintain clear border/tint contrast (no thick left-stripe accent bars).
16. **Table alignment & typography uniformity** — always use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`; never vertical lines `|`), wrap standalone tables in `\begin{center}...\end{center}`, and separate `\toprule` from the frame title bar (`\vspace{4pt}` or framing text). **Column alignment:** left-align (`l`) text/labels, right-align (`r`, or `siunitx` `S`) ALL numeric/metric columns, and center (`c`) ONLY short uniform tokens/symbols — **never mix `c` and `r` across peer numeric columns**, match header alignment to its column, keep consistent decimal precision/units within each column so values line up vertically, and use `>{\raggedright\arraybackslash}p{...}` for wrapped text columns. **Font uniformity:** apply ONE font size (`\small` or `\footnotesize`, never `\tiny`) before `\begin{tabular}` for the whole table — never mix inline font sizes across cells/columns, and avoid `\resizebox{\textwidth}{!}` on tables (adjust `\tabcolsep`, use `\footnotesize`, or prune/split columns instead).

---

## 2. ACTIONS

Parse `$ARGUMENTS` (or the user's request) to select the action. If unspecified, ask.

| Action | Summary | Reference |
|--------|---------|-----------|
| `create [topic]` | Phase 0–5 deck creation (Material → Interview → Outline Gate → Batched Draft → Figures → Quality Loop, target ≥ 90) | [create-workflow.md](./references/create-workflow.md) |
| `compile [file]` | 3-pass XeLaTeX (+ `bibtex` if `\bibliography` used) + log diagnostics (`Overfull \hbox > 10pt`, `Overfull \vbox > 5pt`, undefined refs) | Below |
| `tikz [file]` | `figures4papers`-style TikZ/`pgfplots`/Matplotlib authoring (`\pgfmathsetmacro` precision), review loop, SVG export | [tikz-standards.md](./references/tikz-standards.md) |
| `review [file]` | Read-only proofreading: Grammar, Typos/placeholders, Overflow, Consistency, Academic quality | [review-actions.md](./references/review-actions.md) |
| `audit [file]` | Read-only static visual/layout audit (spacing-first fix priority) | [review-actions.md](./references/review-actions.md) |
| `visual-check [file]` | Render compiled PDF at 200 DPI (`fitz`/`pdftoppm`) and inspect every slide visually | [review-actions.md](./references/review-actions.md) |
| `pedagogy [file]` | Read-only pedagogical review across 13 patterns + deck-level pacing/rhythm | [review-actions.md](./references/review-actions.md) |
| `excellence [file]` | Parallel multi-dimensional review (Visual + Pedagogy + Proofreading + TikZ + optional Domain) | [review-actions.md](./references/review-actions.md) |
| `devils-advocate [file]` | Stress-test slide design with 5–7 targeted pedagogical questions | [review-actions.md](./references/review-actions.md) |
| `validate [file] [min]` | Automated checks via `scripts/validate.py` (aspect ratio, logs, hard rules, tables, layout balance) | [review-actions.md](./references/review-actions.md) |
| `extract-figures [pdf]` | Extract figures via `pdftoppm`/`pdfimages` to `figures/fig-<label>.png` with attributed snippets | [review-actions.md](./references/review-actions.md) |

**Standard compile & validate commands:**
```bash
xelatex -interaction=nonstopmode FILE.tex
# Run `bibtex FILE` only if the deck uses \bibliography{...}
xelatex -interaction=nonstopmode FILE.tex
xelatex -interaction=nonstopmode FILE.tex
python3 scripts/validate.py FILE.tex [DURATION_MIN]
```

---

## 3. VERIFICATION PROTOCOL

**Every task ends with verification.** Non-negotiable. (Full 100-point Quality Scoring rubric lives in [references/create-workflow.md](./references/create-workflow.md#5c-quality-score); target `≥ 90`.)

```
[ ] Compiled without errors (xelatex exit code 0)
[ ] No Overfull \hbox > 10pt and no Overfull \vbox > 5pt
[ ] All citations and cross-references resolve
[ ] scripts/validate.py passes (no hard-rule violations)
[ ] Visual spot-check of modified slides (boxes, tables, layout balance, TikZ)
```

---

## 4. TROUBLESHOOTING

- **`! Undefined control sequence. \llbracket`**: add `\usepackage{stmaryrd}` (or `\newcommand{\llbracket}{[\![}`).
- **`! Undefined control sequence. \citet`**: load `\usepackage{natbib}` or switch to standard `\cite{...}`.
- **`Overfull \vbox` on a slide**: reduce `\vspace` → shorten text/figure height → split slide → `\small` on one element → `\footnotesize` (never `\tiny`).
- **`Font "XXX" not found` or missing CJK glyphs (XeLaTeX)**: check `fc-list | grep "FontName"`; load `fontspec`/`xeCJK` with an installed font or fall back to Latin Modern.
- **Equations overflow slide width**: break with `\begin{align}` → introduce intermediate variables → `\resizebox{\textwidth}{!}{...}` as last resort.
- **PDF images don't render in Quarto/web**: convert via `pdf2svg input.pdf output.svg`.
- **Box-interior overflow with 0 compiler warnings**: Beamer suppresses block overflow warnings. Remove negative `\vspace`, keep box to one equation OR few short bullets, replace `\qquad` with `\quad`, and verify visually in PDF.
