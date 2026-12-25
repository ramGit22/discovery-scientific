#!/usr/bin/env python3
"""Unit tests for blinded pre-lock dataset feasibility probe (`probe_dataset_feasibility.py`)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import probe_dataset_feasibility as pdf  # noqa: E402


CRAWLOUT_SOFT = """^SERIES = GSE278330
!Series_title = Psoriasis skin emigration crawl-out scRNA-seq
!Series_overall_design = Non-enzymatic skin emigration crawl-out leukocytes collected from 8 patients across W0 and W28.
!Series_platform_id = GPL24676
!Series_sample_id = GSM8544932
!Series_sample_id = GSM8544933
!Series_sample_id = GSM8544934
!Series_sample_id = GSM8544935
!Series_sample_id = GSM8544936
!Series_sample_id = GSM8544937
!Sample_geo_accession = GSM8544932
!Sample_title = Psoriasis07_W0_LS
!Sample_organism_ch1 = Homo sapiens
!Sample_characteristics_ch1 = patient: Psoriasis07
!Sample_characteristics_ch1 = timepoint: Week 0
!Sample_extract_protocol_ch1 = Skin biopsies cultured for non-enzymatic crawl-out emigration of lymphocytes.
!Sample_geo_accession = GSM8544933
!Sample_title = Psoriasis10_W28_LS
!Sample_characteristics_ch1 = patient: Psoriasis10
!Sample_characteristics_ch1 = timepoint: Week 28
"""

FACS_SORTED_SOFT = """^SERIES = GSE316832
!Series_title = Keratinocyte-enriched scalp biopsies in alopecia areata
!Series_overall_design = Keratinocyte-enriched FACS-sorted epithelial cells from 10 donors.
!Series_platform_id = GPL24676
!Sample_geo_accession = GSM9000001
!Sample_characteristics_ch1 = donor: D1
!Sample_extract_protocol_ch1 = FACS-sorted keratinocyte-enriched single cell suspension (CD45-depleted).
"""

GOOD_PAIRED_SOFT = """^SERIES = GSE252029
!Series_title = Longitudinal psoriasis skin biopsy RNA-seq
!Series_overall_design = Paired full-thickness biopsies at Week 0 and Week 48 with PASI response metadata.
!Series_platform_id = GPL13158
!Sample_geo_accession = GSM1001
!Sample_geo_accession = GSM1002
!Sample_geo_accession = GSM1003
!Sample_geo_accession = GSM1004
!Sample_geo_accession = GSM1005
!Sample_geo_accession = GSM1006
!Sample_geo_accession = GSM1007
!Sample_geo_accession = GSM1008
!Sample_geo_accession = GSM1009
!Sample_geo_accession = GSM1010
!Sample_organism_ch1 = Homo sapiens
!Sample_characteristics_ch1 = patient: P01
!Sample_characteristics_ch1 = patient: P02
!Sample_characteristics_ch1 = patient: P03
!Sample_characteristics_ch1 = patient: P04
!Sample_characteristics_ch1 = patient: P05
!Sample_characteristics_ch1 = timepoint: Week 0
!Sample_characteristics_ch1 = timepoint: Week 48
!Sample_characteristics_ch1 = pasi_response: Responder
!Sample_extract_protocol_ch1 = Standard TRIzol total RNA extraction from enzymatic biopsy homogenate.
"""


class TestProbeDatasetFeasibility(unittest.TestCase):
    def test_catches_crawlout_sessile_macrophage_blindness(self) -> None:
        res = pdf.probe_geo_candidate(
            accession="GSE278330",
            target_genes=["FOLR2", "MRC1", "CD163"],
            soft_text=CRAWLOUT_SOFT,
            fetch_live=False,
        )
        self.assertEqual(res["verdict"], "COMPARTMENT_BLIND")
        self.assertFalse(res["feasible_for_lock"])
        self.assertTrue(any(h["gotcha_id"] == "skin_crawlout_scrna" for h in res["protocol_hazards"]))

    def test_catches_facs_lineage_depletion_and_missing_response_metadata(self) -> None:
        res_facs = pdf.probe_geo_candidate(
            accession="GSE316832",
            target_genes=["TPSAB1", "IL10"],
            soft_text=FACS_SORTED_SOFT,
            fetch_live=False,
        )
        self.assertEqual(res_facs["verdict"], "COMPARTMENT_BLIND")
        self.assertFalse(res_facs["feasible_for_lock"])

        # Missing responder metadata on bulk cohort (mimics AA R1 failure)
        no_resp_soft = GOOD_PAIRED_SOFT.replace("pasi_response: Responder", "batch: B1")
        res_meta = pdf.probe_geo_candidate(
            accession="GSE148346",
            target_genes=["KRT35", "STAT1"],
            soft_text=no_resp_soft,
            require_clinical_response=True,
            fetch_live=False,
        )
        self.assertEqual(res_meta["verdict"], "METADATA_MISSING")
        self.assertFalse(res_meta["feasible_for_lock"])

    def test_pooled_table_catches_sparse_dropout_and_passes_healthy_panel(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tsv = Path(td) / "counts.tsv"
            tsv.write_text(
                "gene\tS1\tS2\tS3\tS4\tS5\tS6\tS7\tS8\tS9\tS10\n"
                "IL23R\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n"
                "IL12B\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n"
                "TPSAB1\t12\t15\t11\t9\t14\t16\t13\t10\t12\t11\n"
                "CPA3\t8\t7\t9\t10\t8\t9\t7\t8\t9\t10\n",
                encoding="utf-8",
            )
            # Sparse panel (IL23R, IL12B = 0% pooled detection) -> UNDERPOWERED_OR_SPARSE
            bad = pdf.probe_geo_candidate(
                accession="GSE252029",
                target_genes=["IL23R", "IL12B"],
                soft_text=GOOD_PAIRED_SOFT,
                matrix_path=tsv,
                require_donor_pairing=True,
                require_clinical_response=True,
                min_donors=5,
                min_gene_detection_pct=10.0,
                fetch_live=False,
            )
            self.assertEqual(bad["verdict"], "UNDERPOWERED_OR_SPARSE")
            self.assertFalse(bad["feasible_for_lock"])

            # Healthy panel (TPSAB1, CPA3 = 100% pooled detection) -> FEASIBLE
            good = pdf.probe_geo_candidate(
                accession="GSE252029",
                target_genes=["TPSAB1", "CPA3"],
                soft_text=GOOD_PAIRED_SOFT,
                matrix_path=tsv,
                require_donor_pairing=True,
                require_clinical_response=True,
                min_donors=5,
                min_gene_detection_pct=10.0,
                fetch_live=False,
            )
            self.assertEqual(good["verdict"], "FEASIBLE")
            self.assertTrue(good["feasible_for_lock"])

            # Verify zero contrast keys leaked in serialized report
            rep = pdf.build_feasibility_probe_report([good], study="demo", round_num=1, out_path=Path(td) / "probe.json")
            self.assertTrue(rep["blinded_no_contrast_computed"])
            self.assertEqual(rep["overall_status"], "FEASIBLE")
            serialized_keys = set(json.dumps(rep).lower().split('"'))
            self.assertTrue(pdf.FORBIDDEN_CONTRAST_KEYS.isdisjoint(serialized_keys))

    def test_10x_triplet_catches_zero_mast_cell_compartment(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d10x = Path(td) / "tenx"
            d10x.mkdir()
            (d10x / "features.tsv").write_text("G1\tKRT5\nG2\tTPSAB1\nG3\tCPA3\n", encoding="utf-8")
            (d10x / "barcodes.tsv").write_text("C1\nC2\nC3\n", encoding="utf-8")
            # Only KRT5 expressed; 0 cells express TPSAB1/CPA3
            (d10x / "matrix.mtx").write_text(
                "%%MatrixMarket matrix coordinate integer general\n3 3 3\n1 1 600\n1 2 700\n1 3 800\n",
                encoding="utf-8",
            )
            res = pdf.probe_geo_candidate(
                accession="GSE316832",
                target_genes=["TPSAB1", "CPA3"],
                soft_text=GOOD_PAIRED_SOFT,
                matrix_path=d10x,
                lineage_gates={"Mast_Cells": ["TPSAB1", "CPA3"]},
                min_compartment_cells=5,
                fetch_live=False,
            )
            self.assertEqual(res["verdict"], "COMPARTMENT_BLIND")
            self.assertIn("Mast_Cells", res["pooled_matrix_probe"]["failed_compartments"])

    def test_non_geo_database_candidate_passes(self) -> None:
        db_res = pdf.probe_database_candidate(
            accession_or_source="OpenTargets:EFO_0000676",
            target_ids=["ENSG00000165457", "ENSG00000162594"],
            artifact1_identifiers=["PMID:38000001"],
            verified_record_count=2,
        )
        self.assertEqual(db_res["verdict"], "FEASIBLE")
        self.assertTrue(db_res["feasible_for_lock"])

    def test_tar_header_64kb_preview_parses_members_without_full_archive(self) -> None:
        import io
        import tarfile

        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tf:
            for fname, payload in (
                ("GSM8544932_features.tsv.gz", b"fakegz1"),
                ("GSM8544932_barcodes.tsv.gz", b"fakegz2"),
                ("GSM8544932_matrix.mtx.gz", b"fakegz3"),
            ):
                ti = tarfile.TarInfo(name=fname)
                ti.size = len(payload)
                tf.addfile(ti, io.BytesIO(payload))
        members = pdf.parse_tar_member_headers(buf.getvalue()[:4096])
        names = [m["name"] for m in members]
        self.assertEqual(names, ["GSM8544932_features.tsv.gz", "GSM8544932_barcodes.tsv.gz", "GSM8544932_matrix.mtx.gz"])


if __name__ == "__main__":
    unittest.main()
