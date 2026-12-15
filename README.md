# paper2beamer

Turn research papers (PDF or Markdown) into publication-grade **Beamer LaTeX** slide decks and **`figures4papers`-style TikZ / `pgfplots` figures** with AI coding agents.

Supports **Claude Code**, **Google Antigravity**, **OpenAI Codex CLI**, and **VS Code** (Copilot, Cline, Cursor).  
Lifecycle: **create → compile → review → polish → verify.**

## Highlights

- **Phase-gated paper-to-deck workflow** — material analysis → needs interview → approved outline → batched draft → figures → quality loop (target ≥ 90/100).
- **9 modern XeLaTeX templates** — conference-ready themes (`neo-swiss` default) for NeurIPS, ICML, ICLR, CVPR, ACL, MLSys, seminars, and defenses, with `\eqboxrow` equal-height alignment.
- **`figures4papers`-style TikZ & plots** — minimalist L-spines, frameless legends, sharp black-edged bars with alpha/hatch ablations, dynamic y-limits, `groupplots`, `fillbetween`, and a matching Matplotlib rcParams preset.
- **AI/ML/DL diagram patterns** — Frozen/Trainable Transformer & LoRA blocks, Pareto Frontiers, Scaling Laws (log-log), and compact Attention/Confusion matrices.
- **Automated & visual QA** — `\pgfmathsetmacro` curve precision, 200 DPI PDF checks for Beamer's silent box-interior overflow, and `validate.py` (16:9 ratio, logs, hard rules, TikZ libraries).

## Actions

| Action | What it does |
|--------|--------------|
| `create [topic]` | Iterative deck creation from `.pdf` or `.md` with outline gate and quality loop |
| `compile [file]` | 3-pass XeLaTeX (+ `bibtex` if needed) with `Overfull \hbox`/`\vbox` diagnostics |
| `tikz [file]` | `figures4papers`-style TikZ/`pgfplots` authoring, AI/ML/DL patterns, review, SVG export |
| `review` / `audit` / `pedagogy` | Read-only proofreading, visual layout audit, or 13-pattern pedagogical review |
| `excellence [file]` | Parallel multi-dimensional review (Visual + Pedagogy + Proofreading + TikZ + Domain) |
| `devils-advocate [file]` | Stress-test slide design with 5–7 targeted pedagogical questions |
| `visual-check [file]` | Render PDF at 200 DPI and inspect every slide for edge/box overflow and TikZ overlaps |
| `validate [file] [min]` | Automated checks via `paper2beamer/scripts/validate.py` |
| `extract-figures [pdf]` | Extract figures from paper PDFs via `pdftoppm`/`pdfimages` with attribution snippets |

## Templates

Visual previews live in [`paper2beamer/templates/README.md`](paper2beamer/templates/README.md). Scaffold any preset in one command:

```bash
python3 paper2beamer/scripts/init_deck.py neo-swiss path/to/slides.tex
```

| Template ID | Best For |
|-------------|----------|
| `neo-swiss` *(default)* | ICLR / ICML / ACL Orals, LLM & long-context papers |
| `modern-minimal` | CS / AI / ML conferences (NeurIPS, ICML, CVPR) |
| `risograph-zine` | NeurIPS / ICML Spotlights, generative & robotics talks |
| `bauhaus-colorblock` | CVPR / ICCV / ECCV Highlights, 3D vision & multimodal |
| `industrial-technical` | ICML / MLSys / OSDI Orals, quantization & hardware |
| `neobrutal-lab` | Math / AI / ML lectures & energetic spotlights |
| `moloch-academic` | Seminars, journal clubs, thesis defenses |
| `clean-serif` | Pure math, cryptography, theory lectures |
| `terminal` | Systems, security, compilers, CLI/dev talks |

## Installation

**Prerequisites:** XeLaTeX (`texlive-full` / MacTeX) + `poppler-utils` & `pdf2svg` (optional: `pip install pymupdf`).

```bash
git clone https://github.com/duncan-nguyen/paper2beamer.git

# Claude Code
mkdir -p ~/.claude/skills && cp -r paper2beamer/paper2beamer ~/.claude/skills/

# Google Antigravity (global)
mkdir -p ~/.gemini/config/skills && cp -r paper2beamer/paper2beamer ~/.gemini/config/skills/

# OpenAI Codex CLI (into your project)
cp paper2beamer/paper2beamer/AGENTS.md your-project/
cp -r paper2beamer/paper2beamer/{references,templates,scripts} your-project/

# VS Code (Copilot / Cline / Cursor — pick yours)
mkdir -p your-project/.github && cp paper2beamer/.github/copilot-instructions.md your-project/.github/
mkdir -p your-project/.clinerules && cp paper2beamer/.clinerules/paper2beamer.md your-project/.clinerules/
mkdir -p your-project/.cursor/rules && cp paper2beamer/.cursor/rules/paper2beamer.mdc your-project/.cursor/rules/
```

## Quick Usage

```text
Use paper2beamer to create a 15-minute ICLR oral deck from /path/to/paper.pdf using neo-swiss.
Draw a Pareto frontier and a LoRA residual block in /path/to/slides.tex using tikz.
Run excellence review and visual-check on /path/to/slides.tex.
```

```bash
python3 paper2beamer/scripts/validate.py /path/to/slides.tex 15 --compile
```

## License

Figure styling inspired by [figures4papers](https://github.com/ChenLiu-1996/figures4papers). Released under the [MIT License](LICENSE).
