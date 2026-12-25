#!/usr/bin/env python3
"""Unit tests for inter-phase context compression & Assay Gotcha matching (`context_digest.py`)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import context_digest as cd  # noqa: E402


class TestContextDigest(unittest.TestCase):
    def test_gotcha_matching_is_domain_selective(self) -> None:
        skin_hits = cd.match_relevant_gotchas(
            "Psoriasis skin crawl-out scRNA-seq targeting FOLR2+ macrophages and B2M housekeeping."
        )
        skin_ids = {h["id"] for h in skin_hits}
        self.assertIn("skin_crawlout_scrna", skin_ids)
        self.assertIn("inflamed_tissue_housekeeping_bias", skin_ids)

        # Unrelated domain should NOT be polluted with skin crawl-out or murine dermis warnings
        neuro_hits = cd.match_relevant_gotchas(
            "Mitochondrial complex I structural cryo-EM assembly in yeast Saccharomyces cerevisiae."
        )
        neuro_ids = {h["id"] for h in neuro_hits}
        self.assertNotIn("skin_crawlout_scrna", neuro_ids)
        self.assertNotIn("cross_species_dermal_diffusion_scaling", neuro_ids)

    def test_phase3_and_phase5_digests_compress_and_strip_unverified(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            (rd / "target_problem.md").write_text(
                "# TARGET PROBLEM\n- **Selected Specific Discovery Question:** Why do psoriasis plaques relapse after IL-23 withdrawal in human skin?\n",
                encoding="utf-8",
            )
            (rd / "artifact_1.manifest.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.7",
                        "contains_hypotheses": False,
                        "sources": [
                            {
                                "id": "[S1]",
                                "identifier": "GSE278330",
                                "year": 2025,
                                "category": "failed_null",
                                "evidence_state": "Retrieved",
                                "verbatim_quote": "Crawl-out skin scRNA-seq of psoriasis plaques.",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (rd / "critique_2a.manifest.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.8",
                        "blind_to_hypotheses": True,
                        "simplest_non_novel_explanation": "PK washout variability.",
                        "disconfirmations": [
                            {"id": "[C1]", "identifier": "PMID:39111111", "year": 2025, "evidence_state": "Inspected", "summary": "Half-life explains variance."},
                            {"id": "[C2]", "identifier": "NCT05999999", "year": 2026, "evidence_state": "Discovered", "summary": "Adjunct trial null."},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (rd / "artifact_2b_seed_a.manifest.json").write_text(
                json.dumps(
                    {
                        "active_lens": "Seed A",
                        "leading_hypothesis": {
                            "name": "ECM Drug Shadow",
                            "exposure_X": "IL-23 withdrawal",
                            "mediator_M": "Pericellular ECM steric exclusion",
                            "outcome_Y": "Exact-site relapse",
                            "target_genes_or_nodes": ["COMP", "LOXL2"],
                        },
                        "bridge_b": {"equation": "tau = L^2 / D >= 14 days", "variables_with_units": ["L=2 mm", "D=10 um^2/s"], "biophysics_script": "biophysics_check_seed_a.py"},
                        "wildcard_proposal": {"name": "Drug Shadow", "mediator_M": "ECM Steric Trap", "is_quarantined": True, "falsifiable_prediction": "Lower free IgG"},
                        "cited_source_ids": ["[S1]"],
                    }
                ),
                encoding="utf-8",
            )
            (rd / "artifact_2b_seed_b.manifest.json").write_text(
                json.dumps(
                    {
                        "active_lens": "Seed B",
                        "leading_hypothesis": {
                            "name": "FOLR2 Macrophage Brake Deficit",
                            "exposure_X": "IL-23 withdrawal",
                            "mediator_M": "Sessile dermal FOLR2+ macrophage loss",
                            "outcome_Y": "Exact-site relapse",
                            "target_genes_or_nodes": ["FOLR2", "MRC1", "CD163"],
                        },
                        "bridge_b": {"equation": "k_clear = 0.05 h^-1", "variables_with_units": ["k_clear=0.05 h^-1"], "biophysics_script": "biophysics_check_seed_b.py"},
                        "wildcard_proposal": {"name": "Glycocalyx Erosion", "mediator_M": "Capillary EC glycocalyx", "is_quarantined": True, "falsifiable_prediction": "Reduced h_g"},
                        "cited_source_ids": ["[S1]"],
                    }
                ),
                encoding="utf-8",
            )

            d3 = cd.build_phase3_critic_digest(rd, out_path=rd / "phase3_digest.md")
            self.assertLess(d3["digest_bytes"], 8192)
            self.assertIn("skin_crawlout_scrna", d3["matched_gotcha_ids"])
            self.assertIn("diversity_score=1.0", d3["markdown"])

            # Phase 5 digest must strip UNVERIFIED rows from the verified table and flag them as barred
            (rd / "audit_turn1.md").write_text(
                "| ID | Cited Claim | Live Search Result | Retrieved URL | Support Verdict | Action Taken |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
                "| [S1] | Verified claim | Real Paper (2025) | https://pubmed.ncbi.nlm.nih.gov/1/ | Verified Match | Keep |\n"
                "| [S2] | Paywalled claim | Paywalled (2024) | https://example.org/2 | UNVERIFIED — Paywall or Snippet Truncated | Bar |\n",
                encoding="utf-8",
            )
            d5 = cd.build_phase5_validator_digest(rd, out_path=rd / "phase5_digest.md")
            self.assertEqual(d5["verified_count"], 1)
            self.assertEqual(d5["barred_unverified_ids"], ["[S2]"])
            self.assertIn("BARRED Turn 1 `UNVERIFIED` IDs", d5["markdown"])
            self.assertNotIn("| [S2] |", d5["markdown"])


if __name__ == "__main__":
    unittest.main()
