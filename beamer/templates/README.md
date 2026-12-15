# Beamer Templates

Self-contained, XeLaTeX-native Beamer presets bundled with the Beamer Skill. Every template lives in its own folder (`<name>/`) with a uniform layout so agents and users can scaffold decks cleanly:

```text
templates/
├── index.json               # Machine-readable catalog for AI agents
├── README.md                # Visual gallery & customization guide
└── <template-id>/
    ├── template.tex         # Ready-to-compile starter deck
    ├── *.sty                # Optional companion theme package (e.g., terminal)
    ├── preview.pdf          # Compiled PDF preview
    └── previews/            # Rendered PNG snapshots (slide1.png, ...)
```

## Quick Start (Recommended for Agents & Users)

```bash
# List available templates
python3 beamer/scripts/init_deck.py --list

# Initialize a new deck (copies template.tex + any required .sty assets automatically)
python3 beamer/scripts/init_deck.py modern-minimal path/to/my_talk.tex
python3 beamer/scripts/init_deck.py terminal path/to/systems_talk.tex
```

## Preset Comparison

| Template ID | Folder | Visual Style | Best For | Dependencies |
|-------------|--------|--------------|----------|--------------|
| **`modern-minimal`** *(Default)* | [`modern-minimal/`](./modern-minimal/) | Flat white canvas, `Inter`/`Lato` sans, hairline dividers, uniform thin-bordered high-contrast cards, thin bottom progress bar | CS / AI / ML conferences (NeurIPS, ICML, CVPR, S&P) | `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`moloch-academic`** | [`moloch-academic/`](./moloch-academic/) | Modern Metropolis/Moloch dark-slate header, balanced tinted-header cards (`\eqboxrow` equal-height support), `[standout]` pivot slides | Seminars, journal clubs, thesis defenses | `moloch` (auto-falls back to `metropolis`), `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`clean-serif`** | [`clean-serif/`](./clean-serif/) | Academic serif typography matched to math, understated indigo rules, numbered AMS theorems | Pure math, cryptography, theory lectures | `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`terminal`** | [`terminal/`](./terminal/) | Retro monospaced black-and-white window chrome (`IBM Plex Mono`/LM Mono), hard-shadow `tbox`/`pbox`/`ibox`, inverse `\terminalscreen` | Systems, security, compilers, developer/CLI talks | Bundled `beamerthemeterminal.sty`, `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`neobrutal-lab`** | [`neobrutal-lab/`](./neobrutal-lab/) | Vibrant Neo-Brutalist pop cards with crisp black borders, hard offset shadows, `popcard`, `\sticker`, `\hlmark` | Math/AI/ML lectures, ICLR/ICML/ACL/ICSE spotlights | Bundled `beamerthemeneobrutallab.sty`, `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`neo-swiss`** | [`neo-swiss/`](./neo-swiss/) | Strict International Typographic Style grid (0px radius, 1px hairlines, Vermilion Red accent for active paths & Ours) | ICLR / ICML / ACL Orals | Bundled `beamerthemeneoswiss.sty`, `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`risograph-zine`** | [`risograph-zine/`](./risograph-zine/) | Independent print-studio Risograph look (Riso Cream, 1.3pt ink borders, 3pt hard shadows, Cobalt + Orange overprint) | NeurIPS / ICML Spotlights, robotics & generative models | Bundled `beamerthemerisograph.sty`, `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`bauhaus-colorblock`** | [`bauhaus-colorblock/`](./bauhaus-colorblock/) | Architectural full-bleed color-blocking (Ultramarine Blue, Signal Yellow, Bauhaus Vermilion on Warm Bone) | CVPR / ICCV / ECCV Highlights, 3D vision & multimodal | Bundled `beamerthemebauhaus.sty`, `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`industrial-technical`** | [`industrial-technical/`](./industrial-technical/) | Engineering spec-sheet with 4-corner `+` crosshairs, Blueprint Light canvas, Signal Blue & Amber callouts | ICML / MLSys / OSDI / ICSE Orals, systems & quantization | Bundled `beamerthemeindustrial.sty`, `fontspec`, `tcolorbox`, `appendixnumberbeamer` |
| **`classic-madrid`** | [`classic-madrid/`](./classic-madrid/) | Traditional Beamer Madrid blue header & structured blocks | Traditional university talks, minimal TeX installs | Core Beamer + `appendixnumberbeamer` |

## Visual Previews

### 1. `modern-minimal` *(Default)*
- Starter: [`modern-minimal/template.tex`](./modern-minimal/template.tex) · PDF: [`modern-minimal/preview.pdf`](./modern-minimal/preview.pdf)

| Title Slide | Two-Column + Cards | Architecture + Table |
|---|---|---|
| ![modern-minimal title](./modern-minimal/previews/slide1.png) | ![modern-minimal content](./modern-minimal/previews/slide2.png) | ![modern-minimal diagram](./modern-minimal/previews/slide3.png) |

### 2. `moloch-academic`
- Starter: [`moloch-academic/template.tex`](./moloch-academic/template.tex) · PDF: [`moloch-academic/preview.pdf`](./moloch-academic/preview.pdf)

| Title Slide | Equal-Height Cards | `[standout]` Pivot | TikZ Trade-Off Curve |
|---|---|---|---|
| ![moloch-academic title](./moloch-academic/previews/slide1.png) | ![moloch-academic content](./moloch-academic/previews/slide2.png) | ![moloch-academic standout](./moloch-academic/previews/slide3.png) | ![moloch-academic tikz](./moloch-academic/previews/slide4.png) |

### 3. `clean-serif`
- Starter: [`clean-serif/template.tex`](./clean-serif/template.tex) · PDF: [`clean-serif/preview.pdf`](./clean-serif/preview.pdf)

| Title Slide | Definition Card | Worked Example + Table |
|---|---|---|
| ![clean-serif title](./clean-serif/previews/slide1.png) | ![clean-serif definition](./clean-serif/previews/slide2.png) | ![clean-serif example](./clean-serif/previews/slide3.png) |

### 4. `terminal`
- Starter: [`terminal/template.tex`](./terminal/template.tex) · Theme: [`terminal/beamerthemeterminal.sty`](./terminal/beamerthemeterminal.sty) · PDF: [`terminal/preview.pdf`](./terminal/preview.pdf)

| Title Window | Boxes & Panels (`\eqboxrow`) | Plot & Diagram | Full-Screen `\terminalscreen` |
|---|---|---|---|
| ![terminal title](./terminal/previews/slide1.png) | ![terminal boxes](./terminal/previews/slide2.png) | ![terminal plot](./terminal/previews/slide3.png) | ![terminal screen](./terminal/previews/slide4.png) |

### 5. `neobrutal-lab`
- Starter: [`neobrutal-lab/template.tex`](./neobrutal-lab/template.tex) · Theme: [`neobrutal-lab/beamerthemeneobrutallab.sty`](./neobrutal-lab/beamerthemeneobrutallab.sty) · PDF: [`neobrutal-lab/preview.pdf`](./neobrutal-lab/preview.pdf)

| Title Slide | Equal-Height `popcard`s | Pipeline + Table | Thank You (Uniform Stickers) |
|---|---|---|---|
| ![neobrutal-lab title](./neobrutal-lab/previews/slide1.png) | ![neobrutal-lab cards](./neobrutal-lab/previews/slide2.png) | ![neobrutal-lab table](./neobrutal-lab/previews/slide3.png) | ![neobrutal-lab thankyou](./neobrutal-lab/previews/slide4.png) |

### 6. `neo-swiss`
- Starter: [`neo-swiss/template.tex`](./neo-swiss/template.tex) · Theme: [`neo-swiss/beamerthemeneoswiss.sty`](./neo-swiss/beamerthemeneoswiss.sty) · PDF: [`neo-swiss/preview.pdf`](./neo-swiss/preview.pdf)

| Title Grid | Method & Pipeline | Benchmarks & Scaling | Ablation & Takeaways |
|---|---|---|---|
| ![neo-swiss title](./neo-swiss/previews/slide1.png) | ![neo-swiss method](./neo-swiss/previews/slide2.png) | ![neo-swiss exp](./neo-swiss/previews/slide3.png) | ![neo-swiss ablation](./neo-swiss/previews/slide4.png) |

### 7. `risograph-zine`
- Starter: [`risograph-zine/template.tex`](./risograph-zine/template.tex) · Theme: [`risograph-zine/beamerthemerisograph.sty`](./risograph-zine/beamerthemerisograph.sty) · PDF: [`risograph-zine/preview.pdf`](./risograph-zine/preview.pdf)

| Overprint Title | Rectified Flow | Benchmarks & NFE | Takeaways |
|---|---|---|---|
| ![risograph-zine title](./risograph-zine/previews/slide1.png) | ![risograph-zine flow](./risograph-zine/previews/slide2.png) | ![risograph-zine exp](./risograph-zine/previews/slide3.png) | ![risograph-zine takeaways](./risograph-zine/previews/slide4.png) |

### 8. `bauhaus-colorblock`
- Starter: [`bauhaus-colorblock/template.tex`](./bauhaus-colorblock/template.tex) · Theme: [`bauhaus-colorblock/beamerthemebauhaus.sty`](./bauhaus-colorblock/beamerthemebauhaus.sty) · PDF: [`bauhaus-colorblock/preview.pdf`](./bauhaus-colorblock/preview.pdf)

| Split Title | Color-Coded Pipeline | Pareto Frontier | Latency & Ablation |
|---|---|---|---|
| ![bauhaus title](./bauhaus-colorblock/previews/slide1.png) | ![bauhaus method](./bauhaus-colorblock/previews/slide2.png) | ![bauhaus pareto](./bauhaus-colorblock/previews/slide3.png) | ![bauhaus latency](./bauhaus-colorblock/previews/slide4.png) |

### 9. `industrial-technical`
- Starter: [`industrial-technical/template.tex`](./industrial-technical/template.tex) · Theme: [`industrial-technical/beamerthemeindustrial.sty`](./industrial-technical/beamerthemeindustrial.sty) · PDF: [`industrial-technical/preview.pdf`](./industrial-technical/preview.pdf)

| Spec-Sheet Title | Leader-Line Equation | Bit-Width Curve | Kurtosis Heatmap |
|---|---|---|---|
| ![industrial title](./industrial-technical/previews/slide1.png) | ![industrial spec](./industrial-technical/previews/slide2.png) | ![industrial exp](./industrial-technical/previews/slide3.png) | ![industrial kurtosis](./industrial-technical/previews/slide4.png) |

### 10. `classic-madrid`
- Starter: [`classic-madrid/template.tex`](./classic-madrid/template.tex) · PDF: [`classic-madrid/preview.pdf`](./classic-madrid/preview.pdf)

| Title Slide | Two-Column Layout | Table Slide |
|---|---|---|
| ![classic-madrid title](./classic-madrid/previews/slide1.png) | ![classic-madrid content](./classic-madrid/previews/slide2.png) | ![classic-madrid table](./classic-madrid/previews/slide3.png) |

## Quick Customization

- **Equal-height side-by-side boxes**: put `\eqboxrow{<unique-id>}` inside `\begin{columns}[T]` (with two `0.48\textwidth` columns) so adjacent boxes automatically render with identical width and height after 2 XeLaTeX passes.
- **Change primary accent color**: edit `\definecolor{positive}{HTML}{0173B2}` (or `slateDark` in `moloch-academic`, `indigo` in `clean-serif`) to match your university or lab branding while preserving WCAG AA contrast (≥ 4.5:1).
- **Add CJK / Chinese support**: add `\usepackage{xeCJK}` and `\setCJKmainfont{Noto Serif CJK SC}` (or `PingFang SC` / `Source Han Sans`) after `\usepackage{fontspec}`.
- **Add an institution logo**: insert `\includegraphics[height=0.8cm]{logo.pdf}` inside `\setbeamertemplate{title page}` (avoid cluttering every content slide with a logo).
- **Validate any template directly**:
  ```bash
  python3 beamer/scripts/validate.py beamer/templates/modern-minimal/template.tex --compile
  ```
