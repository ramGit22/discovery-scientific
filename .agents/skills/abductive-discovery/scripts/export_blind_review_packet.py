#!/usr/bin/env python3
"""
Zero-API Cross-Model Blind Review Packet Exporter for Abductive Discovery Critic v1.7.

Generates two strictly isolated Markdown review bundles in `tmp/<study>/round_<n>/cross_model_review/`
(or legacy `tmp/round_<n>/cross_model_review/`):
  1. `step1_blinded_evidence_only.md`: Contains ONLY verified `artifact_1.md` (+ `artifact_1_addendum.md`
     if present) and a blind Stage 2A adversarial prompt. Physically verified by `check_artifact.py`
     to contain zero hypothesis/novelty leakage before export.
  2. `step2_adversarial_tournament.md`: Packages `artifact_2a*.md` + `artifact_2b*.md` with the
     6-Point Biological Reality Audit, 5R Genetic Triangulation, and Wildcard White-Space Protection
     rubric so an independent frontier model family (via free web UI) can critique hypotheses without
     extra paid API subscriptions.

Usage:
  python export_blind_review_packet.py --round-dir studies/<study>/artifacts/round_2 [--out-dir tmp/<study>/round_2/cross_model_review]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import check_artifact


STEP1_PROMPT_HEADER = """# EXTERNAL CROSS-MODEL BLINDED REVIEW — STEP 1 (STAGE 2A: EVIDENCE ONLY)

> **Instructions for Independent Frontier Reviewer Model:**
> Read ONLY the neutral evidence inventory below. Do **NOT** assume any favored mechanism.
> 1. State what the combined `[S#]` evidence strictly supports vs. leaves unresolved.
> 2. Formulate the **simplest non-novel explanation** (assay artifact, dilution, clearance/PK limit, or canonical biology).
> 3. Identify 2–3 disconfirming checks or missing controls you would demand before accepting any new biological mechanism.
> 4. State whether a novel hypothesis is warranted at all.

---

"""

STEP2_PROMPT_HEADER = """# EXTERNAL CROSS-MODEL ADVERSARIAL REVIEW — STEP 2 (STAGE 2B: HYPOTHESIS TOURNAMENT & REALITY AUDIT)

> **Instructions for Independent Frontier Reviewer Model (Non-Negotiable Epistemic Rules):**
> Now unlock the candidate hypothesis dossier(s) below and compare them head-to-head against your Step 1 simplest non-novel explanation:
> 1. **Zero Fabrication & Honest-Gap Rule:** Never invent or recall from memory any PMID, DOI, NCT ID, fold change, p-value, or kinetic constant. Mark unknown items `UNVERIFIED` or `MISSING`.
> 2. **Concrete Causal DAG:** Draw the concrete cohort DAG (`Exposure X -> Mediator M -> Outcome Y`), naming cohort confounders (`C`) and selection colliders (`S`).
> 3. **6-Point Biological Reality Sanity Audit + 5R Human Genetic Triangulation:** Verify compartment topology, human tissue expression, concentration/affinity scale with physical units, timescale match, human-vs-mouse orthology, prior-art/toxicity, and human genetic direction-of-effect.
> 4. **Wildcard White-Space Protection (`Hard Violation` vs. `Unmeasured White Space`):** Classify every fragile assumption strictly as `Hard Violation` (falsified by physics, human genetics, or replicated negative data -> prune) vs. `Unmeasured White Space` (zero prior publications or never tested in the relevant compartment -> **DO NOT PRUNE**; preserve as a high-novelty discovery target).
> 5. **Absence of Evidence != Evidence of Absence (`PARK` vs. `REJECT`):** Never recommend `REJECT` merely because public datasets are underpowered, confounded, or missing the target compartment—recommend `PARK` (`NOT FALSIFIED — Untested with Available Data`) routed to a decisive wet-lab test instead. Reserve `REJECT` strictly for verified `Hard Violations` or valid falsifications.
> 6. **Non-Averaged Two-Block Assessment & Minimal Viable Repair:** Evaluate rigor/feasibility separately from mechanistic novelty/upside (never average them into one composite score), propose a Minimal Viable Repair for any wounded candidate, and issue your survival verdict.

---

"""


def export_packets(round_dir: Path, out_dir: Path | None = None) -> dict:
    round_dir = round_dir.resolve()
    a1_path = round_dir / "artifact_1.md"
    if not a1_path.exists():
        raise FileNotFoundError(f"Missing `{a1_path}`.")

    # Hard physical blinding check: refuse to export Step 1 if artifact_1.md fails blinding validation
    val_a1 = check_artifact.validate_artifact("artifact_1", a1_path, round_dir=round_dir)
    if not val_a1["passed"]:
        codes = ", ".join(e["code"] for e in val_a1["errors"])
        raise ValueError(f"`artifact_1.md` failed blinding/integrity gate ({codes}); refusing to export tainted packet.")

    if out_dir is None:
        study_or_ws = round_dir.parents[1]
        if study_or_ws.parent.name == "studies":
            repo_root = study_or_ws.parent.parent
            out_dir = repo_root / "tmp" / study_or_ws.name / round_dir.name / "cross_model_review"
        else:
            out_dir = study_or_ws / "tmp" / round_dir.name / "cross_model_review"
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    a1_text = a1_path.read_text(encoding="utf-8", errors="replace").strip()
    addendum_path = round_dir / "artifact_1_addendum.md"
    if addendum_path.exists():
        a1_text += "\n\n---\n\n" + addendum_path.read_text(encoding="utf-8", errors="replace").strip()

    step1_file = out_dir / "step1_blinded_evidence_only.md"
    step1_file.write_text(STEP1_PROMPT_HEADER + a1_text + "\n", encoding="utf-8")

    hyp_files = sorted(list(round_dir.glob("artifact_2a*.md")) + list(round_dir.glob("artifact_2b*.md")))
    step2_file: Path | None = None
    if hyp_files:
        chunks = [STEP2_PROMPT_HEADER]
        for hf in hyp_files:
            chunks.append(f"## Dossier File: `{hf.name}`\n\n" + hf.read_text(encoding="utf-8", errors="replace").strip())
        step2_file = out_dir / "step2_adversarial_tournament.md"
        step2_file.write_text("\n\n---\n\n".join(chunks) + "\n", encoding="utf-8")

    return {
        "round_dir": str(round_dir),
        "out_dir": str(out_dir),
        "step1_blinded_packet": str(step1_file),
        "step2_tournament_packet": str(step2_file) if step2_file else None,
        "hypothesis_files_bundled": [p.name for p in hyp_files],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export blinded cross-model review packets for external sanity checks.")
    parser.add_argument("--round-dir", required=True, type=Path, help="Path to round directory (e.g., studies/<study>/artifacts/round_2 or artifacts/round_2).")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory (defaults to tmp/<study>/round_<n>/cross_model_review or tmp/round_<n>/cross_model_review).")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    args = parser.parse_args(argv)

    report = export_packets(args.round_dir, out_dir=args.out_dir)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[OK] Step 1 (Blinded Evidence): {report['step1_blinded_packet']}")
        if report["step2_tournament_packet"]:
            print(f"[OK] Step 2 (Tournament Audit): {report['step2_tournament_packet']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
