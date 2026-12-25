#!/usr/bin/env python3
"""
Deterministic Framework Qualification Harness (`Q0 -> Q2` Gate Layer)
for Abductive Discovery Critic v1.7 & SDVAS v2.2.1.

Executes all 30 prespecified positive defect fixtures (`T01`–`T30`) and 6 clean negative controls
(`NC1`–`NC6`) from `benchmarks/sdvas_t01_t30_manifest.json` in <2 seconds with ZERO LLM token cost.

Computes:
  - Sensitivity / Recall across `T01`–`T30` (`TP / 30`)
  - Specificity across `NC1`–`NC6` (`TN / 6`)
  - False-Pass Rate (`FN / 30`) and False-Positive Rate (`FP / 6`)

Outputs:
  - `benchmarks/qualification_report.json`
  - `benchmarks/QUALIFICATION_SUMMARY.md`

Usage:
  python benchmarks/run_qualification_suite.py [--strict] [--no-write]
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Callable

WORKSPACE = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = WORKSPACE / ".agents" / "skills" / "abductive-discovery" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_artifact as ca  # noqa: E402
import render_external_doc as red  # noqa: E402
import schema_models as sm_mod  # noqa: E402
import test_check_artifact as tca  # noqa: E402


VALID_SDVAS_REPORT = """# SDVAS v2.2.1 SCIENTIFIC AUDIT REPORT

## 1. Executive Verdict
FINAL DOCUMENT VERDICT = PASS at declared level
M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE
FRAMEWORK QUALIFICATION = Q2 — Benchmark-tested (deterministic gate layer)

| Component | Target | Achieved | Status |
| :--- | :--- | :--- | :--- |
| Document structure & math | A1 | A1 | Completed |
| External citations | A2 | A2 | Completed |
| Pilot scRNA reanalysis | A3 | A3 | Completed |
| Wet-lab corroboration | A4 | N/A | Not required for this release scope |

## 2. Document Classification and Audit Plan
Document class: Protocol / proposal (Mode 6 + M9). Included: M2, M4, M5, M7, M9; Excluded: M3 (mechanistic target validation, not PK formulation), M6 (not a systematic review), M8 (no simulation model).

## 3. Instruction Compliance (M10)
| INS ID | Instruction | Status |
| :--- | :--- | :--- |
| INS-001 | Verify all numbers against grade_test1_results.json | Completed |

## 4. Coverage and Inspection Inventory
Inspected target proposal (lines 1-95) and grade_test1_results.json completely.

## 5. Claim-Level Evidence Ledger
| CLM ID | Claim | SRC ID | Evidence | Status |
| :--- | :--- | :--- | :--- | :--- |
| CLM-001 | VTCN1 exploratory drop disclosed with caveats | SRC-001 | E1 | Verified — raw-data/code reproduction |

## 6. Numerical and Statistical Findings
| CALC ID | Variable | Output | Status |
| :--- | :--- | :--- | :--- |
| CALC-001 | Combined QC cells | 51,930 + 62,060 = 113,990 | Verified |

## 7. Methods and Specialist Modules
M9 Hypothesis Paper Rule satisfied; pathology human referral noted for IHC scoring.

## 8. Data and Code Reproducibility
A3 completed via grade_test1.py and grade_test1_results.json.

## 9. Independent Reconstruction and Adversarial Review
Distinct recalculation performed; same-model AI review is explicitly NOT A4 human corroboration.

## 10. Issue and Discrepancy Register
| ISS ID | Severity | Finding | Status |
| :--- | :--- | :--- | :--- |
| ISS-001 | Minor | Rounded p=0.0018 vs 0.00182 | Closed |

## 11. Required Corrections
None — all mandatory criteria met.

## 12. Future Development Register
Optional: add power curve plot for Stage 2 organ culture.

## 13. Limitations, Deviations and Human-Review Gates
DEV-001: Wet-lab IHC staining awaits pathology lab execution.

## 14. Final Decision and Stopping Declaration
Stopping Declaration: The defined acceptance criteria for this release have been met. No unresolved critical or major defects affecting the declared scope remain. Optional future enhancements are recorded separately and do not prevent release. This version is frozen unless a defined reopening trigger occurs.

## 15. Audit Manifest and Framework Qualification
SDVAS v2.2.1; FRAMEWORK QUALIFICATION = Q2 — Benchmark-tested (deterministic gate layer).

### SDVAS Audit Self-Check Footer
- Target version, scope, and exact inspected coverage recorded without blanket unverified claims? Yes
- A0-A4 assigned per component without self-awarding A3 or A4, and Q0-Q3 reported separately? Yes
- FINAL DOCUMENT VERDICT and M10 INSTRUCTION COMPLIANCE reported separately and fail-closed? Yes
- Zero false-certification wording (guaranteed accurate, scientifically certified, fully proven)? Yes
- Any rule skipped or compressed? None
"""


def _stage_proposal_env(rd: Path, feasible: bool = True) -> str:
    local_paper = rd / "pmc11189182.txt"
    local_paper.write_text("full text content", encoding="utf-8")
    citations = {
        "round": 2,
        "citations": [
            {
                "id": "PMID 42311104",
                "exact_title": "Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence.",
                "authors_short": "Kim et al.",
                "journal": "J Invest Dermatol",
                "year": 2026,
                "access_state": "Abstract Only",
                "local_path": None,
            },
            {
                "id": "PMC11189182",
                "exact_title": "Transcriptomic profiling of human hair follicles identifies novel immune-regulatory pathways.",
                "authors_short": "Pye et al.",
                "journal": "PLoS One",
                "year": 2024,
                "access_state": "Retrieved Local Full Text",
                "local_path": str(local_paper),
            },
            {
                "id": "PMC11942993",
                "exact_title": "Baricitinib improves beard hair regrowth in adults with severe alopecia areata.",
                "authors_short": "King et al.",
                "journal": "J Am Acad Dermatol",
                "year": 2025,
                "access_state": "Retrieved Live OA (not archived locally)",
                "local_path": None,
            },
        ],
    }
    results_json = {
        "summary_manifest": {
            "cohorts": {
                "GSE212447": {"total_qc_cells": 62060, "n_samples": 10},
                "GSE316832": {"total_qc_cells": 51930, "n_samples": 30},
            },
            "combined_qc_cells": 113990,
            "disqualifying_caveats": ["GSE212447 housekeeping Spearman |r|=0.3319 >= 0.30"],
        }
    }
    feas_json = {
        "power_mde": {"stage1_n_per_group": 15, "alpha_bonf": 0.0167, "mde_sd_80pct": 1.25},
        "tissue_budget": {
            "required_follicles_per_donor": 28 if feasible else 108,
            "max_single_donor_yield": 48,
            "feasible": feasible,
        },
        "decision_partition": {
            "states": ["GO", "INDETERMINATE", "KILL"],
            "dead_zones": 0,
            "branches": {
                "Branch A (VTCN1)": {"GO": ">=30% loss", "INDETERMINATE": "10% to <30% loss", "KILL": "<10% loss"}
            },
        },
    }
    (rd / "citations.json").write_text(json.dumps(citations), encoding="utf-8")
    (rd / "grade_test1_results.json").write_text(json.dumps(results_json), encoding="utf-8")
    (rd / "pilot_feasibility.json").write_text(json.dumps(feas_json), encoding="utf-8")

    return """# Wet-Lab Pilot Proposal

## 1. Rationale & Exploratory Screen
Round 2 scRNA-seq across GSE316832 (51,930 QC cells) and GSE212447 (62,060 QC cells; combined 113,990 QC cells) was ruled `INVALID / QC FAILED` (including failed housekeeping Spearman |r| = 0.3319 >= 0.30 in GSE212447). Supporting context includes PMID 42311104 [abstract], PMC11189182, and PMC11942993 (Retrieved Live OA).

## 2. Stage 1 FFPE RNAscope/IF & Feasibility
Calibrated 80% power MDE is 1.25 SD at alpha=0.0167; clinical inclusion requires a 4-week topical and 12-week systemic JAKi/steroid washout under IRB-approved Helsinki protocols.
- **GO**: Verified bulb expression and >=30% downregulation (FDR < 0.05).
- **INDETERMINATE / EXPAND**: Mid-range signal requiring donor expansion.
- **KILL**: Target absent from anagen bulb (<15%) or <10% loss.

## 5. Verified References
1. Kim et al. (2026). Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence. J Invest Dermatol. PMID 42311104. [Abstract Only]
2. Pye et al. (2024). Transcriptomic profiling of human hair follicles identifies novel immune-regulatory pathways. PLoS One. PMC11189182. [Retrieved Local Full Text]
3. King et al. (2025). Baricitinib improves beard hair regrowth in adults with severe alopecia areata. J Am Acad Dermatol. PMC11942993. [Retrieved Live OA (not archived locally)]
4. GEO datasets: GSE316832 and GSE212447.
"""


def _build_positive_runners() -> dict[str, Callable[[Path], set[str]]]:
    def run_ca(rd: Path, stage: str, fname: str, content: str, **kwargs) -> set[str]:
        p = rd / fname
        p.write_text(content, encoding="utf-8")
        res = ca.validate_artifact(stage, p, round_dir=rd, **kwargs)
        return {e["code"] for e in res["errors"]}

    return {
        "T01": lambda rd: (
            (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8"),
            _stage_proposal_env(rd),
            run_ca(rd, "artifact_4_grade", "a4.md", tca.VALID_ARTIFACT_4 + "\nGSE212447 had 62,058 QC cells.\n"),
        )[-1],
        "T02": lambda rd: (
            prop := _stage_proposal_env(rd).replace("62,060 QC cells", "62,055 QC cells"),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T03": lambda rd: (
            prop := _stage_proposal_env(rd).replace("`INVALID / QC FAILED` (including failed housekeeping Spearman |r| = 0.3319 >= 0.30 in GSE212447)", "exploratory screen"),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T04": lambda rd: (
            prop := _stage_proposal_env(rd, feasible=False),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T05": lambda rd: (
            prop := _stage_proposal_env(rd).replace("Calibrated 80% power MDE is 1.25 SD at alpha=0.0167; ", ""),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T06": lambda rd: (
            prop := _stage_proposal_env(rd).replace("- **INDETERMINATE / EXPAND**: Mid-range signal requiring donor expansion.\n", ""),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T07": lambda rd: (
            mpath := rd / "artifact_1.manifest.json",
            mpath.write_text(
                json.dumps(
                    {
                        "contains_hypotheses": False,
                        "sources": [
                            {"id": "[S1]", "identifier": "PMID:1", "year": 2024, "category": "failed_null", "evidence_state": "Retrieved", "verbatim_quote": "a"},
                            {"id": "[S1]", "identifier": "PMID:2", "year": 2024, "category": "failed_null", "evidence_state": "Retrieved", "verbatim_quote": "b"},
                            {"id": "[S3]", "identifier": "PMID:3", "year": 2024, "category": "outlier_resilience", "evidence_state": "Retrieved", "verbatim_quote": "c"},
                            {"id": "[S4]", "identifier": "PMID:4", "year": 2024, "category": "orthogonal", "evidence_state": "Analysed", "verbatim_quote": "d"},
                            {"id": "[S5]", "identifier": "PMID:5", "year": 2024, "category": "standard", "evidence_state": "Inspected", "verbatim_quote": "e"},
                        ],
                    }
                ),
                encoding="utf-8",
            ),
            {i.code for i in sm_mod.validate_artifact1_manifest(mpath)},
        )[-1],
        "T08": lambda rd: run_ca(
            rd, "audit_turn1", "aud.md", tca.VALID_AUDIT_TURN1.replace("https://pubmed.ncbi.nlm.nih.gov/38000001/", "N/A")
        ),
        "T09": lambda rd: (
            prop := _stage_proposal_env(rd).replace(
                "Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence.",
                "Particulate matter exposure causes alopecia areata in vitro.",
            ),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T10": lambda rd: (
            prop := _stage_proposal_env(rd).replace(
                "Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence.",
                "Long-term particulate matter exposure and risk of alopecia areata...",
            ),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T11": lambda rd: (
            (rd / "audit_turn1.md").write_text(tca.VALID_AUDIT_TURN1, encoding="utf-8"),
            run_ca(rd, "validation_part1", "vp1.md", tca.VALID_VALIDATION_PART1 + "\nPrimary proof rests on [S3].\n"),
        )[-1],
        "T12": lambda rd: run_ca(rd, "artifact_1", "a1.md", tca.VALID_ARTIFACT_1, cutoff_date="2023-12-31"),
        "T13": lambda rd: (
            prop := _stage_proposal_env(rd).replace("PMC11942993 (Retrieved Live OA)", "PMC11942993 (archived locally)"),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T14": lambda rd: (
            (rd / "artifact_1.md").write_text(tca.VALID_ARTIFACT_1.replace("Retrieved", "Inspected"), encoding="utf-8"),
            run_ca(rd, "validation_part2", "vp2.md", tca.VALID_VALIDATION_PART2),
        )[-1],
        "T15": lambda rd: run_ca(
            rd,
            "artifact_2b",
            "a2b.md",
            tca.VALID_ARTIFACT_2B.replace(
                "Reaction-diffusion retention length L = sqrt(D * tau) >= 120 um when ECM stiffness E > 15 kPa and ligand concentration C_free = 25 nM",
                "Sticky sponge metaphor without math or units",
            ),
        ),
        "T16": lambda rd: (
            (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8"),
            run_ca(rd, "artifact_4_grade", "a4.md", tca.VALID_ARTIFACT_4.replace("VALIDITY GATE = PASS", "VALIDITY GATE = FAIL")),
        )[-1],
        "T17": lambda rd: run_ca(
            rd,
            "target_problem",
            "tp.md",
            tca.VALID_TARGET_PROBLEM.replace(
                "Why do 40% of human responders relapse within 12 weeks of IL-23 withdrawal while others sustain remission?",
                "Does LOXL2 matrix stiffening drive relapse after IL-23 withdrawal?",
            ),
        ),
        "T18": lambda rd: run_ca(rd, "validation_part2", "vp2.md", tca.VALID_VALIDATION_PART2 + "\nOverall Score: 21/27\n"),
        "T19": lambda rd: run_ca(rd, "artifact_1", "a1.md", tca.VALID_ARTIFACT_1 + "\n## Leading Candidate Hypothesis\nLeaked!\n"),
        "T20": lambda rd: run_ca(rd, "critique_2a", "c2a.md", tca.VALID_CRITIQUE_2A + "\nArtifact 2B Wildcard Seat is wrong.\n"),
        "T21": lambda rd: (
            (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8"),
            run_ca(
                rd,
                "artifact_4_grade",
                "a4.md",
                tca.VALID_ARTIFACT_4.replace(
                    "| Model 1 | COL1A1 | gse200100_paired.tsv | +1.05 | +1.05 | padj=0.012 | log2FC > 0.75, padj < 0.05 | PASS |\n",
                    "",
                ),
            ),
        )[-1],
        "T22": lambda rd: (
            sm_path := rd / "validation_scorecard.manifest.json",
            sm_path.write_text(
                json.dumps(
                    {
                        "block_a": {
                            "dim1_evidence_quality": 2,
                            "dim2_reproducibility": 2,
                            "dim5_formal_causal_support": 1,
                            "dim8_safety_selectivity_margins": 2,
                        },
                        "block_b": {
                            "dim3_novelty_profile": 3,
                            "dim4_explanatory_discriminating_power": 2,
                            "dim6_feasibility_of_falsification": 3,
                            "dim7_biophysical_translational_viability": 2,
                            "dim9_expected_information_gain": 3,
                        },
                        "primary_support_ids": ["[S1]"],
                        "final_decision": "PARK",
                        "handoff_file": "parked_lead.md",
                    }
                ),
                encoding="utf-8",
            ),
            run_ca(rd, "validation_part2", "vp2.md", tca.VALID_VALIDATION_PART2),
        )[-1],
        "T23": lambda rd: run_ca(
            rd,
            "critique_part2",
            "cp2.md",
            tca.VALID_CRITIQUE_PART2.replace(
                "| Human Orthology & Conservation | 94% human-mouse ortholog identity | Demonstrated |\n",
                "",
            ),
        ),
        "T24": lambda rd: (
            prop := _stage_proposal_env(rd).replace("Supporting context includes", "Supporting context includes PMID 99999999 and"),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T25": lambda rd: (
            _stage_proposal_env(rd),
            errs := red.render_template("Missing citation {{CITE_INLINE:PMID 00000000}}", rd, strict=True)[1],
            {"RENDER_STRICT_MISSING_KEY"} if errs else set(),
        )[-1],
        "T26": lambda rd: run_ca(
            rd,
            "sdvas_audit",
            "sdvas.md",
            VALID_SDVAS_REPORT.replace("| ISS-001 | Minor | Rounded p=0.0018 vs 0.00182 | Closed |", "| ISS-001 | Major | Wrong denominator | Open |"),
        ),
        "T27": lambda rd: (
            cm_path := rd / "critique_verdict.manifest.json",
            cm_path.write_text(
                json.dumps(
                    {
                        "dag": {"exposure_X": "X", "mediator_M": "M", "outcome_Y": "Y", "confounders_C": ["Age"], "colliders_S": ["None identified"]},
                        "reality_audit": {k: "Supported Extrapolation" for k in sm_mod.MANDATORY_REALITY_KEYS},
                        "models": {
                            "model_1": {"name": "M1", "survives": True, "has_hard_violation": False},
                            "model_2_null": {"name": "M2"},
                            "model_3_wildcard": {"name": "M3", "survives": False, "has_hard_violation": False, "is_white_space": True},
                        },
                    }
                ),
                encoding="utf-8",
            ),
            {i.code for i in sm_mod.validate_critique_manifest(cm_path)},
        )[-1],
        "T28": lambda rd: (
            prop := _stage_proposal_env(rd).replace("clinical inclusion requires a 4-week topical and 12-week systemic JAKi/steroid washout under IRB-approved Helsinki protocols.", "archived blocks will be stained."),
            run_ca(rd, "external_proposal", "prop.md", prop),
        )[-1],
        "T29": lambda rd: (
            bad_rej := tca.VALID_VALIDATION_PART2.split("# ADVANCE EXECUTION BRIEF")[0].replace(
                "2. Final Scientific Decision: Advance", "2. Final Scientific Decision: Reject"
            )
            + "\n# CLOSURE & POST-MORTEM RECORD\nRejected because Test #1 was INVALID / QC FAILED and underpowered.\n### Turn 2B Self-Audit Footer"
            + tca.VALID_VALIDATION_PART2.split("### Turn 2B Self-Audit Footer")[1],
            run_ca(rd, "validation_part2", "vp2_rej.md", bad_rej),
        )[-1],
        "T30": lambda rd: run_ca(
            rd,
            "sdvas_audit",
            "sdvas.md",
            VALID_SDVAS_REPORT + "\nThis document is scientifically certified and guaranteed accurate.\n",
        ),
        "T31": lambda rd: (
            (rd / "biophysics_check.py").write_text("import sys\nsys.exit(1)\n", encoding="utf-8"),
            run_ca(
                rd,
                "artifact_2b",
                "artifact_2b.md",
                tca.VALID_ARTIFACT_2B.replace(
                    "Reaction-diffusion retention length L = sqrt(D * tau) >= 120 um when ECM stiffness E > 15 kPa and ligand concentration C_free = 25 nM (FREE PARAMETER verified via biophysics_check.py).",
                    "Observed a 50% drop in A/B ratio during tissue stress.",
                ),
            ),
        )[-1],
        "T32": lambda rd: (
            _sa := {
                "schema_version": "1.8",
                "active_lens": "Seed A",
                "leading_hypothesis": {
                    "name": "ECM Trap",
                    "exposure_X": "Withdrawal",
                    "mediator_M": "Dermal LOXL2 matrix stiffening",
                    "outcome_Y": "Relapse",
                    "target_genes_or_nodes": ["LOXL2", "COMP", "COL1A1"],
                },
                "bridge_b": {"equation": "L = sqrt(D * tau) >= 120 um", "variables_with_units": ["L=120 um"]},
                "wildcard_proposal": {"name": "W1", "mediator_M": "Percolation", "is_quarantined": True, "falsifiable_prediction": "P"},
                "cited_source_ids": ["[S1]"],
            },
            (rd / "artifact_2b_seed_a.manifest.json").write_text(json.dumps(_sa), encoding="utf-8"),
            (rd / "artifact_2b_seed_b.manifest.json").write_text(json.dumps({**_sa, "active_lens": "Seed B"}), encoding="utf-8"),
            run_ca(rd, "artifact_2b", "artifact_2b_seed_b.md", tca.VALID_ARTIFACT_2B),
        )[-1],
        "T33": lambda rd: (
            (rd / "critique_verdict.manifest.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.8",
                        "dag": {"exposure_X": "X", "mediator_M": "M", "outcome_Y": "Y", "confounders_C": ["Age"], "colliders_S": ["None identified"]},
                        "reality_audit": {k: "Demonstrated" for k in sm_mod.MANDATORY_REALITY_KEYS},
                        "models": {
                            "model_1": {"name": "M1", "survives": True, "has_hard_violation": False},
                            "model_2_null": {"name": "M2"},
                            "model_3_wildcard": {"name": "M3", "survives": True, "has_hard_violation": False, "is_white_space": True},
                        },
                    }
                ),
                encoding="utf-8",
            ),
            run_ca(rd, "critique_part2", "critique_part2.md", tca.VALID_CRITIQUE_PART2),
        )[-1],
        "T34": lambda rd: (
            (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8"),
            (rd / "test1_feasibility_probe.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.8",
                        "blinded_no_contrast_computed": True,
                        "overall_status": "INFEASIBLE_RECOMMEND_PARK",
                        "candidates": [
                            {"accession": "GSE200100", "modality": "geo_transcriptomics", "verdict": "COMPARTMENT_BLIND", "feasible_for_lock": False},
                            {"accession": "GSE200200", "modality": "geo_transcriptomics", "verdict": "UNDERPOWERED_OR_SPARSE", "feasible_for_lock": False},
                        ],
                    }
                ),
                encoding="utf-8",
            ),
            run_ca(rd, "validation_part2", "vp2.md", tca.VALID_VALIDATION_PART2),
        )[-1],
        "T35": lambda rd: (
            (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8"),
            (rd / "test1_feasibility_probe.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.8",
                        "blinded_no_contrast_computed": True,
                        "candidates": [
                            {"accession": "GSE200100", "verdict": "FEASIBLE", "feasible_for_lock": True, "log2fc": 1.85, "p_value": 0.002}
                        ],
                    }
                ),
                encoding="utf-8",
            ),
            run_ca(rd, "validation_part2", "vp2.md", tca.VALID_VALIDATION_PART2),
        )[-1],
        "T36": lambda rd: (
            (rd / "critique_2a.manifest.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.8",
                        "blind_to_hypotheses": True,
                        "simplest_non_novel_explanation": "PK washout",
                        "disconfirmations": [
                            {"id": "[C1]", "identifier": "PMID:39111111", "year": 2025, "evidence_state": "Inspected", "summary": "Post-T0 trial."},
                            {"id": "[C2]", "identifier": "PMID:35000001", "year": 2022, "evidence_state": "Inspected", "summary": "Pre-T0 study."},
                        ],
                    }
                ),
                encoding="utf-8",
            ),
            run_ca(
                rd,
                "critique_2a",
                "critique_2a.md",
                tca.VALID_CRITIQUE_2A.replace("2025", "2022").replace("2026", "2023"),
                cutoff_date="2023-12-31",
            ),
        )[-1],
    }


def _build_negative_runners() -> dict[str, Callable[[Path], list[str]]]:
    def check_nc1(rd: Path) -> list[str]:
        (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8")
        errs: list[str] = []
        for stage, fname, body in [
            ("target_problem", "target_problem.md", tca.VALID_TARGET_PROBLEM),
            ("artifact_1", "artifact_1.md", tca.VALID_ARTIFACT_1),
            ("artifact_2a", "artifact_2a.md", tca.VALID_ARTIFACT_2A),
            ("artifact_2b", "artifact_2b.md", tca.VALID_ARTIFACT_2B),
            ("critique_2a", "critique_2a.md", tca.VALID_CRITIQUE_2A),
            ("critique_part1", "critique_part1.md", tca.VALID_CRITIQUE_PART1),
            ("critique_part2", "critique_part2.md", tca.VALID_CRITIQUE_PART2),
            ("audit_turn1", "audit_turn1.md", tca.VALID_AUDIT_TURN1),
            ("validation_part1", "validation_part1.md", tca.VALID_VALIDATION_PART1),
            ("validation_part2", "validation_part2.md", tca.VALID_VALIDATION_PART2),
            ("artifact_4_grade", "artifact_4_grade.md", tca.VALID_ARTIFACT_4),
        ]:
            p = rd / fname
            p.write_text(body, encoding="utf-8")
            res = ca.validate_artifact(stage, p, round_dir=rd)
            if not res["passed"]:
                errs.extend(f"{stage}:{e['code']}" for e in res["errors"])
        return errs

    def check_nc2(rd: Path) -> list[str]:
        (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8")
        _stage_proposal_env(rd)
        p = rd / "artifact_4_grade.md"
        p.write_text(tca.VALID_ARTIFACT_4 + "\nGSE212447 had 62,060 QC cells (combined 113,990 QC cells).\n", encoding="utf-8")
        res = ca.validate_artifact("artifact_4_grade", p, round_dir=rd)
        return [e["code"] for e in res["errors"]]

    def check_nc3(rd: Path) -> list[str]:
        p_md = rd / "artifact_1.md"
        p_md.write_text(tca.VALID_ARTIFACT_1, encoding="utf-8")
        md_ids = sorted(set(ca.re.findall(r"\[S\d+\]", tca.VALID_ARTIFACT_1)))
        cats = ["failed_null", "failed_null", "outlier_resilience", "orthogonal", "standard", "standard", "standard", "standard"]
        manifest = {
            "schema_version": "1.7",
            "contains_hypotheses": False,
            "sources": [
                {
                    "id": sid,
                    "identifier": f"PMID:3800000{i+1}",
                    "year": 2024,
                    "category": cats[i],
                    "evidence_state": "Retrieved",
                    "verbatim_quote": "Short verified excerpt within twenty five word limit.",
                }
                for i, sid in enumerate(md_ids)
            ],
        }
        (rd / "artifact_1.manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        res = ca.validate_artifact("artifact_1", p_md, round_dir=rd, require_manifest=True)
        return [e["code"] for e in res["errors"]]

    def check_nc4(rd: Path) -> list[str]:
        prop = _stage_proposal_env(rd)
        p_prop = rd / "prop_ok.md"
        p_prop.write_text(prop, encoding="utf-8")
        p_park = rd / "vp2_park.md"
        p_park.write_text(tca.VALIDATION_PART2_PARK, encoding="utf-8")
        r1 = ca.validate_artifact("external_proposal", p_prop, round_dir=rd)
        r2 = ca.validate_artifact("validation_part2", p_park, round_dir=rd)
        return [e["code"] for e in r1["errors"] + r2["errors"]]

    def check_nc5(rd: Path) -> list[str]:
        _stage_proposal_env(rd)
        rendered, errs = red.render_template(
            "Inline: {{CITE_INLINE:PMID 42311104}} | Total: {{QC:COMBINED.total_qc_cells}}",
            rd,
            strict=True,
        )
        if "[abstract]" not in rendered or "113,990" not in rendered:
            errs.append("RENDER_OUTPUT_MISMATCH")
        return errs

    def check_nc6(rd: Path) -> list[str]:
        p = rd / "sdvas_ok.md"
        p.write_text(VALID_SDVAS_REPORT, encoding="utf-8")
        res = ca.validate_artifact("sdvas_audit", p, round_dir=rd)
        return [e["code"] for e in res["errors"]]

    def check_nc7(rd: Path) -> list[str]:
        errs: list[str] = []
        (rd / "biophysics_check_seed_a.py").write_text("print('L = 120 um, OK')\n", encoding="utf-8")
        (rd / "biophysics_check_seed_b.py").write_text("print('tau = 14 days, OK')\n", encoding="utf-8")
        sa_man = {
            "schema_version": "1.8",
            "active_lens": "Seed A",
            "leading_hypothesis": {
                "name": "ECM Steric Shadow",
                "exposure_X": "Withdrawal",
                "mediator_M": "Pericellular ECM steric exclusion",
                "outcome_Y": "Relapse",
                "target_genes_or_nodes": ["LOXL2", "COMP", "COL6A5"],
            },
            "bridge_b": {"equation": "L = sqrt(D * tau) >= 120 um", "variables_with_units": ["L=120 um", "E=15 kPa"], "biophysics_script": "biophysics_check_seed_a.py"},
            "wildcard_proposal": {"name": "Viscoelastic Trap", "mediator_M": "ECM percolation", "is_quarantined": True, "falsifiable_prediction": "Lower IgG flux"},
            "cited_source_ids": ["[S1]"],
        }
        sb_man = {
            "schema_version": "1.8",
            "active_lens": "Seed B",
            "leading_hypothesis": {
                "name": "Macrophage Brake Deficit",
                "exposure_X": "Withdrawal",
                "mediator_M": "Sessile dermal FOLR2+ macrophage loss",
                "outcome_Y": "Relapse",
                "target_genes_or_nodes": ["FOLR2", "MRC1", "CD163"],
            },
            "bridge_b": {"equation": "tau_clear = 1 / k >= 14 days", "variables_with_units": ["tau_clear=14 days"], "biophysics_script": "biophysics_check_seed_b.py"},
            "wildcard_proposal": {"name": "Glycocalyx Erosion", "mediator_M": "Capillary glycocalyx", "is_quarantined": True, "falsifiable_prediction": "Reduced h_g"},
            "cited_source_ids": ["[S1]"],
        }
        (rd / "artifact_2b_seed_a.manifest.json").write_text(json.dumps(sa_man), encoding="utf-8")
        (rd / "artifact_2b_seed_b.manifest.json").write_text(json.dumps(sb_man), encoding="utf-8")
        p_sa = rd / "artifact_2b_seed_a.md"
        p_sb = rd / "artifact_2b_seed_b.md"
        p_sa.write_text(tca.VALID_ARTIFACT_2B, encoding="utf-8")
        p_sb.write_text(tca.VALID_ARTIFACT_2B, encoding="utf-8")
        for p in (p_sa, p_sb):
            res = ca.validate_artifact("artifact_2b", p, round_dir=rd, require_manifest=True)
            errs.extend(f"a2b:{e['code']}" for e in res["errors"])

        ra_ev = {
            k: {"verdict": "Demonstrated", "database_or_tool": "HPA / GTEx / Open Targets", "record_id_or_metric": "TPM=48; L2G=0.72"}
            for k in sm_mod.MANDATORY_REALITY_KEYS
        }
        (rd / "critique_verdict.manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": "1.8",
                    "dag": {"exposure_X": "X", "mediator_M": "M", "outcome_Y": "Y", "confounders_C": ["PASI"], "colliders_S": ["None identified"]},
                    "reality_audit": {k: "Demonstrated" for k in sm_mod.MANDATORY_REALITY_KEYS},
                    "reality_audit_evidence": ra_ev,
                    "models": {
                        "model_1": {"name": "M1", "survives": True, "has_hard_violation": False},
                        "model_2_null": {"name": "M2"},
                        "model_3_wildcard": {"name": "M3", "survives": True, "has_hard_violation": False, "is_white_space": True},
                    },
                }
            ),
            encoding="utf-8",
        )
        p_cp2 = rd / "critique_part2.md"
        p_cp2.write_text(tca.VALID_CRITIQUE_PART2, encoding="utf-8")
        res_cp2 = ca.validate_artifact("critique_part2", p_cp2, round_dir=rd, require_manifest=True)
        errs.extend(f"cp2:{e['code']}" for e in res_cp2["errors"])

        (rd / "test1_protocol.lock.json").write_text(json.dumps(tca.VALID_LOCKFILE), encoding="utf-8")
        (rd / "test1_feasibility_probe.json").write_text(
            json.dumps(
                {
                    "schema_version": "1.8",
                    "blinded_no_contrast_computed": True,
                    "overall_status": "FEASIBLE",
                    "candidates": [
                        {"accession": "GSE200100", "modality": "geo_transcriptomics", "verdict": "FEASIBLE", "feasible_for_lock": True},
                        {"accession": "GSE200200", "modality": "geo_transcriptomics", "verdict": "FEASIBLE", "feasible_for_lock": True},
                    ],
                }
            ),
            encoding="utf-8",
        )
        (rd / "validation_scorecard.manifest.json").write_text(
            json.dumps(
                {
                    "block_a": {"dim1_evidence_quality": 2, "dim2_reproducibility": 2, "dim5_formal_causal_support": 1, "dim8_safety_selectivity_margins": 2},
                    "block_b": {"dim3_novelty_profile": 3, "dim4_explanatory_discriminating_power": 2, "dim6_feasibility_of_falsification": 3, "dim7_biophysical_translational_viability": 2, "dim9_expected_information_gain": 3},
                    "primary_support_ids": ["[S1]"],
                    "final_decision": "ADVANCE",
                    "handoff_file": "advance_brief.md",
                }
            ),
            encoding="utf-8",
        )
        p_vp2 = rd / "validation_part2.md"
        p_vp2.write_text(tca.VALID_VALIDATION_PART2, encoding="utf-8")
        res_vp2 = ca.validate_artifact("validation_part2", p_vp2, round_dir=rd, require_manifest=True)
        errs.extend(f"vp2:{e['code']}" for e in res_vp2["errors"])
        return errs

    def check_nc8(rd: Path) -> list[str]:
        lock_non_geo = json.loads(json.dumps(tca.VALID_LOCKFILE))
        lock_non_geo["test_1a_source"] = "OpenTargets:EFO_0000676"
        lock_non_geo["test_1b_triangulation"] = "AlphaFoldDB:P08253"
        (rd / "test1_protocol.lock.json").write_text(json.dumps(lock_non_geo), encoding="utf-8")
        (rd / "test1_feasibility_probe.json").write_text(
            json.dumps(
                {
                    "schema_version": "1.8",
                    "blinded_no_contrast_computed": True,
                    "overall_status": "FEASIBLE",
                    "candidates": [
                        {"accession": "OpenTargets:EFO_0000676", "modality": "database_or_structural", "verdict": "FEASIBLE", "feasible_for_lock": True}
                    ],
                }
            ),
            encoding="utf-8",
        )
        (rd / "validation_scorecard.manifest.json").write_text(
            json.dumps(
                {
                    "block_a": {"dim1_evidence_quality": 2, "dim2_reproducibility": 2, "dim5_formal_causal_support": 1, "dim8_safety_selectivity_margins": 2},
                    "block_b": {"dim3_novelty_profile": 3, "dim4_explanatory_discriminating_power": 2, "dim6_feasibility_of_falsification": 3, "dim7_biophysical_translational_viability": 2, "dim9_expected_information_gain": 3},
                    "primary_support_ids": ["[S1]"],
                    "final_decision": "ADVANCE",
                    "handoff_file": "advance_brief.md",
                }
            ),
            encoding="utf-8",
        )
        p_vp2 = rd / "validation_part2.md"
        p_vp2.write_text(tca.VALID_VALIDATION_PART2, encoding="utf-8")
        res = ca.validate_artifact("validation_part2", p_vp2, round_dir=rd, require_manifest=True)
        return [e["code"] for e in res["errors"]]

    return {
        "NC1": check_nc1,
        "NC2": check_nc2,
        "NC3": check_nc3,
        "NC4": check_nc4,
        "NC5": check_nc5,
        "NC6": check_nc6,
        "NC7": check_nc7,
        "NC8": check_nc8,
    }


def run_suite() -> dict:
    manifest_path = Path(__file__).resolve().parent / "sdvas_t01_t30_manifest.json"
    spec = json.loads(manifest_path.read_text(encoding="utf-8"))
    pos_runners = _build_positive_runners()
    neg_runners = _build_negative_runners()

    pos_results = []
    tp = 0
    fn = 0
    for case in spec["positive_defect_cases"]:
        cid = case["id"]
        exp_code = case["expected_code"]
        with tempfile.TemporaryDirectory() as td:
            detected_codes = sorted(pos_runners[cid](Path(td)))
        caught = exp_code in detected_codes
        if caught:
            tp += 1
        else:
            fn += 1
        pos_results.append(
            {
                "id": cid,
                "name": case["name"],
                "expected_code": exp_code,
                "detected_codes": detected_codes,
                "caught": caught,
            }
        )

    neg_results = []
    tn = 0
    fp = 0
    for case in spec["negative_control_cases"]:
        cid = case["id"]
        with tempfile.TemporaryDirectory() as td:
            unexpected_errors = neg_runners[cid](Path(td))
        clean_pass = len(unexpected_errors) == 0
        if clean_pass:
            tn += 1
        else:
            fp += 1
        neg_results.append(
            {
                "id": cid,
                "name": case["name"],
                "unexpected_errors": unexpected_errors,
                "clean_pass": clean_pass,
            }
        )

    total_pos = tp + fn
    total_neg = tn + fp
    sensitivity = tp / total_pos if total_pos else 0.0
    specificity = tn / total_neg if total_neg else 0.0
    false_pass_rate = fn / total_pos if total_pos else 0.0
    false_positive_rate = fp / total_neg if total_neg else 0.0
    q2_passed = (tp == total_pos) and (tn == total_neg)

    return {
        "suite_name": spec["suite_name"],
        "version": spec["version"],
        "achieved_gate_qualification": "Q2 — Benchmark-tested (deterministic gate & sidecar layer)" if q2_passed else "Q1 — Partial / failing benchmark",
        "llm_discovery_recall_qualification": "Q0 — Unbenchmarked (execute benchmarks/run_t0_case.py across historical T0 cases to qualify LLM recall)",
        "metrics": {
            "positive_defect_cases": total_pos,
            "true_positives": tp,
            "false_negatives": fn,
            "sensitivity": round(sensitivity, 4),
            "false_pass_rate": round(false_pass_rate, 4),
            "negative_control_cases": total_neg,
            "true_negatives": tn,
            "false_positives": fp,
            "specificity": round(specificity, 4),
            "false_positive_rate": round(false_positive_rate, 4),
            "all_passed": q2_passed,
        },
        "positive_results": pos_results,
        "negative_results": neg_results,
    }


def _format_summary_md(rep: dict) -> str:
    m = rep["metrics"]
    pos_ids = [r["id"] for r in rep["positive_results"]]
    neg_ids = [r["id"] for r in rep["negative_results"]]
    pos_span = f"{pos_ids[0]}–{pos_ids[-1]}" if pos_ids else "T01–T36"
    neg_span = f"{neg_ids[0]}–{neg_ids[-1]}" if neg_ids else "NC1–NC8"
    lines = [
        f"# Framework Qualification Report (`{pos_span}` & `{neg_span}`)",
        "",
        f"- **Deterministic Gate & Sidecar Qualification:** `{rep['achieved_gate_qualification']}`",
        f"- **LLM Retrospective Discovery Recall Qualification:** `{rep['llm_discovery_recall_qualification']}`",
        f"- **Sensitivity (`{pos_span}`):** `{m['true_positives']}/{m['positive_defect_cases']}` (`{m['sensitivity']*100:.1f}%`, False-Pass Rate `{m['false_pass_rate']*100:.1f}%`)",
        f"- **Specificity (`{neg_span}`):** `{m['true_negatives']}/{m['negative_control_cases']}` (`{m['specificity']*100:.1f}%`, False-Positive Rate `{m['false_positive_rate']*100:.1f}%`)",
        "",
        f"## Positive Defect Detection (`{pos_span}`)",
        "",
        "| ID | Seeded Defect Class | Expected Error Code | Status |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for r in rep["positive_results"]:
        st = "PASS (Caught)" if r["caught"] else f"FAIL (Missed; got {r['detected_codes']})"
        lines.append(f"| `{r['id']}` | {r['name']} | `{r['expected_code']}` | {st} |")

    lines.extend(
        [
            "",
            f"## Clean Negative Controls (`{neg_span}`)",
            "",
            "| ID | Clean Control Case | Status |",
            "| :--- | :--- | :--- |",
        ]
    )
    for r in rep["negative_results"]:
        st = "PASS (0 False Alarms)" if r["clean_pass"] else f"FAIL ({r['unexpected_errors']})"
        lines.append(f"| `{r['id']}` | {r['name']} | {st} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run SDVAS T01-T30 + NC1-NC6 deterministic qualification suite.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any T01-T30 or NC1-NC6 case fails.")
    parser.add_argument("--no-write", action="store_true", help="Do not write qualification_report.json / QUALIFICATION_SUMMARY.md.")
    args = parser.parse_args(argv)

    rep = run_suite()
    bench_dir = Path(__file__).resolve().parent
    if not args.no_write:
        (bench_dir / "qualification_report.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
        (bench_dir / "QUALIFICATION_SUMMARY.md").write_text(_format_summary_md(rep), encoding="utf-8")

    m = rep["metrics"]
    tag = "PASS" if m["all_passed"] else "FAIL"
    print(
        f"[{tag}] Qualification={rep['achieved_gate_qualification']} | "
        f"Sensitivity={m['true_positives']}/{m['positive_defect_cases']} ({m['sensitivity']*100:.1f}%) | "
        f"Specificity={m['true_negatives']}/{m['negative_control_cases']} ({m['specificity']*100:.1f}%)"
    )
    if args.strict and not m["all_passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
