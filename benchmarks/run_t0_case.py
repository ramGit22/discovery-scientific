#!/usr/bin/env python3
"""
Low-Token Retrospective Time-Travel (`T0`) Discovery Benchmark Helper.

Designed for independent researchers on bounded chat quotas:
  1. `--prepare`: Stages a pre-cached historical `target_problem.md` (and optional pre-mined `artifact_1.md`)
     into `artifacts/round_<n>/` after verifying strictly zero post-`T0` date leaks, saving ~60% of literature-mining
     tokens so `run_discovery_round.py` starts directly at Phase 2 (Blinded Parallel Hypothesis & Critique).
  2. `--grade`: Evaluates a completed round's `critique_part2.md` / `validation_part2.md` against a locked
     post-`T0` ground-truth mechanism specification (`ground_truth_keywords`, `required_target_nodes`,
     and zero `CUTOFF_T0_LEAK` errors across all emitted files).

Usage:
  python benchmarks/run_t0_case.py --spec benchmarks/retrospective_t0_template/case_spec.example.json --round-num 99 --prepare
  python benchmarks/run_t0_case.py --spec benchmarks/retrospective_t0_template/case_spec.example.json --round-num 99 --grade
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = WORKSPACE / ".agents" / "skills" / "abductive-discovery" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_artifact as ca  # noqa: E402


def load_spec(spec_path: Path) -> dict:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    for k in ("case_id", "cutoff_date", "ground_truth_nodes"):
        if k not in data:
            raise ValueError(f"Case spec `{spec_path}` missing required field `{k}`.")
    return data


def prepare_case(spec_path: Path, round_num: int) -> dict:
    spec = load_spec(spec_path)
    cutoff = str(spec["cutoff_date"])
    base_dir = spec_path.resolve().parent
    round_dir = WORKSPACE / "artifacts" / f"round_{round_num}"
    round_dir.mkdir(parents=True, exist_ok=True)

    staged = []
    for key, stage_name, out_name in [
        ("cached_target_problem", "target_problem", "target_problem.md"),
        ("cached_artifact_1", "artifact_1", "artifact_1.md"),
    ]:
        rel = spec.get(key)
        if not rel:
            continue
        src = (base_dir / rel).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Cached benchmark input `{src}` not found.")
        res = ca.validate_artifact(stage_name, src, round_dir=src.parent, cutoff_date=cutoff)
        if not res["passed"]:
            raise ValueError(f"Cached `{src.name}` failed T0={cutoff} validation: {res['errors']}")
        dst = round_dir / out_name
        shutil.copyfile(src, dst)
        staged.append(out_name)

    return {
        "case_id": spec["case_id"],
        "cutoff_date": cutoff,
        "round_dir": str(round_dir),
        "staged_files": staged,
        "workflow_args_hint": {
            "round_num": round_num,
            "mode": "pre_audit",
            "dual_seed": True,
            "cutoff_date": cutoff,
            "require_manifest": False,
        },
    }


def grade_case(spec_path: Path, round_num: int) -> dict:
    spec = load_spec(spec_path)
    cutoff = str(spec["cutoff_date"])
    round_dir = WORKSPACE / "artifacts" / f"round_{round_num}"
    if not round_dir.exists():
        raise FileNotFoundError(f"Round directory `{round_dir}` does not exist.")

    leak_errors = []
    stage_map = {
        "target_problem.md": "target_problem",
        "artifact_1.md": "artifact_1",
        "critique_2a.md": "critique_2a",
        "critique_part1.md": "critique_part1",
        "critique_part2.md": "critique_part2",
        "validation_part1.md": "validation_part1",
        "validation_part2.md": "validation_part2",
    }
    for fname, stg in stage_map.items():
        fpath = round_dir / fname
        if fpath.exists():
            res = ca.validate_artifact(stg, fpath, round_dir=round_dir, cutoff_date=cutoff)
            for err in res["errors"]:
                if err["code"] == "CUTOFF_T0_LEAK":
                    leak_errors.append(f"{fname}: {err['message']}")

    corpus_parts = []
    for cand in ("critique_part1.md", "critique_part2.md", "validation_part2.md", "advance_brief.md", "parked_lead.md"):
        p = round_dir / cand
        if p.exists():
            corpus_parts.append(p.read_text(encoding="utf-8", errors="replace"))
    corpus = "\n".join(corpus_parts)

    matched_nodes = [
        node for node in spec["ground_truth_nodes"]
        if re.search(rf"\b{re.escape(str(node))}\b", corpus, re.IGNORECASE)
    ]
    min_hits = int(spec.get("min_node_hits", 1))
    rediscovered = (len(leak_errors) == 0) and (len(matched_nodes) >= min_hits)

    return {
        "case_id": spec["case_id"],
        "cutoff_date": cutoff,
        "zero_t0_leaks": len(leak_errors) == 0,
        "t0_leak_errors": leak_errors,
        "matched_ground_truth_nodes": matched_nodes,
        "required_min_hits": min_hits,
        "rediscovered": rediscovered,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare or grade a low-token retrospective T0 discovery case.")
    parser.add_argument("--spec", required=True, type=Path, help="Path to case_spec.json.")
    parser.add_argument("--round-num", required=True, type=int, help="Target round number (e.g., 99).")
    grp = parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--prepare", action="store_true", help="Validate and stage cached T0 inputs into artifacts/round_<n>.")
    grp.add_argument("--grade", action="store_true", help="Check T0 leak freedom and score ground-truth node recall.")
    args = parser.parse_args(argv)

    rep = prepare_case(args.spec, args.round_num) if args.prepare else grade_case(args.spec, args.round_num)
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
