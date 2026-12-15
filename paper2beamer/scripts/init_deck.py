#!/usr/bin/env python3
"""Scaffold a new Beamer deck from a bundled template.

Copies `<template>/template.tex` to the target `.tex` path AND copies any
required companion theme assets (e.g., `beamerthemeterminal.sty`) into the
target directory — without copying `preview.pdf` or `previews/`.

Usage:
    python3 paper2beamer/scripts/init_deck.py --list
    python3 paper2beamer/scripts/init_deck.py <template-id> <output.tex> [--force]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
INDEX_PATH = TEMPLATES_DIR / "index.json"


def load_index() -> dict:
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a Beamer deck from a bundled template.")
    parser.add_argument("template", nargs="?", help="Template ID (use --list to inspect available IDs)")
    parser.add_argument("output", nargs="?", help="Destination .tex file path (or directory)")
    parser.add_argument("--list", action="store_true", help="List available templates from templates/index.json")
    parser.add_argument("--force", action="store_true", help="Overwrite destination .tex if it already exists")
    args = parser.parse_args()

    catalog = load_index()
    by_id = {t["id"]: t for t in catalog["templates"]}

    if args.list or not args.template:
        default_id = catalog.get("default", "")
        print("Available Beamer templates:\n")
        for t in catalog["templates"]:
            tag = " (default)" if t["id"] == default_id else ""
            assets = f" [assets: {', '.join(Path(a).name for a in t['assets'])}]" if t["assets"] else ""
            print(f"  - {t['id']}{tag}: {t['style']}{assets}")
        return 0 if args.list else 1

    if args.template not in by_id:
        print(f"Error: unknown template '{args.template}'. Available: {', '.join(by_id)}", file=sys.stderr)
        return 2

    if not args.output:
        print("Error: please specify an output .tex file path or directory.", file=sys.stderr)
        return 2

    tpl = by_id[args.template]
    out_path = Path(args.output).resolve()
    if out_path.suffix != ".tex":
        out_path.mkdir(parents=True, exist_ok=True)
        out_tex = out_path / "slides.tex"
    else:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_tex = out_path

    if out_tex.exists() and not args.force:
        print(f"Error: {out_tex} already exists (pass --force to overwrite).", file=sys.stderr)
        return 1

    src_tex = TEMPLATES_DIR / tpl["entry"]
    shutil.copy2(src_tex, out_tex)
    copied = [str(out_tex)]

    for rel_asset in tpl.get("assets", []):
        src_asset = TEMPLATES_DIR / rel_asset
        dst_asset = out_tex.parent / src_asset.name
        shutil.copy2(src_asset, dst_asset)
        copied.append(str(dst_asset))

    print(f"Initialized '{args.template}' deck:")
    for item in copied:
        print(f"  -> {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
