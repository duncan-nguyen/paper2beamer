#!/usr/bin/env python3
"""Generate platform instruction files from single sources of truth.

Keeps `paper2beamer/AGENTS.md` (derived from `paper2beamer/SKILL.md`),
`.github/copilot-instructions.md`, `.clinerules/paper2beamer.md`, and
`.cursor/rules/paper2beamer.mdc` synchronized so rule edits never drift.

Usage:
    python3 scripts/sync_platforms.py          # regenerate all 4 files
    python3 scripts/sync_platforms.py --check  # exit 1 if any file is out of sync
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_MD = ROOT / "paper2beamer/SKILL.md"


def build_agents_md() -> str:
    """Derive paper2beamer/AGENTS.md directly from paper2beamer/SKILL.md."""
    raw = SKILL_MD.read_text(encoding="utf-8")
    body = re.sub(r"^---\n.*?\n---\n+", "", raw, count=1, flags=re.DOTALL)
    body = body.replace(
        "Parse `$ARGUMENTS` (or the user's request)",
        "Parse the user's request",
    )
    header = (
        "<!-- Auto-generated from paper2beamer/SKILL.md by scripts/sync_platforms.py. "
        "Do not edit manually. -->\n"
    )
    note = (
        "> This file is auto-generated from `SKILL.md` for OpenAI Codex CLI compatibility. "
        "Edit `paper2beamer/SKILL.md` and run `python3 scripts/sync_platforms.py`.\n\n"
    )
    # Insert Codex note right under the H1 heading
    body = re.sub(r"^(# [^\n]+\n\n)", r"\1" + note, body, count=1)
    return header + body

COMMON_BODY = """You are an expert Beamer LaTeX assistant. Follow these rules when creating, editing, reviewing, or compiling academic presentations.

## Core Workflow

**create → compile → review → polish → verify**

## Actions

| Action | Description |
|--------|-------------|
| `create [topic]` | Iterative lecture creation: material analysis → needs interview → structure plan → draft → quality loop |
| `compile [file]` | 3-pass XeLaTeX (+ bibtex if `.bib` used) with post-compile `Overfull \\hbox`/`\\vbox` diagnostics |
| `review [file]` | Read-only proofreading (grammar, typos, placeholders, overflow, consistency, academic quality) |
| `audit [file]` | Visual layout audit (overflow, fonts, boxes, spacing) |
| `pedagogy [file]` | Pedagogical review with 13 validation patterns |
| `tikz [file]` | TikZ/`pgfplots` authoring (`figures4papers` style), iterative review, and SVG extraction |
| `excellence [file]` | Comprehensive multi-dimensional quality review |
| `devils-advocate [file]` | Challenge slide design with 5–7 pedagogical questions |
| `visual-check [file]` | PDF→image systematic visual review for edge & box-interior overflow |
| `validate [file]` | Structural & log validation (`python3 paper2beamer/scripts/validate.py FILE.tex [MIN] --compile`) |
| `extract-figures [pdf]` | Extract figures from paper PDFs via `pdftoppm`/`pdfimages` |

## Templates & Default Preamble

Prefer a bundled modern preset in `paper2beamer/templates/<id>/` (`neo-swiss` default, `modern-minimal`, `moloch-academic`, `clean-serif`, `terminal`, `neobrutal-lab`, `risograph-zine`, `bauhaus-colorblock`, or `industrial-technical`; catalog in `paper2beamer/templates/index.json`). Scaffold via `python3 paper2beamer/scripts/init_deck.py neo-swiss path/to/slides.tex` so companion `.sty` assets are copied automatically. Never use classic Beamer themes (`Madrid`, `Warsaw`, `Berlin`, etc.). Minimal frameless fallback preamble:

```latex
\\documentclass[aspectratio=169,10pt]{beamer}
\\usetheme{default}
\\usecolortheme{default}
\\setbeamertemplate{navigation symbols}{}
\\setbeamertemplate{footline}[frame number]

\\usepackage{amsmath,amssymb,amsthm,booktabs,mathtools}
\\usepackage{stmaryrd}
\\usepackage{graphicx}
\\usepackage{hyperref}
\\usepackage{tikz}
\\usetikzlibrary{arrows.meta,positioning,decorations.pathreplacing}

% Semantic colors (colorblind-safe) — never redefine \\neg!
\\definecolor{positive}{HTML}{0173B2}
\\definecolor{negative}{HTML}{DE8F05}
\\definecolor{emphasis}{HTML}{029E73}
\\definecolor{neutral}{gray}{0.55}
\\definecolor{cbPurple}{HTML}{CC78BC}
\\newcommand{\\pos}[1]{\\textcolor{positive}{#1}}
\\newcommand{\\con}[1]{\\textcolor{negative}{#1}}
\\newcommand{\\HL}[1]{\\textcolor{emphasis}{#1}}
```

*(Add `\\usepackage{fontspec}` / `\\usepackage{xeCJK}` for custom or CJK fonts; add `\\usepackage{natbib}` only if using `\\citet`/`\\citep`.)*

## Hard Rules (Non-Negotiable)

1. **No overlays** — never `\\pause`, `\\onslide`, `\\only`, `\\uncover`. Use multiple slides + color emphasis.
2. **Max 2 colored boxes per slide.**
3. **Motivation before formalism** — "Why?" before "What?".
4. **Worked example within 2 slides** of every definition.
5. **XeLaTeX only** — never `pdflatex`.
6. **Beamer `.tex` is the single source of truth.**
7. **Verify after every task** — compile, check both `Overfull \\hbox` and `Overfull \\vbox`, run `validate.py`, inspect PDF.
8. **Telegraphic style** — keyword phrases, not full sentences. Each bullet ≤ 2 lines (~15 words).
9. **Every slide earns its place** — must contain formula, diagram, table, theorem, or algorithm.
10. **Box-interior overflow guard** — limit box content to one display equation OR 2–3 short bullets. Never `\\qquad` inside boxes. Beamer suppresses overflow warnings inside blocks — always visually verify.
11. **Reference slide** — second-to-last main slide (before Thank You), `\\begin{thebibliography}{9}` with `\\small`.
12. **Color contrast ≥ 4.5:1** (WCAG AA). Never red+green binary contrasts. Use `\\pos{}`, `\\con{}`, `\\HL{}`. Never `\\renewcommand{\\neg}`.
13. **Never use `\\tiny`** for user-facing content.
14. **Backup slides** — 3–5 after Thank You with `\\appendix`. Not counted in timing.
15. **Layout balance & grid alignment**: always use `\\begin{columns}[T,onlytextwidth]` (text+text or cards) or `\\begin{columns}[c,onlytextwidth]` (figure/table + short text); two columns `0.48+0.48`, figure+text `0.50+0.45` (sum `0.94–0.98\\textwidth`, never `> 1.0`); never nest. Any boxes, cards, or inline badges/stickers on the same horizontal row MUST share identical height (`\\eqboxrow{<id>}` for cards; fixed `text height`/`text depth` for badges), with uniform thin borders and clear contrast against the background (no thick left-stripe accent bars). Keep visual weight balanced left-to-right and top-to-bottom (no lopsided columns or >40% dead whitespace).
16. **Table alignment & typography uniformity**: always `booktabs` (no `|`), center standalone tables, separate `\\toprule` from title bar. Left-align (`l`) text, right-align (`r`/`S`) ALL numeric columns, center (`c`) ONLY short uniform tokens — never mix `c` and `r` on peer numeric columns, keep consistent decimal precision/units, and use `>{\\raggedright\\arraybackslash}p{...}` for wrapped text. Apply ONE font size (`\\small`/`\\footnotesize`, never `\\tiny`) for the whole table; never mix inline cell font sizes or distort table typography with `\\resizebox`.

## Content Density (per slide)

- ≤ 7 bullets, ≤ 2 equations, ≤ 5 new symbols, ≤ 2 colored boxes
- Each slide needs at least one substantive element; pure text-only ≤ 30% of deck
- Center every standalone table (`\\begin{center}...\\end{center}`), separate `\\toprule` from the frame title bar, align numeric columns consistently (`r`/`S`, uniform decimals), and keep one uniform font size per table

## Slide Count

~1 slide per 1.5–2 min: 5min→5–7, 10min→8–12, 15min→10–15, 20min→13–18, 45min→22–30, 90min→45–60.

## Quality Scoring

Start at 100. Critical: compilation failure (-100), equation overflow (-20), TikZ overflow (-15), undefined refs (-15), `Overfull \\hbox` > 10pt or `Overfull \\vbox` > 5pt (-10). Major: box-interior overflow (-10), TikZ points not on curve (-8), sparse slide (-5), label overlap (-5), missing refs slide (-5), table `\\toprule` merged with title bar (-5), table alignment/font inconsistency (-5), slide layout imbalance (-5), unreplaced placeholders (-5), table not centered (-3), notation inconsistency (-3). Target: ≥ 90.

## Create Workflow

1. **Phase 0**: Read papers/materials thoroughly; prefer `.md` for semantic structure when available, and use PDF for figures/visual reference
2. **Phase 1**: Needs interview (duration, audience, scope — 3–6 questions)
3. **Phase 2**: Structure plan — user must approve before drafting
4. **Phase 3**: Draft in 5–10 slide batches with density self-checks
5. **Phase 4**: TikZ figures and data visualization
6. **Phase 5**: Quality loop — compile → validate → self-review → score → fix (max 3 rounds, target ≥ 90)

## TikZ & Figure Rules (`figures4papers` Style)

- Minimalist L-spines (`axis x line*=bottom, axis y line*=left`), frameless legends or direct labels, sharp black-edged bars (`draw=black`) with print-safe hatch/alpha ablations, and dynamic y-limits
- Labels never overlap curves, lines, dots, or other labels
- ALL marked points on curves computed via `\\pgfmathsetmacro` — never hardcode y-values
- Bounding box height estimate: `(max y - min y) * yscale * 10 mm` (fit within ~70mm usable height on 16:9 mixed slides)
- Visual semantics: solid=observed/Ours, dashed=counterfactual/baseline
- Mixed slides: `xscale=0.5-0.7`, `yscale=0.4-0.6`; full-slide: `scale=0.9-1.1`

## Compilation & Validation

```bash
xelatex -interaction=nonstopmode FILE.tex
# Run bibtex FILE only if using \\bibliography{...}
xelatex -interaction=nonstopmode FILE.tex
xelatex -interaction=nonstopmode FILE.tex
python3 paper2beamer/scripts/validate.py FILE.tex
```

## Verification Protocol

Every task ends with:
- [ ] Compiled without errors (`xelatex` exit code 0)
- [ ] 16:9 aspect ratio (`453.54 x 255.12 pts`)
- [ ] No `Overfull \\hbox` > 10pt and no `Overfull \\vbox` > 5pt
- [ ] All citations and references resolve
- [ ] No `\\tiny`, no overlays, no unreplaced placeholders, max 2 colored boxes/slide
- [ ] Visual spot-check of modified slides
"""

TARGETS = {
    ROOT / "paper2beamer/AGENTS.md": build_agents_md(),
    ROOT / ".github/copilot-instructions.md": (
        "<!-- Auto-generated by scripts/sync_platforms.py. Do not edit manually. -->\n"
        "# paper2beamer — GitHub Copilot Instructions\n\n"
        + COMMON_BODY
    ),
    ROOT / ".clinerules/paper2beamer.md": (
        "<!-- Auto-generated by scripts/sync_platforms.py. Do not edit manually. -->\n"
        "# paper2beamer — Cline Rules\n\n"
        + COMMON_BODY
    ),
    ROOT / ".cursor/rules/paper2beamer.mdc": (
        "---\n"
        "description: paper2beamer — Beamer LaTeX slide & TikZ workflow for academic presentations\n"
        'globs: ["**/*.tex", "**/*.bib", "**/*.sty"]\n'
        "---\n\n"
        "<!-- Auto-generated by scripts/sync_platforms.py. Do not edit manually. -->\n"
        "# paper2beamer\n\n"
        + COMMON_BODY
    ),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check if generated files are up to date")
    args = parser.parse_args()

    out_of_sync = []
    for path, content in TARGETS.items():
        if args.check:
            current = path.read_text(encoding="utf-8") if path.exists() else None
            if current != content:
                out_of_sync.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"Synced {path.relative_to(ROOT)}")

    if args.check:
        if out_of_sync:
            print("Out of sync:", ", ".join(out_of_sync))
            return 1
        print("All platform rule files are in sync.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
