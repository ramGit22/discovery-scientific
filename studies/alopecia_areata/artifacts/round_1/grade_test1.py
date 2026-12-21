#!/usr/bin/env python3
"""
Deterministic Pre-Registered Grading Script (Engine 4: GRADE)
Round 1 — Epithelial ER-Proteostasis/UPR Overload & Mast-Cell State-Collapse Switch
Cohorts:
  - Test #1A: GSE148346 (Affymetrix GPL570 microarray, N=129 biopsies / 46 patients)
  - Test #1B-1: GSE80688 (Illumina RNA-seq normalized counts, N=56 / 28 paired pre vs post)
  - Test #1B-2: GSE111061 (Illumina RNA-seq FPKM, N=18 / 6 paired T0 vs T24/T36 + 6 HC)
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

SEED = 42
N_PERM = 1000

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "test_1"
LOCK_PATH = ROOT / "artifacts" / "round_1" / "test1_protocol.lock.json"
OUT_JSON = ROOT / "artifacts" / "round_1" / "grade_test1_results.json"

UPR_GENES = ["HSPA5", "HSP90B1", "PDIA3", "CALR", "XBP1", "ERN1", "DNAJB6", "NUPR1", "DDIT3", "ATF4"]
MAST_NKG2D_GENES = ["ULBP3", "MICA", "RAET1L", "TPSAB1", "TPSB2", "CPA3", "KIT", "TNFSF4"]
COVARIATES = ["STAT1", "CXCL9", "KRT35"]


def bh_fdr(pvals: np.ndarray) -> np.ndarray:
    pvals = np.asarray(pvals, dtype=float)
    valid = ~np.isnan(pvals)
    out = np.full_like(pvals, np.nan)
    if valid.sum() > 0:
        out[valid] = stats.false_discovery_control(np.clip(pvals[valid], 0.0, 1.0), method="bh")
    return out


def ols_fit(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return beta, t_stats, p_vals, residuals using OLS with t-distribution df = n - p."""
    n, p = X.shape
    df = n - p
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = float(np.sum(resid ** 2) / df)
    xtx_inv = np.linalg.pinv(X.T @ X)
    se = np.sqrt(np.maximum(np.diag(xtx_inv) * s2, 1e-30))
    t_stats = beta / se
    p_vals = 2.0 * stats.t.sf(np.abs(t_stats), df=df)
    return beta, t_stats, p_vals, resid


def load_gpl570_map(path: Path) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Return split ('///'-expanded) and exact probe-to-symbol maps from GPL570.annot.gz."""
    split_map: dict[str, list[str]] = {}
    exact_map: dict[str, list[str]] = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        in_table = False
        for line in f:
            if line.startswith("!platform_table_begin"):
                next(f)  # header
                in_table = True
                continue
            if line.startswith("!platform_table_end"):
                break
            if not in_table:
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            pid = parts[0].strip()
            sym_raw = parts[2].strip()
            if not sym_raw or sym_raw == "---":
                continue
            exact_map.setdefault(sym_raw, []).append(pid)
            for sym in [s.strip() for s in sym_raw.split("///") if s.strip() and s.strip() != "---"]:
                split_map.setdefault(sym, []).append(pid)
    return split_map, exact_map


def load_gse148346(matrix_path: Path, annot_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Load GSE148346 GSM metadata, probe matrix, and median-collapsed symbol matrix."""
    meta = {}
    chars = []
    with gzip.open(matrix_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("!Sample_geo_accession"):
                meta["gsm"] = [x.strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_title"):
                meta["title"] = [x.strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_characteristics_ch1"):
                chars.append([x.strip('"') for x in line.rstrip("\n").split("\t")[1:]])
            elif line.startswith("!series_matrix_table_begin"):
                break

    rows = []
    for i in range(len(meta["gsm"])):
        d = {"gsm": meta["gsm"][i], "title": meta["title"][i]}
        for c in chars:
            k, v = c[i].split(":", 1)
            d[k.strip()] = v.strip()
        rows.append(d)
    meta_df = pd.DataFrame(rows)

    probe_df = pd.read_csv(matrix_path, sep="\t", comment="!", index_col=0)
    probe_df = probe_df.loc[~probe_df.index.isna()]
    probe_df.index = probe_df.index.astype(str).str.strip('"')
    probe_df.columns = [str(c).strip('"') for c in probe_df.columns]

    split_map, exact_map = load_gpl570_map(annot_path)
    valid_probes = set(probe_df.index)

    # Collapse per HGNC symbol by median across all annotated probesets (///-split)
    sym_rows = {}
    probe_index_pos = {p: idx for idx, p in enumerate(probe_df.index)}
    arr = probe_df.to_numpy(dtype=float)
    for sym, pids in split_map.items():
        idxs = [probe_index_pos[p] for p in pids if p in probe_index_pos]
        if not idxs:
            continue
        if len(idxs) == 1:
            sym_rows[sym] = arr[idxs[0]]
        else:
            sym_rows[sym] = np.nanmedian(arr[idxs], axis=0)
    sym_df = pd.DataFrame.from_dict(sym_rows, orient="index", columns=probe_df.columns)
    return meta_df, probe_df, sym_df, {"split_map": split_map, "exact_map": exact_map}


def load_gse80688(counts_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw_df = pd.read_csv(counts_path, sep="\t", index_col=0)
    raw_df = raw_df[~raw_df.index.isna()]
    raw_df.index = raw_df.index.astype(str).str.strip()
    raw_df = raw_df.apply(pd.to_numeric, errors="coerce").dropna(how="all")
    if raw_df.index.duplicated().any():
        raw_df = raw_df.groupby(level=0).median()
    log_df = np.log2(raw_df.astype(float) + 1.0)
    samples = []
    for col in log_df.columns:
        if col.startswith("pre"):
            samples.append({"sample": col, "patient_id": int(col[3:]), "timepoint": "pre"})
        elif col.startswith("post"):
            samples.append({"sample": col, "patient_id": int(col[4:]), "timepoint": "post"})
    meta_df = pd.DataFrame(samples)
    return meta_df, log_df


def load_gse111061(fpkm_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw_df = pd.read_csv(fpkm_path, sep="\t", skiprows=1)
    raw_df = raw_df.set_index("Gene")
    raw_df = raw_df[~raw_df.index.isna()]
    raw_df.index = raw_df.index.astype(str).str.strip()
    raw_df = raw_df[raw_df.index != "gene_id"]
    raw_df = raw_df.apply(pd.to_numeric, errors="coerce").dropna(how="all")
    if raw_df.index.duplicated().any():
        raw_df = raw_df.groupby(level=0).median()
    log_df = np.log2(raw_df.astype(float) + 1.0)
    samples = []
    for col in log_df.columns:
        if col.startswith("Patient "):
            parts = col.split()
            pid = int(parts[1])
            tp = parts[2]
            group = "T0" if tp == "T0" else "Post"
            samples.append({"sample": col, "patient_id": f"P{pid}", "timepoint": tp, "group": group})
        elif col.startswith("Control "):
            samples.append({"sample": col, "patient_id": col, "timepoint": "HC", "group": "HC"})
    meta_df = pd.DataFrame(samples)
    return meta_df, log_df


def paired_stats(expr_df: pd.DataFrame, pre_cols: list[str], post_cols: list[str], genes: list[str]) -> pd.DataFrame:
    """Compute paired post - pre stats and STAT1/CXCL9/KRT35-adjusted longitudinal OLS."""
    pre = expr_df[pre_cols].to_numpy(dtype=float)
    post = expr_df[post_cols].to_numpy(dtype=float)
    delta = post - pre  # Post - Pre
    delta_df = pd.DataFrame(delta, index=expr_df.index)

    cov_mat = delta_df.loc[COVARIATES].to_numpy(dtype=float).T  # n x 3
    X = np.column_stack([np.ones(len(pre_cols)), cov_mat])

    rows = []
    for g in genes:
        if g not in delta_df.index:
            rows.append({"gene": g, "present": False})
            continue
        d = delta_df.loc[g].to_numpy(dtype=float)
        mean_fc = float(np.mean(d))
        sd_fc = float(np.std(d, ddof=1))
        t_raw, p_raw = stats.ttest_rel(post[expr_df.index.get_loc(g)], pre[expr_df.index.get_loc(g)])
        try:
            _, p_wilcox = stats.wilcoxon(d)
        except Exception:
            p_wilcox = np.nan

        if g in COVARIATES:
            beta0, t_res, p_res = np.nan, np.nan, np.nan
        else:
            beta, t_stats, p_vals, _ = ols_fit(d, X)
            beta0, t_res, p_res = float(beta[0]), float(t_stats[0]), float(p_vals[0])

        rows.append({
            "gene": g,
            "present": True,
            "n_pairs": len(pre_cols),
            "mean_log2FC": mean_fc,
            "sd_log2FC": sd_fc,
            "t_raw": float(t_raw),
            "p_raw": float(p_raw),
            "p_wilcox": float(p_wilcox),
            "resid_beta0": beta0,
            "t_resid": t_res,
            "p_resid": p_res,
        })
    res = pd.DataFrame(rows)
    res["fdr_raw"] = bh_fdr(res["p_raw"].to_numpy())
    res["fdr_resid"] = bh_fdr(res["p_resid"].to_numpy())
    return res


def cross_sectional_ols(expr_df: pd.DataFrame, case_cols: list[str], ctrl_cols: list[str], genes: list[str]) -> pd.DataFrame:
    """Compute case - ctrl raw log2FC and OLS Expr ~ Group + STAT1 + CXCL9 + KRT35."""
    all_cols = ctrl_cols + case_cols
    grp = np.array([0.0] * len(ctrl_cols) + [1.0] * len(case_cols))
    sub = expr_df[all_cols]
    cov_mat = sub.loc[COVARIATES].to_numpy(dtype=float).T
    X = np.column_stack([np.ones(len(all_cols)), grp, cov_mat])

    rows = []
    for g in genes:
        if g not in sub.index:
            rows.append({"gene": g, "present": False})
            continue
        y_ctrl = sub.loc[g, ctrl_cols].to_numpy(dtype=float)
        y_case = sub.loc[g, case_cols].to_numpy(dtype=float)
        raw_fc = float(np.mean(y_case) - np.mean(y_ctrl))
        t_raw, p_raw = stats.ttest_ind(y_case, y_ctrl, equal_var=False)

        if g in COVARIATES:
            a1, t_res, p_res = np.nan, np.nan, np.nan
        else:
            y = sub.loc[g].to_numpy(dtype=float)
            beta, t_stats, p_vals, _ = ols_fit(y, X)
            a1, t_res, p_res = float(beta[1]), float(t_stats[1]), float(p_vals[1])

        rows.append({
            "gene": g,
            "present": True,
            "n_case": len(case_cols),
            "n_ctrl": len(ctrl_cols),
            "raw_log2FC": raw_fc,
            "t_raw": float(t_raw),
            "p_raw": float(p_raw),
            "resid_log2FC": a1,
            "t_resid": t_res,
            "p_resid": p_res,
        })
    res = pd.DataFrame(rows)
    res["fdr_raw"] = bh_fdr(res["p_raw"].to_numpy())
    res["fdr_resid"] = bh_fdr(res["p_resid"].to_numpy())
    return res


def partial_spearman_matrix(
    expr_df: pd.DataFrame, pre_cols: list[str], post_cols: list[str],
    row_genes: list[str], col_genes: list[str]
) -> pd.DataFrame:
    """Compute pairwise Spearman correlation of covariate-adjusted longitudinal residuals (| ΔSTAT1, ΔCXCL9, ΔKRT35)."""
    delta = expr_df[post_cols].to_numpy(dtype=float) - expr_df[pre_cols].to_numpy(dtype=float)
    delta_df = pd.DataFrame(delta, index=expr_df.index)
    cov_mat = delta_df.loc[COVARIATES].to_numpy(dtype=float).T
    X = np.column_stack([np.ones(len(pre_cols)), cov_mat])

    resid_map = {}
    for g in set(row_genes + col_genes):
        if g in delta_df.index and g not in COVARIATES:
            y = delta_df.loc[g].to_numpy(dtype=float)
            _, _, _, r = ols_fit(y, X)
            resid_map[g] = r

    records = []
    for rg in row_genes:
        if rg not in resid_map:
            continue
        for cg in col_genes:
            if cg not in resid_map:
                continue
            rho, pval = stats.spearmanr(resid_map[rg], resid_map[cg])
            records.append({"gene_1": rg, "gene_2": cg, "r_partial": float(rho), "p_val": float(pval)})
    out = pd.DataFrame(records)
    if len(out) > 0:
        out["fdr"] = bh_fdr(out["p_val"].to_numpy())
    return out


def permutation_matched_background(
    expr_df: pd.DataFrame,
    target_genes: list[str],
    mode: str,
    cols_a: list[str],
    cols_b: list[str],
    n_perm: int = N_PERM,
    seed: int = SEED,
) -> dict:
    """
    Expression-decile-matched random background permutation test (N=1,000).
    mode='cross_sectional': cols_a = ctrl, cols_b = case; statistic = mean |t_resid| across target panel.
    mode='paired': cols_a = pre, cols_b = post; statistics = (a) mean |t_resid| of beta0 and (b) mean |r_partial| across UPR-Mast split.
    """
    rng = np.random.default_rng(seed)
    present_targets = [g for g in target_genes if g in expr_df.index]

    # Baseline expression level for decile matching
    baseline_mean = expr_df[cols_a].mean(axis=1)
    # Filter to expressed genes (mean > 0.5 on log2 scale for RNA-seq, or all genes on microarray)
    pool = baseline_mean[baseline_mean > 0.5].index.tolist()
    if len(pool) < 500:
        pool = expr_df.index.tolist()

    # Exclude covariates and target genes from random background pool
    bg_pool = [g for g in pool if g not in set(COVARIATES) and g not in set(present_targets)]
    bg_vals = baseline_mean.loc[bg_pool]
    decile_edges = np.quantile(bg_vals.to_numpy(), np.linspace(0, 1, 11))
    decile_bins = {}
    for b in range(10):
        lo, hi = decile_edges[b], decile_edges[b + 1]
        if b < 9:
            members = bg_vals[(bg_vals >= lo) & (bg_vals < hi)].index.tolist()
        else:
            members = bg_vals[(bg_vals >= lo) & (bg_vals <= hi)].index.tolist()
        decile_bins[b] = members

    target_deciles = []
    for g in present_targets:
        v = float(baseline_mean.loc[g])
        b = int(np.searchsorted(decile_edges[1:-1], v, side="right"))
        target_deciles.append(b)

    # Precompute residuals / t_resid for all genes in bg_pool + present_targets via vectorized projection
    eval_genes = list(dict.fromkeys(present_targets + bg_pool))
    if mode == "cross_sectional":
        all_cols = cols_a + cols_b
        grp = np.array([0.0] * len(cols_a) + [1.0] * len(cols_b))
        cov_mat = expr_df.loc[COVARIATES, all_cols].to_numpy(dtype=float).T
        X = np.column_stack([np.ones(len(all_cols)), grp, cov_mat])
        Y = expr_df.loc[eval_genes, all_cols].to_numpy(dtype=float).T  # n_samples x n_genes
        idx_coef = 1
    elif mode == "paired":
        delta = expr_df.loc[eval_genes, cols_b].to_numpy(dtype=float) - expr_df.loc[eval_genes, cols_a].to_numpy(dtype=float)
        cov_delta = (expr_df.loc[COVARIATES, cols_b].to_numpy(dtype=float) - expr_df.loc[COVARIATES, cols_a].to_numpy(dtype=float)).T
        X = np.column_stack([np.ones(len(cols_a)), cov_delta])
        Y = delta.T  # n_pairs x n_genes
        idx_coef = 0
    else:
        raise ValueError(mode)

    n, p = X.shape
    df = n - p
    XtX_inv = np.linalg.pinv(X.T @ X)
    P_hat = XtX_inv @ X.T
    B = P_hat @ Y  # p x n_genes
    R = Y - X @ B  # n x n_genes
    s2 = np.sum(R ** 2, axis=0) / df
    se_coef = np.sqrt(np.maximum(XtX_inv[idx_coef, idx_coef] * s2, 1e-30))
    t_abs = np.abs(B[idx_coef] / se_coef)
    t_map = dict(zip(eval_genes, t_abs))

    obs_mean_t = float(np.mean([t_map[g] for g in present_targets]))

    # For paired mode, also precompute ranked residuals for fast pairwise Spearman partial corr
    if mode == "paired":
        R_ranked = np.apply_along_axis(stats.rankdata, 0, R)
        R_centered = R_ranked - R_ranked.mean(axis=0, keepdims=True)
        norms = np.sqrt(np.sum(R_centered ** 2, axis=0))
        norms = np.where(norms == 0, 1e-12, norms)
        R_unit = R_centered / norms
        gene_to_col = {g: i for i, g in enumerate(eval_genes)}

        upr_in = [g for g in UPR_GENES if g in gene_to_col]
        mast_in = [g for g in MAST_NKG2D_GENES if g in gene_to_col]
        u_idx = [gene_to_col[g] for g in upr_in]
        m_idx = [gene_to_col[g] for g in mast_in]
        obs_cmat = np.abs(R_unit[:, u_idx].T @ R_unit[:, m_idx])
        obs_mean_r = float(np.mean(obs_cmat))
        n_u = len(u_idx)
        n_m = len(m_idx)

    perm_t = np.zeros(n_perm)
    perm_r = np.zeros(n_perm) if mode == "paired" else None
    for k in range(n_perm):
        sampled = []
        used = set()
        for b in target_deciles:
            candidates = [g for g in decile_bins[b] if g not in used]
            if not candidates:
                candidates = [g for g in bg_pool if g not in used]
            pick = candidates[int(rng.integers(0, len(candidates)))]
            sampled.append(pick)
            used.add(pick)
        perm_t[k] = float(np.mean([t_map[g] for g in sampled]))
        if mode == "paired":
            s_u = [gene_to_col[g] for g in sampled[:n_u]]
            s_m = [gene_to_col[g] for g in sampled[n_u : n_u + n_m]]
            perm_r[k] = float(np.mean(np.abs(R_unit[:, s_u].T @ R_unit[:, s_m])))

    out = {
        "n_target_genes": len(present_targets),
        "n_bg_pool": len(bg_pool),
        "n_perm": n_perm,
        "obs_mean_abs_t_resid": obs_mean_t,
        "perm_median_abs_t_resid": float(np.median(perm_t)),
        "perm_95pct_abs_t_resid": float(np.quantile(perm_t, 0.95)),
        "p_perm_t_resid": float((1 + np.sum(perm_t >= obs_mean_t)) / (n_perm + 1)),
    }
    if mode == "paired":
        out.update({
            "obs_mean_abs_r_partial": obs_mean_r,
            "perm_median_abs_r_partial": float(np.median(perm_r)),
            "perm_95pct_abs_r_partial": float(np.quantile(perm_r, 0.95)),
            "p_perm_r_partial": float((1 + np.sum(perm_r >= obs_mean_r)) / (n_perm + 1)),
        })
    return out


def main() -> None:
    with open(LOCK_PATH) as f:
        lock = json.load(f)

    m1_genes = lock["locked_panels"]["model_1"]
    m2_genes = lock["locked_panels"]["model_2_null"]
    m3_genes = lock["locked_panels"]["model_3_covariates"]
    nc_genes = lock["negative_control_calibration"]["markers_or_n_perm"]
    all_genes = list(dict.fromkeys(m1_genes + m2_genes + m3_genes + nc_genes))

    print("Loading datasets...")
    meta148, probe148, sym148, gpl_maps = load_gse148346(
        DATA_DIR / "GSE148346_series_matrix.txt.gz",
        DATA_DIR / "GPL570.annot.gz",
    )
    meta806, expr806 = load_gse80688(DATA_DIR / "GSE80688_normalized_counts.txt.gz")
    meta111, expr111 = load_gse111061(DATA_DIR / "GSE111061_Tofa_RNA_seq_processed.txt.gz")

    # --- GSE148346 cohorts & pairings ---
    nl_w0 = meta148[(meta148["tissue disease state"] == "NL") & (meta148["week"] == "W0")]
    ls_w0 = meta148[(meta148["tissue disease state"] == "LS") & (meta148["week"] == "W0")]
    ls_w24 = meta148[(meta148["tissue disease state"] == "LS") & (meta148["week"] == "W24")]

    # Paired LS_W0 -> LS_W24 active JAKi (PF06651600 + PF06700841)
    pair_jaki = ls_w0[ls_w0["treatment"] != "Placebo"].merge(
        ls_w24[ls_w24["treatment"] != "Placebo"], on="patient_id", suffixes=("_w0", "_w24")
    ).sort_values("patient_id")
    # Paired LS_W0 -> LS_W24 Placebo
    pair_pbo = ls_w0[ls_w0["treatment"] == "Placebo"].merge(
        ls_w24[ls_w24["treatment"] == "Placebo"], on="patient_id", suffixes=("_w0", "_w24")
    ).sort_values("patient_id")
    # Paired NL_W0 -> LS_W0
    pair_base = nl_w0.merge(ls_w0, on="patient_id", suffixes=("_nl", "_ls")).sort_values("patient_id")

    # Cross-sectional W24_Active vs NL_W0
    w24_active_cols = ls_w24[ls_w24["treatment"] != "Placebo"]["gsm"].tolist()
    nl_w0_cols = nl_w0["gsm"].tolist()
    ls_w0_cols = ls_w0["gsm"].tolist()

    # --- GSE80688 pairings ---
    pids_806 = sorted(meta806["patient_id"].unique())
    pre806_cols = [f"pre{k}" for k in pids_806]
    post806_cols = [f"post{k}" for k in pids_806]

    # --- GSE111061 pairings & controls ---
    p_t0 = meta111[meta111["group"] == "T0"].sort_values("patient_id")
    p_post = meta111[meta111["group"] == "Post"].sort_values("patient_id")
    assert list(p_t0["patient_id"]) == list(p_post["patient_id"])
    t0_111_cols = p_t0["sample"].tolist()
    post_111_cols = p_post["sample"].tolist()
    hc_111_cols = meta111[meta111["group"] == "HC"].sort_values("sample")["sample"].tolist()

    print(f"GSE148346 pairs: Active_JAKi={len(pair_jaki)}, Placebo={len(pair_pbo)}, NL_vs_LS_W0={len(pair_base)}, W24_Active={len(w24_active_cols)} vs NL_W0={len(nl_w0_cols)}")
    print(f"GSE80688 pairs: {len(pre806_cols)}")
    print(f"GSE111061 pairs: {len(t0_111_cols)}, HC: {len(hc_111_cols)}")

    # Compute all contrasts
    res_148_jaki_paired = paired_stats(sym148, pair_jaki["gsm_w0"].tolist(), pair_jaki["gsm_w24"].tolist(), all_genes)
    res_148_pbo_paired = paired_stats(sym148, pair_pbo["gsm_w0"].to_list(), pair_pbo["gsm_w24"].to_list(), all_genes)
    res_148_base_paired = paired_stats(sym148, pair_base["gsm_nl"].tolist(), pair_base["gsm_ls"].tolist(), all_genes)
    res_148_scar_cs = cross_sectional_ols(sym148, w24_active_cols, nl_w0_cols, all_genes)
    res_148_base_cs = cross_sectional_ols(sym148, ls_w0_cols, nl_w0_cols, all_genes)

    res_806_paired = paired_stats(expr806, pre806_cols, post806_cols, all_genes)
    res_111_paired = paired_stats(expr111, t0_111_cols, post_111_cols, all_genes)
    res_111_scar_cs = cross_sectional_ols(expr111, post_111_cols, hc_111_cols, all_genes)
    res_111_base_cs = cross_sectional_ols(expr111, t0_111_cols, hc_111_cols, all_genes)

    # Partial correlations: UPR vs Mast/NKG2D & UPR vs Negative Controls
    pcorr_148_jaki = partial_spearman_matrix(sym148, pair_jaki["gsm_w0"].tolist(), pair_jaki["gsm_w24"].tolist(), UPR_GENES, MAST_NKG2D_GENES)
    pcorr_148_base = partial_spearman_matrix(sym148, pair_base["gsm_nl"].tolist(), pair_base["gsm_ls"].tolist(), UPR_GENES, MAST_NKG2D_GENES)
    pcorr_806 = partial_spearman_matrix(expr806, pre806_cols, post806_cols, UPR_GENES, MAST_NKG2D_GENES)
    pcorr_111 = partial_spearman_matrix(expr111, t0_111_cols, post_111_cols, UPR_GENES, MAST_NKG2D_GENES)

    nc_pcorr_148 = partial_spearman_matrix(sym148, pair_jaki["gsm_w0"].tolist(), pair_jaki["gsm_w24"].tolist(), ["NUPR1", "HSPA5"], nc_genes)
    nc_pcorr_806 = partial_spearman_matrix(expr806, pre806_cols, post806_cols, ["NUPR1", "HSPA5"], nc_genes)
    nc_pcorr_111 = partial_spearman_matrix(expr111, t0_111_cols, post_111_cols, ["NUPR1", "HSPA5"], nc_genes)

    # Permutation tests (N=1,000, seed=42)
    print("Running N=1,000 expression-decile-matched permutation tests...")
    perm_148_scar = permutation_matched_background(sym148, m1_genes, "cross_sectional", nl_w0_cols, w24_active_cols)
    perm_148_jaki_paired = permutation_matched_background(sym148, m1_genes, "paired", pair_jaki["gsm_w0"].tolist(), pair_jaki["gsm_w24"].tolist())
    perm_148_base_paired = permutation_matched_background(sym148, m1_genes, "paired", pair_base["gsm_nl"].tolist(), pair_base["gsm_ls"].tolist())
    perm_806_paired = permutation_matched_background(expr806, m1_genes, "paired", pre806_cols, post806_cols)
    perm_111_scar = permutation_matched_background(expr111, m1_genes, "cross_sectional", hc_111_cols, post_111_cols)
    perm_111_paired = permutation_matched_background(expr111, m1_genes, "paired", t0_111_cols, post_111_cols)

    # Multi-probe audit on GPL570 for locked genes
    multiprobe_rows = []
    for g in all_genes:
        pids_split = [p for p in gpl_maps["split_map"].get(g, []) if p in probe148.index]
        pids_exact = [p for p in gpl_maps["exact_map"].get(g, []) if p in probe148.index]
        if len(pids_split) > 1 or len(pids_split) != len(pids_exact):
            for p in pids_split:
                y_w24 = probe148.loc[p, w24_active_cols].to_numpy(dtype=float)
                y_nl = probe148.loc[p, nl_w0_cols].to_numpy(dtype=float)
                y_jpost = probe148.loc[p, pair_jaki["gsm_w24"].tolist()].to_numpy(dtype=float)
                y_jpre = probe148.loc[p, pair_jaki["gsm_w0"].tolist()].to_numpy(dtype=float)
                multiprobe_rows.append({
                    "gene": g,
                    "probe_id": p,
                    "exact_match": p in pids_exact,
                    "raw_scar_log2FC": float(np.mean(y_w24) - np.mean(y_nl)),
                    "raw_jaki_paired_log2FC": float(np.mean(y_jpost - y_jpre)),
                })

    # --- VALIDITY GATE CHECK ---
    def get_row(df: pd.DataFrame, gene: str) -> dict:
        r = df[df["gene"] == gene]
        return r.iloc[0].to_dict() if len(r) else {}

    vg_148_cxcl9 = get_row(res_148_jaki_paired, "CXCL9")
    vg_148_krt35 = get_row(res_148_jaki_paired, "KRT35")
    vg_148_pbo_cxcl9 = get_row(res_148_pbo_paired, "CXCL9")
    vg_806_cxcl9 = get_row(res_806_paired, "CXCL9")
    vg_111_cxcl9 = get_row(res_111_paired, "CXCL9")

    vg_checks = {
        "gse148346_active_cxcl9": (vg_148_cxcl9["mean_log2FC"] < -1.0) and (vg_148_cxcl9["fdr_raw"] < 0.05),
        "gse148346_active_krt35": (vg_148_krt35["mean_log2FC"] > 0.5) and (vg_148_krt35["fdr_raw"] < 0.05),
        "gse148346_placebo_cxcl9_null": (vg_148_pbo_cxcl9["fdr_raw"] >= 0.05),
        "gse80688_cxcl9": (vg_806_cxcl9["mean_log2FC"] < -0.5) and (vg_806_cxcl9["p_raw"] < 0.05),
        "gse111061_cxcl9": (vg_111_cxcl9["mean_log2FC"] < -0.5) and (vg_111_cxcl9["p_raw"] < 0.05),
    }
    validity_pass = all(vg_checks.values())

    print("\n=== VALIDITY GATE ===")
    print("Checks:", vg_checks, "-> OVERALL:", "PASS" if validity_pass else "FAIL")
    print(f"  GSE148346 Active (n=25) CXCL9: log2FC={vg_148_cxcl9['mean_log2FC']:.4f}, p={vg_148_cxcl9['p_raw']:.3e}, FDR={vg_148_cxcl9['fdr_raw']:.3e}")
    print(f"  GSE148346 Active (n=25) KRT35: log2FC={vg_148_krt35['mean_log2FC']:.4f}, p={vg_148_krt35['p_raw']:.3e}, FDR={vg_148_krt35['fdr_raw']:.3e}")
    print(f"  GSE148346 Placebo (n=7) CXCL9: log2FC={vg_148_pbo_cxcl9['mean_log2FC']:.4f}, p={vg_148_pbo_cxcl9['p_raw']:.3e}, FDR={vg_148_pbo_cxcl9['fdr_raw']:.3e}")
    print(f"  GSE80688 (n=28) CXCL9: log2FC={vg_806_cxcl9['mean_log2FC']:.4f}, p={vg_806_cxcl9['p_raw']:.3e}, FDR={vg_806_cxcl9['fdr_raw']:.3e}")
    print(f"  GSE111061 (n=6) CXCL9: log2FC={vg_111_cxcl9['mean_log2FC']:.4f}, p={vg_111_cxcl9['p_raw']:.3e}, FDR={vg_111_cxcl9['fdr_raw']:.3e}")

    # --- NEGATIVE CONTROL CALIBRATION ---
    nc_148_scar = res_148_scar_cs[res_148_scar_cs["gene"].isin(nc_genes)]
    nc_806_paired = res_806_paired[res_806_paired["gene"].isin(nc_genes)]
    nc_111_scar = res_111_scar_cs[res_111_scar_cs["gene"].isin(nc_genes)]

    print("\n=== NEGATIVE CONTROLS ===")
    print("GSE148346 W24_JAKi/NL_W0 adjusted median |resid_log2FC|:", float(nc_148_scar["resid_log2FC"].abs().median()))
    print(nc_148_scar[["gene", "raw_log2FC", "resid_log2FC", "p_resid", "fdr_resid"]].to_string(index=False))
    print("GSE80688 paired residual median |resid_beta0|:", float(nc_806_paired["resid_beta0"].abs().median()))
    print(nc_806_paired[["gene", "mean_log2FC", "resid_beta0", "p_resid", "fdr_resid"]].to_string(index=False))
    print("GSE111061 T24/HC adjusted median |resid_log2FC|:", float(nc_111_scar["resid_log2FC"].abs().median()))
    print(nc_111_scar[["gene", "raw_log2FC", "resid_log2FC", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\nNegative Control |r_partial| with NUPR1/HSPA5:")
    print(f"  GSE148346 median |r_partial| = {nc_pcorr_148['r_partial'].abs().median():.4f}")
    print(f"  GSE80688  median |r_partial| = {nc_pcorr_806['r_partial'].abs().median():.4f}")
    print(f"  GSE111061 median |r_partial| = {nc_pcorr_111['r_partial'].abs().median():.4f}")

    print("\n=== PERMUTATION BENCHMARKS (N=1,000, seed=42) ===")
    for label, pdict in [
        ("GSE148346 W24_JAKi vs NL_W0 (OLS resid)", perm_148_scar),
        ("GSE148346 Paired JAKi (W24 - W0 resid)", perm_148_jaki_paired),
        ("GSE148346 Paired Base (LS_W0 - NL_W0 resid)", perm_148_base_paired),
        ("GSE80688 Paired Tofa (post - pre resid)", perm_806_paired),
        ("GSE111061 T24 vs HC (OLS resid)", perm_111_scar),
        ("GSE111061 Paired Tofa (T24 - T0 resid)", perm_111_paired),
    ]:
        print(f"  {label}: {pdict}")

    print("\n=== MODEL 3 TARGETS: GSE148346 W24_JAKi vs NL_W0 ===")
    print(res_148_scar_cs[res_148_scar_cs["gene"].isin(m1_genes)][["gene", "raw_log2FC", "resid_log2FC", "t_resid", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\n=== MODEL 3 TARGETS: GSE148346 Paired LS_W0 vs NL_W0 (n=15) ===")
    print(res_148_base_paired[res_148_base_paired["gene"].isin(m1_genes)][["gene", "mean_log2FC", "resid_beta0", "t_resid", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\n=== MODEL 3 TARGETS: GSE148346 Paired JAKi W24 vs W0 (n=25) ===")
    print(res_148_jaki_paired[res_148_jaki_paired["gene"].isin(m1_genes)][["gene", "mean_log2FC", "resid_beta0", "t_resid", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\n=== MODEL 3 TARGETS: GSE80688 Paired W8 vs W0 (n=28) ===")
    print(res_806_paired[res_806_paired["gene"].isin(m1_genes)][["gene", "mean_log2FC", "resid_beta0", "t_resid", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\n=== MODEL 3 TARGETS: GSE111061 T24 vs HC ===")
    print(res_111_scar_cs[res_111_scar_cs["gene"].isin(m1_genes)][["gene", "raw_log2FC", "resid_log2FC", "t_resid", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\n=== MODEL 3 TARGETS: GSE111061 Paired T24 vs T0 (n=6) ===")
    print(res_111_paired[res_111_paired["gene"].isin(m1_genes)][["gene", "mean_log2FC", "resid_beta0", "t_resid", "p_resid", "fdr_resid"]].to_string(index=False))

    print("\n=== SIGNIFICANT UPR-MAST PARTIAL CORRELATIONS (FDR < 0.05) ===")
    for name, dfp in [("GSE148346 JAKi", pcorr_148_jaki), ("GSE148346 Base", pcorr_148_base), ("GSE80688", pcorr_806), ("GSE111061", pcorr_111)]:
        sig = dfp[dfp["fdr"] < 0.05].sort_values("fdr")
        print(f"-- {name} (n_sig={len(sig)} / {len(dfp)}) --")
        if len(sig) > 0:
            print(sig.head(15).to_string(index=False))
        else:
            print("Top 5 by |r_partial|:")
            print(dfp.reindex(dfp["r_partial"].abs().sort_values(ascending=False).index).head(5).to_string(index=False))

    print("\n=== MODEL 1 (TRM/DCN) & MODEL 2 (IFNG/KRT) COMPARATORS ===")
    for name, dfc in [
        ("GSE148346 W24/NL_W0", res_148_scar_cs),
        ("GSE148346 JAKi Paired", res_148_jaki_paired),
        ("GSE80688 Paired", res_806_paired),
        ("GSE111061 T24/HC", res_111_scar_cs),
    ]:
        print(f"-- {name} --")
        print(dfc[dfc["gene"].isin(m3_genes + m2_genes)].to_string(index=False))

    # Save full machine-readable results
    out = {
        "cohorts": {
            "GSE148346": {
                "n_samples": len(meta148),
                "n_patients": int(meta148["patient_id"].nunique()),
                "n_nl_w0": len(nl_w0_cols),
                "n_ls_w0": len(ls_w0_cols),
                "n_w24_active": len(w24_active_cols),
                "n_paired_active_jaki": len(pair_jaki),
                "n_paired_placebo": len(pair_pbo),
                "n_paired_nl_vs_ls_w0": len(pair_base),
            },
            "GSE80688": {"n_samples": expr806.shape[1], "n_pairs": len(pre806_cols)},
            "GSE111061": {"n_samples": expr111.shape[1], "n_pairs": len(t0_111_cols), "n_hc": len(hc_111_cols)},
        },
        "validity_gate": {
            "checks": {k: bool(v) for k, v in vg_checks.items()},
            "overall_pass": bool(validity_pass),
            "gse148346_active_cxcl9": vg_148_cxcl9,
            "gse148346_active_krt35": vg_148_krt35,
            "gse148346_placebo_cxcl9": vg_148_pbo_cxcl9,
            "gse80688_cxcl9": vg_806_cxcl9,
            "gse111061_cxcl9": vg_111_cxcl9,
        },
        "negative_controls": {
            "gse148346_scar": nc_148_scar.to_dict(orient="records"),
            "gse80688_paired": nc_806_paired.to_dict(orient="records"),
            "gse111061_scar": nc_111_scar.to_dict(orient="records"),
            "nc_pcorr_148": nc_pcorr_148.to_dict(orient="records"),
            "nc_pcorr_806": nc_pcorr_806.to_dict(orient="records"),
            "nc_pcorr_111": nc_pcorr_111.to_dict(orient="records"),
        },
        "permutations": {
            "gse148346_w24_vs_nl": perm_148_scar,
            "gse148346_jaki_paired": perm_148_jaki_paired,
            "gse148346_base_paired": perm_148_base_paired,
            "gse80688_paired": perm_806_paired,
            "gse111061_t24_vs_hc": perm_111_scar,
            "gse111061_paired": perm_111_paired,
        },
        "tables": {
            "gse148346_jaki_paired": res_148_jaki_paired.to_dict(orient="records"),
            "gse148346_pbo_paired": res_148_pbo_paired.to_dict(orient="records"),
            "gse148346_base_paired": res_148_base_paired.to_dict(orient="records"),
            "gse148346_scar_cs": res_148_scar_cs.to_dict(orient="records"),
            "gse148346_base_cs": res_148_base_cs.to_dict(orient="records"),
            "gse80688_paired": res_806_paired.to_dict(orient="records"),
            "gse111061_paired": res_111_paired.to_dict(orient="records"),
            "gse111061_scar_cs": res_111_scar_cs.to_dict(orient="records"),
            "gse111061_base_cs": res_111_base_cs.to_dict(orient="records"),
            "pcorr_148_jaki": pcorr_148_jaki.to_dict(orient="records"),
            "pcorr_148_base": pcorr_148_base.to_dict(orient="records"),
            "pcorr_806": pcorr_806.to_dict(orient="records"),
            "pcorr_111": pcorr_111.to_dict(orient="records"),
            "gpl570_multiprobes": multiprobe_rows,
        },
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved full results to {OUT_JSON}")


if __name__ == "__main__":
    main()
