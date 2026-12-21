#!/usr/bin/env python3
"""Unit tests for render_external_doc.py (Python 3.12 stdlib only)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_external_doc as red  # noqa: E402


class TestRenderExternalDoc(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.round_dir = Path(self._tmp.name)
        (self.round_dir / "citations.json").write_text(
            json.dumps(
                {
                    "round": 2,
                    "citations": [
                        {
                            "id": "PMID 42311104",
                            "pmcid": None,
                            "authors_short": "Kim M et al.",
                            "year": 2026,
                            "journal": "Br J Dermatol",
                            "exact_title": "Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence.",
                            "url": "https://pubmed.ncbi.nlm.nih.gov/42311104/",
                            "access_state": "Abstract Only",
                            "local_path": None,
                        },
                        {
                            "id": "PMID 38900734",
                            "pmcid": "PMC11189182",
                            "authors_short": "Pye D et al.",
                            "year": 2024,
                            "journal": "PLoS One",
                            "exact_title": "Activation of the integrated stress response in human hair follicles.",
                            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11189182/",
                            "access_state": "Retrieved Local Full Text",
                            "local_path": "data/papers/PMC11189182/processed/main.txt",
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        (self.round_dir / "grade_test1_results.json").write_text(
            json.dumps(
                {
                    "qc_gse316832": [{"qc_cells": 20000}, {"qc_cells": 31930}],
                    "qc_gse212447": [{"qc_cells": 30060}, {"qc_cells": 32000}],
                }
            ),
            encoding="utf-8",
        )
        (self.round_dir / "pilot_feasibility.json").write_text(
            json.dumps(
                {
                    "power_mde": {
                        "stage1_scalp_LS_vs_HC_n15_per_group": {"mde_sd_alpha_bonf_m3": 1.246}
                    },
                    "decision_partition": {
                        "branches": {
                            "Branch_A_VTCN1": {
                                "healthy_bulb_localization_pct": {
                                    "GO_prerequisite": ">= 60%",
                                    "INDETERMINATE_range": "15% to <60%",
                                    "KILL_range": "< 15%",
                                },
                                "aa_vs_hc_or_paired_loss": {
                                    "GO": ">= 30% loss",
                                    "INDETERMINATE": "10% to <30% loss",
                                    "KILL": "< 10% loss",
                                },
                            }
                        }
                    },
                }
            ),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_markdown_render_injects_exact_facts_and_abstract_tag(self) -> None:
        tpl = (
            "Total={{QC:COMBINED.total_qc_cells}} (GSE212447={{QC:GSE212447.total_qc_cells}}), "
            "MDE={{FEAS:power_mde.stage1_scalp_LS_vs_HC_n15_per_group.mde_sd_alpha_bonf_m3}}, "
            "Inline1={{CITE_INLINE:PMID 42311104}}, Inline2={{CITE_INLINE:PMC11189182}}.\n"
            "{{FEAS_DECISION_TABLE}}\n"
            "{{REF_LIST:ALL}}\n"
        )
        out, errs = red.render_template(tpl, self.round_dir, is_html=False, strict=True)
        self.assertEqual(errs, [])
        self.assertIn("Total=113,990", out)
        self.assertIn("GSE212447=62,060", out)
        self.assertIn("MDE=1.25", out)
        self.assertIn("Kim M et al. 2026, `PMID 42311104` [abstract]", out)
        self.assertIn("Pye D et al. 2024, `PMC11189182`.", out)
        self.assertIn("**Branch_A_VTCN1**", out)
        self.assertIn("Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence.", out)

    def test_html_render_escapes_and_strict_catches_missing_key(self) -> None:
        tpl = "<ol>{{REF_LIST_HTML:PMID 42311104,PMID 99999999}}</ol>"
        out, errs = red.render_template(tpl, self.round_dir, is_html=True, strict=True)
        self.assertEqual(len(errs), 1)
        self.assertIn("PMID 99999999", errs[0])
        self.assertIn("<li>Kim M et al. (2026).", out)
        self.assertIn("[Abstract Only]</li>", out)

    def test_real_round2_data_compatibility(self) -> None:
        r2 = Path(__file__).resolve().parents[4] / "studies" / "alopecia_areata" / "artifacts" / "round_2"
        if not (r2 / "citations.json").exists():
            self.skipTest("Round 2 fixtures not present")
        tpl = "{{QC:GSE316832.total_qc_cells}} / {{QC:GSE212447.total_qc_cells}} / {{QC:COMBINED.total_qc_cells}} | {{FEAS:power_mde.stage1_beard_LS_vs_HC_n12_per_group.mde_sd_alpha_bonf_m3}}"
        out, errs = red.render_template(tpl, r2, is_html=False, strict=True)
        self.assertEqual(errs, [])
        self.assertEqual(out, "51,930 / 62,060 / 113,990 | 1.41")


if __name__ == "__main__":
    unittest.main()
