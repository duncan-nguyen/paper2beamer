# Beamer Skill

An AI coding assistant skill for creating, compiling, reviewing, and polishing academic **Beamer LaTeX** presentations.

Supports **Claude Code**, **OpenAI Codex CLI**, **Google Antigravity**, and **VS Code** AI extensions (Copilot, Cline, Cursor).

Full lifecycle: **create → compile → review → polish → verify.**

Need an editable PowerPoint at the end? Use the optional **Beamer-first, PowerPoint-second** workflow below: establish the argument, technical depth, and visual structure in Beamer, then hand the verified `.tex` and `.pdf` to Codex Presentations for an editable `.pptx` rebuild.

## Features

| Action | Description |
|--------|-------------|
| `create [topic]` | Collaborative, iterative lecture creation with phase gates (material analysis → needs interview → structure plan → draft → quality loop) |
| `compile [file]` | 3-pass XeLaTeX + bibtex with post-compile diagnostics |
| `review [file]` | Read-only proofreading report (grammar, typos, overflow, consistency, academic quality) |
| `audit [file]` | Visual layout audit (overflow, fonts, boxes, spacing) |
| `pedagogy [file]` | Holistic pedagogical review with 13 validation patterns |
| `tikz [file]` | TikZ diagram review and SVG extraction |
| `excellence [file]` | Comprehensive multi-dimensional quality review |
| `devils-advocate [file]` | Challenge slide design with pedagogical questions |
| `visual-check [file]` | PDF-based visual verification of compiled slides |
| `validate [file]` | Structural validation against skill constraints |
| `extract-figures [pdf]` | Extract figures from paper PDFs for direct inclusion in slides |

### Highlights

- **Quality scoring system** — automated rubric (start at 100, deduct per issue) with Excellent/Good/Needs Work/Poor thresholds
- **No overlays** — no `\pause`, `\onslide`, `\only`. Uses multiple slides and color emphasis instead
- **Content density guards** — upper bounds (7 bullets, 2 equations, 5 symbols per slide) and lower bounds (every slide earns its place)
- **Box overflow detection** — Beamer suppresses overflow warnings inside blocks; the skill catches them via visual audit
- **Motivation before formalism** — every concept starts with "Why?" before "What?"
- **TikZ precision** — mathematical accuracy enforced via `\pgfmathsetmacro` (no hardcoded approximations)
- **Semantic color system** — colorblind-safe palette (`\pos{}`, `\con{}`, `\HL{}`) with WCAG AA contrast (≥ 4.5:1)
- **Figure extraction** — pull figures directly from paper PDFs via `poppler-utils` (`pdftoppm`/`pdfimages`) or optional `pdf-mcp`, ready for `\includegraphics`
- **Markdown paper input** — use `.md` as a clean intermediate when PDF parsing loses structure; keep the PDF available for figures
- **Timing allocation** — built-in slide-count heuristics for 5min lightning talks through 90min lectures
- **Columns & layout rules** — enforced `columns[T]` patterns with gap/width constraints
- **Backup slides** — automatic appendix section for anticipated Q&A
- **Algorithm & code support** — `algorithm2e`, `listings`, `pgfplots` integration with per-slide line limits
- **10 modern & graphic-design Beamer templates** — bundled XeLaTeX presets (`modern-minimal`, `moloch-academic`, `clean-serif`, `terminal`, `neobrutal-lab`, `neo-swiss`, `risograph-zine`, `bauhaus-colorblock`, `industrial-technical`, `classic-madrid`) with bespoke `.sty` components and `\eqboxrow` same-row equal-height support
- **XeLaTeX only** — modern font handling, 16:9 aspect ratio, 10pt default
- **Editable PPTX hand-off** — a documented workflow for rebuilding a verified Beamer deck with Codex Presentations without asking this skill to become a PowerPoint generator

## Prerequisites

### TeX Distribution

A full TeX distribution with XeLaTeX is required:

```bash
# macOS
brew install --cask mactex

# Ubuntu/Debian
sudo apt install texlive-full

# Arch
sudo pacman -S texlive
```

### PDF, Validation & Visual-Check Tools (Recommended)

`validate`, `visual-check`, `extract-figures`, and `tikz` SVG extraction use standard command-line tools and Python 3:

```bash
# macOS
brew install poppler pdf2svg

# Ubuntu/Debian
sudo apt install poppler-utils pdf2svg

# Arch
sudo pacman -S poppler pdf2svg

# Optional Python dependency for 200 DPI visual-check rendering (or use pdftoppm)
pip install pymupdf
```

### pdf-mcp (Optional)

If your client cannot read large PDFs natively, you can optionally install [pdf-mcp](https://github.com/Noi1r/pdf-mcp) (fork with file-based image extraction — avoids base64 token bloat):

```bash
pip install git+https://github.com/Noi1r/pdf-mcp.git
claude mcp add pdf-mcp --scope user pdf-mcp
```

If you use a SOCKS proxy, also install `socksio` (required by `httpx` for SOCKS support):

```bash
pip install socksio
```

## Installation

Clone the repo first:

```bash
git clone https://github.com/Noi1r/beamer-skill.git
```

### Claude Code

Copy the skill directory into your Claude Code skills folder:

```bash
mkdir -p ~/.claude/skills
cp -r beamer-skill/beamer ~/.claude/skills/
```

Restart Claude Code. The skill will be automatically detected and triggered when you mention beamer, slides, lecture, tikz, or related keywords.

### OpenAI Codex CLI

Copy `AGENTS.md`, `references/`, `templates/`, and `scripts/` into your project root:

```bash
cp beamer-skill/beamer/AGENTS.md your-project/AGENTS.md
cp -r beamer-skill/beamer/references your-project/references
cp -r beamer-skill/beamer/templates your-project/templates
cp -r beamer-skill/beamer/scripts your-project/scripts
```

Codex CLI automatically reads `AGENTS.md` from the working directory. The main file contains core rules and action summaries; detailed workflows live in `references/` and automated checks in `scripts/validate.py`.

### Google Antigravity

Antigravity discovers skills in `~/.gemini/config/skills/` (global) or `.agents/skills/` (workspace). Copy the skill directory:

```bash
# Global (all workspaces)
mkdir -p ~/.gemini/config/skills
cp -r beamer-skill/beamer ~/.gemini/config/skills/

# Or workspace-specific
mkdir -p your-project/.agents/skills
cp -r beamer-skill/beamer your-project/.agents/skills/
```

`SKILL.md` uses progressive disclosure and loads `references/*.md` and `scripts/validate.py` on demand without modification.

### VS Code — GitHub Copilot

Copy the Copilot instructions file into your project:

```bash
mkdir -p your-project/.github
cp beamer-skill/.github/copilot-instructions.md your-project/.github/
```

Copilot Chat automatically reads `.github/copilot-instructions.md` and applies the rules during conversations.

### VS Code — Cline

Copy the Cline rules file into your project:

```bash
mkdir -p your-project/.clinerules
cp beamer-skill/.clinerules/beamer.md your-project/.clinerules/
```

Cline automatically loads all files in `.clinerules/` as custom instructions.

### VS Code — Cursor

Copy the Cursor rules file into your project:

```bash
mkdir -p your-project/.cursor/rules
cp beamer-skill/.cursor/rules/beamer.mdc your-project/.cursor/rules/
```

Cursor automatically loads `.mdc` files from `.cursor/rules/`. The `globs` field in the frontmatter ensures the rules activate for `.tex`, `.bib`, and `.sty` files.

## Platform Comparison

| Platform | Instruction file | Content level | Auto-trigger |
|----------|-----------------|---------------|-------------|
| Claude Code | `SKILL.md` + `references/` + `scripts/` | Progressive (~14KB entry + ~42KB refs) | Yes (keyword matching) |
| Antigravity | `SKILL.md` + `references/` + `scripts/` | Progressive (~14KB entry + ~42KB refs) | Yes (keyword matching) |
| Codex CLI | `AGENTS.md` + `references/` + `scripts/` | Progressive (~11KB entry + ~42KB refs) | Yes (auto-reads AGENTS.md) |
| VS Code Copilot | `.github/copilot-instructions.md` | Compact (~6KB, synced via `scripts/sync_platforms.py`) | Yes (auto-reads) |
| VS Code Cline | `.clinerules/beamer.md` | Compact (~6KB, synced via `scripts/sync_platforms.py`) | Yes (auto-reads) |
| VS Code Cursor | `.cursor/rules/beamer.mdc` | Compact (~6KB, synced via `scripts/sync_platforms.py`) | Yes (glob-triggered on `.tex`) |

## Usage

Once installed, the skill is triggered automatically when you mention beamer, slides, lecture, tikz, or related keywords.

**Create a lecture from a paper:**
```
Help me create a beamer presentation based on this paper: /path/to/paper.pdf
```

**Create from converted Markdown (recommended when PDF parsing is weak):**
```
Help me create a beamer presentation based on this paper markdown: /path/to/paper.md
```

Markdown often preserves section hierarchy, equations, captions, and references better than direct PDF reading. If PDF parsing loses structure, first convert the paper to Markdown with MinerU or another PDF-to-Markdown tool, then pass the `.md` file to `create`. This is optional; MinerU is not a required dependency. Keep the original PDF available when you need figure extraction or page-level visual reference.

**Extract figures from a paper:**
```
Extract figures from /path/to/paper.pdf for my slides
```

**Compile slides:**
```
Compile my slides: /path/to/slides.tex
```

**Full quality check:**
```
Run excellence review on /path/to/slides.tex
```

**Proofread only:**
```
Proofread /path/to/slides.tex
```

## Recommended Workflow: Beamer First, Editable PowerPoint Second

Beamer and PowerPoint are good at different parts of the job. This workflow deliberately separates **editorial reasoning** from **delivery-format production**:

- The **Beamer skill** reads the source material, adapts the talk to its audience and duration, gates the outline for approval, fixes notation, develops protocol diagrams, and validates the resulting PDF.
- **Codex Presentations** rebuilds that approved deck as an editable PowerPoint, using native text, tables, and simple diagram objects where practical, then performs format-specific rendering and layout QA.

Starting from the paper in Beamer gives the talk a strong thesis and technical spine before PowerPoint layout decisions begin. Starting the PowerPoint stage from an approved deck reduces the risk that a visually clean rebuild silently changes the slide order, drops assumptions, or flattens the main contribution.

> This is a controlled hand-off, not a one-click LaTeX-to-PowerPoint conversion. The Beamer deck remains the authority for content and reasoning; the PPTX is the editable delivery artifact.

```mermaid
flowchart LR
    A["Paper / source material"] --> B["Beamer skill"]
    B --> C["Approved outline"]
    C --> D["deck.tex"]
    D --> E["Compiled + visually checked deck.pdf"]
    I["Figures, data, .bib, styles, source log"] --> F
    D -->|"content, notation, slide order"| F["Codex Presentations"]
    E -->|"visual reference"| F
    F --> G["Editable deck.pptx"]
    G --> H["Render + overflow + semantic QA"]
    H -->|"layout or semantic mismatch"| F
    H -->|"approved content change"| D
    H -->|"pass"| J["Verified deck.pptx"]
```

### Stage 1 — Author and validate in Beamer

1. Give the Beamer skill the paper or source material, presentation duration, audience, and desired emphasis.
2. Approve the structure plan before slide drafting begins.
3. Treat `deck.tex` as the source of truth for claims, notation, formulas, diagrams, citations, and slide order.
4. Complete the Phase 5 quality loop: compile, review, fix, and recompile. Use `visual-check` or `excellence` as read-only evidence, address every critical and major finding, and independently rescore with the Phase 5 numeric rubric until the deck reaches at least 90. (`visual-check` and `excellence` do not themselves produce this numeric score.)
5. Prepare a self-contained hand-off bundle:
   - `deck.tex` — semantic source: exact content, formulas, hierarchy, and ordering
   - `deck.pdf` — visual source: composition, emphasis, spacing, and diagram appearance
   - referenced figures and vector assets — original files, not screenshots from the PDF
   - `.bib`, CSV/data files, custom `.sty`/theme files, and any plotting scripts needed to interpret the deck
   - font information and a compact source/provenance log when these are not already explicit in the deck

Do not begin the PowerPoint rebuild while the narrative, technical claims, or protocol-flow semantics are still unsettled.

### Stage 2 — Rebuild and verify with Codex Presentations

In a Codex environment with the Presentations skill available, ask it to:

1. Use `deck.tex` for content fidelity, `deck.pdf` for visual reference, and the rest of the hand-off bundle for original assets, data, citations, and styling context.
2. Recreate text, tables, diagrams, connectors, and charts as native editable PowerPoint objects where practical.
3. Preserve the approved section order, technical claims, notation, and takeaway hierarchy. Do not add or remove substantive content without explicit approval.
4. Carry slide-level provenance from the `.bib`, figure captions, and source log into `[Sources]` blocks in PowerPoint speaker notes. These blocks are source metadata, not a speaking script.
5. Render the generated PPTX, inspect every slide, and check overflow, font substitution, connector direction, table readability, and diagram semantics.

The goal is not pixel-for-pixel imitation. It is a faithful, editable PowerPoint adaptation with the same argument and technical meaning.

### Keep the two versions from drifting

| Change | Where to make it first |
|--------|-------------------------|
| Thesis, narrative, slide order, technical claim | `deck.tex` |
| Formula, notation, protocol edge, diagram semantics | `deck.tex` |
| Citation or reported result | `deck.tex` |
| Office-specific alignment, non-semantic animation, delivery-time polish | `deck.pptx` |
| Reveals or animation that change reasoning order | `deck.tex` as separate frames |

If a PowerPoint edit changes meaning rather than presentation, back-port it to `deck.tex`, recompile the PDF, and refresh the affected PPTX slides. This preserves one authoritative argument instead of two slowly diverging decks.

### Copy-paste prompts

Use three separate turns so the Beamer structure gate and the final format hand-off remain real approval points.

**Turn 1 — analyze and propose the structure:**

```text
Use the beamer skill to create a [DURATION]-minute academic talk from
/path/to/paper.pdf for [AUDIENCE]. Emphasize [TOPICS]. Analyze the source and
stop after the detailed structure plan. Do not draft slides until I approve it.
```

**Turn 2 — after approving the structure:**

```text
The structure is approved. Continue with the Beamer draft, compile it with
XeLaTeX, and complete the Phase 5 quality loop. Use visual-check or excellence
as read-only review evidence, fix every critical and major finding, and then
rescore separately with the Phase 5 numeric rubric until the deck reaches 90.
Deliver deck.tex, deck.pdf, and a self-contained hand-off bundle containing
the referenced figures, data, bibliography, custom styles, fonts, and source log.
```

**Turn 3 — after approving the Beamer deck:**

```text
Use the Presentations skill to rebuild the approved Beamer deck as an
editable 16:9 PowerPoint. Use deck.tex as the authority for content, notation,
formulas, and slide order; use deck.pdf as the visual reference; use the hand-off
bundle for original assets, data, citations, and style context. Preserve the
technical claims and hierarchy. Recreate text, tables, and simple diagrams as
editable native objects where practical. Add slide-level [Sources] metadata in
speaker notes, render every slide, and fix all overflow, font, connector, semantic,
and readability issues before delivering the verified deck.pptx.
```

The PowerPoint stage is optional and requires a Codex environment with the Presentations skill. This repository itself creates and validates Beamer artifacts; it does not bundle a PPTX converter.

## Customization

### Default Presenter

The skill defaults to:
```latex
\author{Presenter: [name]}
\institute{Shanghai Jiao Tong University}
```

To change this, either:
- Tell the AI assistant your name/affiliation when creating slides, or
- Edit the preamble section in the corresponding instruction file (`SKILL.md`, `AGENTS.md`, or the VS Code config)

### Built-in & Custom Templates

The skill bundles 10 self-contained XeLaTeX presets in `beamer/templates/<id>/` (catalog in `beamer/templates/index.json`, visual gallery in [beamer/templates/README.md](beamer/templates/README.md)). Initialize any preset in one command:

```bash
python3 beamer/scripts/init_deck.py neo-swiss path/to/slides.tex
```

| Template ID | Style | Best For |
|-------------|-------|----------|
| `modern-minimal` *(default)* | Flat white canvas, `Inter`/`Lato` font fallback, uniform thin-bordered high-contrast cards, thin progress bar | CS / AI / ML conferences |
| `moloch-academic` | Modern Moloch/Metropolis dark-slate header, balanced pastel cards, `[standout]` pivot slides | Seminars, journal clubs, defenses |
| `clean-serif` | Academic serif matched to math, understated indigo rules, numbered AMS theorems | Pure math & theory lectures |
| `terminal` | Retro monospaced black-and-white (`beamerthemeterminal.sty`), window boxes, `\terminalscreen` | Systems, security, CLI/dev talks |
| `neobrutal-lab` | Vibrant Neo-Brutalist pop (`beamerthemeneobrutallab.sty`), `popcard`, `\sticker`, `\hlmark` | Energetic Math/AI/ML lectures & spotlights |
| `neo-swiss` | Strict Swiss editorial hairline grid (`beamerthemeneoswiss.sty`), Vermilion accent | ICLR / ICML / ACL Orals |
| `risograph-zine` | Risograph print-studio (`beamerthemerisograph.sty`), Riso Cream, hard shadows, Cobalt + Orange | NeurIPS / ICML Spotlights, robotics |
| `bauhaus-colorblock` | Architectural full-bleed color-blocking (`beamerthemebauhaus.sty`), primary color coding | CVPR / ICCV / ECCV Highlights |
| `industrial-technical` | Engineering spec-sheet (`beamerthemeindustrial.sty`), 4-corner `+` crosshairs, `specbox` | ICML / MLSys / OSDI / ICSE Orals |
| `classic-madrid` | Traditional Beamer Madrid layout | Classic university talks / minimal TeX |

If you have your own custom Beamer preamble, header file, or theme, simply provide it — the skill will use yours instead of the built-in presets.

## Examples

The `example/` directory contains real-world presentations generated and validated with this skill:

| Example | Topic | Type |
|---------|-------|------|
| `zkagent_slides` | zkAgent — zero-knowledge proof agents | Theoretical CS / cryptography |
| `linear_time_permutation_check_group_meeting` | Linear-Time Permutation Check (BiPerm & MulPerm) | Cryptography seminar |
| `slides` | TWIST1⁺ FAP⁺ fibroblasts in Crohn's disease | Basic research (with CC-BY extracted figures) |
| `slides_EP` | Endoscopic papillectomy outcomes | Clinical retrospective study |

Each example includes the generated `.tex` source and compiled `.pdf` deck. Source paper citations and links are listed in `example/README.md` (original publisher PDFs are not redistributed in git to keep the repository lightweight and respect copyright). The `example/figures/` directory contains CC-BY figures extracted from Zhang et al. (*JCI* 2024) for `slides.tex`.

## Benchmark: With Skill vs. Without Skill

Automated evaluation comparing Claude Code **with** the beamer skill against a **baseline** (no skill). Each test was run by an independent subagent; assertions check objective, verifiable properties of the output.

### Test 1 — `create`: 10-min talk from a cryptography paper

| Assertion | With Skill | Baseline |
|-----------|:----------:|:--------:|
| .tex file generated | Pass | Pass |
| `aspectratio=169`, `10pt` | Pass | Pass |
| No overlay commands | Pass | Pass |
| Slide count in 8–12 range | Pass (11) | Pass (12) |
| References slide (`thebibliography`) | Pass | **Fail** |
| Backup slides after `\appendix` | Pass | **Fail** |
| Semantic colors (`\pos`, `\con`, `\HL`) | Pass | **Fail** |
| **Pass rate** | **7/7 (100%)** | **4/7 (57%)** |

### Test 2 — `review` + `validate`: proofread an existing slide deck

| Assertion | With Skill | Baseline |
|-----------|:----------:|:--------:|
| Review report generated | Pass | Pass |
| 5-category classification | Pass | **Fail** |
| Standard issue format (Location / Current / Proposed / Severity) | Pass | **Fail** |
| Separate validation report | Pass | **Fail** |
| Structured validation table (slide count, aspect ratio, hard rules) | Pass | **Fail** |
| Original `.tex` unmodified (read-only) | Pass | Pass |
| **Pass rate** | **6/6 (100%)** | **2/6 (33%)** |

### Summary

| Metric | With Skill | Baseline | Delta |
|--------|:----------:|:--------:|:-----:|
| Overall pass rate | 13/13 (100%) | 6/13 (46%) | **+54 pp** |
| Mean tokens | ~65k | ~50k | +30% |
| Mean wall time | ~230s | ~130s | +73% |

> The skill guarantees structural compliance (references, backups, semantic colors, formatted reports) that the baseline consistently misses. Note that several assertions check skill-specific conventions (e.g., semantic macros and structured report templates), so the +54 pp delta reflects both structural completeness and convention adherence. Token/time overhead is moderate (~30%/~73%) relative to the quality gain.

## File Structure

```
beamer-skill/
├── beamer/
│   ├── SKILL.md                    # Progressive-disclosure skill (Claude Code / Antigravity)
│   ├── AGENTS.md                   # Codex CLI main file
│   ├── references/                 # Action-specific detailed rules
│   │   ├── create-workflow.md      #   Phase 0–5 creation workflow
│   │   ├── tikz-standards.md       #   TikZ quality standards & patterns
│   │   └── review-actions.md       #   review/audit/pedagogy/excellence/validate/extract-figures
│   ├── templates/                  # Self-contained XeLaTeX slide templates
│   │   ├── index.json              #   Machine-readable catalog for AI agents
│   │   ├── README.md               #   Preset guide, visual previews & customization tips
│   │   ├── modern-minimal/         #   Default flat conference template (template.tex + previews)
│   │   ├── moloch-academic/        #   Modern Moloch/Metropolis seminar template
│   │   ├── clean-serif/            #   Serif math & theory lecture template
│   │   ├── terminal/               #   Retro B&W terminal template (+ beamerthemeterminal.sty)
│   │   ├── neobrutal-lab/          #   Vibrant Neo-Brutalist pop template (+ beamerthemeneobrutallab.sty)
│   │   ├── neo-swiss/              #   Neo-Swiss Editorial (+ beamerthemeneoswiss.sty)
│   │   ├── risograph-zine/         #   Risograph Zine (+ beamerthemerisograph.sty)
│   │   ├── bauhaus-colorblock/     #   Bauhaus Color-Block (+ beamerthemebauhaus.sty)
│   │   ├── industrial-technical/   #   Industrial Technical (+ beamerthemeindustrial.sty)
│   │   └── classic-madrid/         #   Classic Madrid preset
│   └── scripts/
│       ├── init_deck.py            # Scaffold a new deck from templates/<id>/
│       └── validate.py             # Automated .tex / .log / pdfinfo validator
├── scripts/
│   └── sync_platforms.py           # Syncs Copilot, Cline, and Cursor rule files
├── .github/
│   └── copilot-instructions.md     # VS Code Copilot (auto-synced)
├── .clinerules/
│   └── beamer.md                   # VS Code Cline (auto-synced)
├── .cursor/
│   └── rules/
│       └── beamer.mdc              # VS Code Cursor (auto-synced)
├── example/                        # Real-world examples
│   ├── README.md                   #   Source paper references & figure attribution
│   ├── zkagent_slides.*            #   zkAgent slides (.tex + .pdf)
│   ├── linear_time_permutation_check_group_meeting.*  # Permutation check seminar
│   ├── slides.*                    #   Crohn's disease fibrosis
│   ├── slides_EP.*                 #   Endoscopic papillectomy
│   └── figures/                    #   CC-BY figures used by slides.tex
├── README.md
└── LICENSE
```

## License

MIT
