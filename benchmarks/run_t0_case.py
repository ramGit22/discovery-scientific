#!/usr/bin/env python3
"""
Low-Token Retrospective Time-Travel (`T0`) Discovery Benchmark Helper.

Designed for independent researchers on bounded chat quotas:
  1. `--prepare`: Stages a pre-cached historical `target_problem.md` (and optional pre-mined `artifact_1.md`)
     into `studies/<study>/artifacts/round_<n>/` (or legacy `artifacts/round_<n>/`) after verifying strictly zero
     post-`T0` date leaks, saving ~60% of literature-mining tokens so `run_discovery_round.py` starts directly at Phase 2.
  2. `--grade`: Evaluates a completed round strictly on **surviving hypotheses** (preferring
     `critique_verdict.manifest.json` + `validation_scorecard.manifest.json` when available, with
     dead-end/null-stripped Markdown fallback for legacy rounds), supports grouped biological
     synonyms (`ground_truth_concepts` or list entries in `ground_truth_nodes`), blocks `REJECT`
     rounds from scoring as rediscovered, and enforces zero `CUTOFF_T0_LEAK` errors.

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
from typing import Any

WORKSPACE = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = WORKSPACE / ".agents" / "skills" / "abductive-discovery" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_artifact as ca  # noqa: E402
import schema_models as sm_mod  # noqa: E402

EXCLUDED_HEADING_RE = re.compile(
    r"(?:refuted\s+dead\s+ends?|pruned\s+dead\s+ends?|pruned\s+models?|blacklist|"
    r"model\s*2\b|null\s+hypothesis|negative\s+controls?|closure\s+postmortem|"
    r"excluded\s+from\s+verdict|hard\s+violations?\s+log)",
    re.IGNORECASE,
)

EXCLUDED_LINE_RE = re.compile(
    r"(?:^\s*[-*|].*\b(?:PRUNED|REJECTED|REFUTED\s+DEAD\s+END|HARD\s+VIOLATION|"
    r"MODEL\s*2\s*\(?NULL|NEGATIVE\s+CONTROL)\b)",
    re.IGNORECASE,
)


def load_spec(spec_path: Path) -> dict[str, Any]:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    for k in ("case_id", "cutoff_date"):
        if k not in data:
            raise ValueError(f"Case spec `{spec_path}` missing required field `{k}`.")
    if not data.get("ground_truth_concepts") and not data.get("ground_truth_nodes"):
        raise ValueError(
            f"Case spec `{spec_path}` must provide `ground_truth_concepts` or `ground_truth_nodes`."
        )
    return data


def normalize_ground_truth_concepts(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Normalize either `ground_truth_concepts` (`[{"concept": ..., "aliases": [...]}]`) or
    legacy `ground_truth_nodes` (strings or synonym lists) into canonical concept records.
    """
    concepts: list[dict[str, Any]] = []
    raw_concepts = spec.get("ground_truth_concepts")
    if isinstance(raw_concepts, list) and raw_concepts:
        for idx, item in enumerate(raw_concepts):
            if not isinstance(item, dict):
                raise ValueError(f"`ground_truth_concepts[{idx}]` must be an object.")
            cname = str(item.get("concept", "")).strip()
            aliases = [str(a).strip() for a in item.get("aliases", []) if str(a).strip()]
            if cname and cname not in aliases:
                aliases.insert(0, cname)
            if not aliases:
                raise ValueError(f"`ground_truth_concepts[{idx}]` has no valid aliases.")
            concepts.append({"concept": cname or aliases[0], "aliases": aliases})
        return concepts

    for item in spec.get("ground_truth_nodes", []):
        if isinstance(item, list):
            aliases = [str(a).strip() for a in item if str(a).strip()]
            if aliases:
                concepts.append({"concept": aliases[0], "aliases": aliases})
        else:
            term = str(item).strip()
            if term:
                concepts.append({"concept": term, "aliases": [term]})
    return concepts


def strip_excluded_markdown(text: str) -> str:
    """
    Remove dead-end, pruned-model, Model 2 null, and negative-control sections/rows
    from Markdown fallback text so mentions inside refuted/control blocks cannot
    trigger false-positive ground-truth recall hits.
    """
    lines = text.splitlines()
    kept: list[str] = []
    skip_level: int | None = None

    for line in lines:
        heading_m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if heading_m:
            level = len(heading_m.group(1))
            title = heading_m.group(2)
            if skip_level is not None and level <= skip_level:
                skip_level = None
            if EXCLUDED_HEADING_RE.search(title):
                skip_level = level
                continue
        if skip_level is not None:
            continue
        if EXCLUDED_LINE_RE.search(line):
            continue
        kept.append(line)
    return "\n".join(kept)


def _extract_surviving_corpus(round_dir: Path) -> dict[str, Any]:
    """
    Build the surviving-hypothesis text corpus used for ground-truth concept matching.
    Prefers machine-readable JSON sidecars (`validation_scorecard.manifest.json` and
    `critique_verdict.manifest.json`) and falls back to filtered Markdown for legacy rounds.
    """
    vp2_manifest = round_dir / "validation_scorecard.manifest.json"
    cp2_manifest = round_dir / "critique_verdict.manifest.json"
    val_p2_md = round_dir / "validation_part2.md"

    final_decision: str | None = None
    if vp2_manifest.exists():
        try:
            vp2_data = json.loads(vp2_manifest.read_text(encoding="utf-8"))
            if isinstance(vp2_data, dict) and vp2_data.get("final_decision"):
                final_decision = str(vp2_data["final_decision"]).strip().upper()
        except Exception:
            pass
    elif val_p2_md.exists():
        m_dec = re.search(
            r"Final\s+Scientific\s+Decision[^\n:]*:\s*\*?\*?`?(ADVANCE|REVISE|DEFER|PARK|REJECT)\b",
            val_p2_md.read_text(encoding="utf-8", errors="replace"),
            re.IGNORECASE,
        )
        if m_dec:
            final_decision = m_dec.group(1).upper()

    has_handoff_lead = (round_dir / "advance_brief.md").exists() or (round_dir / "parked_lead.md").exists()
    if final_decision == "REJECT" or ((round_dir / "closure_postmortem.md").exists() and not has_handoff_lead and final_decision is None):
        return {
            "corpus": "",
            "scoring_source": "rejected_round",
            "final_decision": final_decision or "REJECT",
            "surviving_models": [],
            "round_rejected": True,
        }

    surviving_models: list[str] = []
    parts: list[str] = []
    scoring_source = "markdown_surviving_filtered"

    if cp2_manifest.exists():
        try:
            cp2_data = json.loads(cp2_manifest.read_text(encoding="utf-8"))
            if isinstance(cp2_data, dict):
                models = cp2_data.get("models", {})
                if isinstance(models, dict):
                    scoring_source = "manifest_surviving_models"
                    for mk in ("model_1", "model_3_wildcard"):
                        mobj = models.get(mk)
                        if isinstance(mobj, dict) and mobj.get("survives") is True:
                            mname = str(mobj.get("name", "")).strip()
                            if mname:
                                surviving_models.append(f"{mk}: {mname}")
                                parts.append(mname)
                            for extra_k in ("summary", "mechanism", "mediator_M", "target_nodes"):
                                val = mobj.get(extra_k)
                                if isinstance(val, str) and val.strip():
                                    parts.append(val.strip())
                                elif isinstance(val, list):
                                    parts.extend(str(v).strip() for v in val if str(v).strip())
                    # Include DAG mediator/exposure only if model_1 survived
                    dag = cp2_data.get("dag")
                    m1 = models.get("model_1")
                    if isinstance(dag, dict) and isinstance(m1, dict) and m1.get("survives") is True:
                        for dk in ("exposure_X", "mediator_M", "outcome_Y"):
                            if str(dag.get(dk, "")).strip():
                                parts.append(str(dag[dk]).strip())
        except Exception:
            scoring_source = "markdown_surviving_filtered"

    # Always include surviving handoff deliverables (filtered for negative controls / dead ends)
    for handoff_name in ("advance_brief.md", "parked_lead.md"):
        hp = round_dir / handoff_name
        if hp.exists():
            parts.append(strip_excluded_markdown(hp.read_text(encoding="utf-8", errors="replace")))

    # Markdown fallback when no critique manifest exists AND no final handoff deliverable exists yet
    if scoring_source != "manifest_surviving_models" and not has_handoff_lead:
        for cand in ("critique_part2.md", "validation_part2.md"):
            cp = round_dir / cand
            if cp.exists():
                parts.append(strip_excluded_markdown(cp.read_text(encoding="utf-8", errors="replace")))

    return {
        "corpus": "\n".join(parts),
        "scoring_source": scoring_source,
        "final_decision": final_decision,
        "surviving_models": surviving_models,
        "round_rejected": False,
    }


def _resolve_round_dir(workspace: Path, round_num: int, study: str | None = None) -> Path:
    if study is not None and study.strip():
        slug = study.strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", slug):
            raise ValueError(f"Invalid study slug `{slug}`. Use letters, digits, underscores, or hyphens only.")
        return workspace / "studies" / slug / "artifacts" / f"round_{round_num}"
    return workspace / "artifacts" / f"round_{round_num}"


def prepare_case(spec_path: Path, round_num: int, workspace: Path = WORKSPACE, study: str | None = None) -> dict[str, Any]:
    spec = load_spec(spec_path)
    cutoff = str(spec["cutoff_date"])
    base_dir = spec_path.resolve().parent
    round_dir = _resolve_round_dir(workspace, round_num, study=study)
    round_dir.mkdir(parents=True, exist_ok=True)

    staged = []
    staged_a1_manifest = False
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
        if stage_name == "artifact_1":
            src_manifest = src.parent / "artifact_1.manifest.json"
            if src_manifest.exists():
                shutil.copyfile(src_manifest, round_dir / "artifact_1.manifest.json")
                staged.append("artifact_1.manifest.json")
                staged_a1_manifest = True

    require_manifest_hint = True if ("artifact_1.md" not in staged or staged_a1_manifest) else False

    return {
        "case_id": spec["case_id"],
        "cutoff_date": cutoff,
        "round_dir": str(round_dir),
        "staged_files": staged,
        "workflow_args_hint": {
            "study": study,
            "round_num": round_num,
            "mode": "pre_audit",
            "dual_seed": True,
            "cutoff_date": cutoff,
            "require_manifest": require_manifest_hint,
        },
    }


def grade_case(spec_path: Path, round_num: int, workspace: Path = WORKSPACE, study: str | None = None) -> dict[str, Any]:
    spec = load_spec(spec_path)
    cutoff = str(spec["cutoff_date"])
    round_dir = _resolve_round_dir(workspace, round_num, study=study)
    if not round_dir.exists():
        raise FileNotFoundError(f"Round directory `{round_dir}` does not exist.")

    leak_errors = []
    stage_files: list[tuple[Path, str]] = []
    for fname, stg in [
        ("target_problem.md", "target_problem"),
        ("artifact_1.md", "artifact_1"),
        ("critique_2a.md", "critique_2a"),
        ("critique_part1.md", "critique_part1"),
        ("critique_part2.md", "critique_part2"),
        ("audit_turn1.md", "audit_turn1"),
        ("validation_part1.md", "validation_part1"),
        ("validation_part2.md", "validation_part2"),
    ]:
        fpath = round_dir / fname
        if fpath.exists():
            stage_files.append((fpath, stg))
    for p2a in sorted(round_dir.glob("artifact_2a*.md")):
        stage_files.append((p2a, "artifact_2a"))
    for p2b in sorted(round_dir.glob("artifact_2b*.md")):
        stage_files.append((p2b, "artifact_2b"))

    for fpath, stg in stage_files:
        res = ca.validate_artifact(stg, fpath, round_dir=round_dir, cutoff_date=cutoff)
        for err in res["errors"]:
            if err["code"] in ("CUTOFF_T0_LEAK", "A1_MANIFEST_CUTOFF_LEAK"):
                leak_errors.append(f"{fpath.name}: {err['message']}")

    # Also scan scored handoff deliverables & any standalone artifact_1.manifest.json for post-T0 leaks
    for extra_name in ("advance_brief.md", "parked_lead.md"):
        epath = round_dir / extra_name
        if epath.exists():
            extra_issues: list[ca.Issue] = []
            ca.check_cutoff_date(epath.read_text(encoding="utf-8", errors="replace"), cutoff, extra_issues)
            for err in extra_issues:
                if err.code == "CUTOFF_T0_LEAK":
                    leak_errors.append(f"{extra_name}: {err.message}")

    extracted = _extract_surviving_corpus(round_dir)
    corpus = extracted["corpus"]
    concepts = normalize_ground_truth_concepts(spec)

    matched_concepts: list[str] = []
    matched_aliases: dict[str, list[str]] = {}
    for entry in concepts:
        hits = [
            alias for alias in entry["aliases"]
            if re.search(rf"\b{re.escape(alias)}\b", corpus, re.IGNORECASE)
        ]
        if hits:
            matched_concepts.append(entry["concept"])
            matched_aliases[entry["concept"]] = hits

    min_hits = int(spec.get("min_concept_hits", spec.get("min_node_hits", 1)))
    rediscovered = (
        (len(leak_errors) == 0)
        and (not extracted["round_rejected"])
        and (len(matched_concepts) >= min_hits)
    )

    return {
        "case_id": spec["case_id"],
        "cutoff_date": cutoff,
        "scoring_source": extracted["scoring_source"],
        "final_decision": extracted["final_decision"],
        "round_rejected": extracted["round_rejected"],
        "surviving_models": extracted["surviving_models"],
        "zero_t0_leaks": len(leak_errors) == 0,
        "t0_leak_errors": leak_errors,
        "matched_ground_truth_concepts": matched_concepts,
        "matched_ground_truth_nodes": matched_concepts,
        "matched_aliases": matched_aliases,
        "required_min_hits": min_hits,
        "rediscovered": rediscovered,
        "memorization_risk_note": (
            "Historical T0 cutoffs prior to the active LLM's training cutoff verify temporal leak-prevention "
            "and workflow mechanics only; true Q1/Q2 zero-knowledge discovery recall requires post-training-cutoff "
            "or prospective held-out cases."
        ),
    }


def _extract_round_telemetry(round_dir: Path) -> dict[str, Any]:
    """Read per-stage telemetry and Dual-Seed diversity from a completed round directory."""
    telemetry: dict[str, Any] = {
        "round_dir": str(round_dir),
        "profile": None,
        "models": {},
        "stages_recorded": 0,
        "first_pass_rate": None,
        "total_retries": 0,
        "total_escalations": 0,
        "total_wall_seconds": 0.0,
        "dual_seed_diversity_score": None,
    }
    exec_p = round_dir / "round_execution_manifest.json"
    if exec_p.exists():
        try:
            data = json.loads(exec_p.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                telemetry["profile"] = data.get("profile")
                telemetry["models"] = data.get("models", {})
                st = data.get("stage_telemetry", {})
                if isinstance(st, dict) and st:
                    active = [v for v in st.values() if isinstance(v, dict) and not v.get("skipped")]
                    telemetry["stages_recorded"] = len(active)
                    if active:
                        first_pass = sum(1 for v in active if int(v.get("attempts", 1)) == 1 and not v.get("escalated"))
                        telemetry["first_pass_rate"] = round(first_pass / len(active), 4)
                    telemetry["total_retries"] = sum(max(0, int(v.get("attempts", 1)) - 1) for v in active)
                    telemetry["total_escalations"] = sum(1 for v in active if v.get("escalated"))
                    telemetry["total_wall_seconds"] = round(sum(float(v.get("wall_seconds", 0.0)) for v in active), 2)
                dsd = data.get("dual_seed_diversity")
                if isinstance(dsd, dict) and isinstance(dsd.get("diversity_score"), (int, float)):
                    telemetry["dual_seed_diversity_score"] = float(dsd["diversity_score"])
        except Exception:
            pass

    if telemetry["dual_seed_diversity_score"] is None:
        sa = round_dir / "artifact_2b_seed_a.manifest.json"
        sb = round_dir / "artifact_2b_seed_b.manifest.json"
        if sa.exists() and sb.exists():
            try:
                div = sm_mod.compute_dual_seed_diversity(sa, sb)
                telemetry["dual_seed_diversity_score"] = div["diversity_score"]
            except Exception:
                pass
    return telemetry


def compare_rounds(spec_path: Path, round_dir_a: Path, round_dir_b: Path) -> dict[str, Any]:
    """Compare two completed runs (e.g. Neon+Pipeline vs Carbon) on T0 recall, diversity, retries, and latency."""
    spec = load_spec(spec_path)
    cutoff = str(spec["cutoff_date"])
    concepts = normalize_ground_truth_concepts(spec)
    min_hits = int(spec.get("min_concept_hits", spec.get("min_node_hits", 1)))

    def _grade_dir(rdir: Path) -> dict[str, Any]:
        extracted = _extract_surviving_corpus(rdir)
        corpus = extracted["corpus"]
        matched = [
            entry["concept"]
            for entry in concepts
            if any(re.search(rf"\b{re.escape(alias)}\b", corpus, re.IGNORECASE) for alias in entry["aliases"])
        ]
        tel = _extract_round_telemetry(rdir)
        return {
            "round_dir": str(rdir),
            "final_decision": extracted["final_decision"],
            "round_rejected": extracted["round_rejected"],
            "matched_concepts": matched,
            "concept_recall": round(len(matched) / len(concepts), 4) if concepts else 0.0,
            "rediscovered": (not extracted["round_rejected"]) and (len(matched) >= min_hits),
            "telemetry": tel,
        }

    ra = _grade_dir(round_dir_a.resolve())
    rb = _grade_dir(round_dir_b.resolve())
    return {
        "case_id": spec["case_id"],
        "cutoff_date": cutoff,
        "baseline": ra,
        "candidate": rb,
        "deltas": {
            "concept_recall_delta": round(rb["concept_recall"] - ra["concept_recall"], 4),
            "retries_delta": rb["telemetry"]["total_retries"] - ra["telemetry"]["total_retries"],
            "escalations_delta": rb["telemetry"]["total_escalations"] - ra["telemetry"]["total_escalations"],
            "wall_seconds_delta": round(rb["telemetry"]["total_wall_seconds"] - ra["telemetry"]["total_wall_seconds"], 2),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare, grade, or A/B compare low-token retrospective T0 discovery cases.")
    parser.add_argument("--spec", required=True, type=Path, help="Path to case_spec.json.")
    parser.add_argument("--round-num", type=int, default=99, help="Target round number (e.g., 99) for --prepare/--grade.")
    parser.add_argument("--study", type=str, default=None, help="Optional study slug under studies/<study>/ (defaults to legacy artifacts/).")
    grp = parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--prepare", action="store_true", help="Validate and stage cached T0 inputs into round directory.")
    grp.add_argument("--grade", action="store_true", help="Check T0 leak freedom and score surviving-model concept recall.")
    grp.add_argument("--compare", nargs=2, type=Path, metavar=("ROUND_DIR_A", "ROUND_DIR_B"), help="Compare two round directories on T0 recall, Dual-Seed diversity, retries, escalations, and wall time.")
    args = parser.parse_args(argv)

    if args.prepare:
        rep = prepare_case(args.spec, args.round_num, study=args.study)
    elif args.grade:
        rep = grade_case(args.spec, args.round_num, study=args.study)
    else:
        rep = compare_rounds(args.spec, args.compare[0], args.compare[1])
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
