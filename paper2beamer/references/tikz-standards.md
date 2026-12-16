# TikZ & Publication Figure Standards (`figures4papers`-Inspired)

This document contains TikZ diagram rules, `pgfplots` house-style presets, and reusable patterns for the Beamer skill — inspired by the minimalist, high-contrast publication aesthetic of [figures4papers](https://github.com/ChenLiu-1996/figures4papers).

---

## Tool Choice: TikZ vs. `pgfplots` vs. Matplotlib

| Figure type | Preferred tool | Why |
|-------------|----------------|-----|
| Architecture / pipeline / flowchart / tree / proof geometry | **Native TikZ** | Crisp vector, exact font/color match with slide theme |
| Bars, ablations, line trends, scatter + error bars, multi-metric rows | **`pgfplots`** (inside `tikzpicture`) | Data-driven (CSV/inline), exact typography, no manual coordinate math |
| Heatmaps, dense 2D scatters (>500 pts), UMAP/t-SNE, complex multi-panel grids | **Matplotlib** (exported PDF/PNG @ 300–600 DPI) | Fast rendering; match slide look with the `figures4papers` rcParams preset below |

---

## Quality Standards & `figures4papers` House Style

- **Minimalist spines (L-frame):** Always remove top and right axis spines (`axis x line*=bottom, axis y line*=left`). No box frames around plots.
- **Frameless legends or direct labeling:** Never box legends (`legend style={draw=none, fill=none}`). For 2–3 curves, prefer direct end-of-line labels; for multi-panel charts, use a single shared legend (`groupplots` / dedicated legend panel) so legends never cover data.
- **Semantic color hierarchy (colorblind-safe):**
  - **Anchor / Ours:** deep blue (`#0F4D92`) and secondary blue (`#3775BA`) — matches `positive`.
  - **Ablation / completeness:** same primary blue with stepped opacity (`fill opacity=0.25, 0.55, 0.85, 1.0`) or `patterns` hatching (`north east lines`, `dots`) for grayscale/print safety.
  - **Baselines / context:** neutral grays (`#CFCECE`, `#767676`, `#4D4D4D`).
  - **Contrasts / limitations:** warm amber/orange (`#DE8F05`, `negative`) or muted coral (`#B64342`) — **never pair red with green** in binary contrasts.
  - **Single callout:** gold (`#FFD700`) or emphasis green (`#029E73`) for one highlight only.
- **Sharp bar & curve encoding:**
  - Bars: crisp dark edge (`draw=black, line width=0.8pt`), in-place numeric labels (`nodes near coords`) instead of heavy horizontal grids, and **dynamic y-axis limits** (`ymin`/`ymax` tightened around data range instead of wasted 0–100 whitespace).
  - Categorical bars: when the legend or panel title already names each method, hide redundant x-tick labels (`xtick=\empty`).
  - Trends: 2–4 primary curves max per axis, `line width=1.4pt`–`2pt` (`thick`), uncertainty via shaded `fill between` (`opacity=0.18`).
- **Labels & spacing:**
  - Labels NEVER overlap curves, lines, dots, or other labels; stagger labels near the same vertical position.
  - Minimum `0.2` units (or `4pt`) between any label and nearest graphical element.
  - Visual semantics: `solid` = observed / Ours, `dashed` = counterfactual / baseline; filled dot = observed, hollow dot = counterfactual.
  - Line weights: axes=`thick`, data=`thick` (1.2–1.6pt), annotations=`thick` (avoid `very thick` clutter).
  - Standard scale: `[scale=1.1]` for full-width diagrams; dot radius `3–4pt` for data points.

---

## Mathematical Accuracy of Plotted Points

NEVER hardcode y-coordinates for points, markers, or dashed-line endpoints that should lie on a plotted curve. ALL such coordinates must be computed from the SAME function used to draw the curve via `\pgfmathsetmacro`. This applies to:
- Points marked on a single curve (e.g., labeled special values)
- Dashed vertical/horizontal lines that terminate at a curve
- Intersections of two curves
- Any annotation anchored to a curve position

**WRONG — hardcoded y that doesn't match the curve:**
```latex
\draw[thick] plot[domain=0.8:10] (\x, {0.3*\x + 2.7/\x});
\draw[dashed] (2, 0) -- (2, 3.2);  % BAD: 3.2 ≠ 0.3*2+2.7/2=1.95
\node at (2, 3.2) {BiPerm};         % BAD: label floats above curve
```

**CORRECT — always compute from the function:**
```latex
\draw[thick] plot[domain=0.8:10] (\x, {0.3*\x + 2.7/\x});
\pgfmathsetmacro{\yTwo}{0.3*2 + 2.7/2}  % = 1.95, exactly on curve
\draw[dashed] (2, 0) -- (2, \yTwo);
\fill (2, \yTwo) circle (2pt);
\node[above left] at (2, \yTwo) {BiPerm};
```

**Curve intersections — solve algebraically first:**
```latex
% Intersection of y=0.5x and y=2.5/x+0.3:
% 0.5x = 2.5/x + 0.3 => x² - 0.6x - 5 = 0 => x = (0.6+sqrt(20.36))/2
\pgfmathsetmacro{\xint}{(0.6 + sqrt(20.36))/2}
\pgfmathsetmacro{\yint}{0.5*\xint}
\fill (\xint, \yint) circle (3pt);
```

---

## TikZ Diagram Sizing on Mixed-Content Slides

A TikZ diagram sharing a slide with text/equations MUST fit in the remaining vertical space. Beamer 16:9 at 10pt has ~70mm usable height below the title bar.

**Before writing the TikZ code**, estimate:
1. Text + equations above the diagram: count displayed equations (each ~12-15mm) + text lines (~5mm each) + spacing
2. Remaining height = 70mm − text height
3. TikZ bounding box height = `(max y − min y) × yscale × 10 mm` (for default `1cm` TikZ units)
4. If the diagram won't fit: reduce `yscale`, shrink coordinate ranges, or move content to a separate slide

**Safe defaults:** mixed slides: `xscale=0.5-0.7`, `yscale=0.4-0.6`. Full-slide diagrams: `scale=0.9-1.1`.

---

## Edge Labels on Short Arrows

When placing `node[midway, above]` labels on arrows between boxes:
1. Estimate label text width vs. arrow length. If label is wider than ~80% of gap, increase gap or shrink font.
2. Use `above=4pt` (or more) instead of bare `above` for vertical clearance.
3. For flow diagrams with 3+ boxes: total width = N × box_width + (N-1) × gap ≤ 14cm for 16:9.
4. Compile and visually verify no label overlaps any box border.

---

## Common Diagram Patterns

Base libraries: `\usetikzlibrary{arrows.meta,positioning,decorations.pathreplacing}`. Additional libraries are noted per pattern.

### `pgfplots` House Style (Minimalist Spines + Print-Safe Bars)
Requires `\usepackage{pgfplots}`, `\pgfplotsset{compat=1.18}`, `\usetikzlibrary{patterns}` (for hatching), `\usepgfplotslibrary{groupplots,fillbetween}` (for multi-panel / uncertainty).

```latex
% Reusable preamble preset (figures4papers style)
\definecolor{figBlue}{HTML}{0F4D92}
\definecolor{figBlueLt}{HTML}{3775BA}
\definecolor{figGray}{HTML}{CFCECE}
\definecolor{figDark}{HTML}{4D4D4D}
\definecolor{figOrange}{HTML}{DE8F05}

\pgfplotsset{
  pubplot/.style={
    axis x line*=bottom,
    axis y line*=left,
    axis line style={thick, figDark},
    tick style={thick, figDark},
    tick label style={font=\small},
    label style={font=\small\bfseries},
    legend style={draw=none, fill=none, font=\footnotesize},
    ymajorgrids=false, xmajorgrids=false,
    enlarge x limits=0.18,
  }
}
```

### Ablation / Comparison Bar Chart (Sharp Edges + Hatch + Dynamic Y)
```latex
\begin{tikzpicture}
\begin{axis}[
  pubplot, ybar=4pt, bar width=16pt,
  width=0.82\textwidth, height=4.6cm,
  ylabel={Accuracy (\%)},
  ymin=74, ymax=96,                 % dynamic y-range (avoid wasted 0-70)
  symbolic x coords={Base, +Attn, +Reg, Ours},
  xtick=data,
  nodes near coords,
  every node near coord/.append style={font=\footnotesize\bfseries, above=2pt},
]
  % Baseline in neutral gray, progressive ablations in stepped blue alpha/hatch
  \addplot[draw=black, line width=0.8pt, fill=figGray]
    coordinates {(Base,78.4)};
  \addplot[draw=black, line width=0.8pt, fill=figBlueLt, fill opacity=0.45]
    coordinates {(+Attn,84.1)};
  \addplot[draw=black, line width=0.8pt, fill=figBlueLt, postaction={pattern=north east lines}]
    coordinates {(+Reg,88.6)};
  \addplot[draw=black, line width=0.8pt, fill=figBlue]
    coordinates {(Ours,92.3)};
\end{axis}
\end{tikzpicture}
```

### Multi-Metric Row with Shared Legend (`groupplots`)
Ideal for 16:9 wide slides comparing 2–3 metrics left-to-right without repeating legends:
```latex
% Requires \usepgfplotslibrary{groupplots}
\begin{tikzpicture}
\begin{groupplot}[
  group style={group size=3 by 1, horizontal sep=1.2cm},
  pubplot, ybar=2pt, bar width=10pt,
  width=0.32\textwidth, height=4.0cm,
  xtick=\empty,                     % hide x-ticks; legend identifies methods
  legend to name=sharedleg,
  legend columns=-1,
  legend style={/tikz/every even column/.append style={column sep=8pt}},
]
  \nextgroupplot[title={\small Metric A}, ymin=70, ymax=95]
    \addplot[draw=black, fill=figGray] coordinates {(1,76)};
    \addplot[draw=black, fill=figOrange] coordinates {(1,83)};
    \addplot[draw=black, fill=figBlue] coordinates {(1,91)};
    \legend{Baseline, Competing, Ours}
  \nextgroupplot[title={\small Metric B}, ymin=0.6, ymax=1.0]
    \addplot[draw=black, fill=figGray] coordinates {(1,0.71)};
    \addplot[draw=black, fill=figOrange] coordinates {(1,0.82)};
    \addplot[draw=black, fill=figBlue] coordinates {(1,0.93)};
  \nextgroupplot[title={\small Metric C}, ymin=40, ymax=85]
    \addplot[draw=black, fill=figGray] coordinates {(1,52)};
    \addplot[draw=black, fill=figOrange] coordinates {(1,68)};
    \addplot[draw=black, fill=figBlue] coordinates {(1,80)};
\end{groupplot}
\node[below=6pt] at ($(group c2r1.south)$) {\pgfplotslegendfromname{sharedleg}};
\end{tikzpicture}
```
*(Requires `\usetikzlibrary{calc}` for `$(...)$` anchor positioning, or place `\ref{sharedleg}` centered below the `tikzpicture`.)*

### Line Plot from CSV & Scatter with Error Bars (`pgfplots`)
Keep `.tex` clean by reading external CSVs (`\addplot table[col sep=comma]{...}`), and always set explicit `width` and `height`:
```latex
% Line plot from CSV (pubplot L-spines, frameless legend, thick lines)
\begin{tikzpicture}
\begin{axis}[
  pubplot, width=0.80\textwidth, height=4.6cm,
  xlabel={Epoch}, ylabel={Loss}, legend pos=north east,
]
  \addplot[thick, figBlue] table[x=epoch, y=train_loss, col sep=comma] {data/results.csv};
  \addplot[thick, dashed, figOrange] table[x=epoch, y=val_loss, col sep=comma] {data/results.csv};
  \legend{Train, Validation}
\end{axis}
\end{tikzpicture}

% Scatter plot with explicit y error bars
\begin{tikzpicture}
\begin{axis}[
  pubplot, width=0.80\textwidth, height=4.6cm,
  xlabel={$x$}, ylabel={$y$},
]
  \addplot+[only marks, figBlue, error bars/.cd, y dir=both, y explicit]
    coordinates {(1,2)+-(0,0.3) (2,3.5)+-(0,0.5) (3,5.1)+-(0,0.4)};
\end{axis}
\end{tikzpicture}
```

### Trend Line with Shaded Uncertainty Band (`fillbetween`)
```latex
% Requires \usepgfplotslibrary{fillbetween}
\begin{tikzpicture}
\begin{axis}[
  pubplot, width=0.80\textwidth, height=4.5cm,
  xlabel={Epoch}, ylabel={Validation Loss},
  xmin=0, xmax=50, ymin=0.1, ymax=1.0,
]
  \addplot[name path=upper, draw=none] coordinates {(0,0.95) (25,0.42) (50,0.24)};
  \addplot[name path=lower, draw=none] coordinates {(0,0.85) (25,0.32) (50,0.16)};
  \addplot[figBlue, fill opacity=0.18] fill between[of=upper and lower];
  \addplot[thick, figBlue] coordinates {(0,0.90) (25,0.37) (50,0.20)}
    node[right, font=\footnotesize\bfseries] {Ours};
  \addplot[thick, dashed, figDark] coordinates {(0,0.92) (25,0.55) (50,0.41)}
    node[right, font=\footnotesize] {Baseline};
\end{axis}
\end{tikzpicture}
```

### Architecture / Module Block Diagram (`fit` + `backgrounds`)
Requires `\usetikzlibrary{fit,backgrounds}`:
```latex
\begin{tikzpicture}[
  mod/.style={draw=figDark, thick, rounded corners=2pt, minimum width=2.1cm,
              minimum height=0.85cm, font=\small, fill=white, align=center},
  key/.style={mod, draw=figBlue, fill=figBlue!10, font=\small\bfseries},
  arr/.style={-{Stealth[length=5pt]}, thick, figDark}
]
  \node[mod] (in)  {Input $x$};
  \node[key, right=1.1cm of in]  (enc) {Encoder\\$f_\theta$};
  \node[key, right=1.1cm of enc] (agg) {Fusion\\Block};
  \node[mod, right=1.1cm of agg] (out) {Output $\hat{y}$};
  \draw[arr] (in) -- (enc);
  \draw[arr] (enc) -- (agg);
  \draw[arr] (agg) -- (out);
  \begin{pgfonlayer}{background}
    \node[draw=figBlue, dashed, rounded corners=3pt, fill=figBlue!4,
          inner sep=7pt, fit=(enc)(agg),
          label={[font=\footnotesize\bfseries, text=figBlue]above:Proposed Backbone}] {};
  \end{pgfonlayer}
\end{tikzpicture}
```
*(Horizontal pipeline/flowchart width check: `N × box_width + (N - 1) × gap ≤ 14cm` on 16:9 slides.)*

---

## AI / ML / DL Canonical Patterns

**Semantic conventions for deep learning diagrams (consistent across all slides):**
- **Frozen vs. Trainable weights:** Frozen = `draw=figDark, dashed, fill=figGray!35`; Trainable / Ours = `draw=figBlue, thick, fill=figBlue!12`.
- **Tensor shapes:** Annotate shapes sparingly on key transitions in `\scriptsize` (e.g., `$B \times L \times d$`), never on every wire.
- **Residual / Skip & Stop-Gradient:** Use a small circle `\node[draw, circle, inner sep=1pt] {$+$}` for residual addition; mark stop-gradient with a short double-bar or `\scriptsize\texttt{sg}` tag.
- **Matrix size cutoff:** Use `pgfplots` `matrix plot*` for small attention/confusion matrices (≤ 6×6); use Matplotlib (`imshow`, 300 DPI) for dense heatmaps (> 8×8).

### Residual / Transformer Block (Frozen Backbone + Trainable Adapter)
Requires `\usetikzlibrary{fit,backgrounds}`:
```latex
\begin{tikzpicture}[
  frozen/.style={draw=figDark, dashed, thick, rounded corners=2pt, minimum width=2.3cm,
                 minimum height=0.72cm, font=\small, fill=figGray!35, align=center},
  train/.style={draw=figBlue, thick, rounded corners=2pt, minimum width=2.3cm,
                minimum height=0.72cm, font=\small\bfseries, fill=figBlue!12, align=center},
  op/.style={draw=figDark, thick, circle, inner sep=1pt, font=\footnotesize\bfseries, fill=white},
  arr/.style={-{Stealth[length=5pt]}, thick, figDark}
]
  \node[font=\small] (x) {$h_\ell$};
  \node[frozen, right=0.9cm of x] (attn) {Multi-Head Attn};
  \node[train, below=0.45cm of attn] (lora) {LoRA $\Delta W$};
  \node[op, right=0.9cm of attn] (add) {$+$};
  \node[frozen, right=0.9cm of add] (ffn) {FFN + Norm};
  \node[font=\small, right=0.8cm of ffn] (out) {$h_{\ell+1}$};

  \draw[arr] (x) -- node[above=2pt, font=\scriptsize] {$L \times d$} (attn);
  \draw[arr] (x) |- (lora);
  \draw[arr] (attn) -- (add);
  \draw[arr] (lora) -| (add);
  \draw[arr] (add) -- (ffn);
  \draw[arr] (ffn) -- (out);
  % Residual skip connection over Attn
  \draw[arr, figDark!75] ([xshift=0.35cm]x.east) -- ++(0,0.85) -| (add.north);
\end{tikzpicture}
```

### Pareto Frontier (Accuracy vs. Latency / FLOPs / Params)
Standard trade-off plot for model efficiency, quantization, pruning, and inference acceleration:
```latex
\begin{tikzpicture}
\begin{axis}[
  pubplot, width=0.78\textwidth, height=4.6cm,
  xlabel={Latency (ms, $\downarrow$)}, ylabel={Accuracy (\%, $\uparrow$)},
  xmin=5, xmax=55, ymin=72, ymax=94,
]
  % Pareto frontier curve
  \addplot[thick, dashed, figBlue!70] coordinates {(10,82) (18,88.5) (32,91.8)};
  % Baselines (muted circles with direct labels)
  \addplot[only marks, mark=*, mark size=3pt, figDark]
    coordinates {(14,76.5) (26,81.0) (44,85.2) (48,89.0)}
    node[pos=0, below right, font=\scriptsize] {Base-S}
    node[pos=0.33, below right, font=\scriptsize] {Base-M}
    node[pos=0.66, below, font=\scriptsize] {Base-L}
    node[pos=1, left=3pt, font=\scriptsize] {Teacher};
  % Ours (anchor blue star)
  \addplot[only marks, mark=star, mark size=5.5pt, figBlue, thick]
    coordinates {(18,88.5)}
    node[above left=2pt, font=\footnotesize\bfseries, text=figBlue] {Ours};
  % Better-direction callout
  \draw[-{Stealth}, thick, figBlue] (axis cs:15,90.5) -- (axis cs:9,93)
    node[right=4pt, font=\scriptsize\bfseries, text=figBlue] {Better};
\end{axis}
\end{tikzpicture}
```

### Scaling Law Plot (Log-X or Log-Log with Power-Law Fit)
```latex
\begin{tikzpicture}
\begin{axis}[
  pubplot, xmode=log, ymode=log,
  width=0.78\textwidth, height=4.5cm,
  xlabel={Compute (FLOPs)}, ylabel={Test Loss $L$},
  xmin=1e18, xmax=1e22, ymin=1.4, ymax=3.5,
]
  \addplot[thick, figBlue, mark=*, mark size=2.2pt]
    coordinates {(2e18,3.1) (2e19,2.45) (2e20,1.95) (2e21,1.60)}
    node[right=2pt, font=\footnotesize\bfseries] {Ours ($\alpha=0.095$)};
  \addplot[thick, dashed, figDark, mark=square*, mark size=2pt]
    coordinates {(2e18,3.25) (2e19,2.70) (2e20,2.25) (2e21,1.92)}
    node[right=2pt, font=\footnotesize] {Baseline};
\end{axis}
\end{tikzpicture}
```

### Compact Confusion / Attention Matrix (≤ 6×6 Vector `matrix plot*`)
```latex
\begin{tikzpicture}
\begin{axis}[
  width=4.8cm, height=4.8cm,
  enlargelimits=false,
  axis line style={thick, figDark},
  tick label style={font=\footnotesize},
  xlabel={Predicted}, ylabel={True},
  xtick={0,1,2}, xticklabels={A,B,C},
  ytick={0,1,2}, yticklabels={A,B,C},
  y dir=reverse,
  colormap={blues}{rgb255=(245,248,252) rgb255=(55,117,186) rgb255=(15,77,146)},
  point meta min=0, point meta max=1,
  nodes near coords,
  nodes near coords style={font=\footnotesize\bfseries, text=black},
]
  \addplot[matrix plot*, mesh/cols=3, point meta=explicit] coordinates {
    (0,0) [0.92] (1,0) [0.05] (2,0) [0.03]
    (0,1) [0.04] (1,1) [0.89] (2,1) [0.07]
    (0,2) [0.02] (1,2) [0.06] (2,2) [0.92]
  };
\end{axis}
\end{tikzpicture}
```
*(For high-value dark cells, switch `nodes near coords` text color to white or use a lighter upper colormap stop so contrast stays ≥ 4.5:1.)*

### Timeline
```latex
\begin{tikzpicture}
  \draw[-{Stealth}, thick] (0,0) -- (12,0) node[right] {Time};
  \foreach \x/\lab in {1.5/Event A, 5/Event B, 9/Event C} {
    \draw[thick] (\x, 0.15) -- (\x, -0.15);
    \node[above=3pt, font=\small] at (\x, 0.15) {\lab};
  }
\end{tikzpicture}
```

### Tree Diagram
```latex
\begin{tikzpicture}[
  level distance=1.2cm, sibling distance=2.5cm,
  every node/.style={draw, rounded corners, font=\small, minimum width=1.5cm}
]
  \node {Root}
    child { node {A} child { node {A1} } child { node {A2} } }
    child { node {B} child { node {B1} } };
\end{tikzpicture}
```

### Annotated Brace
```latex
\draw[decorate, decoration={brace, amplitude=6pt, raise=2pt}]
  (start) -- (end) node[midway, above=10pt, font=\small] {annotation};
```

### Decision Diamond
Requires `\usetikzlibrary{shapes.geometric}`:
```latex
\node[diamond, draw, aspect=2, inner sep=1pt, font=\small] (D) {condition?};
\draw[arr] (D) -- node[right, font=\scriptsize] {yes} ++(0,-1.2);
\draw[arr] (D) -- node[above, font=\scriptsize] {no} ++(2.5,0);
```

---

## Matplotlib Export Preset (Dense Plots & Heatmaps)

Use Python/Matplotlib (exported as vector PDF or 300–600 DPI PNG) when a figure has >500 points, dense heatmaps (>8×8), or complex multi-panel grids. Enlarge fonts for projector readability (`font.size=16–24`, `axes.linewidth=2–3`):

```python
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "font.size": 16,            # use 24 for large comparison bar panels
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 2.5,      # 3 for big bars, 2 for compact subfigures
    "legend.frameon": False,
    "svg.fonttype": "none",
})
# fig.tight_layout(pad=2)
# fig.savefig("figures/fig-results.pdf", bbox_inches="tight")
# fig.savefig("figures/fig-results.png", dpi=300, bbox_inches="tight")  # 600 for dense bars
```

---

## Iterative TikZ Review Loop

For complex diagrams (≥ 5 nodes or plotted curves):

```
┌─→ Step 1: Mentally render — trace every coordinate
│   Step 2: Check for issues — overlaps, misalignments, inconsistent semantics
│   Step 3: Classify — CRITICAL / MAJOR / MINOR
│   Step 4: Fix all CRITICAL and MAJOR
│   Step 5: Re-compile and visually verify in PDF
└── If CRITICAL or MAJOR remain and round < 3: loop back
    If all clear or round = 3: declare verdict
```

**Verdicts:**
- **APPROVED**: Zero CRITICAL, zero MAJOR
- **NEEDS REVISION**: CRITICAL or MAJOR issues remain
- **REJECTED**: Fundamental structural problems → redesign

---

## TikZ Checklist

```
[ ] Minimalist L-spines (top/right off) and frameless legend (or direct labels)
[ ] Sharp bar edges (draw=black) + print-safe hatch/alpha for ablations
[ ] Dynamic y-limits (no wasted empty vertical range)
[ ] No label-label overlaps
[ ] No label-curve overlaps
[ ] No edge labels overlapping adjacent nodes
[ ] Diagram bounding box fits within remaining slide space
[ ] ALL marked points computed via \pgfmathsetmacro — no hardcoded y-values
[ ] Dashed reference lines terminate exactly at the curve
[ ] Consistent dot style (solid=observed, hollow=counterfactual)
[ ] Consistent line style (solid=observed, dashed=counterfactual)
[ ] Arrow annotations: FROM label TO feature
[ ] Axes extend beyond all data points
[ ] Labels legible at presentation size (never \tiny)
[ ] Minimum spacing between labels and graphical elements
```

---

## SVG Extraction (Standalone Wrapper)

Wrap each `tikzpicture` in a `standalone` document (`extract_tikz.tex`) so every diagram renders on its own tightly cropped page:

```latex
\documentclass[tikz,border=2pt]{standalone}
\usepackage{amsmath,amssymb,pgfplots}
\pgfplotsset{compat=1.18}
\usetikzlibrary{arrows.meta,positioning,decorations.pathreplacing,shapes.geometric,fit,backgrounds,patterns,calc}
\usepgfplotslibrary{groupplots,fillbetween}
% Include your slide semantic \definecolor definitions here
\begin{document}
  % Page 1: \begin{tikzpicture}...\end{tikzpicture}
  % Page 2: \begin{tikzpicture}...\end{tikzpicture}
\end{document}
```

Then compile and export each page to SVG:

```bash
xelatex -interaction=nonstopmode extract_tikz.tex
PAGES=$(pdfinfo extract_tikz.pdf | grep "Pages:" | awk '{print $2}')
for i in $(seq 1 $PAGES); do
  idx=$(printf "%02d" $((i-1)))
  pdf2svg extract_tikz.pdf tikz_exact_$idx.svg $i
done
```
