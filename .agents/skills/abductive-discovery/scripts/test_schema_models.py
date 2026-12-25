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

    def test_scorecard_manifest_canonical_keys_and_rejects_dual_key_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "validation_scorecard.manifest.json"
            good = {
                "block_a": {
                    "dim1_evidence_quality": 2,
                    "dim2_reproducibility": 1,
                    "dim5_formal_causal_support": 1,
                    "dim8_safety_selectivity_margins": 2,
                },
                "block_b": {
                    "dim3_novelty_profile": 2,
                    "dim4_explanatory_discriminating_power": 2,
                    "dim6_feasibility_of_falsification": 3,
                    "dim7_biophysical_translational_viability": 2,
                    "dim9_expected_information_gain": 3,
                },
                "primary_support_ids": ["[S1]"],
                "final_decision": "ADVANCE",
                "handoff_file": "advance_brief.md",
            }
            p.write_text(json.dumps(good), encoding="utf-8")
            self.assertEqual(
                schema_models.validate_scorecard_manifest(p, md_text="Final Scientific Decision: Advance", has_fulltext=True),
                [],
            )

            # Dual-key conflict (both canonical key and deprecated alias present) must fail
            conflict = json.loads(json.dumps(good))
            conflict["block_a"]["dim5_feasibility"] = 3
            conflict["block_b"]["dim3_mechanistic_novelty"] = 1
            p.write_text(json.dumps(conflict), encoding="utf-8")
            conflict_issues = schema_models.validate_scorecard_manifest(p, has_fulltext=True)
            codes = [i.code for i in conflict_issues]
            self.assertEqual(codes.count("VP2_MANIFEST_CONFLICTING_DIM_KEY"), 2)

    def test_run_discovery_round_legacy_vs_mid_phase1_resume_detection(self) -> None:
        import ast
        script_path = Path(__file__).resolve().parent / "run_discovery_round.py"
        tree = ast.parse(script_path.read_text(encoding="utf-8"))
        fn_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "is_legacy_markdown_round")
        ns: dict = {"Path": Path}
        exec(compile(ast.Module(body=[fn_node], type_ignores=[]), str(script_path), "exec"), ns)
        is_legacy = ns["is_legacy_markdown_round"]

        with tempfile.TemporaryDirectory() as td:
            rd = Path(td) / "round_1"
            rd.mkdir()
            # Fresh empty round -> not legacy (REQUIRE_MANIFEST=True)
            self.assertFalse(is_legacy(rd))
            # Legacy round: artifact_1.md present, no artifact_1.manifest.json, no round_execution_manifest.json -> legacy
            (rd / "artifact_1.md").write_text("legacy", encoding="utf-8")
            self.assertTrue(is_legacy(rd))
            # Mid-Phase-1 interrupted v1.7 round: round_execution_manifest.json exists -> NOT legacy (stays strict!)
            (rd / "round_execution_manifest.json").write_text("{\"mode_completed\": \"pre_audit_started\"}", encoding="utf-8")
            self.assertFalse(is_legacy(rd))
            # Completed v1.7 round with artifact_1.manifest.json -> NOT legacy
            (rd / "artifact_1.manifest.json").write_text("{}", encoding="utf-8")
            self.assertFalse(is_legacy(rd))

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

    def test_v18_artifact2b_dual_seed_non_collapse_and_critique2a_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            seed_a = {
                "schema_version": "1.8",
                "active_lens": "Seed A",
                "leading_hypothesis": {
                    "name": "ECM Steric Shadow",
                    "exposure_X": "IL-23 withdrawal",
                    "mediator_M": "Pericellular ECM steric exclusion",
                    "outcome_Y": "Exact-site relapse",
                    "target_genes_or_nodes": ["COMP", "LOXL2", "COL6A5"],
                },
                "bridge_b": {
                    "equation": "tau = L^2 / D >= 14 days",
                    "variables_with_units": ["L = 2 mm", "D = 10 um^2/s"],
                    "biophysics_script": "biophysics_check_seed_a.py",
                },
                "wildcard_proposal": {
                    "name": "Drug Shadow",
                    "mediator_M": "ECM Steric Exclusion",
                    "is_quarantined": True,
                    "falsifiable_prediction": "Lower free dermal IgG",
                },
                "cited_source_ids": ["[S1]", "[S2]"],
            }
            seed_b_distinct = {
                "schema_version": "1.8",
                "active_lens": "Seed B",
                "leading_hypothesis": {
                    "name": "FOLR2 Macrophage Brake Deficit",
                    "exposure_X": "IL-23 withdrawal",
                    "mediator_M": "Sessile dermal FOLR2+ macrophage loss",
                    "outcome_Y": "Exact-site relapse",
                    "target_genes_or_nodes": ["FOLR2", "MRC1", "CD163"],
                },
                "bridge_b": {
                    "equation": "k_clear = 0.05 h^-1",
                    "variables_with_units": ["k_clear = 0.05 h^-1"],
                    "biophysics_script": "biophysics_check_seed_b.py",
                },
                "wildcard_proposal": {
                    "name": "Glycocalyx Erosion",
                    "mediator_M": "Capillary glycocalyx h_g",
                    "is_quarantined": True,
                    "falsifiable_prediction": "Reduced h_g on TEM",
                },
                "cited_source_ids": ["[S1]"],
            }
            pa = rd / "artifact_2b_seed_a.manifest.json"
            pb = rd / "artifact_2b_seed_b.manifest.json"
            pa.write_text(json.dumps(seed_a), encoding="utf-8")
            pb.write_text(json.dumps(seed_b_distinct), encoding="utf-8")

            self.assertEqual(schema_models.validate_artifact2b_manifest(pa), [])
            self.assertEqual(schema_models.validate_dual_seed_non_collapse(pa, pb), [])

            # Collapsed Seed B sharing target nodes -> A2B_DUAL_SEED_COLLAPSE
            seed_b_collapsed = json.loads(json.dumps(seed_a))
            seed_b_collapsed["active_lens"] = "Seed B"
            pb.write_text(json.dumps(seed_b_collapsed), encoding="utf-8")
            collapse_codes = {i.code for i in schema_models.validate_dual_seed_non_collapse(pa, pb)}
            self.assertIn("A2B_DUAL_SEED_COLLAPSE", collapse_codes)

            # Critique 2A manifest T0 leak check
            c2a = rd / "critique_2a.manifest.json"
            c2a.write_text(
                json.dumps(
                    {
                        "schema_version": "1.8",
                        "blind_to_hypotheses": True,
                        "simplest_non_novel_explanation": "PK washout",
                        "disconfirmations": [
                            {"id": "[C1]", "identifier": "PMID:1", "year": 2025, "evidence_state": "Inspected", "summary": "S1"},
                            {"id": "[C2]", "identifier": "PMID:2", "year": 2023, "evidence_state": "Discovered", "summary": "S2"},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(schema_models.validate_critique2a_manifest(c2a, cutoff_date="2025-12-31"), [])
            t0_codes = {i.code for i in schema_models.validate_critique2a_manifest(c2a, cutoff_date="2024-12-31")}
            self.assertIn("C2A_MANIFEST_CUTOFF_LEAK", t0_codes)

    def test_v18_reality_audit_provenance_and_feasibility_probe_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            ra_path = rd / "critique_2b2a_reality_audit.json"
            ev = {
                k: {"verdict": "Demonstrated", "database_or_tool": "HPA / GTEx", "record_id_or_metric": "TPM=42"}
                for k in schema_models.MANDATORY_REALITY_KEYS
            }
            ra_path.write_text(json.dumps({"reality_audit_evidence": ev, "biophysics_check_ran": True, "biophysics_check_exit_code": 0}), encoding="utf-8")
            self.assertEqual(schema_models.validate_reality_audit_manifest(ra_path), [])

            # Missing DB provenance fails
            ev_bad = json.loads(json.dumps(ev))
            ev_bad["human_genetics_5r"] = {"verdict": "Unresolved", "database_or_tool": "memory", "record_id_or_metric": ""}
            ra_path.write_text(json.dumps({"reality_audit_evidence": ev_bad}), encoding="utf-8")
            self.assertIn("CP2_REALITY_NO_DB_PROVENANCE", {i.code for i in schema_models.validate_reality_audit_manifest(ra_path)})

            # Feasibility probe contrast leak fails
            probe_p = rd / "test1_feasibility_probe.json"
            probe_p.write_text(
                json.dumps(
                    {
                        "blinded_no_contrast_computed": True,
                        "candidates": [{"accession": "GSE252029", "verdict": "FEASIBLE", "feasible_for_lock": True, "log2fc": 1.2}],
                    }
                ),
                encoding="utf-8",
            )
            self.assertIn("PROBE_CONTRAST_LEAK", {i.code for i in schema_models.validate_feasibility_probe_manifest(probe_p)})


if __name__ == "__main__":
    unittest.main()
