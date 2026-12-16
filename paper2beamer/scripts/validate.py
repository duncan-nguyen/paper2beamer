#!/usr/bin/env python3
"""Automated quantitative validator for Beamer .tex decks.

Checks .tex source hard rules, optional .pdf metadata (via pdfinfo),
and .log compilation diagnostics (or compiles in a temp directory with --compile).

Usage:
    python3 paper2beamer/scripts/validate.py path/to/slides.tex [duration_minutes] [--compile]
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TIMING_RANGES = [
    (5, (5, 7)),
    (10, (8, 12)),
    (15, (10, 15)),
    (20, (13, 18)),
    (45, (22, 30)),
    (90, (45, 60)),
]


def expected_slide_range(duration_min: int) -> tuple[int, int]:
    for d, rng in TIMING_RANGES:
        if duration_min == d:
            return rng
    low = max(3, int(round(duration_min / 2.0)))
    high = max(low + 2, int(round(duration_min / 1.5)))
    return (low, high)


def strip_comments(tex: str) -> str:
    """Remove unescaped % comments while preserving line structure."""
    cleaned_lines = []
    for line in tex.splitlines():
        out = []
        escaped = False
        for ch in line:
            if ch == "%" and not escaped:
                break
            out.append(ch)
            escaped = (ch == "\\") and not escaped
            if ch != "\\":
                escaped = False
        cleaned_lines.append("".join(out))
    return "\n".join(cleaned_lines)


def split_frames(tex_no_comments: str) -> list[tuple[int, str]]:
    """Return list of (1-based frame index, frame body)."""
    frames: list[tuple[int, str]] = []
    pattern = re.compile(r"\\begin\{frame\}(.*?)\\end\{frame\}", re.DOTALL)
    for idx, m in enumerate(pattern.finditer(tex_no_comments), start=1):
        frames.append((idx, m.group(1)))
    return frames


def count_uncentered_standalone_tables(frames: list[tuple[int, str]]) -> list[int]:
    """Flag frames where a standalone tabular/tabularx is not inside center, columns, or a block."""
    flagged: list[int] = []
    tab_re = re.compile(r"\\begin\{tabularx?\}")
    for idx, body in frames:
        if not tab_re.search(body):
            continue
        # Remove tabular blocks inside center, columns, or block/card environments
        scrubbed = re.sub(
            r"\\begin\{(center|columns|block|alertblock|exampleblock|tbox|pbox|ibox|tcolorbox|popcard|specbox|infocard|accentcard)\}.*?\\end\{\1\}",
            "",
            body,
            flags=re.DOTALL,
        )
        # Also allow \begin{table}...\centering...\end{table}
        scrubbed = re.sub(
            r"\\begin\{table\}(?=.*?\\centering).*?\\end\{table\}",
            "",
            scrubbed,
            flags=re.DOTALL,
        )
        if tab_re.search(scrubbed):
            flagged.append(idx)
    return flagged


def _extract_braced(text: str, pos: int) -> tuple[str | None, int]:
    """Extract balanced {...} starting at or after pos (skipping whitespace)."""
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != "{":
        return None, pos
    depth = 0
    start = pos + 1
    i = pos
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return None, pos


def _extract_bracketed(text: str, pos: int) -> tuple[str | None, int]:
    """Extract balanced [...] starting at or after pos (skipping whitespace)."""
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != "[":
        return None, pos
    depth = 0
    start = pos + 1
    i = pos
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return None, pos


def _parse_colspec(spec: str) -> tuple[list[dict[str, object]], bool]:
    """Parse LaTeX tabular column specification into column descriptors and vertical-rule flag."""
    cols: list[dict[str, object]] = []
    has_vrule = False
    pending_ragged = False
    i = 0
    n = len(spec)
    while i < n:
        ch = spec[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "|":
            has_vrule = True
            i += 1
            continue
        if ch == "*":
            count_str, next_i = _extract_braced(spec, i + 1)
            sub_str, next_i2 = _extract_braced(spec, next_i)
            if count_str and sub_str is not None and count_str.strip().isdigit():
                sub_cols, sub_vrule = _parse_colspec(sub_str)
                has_vrule = has_vrule or sub_vrule
                for _ in range(int(count_str.strip())):
                    cols.extend(dict(c) for c in sub_cols)
                i = next_i2
                continue
            i += 1
            continue
        if ch in ("@", "!", "<", ">"):
            grp, next_i = _extract_braced(spec, i + 1)
            if ch == ">" and grp is not None:
                if re.search(r"\\(?:raggedright|centering|raggedleft|RaggedRight)\b", grp):
                    pending_ragged = True
            i = next_i if grp is not None else i + 1
            continue
        if ch in ("p", "m", "b"):
            _, next_i = _extract_braced(spec, i + 1)
            cols.append({"align": ch, "ragged": pending_ragged})
            pending_ragged = False
            i = next_i
            continue
        if ch in ("l", "c", "r", "S", "s", "X"):
            i += 1
            if ch == "S":
                _, i = _extract_bracketed(spec, i)
            cols.append({"align": ch, "ragged": pending_ragged})
            pending_ragged = False
            continue
        i += 1
    return cols, has_vrule


def _iter_tabulars(body: str) -> list[tuple[str, int, int, str, str]]:
    """Return list of (env, start_idx, end_idx, colspec, inner_body) for tabular/tabularx."""
    results: list[tuple[str, int, int, str, str]] = []
    for m in re.finditer(r"\\begin\{(tabularx?)\}", body):
        env = m.group(1)
        pos = m.end()
        if env == "tabularx":
            _, pos = _extract_braced(body, pos)  # width arg
        _, pos = _extract_bracketed(body, pos)  # optional [t]/[b]/[c]
        colspec, content_start = _extract_braced(body, pos)
        if colspec is None:
            continue
        end_tag = f"\\end{{{env}}}"
        end_idx = body.find(end_tag, content_start)
        if end_idx == -1:
            continue
        inner = body[content_start:end_idx]
        results.append((env, m.start(), end_idx + len(end_tag), colspec, inner))
    return results


def _classify_numeric_cell(cell: str) -> tuple[bool, int | None]:
    """Check if a LaTeX table cell holds a numeric metric; return (is_numeric, decimal_places)."""
    s = cell.strip()
    if not s or s in ("-", "--", "---", "N/A", "n/a", "$-$", r"\textemdash"):
        return False, None
    # Strip common formatting wrappers iteratively
    for _ in range(5):
        s = re.sub(r"\\cellcolor(?:\[[^\]]*\])?\{[^}]*\}", "", s)
        s = re.sub(r"\\rowcolor(?:\[[^\]]*\])?\{[^}]*\}", "", s)
        s = re.sub(r"\\color(?:\[[^\]]*\])?\{[^}]*\}", "", s)
        s = re.sub(r"\\textcolor(?:\[[^\]]*\])?\{[^}]*\}\{([^{}]*)\}", r"\1", s)
        s = re.sub(r"\\(?:textbf|textit|textrm|textsf|texttt|emph|underline|HL|pos|con)\{([^{}]*)\}", r"\1", s)
        s = re.sub(r"\\(?:tiny|scriptsize|footnotesize|small|normalsize|large|Large|LARGE|bfseries|ttfamily|sffamily|rmfamily|itshape)\b", "", s)
        s = s.strip()
        if s.startswith("{") and s.endswith("}"):
            s = s[1:-1].strip()
    s = s.replace("$", "").replace("\\,", "").replace("~", "").replace("\\!", "")
    s = re.sub(r"\\(?:times|%|uparrow|downarrow|approx|sim|le|ge)\b", "", s)
    s = re.sub(r"\\%", "", s)
    # Strip trailing +/- std dev like \pm 0.3 or +- 0.3
    s = re.sub(r"(?:\\pm|\+/-|±)\s*\d+(?:\.\d+)?", "", s)
    # Strip optional trailing units (%, x, ms, s, K, M, B, GB, MB, Hz, pt, dB)
    s = re.sub(r"\s*(?:%|x|ms|s|K|M|B|GB|MB|Hz|pt|dB)\s*$", "", s)
    s = s.strip()
    m = re.fullmatch(r"[+-]?(\d+)(?:\.(\d+))?", s)
    if not m:
        return False, None
    dec = len(m.group(2)) if m.group(2) is not None else 0
    return True, dec


def _split_unescaped_amp(row: str) -> list[str]:
    """Split a table row on unescaped & outside braces."""
    cells: list[str] = []
    buf: list[str] = []
    depth = 0
    i = 0
    n = len(row)
    while i < n:
        ch = row[i]
        if ch == "\\" and i + 1 < n:
            buf.append(row[i : i + 2])
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}" and depth > 0:
            depth -= 1
        elif ch == "&" and depth == 0:
            cells.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf))
    return cells


def analyze_tables(frames: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Check table alignment, typography uniformity, booktabs hygiene, and sizing."""
    issues: list[tuple[int, str]] = []
    size_cmd_re = re.compile(r"\\(tiny|scriptsize|footnotesize|small|normalsize|large|Large|LARGE|huge|Huge)\b")

    for idx, body in frames:
        for _, start_idx, _, colspec, inner in _iter_tabulars(body):
            cols, has_vrule = _parse_colspec(colspec)
            if has_vrule:
                issues.append((idx, "vertical rules (|) in tabular"))

            if re.search(r"\\hline\b", inner):
                issues.append((idx, "uses \\hline (use booktabs)"))
            elif len(cols) >= 3 and inner.count("\\\\") >= 2 and "\\toprule" not in inner:
                issues.append((idx, "missing booktabs (\\toprule/\\bottomrule)"))

            # Check \resizebox wrapping the tabular
            prefix = body[max(0, start_idx - 120) : start_idx]
            if re.search(r"\\resizebox\s*\{[^}]*\}\s*\{[^}]*\}\s*\{[^{}]*$", prefix, re.DOTALL):
                issues.append((idx, "\\resizebox wraps table (distorts font size)"))

            # Check un-ragged p/m/b columns
            unragged_p = [
                j + 1
                for j, c in enumerate(cols)
                if c["align"] in ("p", "m", "b") and not c["ragged"]
            ]
            if unragged_p:
                issues.append((idx, f"p/m/b col {unragged_p} missing \\raggedright"))

            # Check mixed inline font sizes inside tabular body
            size_matches = size_cmd_re.findall(inner)
            if size_matches:
                # Ignore uniform single-cell size if every cell has the same one; otherwise flag
                raw_rows_all = [r.strip() for r in re.split(r"\\\\(?:\[[^\]]*\])?", inner) if r.strip()]
                total_cells = sum(len(_split_unescaped_amp(r)) for r in raw_rows_all if "&" in r)
                distinct_sizes = set(size_matches)
                if len(distinct_sizes) > 1 or (total_cells > 0 and len(size_matches) < total_cells):
                    issues.append((idx, f"inline font-size override(s) inside table ({', '.join(sorted(distinct_sizes))})"))

            # Check column count bound
            if len(cols) > 7:
                issues.append((idx, f"wide table ({len(cols)} cols > 7)"))

            # Extract data rows (after first \midrule, or after first row if no \midrule)
            data_part = inner
            if "\\midrule" in data_part:
                data_part = data_part.split("\\midrule", 1)[1]
            if "\\bottomrule" in data_part:
                data_part = data_part.split("\\bottomrule", 1)[0]
            raw_rows = re.split(r"\\\\(?:\[[^\]]*\])?", data_part)
            data_rows: list[list[str]] = []
            for r in raw_rows:
                cleaned = re.sub(r"\\(?:toprule|midrule|bottomrule|hline|addlinespace(?:\[[^\]]*\])?|cmidrule(?:\([^)]*\))?\{[^}]*\})", "", r).strip()
                if not cleaned or "&" not in cleaned:
                    continue
                if re.search(r"\\multicolumn\{[2-9]", cleaned):
                    continue
                data_rows.append(_split_unescaped_amp(cleaned))
            if "\\midrule" not in inner and len(data_rows) > 1:
                data_rows = data_rows[1:]  # skip header row

            if len(data_rows) > 10:
                issues.append((idx, f"tall table ({len(data_rows)} data rows > 10)"))

            # Numeric column alignment and decimal precision checks
            if len(data_rows) >= 2 and cols:
                num_col_aligns: dict[int, str] = {}
                inconsistent_dec_cols: list[int] = []
                for j, col_info in enumerate(cols):
                    if j == 0 and col_info["align"] == "l":
                        continue  # skip leading label/index column
                    col_cells = [row[j] for row in data_rows if j < len(row) and row[j].strip()]
                    if len(col_cells) < 2:
                        continue
                    classified = [_classify_numeric_cell(c) for c in col_cells]
                    num_flags = [ok for ok, _ in classified]
                    if sum(num_flags) >= max(2, int(0.75 * len(col_cells))):
                        align_ch = str(col_info["align"])
                        num_col_aligns[j + 1] = align_ch
                        decs = {d for ok, d in classified if ok and d is not None}
                        if len(decs) > 1 and max(decs) > 0:
                            inconsistent_dec_cols.append(j + 1)

                align_set = set(num_col_aligns.values())
                if "c" in align_set and ("r" in align_set or "S" in align_set):
                    issues.append((idx, "mixed c/r alignment across numeric columns"))
                else:
                    bad_num = [col_i for col_i, al in num_col_aligns.items() if al in ("c", "l")]
                    if bad_num:
                        issues.append((idx, f"numeric col(s) {bad_num} not right-aligned (use r or S)"))
                if inconsistent_dec_cols:
                    issues.append((idx, f"inconsistent decimal precision in col(s) {inconsistent_dec_cols}"))
    return issues


def analyze_columns_and_layout(
    frames: list[tuple[int, str]],
) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """Check columns grid alignment, width budgets, equal-height cards, and visual balance."""
    violations: list[tuple[int, str]] = []
    warnings: list[tuple[int, str]] = []
    card_env_re = re.compile(
        r"\\begin\{(?:tcolorbox|popcard|specbox|tbox|pbox|ibox|infocard|accentcard)\}"
    )
    visual_re = re.compile(
        r"\\begin\{(?:tikzpicture|tabularx?|algorithm2e?|lstlisting|align\*?|equation\*?)\}|\\includegraphics|\\\[",
    )

    for idx, body in frames:
        for m in re.finditer(r"\\begin\{columns\}", body):
            opts, content_start = _extract_bracketed(body, m.end())
            opts_str = opts or ""
            # Find matching \end{columns} (counting nesting)
            pos = content_start
            depth = 1
            nested = False
            end_idx = -1
            for tok in re.finditer(r"\\(begin|end)\{columns\}", body[content_start:]):
                if tok.group(1) == "begin":
                    depth += 1
                    nested = True
                else:
                    depth -= 1
                    if depth == 0:
                        end_idx = content_start + tok.start()
                        break
            if end_idx == -1:
                continue
            col_body = body[content_start:end_idx]
            if nested:
                violations.append((idx, "nested columns environment"))
                continue

            if "onlytextwidth" not in opts_str and "totalwidth" not in opts_str:
                warnings.append((idx, "columns missing onlytextwidth"))

            # Split into individual columns (\column{W} or \begin{column}{W}...\end{column})
            col_chunks: list[tuple[float | None, str]] = []
            env_cols = list(re.finditer(r"\\begin\{column\}(?:\[[^\]]*\])?\{([^}]+)\}(.*?)\\end\{column\}", col_body, re.DOTALL))
            if env_cols:
                for cm in env_cols:
                    w_m = re.search(r"([0-9]*\.?[0-9]+)\\(?:textwidth|linewidth)", cm.group(1))
                    w = float(w_m.group(1)) if w_m else None
                    col_chunks.append((w, cm.group(2)))
            else:
                cmd_cols = list(re.finditer(r"\\column(?:\[[^\]]*\])?\{([^}]+)\}", col_body))
                for ci, cm in enumerate(cmd_cols):
                    w_m = re.search(r"([0-9]*\.?[0-9]+)\\(?:textwidth|linewidth)", cm.group(1))
                    w = float(w_m.group(1)) if w_m else None
                    c_start = cm.end()
                    c_end = cmd_cols[ci + 1].start() if ci + 1 < len(cmd_cols) else len(col_body)
                    col_chunks.append((w, col_body[c_start:c_end]))

            if len(col_chunks) > 3:
                violations.append((idx, f"{len(col_chunks)} columns (>3 max)"))

            widths = [w for w, _ in col_chunks if w is not None]
            if widths and len(widths) == len(col_chunks):
                total_w = sum(widths)
                if total_w > 1.01:
                    violations.append((idx, f"column widths sum to {total_w:.2f}\\textwidth (>1.0)"))
                elif len(widths) >= 2 and total_w < 0.85:
                    warnings.append((idx, f"column widths sum to {total_w:.2f}\\textwidth (<0.85)"))

            # Check side-by-side tcolorbox/card equal-height discipline
            cols_with_cards = sum(1 for _, ch in col_chunks if card_env_re.search(ch))
            if cols_with_cards >= 2:
                has_eq = bool(
                    re.search(r"\\eqboxrow\b|equal height group\s*=|\bheight\s*=", col_body)
                )
                if not has_eq:
                    warnings.append((idx, "side-by-side cards missing \\eqboxrow"))

            # Heuristic for severe left-right text density imbalance (pure-text 2-col slides)
            if len(col_chunks) == 2:
                c0, c1 = col_chunks[0][1], col_chunks[1][1]
                if not visual_re.search(c0) and not visual_re.search(c1) and cols_with_cards == 0:
                    def _text_weight(chunk: str) -> int:
                        lines = [
                            ln.strip()
                            for ln in chunk.splitlines()
                            if ln.strip()
                            and not re.fullmatch(r"\\(?:begin|end)\{(?:itemize|enumerate)\}|\\vspace\{[^}]*\}", ln.strip())
                        ]
                        return len(lines)

                    w0, w1 = _text_weight(c0), _text_weight(c1)
                    hi, lo = max(w0, w1), min(w0, w1)
                    if hi >= 6 and hi >= 3 * max(1, lo):
                        warnings.append((idx, f"lopsided 2-col text weight ({w0} vs {w1} lines)"))

    return violations, warnings


def parse_pdfinfo(pdf_path: Path) -> dict[str, str | float | int | None]:
    result: dict[str, str | float | int | None] = {
        "pages": None,
        "width_pt": None,
        "height_pt": None,
        "ratio": None,
        "size_mb": None,
    }
    if not pdf_path.exists():
        return result
    result["size_mb"] = pdf_path.stat().st_size / (1024 * 1024)
    if shutil.which("pdfinfo") is None:
        return result
    proc = subprocess.run(
        ["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=False
    )
    if proc.returncode != 0:
        return result
    m_pages = re.search(r"Pages:\s+(\d+)", proc.stdout)
    if m_pages:
        result["pages"] = int(m_pages.group(1))
    m_size = re.search(r"Page size:\s+([0-9.]+)\s+x\s+([0-9.]+)\s+pts", proc.stdout)
    if m_size:
        w, h = float(m_size.group(1)), float(m_size.group(2))
        result["width_pt"] = w
        result["height_pt"] = h
        result["ratio"] = w / h if h > 0 else None
    return result


def parse_log(log_text: str) -> dict[str, object]:
    ov_h = [float(x) for x in re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", log_text)]
    ov_v = [float(x) for x in re.findall(r"Overfull \\vbox \(([0-9.]+)pt too high\)", log_text)]
    fatal = re.findall(r"^! [^\n]*", log_text, re.MULTILINE)
    undef_cmd = re.findall(r"Undefined control sequence", log_text)
    undef_cit = re.findall(r"LaTeX Warning: Citation[^\n]*undefined", log_text)
    undef_ref = re.findall(r"LaTeX Warning: Reference[^\n]*undefined", log_text)
    mult_lbl = re.findall(r"multiply defined", log_text, re.IGNORECASE)
    return {
        "fatal_errors": fatal,
        "overfull_hbox": ov_h,
        "overfull_vbox": ov_v,
        "undef_cmd": len(undef_cmd),
        "undef_cit": len(undef_cit),
        "undef_ref": len(undef_ref),
        "multiply_defined": len(mult_lbl),
    }


def compile_in_temp(tex_path: Path) -> tuple[int, str, dict[str, str | float | int | None]]:
    """Copy the deck directory to a temp folder, run 2-pass XeLaTeX, and return (exit, log, pdfinfo)."""
    if shutil.which("xelatex") is None:
        return (127, "! xelatex not found in PATH\n", {})
    with tempfile.TemporaryDirectory(prefix="beamer_val_") as tmp:
        work = Path(tmp) / "deck"
        shutil.copytree(tex_path.parent, work)
        target = work / tex_path.name
        exit_code = 0
        for _ in range(2):
            proc = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", target.name],
                cwd=work,
                capture_output=True,
                text=True,
                check=False,
            )
            exit_code = proc.returncode
        log_path = target.with_suffix(".log")
        pdf_path = target.with_suffix(".pdf")
        log_text = log_path.read_text(errors="ignore") if log_path.exists() else ""
        pdf_meta = parse_pdfinfo(pdf_path)
        return (exit_code, log_text, pdf_meta)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Beamer .tex slide deck.")
    parser.add_argument("tex_file", help="Path to the Beamer .tex file")
    parser.add_argument("duration", nargs="?", type=int, default=None, help="Optional talk duration in minutes")
    parser.add_argument("--compile", action="store_true", help="Compile with 2-pass XeLaTeX in a temporary directory")
    args = parser.parse_args()

    tex_path = Path(args.tex_file).resolve()
    if not tex_path.exists():
        print(f"Error: file not found: {tex_path}", file=sys.stderr)
        return 2

    raw_tex = tex_path.read_text(encoding="utf-8", errors="ignore")
    tex = strip_comments(raw_tex)

    # Split main deck vs appendix inside \begin{document}...\end{document} only
    doc_match = re.search(r"\\begin\{document\}(.*)", tex, re.DOTALL)
    doc_body = doc_match.group(1) if doc_match else tex
    app_split = re.split(r"\\appendix\b", doc_body, maxsplit=1)
    main_tex = app_split[0]
    backup_tex = app_split[1] if len(app_split) > 1 else ""
    main_frames = split_frames(main_tex)
    backup_frames = split_frames(backup_tex)
    all_frames = split_frames(doc_body)

    # Static source checks
    has_169 = bool(re.search(r"\\documentclass\[[^\]]*aspectratio=169[^\]]*\]\{beamer\}", tex))
    has_10pt = bool(re.search(r"\\documentclass\[[^\]]*10pt[^\]]*\]\{beamer\}", tex))
    overlays = re.findall(r"\\(?:pause|onslide|only|uncover)\b", tex)
    tiny_uses = re.findall(r"\\tiny\b", tex)
    neg_redef = bool(re.search(r"\\renewcommand\{\\neg\}", tex))
    placeholders = re.findall(r"\[(?:name|collaborators|TODO|XXX)\]", raw_tex)
    has_refs = bool(
        re.search(r"\\begin\{thebibliography\}|\\bibliography\{|\\printbibliography\b", tex)
    )
    has_appendix = len(app_split) > 1

    box_violations = []
    for idx, body in all_frames:
        boxes = len(re.findall(r"\\begin\{(?:block|alertblock|exampleblock)\}", body))
        if boxes > 2:
            box_violations.append((idx, boxes))

    uncentered_tables = count_uncentered_standalone_tables(all_frames)
    table_issues = analyze_tables(all_frames)
    layout_violations, layout_warnings = analyze_columns_and_layout(all_frames)

    # Static TikZ / pgfplots library dependency checks
    tikz_missing_libs: list[str] = []
    if "\\begin{tikzpicture}" in doc_body:
        tikz_libs = set()
        for m in re.finditer(r"\\usetikzlibrary\{([^}]+)\}", tex):
            tikz_libs.update(x.strip() for x in m.group(1).split(",") if x.strip())
        pgf_libs = set()
        for m in re.finditer(r"\\usepgfplotslibrary\{([^}]+)\}", tex):
            pgf_libs.update(x.strip() for x in m.group(1).split(",") if x.strip())
        if re.search(r"\\node\s*\[[^\]]*\bdiamond\b", doc_body) and "shapes.geometric" not in tikz_libs:
            tikz_missing_libs.append("shapes.geometric (for diamond)")
        if re.search(r"\bpattern\s*=", doc_body) and "patterns" not in tikz_libs and "patterns.meta" not in tikz_libs:
            tikz_missing_libs.append("patterns (for bar hatching)")
        if "\\begin{groupplot}" in doc_body and "groupplots" not in pgf_libs:
            tikz_missing_libs.append("pgfplots:groupplots")
        if re.search(r"\bfill\s+between\b", doc_body) and "fillbetween" not in pgf_libs:
            tikz_missing_libs.append("pgfplots:fillbetween")

    # Red + green check (heuristic for non-colorblind-safe binary contrast)
    redgreen_frames = []
    for idx, body in all_frames:
        has_red = bool(re.search(r"\\textcolor\{red|(?<![a-zA-Z])red(?!!|\b)", body))
        has_green = bool(re.search(r"\\textcolor\{green|(?<![a-zA-Z])green(?!!|\b)", body))
        if has_red and has_green:
            redgreen_frames.append(idx)

    # PDF and log diagnostics
    compile_exit: int | None = None
    log_stats: dict[str, object] | None = None
    if args.compile:
        compile_exit, log_text, pdf_meta = compile_in_temp(tex_path)
        log_stats = parse_log(log_text)
    else:
        pdf_meta = parse_pdfinfo(tex_path.with_suffix(".pdf"))
        log_path = tex_path.with_suffix(".log")
        if log_path.exists():
            log_stats = parse_log(log_path.read_text(errors="ignore"))

    rows: list[tuple[str, str, str]] = []
    critical_fail = False
    has_warning = False

    # 1. Slide count
    slide_desc = f"{len(main_frames)} main (+ {len(backup_frames)} backup)"
    if args.duration is not None:
        lo, hi = expected_slide_range(args.duration)
        if lo <= len(main_frames) <= hi:
            rows.append(("Slide count", f"{slide_desc} / {args.duration}min (target {lo}-{hi})", "OK"))
        else:
            has_warning = True
            rows.append(("Slide count", f"{slide_desc} / {args.duration}min (target {lo}-{hi})", "WARNING"))
    else:
        rows.append(("Slide count", slide_desc, "OK"))

    # 2. Documentclass options & PDF aspect ratio
    if pdf_meta.get("ratio") is not None:
        w = float(pdf_meta["width_pt"])  # type: ignore[arg-type]
        h = float(pdf_meta["height_pt"])  # type: ignore[arg-type]
        ratio = float(pdf_meta["ratio"])  # type: ignore[arg-type]
        is_169_pdf = abs(ratio - (16.0 / 9.0)) < 0.03
        status = "OK" if (is_169_pdf and has_169 and has_10pt) else "FAIL"
        if status == "FAIL":
            critical_fail = True
        rows.append(("Aspect ratio / font", f"{w:.2f} x {h:.2f} pts (ratio {ratio:.3f}, 10pt={'yes' if has_10pt else 'no'})", status))
    else:
        status = "OK" if (has_169 and has_10pt) else "FAIL"
        if status == "FAIL":
            critical_fail = True
        rows.append(("Aspect ratio / font", f"aspectratio=169={'yes' if has_169 else 'no'}, 10pt={'yes' if has_10pt else 'no'}", status))

    # 3. File size
    if pdf_meta.get("size_mb") is not None:
        mb = float(pdf_meta["size_mb"])  # type: ignore[arg-type]
        if mb > 100:
            critical_fail = True
            sz_status = "CRITICAL"
        elif mb > 50:
            has_warning = True
            sz_status = "WARNING"
        else:
            sz_status = "OK"
        rows.append(("PDF file size", f"{mb:.2f} MB", sz_status))

    # 4. Compilation & log checks
    if log_stats is not None:
        fatal = log_stats["fatal_errors"]
        if (compile_exit is not None and compile_exit != 0) or fatal:
            critical_fail = True
            rows.append(("XeLaTeX compile", f"exit={compile_exit}, {len(fatal)} fatal errors", "CRITICAL"))
        elif compile_exit is not None:
            rows.append(("XeLaTeX compile", "exit=0, 0 fatal errors", "OK"))

        ov_h: list[float] = log_stats["overfull_hbox"]  # type: ignore[assignment]
        max_h = max(ov_h, default=0.0)
        if max_h > 10.0:
            critical_fail = True
            h_status = "CRITICAL"
        elif ov_h:
            has_warning = True
            h_status = "WARNING"
        else:
            h_status = "OK"
        rows.append(("Overfull \\hbox", f"{len(ov_h)} warnings (max {max_h:.2f}pt)", h_status))

        ov_v: list[float] = log_stats["overfull_vbox"]  # type: ignore[assignment]
        max_v = max(ov_v, default=0.0)
        if max_v > 5.0:
            critical_fail = True
            v_status = "CRITICAL"
        elif ov_v:
            has_warning = True
            v_status = "WARNING"
        else:
            v_status = "OK"
        rows.append(("Overfull \\vbox", f"{len(ov_v)} warnings (max {max_v:.2f}pt)", v_status))

        undef_total = int(log_stats["undef_cmd"]) + int(log_stats["undef_cit"]) + int(log_stats["undef_ref"])  # type: ignore[arg-type]
        if undef_total > 0:
            critical_fail = True
            rows.append(("Undefined cmds/refs/cites", str(undef_total), "CRITICAL"))
        else:
            rows.append(("Undefined cmds/refs/cites", "0", "OK"))

    # 5. Source hard rules
    if overlays:
        critical_fail = True
    rows.append(("Overlay commands", f"{len(overlays)} found", "VIOLATION" if overlays else "OK"))

    if box_violations:
        critical_fail = True
    box_desc = "0 slides" if not box_violations else ", ".join(f"frame {i} ({c} boxes)" for i, c in box_violations)
    rows.append(("Box fatigue (>2/slide)", box_desc, "VIOLATION" if box_violations else "OK"))

    if tiny_uses:
        critical_fail = True
    rows.append(("\\tiny usage", f"{len(tiny_uses)} found", "VIOLATION" if tiny_uses else "OK"))

    if neg_redef:
        critical_fail = True
    rows.append(("Macro clash (\\renewcommand{\\neg})", "Found" if neg_redef else "None", "VIOLATION" if neg_redef else "OK"))

    if placeholders:
        has_warning = True
    rows.append(("Unreplaced placeholders", f"{len(placeholders)} ({', '.join(sorted(set(placeholders)))})" if placeholders else "0", "WARNING" if placeholders else "OK"))

    if uncentered_tables:
        has_warning = True
    rows.append(("Uncentered standalone tables", f"frames {uncentered_tables}" if uncentered_tables else "0", "WARNING" if uncentered_tables else "OK"))

    if table_issues:
        has_warning = True
        tab_desc = "; ".join(f"frame {f}: {msg}" for f, msg in table_issues[:5])
        if len(table_issues) > 5:
            tab_desc += f" (+{len(table_issues) - 5} more)"
        rows.append(("Table alignment & typography", tab_desc, "WARNING"))
    else:
        rows.append(("Table alignment & typography", "Clean", "OK"))

    if layout_violations:
        critical_fail = True
        lay_desc = "; ".join(f"frame {f}: {msg}" for f, msg in (layout_violations + layout_warnings)[:5])
        rows.append(("Layout & columns balance", lay_desc, "VIOLATION"))
    elif layout_warnings:
        has_warning = True
        lay_desc = "; ".join(f"frame {f}: {msg}" for f, msg in layout_warnings[:5])
        if len(layout_warnings) > 5:
            lay_desc += f" (+{len(layout_warnings) - 5} more)"
        rows.append(("Layout & columns balance", lay_desc, "WARNING"))
    else:
        rows.append(("Layout & columns balance", "Clean", "OK"))

    if redgreen_frames:
        has_warning = True
    rows.append(("Red+Green contrast check", f"frames {redgreen_frames}" if redgreen_frames else "Clean", "WARNING" if redgreen_frames else "OK"))

    if tikz_missing_libs:
        has_warning = True
        rows.append(("TikZ/pgfplots libraries", f"Missing: {', '.join(tikz_missing_libs)}", "WARNING"))
    elif "\\begin{tikzpicture}" in doc_body:
        rows.append(("TikZ/pgfplots libraries", "OK", "OK"))

    if not has_refs:
        has_warning = True
    rows.append(("References slide", "Present" if has_refs else "Missing", "OK" if has_refs else "WARNING"))

    if not has_appendix:
        has_warning = True
    rows.append(("Backup slides (\\appendix)", "Present" if has_appendix else "Missing", "OK" if has_appendix else "WARNING"))

    # Print Markdown report
    print(f"# Validation Report: {tex_path.name}\n")
    print("| Check | Result | Status |")
    print("|-------|--------|--------|")
    for name, res, st in rows:
        print(f"| {name} | {res} | {st} |")

    overall = "FAIL" if critical_fail else ("PASS WITH WARNINGS" if has_warning else "PASS")
    print(f"\nOverall: {overall}")
    return 1 if critical_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
