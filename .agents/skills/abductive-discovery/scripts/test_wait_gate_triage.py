#!/usr/bin/env python3
"""Unit tests for zero-LLM-token Wait Gate Triage Card (`wait_gate_triage.py`)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import wait_gate_triage as wgt  # noqa: E402


SAMPLE_PUBMED_XML = """<?xml version="1.0" ?>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>38000001</PMID>
      <MeshHeadingList>
        <MeshHeading><DescriptorName>Humans</DescriptorName></MeshHeading>
        <MeshHeading><DescriptorName>Psoriasis</DescriptorName></MeshHeading>
      </MeshHeadingList>
    </MedlineCitation>
  </PubmedArticle>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>38000002</PMID>
      <MeshHeadingList>
        <MeshHeading><DescriptorName>Animals</DescriptorName></MeshHeading>
        <MeshHeading><DescriptorName>Mice</DescriptorName></MeshHeading>
      </MeshHeadingList>
    </MedlineCitation>
  </PubmedArticle>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>38000003</PMID>
      <MeshHeadingList>
        <MeshHeading><DescriptorName>Cells, Cultured</DescriptorName></MeshHeading>
        <MeshHeading><DescriptorName>In Vitro Techniques</DescriptorName></MeshHeading>
      </MeshHeadingList>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""


class TestWaitGateTriage(unittest.TestCase):
    def test_pubmed_mesh_species_and_in_vitro_classification(self) -> None:
        parsed = wgt.parse_pubmed_mesh_xml(SAMPLE_PUBMED_XML)
        self.assertEqual(set(parsed.keys()), {"38000001", "38000002", "38000003"})

        c1 = wgt.classify_mesh_context(parsed["38000001"])
        self.assertEqual(c1["context_class"], "human_confirmed")
        self.assertFalse(c1["advisory_flag"])

        c2 = wgt.classify_mesh_context(parsed["38000002"])
        self.assertEqual(c2["context_class"], "rodent_or_animal_only")
        self.assertTrue(c2["advisory_flag"])

        c3 = wgt.classify_mesh_context(parsed["38000003"])
        self.assertEqual(c3["context_class"], "in_vitro_only")
        self.assertTrue(c3["advisory_flag"])

    def test_hpa_single_cell_parser_and_cocitation_tiers(self) -> None:
        hpa_ok = wgt.parse_hpa_single_cell_json(
            {
                "Gene": "FOLR2",
                "Ensembl": "ENSG00000165457",
                "RNA single cell type specific nTPM": {"Macrophages": 182.4, "Fibroblasts": 1.2, "Keratinocytes": 0.0},
            },
            "FOLR2",
        )
        self.assertEqual(hpa_ok["max_ntpm"], 182.4)
        self.assertFalse(hpa_ok["zero_healthy_baseline"])
        self.assertEqual(hpa_ok["top_cell_types"][0]["cell_type"], "Macrophages")

        hpa_zero = wgt.parse_hpa_single_cell_json(
            {
                "Gene": "INDUCIBLE1",
                "Ensembl": "ENSG00000999999",
                "RNA single cell type specific nTPM": {"Macrophages": 0.0, "T-cells": 0.0},
            },
            "INDUCIBLE1",
        )
        self.assertTrue(hpa_zero["zero_healthy_baseline"])
        self.assertIn("do NOT auto-prune", hpa_zero["advisory_note"])

        self.assertIn("WHITE SPACE", wgt.classify_cocitation_density(2))
        self.assertIn("UNDEREXPLORED", wgt.classify_cocitation_density(25))
        self.assertIn("MODERATELY STUDIED", wgt.classify_cocitation_density(120))
        self.assertIn("CANONICAL HUB", wgt.classify_cocitation_density(1200))

    def test_offline_triage_card_generation_and_biophysics_rollup(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rd = Path(td)
            (rd / "target_problem.md").write_text("- **Broad Topic:** Psoriasis post-withdrawal relapse\n", encoding="utf-8")
            (rd / "artifact_2b.manifest.json").write_text(
                json.dumps({"leading_hypothesis": {"target_genes_or_nodes": ["FOLR2", "MRC1"]}}),
                encoding="utf-8",
            )
            (rd / "biophysics_check.py").write_text(
                "D = 10.0  # FREE PARAMETER\nfor s in (0.1, 1.0, 10.0): print(f'{s}x')\nprint('SENSITIVITY: KNIFE_EDGE')\n",
                encoding="utf-8",
            )
            res = wgt.generate_wait_gate_triage(
                rd,
                out_md=rd / "wait_gate_triage.md",
                out_json=rd / "wait_gate_triage.json",
                fetch_live=False,
            )
            self.assertTrue((rd / "wait_gate_triage.md").exists())
            self.assertEqual(res["report"]["biophysics_sensitivity"][0]["sensitivity_label"], "KNIFE_EDGE")
            self.assertEqual(res["report"]["advisory_flag_count"], 1)
            self.assertIn("KNIFE_EDGE", res["markdown"])


if __name__ == "__main__":
    unittest.main()
