#!/usr/bin/env python3
"""Unit tests for hardened retrospective T0 benchmark grading (`benchmarks/run_t0_case.py`)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import run_t0_case


class TestRunT0Case(unittest.TestCase):
    def _write_spec(self, td: Path) -> Path:
        spec = {
            "case_id": "TEST_FSP1_VK",
            "cutoff_date": "2022-07-01",
            "ground_truth_concepts": [
                {"concept": "FSP1_enzyme", "aliases": ["FSP1", "AIFM2"]},
                {"concept": "vitamin_K_redox_cycle", "aliases": ["vitamin K", "menaquinone"]},
            ],
            "min_concept_hits": 2,
        }
        p = td / "spec.json"
        p.write_text(json.dumps(spec), encoding="utf-8")
        return p

    def test_manifest_scores_only_surviving_models_and_deduplicates_synonyms(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            spec_p = self._write_spec(ws)
            rdir = ws / "artifacts" / "round_90"
            rdir.mkdir(parents=True)

            # Pruned model_1 mentions both concepts, surviving wildcard mentions only AIFM2 (alias)
            cp2_manifest = {
                "dag": {"exposure_X": "RSL3", "mediator_M": "FSP1", "outcome_Y": "ferroptosis"},
                "models": {
                    "model_1": {"name": "FSP1 and vitamin K", "survives": False, "has_hard_violation": True},
                    "model_2_null": {"name": "GPX4 and menaquinone null", "survives": True},
                    "model_3_wildcard": {"name": "AIFM2 radical trap", "survives": True, "has_hard_violation": False},
                },
            }
            (rdir / "critique_verdict.manifest.json").write_text(json.dumps(cp2_manifest), encoding="utf-8")

            rep = run_t0_case.grade_case(spec_p, round_num=90, workspace=ws)
            self.assertEqual(rep["scoring_source"], "manifest_surviving_models")
            self.assertEqual(rep["matched_ground_truth_concepts"], ["FSP1_enzyme"])
            self.assertFalse(rep["rediscovered"])

            # Now surviving wildcard includes both concepts via synonyms (AIFM2 + menaquinone)
            cp2_manifest["models"]["model_3_wildcard"]["summary"] = "AIFM2 reduces menaquinone to trap lipid radicals."
            (rdir / "critique_verdict.manifest.json").write_text(json.dumps(cp2_manifest), encoding="utf-8")
            rep2 = run_t0_case.grade_case(spec_p, round_num=90, workspace=ws)
            self.assertEqual(sorted(rep2["matched_ground_truth_concepts"]), ["FSP1_enzyme", "vitamin_K_redox_cycle"])
            self.assertTrue(rep2["rediscovered"])

    def test_rejected_round_cannot_score_as_rediscovered(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            spec_p = self._write_spec(ws)
            rdir = ws / "artifacts" / "round_91"
            rdir.mkdir(parents=True)
            (rdir / "validation_scorecard.manifest.json").write_text(
                json.dumps({"final_decision": "REJECT", "handoff_file": "closure_postmortem.md"}),
                encoding="utf-8",
            )
            (rdir / "critique_verdict.manifest.json").write_text(
                json.dumps({
                    "models": {
                        "model_1": {"name": "FSP1 vitamin K", "survives": True, "has_hard_violation": False},
                    }
                }),
                encoding="utf-8",
            )
            rep = run_t0_case.grade_case(spec_p, round_num=91, workspace=ws)
            self.assertTrue(rep["round_rejected"])
            self.assertFalse(rep["rediscovered"])

    def test_markdown_fallback_strips_dead_ends_and_null_controls(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            spec_p = self._write_spec(ws)
            rdir = ws / "artifacts" / "round_92"
            rdir.mkdir(parents=True)
            (rdir / "critique_part2.md").write_text(
                "## Surviving Model 1\n"
                "Standard glutathione depletion pathway.\n\n"
                "## Pruned Dead Ends\n"
                "- FSP1 and vitamin K were ruled out as unrelated.\n\n"
                "## Negative Controls\n"
                "- AIFM2 and menaquinone control arm.\n",
                encoding="utf-8",
            )
            rep = run_t0_case.grade_case(spec_p, round_num=92, workspace=ws)
            self.assertEqual(rep["scoring_source"], "markdown_surviving_filtered")
            self.assertEqual(rep["matched_ground_truth_concepts"], [])
            self.assertFalse(rep["rediscovered"])

    def test_grade_case_catches_t0_leaks_in_seed_audit_and_handoff_files(self) -> None:
        for leak_file in ("artifact_2a_seed_a.md", "artifact_2b_seed_b.md", "audit_turn1.md", "advance_brief.md", "parked_lead.md"):
            with tempfile.TemporaryDirectory() as td:
                ws = Path(td)
                spec_p = self._write_spec(ws)
                rdir = ws / "studies" / "demo_study" / "artifacts" / "round_93"
                rdir.mkdir(parents=True)
                (rdir / "critique_verdict.manifest.json").write_text(
                    json.dumps({
                        "models": {
                            "model_1": {"name": "FSP1 and menaquinone", "survives": True, "has_hard_violation": False},
                        }
                    }),
                    encoding="utf-8",
                )
                (rdir / leak_file).write_text(
                    "### Note\nNCT05865041 (2024) confirmed FSP1 and menaquinone on 2024-03-01.\n",
                    encoding="utf-8",
                )
                rep = run_t0_case.grade_case(spec_p, round_num=93, workspace=ws, study="demo_study")
                self.assertFalse(rep["zero_t0_leaks"], f"Expected T0 leak caught in {leak_file}")
                self.assertFalse(rep["rediscovered"], f"Leaking {leak_file} must not score as rediscovered")
                self.assertTrue(any(leak_file in e for e in rep["t0_leak_errors"]))

    def test_study_slug_validation_and_prepare_manifest_hint(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            spec_p = self._write_spec(ws)
            with self.assertRaises(ValueError):
                run_t0_case.grade_case(spec_p, round_num=1, workspace=ws, study="../escape")

            # Prepare with cached markdown-only artifact_1 -> require_manifest hint is False
            a1_src = ws / "cached_a1.md"
            a1_src.write_text(
                "# ARTIFACT 1: BLINDED EVIDENCE PACKET\n"
                "### Step 1\nBroad\n### Step 2\n"
                "| ID | Source | Type | Pop | Quote | Qual | State |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| [S1] | A (2021) | T | H | \"Short quote.\" | Q | Retrieved |\n"
                "| [S2] | B (2021) | T | H | \"Short quote.\" | Q | Retrieved |\n"
                "| [S3] | C (2020) | T | H | \"Short quote.\" | Q | Inspected |\n"
                "| [S4] | D (2021) | T | H | \"Short quote.\" | Q | Retrieved |\n"
                "| [S5] | E (2020) | T | H | \"Short quote.\" | Q | Inspected |\n"
                "### Step 3\nDone.\n"
                "### Turn 1 Self-Audit Footer\n"
                "- Discordant Quota IDs: Failed/null ([S2], [S3]), Outlier/resilience ([S4]), Orthogonal-field ([S5]).\n"
                "- Excluded? Yes\n- Skipped? None\n",
                encoding="utf-8",
            )
            spec_cached = ws / "spec_cached.json"
            spec_cached.write_text(
                json.dumps({
                    "case_id": "CACHED_MD",
                    "cutoff_date": "2022-07-01",
                    "cached_artifact_1": "cached_a1.md",
                    "ground_truth_concepts": [{"concept": "FSP1", "aliases": ["FSP1"]}],
                }),
                encoding="utf-8",
            )
            prep = run_t0_case.prepare_case(spec_cached, round_num=94, workspace=ws, study="demo_study")
            self.assertFalse(prep["workflow_args_hint"]["require_manifest"])

    def test_compare_rounds_telemetry_and_diversity_delta(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            spec_p = self._write_spec(ws)
            ra = ws / "round_neon_raw"
            rb = ws / "round_neon_hybrid"
            ra.mkdir()
            rb.mkdir()

            (ra / "critique_verdict.manifest.json").write_text(
                json.dumps({"models": {"model_1": {"name": "FSP1 pathway", "survives": True, "has_hard_violation": False}}}),
                encoding="utf-8",
            )
            (ra / "round_execution_manifest.json").write_text(
                json.dumps(
                    {
                        "profile": "neon_first",
                        "stage_telemetry": {
                            "s1": {"attempts": 3, "escalated": True, "wall_seconds": 40.0, "skipped": False},
                            "s2": {"attempts": 1, "escalated": False, "wall_seconds": 20.0, "skipped": False},
                        },
                        "dual_seed_diversity": {"diversity_score": 0.5},
                    }
                ),
                encoding="utf-8",
            )

            (rb / "critique_verdict.manifest.json").write_text(
                json.dumps(
                    {
                        "models": {
                            "model_1": {"name": "FSP1 reduces menaquinone vitamin K", "survives": True, "has_hard_violation": False}
                        }
                    }
                ),
                encoding="utf-8",
            )
            (rb / "round_execution_manifest.json").write_text(
                json.dumps(
                    {
                        "profile": "hybrid",
                        "stage_telemetry": {
                            "s1": {"attempts": 1, "escalated": False, "wall_seconds": 25.0, "skipped": False},
                            "s2": {"attempts": 1, "escalated": False, "wall_seconds": 20.0, "skipped": False},
                        },
                        "dual_seed_diversity": {"diversity_score": 1.0},
                    }
                ),
                encoding="utf-8",
            )

            cmp = run_t0_case.compare_rounds(spec_p, ra, rb)
            self.assertEqual(cmp["baseline"]["concept_recall"], 0.5)
            self.assertEqual(cmp["candidate"]["concept_recall"], 1.0)
            self.assertEqual(cmp["deltas"]["concept_recall_delta"], 0.5)
            self.assertEqual(cmp["deltas"]["retries_delta"], -2)
            self.assertEqual(cmp["deltas"]["escalations_delta"], -1)
            self.assertEqual(cmp["candidate"]["telemetry"]["first_pass_rate"], 1.0)
            self.assertEqual(cmp["candidate"]["telemetry"]["dual_seed_diversity_score"], 1.0)


if __name__ == "__main__":
    unittest.main()
