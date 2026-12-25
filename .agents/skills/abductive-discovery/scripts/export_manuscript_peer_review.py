#!/usr/bin/env python3
"""
Zero-API Cross-Model Manuscript Peer Review Packet Exporter (Abductive Discovery Critic v1.7.1).

Packages an external-facing manuscript/preprint Markdown file (strictly blind to internal
discovery-round narratives and SDVAS reports) with a hostile Nature/JCI Reviewer #2 rubric
into `tmp/<study>/publication/cross_model_peer_review.md` so an independent frontier model
family (e.g., ChatGPT or Claude via web UI) can perform cross-model adversarial peer review
before Stage 8 Release Freeze at $0 extra API cost.

Usage:
  python export_manuscript_peer_review.py --manuscript studies/psoriasis_relapse/publication/manuscript_biorxiv.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import check_artifact


MANUSCRIPT_REVIEW_PROMPT_HEADER = """# EXTERNAL CROSS-MODEL ADVERSARIAL PEER REVIEW — STAGE 5.5 (REVIEWER #2)

> **Instructions for Independent Frontier Reviewer Model (Nature / JCI / Immunity Standard):**
> Act as a skeptical, deeply rigorous senior peer reviewer evaluating this preprint **prior to public submission**.
> Do **NOT** flatter the authors or assume the pipeline's prior checks were sufficient.
>
> Systematically attack and verify the manuscript across **all 7 axes**:
> 1. **Clinical & Endpoint Scope Fidelity:** Check whether clinical relapse claims match the exact endpoints (e.g., whole-body PASI/sPGA vs. spatial exact-site recurrence), responder subgroup denominators, and follow-up durations (e.g., 28 weeks vs. 1 year) of the cited trials.
> 2. **Inferential Restraint on Null / Inconclusive Findings:** Flag any wording ("refutes", "completely normalized", "fully clears", "proves absence") that overstates non-detection or lacks 95% confidence intervals / pre-specified equivalence margins.
> 3. **Study-Design Causal Boundaries:** Flag any across-study comparison treated as causal proof of a protocol effect (where a paired split-sample experiment would be required).
> 4. **Registration & Decision-Rule Integrity:** Verify that "pre-registered" applies strictly to analyses with archived lockfiles/registrations (not unregistered future proposals) and that proposed wet-lab decision rules never treat `p > 0.10` as proof of absence.
> 5. **Sample Provenance & Non-Overlap:** Check whether integrated GEO datasets could overlap with separately analyzed cohorts and demand a GSM-level non-overlap manifest if missing.
> 6. **Statistical, QC & Methodological Reproducibility:** Audit panel aggregation, one- vs. two-sided tests, permutation null construction, multiplicity handling, primary vs. secondary test hierarchy, ambient-RNA/doublet handling, and foundational methodology citations (e.g., Lipsitch et al. 2010).
> 7. **Presentation, Citation Hygiene & Venue Readiness:** Check arithmetic consistency, future publication dates vs. online-ahead-of-print dates, figure/table legibility, AI-disclosure & independent-researcher preprint policies, and archive completeness.
>
> **Required Output Format:**
> - **Overall Verdict:** `ACCEPT` | `MINOR REVISION` | `MAJOR REVISION` | `REJECT`
> - **1. What Checks Out** (exact arithmetic & structural reconciliation)
> - **2. Major Concerns (`REV-MAJ-###`)** (blocking scientific/logical issues with exact quotes and suggested rewrites)
> - **3. Minor Concerns & Reproducibility Clarifications (`REV-MIN-###`)**
> - **4. Priority Revision Order Before Submission**

---

"""


def export_manuscript_review_packet(manuscript_path: Path, out_path: Path | None = None) -> dict:
    manuscript_path = manuscript_path.resolve()
    if not manuscript_path.exists():
        raise FileNotFoundError(f"Missing manuscript file: {manuscript_path}")

    val = check_artifact.validate_artifact("external_manuscript", manuscript_path, round_dir=manuscript_path.parent)
    ms_text = manuscript_path.read_text(encoding="utf-8", errors="replace").strip()

    if out_path is None:
        # Infer studies/<study>/publication/... -> tmp/<study>/publication/cross_model_peer_review.md
        parts = manuscript_path.parts
        if "studies" in parts:
            idx = parts.index("studies")
            repo_root = Path(*parts[:idx])
            study_name = parts[idx + 1] if idx + 1 < len(parts) else "default"
            out_path = repo_root / "tmp" / study_name / "publication" / "cross_model_peer_review.md"
        else:
            out_path = manuscript_path.parent / "cross_model_peer_review.md"
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Optionally append archive inventory summary (strictly public Zenodo README, never internal SDVAS/round drafts)
    readme_note = ""
    zenodo_readme = manuscript_path.parent / "zenodo_bundle" / "README.md"
    if zenodo_readme.exists():
        readme_note = (
            "\n\n---\n\n## Companion Public Archive README (`zenodo_bundle/README.md`)\n\n"
            + zenodo_readme.read_text(encoding="utf-8", errors="replace").strip()
        )

    out_path.write_text(MANUSCRIPT_REVIEW_PROMPT_HEADER + ms_text + readme_note + "\n", encoding="utf-8")
    return {
        "manuscript": str(manuscript_path),
        "out_path": str(out_path),
        "external_manuscript_gate_passed": val["passed"],
        "external_manuscript_errors": val["error_count"],
        "external_manuscript_warnings": val["warning_count"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export blinded cross-model manuscript peer review packet.")
    parser.add_argument("--manuscript", required=True, type=Path, help="Path to external manuscript Markdown file.")
    parser.add_argument("--out", type=Path, default=None, help="Output Markdown packet path.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    report = export_manuscript_review_packet(args.manuscript, out_path=args.out)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[OK] Cross-model peer-review packet written: {report['out_path']}")
        print(
            f"     Pre-flight external_manuscript gate: passed={report['external_manuscript_gate_passed']} "
            f"(errors={report['external_manuscript_errors']}, warnings={report['external_manuscript_warnings']})"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
