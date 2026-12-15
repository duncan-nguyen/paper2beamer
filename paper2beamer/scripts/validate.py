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
    """Flag frames where a standalone tabular is not inside center, columns, or a block."""
    flagged: list[int] = []
    for idx, body in frames:
        if "\\begin{tabular}" not in body:
            continue
        # Remove tabular blocks inside center, columns, or block/tcolorbox environments
        scrubbed = re.sub(
            r"\\begin\{(center|columns|block|alertblock|exampleblock|tbox|pbox|ibox|tcolorbox)\}.*?\\end\{\1\}",
            "",
            body,
            flags=re.DOTALL,
        )
        if "\\begin{tabular}" in scrubbed:
            flagged.append(idx)
    return flagged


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
