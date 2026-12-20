#!/usr/bin/env python3
"""
Reusable Single-Cell & Bulk Biostatistics Toolkit for Abductive Discovery Critic v1.7.

Designed specifically for public filtered GEO matrices (`matrix.mtx.gz` triplets & bulk tables)
on a standard CPU laptop (no GPU or controlled-access raw FASTQ/BAM files required):
1. `score_filtered_10x_qc`: Upper-tail MAD library-complexity doublet filter + Cross-Lineage
   Co-Expression Multiplet / Ambient-Soup Contamination Index on filtered 10x matrices.
2. `aggregate_donor_pseudobulk`: Strict donor-level raw UMI summation (zero single-cell pseudoreplication).
3. `fit_pseudobulk_nb_glm`: Raw-count Negative-Binomial GLM with log-library-size offsets and moment
   overdispersion estimation (`statsmodels` with pure `numpy`/`scipy` fallback, plus optional `pydeseq2`).
4. `run_specificity_calibration` & `build_summary_manifest`: Standardized expression-matched permutation
   calibration, housekeeping Spearman check, BH-FDR, and `grade_test1_results.json` manifest builder.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
from scipy import sparse, stats

try:
    import statsmodels.api as sm
    HAS_STATSMODELS = True
except ImportError:  # pragma: no cover
    sm = None
    HAS_STATSMODELS = False


DEFAULT_EXCLUSIVE_LINEAGES: dict[str, tuple[str, ...]] = {
    "epithelial": ("KRT5", "KRT14", "KRT15", "EPCAM"),
    "immune_lymphoid": ("PTPRC", "CD3D", "CD3E", "TRAC"),
    "stromal_fibroblast": ("COL1A1", "COL1A2", "DCN", "LUM"),
    "endothelial": ("PECAM1", "VWF", "CLDN5"),
}


def benjamini_hochberg(pvals: Sequence[float]) -> list[float]:
    """Deterministic Benjamini-Hochberg FDR adjustment preserving `NaN` entries."""
    arr = np.asarray(pvals, dtype=float)
    out = np.full(arr.shape, np.nan, dtype=float)
    valid_idx = np.where(np.isfinite(arr))[0]
    m = len(valid_idx)
    if m == 0:
        return out.tolist()
    valid_p = arr[valid_idx]
    order = np.argsort(valid_p)
    ranked_p = valid_p[order]
    adj = np.empty(m, dtype=float)
    running_min = 1.0
    for rank_rev in range(m - 1, -1, -1):
        rank = rank_rev + 1
        val = min(1.0, ranked_p[rank_rev] * m / rank)
        running_min = min(running_min, val)
        adj[rank_rev] = running_min
    inv_order = np.empty(m, dtype=int)
    inv_order[order] = np.arange(m)
    out[valid_idx] = adj[inv_order]
    return out.tolist()


def score_filtered_10x_qc(
    counts_genes_by_cells: sparse.spmatrix | np.ndarray,
    gene_symbols: Sequence[str],
    min_genes: int = 300,
    min_umis: int = 500,
    max_pct_mito: float = 20.0,
    mad_threshold: float = 4.0,
    min_lineage_umis: int = 2,
    exclusive_lineages: dict[str, tuple[str, ...]] | None = None,
) -> dict[str, Any]:
    """
    Perform quality control on a filtered `[n_genes, n_cells]` 10x count matrix:
      - Lower-bound empty/damaged droplet QC (`min_genes`, `min_umis`, `max_pct_mito`)
      - Upper-tail library-complexity MAD filter (`log1p(n_umis)` & `log1p(n_genes)`) for homotypic/heterotypic doublets
      - Cross-lineage co-expression detector (`>= min_lineage_umis` in `>= 2` mutually exclusive lineages)
        to flag heterotypic doublets and severe ambient-RNA soup on filtered GEO uploads.
    """
    mat = sparse.csc_matrix(counts_genes_by_cells) if not sparse.isspmatrix_csc(counts_genes_by_cells) else counts_genes_by_cells
    mat.eliminate_zeros()
    symbols = [str(s).strip().upper() for s in gene_symbols]
    sym_to_idx: dict[str, list[int]] = {}
    for idx, sym in enumerate(symbols):
        sym_to_idx.setdefault(sym, []).append(idx)

    n_raw = int(mat.shape[1])
    if n_raw == 0:
        empty_mask = np.zeros(0, dtype=bool)
        return {
            "keep_singlets_mask": empty_mask,
            "basic_qc_mask": empty_mask,
            "doublet_mad_mask": empty_mask,
            "cross_lineage_mask": empty_mask,
            "metrics": {
                "raw_barcodes": 0,
                "basic_qc_cells": 0,
                "clean_singlets": 0,
                "doublet_mad_flagged": 0,
                "cross_lineage_flagged": 0,
                "cross_lineage_rate_among_basic_qc": 0.0,
                "ambient_soup_warning": False,
            },
        }

    n_genes = np.diff(mat.indptr)
    n_umis = np.asarray(mat.sum(axis=0)).ravel().astype(float)

    mito_rows = [i for i, s in enumerate(symbols) if s.startswith("MT-")]
    if mito_rows:
        mito_umis = np.asarray(mat[mito_rows, :].sum(axis=0)).ravel().astype(float)
        pct_mito = np.where(n_umis > 0, 100.0 * mito_umis / n_umis, 100.0)
    else:
        pct_mito = np.zeros(n_raw, dtype=float)

    basic_qc = (n_genes >= min_genes) & (n_umis >= min_umis) & (pct_mito < max_pct_mito)

    # Upper-tail MAD outlier detection computed within basic-QC-passing barcodes
    doublet_mad = np.zeros(n_raw, dtype=bool)
    if int(basic_qc.sum()) >= 20 and mad_threshold > 0:
        for vec in (np.log1p(n_umis[basic_qc]), np.log1p(n_genes[basic_qc])):
            med = float(np.median(vec))
            mad = float(np.median(np.abs(vec - med)))
            sigma_rob = 1.4826 * mad
            if sigma_rob > 1e-6:
                upper_cut = med + mad_threshold * sigma_rob
                full_vec = np.log1p(n_umis) if vec is not None and np.allclose(vec, np.log1p(n_umis[basic_qc])) else np.log1p(n_genes)
                doublet_mad |= basic_qc & (full_vec > upper_cut)

    # Cross-lineage mutually exclusive marker co-expression
    lineages = exclusive_lineages or DEFAULT_EXCLUSIVE_LINEAGES
    active_lineage_count = np.zeros(n_raw, dtype=int)
    for markers in lineages.values():
        row_ids: list[int] = []
        for m in markers:
            row_ids.extend(sym_to_idx.get(m.upper(), []))
        if not row_ids:
            continue
        lin_umis = np.asarray(mat[sorted(set(row_ids)), :].sum(axis=0)).ravel()
        active_lineage_count += (lin_umis >= min_lineage_umis).astype(int)

    cross_lineage = basic_qc & (active_lineage_count >= 2)
    keep_singlets = basic_qc & (~doublet_mad) & (~cross_lineage)

    n_basic = int(basic_qc.sum())
    cl_rate = float(cross_lineage.sum() / n_basic) if n_basic > 0 else 0.0

    return {
        "keep_singlets_mask": keep_singlets,
        "basic_qc_mask": basic_qc,
        "doublet_mad_mask": doublet_mad,
        "cross_lineage_mask": cross_lineage,
        "metrics": {
            "raw_barcodes": n_raw,
            "basic_qc_cells": n_basic,
            "clean_singlets": int(keep_singlets.sum()),
            "doublet_mad_flagged": int(doublet_mad.sum()),
            "cross_lineage_flagged": int(cross_lineage.sum()),
            "cross_lineage_rate_among_basic_qc": round(cl_rate, 5),
            "ambient_soup_warning": bool(cl_rate > 0.08),
        },
    }


def aggregate_donor_pseudobulk(
    counts_genes_by_cells: sparse.spmatrix | np.ndarray,
    donor_ids: Sequence[str],
    cell_mask: np.ndarray | None = None,
    min_cells_per_donor: int = 5,
) -> dict[str, Any]:
    """
    Aggregate raw integer UMI counts per biological donor (`[n_donors, n_genes]`) to prevent
    single-cell pseudoreplication while preserving exact count totals for NB-GLM offsets.
    """
    mat = sparse.csc_matrix(counts_genes_by_cells)
    donors = np.asarray([str(d) for d in donor_ids])
    if mat.shape[1] != len(donors):
        raise ValueError(f"Column count ({mat.shape[1]}) does not match donor_ids length ({len(donors)}).")

    if cell_mask is not None:
        mask = np.asarray(cell_mask, dtype=bool)
        mat = mat[:, mask]
        donors = donors[mask]

    unique_donors = sorted(set(donors.tolist()))
    kept_donors: list[str] = []
    rows_counts: list[np.ndarray] = []
    cell_totals: list[int] = []

    for d in unique_donors:
        d_idx = np.where(donors == d)[0]
        if len(d_idx) < min_cells_per_donor:
            continue
        summed = np.asarray(mat[:, d_idx].sum(axis=1)).ravel().astype(np.int64)
        kept_donors.append(d)
        rows_counts.append(summed)
        cell_totals.append(int(len(d_idx)))

    if not rows_counts:
        pb_mat = np.zeros((0, mat.shape[0]), dtype=np.int64)
    else:
        pb_mat = np.vstack(rows_counts)

    lib_sizes = pb_mat.sum(axis=1).astype(np.int64) if pb_mat.size else np.zeros(0, dtype=np.int64)
    return {
        "donors": kept_donors,
        "counts": pb_mat,  # shape: [n_donors, n_genes]
        "cells_per_donor": cell_totals,
        "library_sizes": lib_sizes,
    }


def _fallback_log2cpm_ols(
    y_counts: np.ndarray,
    group_binary: np.ndarray,
    library_sizes: np.ndarray,
    covariates: np.ndarray | None = None,
) -> dict[str, Any]:
    """Conservative donor-level log2(CPM + 1) OLS / Welch fallback when NB-GLM is underdetermined."""
    cpm = (y_counts.astype(float) / np.maximum(library_sizes.astype(float), 1.0)) * 1e6
    y_log = np.log2(cpm + 1.0)
    g = group_binary.astype(float)

    n1 = int(np.sum(g == 1))
    n0 = int(np.sum(g == 0))
    if n1 < 2 or n0 < 2:
        return {
            "method": "underpowered_n<2",
            "log2FC": float("nan"),
            "se_log2FC": float("nan"),
            "stat": float("nan"),
            "pvalue": float("nan"),
            "dispersion_alpha": float("nan"),
            "n_case": n1,
            "n_ctrl": n0,
        }

    cols = [np.ones_like(g), g]
    if covariates is not None and covariates.size > 0:
        cov = np.atleast_2d(covariates.astype(float))
        if cov.shape[0] != len(g):
            cov = cov.T
        cols.extend([cov[:, j] for j in range(cov.shape[1])])
    X = np.column_stack(cols)
    df_resid = len(y_log) - X.shape[1]
    if df_resid < 1:
        res_w = stats.ttest_ind(y_log[g == 1], y_log[g == 0], equal_var=False)
        lfc = float(np.mean(y_log[g == 1]) - np.mean(y_log[g == 0]))
        return {
            "method": "welch_log2cpm_fallback",
            "log2FC": lfc,
            "se_log2FC": float("nan"),
            "stat": float(res_w.statistic),
            "pvalue": float(res_w.pvalue),
            "dispersion_alpha": float("nan"),
            "n_case": n1,
            "n_ctrl": n0,
        }

    beta, _, rank, _ = np.linalg.lstsq(X, y_log, rcond=None)
    if rank < X.shape[1]:
        res_w = stats.ttest_ind(y_log[g == 1], y_log[g == 0], equal_var=False)
        return {
            "method": "welch_log2cpm_rank_deficient",
            "log2FC": float(np.mean(y_log[g == 1]) - np.mean(y_log[g == 0])),
            "se_log2FC": float("nan"),
            "stat": float(res_w.statistic),
            "pvalue": float(res_w.pvalue),
            "dispersion_alpha": float("nan"),
            "n_case": n1,
            "n_ctrl": n0,
        }

    resid = y_log - X @ beta
    s2 = float(np.sum(resid ** 2) / df_resid)
    cov_beta = s2 * np.linalg.pinv(X.T @ X)
    se = float(math.sqrt(max(cov_beta[1, 1], 1e-18)))
    t_stat = float(beta[1] / se)
    pval = float(2.0 * stats.t.sf(abs(t_stat), df=df_resid))
    return {
        "method": "ols_log2cpm_fallback",
        "log2FC": float(beta[1]),
        "se_log2FC": se,
        "stat": t_stat,
        "pvalue": pval,
        "dispersion_alpha": float("nan"),
        "n_case": n1,
        "n_ctrl": n0,
    }


def fit_pseudobulk_nb_glm(
    y_counts: Sequence[int | float],
    group_binary: Sequence[int],
    library_sizes: Sequence[int | float],
    covariates: np.ndarray | None = None,
    min_donors_per_group: int = 3,
    prior_count: float = 0.5,
) -> dict[str, Any]:
    """
    Fit a donor-level Negative-Binomial GLM on raw pseudobulk integer counts with log-library-size
    offset (`log(library_sizes)`):
      1. Estimates overdispersion `alpha` (`Var(Y) = mu + alpha * mu^2`) via method-of-moments
         from a preliminary Poisson offset GLM.
      2. Fits Negative-Binomial GLM (`statsmodels` when available) with residual-df t-distribution
         p-value calibration to avoid anti-conservative small-sample Wald z inflation.
      3. Gracefully falls back to donor-level `log2(CPM + 1)` OLS/Welch when `n < min_donors_per_group`,
         total counts are near-zero, or quasi-complete separation occurs.
    """
    y = np.asarray(y_counts, dtype=float)
    g = np.asarray(group_binary, dtype=int)
    lib = np.maximum(np.asarray(library_sizes, dtype=float), 1.0)

    n1 = int(np.sum(g == 1))
    n0 = int(np.sum(g == 0))
    if n1 < min_donors_per_group or n0 < min_donors_per_group or not HAS_STATSMODELS:
        return _fallback_log2cpm_ols(y, g, lib, covariates=covariates)

    if np.sum(y > 0) < 2 or np.all(y == 0):
        return {
            "method": "nb_glm_all_zero",
            "log2FC": 0.0,
            "se_log2FC": float("nan"),
            "stat": 0.0,
            "pvalue": 1.0,
            "dispersion_alpha": 0.0,
            "n_case": n1,
            "n_ctrl": n0,
        }

    # Add small library-proportional prior count only if one group is completely zero (prevents infinite log2FC)
    y_work = y.copy()
    if np.sum(y[g == 1]) == 0 or np.sum(y[g == 0]) == 0:
        lib_scale = lib / float(np.median(lib))
        y_work = y_work + prior_count * lib_scale

    cols = [np.ones(len(g), dtype=float), g.astype(float)]
    if covariates is not None and np.asarray(covariates).size > 0:
        cov = np.atleast_2d(np.asarray(covariates, dtype=float))
        if cov.shape[0] != len(g):
            cov = cov.T
        for j in range(cov.shape[1]):
            cvec = cov[:, j]
            if np.std(cvec) > 1e-8:
                cols.append((cvec - np.mean(cvec)) / np.std(cvec))
    X = np.column_stack(cols)
    df_resid = len(y_work) - X.shape[1]
    if df_resid < 2:
        return _fallback_log2cpm_ols(y, g, lib, covariates=covariates)

    offset = np.log(lib)
    try:
        pois_res = sm.GLM(y_work, X, family=sm.families.Poisson(), offset=offset).fit(maxiter=100, disp=0)
        mu = np.maximum(pois_res.mu, 1e-8)
        # Cameron-Trivedi / moments dispersion estimator
        numer = np.sum(((y_work - mu) ** 2 - mu))
        denom = np.sum(mu ** 2)
        alpha_hat = float(np.clip(numer / max(denom, 1e-8), 1e-4, 10.0))

        nb_res = sm.GLM(
            y_work,
            X,
            family=sm.families.NegativeBinomial(alpha=alpha_hat),
            offset=offset,
        ).fit(maxiter=100, disp=0)

        beta_ln = float(nb_res.params[1])
        se_ln = float(nb_res.bse[1])
        if not (math.isfinite(beta_ln) and math.isfinite(se_ln) and se_ln > 0 and abs(beta_ln) < 25.0):
            return _fallback_log2cpm_ols(y, g, lib, covariates=covariates)

        ln2 = math.log(2.0)
        log2_fc = beta_ln / ln2
        se_log2 = se_ln / ln2
        stat_val = beta_ln / se_ln
        # Use residual-df Student-t reference rather than asymptotic normal z to protect small donor n
        pval = float(2.0 * stats.t.sf(abs(stat_val), df=df_resid))
        return {
            "method": "nb_glm_offset_t",
            "log2FC": round(log2_fc, 6),
            "se_log2FC": round(se_log2, 6),
            "stat": round(stat_val, 6),
            "pvalue": pval,
            "dispersion_alpha": round(alpha_hat, 6),
            "df_resid": int(df_resid),
            "n_case": n1,
            "n_ctrl": n0,
        }
    except Exception:
        return _fallback_log2cpm_ols(y, g, lib, covariates=covariates)


def run_specificity_calibration(
    target_abs_stats: Sequence[float],
    background_abs_stats: np.ndarray,
    background_mean_expr: np.ndarray,
    target_mean_expr: Sequence[float],
    housekeeping_abs_corrs: Sequence[float] | None = None,
    max_hk_median_abs_r: float = 0.30,
    n_perm: int = 1000,
    n_bins: int = 10,
    seed: int = 42,
) -> dict[str, Any]:
    """
    Dual Negative-Control & Background Specificity Calibration:
      1. Expression-bin-matched random gene-set permutation test (`SEED = 42`, `N = 1000`).
      2. Optional housekeeping Spearman correlation ceiling (`median |r| < 0.30`).
    """
    rng = np.random.default_rng(seed)
    t_stats = np.asarray(target_abs_stats, dtype=float)
    t_expr = np.asarray(target_mean_expr, dtype=float)
    bg_stats = np.asarray(background_abs_stats, dtype=float)
    bg_expr = np.asarray(background_mean_expr, dtype=float)

    valid_t = np.isfinite(t_stats) & np.isfinite(t_expr)
    valid_bg = np.isfinite(bg_stats) & np.isfinite(bg_expr)
    t_stats = np.abs(t_stats[valid_t])
    t_expr = t_expr[valid_t]
    bg_stats = np.abs(bg_stats[valid_bg])
    bg_expr = bg_expr[valid_bg]

    if len(t_stats) == 0 or len(bg_stats) < max(20, len(t_stats)):
        p_perm = 1.0
        obs_mean = float(np.mean(t_stats)) if len(t_stats) else 0.0
    else:
        obs_mean = float(np.mean(t_stats))
        quantiles = np.linspace(0.0, 1.0, n_bins + 1)
        edges = np.unique(np.quantile(bg_expr, quantiles))
        if len(edges) <= 2:
            bin_pools = [bg_stats]
            t_bins = np.zeros(len(t_expr), dtype=int)
        else:
            bg_bin_idx = np.clip(np.digitize(bg_expr, edges[1:-1], right=True), 0, len(edges) - 2)
            t_bins = np.clip(np.digitize(t_expr, edges[1:-1], right=True), 0, len(edges) - 2)
            bin_pools = [
                bg_stats[bg_bin_idx == b] if np.any(bg_bin_idx == b) else bg_stats
                for b in range(len(edges) - 1)
            ]

        exceed = 0
        for _ in range(n_perm):
            draws = [float(rng.choice(bin_pools[b])) for b in t_bins]
            if float(np.mean(draws)) >= obs_mean:
                exceed += 1
        p_perm = float((exceed + 1) / (n_perm + 1))

    hk_pass = True
    hk_med: float | None = None
    if housekeeping_abs_corrs is not None and len(housekeeping_abs_corrs) > 0:
        hk_arr = np.abs(np.asarray(housekeeping_abs_corrs, dtype=float))
        hk_arr = hk_arr[np.isfinite(hk_arr)]
        if len(hk_arr) > 0:
            hk_med = float(np.median(hk_arr))
            hk_pass = hk_med < max_hk_median_abs_r

    passed = (p_perm < 0.05) and hk_pass
    return {
        "passed": bool(passed),
        "p_perm": round(p_perm, 6),
        "observed_mean_abs_stat": round(obs_mean, 6),
        "housekeeping_median_abs_r": round(hk_med, 6) if hk_med is not None else None,
        "housekeeping_gate_passed": bool(hk_pass),
        "n_perm": int(n_perm),
        "seed": int(seed),
    }


def build_summary_manifest(
    cohorts: dict[str, dict[str, int]],
    disqualifying_caveats: Sequence[str],
) -> dict[str, Any]:
    """
    Construct canonical `summary_manifest` block for `grade_test1_results.json`,
    compatible with `check_artifact.py` and `render_external_doc.py`.
    """
    norm_cohorts: dict[str, dict[str, int]] = {}
    combined_cells = 0
    for cid, info in cohorts.items():
        cells = int(info["total_qc_cells"])
        samples = int(info["n_samples"])
        norm_cohorts[str(cid).upper()] = {
            "total_qc_cells": cells,
            "n_samples": samples,
        }
        combined_cells += cells
    return {
        "cohorts": norm_cohorts,
        "combined_qc_cells": int(combined_cells),
        "disqualifying_caveats": [str(c) for c in disqualifying_caveats],
    }
