#!/usr/bin/env python3
"""Unit tests for deterministic JSON sidecar schemas (`schema_models.py`) and `check_artifact.py` integration."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import check_artifact
import schema_models


class TestSchemaModels(unittest.TestCase):
    def _valid_a1_manifest(self) -> dict:
        return {
            "schema_version": "1.7",
            "contains_hypotheses": False,
            "sources": [
                {
                    "id": "[S1]",
                    "identifier": "NCT03570749",
                    "year": 2024,
                    "category": "failed_null",
                    "evidence_state": "Retrieved",
                    "verbatim_quote": "Eighty percent of responders relapsed after withdrawal.",
                },
                {
                    "id": "[S2]",
                    "identifier": "NCT03325296",
                    "year": 2023,
                    "category": "failed_null",
                    "evidence_state": "Inspected",
                    "verbatim_quote": "Terminated early for futility in Phase 2.",
                },
                {
                    "id": "[S3]",
                    "identifier": "PMC12950359",
                    "year": 2025,
                    "category": "outlier_resilience",
                    "evidence_state": "Retrieved",
                    "verbatim_quote": "Nine of ten patients achieved full beard regrowth.",
                },
                {
                    "id": "[S4]",
                    "identifier": "PDB:4GS7",
                    "year": 2012,
                    "category": "orthogonal",
                    "evidence_state": "Analysed",
                    "verbatim_quote": "Quaternary crystal structure resolves sushi domain interface.",
                },
                {
                    "id": "[S5]",
                    "identifier": "GSE316832",
                    "year": 2025,
                    "category": "standard",
                    "evidence_state": "Analysed",
                    "verbatim_quote": "Thirty human scalp biopsies profiled by scRNA-seq.",
                },
            ],
        }

    def test_valid_artifact1_manifest_passes_and_catches_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "artifact_1.manifest.json"
            p.write_text(json.dumps(self._valid_a1_manifest()), encoding="utf-8")
            md = "Table with [S1] [S2] [S3] [S4] [S5]"
            self.assertEqual(schema_models.validate_artifact1_manifest(p, md_text=md), [])

            # Catch ID drift and T0 leak
            drift_issues = schema_models.validate_artifact1_manifest(
                p, md_text="Table with [S1] [S2] [S3] [S4]", cutoff_date="2024-12-31"
            )
            codes = {i.code for i in drift_issues}
            self.assertIn("A1_MANIFEST_ID_DRIFT", codes)
            self.assertIn("A1_MANIFEST_CUTOFF_LEAK", codes)

    def test_critique_manifest_enforces_wildcard_protection_and_hard_violation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "critique_verdict.manifest.json"
            payload = {
                "dag": {
                    "exposure_X": "JAK withdrawal",
                    "mediator_M": "Epithelial VTCN1 loss",
                    "outcome_Y": "HF-IP collapse",
                    "confounders_C": ["Baseline SALT score"],
                    "colliders_S": ["Responder enrichment"],
                },
                "reality_audit": {k: "Supported Extrapolation" for k in schema_models.MANDATORY_REALITY_KEYS},
                "models": {
                    "model_1": {"name": "Model 1", "survives": True, "has_hard_violation": True},
                    "model_2_null": {"name": "Model 2 Null"},
                    "model_3_wildcard": {
                        "name": "Model 3 Wildcard",
                        "survives": False,
                        "has_hard_violation": False,
                        "is_white_space": True,
                    },
                },
            }
            p.write_text(json.dumps(payload), encoding="utf-8")
            issues = schema_models.validate_critique_manifest(p)
            codes = {i.code for i in issues}
            self.assertIn("CP2_MANIFEST_SURVIVES_HARD_VIOLATION", codes)
            self.assertIn("CP2_MANIFEST_WILDCARD_PRUNED_WITHOUT_VIOLATION", codes)

    def test_scorecard_manifest_catches_composite_dim1_cap_and_unverified_leak(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "validation_scorecard.manifest.json"
            bad = {
                "total_score": 20,
                "block_a": {
                    "dim1_evidence_quality": 2,
                    "dim2_causal_identification": 2,
                    "dim5_feasibility": 3,
                    "dim8_falsifiability": 3,
                },
                "block_b": {
                    "dim3_mechanistic_novelty": 3,
                    "dim4_explanatory_breadth": 2,
                    "dim6_translational_upside": 2,
                    "dim7_cross_domain_synthesis": 2,
                    "dim9_paradigm_leverage": 2,
                },
                "primary_support_ids": ["[S1]", "[S3]"],
                "final_decision": "PARK",
                "handoff_file": "closure_postmortem.md",
            }
            p.write_text(json.dumps(bad), encoding="utf-8")
            issues = schema_models.validate_scorecard_manifest(
                p,
                md_text="Final Scientific Decision: ADVANCE",
                has_fulltext=False,
                unverified_ids={"[S3]"},
            )
            codes = {i.code for i in issues}
            self.assertIn("VP2_MANIFEST_AVERAGED_SCORE", codes)
            self.assertIn("VP2_MANIFEST_DIM1_CAP", codes)
            self.assertIn("VP2_MANIFEST_UNVERIFIED_LEAK", codes)
            self.assertIn("VP2_MANIFEST_HANDOFF_MISMATCH", codes)
            self.assertIn("VP2_MANIFEST_DECISION_DRIFT", codes)

    def test_check_artifact_require_manifest_flag_and_legacy_compat(self) -> None:
        r2_a1 = Path(__file__).resolve().parents[4] / "studies" / "alopecia_areata" / "artifacts" / "round_2" / "artifact_1.md"
        if r2_a1.exists():
            # Legacy round without sidecar still passes cleanly by default
            res_legacy = check_artifact.validate_artifact("artifact_1", r2_a1, round_dir=r2_a1.parent)
            self.assertTrue(res_legacy["passed"], res_legacy["errors"])
            # Passing require_manifest=True flags missing sidecar
            res_strict = check_artifact.validate_artifact(
                "artifact_1", r2_a1, round_dir=r2_a1.parent, require_manifest=True
            )
            self.assertFalse(res_strict["passed"])
            self.assertTrue(any(e["code"] == "MANIFEST_MISSING" for e in res_strict["errors"]))


if __name__ == "__main__":
    unittest.main()
