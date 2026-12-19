#!/usr/bin/env python3
"""Regenerate all 26 RoboVIF static HTML pages + CSS/JS/SVG from src/ without touching media/."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

SRC_DIR = Path(__file__).resolve().parent
REPO_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from data import verify_paper_consistency
from lint_site import audit_site
from pages import render_all_pages


def rebuild_html(dest: Path = REPO_ROOT, *, run_lint: bool = True) -> None:
    verify_paper_consistency()
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)

    # Copy canonical static assets from src/ to site root
    for name in ("style.css", "site.js", "mark.svg"):
        shutil.copyfile(SRC_DIR / name, dest / name)

    # Render all 26 static HTML pages
    pages = render_all_pages()
    for rel, html in pages.items():
        out_path = dest / rel
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding="utf-8")

    print(f"[HTML] Rebuilt {len(pages)} pages + style.css/site.js/mark.svg in {dest}")

    if run_lint:
        errors = audit_site(dest)
        if errors:
            for err in errors:
                print("LINT FAIL:", err, file=sys.stderr)
            raise SystemExit(1)
        print(f"[LINT] PASS: {len(pages)} HTML pages audited cleanly in {dest}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Regenerate all 26 RoboVIF HTML pages and static web assets from src/."
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=REPO_ROOT,
        help="Output site root directory (defaults to repository root).",
    )
    parser.add_argument(
        "--no-lint",
        action="store_true",
        help="Skip running lint_site.py after generating HTML.",
    )
    args = parser.parse_args(argv)
    rebuild_html(args.dest, run_lint=not args.no_lint)


if __name__ == "__main__":
    main()
