#!/usr/bin/env python3
"""
Deterministic Pre-Registered Test #1A & Test #1B Grading Script
Study: psoriasis_relapse | Round: 1 | Engine 4 (Researcher D)

Strictly enforces all locked biological panels (34 genes), contrast directions,
patient-paired statistics, Molecular-Responder sensitivity subgroup (mean log2FC_VG <= -2.0),
Validity Gate, Dual-Lock Lipsitch Negative-Control Calibration (Null Panel + n_perm=1000,
seed=42, NL_baseline expression-decile-matched permutation), and Pass/Fail/Borderline cutoffs
from studies/psoriasis_relapse/artifacts/round_1/test1_protocol.lock.json.
"""

from __future__ import annotations

import gzip
import json
import math
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

_SCRIPT_DIR = Path(__file__).resolve().parent
if (_SCRIPT_DIR / "bio_stats.py").exists() and (_SCRIPT_DIR.parent / "protocols" / "test1_protocol_lock_round1.json").exists():
    # Standalone Zenodo bundle mode (code/ -> bundle root)
    STANDALONE_BUNDLE = True
    BUNDLE_ROOT = _SCRIPT_DIR.parent
    sys.path.insert(0, str(_SCRIPT_DIR))
    import bio_stats  # noqa: E402

    DATA_DIR = BUNDLE_ROOT / "data" / "test_1"
    ROUND_DIR = BUNDLE_ROOT / "results"
    LOCK_PATH = BUNDLE_ROOT / "protocols" / "test1_protocol_lock_round1.json"
    OUT_JSON = ROUND_DIR / "grade_test1_results_round1.json"
else:
    # Monorepo workspace mode
    STANDALONE_BUNDLE = False
    ROOT = _SCRIPT_DIR.parents[3]
    sys.path.insert(0, str(ROOT / ".agents" / "skills" / "abductive-discovery" / "scripts"))
    import bio_stats  # noqa: E402

    STUDY_ROOT = ROOT / "studies" / "psoriasis_relapse"
    DATA_DIR = STUDY_ROOT / "data" / "test_1"
    ROUND_DIR = STUDY_ROOT / "artifacts" / "round_1"
    LOCK_PATH = ROUND_DIR / "test1_protocol.lock.json"
    OUT_JSON = ROUND_DIR / "grade_test1_results.json"


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------

def safe_float(x: Any) -> float | None:
    if x is None:
        return None
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except Exception:
        return None


def round_or_none(x: float | None, ndigits: int = 6) -> float | None:
    if x is None or not math.isfinite(x):
        return None
    return round(float(x), ndigits)


def paired_vector_stats(diffs: np.ndarray, direction: str = "pos") -> dict[str, Any]:
    """Compute exact patient-paired statistics on a vector of within-subject log2FC differences."""
    arr = np.asarray(diffs, dtype=float)
    arr = arr[np.isfinite(arr)]
    n = int(len(arr))
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "median": None, "cohens_dz": None}
    mean_v = float(np.mean(arr))
    med_v = float(np.median(arr))
    sd_v = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    se_v = sd_v / math.sqrt(n) if n > 1 else None
    dz = (mean_v / sd_v) if (n > 1 and sd_v > 1e-12) else None

    if n > 1 and sd_v > 1e-12:
        t_stat = float(mean_v / (sd_v / math.sqrt(n)))
        p_two = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))
        p_pos = float(stats.t.sf(t_stat, df=n - 1))
        p_neg = float(stats.t.cdf(t_stat, df=n - 1))
        t_crit = float(stats.t.ppf(0.975, df=n - 1))
        ci_lo = mean_v - t_crit * se_v
        ci_hi = mean_v + t_crit * se_v
    else:
        t_stat, p_two, p_pos, p_neg, ci_lo, ci_hi = None, None, None, None, None, None

    # Wilcoxon signed-rank test (exact/zero_method wilcox)
    w_p_two = w_p_pos = w_p_neg = None
    nz = arr[np.abs(arr) > 1e-12]
    if len(nz) >= 3:
        try:
            w_p_two = float(stats.wilcoxon(nz, alternative="two-sided").pvalue)
            w_p_pos = float(stats.wilcoxon(nz, alternative="greater").pvalue)
            w_p_neg = float(stats.wilcoxon(nz, alternative="less").pvalue)
        except Exception:
            pass

    p_one = p_pos if direction == "pos" else (p_neg if direction == "neg" else p_two)
    w_one = w_p_pos if direction == "pos" else (w_p_neg if direction == "neg" else w_p_two)

    pct_gt_05 = float(100.0 * np.mean(arr > 0.50))
    pct_lt_m05 = float(100.0 * np.mean(arr < -0.50))

    return {
        "n_pairs": n,
        "mean_log2FC": round_or_none(mean_v, 5),
        "sd_log2FC": round_or_none(sd_v, 5),
        "se_log2FC": round_or_none(se_v, 5),
        "ci95_low": round_or_none(ci_lo, 5),
        "ci95_high": round_or_none(ci_hi, 5),
        "median_log2FC": round_or_none(med_v, 5),
        "cohens_dz": round_or_none(dz, 4),
        "t_stat": round_or_none(t_stat, 4),
        "p_two_sided": p_two,
        "p_one_sided": p_one,
        "p_one_sided_pos": p_pos,
        "p_one_sided_neg": p_neg,
        "wilcoxon_p_two_sided": w_p_two,
        "wilcoxon_p_one_sided": w_one,
        "n_patients_gt_0_5": int(np.sum(arr > 0.50)),
        "pct_patients_gt_0_5": round(pct_gt_05, 2),
        "n_patients_lt_minus_0_5": int(np.sum(arr < -0.50)),
        "pct_patients_lt_minus_0_5": round(pct_lt_m05, 2),
    }


def matched_background_permutation(
    panel_genes: list[str],
    gene_stat_map: dict[str, float],
    gene_nl_expr_map: dict[str, float],
    bg_genes: list[str],
    direction: str = "pos",
    n_perm: int = 1000,
    seed: int = 42,
    n_bins: int = 10,
) -> dict[str, Any]:
    """
    Pre-registered NL_baseline expression-decile-matched background permutation test
    (n_perm=1000, seed=42).
    """
    rng = np.random.default_rng(seed)

    bg_vals = np.array([gene_stat_map[g] for g in bg_genes], dtype=float)
    bg_expr = np.array([gene_nl_expr_map[g] for g in bg_genes], dtype=float)
    valid_bg = np.isfinite(bg_vals) & np.isfinite(bg_expr)
    bg_vals = bg_vals[valid_bg]
    bg_expr = bg_expr[valid_bg]

    p_vals = np.array([gene_stat_map[g] for g in panel_genes if g in gene_stat_map], dtype=float)
    p_expr = np.array([gene_nl_expr_map[g] for g in panel_genes if g in gene_nl_expr_map], dtype=float)
    valid_p = np.isfinite(p_vals) & np.isfinite(p_expr)
    p_vals = p_vals[valid_p]
    p_expr = p_expr[valid_p]

    obs_mean = float(np.mean(p_vals))
    quantiles = np.linspace(0.0, 1.0, n_bins + 1)
    edges = np.unique(np.quantile(bg_expr, quantiles))
    bg_bin_idx = np.clip(np.digitize(bg_expr, edges[1:-1], right=True), 0, len(edges) - 2)
    p_bin_idx = np.clip(np.digitize(p_expr, edges[1:-1], right=True), 0, len(edges) - 2)

    bin_pools = [
        bg_vals[bg_bin_idx == b] if np.any(bg_bin_idx == b) else bg_vals
        for b in range(len(edges) - 1)
    ]

    perm_means = np.empty(n_perm, dtype=float)
    for k in range(n_perm):
        draws = [float(rng.choice(bin_pools[b])) for b in p_bin_idx]
        perm_means[k] = float(np.mean(draws))

    if direction == "pos":
        exceed = int(np.sum(perm_means >= obs_mean))
    elif direction == "neg":
        exceed = int(np.sum(perm_means <= obs_mean))
    else:
        exceed = int(np.sum(np.abs(perm_means) >= abs(obs_mean)))

    p_perm = float((exceed + 1) / (n_perm + 1))
    p_perm_two = float((int(np.sum(np.abs(perm_means) >= abs(obs_mean))) + 1) / (n_perm + 1))

    # Also compute bio_stats unsigned calibration for toolkit concordance
    bs_cal = bio_stats.run_specificity_calibration(
        target_abs_stats=p_vals,
        background_abs_stats=bg_vals,
        background_mean_expr=bg_expr,
        target_mean_expr=p_expr,
        n_perm=n_perm,
        n_bins=n_bins,
        seed=seed,
    )

    return {
        "direction": direction,
        "n_panel_genes": int(len(p_vals)),
        "n_background_genes": int(len(bg_vals)),
        "n_perm": int(n_perm),
        "seed": int(seed),
        "observed_panel_mean": round_or_none(obs_mean, 5),
        "perm_null_mean": round_or_none(float(np.mean(perm_means)), 5),
        "perm_null_sd": round_or_none(float(np.std(perm_means, ddof=1)), 5),
        "perm_null_p95": round_or_none(float(np.quantile(perm_means, 0.95)), 5),
        "perm_null_p05": round_or_none(float(np.quantile(perm_means, 0.05)), 5),
        "p_perm_one_sided": round(p_perm, 6),
        "p_perm_two_sided": round(p_perm_two, 6),
        "biostats_unsigned_p_perm": bs_cal["p_perm"],
    }


def evaluate_paired_contrast(
    gene_expr_mat: np.ndarray,
    gene_list: list[str],
    gene_to_idx: dict[str, int],
    bg_genes: list[str],
    num_col_indices: list[int],
    den_col_indices: list[int],
    nl_ref_col_indices: list[int],
    locked_panels: dict[str, list[str]],
    panel_directions: dict[str, str],
    n_perm: int = 1000,
    seed: int = 42,
    subject_ids: list[str] | None = None,
) -> dict[str, Any]:
    """
    Evaluate all locked genes and panels for a patient-paired contrast:
      diff = expr[:, num_col_indices] - expr[:, den_col_indices]
    where num_col_indices[i] and den_col_indices[i] belong to the SAME subject i.
    """
    assert len(num_col_indices) == len(den_col_indices)
    n_pairs = len(num_col_indices)

    diff_mat = gene_expr_mat[:, num_col_indices] - gene_expr_mat[:, den_col_indices]  # [n_genes, n_pairs]
    mean_diffs = np.mean(diff_mat, axis=1)
    mean_nl = np.mean(gene_expr_mat[:, nl_ref_col_indices], axis=1)

    gene_stat_map = {gene_list[i]: float(mean_diffs[i]) for i in range(len(gene_list))}
    gene_nl_map = {gene_list[i]: float(mean_nl[i]) for i in range(len(gene_list))}

    all_locked_genes: list[str] = []
    for pkey in ("validity_gate", "model_1", "model_2_null", "model_3_covariates", "negative_control_null"):
        for g in locked_panels[pkey]:
            if g not in all_locked_genes:
                all_locked_genes.append(g)

    # Per-gene stats for all 34 locked genes
    per_gene: dict[str, dict[str, Any]] = {}
    raw_pvals_34: list[float] = []
    for g in all_locked_genes:
        if g not in gene_to_idx:
            per_gene[g] = {"status": "MISSING"}
            raw_pvals_34.append(float("nan"))
            continue
        idx = gene_to_idx[g]
        g_diffs = diff_mat[idx, :]
        # Determine predicted direction for gene
        if g in locked_panels["validity_gate"] or g in locked_panels["model_2_zist_suppressed"]:
            gdir = "neg"
        elif g in locked_panels["negative_control_null"]:
            gdir = "two"
        else:
            gdir = "pos"
        st = paired_vector_stats(g_diffs, direction=gdir)
        st["mean_nl_baseline"] = round_or_none(float(mean_nl[idx]), 4)
        st["mean_num"] = round_or_none(float(np.mean(gene_expr_mat[idx, num_col_indices])), 4)
        st["mean_den"] = round_or_none(float(np.mean(gene_expr_mat[idx, den_col_indices])), 4)
        per_gene[g] = st
        raw_pvals_34.append(st["p_two_sided"] if st["p_two_sided"] is not None else float("nan"))

    bh_34 = bio_stats.benjamini_hochberg(raw_pvals_34)
    for g, padj in zip(all_locked_genes, bh_34):
        if "n_pairs" in per_gene[g]:
            per_gene[g]["bh_padj_34"] = round_or_none(padj, 6)

    # Per-panel stats (subject-level panel means + permutation calibration)
    panels_out: dict[str, dict[str, Any]] = {}
    null_panel_mean = None

    # Compute null panel first so we can compute ratio_to_null_drift
    null_genes = [g for g in locked_panels["negative_control_null"] if g in gene_to_idx]
    null_subj_diffs = np.mean(np.vstack([diff_mat[gene_to_idx[g], :] for g in null_genes]), axis=0)
    null_stats = paired_vector_stats(null_subj_diffs, direction="two")
    null_panel_mean = null_stats["mean_log2FC"]

    for pkey, pgenes in locked_panels.items():
        present = [g for g in pgenes if g in gene_to_idx]
        missing = [g for g in pgenes if g not in gene_to_idx]
        pdir = panel_directions.get(pkey, "pos")
        subj_diffs = np.mean(np.vstack([diff_mat[gene_to_idx[g], :] for g in present]), axis=0)
        p_st = paired_vector_stats(subj_diffs, direction=pdir)
        perm = matched_background_permutation(
            panel_genes=present,
            gene_stat_map=gene_stat_map,
            gene_nl_expr_map=gene_nl_map,
            bg_genes=bg_genes,
            direction=pdir,
            n_perm=n_perm,
            seed=seed,
        )
        p_st["genes"] = present
        p_st["missing_genes"] = missing
        p_st["n_genes_pos"] = int(sum(1 for g in present if per_gene[g]["mean_log2FC"] > 0))
        p_st["n_genes_ge_0_35"] = int(sum(1 for g in present if per_gene[g]["mean_log2FC"] >= 0.35))
        p_st["n_genes_le_minus_0_35"] = int(sum(1 for g in present if per_gene[g]["mean_log2FC"] <= -0.35))
        p_st["n_genes_le_minus_1_0"] = int(sum(1 for g in present if per_gene[g]["mean_log2FC"] <= -1.0))
        p_st["permutation"] = perm
        if null_panel_mean is not None and abs(null_panel_mean) > 1e-9:
            p_st["ratio_to_null_drift"] = round(abs(p_st["mean_log2FC"]) / abs(null_panel_mean), 3)
        else:
            p_st["ratio_to_null_drift"] = None
        if subject_ids is not None:
            p_st["per_subject_log2FC"] = {
                sid: round(float(val), 4) for sid, val in zip(subject_ids, subj_diffs)
            }
        panels_out[pkey] = p_st

    # Lipsitch Null Panel Lock A check
    null_indiv_violations = [
        g for g in null_genes
        if abs(per_gene[g]["mean_log2FC"]) > 0.50 and (per_gene[g]["p_two_sided"] is not None and per_gene[g]["p_two_sided"] < 0.05)
    ]
    null_lock_a_pass = (abs(null_panel_mean) < 0.25) and (len(null_indiv_violations) == 0)

    return {
        "n_pairs": n_pairs,
        "subject_ids": subject_ids,
        "null_lock_a": {
            "passed": bool(null_lock_a_pass),
            "null_panel_mean_log2FC": null_panel_mean,
            "abs_mean_lt_0_25": bool(abs(null_panel_mean) < 0.25),
            "individual_violations_gt0_5_p0_05": null_indiv_violations,
        },
        "panels": panels_out,
        "per_gene": per_gene,
    }


# ---------------------------------------------------------------------------
# 1. GSE252029 (Test #1A: VOYAGE 1 Phase 3, GPL13158)
# ---------------------------------------------------------------------------

def parse_series_matrix(path: Path) -> tuple[dict[str, list[str]], list[str], list[str], np.ndarray]:
    """Parse GEO series_matrix.txt.gz returning metadata dict, GSM IDs, probe IDs, float matrix."""
    meta: dict[str, list[str]] = {}
    char_rows: list[list[str]] = []
    probe_ids: list[str] = []
    rows_vals: list[list[float]] = []
    gsms: list[str] = []
    in_table = False
    header_seen = False

    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("!Sample_characteristics_ch1"):
                char_rows.append([v.strip('"') for v in line.split("\t")[1:]])
            elif line.startswith("!Sample_"):
                parts = line.split("\t")
                meta[parts[0]] = [v.strip('"') for v in parts[1:]]
            elif line.startswith("!series_matrix_table_begin"):
                in_table = True
            elif line.startswith("!series_matrix_table_end"):
                in_table = False
            elif in_table:
                parts = line.split("\t")
                if not header_seen:
                    gsms = [x.strip('"') for x in parts[1:]]
                    header_seen = True
                else:
                    probe_ids.append(parts[0].strip('"'))
                    vals = []
                    for x in parts[1:]:
                        x = x.strip('"')
                        vals.append(float(x) if x not in ("", "NA", "null", "NaN") else float("nan"))
                    rows_vals.append(vals)

    meta["_characteristics_rows"] = char_rows  # type: ignore[assignment]
    mat = np.asarray(rows_vals, dtype=float) if rows_vals else np.zeros((0, len(gsms)), dtype=float)
    return meta, gsms, probe_ids, mat


def parse_gpl13158(path: Path) -> tuple[dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
    """Return exact-single-symbol map, all-symbol map (incl. ///), and probe->raw symbol field."""
    exact_map: dict[str, list[str]] = defaultdict(list)
    all_map: dict[str, list[str]] = defaultdict(list)
    probe_to_raw: dict[str, str] = {}

    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        in_tbl = False
        hdr = None
        sym_i = 2
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("!platform_table_begin"):
                in_tbl = True
                continue
            if line.startswith("!platform_table_end"):
                break
            if in_tbl:
                cols = line.split("\t")
                if hdr is None:
                    hdr = cols
                    sym_i = hdr.index("Gene symbol")
                    continue
                pid = cols[0]
                raw = cols[sym_i].strip() if sym_i < len(cols) else ""
                if not raw:
                    continue
                probe_to_raw[pid] = raw
                syms = [s.strip() for s in raw.split("///") if s.strip()]
                if len(syms) == 1:
                    exact_map[syms[0]].append(pid)
                for s in syms:
                    all_map[s].append(pid)
    return exact_map, all_map, probe_to_raw


def collapse_microarray_to_genes(
    mat: np.ndarray,
    probe_ids: list[str],
    exact_map: dict[str, list[str]],
    all_map: dict[str, list[str]],
    locked_genes: list[str],
    use_exact_first: bool = True,
) -> tuple[np.ndarray, list[str], dict[str, int], dict[str, dict[str, Any]]]:
    """
    Collapse multi-probe microarray matrix to unique gene symbols strictly by
    highest mean expression across all samples combined (100% blinded to labels).
    """
    pid_to_row = {pid: i for i, pid in enumerate(probe_ids)}
    probe_means = np.nanmean(mat, axis=1)

    all_symbols = sorted(set(exact_map.keys()) | set(all_map.keys()))
    gene_list: list[str] = []
    gene_rows: list[int] = []
    locked_probe_audit: dict[str, dict[str, Any]] = {}
    locked_set = set(locked_genes)

    for sym in all_symbols:
        exact_pids = [p for p in exact_map.get(sym, []) if p in pid_to_row]
        any_pids = [p for p in all_map.get(sym, []) if p in pid_to_row]
        cand_pids = exact_pids if (use_exact_first and exact_pids) else any_pids
        if not cand_pids:
            continue
        best_pid = max(cand_pids, key=lambda p: float(probe_means[pid_to_row[p]]))
        gene_list.append(sym)
        gene_rows.append(pid_to_row[best_pid])

        if sym in locked_set:
            locked_probe_audit[sym] = {
                "selected_probe": best_pid,
                "selected_mean_all_samples": round(float(probe_means[pid_to_row[best_pid]]), 4),
                "n_exact_probes": len(exact_pids),
                "n_total_probes": len(any_pids),
                "all_matching_probes": [
                    {
                        "probe_id": p,
                        "is_exact_single_gene": p in exact_pids,
                        "mean_all_samples": round(float(probe_means[pid_to_row[p]]), 4),
                    }
                    for p in sorted(any_pids, key=lambda x: -float(probe_means[pid_to_row[x]]))
                ],
            }

    gene_mat = mat[gene_rows, :]
    gene_to_idx = {g: i for i, g in enumerate(gene_list)}
    return gene_mat, gene_list, gene_to_idx, locked_probe_audit


def run_gse252029(lock: dict[str, Any], panel_directions: dict[str, str]) -> dict[str, Any]:
    mat_path = DATA_DIR / "GSE252029_series_matrix.txt.gz"
    gpl_path = DATA_DIR / "GPL13158.annot.gz"
    meta, gsms, probe_ids, mat = parse_series_matrix(mat_path)
    max_val = float(np.nanmax(mat))
    min_val = float(np.nanmin(mat))
    log_transformed = False
    if max_val > 30.0:
        mat = np.log2(np.maximum(mat, 0.0) + 1.0)
        log_transformed = True

    exact_map, all_map, probe_to_raw = parse_gpl13158(gpl_path)
    locked_genes = list(lock["ensembl_id_map"].keys())
    locked_panels = lock["locked_panels"]
    n_perm = int(lock["negative_control_calibration"]["n_perm"])
    seed = int(lock["negative_control_calibration"]["seed"])

    # Parse GSM metadata
    char_rows = meta["_characteristics_rows"]
    sample_info: list[dict[str, str]] = []
    for i, gsm in enumerate(gsms):
        rec = {"gsm": gsm, "col_idx": i}
        for crow in char_rows:
            kv = crow[i]
            if ":" in kv:
                k, v = kv.split(":", 1)
                rec[k.strip().lower()] = v.strip()
        sample_info.append(rec)

    # Index by (subject_id, treatment, time point, skin)
    subj_map: dict[str, dict[tuple[str, str], int]] = defaultdict(dict)
    subj_arm: dict[str, str] = {}
    for rec in sample_info:
        sid = rec["subject id"]
        arm = rec["treatment"]
        tp = rec["time point"]
        skin = rec["skin"]
        subj_map[sid][(tp, skin)] = rec["col_idx"]
        subj_arm[sid] = arm

    # Primary gene matrix (exact single-gene probes first, blinded highest-mean collapse)
    gene_mat, gene_list, gene_to_idx, probe_audit = collapse_microarray_to_genes(
        mat, probe_ids, exact_map, all_map, locked_genes, use_exact_first=True
    )
    # Sensitivity matrix (all probes including multi-gene ///)
    gene_mat_all, gene_list_all, gene_to_idx_all, probe_audit_all = collapse_microarray_to_genes(
        mat, probe_ids, exact_map, all_map, locked_genes, use_exact_first=False
    )

    def get_pairs(arms: set[str], num_key: tuple[str, str], den_key: tuple[str, str]):
        sids, n_cols, d_cols, nl_cols = [], [], [], []
        for sid in sorted(subj_map.keys()):
            if subj_arm[sid] not in arms:
                continue
            d = subj_map[sid]
            if num_key in d and den_key in d:
                sids.append(sid)
                n_cols.append(d[num_key])
                d_cols.append(d[den_key])
                if ("WK_0", "NL") in d:
                    nl_cols.append(d[("WK_0", "NL")])
        if not nl_cols:
            nl_cols = d_cols
        return sids, n_cols, d_cols, nl_cols

    # Collect all WK_0 NL columns across cohort for expression-decile background reference
    all_nl_cols = [rec["col_idx"] for rec in sample_info if rec.get("time point") == "WK_0" and rec.get("skin") == "NL"]

    contrasts: dict[str, Any] = {}
    arm_specs = [
        ("gus_continuous", {"Guselkumab"}),
        ("gus_pooled", {"Guselkumab", "Placebo to Guselkumab"}),
        ("gus_crossover", {"Placebo to Guselkumab"}),
        ("adalimumab", {"Adalimumab"}),
    ]

    for arm_name, arm_set in arm_specs:
        # 1) Validity Gate: WK_48 LS vs WK_0 LS
        vg_sids, vg_num, vg_den, _ = get_pairs(arm_set, ("WK_48", "LS"), ("WK_0", "LS"))
        vg_res = evaluate_paired_contrast(
            gene_mat, gene_list, gene_to_idx, gene_list,
            vg_num, vg_den, all_nl_cols, locked_panels, panel_directions,
            n_perm=n_perm, seed=seed, subject_ids=vg_sids,
        )
        contrasts[f"{arm_name}_WK48_LS_vs_WK0_LS"] = vg_res

        # 2) Primary Persistence: WK_48 LS vs WK_0 NL
        p_sids, p_num, p_den, _ = get_pairs(arm_set, ("WK_48", "LS"), ("WK_0", "NL"))
        p_res = evaluate_paired_contrast(
            gene_mat, gene_list, gene_to_idx, gene_list,
            p_num, p_den, all_nl_cols, locked_panels, panel_directions,
            n_perm=n_perm, seed=seed, subject_ids=p_sids,
        )
        contrasts[f"{arm_name}_WK48_LS_vs_WK0_NL"] = p_res

        # 3) Molecular-Responder Subgroup (mean paired log2FC_VG(WK_48 LS / WK_0 LS) <= -2.0)
        vg_per_subj = vg_res["panels"]["validity_gate"]["per_subject_log2FC"]
        mr_set = {sid for sid, val in vg_per_subj.items() if val <= -2.0}
        mr_sids, mr_num, mr_den = [], [], []
        for sid, nc, dc in zip(p_sids, p_num, p_den):
            if sid in mr_set:
                mr_sids.append(sid)
                mr_num.append(nc)
                mr_den.append(dc)
        if len(mr_sids) >= 3:
            mr_res = evaluate_paired_contrast(
                gene_mat, gene_list, gene_to_idx, gene_list,
                mr_num, mr_den, all_nl_cols, locked_panels, panel_directions,
                n_perm=n_perm, seed=seed, subject_ids=mr_sids,
            )
            contrasts[f"{arm_name}_molecular_responders_WK48_LS_vs_WK0_NL"] = mr_res

        # 4) Baseline active plaque check (WK_0 LS vs WK_0 NL) — positive sign-direction verification
        bl_sids, bl_num, bl_den, _ = get_pairs(arm_set, ("WK_0", "LS"), ("WK_0", "NL"))
        if len(bl_sids) >= 3:
            contrasts[f"{arm_name}_WK0_LS_vs_WK0_NL"] = evaluate_paired_contrast(
                gene_mat, gene_list, gene_to_idx, gene_list,
                bl_num, bl_den, all_nl_cols, locked_panels, panel_directions,
                n_perm=n_perm, seed=seed, subject_ids=bl_sids,
            )

        # 5) Sensitivity check (all probes incl. multi-gene ///) for Guselkumab continuous & pooled
        if arm_name in ("gus_continuous", "gus_pooled"):
            contrasts[f"{arm_name}_WK48_LS_vs_WK0_NL_allprobes_sensitivity"] = evaluate_paired_contrast(
                gene_mat_all, gene_list_all, gene_to_idx_all, gene_list_all,
                p_num, p_den, all_nl_cols, locked_panels, panel_directions,
                n_perm=n_perm, seed=seed, subject_ids=p_sids,
            )

    # Secondary W24 kinetic check for continuous Guselkumab
    w24_sids, w24_num, w24_den, _ = get_pairs({"Guselkumab"}, ("WK_24", "LS"), ("WK_0", "NL"))
    if len(w24_sids) >= 3:
        contrasts["gus_continuous_WK24_LS_vs_WK0_NL"] = evaluate_paired_contrast(
            gene_mat, gene_list, gene_to_idx, gene_list,
            w24_num, w24_den, all_nl_cols, locked_panels, panel_directions,
            n_perm=n_perm, seed=seed, subject_ids=w24_sids,
        )

    # Export ALL matching individual probe stats in gus_continuous WK_48 LS vs WK_0 NL
    pid_to_row = {pid: i for i, pid in enumerate(probe_ids)}
    gc_sids, gc_num, gc_den, _ = get_pairs({"Guselkumab"}, ("WK_48", "LS"), ("WK_0", "NL"))
    all_probe_details: dict[str, list[dict[str, Any]]] = {}
    for g in locked_genes:
        rows = []
        for p in all_map.get(g, []):
            if p not in pid_to_row:
                continue
            r_idx = pid_to_row[p]
            diffs = mat[r_idx, gc_num] - mat[r_idx, gc_den]
            st = paired_vector_stats(diffs, direction="pos")
            rows.append({
                "probe_id": p,
                "gene_symbol_annot": probe_to_raw.get(p, ""),
                "is_selected_primary": (p == probe_audit[g]["selected_probe"]),
                "mean_all_samples": round(float(np.nanmean(mat[r_idx, :])), 4),
                "gus_cont_W48_vs_W0NL_log2FC": st["mean_log2FC"],
                "gus_cont_W48_vs_W0NL_p_two": st["p_two_sided"],
            })
        all_probe_details[g] = rows

    return {
        "accession": "GSE252029",
        "platform": "GPL13158",
        "files_parsed": [mat_path.name, gpl_path.name],
        "n_probes": int(mat.shape[0]),
        "n_unique_genes": len(gene_list),
        "n_samples": len(gsms),
        "n_subjects": len(subj_map),
        "expression_scale": {
            "raw_min": round(min_val, 4),
            "raw_max": round(max_val, 4),
            "log2_transformed_by_script": log_transformed,
        },
        "locked_probe_audit": probe_audit,
        "all_matching_probes_gus_continuous_W48_vs_W0NL": all_probe_details,
        "contrasts": contrasts,
    }


# ---------------------------------------------------------------------------
# 2. GSE197056 (Test #1B-1: ARROW Phase 2a RNA-seq, GPL24676)
# ---------------------------------------------------------------------------

def run_gse197056(lock: dict[str, Any], panel_directions: dict[str, str]) -> dict[str, Any]:
    meta_path = DATA_DIR / "GSE197056_series_matrix.txt.gz"
    counts_path = DATA_DIR / "GSE197056_counts.matrix.gz"
    meta, gsms, _, _ = parse_series_matrix(meta_path)

    ensg_map = lock["ensembl_id_map"]
    rev_ensg = {v: k for k, v in ensg_map.items()}
    locked_panels = lock["locked_panels"]
    n_perm = int(lock["negative_control_calibration"]["n_perm"])
    seed = int(lock["negative_control_calibration"]["seed"])

    # Parse counts matrix
    gene_ids_raw: list[str] = []
    counts_rows: list[list[float]] = []
    with gzip.open(counts_path, "rt", encoding="utf-8", errors="replace") as f:
        hdr = f.readline().rstrip("\r\n").split("\t")
        count_col_names = hdr[6:]
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            gid = parts[0].split(".")[0]
            gene_ids_raw.append(gid)
            counts_rows.append([float(x) for x in parts[6:]])

    raw_counts = np.asarray(counts_rows, dtype=float)  # [n_genes, 111]
    lib_sizes = np.maximum(np.sum(raw_counts, axis=0), 1.0)
    cpm = (raw_counts / lib_sizes[None, :]) * 1e6
    log2_cpm = np.log2(cpm + 1.0)

    # Map GSM metadata to counts matrix column index
    prefix_to_col_idx = {c.split("_")[0]: idx for idx, c in enumerate(count_col_names)}
    char_rows = meta["_characteristics_rows"]
    descs = meta["!Sample_description"]

    sample_info: list[dict[str, Any]] = []
    subj_map: dict[str, dict[tuple[str, str], int]] = defaultdict(dict)
    subj_arm: dict[str, str] = {}
    for i, gsm in enumerate(gsms):
        m = re.search(r"(sam\d+)", descs[i])
        assert m and m.group(1) in prefix_to_col_idx, f"Unmapped sample {gsm}: {descs[i]}"
        col_idx = prefix_to_col_idx[m.group(1)]
        rec: dict[str, Any] = {"gsm": gsm, "col_idx": col_idx, "count_col": count_col_names[col_idx]}
        for crow in char_rows:
            kv = crow[i]
            if ":" in kv:
                k, v = kv.split(":", 1)
                rec[k.strip().lower()] = v.strip()
        sample_info.append(rec)
        sid = rec["individual"]
        subj_map[sid][(rec["timepoint"], rec["tissue"])] = col_idx
        subj_arm[sid] = rec["treatment"]

    # Map gene labels: use HGNC symbol for locked 34 ENSG IDs, ENSG ID otherwise
    gene_list = [rev_ensg.get(gid, gid) for gid in gene_ids_raw]
    gene_to_idx = {g: i for i, g in enumerate(gene_list)}

    # Background permutation universe: filter out genes with CPM < 0.5 in >80% of samples
    frac_cpm_ge_05 = np.mean(cpm >= 0.5, axis=1)
    bg_genes = [gene_list[i] for i in range(len(gene_list)) if frac_cpm_ge_05[i] >= 0.20]

    # Detection rate audit for all 34 locked genes
    detection_audit: dict[str, dict[str, Any]] = {}
    for g, ensg in ensg_map.items():
        idx = gene_to_idx[g]
        detection_audit[g] = {
            "ensembl_id": ensg,
            "pct_samples_raw_count_gt_0": round(float(100.0 * np.mean(raw_counts[idx, :] > 0)), 2),
            "pct_samples_cpm_ge_0_5": round(float(100.0 * frac_cpm_ge_05[idx]), 2),
            "median_cpm": round(float(np.median(cpm[idx, :])), 4),
            "mean_log2_cpm1": round(float(np.mean(log2_cpm[idx, :])), 4),
            "in_background_universe": bool(frac_cpm_ge_05[idx] >= 0.20),
        }

    all_nl_cols = [rec["col_idx"] for rec in sample_info if rec.get("timepoint") == "BL" and rec.get("tissue") == "NL"]

    def get_pairs(arm: str, num_key: tuple[str, str], den_key: tuple[str, str]):
        sids, n_cols, d_cols = [], [], []
        for sid in sorted(subj_map.keys()):
            if subj_arm[sid] != arm:
                continue
            d = subj_map[sid]
            if num_key in d and den_key in d:
                sids.append(sid)
                n_cols.append(d[num_key])
                d_cols.append(d[den_key])
        return sids, n_cols, d_cols

    contrasts: dict[str, Any] = {}
    for arm_key, arm_label in (("gus", "Guselkumab"), ("sec", "Secukinumab")):
        # Validity Gate: W16 LS vs BL LS
        vg_sids, vg_num, vg_den = get_pairs(arm_label, ("W16", "LS"), ("BL", "LS"))
        vg_res = evaluate_paired_contrast(
            log2_cpm, gene_list, gene_to_idx, bg_genes,
            vg_num, vg_den, all_nl_cols, locked_panels, panel_directions,
            n_perm=n_perm, seed=seed, subject_ids=vg_sids,
        )
        contrasts[f"{arm_key}_W16_LS_vs_BL_LS"] = vg_res

        # Primary Persistence: W16 LS vs BL NL
        p_sids, p_num, p_den = get_pairs(arm_label, ("W16", "LS"), ("BL", "NL"))
        p_res = evaluate_paired_contrast(
            log2_cpm, gene_list, gene_to_idx, bg_genes,
            p_num, p_den, all_nl_cols, locked_panels, panel_directions,
            n_perm=n_perm, seed=seed, subject_ids=p_sids,
        )
        contrasts[f"{arm_key}_W16_LS_vs_BL_NL"] = p_res

        # Molecular-Responder Subgroup (mean log2FC_VG <= -2.0)
        vg_per_subj = vg_res["panels"]["validity_gate"]["per_subject_log2FC"]
        mr_set = {sid for sid, val in vg_per_subj.items() if val <= -2.0}
        mr_sids, mr_num, mr_den = [], [], []
        for sid, nc, dc in zip(p_sids, p_num, p_den):
            if sid in mr_set:
                mr_sids.append(sid)
                mr_num.append(nc)
                mr_den.append(dc)
        if len(mr_sids) >= 3:
            contrasts[f"{arm_key}_molecular_responders_W16_LS_vs_BL_NL"] = evaluate_paired_contrast(
                log2_cpm, gene_list, gene_to_idx, bg_genes,
                mr_num, mr_den, all_nl_cols, locked_panels, panel_directions,
                n_perm=n_perm, seed=seed, subject_ids=mr_sids,
            )

        # Baseline active check (BL LS vs BL NL)
        bl_sids, bl_num, bl_den = get_pairs(arm_label, ("BL", "LS"), ("BL", "NL"))
        if len(bl_sids) >= 3:
            contrasts[f"{arm_key}_BL_LS_vs_BL_NL"] = evaluate_paired_contrast(
                log2_cpm, gene_list, gene_to_idx, bg_genes,
                bl_num, bl_den, all_nl_cols, locked_panels, panel_directions,
                n_perm=n_perm, seed=seed, subject_ids=bl_sids,
            )

    return {
        "accession": "GSE197056",
        "platform": "GPL24676 (Illumina Bulk RNA-seq)",
        "files_parsed": [counts_path.name, meta_path.name],
        "n_total_genes_in_matrix": int(raw_counts.shape[0]),
        "n_background_expressed_genes": len(bg_genes),
        "n_samples": len(gsms),
        "n_subjects": len(subj_map),
        "normalization": "log2(CPM + 1); background permutation filter CPM >= 0.5 in >= 20% of samples",
        "locked_gene_detection_audit": detection_audit,
        "contrasts": contrasts,
    }


# ---------------------------------------------------------------------------
# 3. GSE102725 (Test #1B-2: PSORITUS Randomized Withdrawal, GPL17586)
# ---------------------------------------------------------------------------

def parse_gpl17586(path: Path) -> tuple[dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
    """Parse GPL17586_platform.soft.gz gene_assignment column into exact-single & all-symbol maps."""
    exact_map: dict[str, list[str]] = defaultdict(list)
    all_map: dict[str, list[str]] = defaultdict(list)
    probe_to_syms: dict[str, str] = {}

    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        in_tbl = False
        hdr = None
        ga_i = 7
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("!platform_table_begin"):
                in_tbl = True
                continue
            if line.startswith("!platform_table_end"):
                break
            if in_tbl:
                cols = line.split("\t")
                if hdr is None:
                    hdr = cols
                    ga_i = hdr.index("gene_assignment")
                    continue
                pid = cols[0]
                ga = cols[ga_i] if ga_i < len(cols) else ""
                if not ga or ga == "---":
                    continue
                syms: list[str] = []
                seen = set()
                for entry in ga.split(" /// "):
                    parts = [p.strip() for p in entry.split(" // ")]
                    if len(parts) >= 2 and parts[1] and parts[1] != "---" and parts[1] not in seen:
                        syms.append(parts[1])
                        seen.add(parts[1])
                if not syms:
                    continue
                probe_to_syms[pid] = " /// ".join(syms)
                if len(syms) == 1:
                    exact_map[syms[0]].append(pid)
                for s in syms:
                    all_map[s].append(pid)
    return exact_map, all_map, probe_to_syms


def run_gse102725(lock: dict[str, Any], panel_directions: dict[str, str]) -> dict[str, Any]:
    mat_path = DATA_DIR / "GSE102725_series_matrix.txt.gz"
    gpl_path = DATA_DIR / "GPL17586_platform.soft.gz"
    meta, gsms, probe_ids, mat = parse_series_matrix(mat_path)
    max_val = float(np.nanmax(mat))
    min_val = float(np.nanmin(mat))
    log_transformed = False
    if max_val > 30.0:
        mat = np.log2(np.maximum(mat, 0.0) + 1.0)
        log_transformed = True

    exact_map, all_map, probe_to_syms = parse_gpl17586(gpl_path)
    locked_genes = list(lock["ensembl_id_map"].keys())
    locked_panels = lock["locked_panels"]
    n_perm = int(lock["negative_control_calibration"]["n_perm"])
    seed = int(lock["negative_control_calibration"]["seed"])

    gene_mat, gene_list, gene_to_idx, probe_audit = collapse_microarray_to_genes(
        mat, probe_ids, exact_map, all_map, locked_genes, use_exact_first=True
    )

    # Parse titles: e.g. 'Skin_3001/004 V14 (P)_rep5', 'Skin_3001/004 V2 non-les. (P)_rep5', 'Skin_3001/004 V9 (P)_rep5', 'Skin_3001/004 V2 (P)_rep5'
    titles = meta["!Sample_title"]
    sources = meta["!Sample_source_name_ch1"]
    subj_map: dict[str, dict[str, int]] = defaultdict(dict)
    subj_arm: dict[str, str] = {}

    for i, (gsm, title, src) in enumerate(zip(gsms, titles, sources)):
        m = re.match(r"Skin_([^\s]+)\s+(V2 non-les\.|V2|V9|V14)\s+\(([PV])\)", title)
        assert m, f"Could not parse GSE102725 title: {title}"
        sid, visit_raw, arm = m.group(1), m.group(2), m.group(3)
        if visit_raw == "V2 non-les.":
            state = "V2_NL"
        elif visit_raw == "V2":
            state = "V2_LS"
        elif visit_raw == "V9":
            state = "V9_LS"
        elif visit_raw == "V14":
            state = "V14_LS"
        else:
            raise ValueError(visit_raw)
        subj_map[sid][state] = i
        subj_arm[sid] = arm

    all_sids = sorted(subj_map.keys())
    p_sids = [s for s in all_sids if subj_arm[s] == "P"]  # Placebo withdrawal (n=5)
    v_sids = [s for s in all_sids if subj_arm[s] == "V"]  # Continued Verum secukinumab (n=5)

    nl_cols_all = [subj_map[s]["V2_NL"] for s in all_sids]

    contrasts: dict[str, Any] = {}
    # 1) Validity Gate: V9_LS vs V2_LS (n=10)
    contrasts["all_V9_LS_vs_V2_LS"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V9_LS"] for s in all_sids],
        [subj_map[s]["V2_LS"] for s in all_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=all_sids,
    )
    # 2) On-drug persistence at W16 cleared: V9_LS vs V2_NL (n=10)
    contrasts["all_V9_LS_vs_V2_NL"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V9_LS"] for s in all_sids],
        [subj_map[s]["V2_NL"] for s in all_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=all_sids,
    )
    # 3) Baseline active check: V2_LS vs V2_NL (n=10)
    contrasts["all_V2_LS_vs_V2_NL"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V2_LS"] for s in all_sids],
        [subj_map[s]["V2_NL"] for s in all_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=all_sids,
    )
    # 4) Placebo withdrawal V14_P vs V9_LS (n=5) and V14_P vs V2_NL (n=5)
    contrasts["placebo_V14_vs_V9"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V14_LS"] for s in p_sids],
        [subj_map[s]["V9_LS"] for s in p_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=p_sids,
    )
    contrasts["placebo_V14_vs_V2_NL"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V14_LS"] for s in p_sids],
        [subj_map[s]["V2_NL"] for s in p_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=p_sids,
    )
    # 5) Continued Verum V14_V vs V9_LS (n=5) and V14_V vs V2_NL (n=5)
    contrasts["verum_V14_vs_V9"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V14_LS"] for s in v_sids],
        [subj_map[s]["V9_LS"] for s in v_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=v_sids,
    )
    contrasts["verum_V14_vs_V2_NL"] = evaluate_paired_contrast(
        gene_mat, gene_list, gene_to_idx, gene_list,
        [subj_map[s]["V14_LS"] for s in v_sids],
        [subj_map[s]["V2_NL"] for s in v_sids],
        nl_cols_all, locked_panels, panel_directions,
        n_perm=n_perm, seed=seed, subject_ids=v_sids,
    )

    # 6) Locked Post-Withdrawal Rebound Contrast:
    # Delta_rebound = mean(V14_Placebo - V9) [n=5] - mean(V14_Verum - V9) [n=5]
    p_diff_mat = gene_mat[:, [subj_map[s]["V14_LS"] for s in p_sids]] - gene_mat[:, [subj_map[s]["V9_LS"] for s in p_sids]]
    v_diff_mat = gene_mat[:, [subj_map[s]["V14_LS"] for s in v_sids]] - gene_mat[:, [subj_map[s]["V9_LS"] for s in v_sids]]
    delta_rebound_vec = np.mean(p_diff_mat, axis=1) - np.mean(v_diff_mat, axis=1)
    mean_nl = np.mean(gene_mat[:, nl_cols_all], axis=1)
    gene_stat_map = {gene_list[i]: float(delta_rebound_vec[i]) for i in range(len(gene_list))}
    gene_nl_map = {gene_list[i]: float(mean_nl[i]) for i in range(len(gene_list))}

    rebound_per_gene: dict[str, Any] = {}
    for g in locked_genes:
        idx = gene_to_idx[g]
        pv = p_diff_mat[idx, :]
        vv = v_diff_mat[idx, :]
        t_res = stats.ttest_ind(pv, vv, equal_var=False)
        rebound_per_gene[g] = {
            "mean_V14P_minus_V9": round(float(np.mean(pv)), 5),
            "mean_V14V_minus_V9": round(float(np.mean(vv)), 5),
            "delta_rebound": round(float(np.mean(pv) - np.mean(vv)), 5),
            "welch_t": round_or_none(float(t_res.statistic), 4),
            "welch_p_two_sided": safe_float(t_res.pvalue),
        }

    rebound_panels: dict[str, Any] = {}
    rebound_dirs = dict(panel_directions)
    rebound_dirs["validity_gate"] = "pos"  # During placebo withdrawal, epidermal VG rebounds POSITIVE (> +0.50)

    null_genes = locked_panels["negative_control_null"]
    null_rebound_mean = float(np.mean([delta_rebound_vec[gene_to_idx[g]] for g in null_genes]))

    for pkey, pgenes in locked_panels.items():
        p_subj = np.mean(np.vstack([p_diff_mat[gene_to_idx[g], :] for g in pgenes]), axis=0)
        v_subj = np.mean(np.vstack([v_diff_mat[gene_to_idx[g], :] for g in pgenes]), axis=0)
        d_reb = float(np.mean(p_subj) - np.mean(v_subj))
        t_res = stats.ttest_ind(p_subj, v_subj, equal_var=False)
        pdir = rebound_dirs.get(pkey, "pos")
        perm = matched_background_permutation(
            panel_genes=pgenes,
            gene_stat_map=gene_stat_map,
            gene_nl_expr_map=gene_nl_map,
            bg_genes=gene_list,
            direction=pdir,
            n_perm=n_perm,
            seed=seed,
        )
        rebound_panels[pkey] = {
            "genes": pgenes,
            "n_placebo": len(p_sids),
            "n_verum": len(v_sids),
            "mean_V14P_minus_V9": round(float(np.mean(p_subj)), 5),
            "mean_V14V_minus_V9": round(float(np.mean(v_subj)), 5),
            "delta_rebound": round(d_reb, 5),
            "welch_t": round_or_none(float(t_res.statistic), 4),
            "welch_p_two_sided": safe_float(t_res.pvalue),
            "ratio_to_null_drift": round(abs(d_reb) / abs(null_rebound_mean), 3) if abs(null_rebound_mean) > 1e-9 else None,
            "permutation": perm,
            "per_subject_placebo_V14_minus_V9": {s: round(float(x), 4) for s, x in zip(p_sids, p_subj)},
            "per_subject_verum_V14_minus_V9": {s: round(float(x), 4) for s, x in zip(v_sids, v_subj)},
        }

    contrasts["withdrawal_delta_rebound_P_vs_V"] = {
        "n_placebo": len(p_sids),
        "n_verum": len(v_sids),
        "placebo_subjects": p_sids,
        "verum_subjects": v_sids,
        "null_panel_delta_rebound": round(null_rebound_mean, 5),
        "panels": rebound_panels,
        "per_gene": rebound_per_gene,
    }

    return {
        "accession": "GSE102725",
        "platform": "GPL17586 (Affymetrix HTA 2.0)",
        "files_parsed": [mat_path.name, gpl_path.name],
        "n_probes": int(mat.shape[0]),
        "n_unique_genes": len(gene_list),
        "n_samples": len(gsms),
        "n_subjects": len(all_sids),
        "n_placebo_subjects": len(p_sids),
        "n_verum_subjects": len(v_sids),
        "expression_scale": {
            "raw_min": round(min_val, 4),
            "raw_max": round(max_val, 4),
            "log2_transformed_by_script": log_transformed,
        },
        "locked_probe_audit": probe_audit,
        "contrasts": contrasts,
    }


# ---------------------------------------------------------------------------
# 4. Pre-Registered Adjudication Engine
# ---------------------------------------------------------------------------

def adjudicate(gse252: dict[str, Any], gse197: dict[str, Any], gse102: dict[str, Any]) -> dict[str, Any]:
    # --- Validity Gate ---
    vg_252_cont = gse252["contrasts"]["gus_continuous_WK48_LS_vs_WK0_LS"]["panels"]["validity_gate"]
    vg_252_pool = gse252["contrasts"]["gus_pooled_WK48_LS_vs_WK0_LS"]["panels"]["validity_gate"]
    vg_197_gus = gse197["contrasts"]["gus_W16_LS_vs_BL_LS"]["panels"]["validity_gate"]
    vg_197_sec = gse197["contrasts"]["sec_W16_LS_vs_BL_LS"]["panels"]["validity_gate"]
    vg_102_clr = gse102["contrasts"]["all_V9_LS_vs_V2_LS"]["panels"]["validity_gate"]
    vg_102_reb = gse102["contrasts"]["withdrawal_delta_rebound_P_vs_V"]["panels"]["validity_gate"]

    vg_checks = {
        "GSE252029_gus_continuous": (
            vg_252_cont["mean_log2FC"] <= -1.50
            and vg_252_cont["p_two_sided"] < 0.001
            and vg_252_cont["n_genes_le_minus_1_0"] >= 4
        ),
        "GSE252029_gus_pooled": (
            vg_252_pool["mean_log2FC"] <= -1.50
            and vg_252_pool["p_two_sided"] < 0.001
            and vg_252_pool["n_genes_le_minus_1_0"] >= 4
        ),
        "GSE197056_gus": (
            vg_197_gus["mean_log2FC"] <= -1.00
            and vg_197_gus["p_two_sided"] < 0.01
        ),
        "GSE197056_sec": (
            vg_197_sec["mean_log2FC"] <= -1.00
            and vg_197_sec["p_two_sided"] < 0.01
        ),
        "GSE102725_clearance": (
            vg_102_clr["mean_log2FC"] <= -1.50
            and vg_102_clr["p_two_sided"] < 0.001
        ),
        "GSE102725_withdrawal_rebound": (
            vg_102_reb["delta_rebound"] > 0.50
        ),
    }
    vg_pass = all(vg_checks.values())

    # --- Negative-Control Lock A (Null Panel Drift) ---
    nc_checks = {
        "GSE252029_gus_continuous": gse252["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["null_lock_a"]["passed"],
        "GSE252029_gus_pooled": gse252["contrasts"]["gus_pooled_WK48_LS_vs_WK0_NL"]["null_lock_a"]["passed"],
        "GSE197056_gus": gse197["contrasts"]["gus_W16_LS_vs_BL_NL"]["null_lock_a"]["passed"],
        "GSE197056_sec": gse197["contrasts"]["sec_W16_LS_vs_BL_NL"]["null_lock_a"]["passed"],
        "GSE102725_V9_vs_V2NL": gse102["contrasts"]["all_V9_LS_vs_V2_NL"]["null_lock_a"]["passed"],
    }
    nc_lock_a_pass = all(nc_checks.values())

    def check_panel_pos(panel_dict: dict[str, Any], thresh: float = 0.35) -> bool:
        ratio_ok = (panel_dict["ratio_to_null_drift"] is None) or (panel_dict["ratio_to_null_drift"] >= 2.0)
        return bool(
            panel_dict["mean_log2FC"] >= thresh
            and panel_dict["p_one_sided"] is not None
            and panel_dict["p_one_sided"] < 0.05
            and panel_dict["permutation"]["p_perm_one_sided"] < 0.05
            and ratio_ok
        )

    def check_panel_rebound_pos(panel_dict: dict[str, Any], thresh: float = 0.35) -> bool:
        ratio_ok = (panel_dict["ratio_to_null_drift"] is None) or (panel_dict["ratio_to_null_drift"] >= 2.0)
        return bool(
            panel_dict["delta_rebound"] >= thresh
            and panel_dict["permutation"]["p_perm_one_sided"] < 0.05
            and ratio_ok
        )

    # Check Model 1 (full, 1a, 1b)
    m1_keys = ("model_1", "model_1a_myeloid_stromal", "model_1b_mast_cell")
    c252_cont = gse252["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["panels"]
    c252_cont_mr = gse252["contrasts"].get("gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL", {}).get("panels", {})
    c252_pool = gse252["contrasts"]["gus_pooled_WK48_LS_vs_WK0_NL"]["panels"]
    c252_pool_mr = gse252["contrasts"].get("gus_pooled_molecular_responders_WK48_LS_vs_WK0_NL", {}).get("panels", {})
    c197_gus = gse197["contrasts"]["gus_W16_LS_vs_BL_NL"]["panels"]
    c102_reb = gse102["contrasts"]["withdrawal_delta_rebound_P_vs_V"]["panels"]

    m1_pass_252_cont = any(
        check_panel_pos(c252_cont[k]) and (bool(c252_cont_mr) and check_panel_pos(c252_cont_mr[k]))
        for k in m1_keys
    )
    m1_pass_252_pool = any(
        check_panel_pos(c252_pool[k]) and (bool(c252_pool_mr) and check_panel_pos(c252_pool_mr[k]))
        for k in m1_keys
    )
    m1_rep_197 = any(
        c197_gus[k]["mean_log2FC"] >= 0.35 and c197_gus[k]["permutation"]["p_perm_one_sided"] < 0.05
        for k in m1_keys
    )
    m1_rep_102 = any(check_panel_rebound_pos(c102_reb[k], 0.35) for k in m1_keys)

    m1_fail_252 = all(
        (c252_cont[k]["mean_log2FC"] < 0.15 or c252_cont[k]["permutation"]["p_perm_one_sided"] >= 0.10)
        for k in m1_keys
    )
    m1_fail_197 = all(
        (c197_gus[k]["mean_log2FC"] < 0.15 or c197_gus[k]["permutation"]["p_perm_one_sided"] >= 0.10)
        for k in m1_keys
    )
    m1_fail_102 = all(
        (c102_reb[k]["delta_rebound"] < 0.25 or c102_reb[k]["permutation"]["p_perm_one_sided"] >= 0.10)
        for k in m1_keys
    )

    # Check Model 2
    def check_m2(panels_d: dict[str, Any]) -> bool:
        z = panels_d["model_2_zist_suppressed"]
        r = panels_d["model_2_t17_readiness"]
        z_ok = (z["mean_log2FC"] <= -0.35) and (z["permutation"]["p_perm_one_sided"] < 0.05)
        r_ok = (r["mean_log2FC"] >= 0.35) and (r["permutation"]["p_perm_one_sided"] < 0.05)
        return bool(z_ok or r_ok)

    m2_pass_252 = check_m2(c252_cont) or check_m2(c252_pool)
    m2_pass_197 = check_m2(c197_gus)

    # Check Model 3 Wildcard
    m3_252_cont = check_panel_pos(c252_cont["model_3_covariates"], 0.35)
    m3_252_pool = check_panel_pos(c252_pool["model_3_covariates"], 0.35)
    m3_197_gus = c197_gus["model_3_covariates"]["mean_log2FC"] >= 0.35 and c197_gus["model_3_covariates"]["permutation"]["p_perm_one_sided"] < 0.05
    m3_active_tx_fail = (
        c252_cont["model_3_covariates"]["mean_log2FC"] < 0.15
        or c252_cont["model_3_covariates"]["permutation"]["p_perm_one_sided"] >= 0.10
    )

    # Overall verdict per locked rules
    if not vg_pass or not nc_lock_a_pass:
        overall_verdict = "INVALID / QC FAILED"
    elif (m1_pass_252_cont or m1_pass_252_pool) and (m1_rep_197 or m1_rep_102):
        overall_verdict = "PASS — Model 1 Supported (Proceed to Test #2 Bridge)"
    elif m1_fail_252 and m1_fail_197 and m1_fail_102 and (m2_pass_252 or m2_pass_197 or (m3_252_cont and m3_197_gus)):
        overall_verdict = "FAIL — Model 1 Claim Falsified (Model 2 Wins Test #1)"
    else:
        overall_verdict = "BORDERLINE / INCONCLUSIVE"

    return {
        "validity_gate_status": "PASS" if vg_pass else "FAIL",
        "validity_gate_checks": vg_checks,
        "negative_control_lock_a_status": "PASS" if nc_lock_a_pass else "FAIL",
        "negative_control_lock_a_checks": nc_checks,
        "model_1_checks": {
            "pass_GSE252029_cont_and_MR": m1_pass_252_cont,
            "pass_GSE252029_pool_and_MR": m1_pass_252_pool,
            "replicate_GSE197056_gus": m1_rep_197,
            "rebound_GSE102725": m1_rep_102,
            "fail_GSE252029_cont": m1_fail_252,
            "fail_GSE197056_gus": m1_fail_197,
            "fail_GSE102725": m1_fail_102,
        },
        "model_2_checks": {
            "pass_GSE252029": m2_pass_252,
            "pass_GSE197056_gus": m2_pass_197,
        },
        "model_3_checks": {
            "pass_GSE252029_cont": m3_252_cont,
            "pass_GSE252029_pool": m3_252_pool,
            "replicate_GSE197056_gus": m3_197_gus,
            "active_transcription_refuted_W48": m3_active_tx_fail,
        },
        "official_verdict": overall_verdict,
    }


def main() -> None:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    panel_directions = {
        "validity_gate": "neg",
        "model_1": "pos",
        "model_1a_myeloid_stromal": "pos",
        "model_1b_mast_cell": "pos",
        "model_2_null": "two",
        "model_2_zist_suppressed": "neg",
        "model_2_t17_readiness": "pos",
        "model_3_covariates": "pos",
        "negative_control_null": "two",
    }

    print("[1/3] Grading Test #1A: GSE252029 (VOYAGE 1 Phase 3, GPL13158)...")
    res_252 = run_gse252029(lock, panel_directions)
    print("[2/3] Grading Test #1B-1: GSE197056 (ARROW Phase 2a RNA-seq, GPL24676)...")
    res_197 = run_gse197056(lock, panel_directions)
    print("[3/3] Grading Test #1B-2: GSE102725 (PSORITUS Randomized Withdrawal, GPL17586)...")
    res_102 = run_gse102725(lock, panel_directions)

    adj = adjudicate(res_252, res_197, res_102)

    # Disqualifying / methodological caveats
    caveats: list[str] = []
    if adj["validity_gate_status"] != "PASS":
        caveats.append("Validity Gate FAILED in one or more cohorts.")
    if adj["negative_control_lock_a_status"] != "PASS":
        caveats.append("Negative-Control Lock A (Null Panel drift) FAILED in one or more cohorts.")
    # Low-detection genes in GSE197056 RNA-seq
    low_det = [
        g for g, info in res_197["locked_gene_detection_audit"].items()
        if info["pct_samples_cpm_ge_0_5"] < 20.0
    ]
    if low_det:
        caveats.append(
            f"Bulk RNA-seq low abundance (<20% samples with CPM >= 0.5 in GSE197056): {', '.join(low_det)}"
        )
    caveats.append(
        "GSE102725 withdrawal arms have n=5 Placebo vs n=5 Verum (<8/group; panel-level directional & permutation statistics only per pre-registered guardrail)."
    )
    caveats.append(
        "All three Test #1 cohorts are full-thickness bulk skin biopsies (microarray/bulk RNA-seq); single-cell focal rare-DC niches and passive low-turnover ECM proteins can experience bulk dilution."
    )

    summary_manifest = bio_stats.build_summary_manifest(
        cohorts={
            "GSE252029": {"total_qc_cells": 0, "n_samples": res_252["n_samples"]},
            "GSE197056": {"total_qc_cells": 0, "n_samples": res_197["n_samples"]},
            "GSE102725": {"total_qc_cells": 0, "n_samples": res_102["n_samples"]},
        },
        disqualifying_caveats=caveats,
        compartment_denominators={
            "assay_modality": "Full-Thickness Bulk Skin Biopsy (Microarray + Bulk RNA-seq)",
            "GSE252029_total_samples": res_252["n_samples"],
            "GSE252029_unique_subjects": res_252["n_subjects"],
            "GSE252029_gus_continuous_W48_vs_W0NL_pairs": res_252["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["n_pairs"],
            "GSE252029_gus_continuous_MR_pairs": res_252["contrasts"].get("gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL", {}).get("n_pairs", 0),
            "GSE252029_gus_pooled_W48_vs_W0NL_pairs": res_252["contrasts"]["gus_pooled_WK48_LS_vs_WK0_NL"]["n_pairs"],
            "GSE252029_gus_pooled_MR_pairs": res_252["contrasts"].get("gus_pooled_molecular_responders_WK48_LS_vs_WK0_NL", {}).get("n_pairs", 0),
            "GSE252029_adalimumab_W48_vs_W0NL_pairs": res_252["contrasts"]["adalimumab_WK48_LS_vs_WK0_NL"]["n_pairs"],
            "GSE197056_total_samples": res_197["n_samples"],
            "GSE197056_unique_subjects": res_197["n_subjects"],
            "GSE197056_gus_W16_vs_BLNL_pairs": res_197["contrasts"]["gus_W16_LS_vs_BL_NL"]["n_pairs"],
            "GSE197056_gus_MR_pairs": res_197["contrasts"].get("gus_molecular_responders_W16_LS_vs_BL_NL", {}).get("n_pairs", 0),
            "GSE197056_sec_W16_vs_BLNL_pairs": res_197["contrasts"]["sec_W16_LS_vs_BL_NL"]["n_pairs"],
            "GSE197056_sec_MR_pairs": res_197["contrasts"].get("sec_molecular_responders_W16_LS_vs_BL_NL", {}).get("n_pairs", 0),
            "GSE102725_total_samples": res_102["n_samples"],
            "GSE102725_unique_subjects": res_102["n_subjects"],
            "GSE102725_placebo_withdrawal_subjects": res_102["n_placebo_subjects"],
            "GSE102725_continued_verum_subjects": res_102["n_verum_subjects"],
        },
    )

    out = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "study": lock["study"],
        "round": lock["round"],
        "protocol_lock_path": str(LOCK_PATH),
        "summary_manifest": summary_manifest,
        "adjudication": adj,
        "GSE252029": res_252,
        "GSE197056": res_197,
        "GSE102725": res_102,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\n[DONE] Saved full results to {OUT_JSON}")

    # Print crisp console summary
    print("\n" + "=" * 88)
    print("SUMMARY OF PRE-REGISTERED TEST #1A & #1B RESULTS")
    print("=" * 88)
    print("VALIDITY GATE:", adj["validity_gate_status"], adj["validity_gate_checks"])
    print("NULL PANEL LOCK A:", adj["negative_control_lock_a_status"], adj["negative_control_lock_a_checks"])
    print("OFFICIAL VERDICT:", adj["official_verdict"])
    print("MODEL 1 CHECKS:", adj["model_1_checks"])
    print("MODEL 2 CHECKS:", adj["model_2_checks"])
    print("MODEL 3 CHECKS:", adj["model_3_checks"])

    def show_panels(title: str, panels: dict[str, Any], is_rebound: bool = False):
        print(f"\n--- {title} ---")
        for pk in ("validity_gate", "model_1", "model_1a_myeloid_stromal", "model_1b_mast_cell",
                   "model_2_zist_suppressed", "model_2_t17_readiness", "model_3_covariates", "negative_control_null"):
            p = panels[pk]
            if is_rebound:
                print(
                    f"  {pk:26s} | Delta={p['delta_rebound']:+.4f} (P={p['mean_V14P_minus_V9']:+.3f}, V={p['mean_V14V_minus_V9']:+.3f}) "
                    f"| welch_p={p['welch_p_two_sided']:.4g} | p_perm={p['permutation']['p_perm_one_sided']:.4f}"
                )
            else:
                p1 = p["p_one_sided"]
                p1_str = f"{p1:.4g}" if p1 is not None else "NA"
                print(
                    f"  {pk:26s} | n={p['n_pairs']:2d} | mean={p['mean_log2FC']:+.4f} | dz={str(p['cohens_dz']):>7s} "
                    f"| p_one={p1_str:>9s} | p_perm={p['permutation']['p_perm_one_sided']:.4f} "
                    f"| >0.5:{p['pct_patients_gt_0_5']:5.1f}%"
                )

    show_panels("GSE252029 Gus Cont WK48_LS vs WK0_LS (VG)", res_252["contrasts"]["gus_continuous_WK48_LS_vs_WK0_LS"]["panels"])
    show_panels("GSE252029 Gus Cont WK48_LS vs WK0_NL (PRIMARY)", res_252["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["panels"])
    if "gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL" in res_252["contrasts"]:
        show_panels("GSE252029 Gus Cont MR WK48_LS vs WK0_NL", res_252["contrasts"]["gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL"]["panels"])
    show_panels("GSE252029 Gus Pooled WK48_LS vs WK0_NL", res_252["contrasts"]["gus_pooled_WK48_LS_vs_WK0_NL"]["panels"])
    if "gus_pooled_molecular_responders_WK48_LS_vs_WK0_NL" in res_252["contrasts"]:
        show_panels("GSE252029 Gus Pooled MR WK48_LS vs WK0_NL", res_252["contrasts"]["gus_pooled_molecular_responders_WK48_LS_vs_WK0_NL"]["panels"])
    show_panels("GSE252029 Adalimumab WK48_LS vs WK0_NL", res_252["contrasts"]["adalimumab_WK48_LS_vs_WK0_NL"]["panels"])

    show_panels("GSE197056 Gus W16_LS vs BL_LS (VG)", res_197["contrasts"]["gus_W16_LS_vs_BL_LS"]["panels"])
    show_panels("GSE197056 Gus W16_LS vs BL_NL (REPL)", res_197["contrasts"]["gus_W16_LS_vs_BL_NL"]["panels"])
    if "gus_molecular_responders_W16_LS_vs_BL_NL" in res_197["contrasts"]:
        show_panels("GSE197056 Gus MR W16_LS vs BL_NL", res_197["contrasts"]["gus_molecular_responders_W16_LS_vs_BL_NL"]["panels"])
    show_panels("GSE197056 Sec W16_LS vs BL_NL", res_197["contrasts"]["sec_W16_LS_vs_BL_NL"]["panels"])

    show_panels("GSE102725 All V9_LS vs V2_LS (VG)", res_102["contrasts"]["all_V9_LS_vs_V2_LS"]["panels"])
    show_panels("GSE102725 All V9_LS vs V2_NL (On-drug)", res_102["contrasts"]["all_V9_LS_vs_V2_NL"]["panels"])
    show_panels("GSE102725 Withdrawal Rebound (P-V)", res_102["contrasts"]["withdrawal_delta_rebound_P_vs_V"]["panels"], is_rebound=True)


if __name__ == "__main__":
    main()
