#!/usr/bin/env python3
"""
Pre-Registered Engine 4 (GRADE) Statistical Analysis Script — Round 2
Executes Test #1A (GSE316832) and Test #1B (GSE212447) single-cell pseudobulk,
STAT1+KRT35-adjusted OLS, STAT1==0 epithelial sub-gating, within-donor paired LS-NL,
non-diluted Mast_Cells analysis, IL15RA-DC3 IL15 polarity, and Dual Specificity Calibration.

Deterministic seed: SEED = 42, N_PERM = 1000.
Offline-compatible: uses ONLY Python stdlib + numpy, scipy, pandas.
"""

from __future__ import annotations

import glob
import gzip
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import io as sp_io
from scipy import sparse, stats

SEED = 42
N_PERM = 1000

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "test_1"
OUT_DIR = Path(__file__).resolve().parent
LOCK_PATH = OUT_DIR / "test1_protocol.lock.json"
OUT_JSON = OUT_DIR / "grade_test1_results.json"


def parse_series_matrix_samples(gz_path: Path) -> pd.DataFrame:
    """Parse GSM sample metadata from a GEO series_matrix.txt.gz file."""
    rows: dict[str, list[str]] = {}
    char_rows: list[list[str]] = []
    with gzip.open(gz_path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.startswith("!Sample_"):
                if line.startswith("!series_matrix_table_begin"):
                    break
                continue
            parts = [p.strip().strip('"') for p in line.rstrip("\r\n").split("\t")]
            key = parts[0]
            vals = parts[1:]
            if key == "!Sample_characteristics_ch1":
                char_rows.append(vals)
            else:
                rows[key] = vals

    n = len(rows.get("!Sample_geo_accession", []))
    records = []
    for i in range(n):
        rec = {
            "gsm": rows["!Sample_geo_accession"][i],
            "title": rows.get("!Sample_title", [""] * n)[i],
            "source_name": rows.get("!Sample_source_name_ch1", [""] * n)[i],
            "suppl_1": rows.get("!Sample_supplementary_file_1", [""] * n)[i],
        }
        for c_idx, c_vals in enumerate(char_rows):
            val = c_vals[i] if i < len(c_vals) else ""
            if ":" in val:
                ck, cv = val.split(":", 1)
                ck = ck.strip().lower().replace(" ", "_")
                rec[f"char_{ck}"] = cv.strip()
            else:
                rec[f"char_{c_idx}"] = val
        records.append(rec)
    return pd.DataFrame(records)


def load_10x_sample(
    gsm: str,
    raw_dir: Path,
    mito_idx_cache: dict[str, np.ndarray] | None = None,
) -> tuple[sparse.csc_matrix, pd.DataFrame, dict]:
    """
    Load a single 10x sample cleanly using sparse CSC matrix.
    Immediately filters barcodes by uniform QC:
      n_genes >= 300, n_UMIs >= 500, pct_mito < 20.0
    before returning the sliced sparse matrix.
    """
    feat_files = sorted(raw_dir.glob(f"{gsm}_*features.tsv.gz"))
    bc_files = sorted(raw_dir.glob(f"{gsm}_*barcodes.tsv.gz"))
    mtx_files = sorted(raw_dir.glob(f"{gsm}_*matrix.mtx.gz"))
    if not (feat_files and bc_files and mtx_files):
        raise FileNotFoundError(f"Missing 10x triplet for {gsm} in {raw_dir}")

    feat_df = pd.read_csv(feat_files[0], sep="\t", header=None)
    feat_df.columns = ["ensembl", "symbol", "feature_type"][: feat_df.shape[1]]

    # Load sparse matrix directly in CSC (columns = barcodes)
    with gzip.open(mtx_files[0], "rb") as f_mtx:
        mat = sp_io.mmread(f_mtx).tocsc()
    mat.eliminate_zeros()

    n_raw_barcodes = mat.shape[1]
    n_genes = np.diff(mat.indptr)
    n_umis = np.asarray(mat.sum(axis=0)).ravel()

    mito_mask = feat_df["symbol"].astype(str).str.startswith("MT-").to_numpy()
    mito_umis = np.asarray(mat[mito_mask, :].sum(axis=0)).ravel()
    pct_mito = np.where(n_umis > 0, 100.0 * mito_umis / n_umis, 100.0)

    keep = (n_genes >= 300) & (n_umis >= 500) & (pct_mito < 20.0)
    mat_qc = mat[:, keep].tocsc()

    qc_stats = {
        "gsm": gsm,
        "raw_barcodes": int(n_raw_barcodes),
        "qc_cells": int(keep.sum()),
        "median_genes_qc": float(np.median(n_genes[keep])) if keep.any() else 0.0,
        "median_umis_qc": float(np.median(n_umis[keep])) if keep.any() else 0.0,
        "median_pct_mito_qc": float(np.median(pct_mito[keep])) if keep.any() else 0.0,
    }
    return mat_qc, feat_df, qc_stats


def get_gene_vec(mat_csc: sparse.csc_matrix, row_idx: int) -> np.ndarray:
    """Return dense 1D vector of counts across QC-passing cells for a single gene row."""
    return np.asarray(mat_csc[row_idx, :].toarray()).ravel()


def gate_compartments(mat_csc: sparse.csc_matrix, sym_to_idx: dict[str, int]) -> dict[str, np.ndarray]:
    """Apply exact locked cell-type gates from advance_brief.md / test1_protocol.lock.json."""
    req = [
        "KRT5", "KRT14", "KRT1", "SOX9", "KRT15", "CD200", "KRT35",
        "PTPRC", "COL1A1", "PECAM1", "TPSAB1", "CPA3", "KIT",
        "CD3D", "LAMP3", "FSCN1", "LYZ", "CD8A", "STAT1",
    ]
    g = {k: get_gene_vec(mat_csc, sym_to_idx[k]) for k in req}

    non_imm_stroma = (g["PTPRC"] == 0) & (g["COL1A1"] == 0) & (g["PECAM1"] == 0)
    hf_epi_core = (
        ((g["KRT5"] > 0) | (g["KRT14"] > 0))
        & ((g["SOX9"] > 0) | (g["KRT15"] > 0) | (g["CD200"] > 0) | (g["KRT35"] > 0))
        & non_imm_stroma
    )
    hf_epi_stat1_zero = hf_epi_core & (g["STAT1"] == 0)
    total_kc = ((g["KRT5"] > 0) | (g["KRT14"] > 0)) & non_imm_stroma
    total_kc_k1 = ((g["KRT5"] > 0) | (g["KRT14"] > 0) | (g["KRT1"] > 0)) & non_imm_stroma

    mast_cells = (
        (g["TPSAB1"] > 0)
        & ((g["CPA3"] > 0) | (g["KIT"] > 0))
        & (g["PTPRC"] > 0)
        & (g["CD3D"] == 0)
        & (g["KRT5"] == 0)
    )
    myeloid_dc3 = (
        ((g["LAMP3"] > 0) | (g["FSCN1"] > 0) | (g["LYZ"] > 0))
        & (g["PTPRC"] > 0)
        & (g["CD3D"] == 0)
        & (g["TPSAB1"] == 0)
        & (g["KRT5"] == 0)
    )
    myeloid_dc3_strict = (
        ((g["LAMP3"] > 0) | (g["FSCN1"] > 0))
        & (g["PTPRC"] > 0)
        & (g["CD3D"] == 0)
        & (g["TPSAB1"] == 0)
        & (g["KRT5"] == 0)
    )
    cd8_t = (
        (g["CD3D"] > 0)
        & (g["CD8A"] > 0)
        & (g["KRT5"] == 0)
        & (g["TPSAB1"] == 0)
    )
    immune_cells = g["PTPRC"] > 0
    non_immune_cells = g["PTPRC"] == 0
    all_cells = np.ones(mat_csc.shape[1], dtype=bool)

    return {
        "All_QC_Cells": all_cells,
        "Immune_Cells": immune_cells,
        "NonImmune_Cells": non_immune_cells,
        "HF_Epi_Core": hf_epi_core,
        "HF_Epi_STAT1_Zero": hf_epi_stat1_zero,
        "Total_Keratinocyte": total_kc,
        "Total_Keratinocyte_K1": total_kc_k1,
        "Mast_Cells": mast_cells,
        "Myeloid_DC3": myeloid_dc3,
        "Myeloid_DC3_Strict": myeloid_dc3_strict,
        "CD8_T_Cells": cd8_t,
    }


def process_cohort(
    cohort_name: str,
    meta_df: pd.DataFrame,
    raw_dir: Path,
    track_genes: list[str],
) -> dict:
    """Load all GSM samples in a cohort, compute compartment pseudobulk log2(CPM+1), cell counts, and detection %."""
    qc_records = []
    comp_names = [
        "All_QC_Cells", "Immune_Cells", "NonImmune_Cells",
        "HF_Epi_Core", "HF_Epi_STAT1_Zero", "Total_Keratinocyte", "Total_Keratinocyte_K1",
        "Mast_Cells", "Myeloid_DC3", "Myeloid_DC3_Strict", "CD8_T_Cells",
    ]
    # Store full-transcriptome log2(CPM+1) for HF_Epi_Core and All_QC_Cells,
    # and tracked-gene log2(CPM+1) + cell pct positive for all compartments
    pb_full: dict[str, dict[str, np.ndarray]] = {"HF_Epi_Core": {}, "All_QC_Cells": {}}
    pb_tracked: dict[str, dict[str, dict[str, float]]] = {c: {} for c in comp_names}
    pct_pos_tracked: dict[str, dict[str, dict[str, float]]] = {c: {} for c in comp_names}
    cell_counts: dict[str, dict[str, int]] = {}

    ref_features = None
    sym_to_idx = None

    for _, row in meta_df.iterrows():
        gsm = row["gsm"]
        mat_qc, feat_df, qc = load_10x_sample(gsm, raw_dir)
        if ref_features is None:
            ref_features = feat_df.copy()
            # Map unique symbols (all 45 target/gate genes are unique)
            sym_to_idx = {}
            for idx, sym in enumerate(feat_df["symbol"].astype(str)):
                if sym not in sym_to_idx:
                    sym_to_idx[sym] = idx
        else:
            if not (feat_df["ensembl"].values == ref_features["ensembl"].values).all():
                raise ValueError(f"Feature mismatch in {gsm}")

        masks = gate_compartments(mat_qc, sym_to_idx)
        counts_row = {c: int(masks[c].sum()) for c in comp_names}
        cell_counts[gsm] = counts_row
        qc_rec = dict(row)
        qc_rec.update(qc)
        qc_rec.update({f"n_{c}": counts_row[c] for c in comp_names})
        qc_records.append(qc_rec)

        track_idxs = [sym_to_idx[g] for g in track_genes]

        for c in comp_names:
            m = masks[c]
            n_c = int(m.sum())
            if n_c == 0:
                pb_tracked[c][gsm] = {g: np.nan for g in track_genes}
                pct_pos_tracked[c][gsm] = {g: np.nan for g in track_genes}
                continue
            sub = mat_qc[:, m]
            sum_vec = np.asarray(sub.sum(axis=1)).ravel().astype(np.float64)
            tot_umi = sum_vec.sum()
            if tot_umi <= 0:
                pb_tracked[c][gsm] = {g: np.nan for g in track_genes}
                pct_pos_tracked[c][gsm] = {g: np.nan for g in track_genes}
                continue
            log2_cpm = np.log2((sum_vec / tot_umi) * 1e6 + 1.0)
            pb_tracked[c][gsm] = {g: float(log2_cpm[sym_to_idx[g]]) for g in track_genes}

            # % cells with > 0 UMI for each tracked gene
            sub_track = sub[track_idxs, :]
            pos_counts = np.asarray((sub_track > 0).sum(axis=1)).ravel()
            pct_pos_tracked[c][gsm] = {
                g: float(100.0 * pos_counts[i] / n_c) for i, g in enumerate(track_genes)
            }

            if c in pb_full:
                pb_full[c][gsm] = log2_cpm

    return {
        "cohort": cohort_name,
        "meta_qc": pd.DataFrame(qc_records),
        "features": ref_features,
        "sym_to_idx": sym_to_idx,
        "pb_full": pb_full,
        "pb_tracked": pb_tracked,
        "pct_pos_tracked": pct_pos_tracked,
        "cell_counts": cell_counts,
    }


def welch_test_vec(case_vals: np.ndarray, ctrl_vals: np.ndarray) -> dict:
    """Compute mean difference, Welch t, p-value, and Mann-Whitney U p-value."""
    case_vals = case_vals[np.isfinite(case_vals)]
    ctrl_vals = ctrl_vals[np.isfinite(ctrl_vals)]
    n1, n0 = len(case_vals), len(ctrl_vals)
    if n1 < 2 or n0 < 2:
        return {
            "n_case": int(n1), "n_ctrl": int(n0),
            "mean_case": float(np.mean(case_vals)) if n1 else np.nan,
            "mean_ctrl": float(np.mean(ctrl_vals)) if n0 else np.nan,
            "log2FC": float(np.mean(case_vals) - np.mean(ctrl_vals)) if (n1 and n0) else np.nan,
            "t_stat": np.nan, "p_welch": np.nan, "p_mwu": np.nan,
        }
    diff = float(np.mean(case_vals) - np.mean(ctrl_vals))
    t_res = stats.ttest_ind(case_vals, ctrl_vals, equal_var=False)
    try:
        mwu_res = stats.mannwhitneyu(case_vals, ctrl_vals, alternative="two-sided")
        p_mwu = float(mwu_res.pvalue)
    except Exception:
        p_mwu = np.nan
    return {
        "n_case": int(n1),
        "n_ctrl": int(n0),
        "mean_case": float(np.mean(case_vals)),
        "mean_ctrl": float(np.mean(ctrl_vals)),
        "log2FC": diff,
        "t_stat": float(t_res.statistic) if np.isfinite(t_res.statistic) else 0.0,
        "p_welch": float(t_res.pvalue) if np.isfinite(t_res.pvalue) else 1.0,
        "p_mwu": p_mwu,
    }


def ols_covariate_test(
    y: np.ndarray,
    cond: np.ndarray,
    covars: np.ndarray,
) -> dict:
    """
    Fit y = beta0 + beta1 * cond + X_covars * beta_c + eps via OLS.
    Returns beta1 (log2FC_adj), se1, t_stat, p_val, df.
    """
    mask = np.isfinite(y) & np.isfinite(cond) & np.all(np.isfinite(covars), axis=1)
    y_m = y[mask]
    X = np.column_stack([np.ones(mask.sum()), cond[mask], covars[mask]])
    n, p = X.shape
    if n <= p:
        return {"n": int(n), "df": int(n - p), "beta1": np.nan, "se1": np.nan, "t_stat": np.nan, "p_val": np.nan}
    beta, _, rank, _ = np.linalg.lstsq(X, y_m, rcond=None)
    if rank < p:
        return {"n": int(n), "df": int(n - p), "beta1": np.nan, "se1": np.nan, "t_stat": np.nan, "p_val": np.nan}
    resid = y_m - X @ beta
    df = n - p
    s2 = float((resid @ resid) / df)
    cov_b = s2 * np.linalg.pinv(X.T @ X)
    se1 = float(np.sqrt(max(cov_b[1, 1], 0.0)))
    if se1 <= 1e-12:
        t_val = 0.0
        p_val = 1.0
    else:
        t_val = float(beta[1] / se1)
        p_val = float(2.0 * stats.t.sf(abs(t_val), df=df))
    return {
        "n": int(n),
        "df": int(df),
        "beta1": float(beta[1]),
        "se1": se1,
        "t_stat": t_val,
        "p_val": p_val,
    }


def paired_test_vec(ls_vals: np.ndarray, nl_vals: np.ndarray) -> dict:
    diffs = ls_vals - nl_vals
    diffs = diffs[np.isfinite(diffs)]
    n = len(diffs)
    if n < 2:
        return {"n_pairs": int(n), "mean_diff": np.nan, "t_stat": np.nan, "p_paired": np.nan, "p_wilcoxon": np.nan}
    t_res = stats.ttest_rel(ls_vals, nl_vals)
    try:
        w_res = stats.wilcoxon(diffs)
        p_w = float(w_res.pvalue)
    except Exception:
        p_w = np.nan
    return {
        "n_pairs": int(n),
        "mean_diff": float(np.mean(diffs)),
        "t_stat": float(t_res.statistic) if np.isfinite(t_res.statistic) else 0.0,
        "p_paired": float(t_res.pvalue) if np.isfinite(t_res.pvalue) else 1.0,
        "p_wilcoxon": p_w,
    }


def apply_bh(pvals: list[float]) -> list[float]:
    arr = np.array(pvals, dtype=np.float64)
    out = np.full_like(arr, np.nan)
    valid = np.isfinite(arr)
    if valid.any():
        out[valid] = stats.false_discovery_control(arr[valid], method="bh")
    return [float(x) if np.isfinite(x) else np.nan for x in out]


def vectorized_ols_t_matrix(
    Y: np.ndarray,
    cond: np.ndarray,
    covars: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Fast vectorized OLS across all genes (rows = samples, cols = genes).
    Returns (beta1, t_stats) for cond.
    """
    if covars is None or covars.shape[1] == 0:
        X = np.column_stack([np.ones(len(cond)), cond])
    else:
        X = np.column_stack([np.ones(len(cond)), cond, covars])
    n, p = X.shape
    df = n - p
    XtX_inv = np.linalg.pinv(X.T @ X)
    proj = XtX_inv @ X.T  # (p, n)
    betas = proj @ Y      # (p, G)
    resid = Y - X @ betas
    s2 = np.sum(resid ** 2, axis=0) / df
    se1 = np.sqrt(np.maximum(s2 * XtX_inv[1, 1], 1e-24))
    t_stats = np.where(se1 > 1e-12, betas[1, :] / se1, 0.0)
    return betas[1, :], t_stats


def run_permutation_calibration(
    cohort_data: dict,
    retained_gsms_nl_hc: list[str],
    cond_nl_hc: np.ndarray,
    retained_gsms_ls_hc: list[str],
    cond_ls_hc: np.ndarray,
    epi6_genes: list[str],
    seed: int = SEED,
    n_perm: int = N_PERM,
) -> dict:
    """
    Execute N=1,000 expression-decile-matched permutation rank test inside GSE316832 HF_Epi_Core.
    Detected genes: mean log2(CPM+1) >= 0.25 across retained HF_Epi_Core donors.
    """
    rng = np.random.default_rng(seed)
    feat_df = cohort_data["features"]
    sym_to_idx = cohort_data["sym_to_idx"]
    pb_full = cohort_data["pb_full"]["HF_Epi_Core"]

    all_retained = sorted(set(retained_gsms_nl_hc) | set(retained_gsms_ls_hc))
    mat_all = np.vstack([pb_full[g] for g in all_retained])  # (n_samples, n_features)
    mean_expr = mat_all.mean(axis=0)

    # Unique symbol mask (keep first occurrence of each symbol; all 35 locked genes are unique)
    _, first_idx = np.unique(feat_df["symbol"].astype(str).values, return_index=True)
    first_idx = np.sort(first_idx)

    detected_mask = mean_expr[first_idx] >= 0.25
    pool_idxs = first_idx[detected_mask]
    pool_means = mean_expr[pool_idxs]
    # Bin detected genes into 10 expression deciles
    decile_edges = np.quantile(pool_means, np.linspace(0, 1, 11))
    decile_edges[-1] += 1e-9
    pool_deciles = np.digitize(pool_means, decile_edges[1:-1], right=False)  # 0..9

    # Map each of the 6 Model 1B epithelial genes to its expression decile
    target_idxs = np.array([sym_to_idx[g] for g in epi6_genes], dtype=int)
    target_means = mean_expr[target_idxs]
    target_deciles = np.digitize(target_means, decile_edges[1:-1], right=False)

    # Precompute t-stats across the entire feature matrix for speed
    # 1) NL vs HC (unadjusted & STAT1+KRT35-adjusted)
    Y_nl = np.vstack([pb_full[g] for g in retained_gsms_nl_hc])
    stat1_idx = sym_to_idx["STAT1"]
    krt35_idx = sym_to_idx["KRT35"]
    cov_nl = np.column_stack([Y_nl[:, stat1_idx], Y_nl[:, krt35_idx]])
    _, t_nl_unadj = vectorized_ols_t_matrix(Y_nl, cond_nl_hc, None)
    _, t_nl_adj = vectorized_ols_t_matrix(Y_nl, cond_nl_hc, cov_nl)

    # 2) LS vs HC (STAT1+KRT35-adjusted)
    Y_ls = np.vstack([pb_full[g] for g in retained_gsms_ls_hc])
    cov_ls = np.column_stack([Y_ls[:, stat1_idx], Y_ls[:, krt35_idx]])
    _, t_ls_adj = vectorized_ols_t_matrix(Y_ls, cond_ls_hc, cov_ls)

    decile_pools = {d: pool_idxs[pool_deciles == d] for d in range(10)}

    # Draw N_PERM expression-decile-matched 6-gene sets
    perm_nl_unadj = np.zeros(n_perm)
    perm_nl_adj = np.zeros(n_perm)
    perm_ls_adj = np.zeros(n_perm)

    for p_i in range(n_perm):
        drawn = []
        used = set()
        for d in target_deciles:
            candidates = decile_pools[int(d)]
            # Sample without replacement within draw
            for _ in range(50):
                pick = int(rng.choice(candidates))
                if pick not in used:
                    drawn.append(pick)
                    used.add(pick)
                    break
            else:
                drawn.append(int(rng.choice(candidates)))
        d_arr = np.array(drawn, dtype=int)
        perm_nl_unadj[p_i] = np.mean(np.abs(t_nl_unadj[d_arr]))
        perm_nl_adj[p_i] = np.mean(np.abs(t_nl_adj[d_arr]))
        perm_ls_adj[p_i] = np.mean(np.abs(t_ls_adj[d_arr]))

    obs_nl_unadj = float(np.mean(np.abs(t_nl_unadj[target_idxs])))
    obs_nl_adj = float(np.mean(np.abs(t_nl_adj[target_idxs])))
    obs_ls_adj = float(np.mean(np.abs(t_ls_adj[target_idxs])))

    return {
        "n_pool_detected_genes": int(len(pool_idxs)),
        "n_perm": int(n_perm),
        "seed": int(seed),
        "target_mean_log2cpm": {epi6_genes[i]: float(target_means[i]) for i in range(len(epi6_genes))},
        "target_decile": {epi6_genes[i]: int(target_deciles[i]) for i in range(len(epi6_genes))},
        "target_detected_ge_025": {epi6_genes[i]: bool(target_means[i] >= 0.25) for i in range(len(epi6_genes))},
        "nl_vs_hc_unadj": {
            "obs_mean_abs_t": obs_nl_unadj,
            "perm_mean": float(np.mean(perm_nl_unadj)),
            "perm_95pct": float(np.quantile(perm_nl_unadj, 0.95)),
            "p_perm": float((1 + np.sum(perm_nl_unadj >= obs_nl_unadj)) / (n_perm + 1)),
            "p_perm_raw": float(np.mean(perm_nl_unadj >= obs_nl_unadj)),
        },
        "nl_vs_hc_stat1_krt35_adj": {
            "obs_mean_abs_t": obs_nl_adj,
            "perm_mean": float(np.mean(perm_nl_adj)),
            "perm_95pct": float(np.quantile(perm_nl_adj, 0.95)),
            "p_perm": float((1 + np.sum(perm_nl_adj >= obs_nl_adj)) / (n_perm + 1)),
            "p_perm_raw": float(np.mean(perm_nl_adj >= obs_nl_adj)),
        },
        "ls_vs_hc_stat1_krt35_adj": {
            "obs_mean_abs_t": obs_ls_adj,
            "perm_mean": float(np.mean(perm_ls_adj)),
            "perm_95pct": float(np.quantile(perm_ls_adj, 0.95)),
            "p_perm": float((1 + np.sum(perm_ls_adj >= obs_ls_adj)) / (n_perm + 1)),
            "p_perm_raw": float(np.mean(perm_ls_adj >= obs_ls_adj)),
        },
    }


def main() -> None:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    panels = lock["locked_panels"]
    neg_ctrls = lock["negative_control_calibration"]["markers_or_n_perm"]
    all_locked_35 = (
        panels["model_1"]
        + panels["model_2_null"]
        + panels["model_3_covariates"]
        + neg_ctrls
    )
    # Add extra gating genes for compartment gating
    extra_gates = ["KRT14", "KRT15", "KRT1", "PTPRC", "COL1A1", "PECAM1", "KIT", "FSCN1", "LYZ", "CD3D"]
    track_genes = sorted(set(all_locked_35 + extra_gates))

    # 1) Parse Series Matrix Metadata
    meta_316 = parse_series_matrix_samples(DATA_DIR / "GSE316832_series_matrix.txt.gz")
    meta_316["sample_tag"] = meta_316["suppl_1"].apply(lambda s: os.path.basename(s).split("_")[1])
    meta_316["group"] = meta_316["char_cell_type"].map({
        "Healthy Control": "HC",
        "Nonlesional": "NL",
        "Lesional": "LS",
    })
    meta_316["donor_id"] = meta_316["sample_tag"].str.replace(r"^(CON|NL|LS)", "", regex=True)

    meta_212 = parse_series_matrix_samples(DATA_DIR / "GSE212447_series_matrix.txt.gz")
    meta_212["sample_tag"] = meta_212["title"].str.replace("_scRNA", "", regex=False)
    meta_212["subgroup"] = meta_212["char_disease_state"]
    meta_212["group"] = np.where(meta_212["subgroup"] == "AA", "AA", "HC")
    meta_212["preservation"] = meta_212["char_preservation"]

    print("Processing GSE316832 (30 scRNA-seq samples)...")
    c316 = process_cohort("GSE316832", meta_316, DATA_DIR / "GSE316832_raw", track_genes)
    print("Processing GSE212447 (10 scRNA-seq samples)...")
    c212 = process_cohort("GSE212447", meta_212, DATA_DIR / "GSE212447_raw", track_genes)

    # Save QC summary
    qc_316_df = c316["meta_qc"]
    qc_212_df = c212["meta_qc"]

    # Helper to extract donor vectors for a compartment and group subset
    def get_group_gsms(qc_df: pd.DataFrame, comp: str, min_cells: int, groups: list[str], col: str = "group") -> list[str]:
        sub = qc_df[(qc_df[col].isin(groups)) & (qc_df[f"n_{comp}"] >= min_cells)]
        return sub["gsm"].tolist()

    def build_gene_table(
        cohort: dict,
        comp: str,
        case_group: str,
        ctrl_group: str,
        min_cells: int = 10,
        group_col: str = "group",
        genes: list[str] = all_locked_35,
        do_adj: bool = True,
    ) -> pd.DataFrame:
        qc_df = cohort["meta_qc"]
        case_gsms = get_group_gsms(qc_df, comp, min_cells, [case_group], col=group_col)
        ctrl_gsms = get_group_gsms(qc_df, comp, min_cells, [ctrl_group], col=group_col)
        all_gsms = case_gsms + ctrl_gsms
        cond = np.array([1.0] * len(case_gsms) + [0.0] * len(ctrl_gsms))

        pb = cohort["pb_tracked"][comp]
        pct = cohort["pct_pos_tracked"][comp]

        stat1_vec = np.array([pb[g]["STAT1"] for g in all_gsms])
        krt35_vec = np.array([pb[g]["KRT35"] for g in all_gsms])
        cov2 = np.column_stack([stat1_vec, krt35_vec])
        cov1 = stat1_vec[:, None]

        rows = []
        for gene in genes:
            v_case = np.array([pb[g][gene] for g in case_gsms])
            v_ctrl = np.array([pb[g][gene] for g in ctrl_gsms])
            w = welch_test_vec(v_case, v_ctrl)

            p_case_pct = np.nanmean([pct[g][gene] for g in case_gsms]) if case_gsms else np.nan
            p_ctrl_pct = np.nanmean([pct[g][gene] for g in ctrl_gsms]) if ctrl_gsms else np.nan

            row = {
                "gene": gene,
                "compartment": comp,
                "contrast": f"{case_group}_vs_{ctrl_group}",
                "n_case": w["n_case"],
                "n_ctrl": w["n_ctrl"],
                "mean_case": w["mean_case"],
                "mean_ctrl": w["mean_ctrl"],
                "pct_cells_case": float(p_case_pct),
                "pct_cells_ctrl": float(p_ctrl_pct),
                "log2FC": w["log2FC"],
                "t_welch": w["t_stat"],
                "p_welch": w["p_welch"],
                "p_mwu": w["p_mwu"],
            }
            if do_adj and len(all_gsms) >= 5:
                y_all = np.concatenate([v_case, v_ctrl])
                adj2 = ols_covariate_test(y_all, cond, cov2)
                adj1 = ols_covariate_test(y_all, cond, cov1)
                row.update({
                    "log2FC_adj_stat1_krt35": adj2["beta1"],
                    "t_adj_stat1_krt35": adj2["t_stat"],
                    "p_adj_stat1_krt35": adj2["p_val"],
                    "log2FC_adj_stat1_only": adj1["beta1"],
                    "t_adj_stat1_only": adj1["t_stat"],
                    "p_adj_stat1_only": adj1["p_val"],
                })
            else:
                row.update({
                    "log2FC_adj_stat1_krt35": np.nan,
                    "t_adj_stat1_krt35": np.nan,
                    "p_adj_stat1_krt35": np.nan,
                    "log2FC_adj_stat1_only": np.nan,
                    "t_adj_stat1_only": np.nan,
                    "p_adj_stat1_only": np.nan,
                })
            rows.append(row)

        df = pd.DataFrame(rows)
        # Compute BH FDR across all 35 locked genes AND panel-specific BH FDR (Epi6, Model1, NegCtrl)
        df["fdr_all35_welch"] = apply_bh(df["p_welch"].tolist())
        df["fdr_all35_adj"] = apply_bh(df["p_adj_stat1_krt35"].tolist())

        epi6 = ["VTCN1", "IL15RA", "RAET1L", "ULBP3", "MICA", "CD200"]
        for label, subset in [
            ("epi6", epi6),
            ("model1", panels["model_1"]),
            ("neg5", neg_ctrls),
            ("model3", ["ATF4", "SLC7A11", "NUPR1", "DDIT3", "HSPA5"]),
        ]:
            m = df["gene"].isin(subset)
            df[f"fdr_{label}_welch"] = np.nan
            df[f"fdr_{label}_adj"] = np.nan
            df.loc[m, f"fdr_{label}_welch"] = apply_bh(df.loc[m, "p_welch"].tolist())
            df.loc[m, f"fdr_{label}_adj"] = apply_bh(df.loc[m, "p_adj_stat1_krt35"].tolist())
        return df

    # Run all pre-registered contrasts
    epi6 = ["VTCN1", "IL15RA", "RAET1L", "ULBP3", "MICA", "CD200"]

    contrasts = {}
    # Validity Gate contrasts
    contrasts["gse316_all_ls_hc"] = build_gene_table(c316, "All_QC_Cells", "LS", "HC", min_cells=100)
    contrasts["gse316_imm_ls_hc"] = build_gene_table(c316, "Immune_Cells", "LS", "HC", min_cells=10)
    contrasts["gse212_all_aa_hc"] = build_gene_table(c212, "All_QC_Cells", "AA", "HC", min_cells=100)
    contrasts["gse212_imm_aa_hc"] = build_gene_table(c212, "Immune_Cells", "AA", "HC", min_cells=10)

    # Primary HF_Epi_Core contrasts
    contrasts["gse316_epi_nl_hc"] = build_gene_table(c316, "HF_Epi_Core", "NL", "HC", min_cells=10)
    contrasts["gse316_epi_ls_hc"] = build_gene_table(c316, "HF_Epi_Core", "LS", "HC", min_cells=10)
    contrasts["gse316_epi_ls_nl"] = build_gene_table(c316, "HF_Epi_Core", "LS", "NL", min_cells=10)
    contrasts["gse316_epi_stat1zero_nl_hc"] = build_gene_table(c316, "HF_Epi_STAT1_Zero", "NL", "HC", min_cells=10, do_adj=False)
    contrasts["gse316_epi_stat1zero_ls_hc"] = build_gene_table(c316, "HF_Epi_STAT1_Zero", "LS", "HC", min_cells=10, do_adj=False)
    contrasts["gse316_totalkc_nl_hc"] = build_gene_table(c316, "Total_Keratinocyte", "NL", "HC", min_cells=10)
    contrasts["gse316_totalkc_ls_hc"] = build_gene_table(c316, "Total_Keratinocyte", "LS", "HC", min_cells=10)

    # GSE212447 HF_Epi_Core + C_PB / fresh sensitivity checks
    contrasts["gse212_epi_aa_hc"] = build_gene_table(c212, "HF_Epi_Core", "AA", "HC", min_cells=10)
    contrasts["gse212_epi_aa_cpb"] = build_gene_table(c212, "HF_Epi_Core", "AA", "C_PB", min_cells=10, group_col="subgroup")
    contrasts["gse212_epi_aa_csd"] = build_gene_table(c212, "HF_Epi_Core", "AA", "C_SD", min_cells=10, group_col="subgroup")
    contrasts["gse212_epi_stat1zero_aa_hc"] = build_gene_table(c212, "HF_Epi_STAT1_Zero", "AA", "HC", min_cells=10, do_adj=False)
    contrasts["gse212_totalkc_aa_hc"] = build_gene_table(c212, "Total_Keratinocyte", "AA", "HC", min_cells=10)
    contrasts["gse212_totalkc_aa_cpb"] = build_gene_table(c212, "Total_Keratinocyte", "AA", "C_PB", min_cells=10, group_col="subgroup")

    # Fresh-only sensitivity in GSE212447 (AA2, AA4 vs C_PB1-3 or all 6 fresh HC)
    qc_212_fresh = qc_212_df[qc_212_df["preservation"] == "fresh"].copy()
    c212_fresh_view = dict(c212)
    c212_fresh_view["meta_qc"] = qc_212_fresh
    contrasts["gse212_epi_fresh_aa_hc"] = build_gene_table(c212_fresh_view, "HF_Epi_Core", "AA", "HC", min_cells=10)
    contrasts["gse212_epi_fresh_aa_cpb"] = build_gene_table(c212_fresh_view, "HF_Epi_Core", "AA", "C_PB", min_cells=10, group_col="subgroup")

    # Myeloid_DC3 & CD8_T_Cells
    contrasts["gse316_dc3_nl_hc"] = build_gene_table(c316, "Myeloid_DC3", "NL", "HC", min_cells=10, do_adj=False)
    contrasts["gse316_dc3_ls_hc"] = build_gene_table(c316, "Myeloid_DC3", "LS", "HC", min_cells=10, do_adj=False)
    contrasts["gse316_dc3strict_ls_hc"] = build_gene_table(c316, "Myeloid_DC3_Strict", "LS", "HC", min_cells=5, do_adj=False)
    contrasts["gse212_dc3_aa_hc"] = build_gene_table(c212, "Myeloid_DC3", "AA", "HC", min_cells=10, do_adj=False)
    contrasts["gse212_dc3strict_aa_hc"] = build_gene_table(c212, "Myeloid_DC3_Strict", "AA", "HC", min_cells=5, do_adj=False)
    contrasts["gse316_cd8_ls_hc"] = build_gene_table(c316, "CD8_T_Cells", "LS", "HC", min_cells=10, do_adj=False)
    contrasts["gse212_cd8_aa_hc"] = build_gene_table(c212, "CD8_T_Cells", "AA", "HC", min_cells=10, do_adj=False)

    # Mast_Cells (>=5 cells/donor primary, plus >=1 sensitivity if sparse)
    contrasts["gse316_mast5_nl_hc"] = build_gene_table(c316, "Mast_Cells", "NL", "HC", min_cells=5, do_adj=False)
    contrasts["gse316_mast5_ls_hc"] = build_gene_table(c316, "Mast_Cells", "LS", "HC", min_cells=5, do_adj=False)
    contrasts["gse316_mast1_nl_hc"] = build_gene_table(c316, "Mast_Cells", "NL", "HC", min_cells=1, do_adj=False)
    contrasts["gse212_mast5_aa_hc"] = build_gene_table(c212, "Mast_Cells", "AA", "HC", min_cells=5, do_adj=False)
    contrasts["gse212_mast1_aa_hc"] = build_gene_table(c212, "Mast_Cells", "AA", "HC", min_cells=1, do_adj=False)

    # Within-donor paired LS - NL (n=6 donors: 328, 420, 432, 564, 591, 722)
    paired_donors = ["328", "420", "432", "564", "591", "722"]
    paired_rows = []
    for comp, min_c in [("HF_Epi_Core", 10), ("HF_Epi_STAT1_Zero", 10), ("Total_Keratinocyte", 10), ("Mast_Cells", 5)]:
        usable_pairs = []
        for d in paired_donors:
            nl_row = qc_316_df[(qc_316_df["donor_id"] == d) & (qc_316_df["group"] == "NL")]
            ls_row = qc_316_df[(qc_316_df["donor_id"] == d) & (qc_316_df["group"] == "LS")]
            if len(nl_row) == 1 and len(ls_row) == 1:
                if nl_row.iloc[0][f"n_{comp}"] >= min_c and ls_row.iloc[0][f"n_{comp}"] >= min_c:
                    usable_pairs.append((d, nl_row.iloc[0]["gsm"], ls_row.iloc[0]["gsm"]))
        for gene in all_locked_35:
            if len(usable_pairs) >= 2:
                v_ls = np.array([c316["pb_tracked"][comp][ls_g][gene] for _, _, ls_g in usable_pairs])
                v_nl = np.array([c316["pb_tracked"][comp][nl_g][gene] for _, nl_g, _ in usable_pairs])
                pt = paired_test_vec(v_ls, v_nl)
            else:
                pt = {"n_pairs": len(usable_pairs), "mean_diff": np.nan, "t_stat": np.nan, "p_paired": np.nan, "p_wilcoxon": np.nan}
            paired_rows.append({"compartment": comp, "gene": gene, **pt})
    paired_df = pd.DataFrame(paired_rows)
    for comp in paired_df["compartment"].unique():
        m = paired_df["compartment"] == comp
        paired_df.loc[m, "fdr_all35_paired"] = apply_bh(paired_df.loc[m, "p_paired"].tolist())
        m_epi6 = m & paired_df["gene"].isin(epi6)
        paired_df.loc[m_epi6, "fdr_epi6_paired"] = apply_bh(paired_df.loc[m_epi6, "p_paired"].tolist())

    # Mast-Cell Proportion / Dilution Check
    mast_prop_results = {}
    for name, qdf, g1, g0 in [
        ("gse316_nl_hc", qc_316_df, "NL", "HC"),
        ("gse316_ls_hc", qc_316_df, "LS", "HC"),
        ("gse212_aa_hc", qc_212_df, "AA", "HC"),
        ("gse212_aa_cpb", qc_212_df[qc_212_df["subgroup"].isin(["AA", "C_PB"])], "AA", "C_PB"),
    ]:
        col_g = "subgroup" if g0 == "C_PB" else "group"
        d1 = qdf[qdf[col_g] == g1]
        d0 = qdf[qdf[col_g] == g0]
        res_m = {}
        for num, den, label in [
            ("n_Mast_Cells", "qc_cells", "Mast_per_Total_Cells"),
            ("n_Mast_Cells", "n_NonImmune_Cells", "Mast_per_NonImmune_Cells"),
            ("n_Mast_Cells", "n_Immune_Cells", "Mast_per_Immune_Cells"),
        ]:
            v1 = (d1[num] / d1[den].replace(0, np.nan)).to_numpy(dtype=float)
            v0 = (d0[num] / d0[den].replace(0, np.nan)).to_numpy(dtype=float)
            res_m[label] = welch_test_vec(v1, v0)
        mast_prop_results[name] = res_m

    # Delta_polarity = log2FC_epi_IL15RA - log2FC_DC3_IL15
    def get_val(df: pd.DataFrame, gene: str, col: str) -> float:
        sub = df[df["gene"] == gene]
        return float(sub[col].iloc[0]) if len(sub) else np.nan

    polarity = {
        "gse316_nl_hc": {
            "epi_IL15RA_log2FC": get_val(contrasts["gse316_epi_nl_hc"], "IL15RA", "log2FC"),
            "dc3_IL15_log2FC": get_val(contrasts["gse316_dc3_nl_hc"], "IL15", "log2FC"),
            "delta_polarity": get_val(contrasts["gse316_epi_nl_hc"], "IL15RA", "log2FC") - get_val(contrasts["gse316_dc3_nl_hc"], "IL15", "log2FC"),
        },
        "gse316_ls_hc_unadj": {
            "epi_IL15RA_log2FC": get_val(contrasts["gse316_epi_ls_hc"], "IL15RA", "log2FC"),
            "dc3_IL15_log2FC": get_val(contrasts["gse316_dc3_ls_hc"], "IL15", "log2FC"),
            "delta_polarity": get_val(contrasts["gse316_epi_ls_hc"], "IL15RA", "log2FC") - get_val(contrasts["gse316_dc3_ls_hc"], "IL15", "log2FC"),
        },
        "gse316_ls_hc_stat1adj": {
            "epi_IL15RA_log2FC_adj": get_val(contrasts["gse316_epi_ls_hc"], "IL15RA", "log2FC_adj_stat1_krt35"),
            "dc3_IL15_log2FC": get_val(contrasts["gse316_dc3_ls_hc"], "IL15", "log2FC"),
            "delta_polarity": get_val(contrasts["gse316_epi_ls_hc"], "IL15RA", "log2FC_adj_stat1_krt35") - get_val(contrasts["gse316_dc3_ls_hc"], "IL15", "log2FC"),
        },
        "gse212_aa_hc_unadj": {
            "epi_IL15RA_log2FC": get_val(contrasts["gse212_epi_aa_hc"], "IL15RA", "log2FC"),
            "dc3_IL15_log2FC": get_val(contrasts["gse212_dc3_aa_hc"], "IL15", "log2FC"),
            "delta_polarity": get_val(contrasts["gse212_epi_aa_hc"], "IL15RA", "log2FC") - get_val(contrasts["gse212_dc3_aa_hc"], "IL15", "log2FC"),
        },
        "gse212_aa_hc_stat1adj": {
            "epi_IL15RA_log2FC_adj": get_val(contrasts["gse212_epi_aa_hc"], "IL15RA", "log2FC_adj_stat1_krt35"),
            "dc3_IL15_log2FC": get_val(contrasts["gse212_dc3_aa_hc"], "IL15", "log2FC"),
            "delta_polarity": get_val(contrasts["gse212_epi_aa_hc"], "IL15RA", "log2FC_adj_stat1_krt35") - get_val(contrasts["gse212_dc3_aa_hc"], "IL15", "log2FC"),
        },
    }

    # IL15RA vs STAT1 correlation inside HF_Epi_Core
    il15ra_stat1_corr = {}
    for name, cohort, qc_sub in [
        ("gse316_all", c316, qc_316_df[qc_316_df["n_HF_Epi_Core"] >= 10]),
        ("gse212_all", c212, qc_212_df[qc_212_df["n_HF_Epi_Core"] >= 10]),
    ]:
        gsms = qc_sub["gsm"].tolist()
        x = np.array([cohort["pb_tracked"]["HF_Epi_Core"][g]["STAT1"] for g in gsms])
        y = np.array([cohort["pb_tracked"]["HF_Epi_Core"][g]["IL15RA"] for g in gsms])
        r_sp, p_sp = stats.spearmanr(x, y)
        r_pe, p_pe = stats.pearsonr(x, y)
        il15ra_stat1_corr[name] = {
            "n_donors": len(gsms),
            "spearman_r": float(r_sp), "spearman_p": float(p_sp),
            "pearson_r": float(r_pe), "pearson_p": float(p_pe),
        }

    # Specificity Calibration Part A: 5 Housekeeping Negative Controls
    neg_cal_spearman = {}
    for name, cohort, qc_sub in [
        ("gse316_hf_epi", c316, qc_316_df[qc_316_df["n_HF_Epi_Core"] >= 10]),
        ("gse212_hf_epi", c212, qc_212_df[qc_212_df["n_HF_Epi_Core"] >= 10]),
    ]:
        gsms = qc_sub["gsm"].tolist()
        abs_rs = []
        pair_details = {}
        for ng in neg_ctrls:
            vn = np.array([cohort["pb_tracked"]["HF_Epi_Core"][g][ng] for g in gsms])
            for tg in epi6:
                vt = np.array([cohort["pb_tracked"]["HF_Epi_Core"][g][tg] for g in gsms])
                r_val, p_val = stats.spearmanr(vn, vt)
                abs_rs.append(abs(float(r_val)))
                pair_details[f"{ng}_vs_{tg}"] = {"r": float(r_val), "p": float(p_val)}
        neg_cal_spearman[name] = {
            "median_abs_spearman_r": float(np.median(abs_rs)),
            "max_abs_spearman_r": float(np.max(abs_rs)),
            "pairs": pair_details,
        }

    # Specificity Calibration Part B: N=1000 Permutation Rank Test in GSE316832 HF_Epi_Core
    nl_gsms = get_group_gsms(qc_316_df, "HF_Epi_Core", 10, ["NL"])
    hc_gsms = get_group_gsms(qc_316_df, "HF_Epi_Core", 10, ["HC"])
    ls_gsms = get_group_gsms(qc_316_df, "HF_Epi_Core", 10, ["LS"])

    perm_res = run_permutation_calibration(
        c316,
        retained_gsms_nl_hc=nl_gsms + hc_gsms,
        cond_nl_hc=np.array([1.0] * len(nl_gsms) + [0.0] * len(hc_gsms)),
        retained_gsms_ls_hc=ls_gsms + hc_gsms,
        cond_ls_hc=np.array([1.0] * len(ls_gsms) + [0.0] * len(hc_gsms)),
        epi6_genes=epi6,
        seed=SEED,
        n_perm=N_PERM,
    )

    # Validity Gate Evaluation
    med_cells_316 = float(qc_316_df["qc_cells"].median())
    med_cells_212 = float(qc_212_df["qc_cells"].median())
    n_hc_epi_316 = int((qc_316_df[qc_316_df["group"] == "HC"]["n_HF_Epi_Core"] >= 10).sum())
    n_nl_epi_316 = int((qc_316_df[qc_316_df["group"] == "NL"]["n_HF_Epi_Core"] >= 10).sum())
    n_ls_epi_316 = int((qc_316_df[qc_316_df["group"] == "LS"]["n_HF_Epi_Core"] >= 10).sum())
    n_hc_epi_212 = int((qc_212_df[qc_212_df["group"] == "HC"]["n_HF_Epi_Core"] >= 10).sum())
    n_aa_epi_212 = int((qc_212_df[qc_212_df["group"] == "AA"]["n_HF_Epi_Core"] >= 10).sum())

    vg_checks = {
        "gse316_median_qc_cells_ge_500": med_cells_316 >= 500,
        "gse316_median_qc_cells": med_cells_316,
        "gse316_donors_epi10": {"HC": n_hc_epi_316, "NL": n_nl_epi_316, "LS": n_ls_epi_316},
        "gse316_donor_gate_pass": (n_hc_epi_316 >= 8) and (n_nl_epi_316 >= 5) and (n_ls_epi_316 >= 8),
        "gse212_median_qc_cells_ge_500": med_cells_212 >= 500,
        "gse212_median_qc_cells": med_cells_212,
        "gse212_donors_epi10": {"HC": n_hc_epi_212, "AA": n_aa_epi_212},
        "gse212_donor_gate_pass": (n_hc_epi_212 >= 4) and (n_aa_epi_212 >= 3),
        "gse316_cxcl9_all": {
            "log2FC": get_val(contrasts["gse316_all_ls_hc"], "CXCL9", "log2FC"),
            "p": get_val(contrasts["gse316_all_ls_hc"], "CXCL9", "p_welch"),
        },
        "gse316_cxcl9_imm": {
            "log2FC": get_val(contrasts["gse316_imm_ls_hc"], "CXCL9", "log2FC"),
            "p": get_val(contrasts["gse316_imm_ls_hc"], "CXCL9", "p_welch"),
        },
        "gse316_epi_stat1": {
            "log2FC": get_val(contrasts["gse316_epi_ls_hc"], "STAT1", "log2FC"),
            "p": get_val(contrasts["gse316_epi_ls_hc"], "STAT1", "p_welch"),
        },
        "gse316_epi_hlaa": {
            "log2FC": get_val(contrasts["gse316_epi_ls_hc"], "HLA-A", "log2FC"),
            "p": get_val(contrasts["gse316_epi_ls_hc"], "HLA-A", "p_welch"),
        },
        "gse212_cxcl9_all": {
            "log2FC": get_val(contrasts["gse212_all_aa_hc"], "CXCL9", "log2FC"),
            "p": get_val(contrasts["gse212_all_aa_hc"], "CXCL9", "p_welch"),
        },
        "gse212_cxcl9_imm": {
            "log2FC": get_val(contrasts["gse212_imm_aa_hc"], "CXCL9", "log2FC"),
            "p": get_val(contrasts["gse212_imm_aa_hc"], "CXCL9", "p_welch"),
        },
        "gse212_epi_stat1": {
            "log2FC": get_val(contrasts["gse212_epi_aa_hc"], "STAT1", "log2FC"),
            "p": get_val(contrasts["gse212_epi_aa_hc"], "STAT1", "p_welch"),
        },
        "gse212_epi_hlaa": {
            "log2FC": get_val(contrasts["gse212_epi_aa_hc"], "HLA-A", "log2FC"),
            "p": get_val(contrasts["gse212_epi_aa_hc"], "HLA-A", "p_welch"),
        },
    }

    # Package full results cleanly
    out = {
        "seed": SEED,
        "n_perm": N_PERM,
        "qc_gse316832": qc_316_df.to_dict(orient="records"),
        "qc_gse212447": qc_212_df.to_dict(orient="records"),
        "validity_gate": vg_checks,
        "specificity_calibration": {
            "spearman_gse316_gse212": neg_cal_spearman,
            "permutation_rank_test_gse316": perm_res,
        },
        "polarity_il15ra_dc3_il15": polarity,
        "il15ra_stat1_correlation": il15ra_stat1_corr,
        "mast_cell_proportions": mast_prop_results,
        "paired_ls_nl": paired_df.to_dict(orient="records"),
        "contrasts": {k: v.to_dict(orient="records") for k, v in contrasts.items()},
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
    print(f"Saved results to {OUT_JSON}")

    # Console summary for immediate inspection
    print("\n=== VALIDITY GATE SUMMARY ===")
    print(json.dumps(vg_checks, indent=2))
    print("\n=== SPECIFICITY PERMUTATION SUMMARY ===")
    print(json.dumps(perm_res, indent=2))
    print("\n=== POLARITY & IL15RA-STAT1 CORR ===")
    print(json.dumps({"polarity": polarity, "corr": il15ra_stat1_corr}, indent=2))


if __name__ == "__main__":
    main()
