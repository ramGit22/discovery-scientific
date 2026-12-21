#!/usr/bin/env python3
"""
Safe Scratch Directory Manager for Abductive Discovery Critic.

Consolidates legacy root `tmp_*` directories into `tmp/archive/` (or removes empty scratch folders)
while strictly protecting `studies/`, `artifacts/`, `data/`, `.agents/`, `docs/`, `benchmarks/`, and `.git/`.

Dry-run by default; pass `--apply` to execute filesystem changes.

Usage:
  python clean_scratch.py                      # Dry-run preview (archive mode)
  python clean_scratch.py --archive --apply    # Move root tmp_* folders into tmp/archive/
  python clean_scratch.py --purge --apply      # Permanently delete root tmp_* folders (never touches tmp/archive unless --include-archive)
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

PROTECTED_TOP_LEVEL = frozenset(
    {
        ".agents",
        ".git",
        ".github",
        ".licenses",
        ".venv",
        "venv",
        "artifacts",
        "benchmarks",
        "data",
        "docs",
        "studies",
    }
)


def find_legacy_tmp_dirs(workspace: Path) -> list[Path]:
    """Return root-level `tmp_*` directories eligible for consolidation."""
    found: list[Path] = []
    for child in sorted(workspace.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir():
            continue
        if child.name in PROTECTED_TOP_LEVEL or child.name == "tmp":
            continue
        if child.name.lower().startswith("tmp_"):
            found.append(child)
    return found


def manage_scratch(
    workspace: Path,
    mode: str = "archive",
    apply: bool = False,
) -> dict:
    if mode not in ("archive", "purge"):
        raise ValueError(f"Unsupported mode `{mode}`. Expected 'archive' or 'purge'.")

    workspace = workspace.resolve()
    targets = find_legacy_tmp_dirs(workspace)
    archive_root = workspace / "tmp" / "archive"
    actions: list[dict] = []

    if apply and mode == "archive" and targets:
        archive_root.mkdir(parents=True, exist_ok=True)

    for src in targets:
        if src.name in PROTECTED_TOP_LEVEL:
            continue
        if mode == "archive":
            dest = archive_root / src.name
            if dest.exists():
                idx = 1
                while (archive_root / f"{src.name}_{idx}").exists():
                    idx += 1
                dest = archive_root / f"{src.name}_{idx}"
            actions.append({"action": "archive", "source": str(src), "destination": str(dest), "applied": apply})
            if apply:
                shutil.move(str(src), str(dest))
        else:
            actions.append({"action": "purge", "source": str(src), "applied": apply})
            if apply:
                shutil.rmtree(src)

    return {
        "workspace": str(workspace),
        "mode": mode,
        "dry_run": not apply,
        "matched_count": len(actions),
        "actions": actions,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Consolidate or clean root tmp_* scratch directories safely.")
    mode_grp = parser.add_mutually_exclusive_group()
    mode_grp.add_argument("--archive", action="store_true", help="Move root tmp_* folders into tmp/archive/ (default).")
    mode_grp.add_argument("--purge", action="store_true", help="Delete root tmp_* folders permanently.")
    parser.add_argument("--apply", action="store_true", help="Execute changes on disk (default is dry-run).")
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[4], help="Workspace root path.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report.")
    args = parser.parse_args(argv)

    mode = "purge" if args.purge else "archive"
    report = manage_scratch(args.workspace, mode=mode, apply=args.apply)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        tag = "DRY-RUN" if report["dry_run"] else "APPLIED"
        print(f"[{tag}] mode={report['mode']} matched={report['matched_count']}")
        for item in report["actions"]:
            if item["action"] == "archive":
                print(f"  - {item['source']} -> {item['destination']}")
            else:
                print(f"  - DELETE {item['source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
