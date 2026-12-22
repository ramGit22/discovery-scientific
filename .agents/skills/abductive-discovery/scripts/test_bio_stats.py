#!/usr/bin/env python3
"""Unit tests for single-cell QC and donor-pseudobulk NB-GLM toolkit (`bio_stats.py`)."""

from __future__ import annotations

import unittest

try:
    import numpy as np
    from scipy import sparse
    import bio_stats
    HAS_SCI_DEPS = True
except ImportError:  # pragma: no cover
    HAS_SCI_DEPS = False


@unittest.skipUnless(HAS_SCI_DEPS, "Scientific Python stack (numpy/scipy) not installed")
class TestBioStats(unittest.TestCase):
    def test_filtered_10x_qc_flags_mad_doublets_and_cross_lineage_multiplets(self) -> None:
        rng = np.random.default_rng(123)
        n_genes = 450
        n_cells = 80
        symbols = [f"GENE_{i}" for i in range(n_genes)]
        symbols[0] = "KRT5"
        symbols[1] = "KRT14"
        symbols[2] = "PTPRC"
        symbols[3] = "CD3D"
        symbols[4] = "MT-CO1"

        # Baseline valid keratinocytes (express KRT5/KRT14 + ~360 background genes, zero PTPRC/CD3D)
        mat = rng.poisson(2.0, size=(n_genes, n_cells)).astype(np.int64)
        mat[0, :] = 10
        mat[1, :] = 8
        mat[2, :] = 0
        mat[3, :] = 0
        mat[4, :] = 2  # low mito %

        # Cell 0: low-UMI empty droplet -> fails basic_qc
        mat[:, 0] = 0
        mat[0, 0] = 5

        # Cell 1: massive library-size outlier -> flagged by MAD doublet detector
        mat[:, 1] = 250
        mat[2, 1] = 0
        mat[3, 1] = 0
        mat[4, 1] = 5

        # Cell 2 & Cell 3: epithelial + T-cell cross-lineage multiplets
        mat[2, 2] = 6
        mat[3, 2] = 5
        mat[2, 3] = 4
        mat[3, 3] = 4

        res = bio_stats.score_filtered_10x_qc(sparse.csc_matrix(mat), symbols)
        self.assertFalse(res["basic_qc_mask"][0])
        self.assertTrue(res["doublet_mad_mask"][1])
        self.assertFalse(res["keep_singlets_mask"][1])
        self.assertTrue(res["cross_lineage_mask"][2])
        self.assertTrue(res["cross_lineage_mask"][3])
        self.assertFalse(res["keep_singlets_mask"][2])
        self.assertEqual(res["metrics"]["cross_lineage_flagged"], 2)

    def test_donor_pseudobulk_and_nb_glm_detect_true_shift_without_pseudoreplication(self) -> None:
        rng = np.random.default_rng(42)
        # 12 donors (6 case, 6 ctrl), 20 cells per donor -> 240 cells
        donors = [f"D{d:02d}" for d in range(12) for _ in range(20)]
        # Gene 0: 4-fold downregulated in cases (D06..D11); Genes 1..19: constant library background
        mat = rng.poisson(5.0, size=(20, 240)).astype(np.int64)
        for idx, d in enumerate(donors):
            d_num = int(d[1:])
            mat[0, idx] = rng.poisson(2.0 if d_num >= 6 else 8.0)

        pb = bio_stats.aggregate_donor_pseudobulk(sparse.csc_matrix(mat), donors)
        self.assertEqual(len(pb["donors"]), 12)
        self.assertEqual(pb["counts"].shape, (12, 20))

        group = [1 if int(d[1:]) >= 6 else 0 for d in pb["donors"]]
        fit_target = bio_stats.fit_pseudobulk_nb_glm(pb["counts"][:, 0], group, pb["library_sizes"])
        self.assertLess(fit_target["log2FC"], -1.2)
        self.assertLess(fit_target["pvalue"], 0.005)

        # Null gene should not be significant
        fit_null = bio_stats.fit_pseudobulk_nb_glm(pb["counts"][:, 5], group, pb["library_sizes"])
        self.assertGreater(fit_null["pvalue"], 0.05)

    def test_specificity_calibration_and_summary_manifest(self) -> None:
        rng = np.random.default_rng(7)
        bg_stats = np.abs(rng.normal(0.0, 1.0, size=300))
        bg_expr = rng.uniform(1.0, 10.0, size=300)

        # Strong specific target panel + clean housekeeping correlations -> PASS
        cal_pass = bio_stats.run_specificity_calibration(
            target_abs_stats=[4.2, 3.9, 4.5],
            background_abs_stats=bg_stats,
            background_mean_expr=bg_expr,
            target_mean_expr=[3.0, 5.0, 7.0],
            housekeeping_abs_corrs=[0.11, 0.18, 0.21],
        )
        self.assertTrue(cal_pass["passed"])

        # High housekeeping correlation (>= 0.30) -> FAIL even with high stats
        cal_fail_hk = bio_stats.run_specificity_calibration(
            target_abs_stats=[4.2, 3.9, 4.5],
            background_abs_stats=bg_stats,
            background_mean_expr=bg_expr,
            target_mean_expr=[3.0, 5.0, 7.0],
            housekeeping_abs_corrs=[0.45, 0.52, 0.38],
        )
        self.assertFalse(cal_fail_hk["passed"])

        manifest = bio_stats.build_summary_manifest(
            {"gse316832": {"total_qc_cells": 51930, "n_samples": 30}, "gse212447": {"total_qc_cells": 62060, "n_samples": 10}},
            ["Validity Gate failed on CXCL9"],
            compartment_denominators={"GSE316832": {"All_QC_Cells": 51930, "HF_Epi_Core": 12400}},
        )
        self.assertEqual(manifest["combined_qc_cells"], 113990)
        self.assertIn("GSE316832", manifest["cohorts"])
        self.assertEqual(manifest["compartment_denominators"]["GSE316832"]["HF_Epi_Core"], 12400)

    def test_tissue_lineage_profile_and_median_of_ratios_compositional_robustness(self) -> None:
        rng = np.random.default_rng(99)
        n_genes = 420
        n_cells = 40
        symbols = [f"G{i}" for i in range(n_genes)]
        symbols[0], symbols[1] = "CD3D", "TRAC"
        symbols[2], symbols[3] = "MS4A1", "CD79A"
        mat = rng.poisson(2.0, size=(n_genes, n_cells)).astype(np.int64)
        mat[0:4, :] = 0
        mat[0, :] = 8
        mat[1, :] = 6
        # Cell 5 expresses both T-cell and B-cell lineage markers -> cross-lineage doublet under pbmc_blood
        mat[2, 5] = 7
        mat[3, 5] = 5

        qc_pbmc = bio_stats.score_filtered_10x_qc(sparse.csc_matrix(mat), symbols, tissue_profile="pbmc_blood")
        self.assertTrue(qc_pbmc["cross_lineage_mask"][5])
        self.assertEqual(qc_pbmc["metrics"]["cross_lineage_flagged"], 1)

        with self.assertRaises(ValueError):
            bio_stats.score_filtered_10x_qc(sparse.csc_matrix(mat), symbols, tissue_profile="unknown_organ")

        # Compositional bias test: 10 donors (5 ctrl, 5 case), 30 genes.
        # Gene 0 is hyper-abundant in cases; Genes 1..29 are truly unchanged.
        pb_counts = rng.poisson(100, size=(10, 30)).astype(np.int64)
        pb_counts[:5, 0] = 200
        pb_counts[5:, 0] = 8000
        group = [0] * 5 + [1] * 5
        gene_names = [f"GENE_{i}" for i in range(30)]

        de_legacy = bio_stats.fit_pseudobulk_matrix_de(pb_counts, gene_names, group, backend="nb_glm")
        de_mor = bio_stats.fit_pseudobulk_matrix_de(pb_counts, gene_names, group, backend="nb_glm_mor")
        self.assertLess(abs(de_mor["results"]["GENE_5"]["log2FC"]), abs(de_legacy["results"]["GENE_5"]["log2FC"]))
        self.assertLess(abs(de_mor["results"]["GENE_5"]["log2FC"]), 0.25)

        # Requesting pydeseq2 on a 30-gene targeted panel gracefully falls back to nb_glm_mor with explicit reason
        de_py = bio_stats.fit_pseudobulk_matrix_de(pb_counts, gene_names, group, backend="pydeseq2")
        self.assertEqual(de_py["backend_used"], "nb_glm_mor")
        self.assertIsNotNone(de_py["fallback_reason"])


if __name__ == "__main__":
    unittest.main()
