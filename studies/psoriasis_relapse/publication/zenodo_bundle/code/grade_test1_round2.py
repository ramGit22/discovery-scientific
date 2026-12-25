#!/usr/bin/env python3
"""
Pre-Registered Test #1 Grader — Abductive Discovery Critic v1.7 (Round 2 of 2 MAX: psoriasis_relapse)
Strictly executes every locked metric, QC floor, Validity Gate, Negative-Control Calibration,
Anti-Sign-Flip check, and Pass/Fail/Borderline cutoff from:
  studies/psoriasis_relapse/artifacts/round_2/test1_protocol.lock.json

Memory- & Disk-Safe Streaming Architecture:
  Streams each GSM's verified NCBI GEO HTTPS 10x `features.tsv.gz` and `matrix.mtx.gz` directly in
  chunked low-RAM passes (<250 MB peak RAM), enforces exact locked cell QC & lineage gating, and
  persists compact compressed pseudobulk+QC caches (~50 KB/GSM) in
  `studies/psoriasis_relapse/data/test_1/round_2/cache/` for 100% deterministic reproducibility.
"""

from __future__ import annotations

import gc
import gzip
import io
import json
import math
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import sparse, stats

# Import shared biostatistics toolkit (supports standalone Zenodo bundle OR workspace monorepo)
_SCRIPT_DIR = Path(__file__).resolve().parent
if (_SCRIPT_DIR / "bio_stats.py").exists() and (_SCRIPT_DIR.parent / "protocols" / "test1_protocol_lock_round2.json").exists():
    STANDALONE_BUNDLE = True
    BUNDLE_ROOT = _SCRIPT_DIR.parent
    REPO_ROOT = BUNDLE_ROOT
    sys.path.insert(0, str(_SCRIPT_DIR))
    import bio_stats  # noqa: E402

    ROUND_DIR = BUNDLE_ROOT / "results"
    DATA_DIR = BUNDLE_ROOT / "data" / "test_1" / "round_2"
    CACHE_DIR = DATA_DIR / "cache"
    LOCK_PATH = BUNDLE_ROOT / "protocols" / "test1_protocol_lock_round2.json"
    META_PATH = BUNDLE_ROOT / "results" / "all_geo_soft_metadata.json"
    OUT_JSON = ROUND_DIR / "grade_test1_results_round2.json"
else:
    STANDALONE_BUNDLE = False
    REPO_ROOT = _SCRIPT_DIR.parents[3]
    SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "abductive-discovery" / "scripts"
    sys.path.insert(0, str(SCRIPTS_DIR))
    import bio_stats  # noqa: E402

    STUDY_ROOT = REPO_ROOT / "studies" / "psoriasis_relapse"
    ROUND_DIR = STUDY_ROOT / "artifacts" / "round_2"
    DATA_DIR = STUDY_ROOT / "data" / "test_1" / "round_2"
    CACHE_DIR = DATA_DIR / "cache"
    LOCK_PATH = ROUND_DIR / "test1_protocol.lock.json"
    META_PATH = DATA_DIR / "metadata" / "all_geo_soft_metadata.json"
    OUT_JSON = ROUND_DIR / "grade_test1_results.json"


# =============================================================================
# 1. Low-RAM HTTPS Streaming 10x Triplet Reader & Compact Cache
# =============================================================================
def fetch_bytes(url: str, retries: int = 4) -> bytes:
    url_https = url.replace("ftp://", "https://")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url_https, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=240) as resp:
                return resp.read()
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    return b""


def parse_features_bytes(gz_bytes: bytes) -> tuple[list[str], list[str]]:
    ens_ids: list[str] = []
    symbols: list[str] = []
    with gzip.GzipFile(fileobj=io.BytesIO(gz_bytes), mode="rb") as gf:
        for raw_line in gf:
            parts = raw_line.decode("utf-8", errors="replace").rstrip("\r\n").split("\t")
            if not parts:
                continue
            eid = parts[0].strip().split(".")[0]
            sym = parts[1].strip() if len(parts) > 1 else eid
            ens_ids.append(eid)
            symbols.append(sym)
    return ens_ids, symbols


def parse_mtx_bytes_lowram(
    mtx_gz_bytes: bytes,
    n_genes_feat: int,
    min_umis_prefilter: int = 500,
) -> tuple[sparse.csc_matrix, int]:
    """
    Parse gzipped 10x MatrixMarket bytes with minimal RAM (<200 MB even for 6.8M-barcode unfiltered
    GSE228421 matrices) by streaming chunks and retaining only barcodes with total UMI >= min_umis_prefilter.
    """
    skip_lines = 0
    n_rows = n_cols = nnz = 0
    with gzip.GzipFile(fileobj=io.BytesIO(mtx_gz_bytes), mode="rb") as gf:
        for raw_line in gf:
            line = raw_line.decode("utf-8", errors="replace")
            skip_lines += 1
            if line.startswith("%") or not line.strip():
                continue
            parts = line.strip().split()
            n_rows, n_cols, nnz = int(parts[0]), int(parts[1]), int(parts[2])
            break

    assert n_rows == n_genes_feat, f"Feature count mismatch: mtx={n_rows} vs features={n_genes_feat}"

    # Small/filtered matrices (<= 150,000 barcodes)
    if n_cols <= 150_000:
        with gzip.GzipFile(fileobj=io.BytesIO(mtx_gz_bytes), mode="rb") as gf:
            df = pd.read_csv(
                gf,
                sep=r"\s+",
                skiprows=skip_lines,
                header=None,
                names=["r", "c", "v"],
                dtype={"r": np.int32, "c": np.int32, "v": np.float64},
                engine="c",
            )
        rows = df["r"].to_numpy(dtype=np.int32) - 1
        cols = df["c"].to_numpy(dtype=np.int32) - 1
        vals = df["v"].to_numpy(dtype=np.int32)
        del df
        mat = sparse.csc_matrix((vals, (rows, cols)), shape=(n_rows, n_cols), dtype=np.int32)
        return mat, n_cols

    # Large raw unfiltered matrices (e.g., GSE228421 ~6.8M barcodes): 2-pass streaming over BytesIO
    col_umis = np.zeros(n_cols, dtype=np.int32)
    with gzip.GzipFile(fileobj=io.BytesIO(mtx_gz_bytes), mode="rb") as gf:
        for chunk in pd.read_csv(
            gf,
            sep=r"\s+",
            skiprows=skip_lines,
            header=None,
            names=["r", "c", "v"],
            dtype={"r": np.int32, "c": np.int32, "v": np.int32},
            chunksize=1_500_000,
            engine="c",
        ):
            c_arr = chunk["c"].to_numpy(dtype=np.int32) - 1
            v_arr = chunk["v"].to_numpy(dtype=np.int32)
            np.add.at(col_umis, c_arr, v_arr)

    keep_cols = np.where(col_umis >= min_umis_prefilter)[0]
    del col_umis
    col_map = np.full(n_cols, -1, dtype=np.int32)
    col_map[keep_cols] = np.arange(len(keep_cols), dtype=np.int32)

    r_list: list[np.ndarray] = []
    c_list: list[np.ndarray] = []
    v_list: list[np.ndarray] = []
    with gzip.GzipFile(fileobj=io.BytesIO(mtx_gz_bytes), mode="rb") as gf:
        for chunk in pd.read_csv(
            gf,
            sep=r"\s+",
            skiprows=skip_lines,
            header=None,
            names=["r", "c", "v"],
            dtype={"r": np.int32, "c": np.int32, "v": np.int32},
            chunksize=1_500_000,
            engine="c",
        ):
            c_orig = chunk["c"].to_numpy(dtype=np.int32) - 1
            c_new = col_map[c_orig]
            mask = c_new >= 0
            if np.any(mask):
                r_list.append(chunk["r"].to_numpy(dtype=np.int32)[mask] - 1)
                c_list.append(c_new[mask])
                v_list.append(chunk["v"].to_numpy(dtype=np.int32)[mask])

    del col_map
    if r_list:
        rows = np.concatenate(r_list)
        cols = np.concatenate(c_list)
        vals = np.concatenate(v_list)
    else:
        rows = np.zeros(0, dtype=np.int32)
        cols = np.zeros(0, dtype=np.int32)
        vals = np.zeros(0, dtype=np.int32)

    mat = sparse.csc_matrix((vals, (rows, cols)), shape=(n_rows, len(keep_cols)), dtype=np.int32)
    return mat, n_cols


def build_gene_resolver(
    ens_ids: list[str],
    symbols: list[str],
    canonical_map: dict[str, str],
) -> tuple[dict[str, int], dict[str, Any]]:
    ens_to_idx: dict[str, list[int]] = {}
    sym_to_idx: dict[str, list[int]] = {}
    for i, (e, s) in enumerate(zip(ens_ids, symbols)):
        ens_to_idx.setdefault(e.upper(), []).append(i)
        sym_to_idx.setdefault(s.upper(), []).append(i)

    resolved: dict[str, int] = {}
    audit: dict[str, Any] = {}
    for gene, target_ens in canonical_map.items():
        e_hits = ens_to_idx.get(target_ens.upper(), [])
        s_hits = sym_to_idx.get(gene.upper(), [])
        if e_hits:
            idx = e_hits[0]
            method = "canonical_ensembl_id"
        elif s_hits:
            idx = s_hits[0]
            method = "hgnc_symbol_fallback"
        else:
            idx = -1
            method = "MISSING"
        if idx >= 0:
            resolved[gene] = idx
        audit[gene] = {
            "target_ensembl": target_ens,
            "resolved_idx": idx,
            "resolved_ensembl": ens_ids[idx] if idx >= 0 else None,
            "resolved_symbol": symbols[idx] if idx >= 0 else None,
            "method": method,
            "n_ensembl_hits": len(e_hits),
            "n_symbol_hits": len(s_hits),
        }
    return resolved, audit


def get_gene_vec(mat: sparse.csc_matrix, idx: int) -> np.ndarray:
    if idx < 0:
        return np.zeros(mat.shape[1], dtype=np.int32)
    return np.asarray(mat[idx, :].todense()).ravel().astype(np.int32)


def process_or_load_gsm(
    gse: str,
    sample_meta: dict[str, Any],
    canonical_map: dict[str, str],
    compute_ec: bool = False,
) -> dict[str, Any]:
    """Stream GSM from NCBI GEO HTTPS (if not cached), run exact locked QC & gating, and cache compactly."""
    gsm = sample_meta["gsm"]
    cdir = CACHE_DIR / gse
    cdir.mkdir(parents=True, exist_ok=True)
    meta_json = cdir / f"{gsm}.json"
    arr_npz = cdir / f"{gsm}.npz"
    feat_json = cdir / "features_ref.json"

    if meta_json.exists() and arr_npz.exists() and feat_json.exists():
        info = json.loads(meta_json.read_text(encoding="utf-8"))
        feat = json.loads(feat_json.read_text(encoding="utf-8"))
        z = np.load(arr_npz)
        comps = {}
        for ck in ("all_qc", "t_cell", "myeloid", "ec"):
            if f"{ck}_counts" in z:
                comps[ck] = {
                    "n_cells": int(info["n_cells_by_comp"][ck]),
                    "counts": z[f"{ck}_counts"].astype(np.int64),
                    "n_pos_per_gene": z[f"{ck}_npos"].astype(np.int64),
                    "total_umis": int(z[f"{ck}_counts"].sum()),
                }
            else:
                comps[ck] = None
        info["compartments"] = comps
        info["ens_ids"] = feat["ens_ids"]
        info["symbols"] = feat["symbols"]
        info["resolved"] = feat["resolved"]
        info["gene_audit"] = feat["gene_audit"]
        return info

    suppls = sample_meta["supplementary_files"]
    feat_url = next(u for u in suppls if "features.tsv.gz" in u)
    mtx_url = next(u for u in suppls if "matrix.mtx.gz" in u)
    bc_url = next((u for u in suppls if "barcodes.tsv.gz" in u), "")

    # Fetch features (reuse cohort features_ref.json if already cached, else download)
    if feat_json.exists():
        feat = json.loads(feat_json.read_text(encoding="utf-8"))
        ens_ids, symbols = feat["ens_ids"], feat["symbols"]
        resolved, gene_audit = feat["resolved"], feat["gene_audit"]
    else:
        feat_bytes = fetch_bytes(feat_url)
        ens_ids, symbols = parse_features_bytes(feat_bytes)
        resolved, gene_audit = build_gene_resolver(ens_ids, symbols, canonical_map)
        feat_json.write_text(
            json.dumps({"ens_ids": ens_ids, "symbols": symbols, "resolved": resolved, "gene_audit": gene_audit}),
            encoding="utf-8",
        )
        del feat_bytes

    mtx_bytes = fetch_bytes(mtx_url)
    mat, raw_n_barcodes = parse_mtx_bytes_lowram(mtx_bytes, len(ens_ids), min_umis_prefilter=500)
    del mtx_bytes
    gc.collect()

    n_loaded = mat.shape[1]
    n_genes = np.diff(mat.indptr)
    n_umis = np.asarray(mat.sum(axis=0)).ravel().astype(float)

    mito_rows = [i for i, s in enumerate(symbols) if s.upper().startswith("MT-")]
    if mito_rows:
        mito_umis = np.asarray(mat[mito_rows, :].sum(axis=0)).ravel().astype(float)
        pct_mt = np.where(n_umis > 0, 100.0 * mito_umis / n_umis, 100.0)
    else:
        pct_mt = np.zeros(n_loaded, dtype=float)

    # Exact locked cell QC: 200 <= n_genes <= 6000; n_UMIs >= 500; pct_MT < 20%
    qc_mask = (n_genes >= 200) & (n_genes <= 6000) & (n_umis >= 500) & (pct_mt < 20.0)
    n_qc = int(qc_mask.sum())

    # Shared bio_stats QC diagnostics (MAD doublets + cross-lineage ambient soup)
    bs_qc = bio_stats.score_filtered_10x_qc(
        mat,
        symbols,
        min_genes=200,
        min_umis=500,
        max_pct_mito=20.0,
        mad_threshold=4.0,
        tissue_profile="skin_default",
    )

    mat_qc = mat[:, qc_mask]
    del mat
    gc.collect()

    # Exact locked lineage gates
    ptprc = get_gene_vec(mat_qc, resolved.get("PTPRC", -1))
    cd3d = get_gene_vec(mat_qc, resolved.get("CD3D", -1))
    cd3e = get_gene_vec(mat_qc, resolved.get("CD3E", -1))
    lyz = get_gene_vec(mat_qc, resolved.get("LYZ", -1))
    aif1 = get_gene_vec(mat_qc, resolved.get("AIF1", -1))
    hladra = get_gene_vec(mat_qc, resolved.get("HLA-DRA", -1))

    t_mask = (ptprc > 0) & ((cd3d + cd3e) > 0) & ((lyz + aif1) == 0)
    m_mask = (ptprc > 0) & ((lyz + aif1 + hladra) >= 2) & ((cd3d + cd3e) == 0)
    if compute_ec:
        pecam1 = get_gene_vec(mat_qc, resolved.get("PECAM1", -1))
        cdh5 = get_gene_vec(mat_qc, resolved.get("CDH5", -1))
        vwf = get_gene_vec(mat_qc, resolved.get("VWF", -1))
        ec_mask = ((pecam1 + cdh5 + vwf) >= 2) & (ptprc == 0)
    else:
        ec_mask = np.zeros(n_qc, dtype=bool)

    def summarize_comp(sub_mat: sparse.csc_matrix) -> dict[str, Any]:
        nc = int(sub_mat.shape[1])
        if nc == 0:
            z0 = np.zeros(len(ens_ids), dtype=np.int64)
            return {"n_cells": 0, "counts": z0, "n_pos_per_gene": z0.copy(), "total_umis": 0}
        counts = np.asarray(sub_mat.sum(axis=1)).ravel().astype(np.int64)
        csr = sub_mat.tocsr()
        n_pos = np.diff(csr.indptr).astype(np.int64)
        return {"n_cells": nc, "counts": counts, "n_pos_per_gene": n_pos, "total_umis": int(counts.sum())}

    comp_all = summarize_comp(mat_qc)
    comp_t = summarize_comp(mat_qc[:, t_mask])
    comp_m = summarize_comp(mat_qc[:, m_mask])
    comp_ec = summarize_comp(mat_qc[:, ec_mask]) if compute_ec else None

    # Secondary single-cell co-expression fractions (Delta_frac)
    cell_fracs: dict[str, int] = {}
    if comp_m["n_cells"] > 0:
        mat_m = mat_qc[:, m_mask]
        folr2_m = get_gene_vec(mat_m, resolved.get("FOLR2", -1))
        cd68_m = get_gene_vec(mat_m, resolved.get("CD68", -1))
        mrc1_m = get_gene_vec(mat_m, resolved.get("MRC1", -1))
        cd163_m = get_gene_vec(mat_m, resolved.get("CD163", -1))
        c1qa_m = get_gene_vec(mat_m, resolved.get("C1QA", -1))
        mac_sub = (cd68_m > 0) | (mrc1_m > 0) | (cd163_m > 0) | (c1qa_m > 0)
        cell_fracs["myeloid_n"] = int(comp_m["n_cells"])
        cell_fracs["myeloid_folr2_pos"] = int((folr2_m > 0).sum())
        cell_fracs["myeloid_mac_sub_pos"] = int(mac_sub.sum())
    else:
        cell_fracs["myeloid_n"] = 0
        cell_fracs["myeloid_folr2_pos"] = 0
        cell_fracs["myeloid_mac_sub_pos"] = 0

    if comp_t["n_cells"] > 0:
        mat_t = mat_qc[:, t_mask]
        klrb1_t = get_gene_vec(mat_t, resolved.get("KLRB1", -1))
        il23r_t = get_gene_vec(mat_t, resolved.get("IL23R", -1))
        cxcr6_t = get_gene_vec(mat_t, resolved.get("CXCR6", -1))
        itga1_t = get_gene_vec(mat_t, resolved.get("ITGA1", -1))
        ifng_t = get_gene_vec(mat_t, resolved.get("IFNG", -1))
        cell_fracs["t_n"] = int(comp_t["n_cells"])
        cell_fracs["t_klrb1_pos"] = int((klrb1_t > 0).sum())
        cell_fracs["t_il23r_pos"] = int((il23r_t > 0).sum())
        cell_fracs["t_klrb1_il23r_pos"] = int(((klrb1_t > 0) & (il23r_t > 0)).sum())
        cell_fracs["t_klrb1_cxcr6_pos"] = int(((klrb1_t > 0) & (cxcr6_t > 0)).sum())
        cell_fracs["t_itga1_pos"] = int((itga1_t > 0).sum())
        cell_fracs["t_itga1_ifng_pos"] = int(((itga1_t > 0) & (ifng_t > 0)).sum())
    else:
        for k in ("t_n", "t_klrb1_pos", "t_il23r_pos", "t_klrb1_il23r_pos", "t_klrb1_cxcr6_pos", "t_itga1_pos", "t_itga1_ifng_pos"):
            cell_fracs[k] = 0

    del mat_qc
    gc.collect()

    # Persist compact cache
    npz_payload: dict[str, np.ndarray] = {
        "all_qc_counts": comp_all["counts"].astype(np.int32),
        "all_qc_npos": comp_all["n_pos_per_gene"].astype(np.int32),
        "t_cell_counts": comp_t["counts"].astype(np.int32),
        "t_cell_npos": comp_t["n_pos_per_gene"].astype(np.int32),
        "myeloid_counts": comp_m["counts"].astype(np.int32),
        "myeloid_npos": comp_m["n_pos_per_gene"].astype(np.int32),
    }
    if comp_ec is not None:
        npz_payload["ec_counts"] = comp_ec["counts"].astype(np.int32)
        npz_payload["ec_npos"] = comp_ec["n_pos_per_gene"].astype(np.int32)
    np.savez_compressed(arr_npz, **npz_payload)

    info = {
        "gsm": gsm,
        "title": sample_meta["title"],
        "source_urls": [mtx_url.replace("ftp://", "https://"), feat_url.replace("ftp://", "https://")],
        "raw_barcodes": int(raw_n_barcodes),
        "n_loaded_ge500umi": int(n_loaded),
        "n_qc_cells": n_qc,
        "n_t_cells": int(comp_t["n_cells"]),
        "n_myeloid_cells": int(comp_m["n_cells"]),
        "n_ec_cells": int(comp_ec["n_cells"]) if comp_ec is not None else 0,
        "n_cells_by_comp": {
            "all_qc": int(comp_all["n_cells"]),
            "t_cell": int(comp_t["n_cells"]),
            "myeloid": int(comp_m["n_cells"]),
            "ec": int(comp_ec["n_cells"]) if comp_ec is not None else 0,
        },
        "biostats_qc_metrics": bs_qc["metrics"],
        "cell_fracs": cell_fracs,
    }
    meta_json.write_text(json.dumps(info, indent=2), encoding="utf-8")

    info["compartments"] = {"all_qc": comp_all, "t_cell": comp_t, "myeloid": comp_m, "ec": comp_ec}
    info["ens_ids"] = ens_ids
    info["symbols"] = symbols
    info["resolved"] = resolved
    info["gene_audit"] = gene_audit
    return info


def pool_replicates(samples: list[dict[str, Any]], comp_key: str) -> dict[str, Any]:
    """Pool technical replicates by summing raw counts & cell counts BEFORE CPM normalization."""
    n_cells = sum(s["compartments"][comp_key]["n_cells"] for s in samples)
    counts = np.sum([s["compartments"][comp_key]["counts"] for s in samples], axis=0).astype(np.int64)
    n_pos = np.sum([s["compartments"][comp_key]["n_pos_per_gene"] for s in samples], axis=0).astype(np.int64)
    total_umis = int(counts.sum())
    cpm = (counts.astype(np.float64) / max(total_umis, 1)) * 1e6
    log2cpm = np.log2(cpm + 1.0)
    fracs = {k: sum(s["cell_fracs"][k] for s in samples) for k in samples[0]["cell_fracs"]}
    return {
        "gsms": [s["gsm"] for s in samples],
        "n_cells": int(n_cells),
        "total_umis": total_umis,
        "counts": counts,
        "n_pos_per_gene": n_pos,
        "cpm": cpm,
        "log2cpm": log2cpm,
        "cell_fracs": fracs,
    }


# =============================================================================
# 2. Statistical Helpers (Paired Tests, Permutation Calibration, NB-GLM)
# =============================================================================
def paired_gene_stats(
    num_vecs: np.ndarray,
    den_vecs: np.ndarray,
    gene_idx: int,
    direction: str = "up",
) -> dict[str, Any]:
    diffs = num_vecs[:, gene_idx] - den_vecs[:, gene_idx]
    n = len(diffs)
    mean_d = float(np.mean(diffs))
    sd_d = float(np.std(diffs, ddof=1)) if n > 1 else float("nan")
    med_d = float(np.median(diffs))
    if n > 1 and sd_d > 1e-12:
        t_stat = float(mean_d / (sd_d / math.sqrt(n)))
        p_two = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))
        if direction == "up":
            p_one = float(stats.t.sf(t_stat, df=n - 1))
        elif direction == "down":
            p_one = float(stats.t.cdf(t_stat, df=n - 1))
        else:
            p_one = p_two
    else:
        t_stat, p_two, p_one = 0.0, 1.0, 1.0

    nz = diffs[np.abs(diffs) > 1e-12]
    if len(nz) >= 1:
        alt = "greater" if direction == "up" else ("less" if direction == "down" else "two-sided")
        try:
            p_wilcox_one = float(stats.wilcoxon(nz, alternative=alt).pvalue)
        except Exception:
            p_wilcox_one = float("nan")
        try:
            p_wilcox_two = float(stats.wilcoxon(nz, alternative="two-sided").pvalue)
        except Exception:
            p_wilcox_two = float("nan")
    else:
        p_wilcox_one = 1.0
        p_wilcox_two = 1.0

    return {
        "n_donors": int(n),
        "mean_log2FC": round(mean_d, 6),
        "median_log2FC": round(med_d, 6),
        "sd_log2FC": round(sd_d, 6) if math.isfinite(sd_d) else None,
        "mean_num_log2CPM": round(float(np.mean(num_vecs[:, gene_idx])), 6),
        "mean_den_log2CPM": round(float(np.mean(den_vecs[:, gene_idx])), 6),
        "n_pos_donors": int(np.sum(diffs > 0)),
        "n_neg_donors": int(np.sum(diffs < 0)),
        "n_zero_donors": int(np.sum(np.abs(diffs) <= 1e-12)),
        "t_stat": round(t_stat, 6),
        "p_ttest_one_sided": p_one,
        "p_ttest_two_sided": p_two,
        "p_wilcox_one_sided": p_wilcox_one,
        "p_wilcox_two_sided": p_wilcox_two,
        "per_donor_log2FC": [round(float(x), 6) for x in diffs],
    }


def paired_panel_stats(
    num_vecs: np.ndarray,
    den_vecs: np.ndarray,
    gene_indices: list[int],
    direction: str = "up",
) -> dict[str, Any]:
    sub_diffs = num_vecs[:, gene_indices] - den_vecs[:, gene_indices]
    donor_panel_scores = np.mean(sub_diffs, axis=1)
    n = len(donor_panel_scores)
    mean_p = float(np.mean(donor_panel_scores))
    sd_p = float(np.std(donor_panel_scores, ddof=1)) if n > 1 else float("nan")
    med_p = float(np.median(donor_panel_scores))
    if n > 1 and sd_p > 1e-12:
        t_stat = float(mean_p / (sd_p / math.sqrt(n)))
        p_two = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))
        p_one = float(stats.t.sf(t_stat, df=n - 1)) if direction == "up" else (
            float(stats.t.cdf(t_stat, df=n - 1)) if direction == "down" else p_two
        )
    else:
        t_stat, p_two, p_one = 0.0, 1.0, 1.0

    nz = donor_panel_scores[np.abs(donor_panel_scores) > 1e-12]
    alt = "greater" if direction == "up" else ("less" if direction == "down" else "two-sided")
    try:
        p_wilcox_one = float(stats.wilcoxon(nz, alternative=alt).pvalue) if len(nz) >= 1 else 1.0
    except Exception:
        p_wilcox_one = float("nan")

    return {
        "k_genes": len(gene_indices),
        "n_donors": int(n),
        "mean_log2FC": round(mean_p, 6),
        "median_log2FC": round(med_p, 6),
        "sd_log2FC": round(sd_p, 6) if math.isfinite(sd_p) else None,
        "n_donors_pos": int(np.sum(donor_panel_scores > 0)),
        "n_donors_neg": int(np.sum(donor_panel_scores < 0)),
        "n_donors_le_neg1": int(np.sum(donor_panel_scores <= -1.0)),
        "t_stat": round(t_stat, 6),
        "p_ttest_one_sided": p_one,
        "p_ttest_two_sided": p_two,
        "p_wilcox_one_sided": p_wilcox_one,
        "per_donor_panel_log2FC": [round(float(x), 6) for x in donor_panel_scores],
    }


def matched_background_permutation_signed(
    gene_mean_lfc: np.ndarray,
    baseline_mean_expr: np.ndarray,
    cell_detect_frac: np.ndarray,
    target_indices: list[int],
    direction: str,
    n_perm: int = 1000,
    seed: int = 42,
    min_cell_frac: float = 0.05,
    n_deciles: int = 10,
) -> dict[str, Any]:
    """
    Exact locked Negative-Control Calibration (Lipsitch Standard):
      - Background universe: genes detected in >= 5% of compartment cells
      - Partition background into 10 deciles by mean PreTx_NL log2(CPM+1)
      - Draw n_perm=1000 random panels (seed=42) matching size k and exact decile assignments
      - Empirical one-sided p_perm = (1 + count(perm meets/exceeds obs)) / (n_perm + 1)
    """
    rng = np.random.default_rng(seed)
    bg_mask = cell_detect_frac >= min_cell_frac
    bg_indices = np.where(bg_mask)[0]
    bg_expr = baseline_mean_expr[bg_indices]
    bg_lfc = gene_mean_lfc[bg_indices]

    quantiles = np.linspace(0.0, 1.0, n_deciles + 1)
    edges = np.unique(np.quantile(bg_expr, quantiles))
    n_bins = max(1, len(edges) - 1)
    if n_bins == 1:
        bg_bins = np.zeros(len(bg_indices), dtype=int)
    else:
        bg_bins = np.clip(np.digitize(bg_expr, edges[1:-1], right=True), 0, n_bins - 1)

    bin_pools = [bg_lfc[bg_bins == b] if np.any(bg_bins == b) else bg_lfc for b in range(n_bins)]

    t_idx = np.asarray(target_indices, dtype=int)
    obs_lfc = float(np.mean(gene_mean_lfc[t_idx]))
    t_expr = baseline_mean_expr[t_idx]
    t_bins = np.zeros(len(t_idx), dtype=int) if n_bins == 1 else np.clip(np.digitize(t_expr, edges[1:-1], right=True), 0, n_bins - 1)

    perm_means = np.empty(n_perm, dtype=np.float64)
    for i in range(n_perm):
        draws = [float(rng.choice(bin_pools[b])) for b in t_bins]
        perm_means[i] = float(np.mean(draws))

    if direction == "up":
        n_extreme = int(np.sum(perm_means >= obs_lfc))
    elif direction == "down":
        n_extreme = int(np.sum(perm_means <= obs_lfc))
    else:
        n_extreme = int(np.sum(np.abs(perm_means) >= abs(obs_lfc)))

    p_perm = float((1 + n_extreme) / (n_perm + 1))
    return {
        "obs_mean_log2FC": round(obs_lfc, 6),
        "perm_null_mean": round(float(np.mean(perm_means)), 6),
        "perm_null_sd": round(float(np.std(perm_means, ddof=1)), 6),
        "perm_q05": round(float(np.quantile(perm_means, 0.05)), 6),
        "perm_q95": round(float(np.quantile(perm_means, 0.95)), 6),
        "n_extreme": n_extreme,
        "n_perm": int(n_perm),
        "p_perm": round(p_perm, 6),
        "bg_universe_n_genes": int(len(bg_indices)),
        "target_in_bg_5pct": [bool(bg_mask[j]) for j in t_idx],
        "target_deciles": [int(b) for b in t_bins],
        "direction": direction,
        "seed": int(seed),
    }


def stress_adjusted_intercept(panel_diffs: list[float], stress_diffs: list[float]) -> dict[str, Any]:
    y = np.asarray(panel_diffs, dtype=float)
    x = np.asarray(stress_diffs, dtype=float)
    n = len(y)
    if n < 3 or np.std(x) < 1e-12:
        return {"intercept_at_zero_stress": round(float(np.mean(y)), 6), "slope_on_stress": 0.0, "p_intercept_two_sided": float("nan"), "pearson_r_with_stress": 0.0}
    X = np.column_stack([np.ones(n), x])
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    df = n - 2
    s2 = float(np.sum(resid ** 2) / df)
    cov = s2 * np.linalg.pinv(X.T @ X)
    se0 = math.sqrt(max(cov[0, 0], 1e-18))
    t0 = float(beta[0] / se0)
    p0 = float(2.0 * stats.t.sf(abs(t0), df=df))
    r_val, p_r = stats.pearsonr(x, y)
    return {
        "intercept_at_zero_stress": round(float(beta[0]), 6),
        "slope_on_stress": round(float(beta[1]), 6),
        "t_intercept": round(t0, 6),
        "p_intercept_two_sided": p0,
        "pearson_r_with_stress": round(float(r_val), 6),
        "p_pearson_stress": float(p_r),
    }


def unpaired_gene_stats(case_vecs: np.ndarray, ctrl_vecs: np.ndarray, gene_idx: int) -> dict[str, Any]:
    c1 = case_vecs[:, gene_idx]
    c0 = ctrl_vecs[:, gene_idx]
    diff = float(np.mean(c1) - np.mean(c0))
    if len(c1) >= 2 and len(c0) >= 2 and (np.std(c1) > 1e-12 or np.std(c0) > 1e-12):
        t_res = stats.ttest_ind(c1, c0, equal_var=False)
        p_welch = float(t_res.pvalue)
        t_stat = float(t_res.statistic)
    else:
        p_welch, t_stat = 1.0, 0.0
    try:
        p_mwu = float(stats.mannwhitneyu(c1, c0, alternative="two-sided").pvalue)
    except Exception:
        p_mwu = float("nan")
    return {
        "mean_log2FC": round(diff, 6),
        "mean_case_log2CPM": round(float(np.mean(c1)), 6),
        "mean_ctrl_log2CPM": round(float(np.mean(c0)), 6),
        "t_welch": round(t_stat, 6),
        "p_welch_two_sided": p_welch,
        "p_mwu_two_sided": p_mwu,
    }


# =============================================================================
# 3. Main Execution
# =============================================================================
def main():
    t_start = time.time()
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    canonical_map: dict[str, str] = lock["locked_panels"]["canonical_ensembl_ids"]

    panels = {
        "validity_tcell": ["IL17A", "IL17F", "IL22", "IL26"],
        "validity_full_228421": ["IL17A", "IL17F", "IL23A", "S100A7", "DEFB4A", "KRT16"],
        "arm_1a_brake": lock["locked_panels"]["model_1_arm_1a_myeloid_brake_suppressed"],
        "arm_1a_reciprocal": lock["locked_panels"]["model_1_arm_1a_reciprocal_elevated"],
        "arm_1b_t17": lock["locked_panels"]["model_1_arm_1b_t17_poise_elevated"],
        "model_2_trm": lock["locked_panels"]["model_2_null"],
        "model_2_treg": ["FOXP3", "IL2RA", "CTLA4"],
        "model_3_ec": ["IGFBP7", "ICAM1", "PRCP", "LGALS1", "HLA-DQA2", "SDC1", "HPSE"],
        "model_3_ec_core5": ["IGFBP7", "ICAM1", "PRCP", "LGALS1", "HLA-DQA2"],
        "housekeeping": lock["negative_control_calibration"]["markers_or_n_perm"]["null_housekeeping_panel"],
        "stress": lock["negative_control_calibration"]["markers_or_n_perm"]["crawlout_stress_covariate_panel"],
    }

    results: dict[str, Any] = {
        "protocol_lock_file": str(LOCK_PATH.relative_to(REPO_ROOT)),
        "script": str(Path(__file__).relative_to(REPO_ROOT)),
        "cohorts": {},
    }

    # =========================================================================
    # COHORT 1: GSE278330 (Test #1A — Primary Risankizumab W28 Cohort)
    # =========================================================================
    print("=== Grading Test #1A: GSE278330 (63 GSMs) ===", flush=True)
    g278_samples_meta = meta["GSE278330"]["samples"]
    g278_map: dict[str, tuple[str, str]] = {}
    for s in g278_samples_meta:
        gsm, title = s["gsm"], s["title"]
        m_d = re.match(r"^(Psoriasis\d+)_(preTx|postTx)_", title)
        if not m_d:
            raise ValueError(f"Unexpected GSE278330 title: {title}")
        donor = m_d.group(1)
        cond = "PostTx_W28_LS" if "postTx" in title else ("PreTx_LS" if "_LS_" in title else "PreTx_NL")
        g278_map[gsm] = (donor, cond)

    g278_proc: dict[str, dict[str, Any]] = {}
    g278_qc_rows: list[dict[str, Any]] = []
    for idx_s, s in enumerate(g278_samples_meta, 1):
        gsm = s["gsm"]
        donor, cond = g278_map[gsm]
        p = process_or_load_gsm("GSE278330", s, canonical_map, compute_ec=False)
        g278_proc[gsm] = p
        g278_qc_rows.append({
            "gsm": gsm,
            "title": s["title"],
            "donor": donor,
            "condition": cond,
            "raw_barcodes": p["raw_barcodes"],
            "n_qc_cells": p["n_qc_cells"],
            "n_t_cells": p["n_t_cells"],
            "n_myeloid_cells": p["n_myeloid_cells"],
            "biostats_clean_singlets": p["biostats_qc_metrics"]["clean_singlets"],
            "biostats_doublet_mad": p["biostats_qc_metrics"]["doublet_mad_flagged"],
            "biostats_cross_lineage_rate": p["biostats_qc_metrics"]["cross_lineage_rate_among_basic_qc"],
        })
        if idx_s % 15 == 0 or idx_s == len(g278_samples_meta):
            print(f"  [GSE278330] {idx_s}/{len(g278_samples_meta)} GSMs loaded (elapsed {time.time()-t_start:.1f}s)", flush=True)

    ref_sample = next(iter(g278_proc.values()))
    g278_resolved = ref_sample["resolved"]
    g278_gene_audit = ref_sample["gene_audit"]

    by_dc: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for gsm, p in g278_proc.items():
        by_dc.setdefault(g278_map[gsm], []).append(p)

    trios_n8 = ["Psoriasis07", "Psoriasis10", "Psoriasis13", "Psoriasis21", "Psoriasis22", "Psoriasis23", "Psoriasis27", "Psoriasis28"]
    pd_n9 = trios_n8 + ["Psoriasis26"]
    bl_n18 = sorted({d for (d, c) in by_dc if (d, "PreTx_LS") in by_dc and (d, "PreTx_NL") in by_dc})
    assert len(bl_n18) == 18, f"Expected 18 baseline pairs, got {len(bl_n18)}"

    def build_pooled(donors, conds, comp):
        return {(d, c): pool_replicates(by_dc[(d, c)], comp) for d in donors for c in conds}

    pb_t_n8 = build_pooled(trios_n8, ["PreTx_LS", "PreTx_NL", "PostTx_W28_LS"], "t_cell")
    pb_m_n8 = build_pooled(trios_n8, ["PreTx_LS", "PreTx_NL", "PostTx_W28_LS"], "myeloid")
    pb_t_n9 = build_pooled(pd_n9, ["PreTx_LS", "PostTx_W28_LS"], "t_cell")
    pb_t_bl18 = build_pooled(bl_n18, ["PreTx_LS", "PreTx_NL"], "t_cell")
    pb_m_bl18 = build_pooled(bl_n18, ["PreTx_LS", "PreTx_NL"], "myeloid")

    # Capture Floor QC
    t_trios_ge100 = 0
    m_trios_ge50 = 0
    folr2_nl_pos_donors = 0
    per_trio_counts = {}
    folr2_idx = g278_resolved["FOLR2"]
    for d in trios_n8:
        tc = {c: pb_t_n8[(d, c)]["n_cells"] for c in ("PreTx_LS", "PreTx_NL", "PostTx_W28_LS")}
        mc = {c: pb_m_n8[(d, c)]["n_cells"] for c in ("PreTx_LS", "PreTx_NL", "PostTx_W28_LS")}
        folr2_cpm_nl = float(pb_m_n8[(d, "PreTx_NL")]["cpm"][folr2_idx])
        folr2_cpm_post = float(pb_m_n8[(d, "PostTx_W28_LS")]["cpm"][folr2_idx])
        folr2_cpm_ls = float(pb_m_n8[(d, "PreTx_LS")]["cpm"][folr2_idx])
        if all(v >= 100 for v in tc.values()):
            t_trios_ge100 += 1
        if all(v >= 50 for v in mc.values()):
            m_trios_ge50 += 1
        if folr2_cpm_nl > 0:
            folr2_nl_pos_donors += 1
        per_trio_counts[d] = {
            "t_cells": tc,
            "myeloid_cells": mc,
            "folr2_myeloid_cpm": {"PreTx_LS": round(folr2_cpm_ls, 4), "PreTx_NL": round(folr2_cpm_nl, 4), "PostTx_W28_LS": round(folr2_cpm_post, 4)},
            "folr2_myeloid_raw_counts": {
                "PreTx_LS": int(pb_m_n8[(d, "PreTx_LS")]["counts"][folr2_idx]),
                "PreTx_NL": int(pb_m_n8[(d, "PreTx_NL")]["counts"][folr2_idx]),
                "PostTx_W28_LS": int(pb_m_n8[(d, "PostTx_W28_LS")]["counts"][folr2_idx]),
            },
        }

    t_floor_pass = t_trios_ge100 >= 7
    m_cell_floor_pass = m_trios_ge50 >= 6
    folr2_floor_pass = folr2_nl_pos_donors >= 4
    myeloid_floor_pass = m_cell_floor_pass and folr2_floor_pass
    print(f"  Capture Floors: T>=100 {t_trios_ge100}/8 ({'PASS' if t_floor_pass else 'FAIL'}); "
          f"M>=50 {m_trios_ge50}/8 ({'PASS' if m_cell_floor_pass else 'FAIL'}); "
          f"FOLR2 PreTx_NL>0 {folr2_nl_pos_donors}/8 ({'PASS' if folr2_floor_pass else 'FAIL'})", flush=True)

    # Validity Gate (n=9 PostTx_W28_LS / PreTx_LS, T cells)
    t_n9_post = np.vstack([pb_t_n9[(d, "PostTx_W28_LS")]["log2cpm"] for d in pd_n9])
    t_n9_pre = np.vstack([pb_t_n9[(d, "PreTx_LS")]["log2cpm"] for d in pd_n9])
    vg_t_idx = [g278_resolved[g] for g in panels["validity_tcell"]]
    vg_278_panel = paired_panel_stats(t_n9_post, t_n9_pre, vg_t_idx, direction="down")
    vg_278_genes = {g: paired_gene_stats(t_n9_post, t_n9_pre, g278_resolved[g], direction="down") for g in panels["validity_tcell"]}
    vg_278_pass = (
        vg_278_panel["mean_log2FC"] <= -1.0
        and vg_278_panel["p_ttest_one_sided"] < 0.05
        and vg_278_panel["n_donors_neg"] >= 7
    )
    vg_per_donor_n9 = {pd_n9[i]: round(float(np.mean(t_n9_post[i, vg_t_idx] - t_n9_pre[i, vg_t_idx])), 6) for i in range(len(pd_n9))}
    print(f"  GSE278330 Validity Gate (n=9): mean={vg_278_panel['mean_log2FC']:.4f}, p_one={vg_278_panel['p_ttest_one_sided']:.4g}, neg={vg_278_panel['n_donors_neg']}/9 -> {'PASS' if vg_278_pass else 'FAIL'}", flush=True)

    # Baseline Anti-Sign-Flip (n=18 PreTx_LS / PreTx_NL)
    t_bl18_ls = np.vstack([pb_t_bl18[(d, "PreTx_LS")]["log2cpm"] for d in bl_n18])
    t_bl18_nl = np.vstack([pb_t_bl18[(d, "PreTx_NL")]["log2cpm"] for d in bl_n18])
    m_bl18_ls = np.vstack([pb_m_bl18[(d, "PreTx_LS")]["log2cpm"] for d in bl_n18])
    m_bl18_nl = np.vstack([pb_m_bl18[(d, "PreTx_NL")]["log2cpm"] for d in bl_n18])
    bl18_check = {
        "T_validity_panel_LS_vs_NL": paired_panel_stats(t_bl18_ls, t_bl18_nl, vg_t_idx, direction="up"),
        "T_arm1b_LS_vs_NL": paired_panel_stats(t_bl18_ls, t_bl18_nl, [g278_resolved[g] for g in panels["arm_1b_t17"]], direction="up"),
        "T_model2_trm_LS_vs_NL": paired_panel_stats(t_bl18_ls, t_bl18_nl, [g278_resolved[g] for g in panels["model_2_trm"]], direction="up"),
        "M_arm1a_LS_vs_NL": paired_panel_stats(m_bl18_ls, m_bl18_nl, [g278_resolved[g] for g in panels["arm_1a_brake"]], direction="down"),
        "M_arm1a_genes_LS_vs_NL": {g: paired_gene_stats(m_bl18_ls, m_bl18_nl, g278_resolved[g], direction="down") for g in panels["arm_1a_brake"] + panels["arm_1a_reciprocal"]},
        "T_genes_LS_vs_NL": {g: paired_gene_stats(t_bl18_ls, t_bl18_nl, g278_resolved[g], direction="up") for g in panels["validity_tcell"] + panels["arm_1b_t17"] + panels["model_2_trm"]},
    }

    # Primary Persistence Contrast (n=8 PostTx_W28_LS / PreTx_NL)
    t_n8_post = np.vstack([pb_t_n8[(d, "PostTx_W28_LS")]["log2cpm"] for d in trios_n8])
    t_n8_nl = np.vstack([pb_t_n8[(d, "PreTx_NL")]["log2cpm"] for d in trios_n8])
    m_n8_post = np.vstack([pb_m_n8[(d, "PostTx_W28_LS")]["log2cpm"] for d in trios_n8])
    m_n8_nl = np.vstack([pb_m_n8[(d, "PreTx_NL")]["log2cpm"] for d in trios_n8])

    t_n8_tot_cells = sum(pb_t_n8[(d, c)]["n_cells"] for d in trios_n8 for c in ("PreTx_LS", "PreTx_NL", "PostTx_W28_LS"))
    t_n8_det_frac = np.sum([pb_t_n8[(d, c)]["n_pos_per_gene"] for d in trios_n8 for c in ("PreTx_LS", "PreTx_NL", "PostTx_W28_LS")], axis=0) / max(t_n8_tot_cells, 1)
    m_n8_tot_cells = sum(pb_m_n8[(d, c)]["n_cells"] for d in trios_n8 for c in ("PreTx_LS", "PreTx_NL", "PostTx_W28_LS"))
    m_n8_det_frac = np.sum([pb_m_n8[(d, c)]["n_pos_per_gene"] for d in trios_n8 for c in ("PreTx_LS", "PreTx_NL", "PostTx_W28_LS")], axis=0) / max(m_n8_tot_cells, 1)

    t_n8_gene_mean_lfc = np.mean(t_n8_post - t_n8_nl, axis=0)
    t_n8_nl_mean_expr = np.mean(t_n8_nl, axis=0)
    m_n8_gene_mean_lfc = np.mean(m_n8_post - m_n8_nl, axis=0)
    m_n8_nl_mean_expr = np.mean(m_n8_nl, axis=0)

    g278_panels = {
        "arm_1a_brake_myeloid": paired_panel_stats(m_n8_post, m_n8_nl, [g278_resolved[g] for g in panels["arm_1a_brake"]], "down"),
        "arm_1a_reciprocal_myeloid": paired_panel_stats(m_n8_post, m_n8_nl, [g278_resolved[g] for g in panels["arm_1a_reciprocal"]], "up"),
        "arm_1b_t17_tcell": paired_panel_stats(t_n8_post, t_n8_nl, [g278_resolved[g] for g in panels["arm_1b_t17"]], "up"),
        "model_2_trm_tcell": paired_panel_stats(t_n8_post, t_n8_nl, [g278_resolved[g] for g in panels["model_2_trm"]], "up"),
        "model_2_treg_tcell": paired_panel_stats(t_n8_post, t_n8_nl, [g278_resolved[g] for g in panels["model_2_treg"]], "up"),
        "validity_tcell_persist": paired_panel_stats(t_n8_post, t_n8_nl, vg_t_idx, "up"),
        "housekeeping_tcell": paired_panel_stats(t_n8_post, t_n8_nl, [g278_resolved[g] for g in panels["housekeeping"]], "two-sided"),
        "housekeeping_myeloid": paired_panel_stats(m_n8_post, m_n8_nl, [g278_resolved[g] for g in panels["housekeeping"]], "two-sided"),
        "stress_tcell": paired_panel_stats(t_n8_post, t_n8_nl, [g278_resolved[g] for g in panels["stress"]], "two-sided"),
        "stress_myeloid": paired_panel_stats(m_n8_post, m_n8_nl, [g278_resolved[g] for g in panels["stress"]], "two-sided"),
    }

    g278_perms = {
        "arm_1a_brake_myeloid": matched_background_permutation_signed(
            m_n8_gene_mean_lfc, m_n8_nl_mean_expr, m_n8_det_frac,
            [g278_resolved[g] for g in panels["arm_1a_brake"]], direction="down", n_perm=1000, seed=42,
        ),
        "arm_1a_reciprocal_myeloid": matched_background_permutation_signed(
            m_n8_gene_mean_lfc, m_n8_nl_mean_expr, m_n8_det_frac,
            [g278_resolved[g] for g in panels["arm_1a_reciprocal"]], direction="up", n_perm=1000, seed=42,
        ),
        "arm_1b_t17_tcell": matched_background_permutation_signed(
            t_n8_gene_mean_lfc, t_n8_nl_mean_expr, t_n8_det_frac,
            [g278_resolved[g] for g in panels["arm_1b_t17"]], direction="up", n_perm=1000, seed=42,
        ),
        "model_2_trm_tcell": matched_background_permutation_signed(
            t_n8_gene_mean_lfc, t_n8_nl_mean_expr, t_n8_det_frac,
            [g278_resolved[g] for g in panels["model_2_trm"]], direction="up", n_perm=1000, seed=42,
        ),
        "model_2_treg_tcell": matched_background_permutation_signed(
            t_n8_gene_mean_lfc, t_n8_nl_mean_expr, t_n8_det_frac,
            [g278_resolved[g] for g in panels["model_2_treg"]], direction="up", n_perm=1000, seed=42,
        ),
    }

    g278_stress_adj = {
        "arm_1a_vs_stress_myeloid": stress_adjusted_intercept(
            g278_panels["arm_1a_brake_myeloid"]["per_donor_panel_log2FC"],
            g278_panels["stress_myeloid"]["per_donor_panel_log2FC"],
        ),
        "arm_1b_vs_stress_tcell": stress_adjusted_intercept(
            g278_panels["arm_1b_t17_tcell"]["per_donor_panel_log2FC"],
            g278_panels["stress_tcell"]["per_donor_panel_log2FC"],
        ),
        "model_2_trm_vs_stress_tcell": stress_adjusted_intercept(
            g278_panels["model_2_trm_tcell"]["per_donor_panel_log2FC"],
            g278_panels["stress_tcell"]["per_donor_panel_log2FC"],
        ),
    }

    t_genes_rep = sorted(set(panels["validity_tcell"] + panels["arm_1b_t17"] + panels["model_2_trm"] + panels["model_2_treg"] + panels["housekeeping"] + panels["stress"]))
    m_genes_rep = sorted(set(panels["arm_1a_brake"] + panels["arm_1a_reciprocal"] + ["HPSE"] + panels["housekeeping"] + panels["stress"]))
    g278_per_gene_t = {g: paired_gene_stats(t_n8_post, t_n8_nl, g278_resolved[g], "up" if g in panels["arm_1b_t17"] + panels["model_2_trm"] else "two-sided") for g in t_genes_rep}
    g278_per_gene_m = {g: paired_gene_stats(m_n8_post, m_n8_nl, g278_resolved[g], "down" if g in panels["arm_1a_brake"] else ("up" if g in panels["arm_1a_reciprocal"] else "two-sided")) for g in m_genes_rep}

    def run_paired_nb_glm(pb_dict, donors, comp_genes):
        raw_post = np.vstack([pb_dict[(d, "PostTx_W28_LS")]["counts"] for d in donors])
        raw_nl = np.vstack([pb_dict[(d, "PreTx_NL")]["counts"] for d in donors])
        mat_all = np.vstack([raw_nl, raw_post])
        g_bin = np.array([0] * len(donors) + [1] * len(donors), dtype=int)
        sf = bio_stats.compute_median_of_ratios_size_factors(mat_all)
        lib = np.maximum(mat_all.sum(axis=1), 1)
        donor_cov = np.zeros((2 * len(donors), len(donors) - 1), dtype=float)
        for i in range(len(donors) - 1):
            donor_cov[i, i] = 1.0
            donor_cov[len(donors) + i, i] = 1.0
        return {
            gene: bio_stats.fit_pseudobulk_nb_glm(
                mat_all[:, g278_resolved[gene]], g_bin, lib, covariates=donor_cov, min_donors_per_group=3, size_factors=sf
            )
            for gene in comp_genes
        }

    g278_nb_t = run_paired_nb_glm(pb_t_n8, trios_n8, panels["arm_1b_t17"] + panels["model_2_trm"] + panels["model_2_treg"])
    g278_nb_m = run_paired_nb_glm(pb_m_n8, trios_n8, panels["arm_1a_brake"] + panels["arm_1a_reciprocal"])

    # Secondary cell-fraction metrics (Delta_frac)
    delta_frac_278: dict[str, Any] = {"donors": trios_n8}
    for key, num_k, den_k in [
        ("myeloid_FOLR2_frac", "myeloid_folr2_pos", "myeloid_n"),
        ("myeloid_MacSub_frac", "myeloid_mac_sub_pos", "myeloid_n"),
        ("t_KLRB1_frac", "t_klrb1_pos", "t_n"),
        ("t_IL23R_frac", "t_il23r_pos", "t_n"),
        ("t_KLRB1_IL23R_frac", "t_klrb1_il23r_pos", "t_n"),
        ("t_KLRB1_CXCR6_frac", "t_klrb1_cxcr6_pos", "t_n"),
        ("t_ITGA1_frac", "t_itga1_pos", "t_n"),
        ("t_ITGA1_IFNG_frac", "t_itga1_ifng_pos", "t_n"),
    ]:
        pb_ref = pb_m_n8 if key.startswith("myeloid") else pb_t_n8
        f_post = [pb_ref[(d, "PostTx_W28_LS")]["cell_fracs"][num_k] / max(pb_ref[(d, "PostTx_W28_LS")]["cell_fracs"][den_k], 1) for d in trios_n8]
        f_nl = [pb_ref[(d, "PreTx_NL")]["cell_fracs"][num_k] / max(pb_ref[(d, "PreTx_NL")]["cell_fracs"][den_k], 1) for d in trios_n8]
        f_ls = [pb_ref[(d, "PreTx_LS")]["cell_fracs"][num_k] / max(pb_ref[(d, "PreTx_LS")]["cell_fracs"][den_k], 1) for d in trios_n8]
        diffs = [a - b for a, b in zip(f_post, f_nl)]
        delta_frac_278[key] = {
            "mean_PreTx_LS": round(float(np.mean(f_ls)), 6),
            "mean_PreTx_NL": round(float(np.mean(f_nl)), 6),
            "mean_PostTx_W28_LS": round(float(np.mean(f_post)), 6),
            "mean_delta_Post_minus_NL": round(float(np.mean(diffs)), 6),
            "n_donors_pos": int(sum(x > 0 for x in diffs)),
            "n_donors_neg": int(sum(x < 0 for x in diffs)),
            "per_donor_delta": [round(float(x), 6) for x in diffs],
        }

    print(f"  GSE278330 Arm 1A: mean={g278_panels['arm_1a_brake_myeloid']['mean_log2FC']:+.4f}, FOLR2={g278_per_gene_m['FOLR2']['mean_log2FC']:+.4f}, p_perm={g278_perms['arm_1a_brake_myeloid']['p_perm']:.4f}", flush=True)
    print(f"  GSE278330 Arm 1B: mean={g278_panels['arm_1b_t17_tcell']['mean_log2FC']:+.4f} ({g278_panels['arm_1b_t17_tcell']['n_donors_pos']}/8 pos), p_perm={g278_perms['arm_1b_t17_tcell']['p_perm']:.4f}", flush=True)
    print(f"  GSE278330 M2 TRM: mean={g278_panels['model_2_trm_tcell']['mean_log2FC']:+.4f} ({g278_panels['model_2_trm_tcell']['n_donors_pos']}/8 pos), p_perm={g278_perms['model_2_trm_tcell']['p_perm']:.4f}", flush=True)
    print(f"  GSE278330 HK Null: T={g278_panels['housekeeping_tcell']['mean_log2FC']:+.4f}, M={g278_panels['housekeeping_myeloid']['mean_log2FC']:+.4f}; Stress: T={g278_panels['stress_tcell']['mean_log2FC']:+.4f}, M={g278_panels['stress_myeloid']['mean_log2FC']:+.4f}", flush=True)

    results["cohorts"]["GSE278330"] = {
        "n_samples_total": len(g278_proc),
        "total_qc_cells": int(sum(r["n_qc_cells"] for r in g278_qc_rows)),
        "total_t_cells": int(sum(r["n_t_cells"] for r in g278_qc_rows)),
        "total_myeloid_cells": int(sum(r["n_myeloid_cells"] for r in g278_qc_rows)),
        "n_trios_primary": len(trios_n8),
        "n_pairs_validity_gate": len(pd_n9),
        "n_pairs_baseline": len(bl_n18),
        "trios": trios_n8,
        "gene_resolution_audit": g278_gene_audit,
        "sample_qc": g278_qc_rows,
        "capture_floor_qc": {
            "t_trios_ge100": t_trios_ge100,
            "t_floor_pass": t_floor_pass,
            "myeloid_trios_ge50": m_trios_ge50,
            "myeloid_cell_floor_pass": m_cell_floor_pass,
            "folr2_pretx_nl_pos_donors": folr2_nl_pos_donors,
            "folr2_floor_pass": folr2_floor_pass,
            "myeloid_floor_pass": myeloid_floor_pass,
            "per_trio_counts": per_trio_counts,
        },
        "validity_gate": {"pass": vg_278_pass, "panel": vg_278_panel, "per_gene": vg_278_genes, "per_donor_n9": vg_per_donor_n9},
        "baseline_anti_sign_flip_n18": bl18_check,
        "primary_persistence_n8": {
            "panels": g278_panels,
            "permutations": g278_perms,
            "stress_adjustment": g278_stress_adj,
            "per_gene_tcell": g278_per_gene_t,
            "per_gene_myeloid": g278_per_gene_m,
            "nb_glm_secondary_tcell": g278_nb_t,
            "nb_glm_secondary_myeloid": g278_nb_m,
            "delta_cell_fractions": delta_frac_278,
        },
    }

    # Free raw dict before next cohort
    del g278_proc, by_dc, pb_t_n8, pb_m_n8, pb_t_n9, pb_t_bl18, pb_m_bl18
    gc.collect()

    # =========================================================================
    # COHORT 2: GSE183047 (Test #1B-i — Secukinumab Cleared + W48 Relapse + Controls)
    # =========================================================================
    print("\n=== Grading Test #1B-i: GSE183047 (28 GSMs) ===", flush=True)
    g183_samples_meta = meta["GSE183047"]["samples"]
    g183_proc: dict[str, dict[str, Any]] = {}
    g183_qc_rows: list[dict[str, Any]] = []
    for idx_s, s in enumerate(g183_samples_meta, 1):
        gsm = s["gsm"]
        p = process_or_load_gsm("GSE183047", s, canonical_map, compute_ec=False)
        g183_proc[gsm] = p
        g183_qc_rows.append({
            "gsm": gsm,
            "title": s["title"],
            "characteristics": s["characteristics"],
            "raw_barcodes": p["raw_barcodes"],
            "n_qc_cells": p["n_qc_cells"],
            "n_t_cells": p["n_t_cells"],
            "n_myeloid_cells": p["n_myeloid_cells"],
            "biostats_clean_singlets": p["biostats_qc_metrics"]["clean_singlets"],
            "biostats_cross_lineage_rate": p["biostats_qc_metrics"]["cross_lineage_rate_among_basic_qc"],
        })
        if idx_s % 10 == 0 or idx_s == len(g183_samples_meta):
            print(f"  [GSE183047] {idx_s}/{len(g183_samples_meta)} GSMs loaded (elapsed {time.time()-t_start:.1f}s)", flush=True)

    g183_resolved = next(iter(g183_proc.values()))["resolved"]
    def get_pb_183(gsm: str, comp: str) -> dict[str, Any]:
        return pool_replicates([g183_proc[gsm]], comp)

    cleared_pairs_183 = [
        ("Psoriasis04", "GSM5550104", "GSM5550105"),
        ("Psoriasis05", "GSM5550106", "GSM5550107"),
        ("Psoriasis07", "GSM5550109", "GSM5550111"),
        ("Psoriasis08", "GSM5550115", "GSM5550116"),
    ]
    cleared_pairs_183_w12 = [
        ("Psoriasis04", "GSM5550104", "GSM5550105"),
        ("Psoriasis05", "GSM5550106", "GSM5550107"),
        ("Psoriasis07", "GSM5550109", "GSM5550111"),
        ("Psoriasis08_W12", "GSM5550114", "GSM5550116"),
    ]
    controls_183 = [f"GSM5550{i}" for i in range(119, 129)]
    relapse_gsm = "GSM5550110"
    relapse_cleared_gsm = "GSM5550109"

    t183_clr = np.vstack([get_pb_183(post, "t_cell")["log2cpm"] for _, post, _ in cleared_pairs_183])
    t183_pre = np.vstack([get_pb_183(pre, "t_cell")["log2cpm"] for _, _, pre in cleared_pairs_183])
    t183_ctrl = np.vstack([get_pb_183(c, "t_cell")["log2cpm"] for c in controls_183])
    t183_rel = get_pb_183(relapse_gsm, "t_cell")["log2cpm"]
    t183_p7clr = get_pb_183(relapse_cleared_gsm, "t_cell")["log2cpm"]

    m183_clr = np.vstack([get_pb_183(post, "myeloid")["log2cpm"] for _, post, _ in cleared_pairs_183])
    m183_pre = np.vstack([get_pb_183(pre, "myeloid")["log2cpm"] for _, _, pre in cleared_pairs_183])
    m183_ctrl = np.vstack([get_pb_183(c, "myeloid")["log2cpm"] for c in controls_183])
    m183_rel = get_pb_183(relapse_gsm, "myeloid")["log2cpm"]
    m183_p7clr = get_pb_183(relapse_cleared_gsm, "myeloid")["log2cpm"]

    vg_183_idx = [g183_resolved[g] for g in panels["validity_tcell"]]
    vg_183_panel = paired_panel_stats(t183_clr, t183_pre, vg_183_idx, direction="down")
    vg_183_genes = {g: paired_gene_stats(t183_clr, t183_pre, g183_resolved[g], direction="down") for g in panels["validity_tcell"]}
    vg_183_pass = (vg_183_panel["n_donors_le_neg1"] >= 3) and (vg_183_panel["mean_log2FC"] <= -1.0)
    print(f"  GSE183047 Validity Gate (n=4): mean={vg_183_panel['mean_log2FC']:.4f}, <=-1.0 in {vg_183_panel['n_donors_le_neg1']}/4 -> {'PASS' if vg_183_pass else 'FAIL'}", flush=True)

    def panel_unpaired_and_relapse(clr_mat, ctrl_mat, rel_vec, p7clr_vec, gene_list, resolved_map):
        idxs = [resolved_map[g] for g in gene_list]
        clr_scores = np.mean(clr_mat[:, idxs], axis=1)
        ctrl_scores = np.mean(ctrl_mat[:, idxs], axis=1)
        diff_cc = float(np.mean(clr_scores) - np.mean(ctrl_scores))
        t_res = stats.ttest_ind(clr_scores, ctrl_scores, equal_var=False)
        mwu = stats.mannwhitneyu(clr_scores, ctrl_scores, alternative="two-sided")
        rel_vs_clr = float(np.mean(rel_vec[idxs] - p7clr_vec[idxs]))
        rel_vs_ctrl = float(np.mean(rel_vec[idxs]) - np.mean(ctrl_scores))
        per_gene = {}
        for g in gene_list:
            j = resolved_map[g]
            st = unpaired_gene_stats(clr_mat, ctrl_mat, j)
            st["relapse_vs_P7_cleared_log2FC"] = round(float(rel_vec[j] - p7clr_vec[j]), 6)
            st["relapse_vs_controls_log2FC"] = round(float(rel_vec[j] - np.mean(ctrl_mat[:, j])), 6)
            per_gene[g] = st
        return {
            "cleared_vs_controls_mean_log2FC": round(diff_cc, 6),
            "p_welch_two_sided": float(t_res.pvalue),
            "p_mwu_two_sided": float(mwu.pvalue),
            "per_donor_cleared_scores": [round(float(x), 6) for x in clr_scores],
            "mean_controls_score": round(float(np.mean(ctrl_scores)), 6),
            "n_cleared_above_ctrl_mean": int(np.sum(clr_scores > np.mean(ctrl_scores))),
            "n_cleared_below_ctrl_mean": int(np.sum(clr_scores < np.mean(ctrl_scores))),
            "P7_W48_relapse_vs_W12_cleared_log2FC": round(rel_vs_clr, 6),
            "P7_W48_relapse_vs_controls_log2FC": round(rel_vs_ctrl, 6),
            "per_gene": per_gene,
        }

    g183_arm1b = panel_unpaired_and_relapse(t183_clr, t183_ctrl, t183_rel, t183_p7clr, panels["arm_1b_t17"], g183_resolved)
    t183_clr_w12 = np.vstack([get_pb_183(post, "t_cell")["log2cpm"] for _, post, _ in cleared_pairs_183_w12])
    g183_arm1b_w12 = panel_unpaired_and_relapse(t183_clr_w12, t183_ctrl, t183_rel, t183_p7clr, panels["arm_1b_t17"], g183_resolved)
    g183_m2trm = panel_unpaired_and_relapse(t183_clr, t183_ctrl, t183_rel, t183_p7clr, panels["model_2_trm"], g183_resolved)
    g183_m2treg = panel_unpaired_and_relapse(t183_clr, t183_ctrl, t183_rel, t183_p7clr, panels["model_2_treg"], g183_resolved)
    g183_vg_cc = panel_unpaired_and_relapse(t183_clr, t183_ctrl, t183_rel, t183_p7clr, panels["validity_tcell"], g183_resolved)
    g183_arm1a = panel_unpaired_and_relapse(m183_clr, m183_ctrl, m183_rel, m183_p7clr, panels["arm_1a_brake"], g183_resolved)
    g183_arm1a_rec = panel_unpaired_and_relapse(m183_clr, m183_ctrl, m183_rel, m183_p7clr, panels["arm_1a_reciprocal"], g183_resolved)
    g183_hk_t = panel_unpaired_and_relapse(t183_clr, t183_ctrl, t183_rel, t183_p7clr, panels["housekeeping"], g183_resolved)
    g183_hk_m = panel_unpaired_and_relapse(m183_clr, m183_ctrl, m183_rel, m183_p7clr, panels["housekeeping"], g183_resolved)

    g183_bl_vs_ctrl = {
        "T_validity_PreTx_vs_Ctrl": round(float(np.mean(t183_pre[:, vg_183_idx]) - np.mean(t183_ctrl[:, vg_183_idx])), 6),
        "T_arm1b_PreTx_vs_Ctrl": round(float(np.mean(t183_pre[:, [g183_resolved[g] for g in panels["arm_1b_t17"]]]) - np.mean(t183_ctrl[:, [g183_resolved[g] for g in panels["arm_1b_t17"]]])), 6),
        "M_arm1a_PreTx_vs_Ctrl": round(float(np.mean(m183_pre[:, [g183_resolved[g] for g in panels["arm_1a_brake"]]]) - np.mean(m183_ctrl[:, [g183_resolved[g] for g in panels["arm_1a_brake"]]])), 6),
    }
    folr2_183_idx = g183_resolved["FOLR2"]
    folr2_ctrl_pos_183 = sum(1 for c in controls_183 if get_pb_183(c, "myeloid")["counts"][folr2_183_idx] > 0)

    print(f"  GSE183047 Arm 1B: Clr/Ctrl={g183_arm1b['cleared_vs_controls_mean_log2FC']:+.4f}, W48/W12={g183_arm1b['P7_W48_relapse_vs_W12_cleared_log2FC']:+.4f}", flush=True)
    print(f"  GSE183047 M2 TRM: Clr/Ctrl={g183_m2trm['cleared_vs_controls_mean_log2FC']:+.4f}, W48/W12={g183_m2trm['P7_W48_relapse_vs_W12_cleared_log2FC']:+.4f}", flush=True)
    print(f"  GSE183047 Arm 1A: Clr/Ctrl={g183_arm1a['cleared_vs_controls_mean_log2FC']:+.4f} (FOLR2>0 in {folr2_ctrl_pos_183}/10 controls)", flush=True)

    results["cohorts"]["GSE183047"] = {
        "n_samples_total": len(g183_proc),
        "total_qc_cells": int(sum(r["n_qc_cells"] for r in g183_qc_rows)),
        "total_t_cells": int(sum(r["n_t_cells"] for r in g183_qc_rows)),
        "total_myeloid_cells": int(sum(r["n_myeloid_cells"] for r in g183_qc_rows)),
        "n_cleared": len(cleared_pairs_183),
        "n_controls": len(controls_183),
        "folr2_controls_pos_count": int(folr2_ctrl_pos_183),
        "sample_qc": g183_qc_rows,
        "validity_gate": {"pass": vg_183_pass, "panel": vg_183_panel, "per_gene": vg_183_genes},
        "baseline_anti_sign_flip": g183_bl_vs_ctrl,
        "cleared_vs_controls_and_relapse": {
            "arm_1b_t17": g183_arm1b,
            "arm_1b_t17_w12_sensitivity": g183_arm1b_w12,
            "model_2_trm": g183_m2trm,
            "model_2_treg": g183_m2treg,
            "validity_tcell": g183_vg_cc,
            "arm_1a_brake": g183_arm1a,
            "arm_1a_reciprocal": g183_arm1a_rec,
            "housekeeping_tcell": g183_hk_t,
            "housekeeping_myeloid": g183_hk_m,
        },
    }

    del g183_proc
    gc.collect()

    # =========================================================================
    # COHORT 3: GSE228421 (Test #1B-ii — Full-Thickness Enzymatic Risankizumab)
    # =========================================================================
    print("\n=== Grading Test #1B-ii: GSE228421 (20 GSMs full-thickness) ===", flush=True)
    g228_samples_meta = meta["GSE228421"]["samples"]
    g228_map: dict[str, tuple[str, str]] = {}
    for s in g228_samples_meta:
        gsm, title = s["gsm"], s["title"]
        donor = title.split("-")[0].strip()
        ds = " ".join(s["characteristics"])
        cond = "BL_LS" if "Baseline Lesional" in ds else ("BL_NL" if "Baseline Non Lesional" in ds else ("Day3_LS" if "Day 3" in ds else "Day14_LS"))
        g228_map[gsm] = (donor, cond)

    g228_proc: dict[str, dict[str, Any]] = {}
    g228_qc_rows: list[dict[str, Any]] = []
    for idx_s, s in enumerate(g228_samples_meta, 1):
        gsm = s["gsm"]
        donor, cond = g228_map[gsm]
        t_s = time.time()
        p = process_or_load_gsm("GSE228421", s, canonical_map, compute_ec=True)
        g228_proc[gsm] = p
        g228_qc_rows.append({
            "gsm": gsm,
            "title": s["title"],
            "donor": donor,
            "condition": cond,
            "raw_barcodes": p["raw_barcodes"],
            "n_loaded_ge500umi": p["n_loaded_ge500umi"],
            "n_qc_cells": p["n_qc_cells"],
            "n_t_cells": p["n_t_cells"],
            "n_myeloid_cells": p["n_myeloid_cells"],
            "n_ec_cells": p["n_ec_cells"],
            "biostats_clean_singlets": p["biostats_qc_metrics"]["clean_singlets"],
            "biostats_cross_lineage_rate": p["biostats_qc_metrics"]["cross_lineage_rate_among_basic_qc"],
        })
        print(f"  [GSE228421] {idx_s}/20 {gsm} ({donor} {cond}): qc={p['n_qc_cells']}, T={p['n_t_cells']}, M={p['n_myeloid_cells']}, EC={p['n_ec_cells']} ({time.time()-t_s:.1f}s)", flush=True)

    g228_resolved = next(iter(g228_proc.values()))["resolved"]
    donors_228 = ["P1", "P2", "P3", "P4", "P5"]
    by_dc_228 = {g228_map[gsm]: p for gsm, p in g228_proc.items()}

    def get_mat_228(cond: str, comp: str) -> np.ndarray:
        return np.vstack([pool_replicates([by_dc_228[(d, cond)]], comp)["log2cpm"] for d in donors_228])

    all_bl_ls, all_bl_nl, all_d3_ls, all_d14_ls = get_mat_228("BL_LS", "all_qc"), get_mat_228("BL_NL", "all_qc"), get_mat_228("Day3_LS", "all_qc"), get_mat_228("Day14_LS", "all_qc")
    t228_bl_ls, t228_bl_nl, t228_d3_ls, t228_d14_ls = get_mat_228("BL_LS", "t_cell"), get_mat_228("BL_NL", "t_cell"), get_mat_228("Day3_LS", "t_cell"), get_mat_228("Day14_LS", "t_cell")
    m228_bl_ls, m228_bl_nl, m228_d3_ls, m228_d14_ls = get_mat_228("BL_LS", "myeloid"), get_mat_228("BL_NL", "myeloid"), get_mat_228("Day3_LS", "myeloid"), get_mat_228("Day14_LS", "myeloid")
    ec228_bl_ls, ec228_bl_nl, ec228_d3_ls, ec228_d14_ls = get_mat_228("BL_LS", "ec"), get_mat_228("BL_NL", "ec"), get_mat_228("Day3_LS", "ec"), get_mat_228("Day14_LS", "ec")

    vg_228_idx = [g228_resolved[g] for g in panels["validity_full_228421"]]
    vg_228_panel = paired_panel_stats(all_d14_ls, all_bl_ls, vg_228_idx, direction="down")
    vg_228_genes = {g: paired_gene_stats(all_d14_ls, all_bl_ls, g228_resolved[g], direction="down") for g in panels["validity_full_228421"]}
    vg_228_tcell = paired_panel_stats(t228_d14_ls, t228_bl_ls, [g228_resolved[g] for g in panels["validity_tcell"]], direction="down")
    vg_228_pass = (vg_228_panel["n_donors_le_neg1"] >= 4) and (vg_228_panel["mean_log2FC"] <= -1.0)
    print(f"  GSE228421 Validity Gate (n=5 full-thickness PD): mean={vg_228_panel['mean_log2FC']:.4f}, <=-1.0 in {vg_228_panel['n_donors_le_neg1']}/5 -> {'PASS' if vg_228_pass else 'FAIL'}", flush=True)

    def kinetic_summary(bl_ls, bl_nl, d3_ls, d14_ls, gene_list, direction):
        idxs = [g228_resolved[g] for g in gene_list]
        p_bl = paired_panel_stats(bl_ls, bl_nl, idxs, direction)
        p_d3 = paired_panel_stats(d3_ls, bl_nl, idxs, direction)
        p_d14 = paired_panel_stats(d14_ls, bl_nl, idxs, direction)
        p_d14_vs_bl = paired_panel_stats(d14_ls, bl_ls, idxs, "down" if direction == "up" else "up")
        pct_norm = (100.0 * (p_bl["mean_log2FC"] - p_d14["mean_log2FC"]) / p_bl["mean_log2FC"]) if abs(p_bl["mean_log2FC"]) > 1e-6 else None
        per_gene = {}
        for g in gene_list:
            j = g228_resolved[g]
            g_bl = paired_gene_stats(bl_ls, bl_nl, j, direction)
            g_d3 = paired_gene_stats(d3_ls, bl_nl, j, direction)
            g_d14 = paired_gene_stats(d14_ls, bl_nl, j, direction)
            g_norm = (100.0 * (g_bl["mean_log2FC"] - g_d14["mean_log2FC"]) / g_bl["mean_log2FC"]) if abs(g_bl["mean_log2FC"]) > 1e-6 else None
            per_gene[g] = {
                "BL_LS_vs_BL_NL": g_bl,
                "Day3_LS_vs_BL_NL": g_d3,
                "Day14_LS_vs_BL_NL": g_d14,
                "pct_normalization_Day14": round(g_norm, 2) if g_norm is not None else None,
            }
        return {
            "panel_BL_LS_vs_BL_NL": p_bl,
            "panel_Day3_LS_vs_BL_NL": p_d3,
            "panel_Day14_LS_vs_BL_NL": p_d14,
            "panel_Day14_LS_vs_BL_LS": p_d14_vs_bl,
            "pct_normalization_Day14": round(pct_norm, 2) if pct_norm is not None else None,
            "per_gene": per_gene,
        }

    g228_kinetics = {
        "myeloid_arm_1a_brake": kinetic_summary(m228_bl_ls, m228_bl_nl, m228_d3_ls, m228_d14_ls, panels["arm_1a_brake"], "down"),
        "myeloid_arm_1a_reciprocal": kinetic_summary(m228_bl_ls, m228_bl_nl, m228_d3_ls, m228_d14_ls, panels["arm_1a_reciprocal"], "up"),
        "myeloid_hpse": kinetic_summary(m228_bl_ls, m228_bl_nl, m228_d3_ls, m228_d14_ls, ["HPSE"], "up"),
        "tcell_arm_1b_t17": kinetic_summary(t228_bl_ls, t228_bl_nl, t228_d3_ls, t228_d14_ls, panels["arm_1b_t17"], "up"),
        "tcell_model_2_trm": kinetic_summary(t228_bl_ls, t228_bl_nl, t228_d3_ls, t228_d14_ls, panels["model_2_trm"], "up"),
        "tcell_model_2_treg": kinetic_summary(t228_bl_ls, t228_bl_nl, t228_d3_ls, t228_d14_ls, panels["model_2_treg"], "up"),
        "tcell_validity": kinetic_summary(t228_bl_ls, t228_bl_nl, t228_d3_ls, t228_d14_ls, panels["validity_tcell"], "up"),
        "ec_model_3_all7": kinetic_summary(ec228_bl_ls, ec228_bl_nl, ec228_d3_ls, ec228_d14_ls, panels["model_3_ec"], "up"),
        "ec_model_3_core5": kinetic_summary(ec228_bl_ls, ec228_bl_nl, ec228_d3_ls, ec228_d14_ls, panels["model_3_ec_core5"], "up"),
        "housekeeping_myeloid": kinetic_summary(m228_bl_ls, m228_bl_nl, m228_d3_ls, m228_d14_ls, panels["housekeeping"], "two-sided"),
        "housekeeping_tcell": kinetic_summary(t228_bl_ls, t228_bl_nl, t228_d3_ls, t228_d14_ls, panels["housekeeping"], "two-sided"),
        "housekeeping_ec": kinetic_summary(ec228_bl_ls, ec228_bl_nl, ec228_d3_ls, ec228_d14_ls, panels["housekeeping"], "two-sided"),
    }

    folr2_228_idx = g228_resolved["FOLR2"]
    folr2_228_nl_pos = sum(1 for d in donors_228 if by_dc_228[(d, "BL_NL")]["compartments"]["myeloid"]["counts"][folr2_228_idx] > 0)
    folr2_228_nl_cpms = {d: round(float(pool_replicates([by_dc_228[(d, "BL_NL")]], "myeloid")["cpm"][folr2_228_idx]), 3) for d in donors_228}

    print(f"  GSE228421 Myeloid FOLR2: BL_NL>0 {folr2_228_nl_pos}/5; BL_LS/NL={g228_kinetics['myeloid_arm_1a_brake']['per_gene']['FOLR2']['BL_LS_vs_BL_NL']['mean_log2FC']:+.4f}, "
          f"D14/NL={g228_kinetics['myeloid_arm_1a_brake']['per_gene']['FOLR2']['Day14_LS_vs_BL_NL']['mean_log2FC']:+.4f} (%norm={g228_kinetics['myeloid_arm_1a_brake']['per_gene']['FOLR2']['pct_normalization_Day14']}%)", flush=True)
    print(f"  GSE228421 EC Model 3 Core5: BL_LS/NL={g228_kinetics['ec_model_3_core5']['panel_BL_LS_vs_BL_NL']['mean_log2FC']:+.4f}, "
          f"D14/NL={g228_kinetics['ec_model_3_core5']['panel_Day14_LS_vs_BL_NL']['mean_log2FC']:+.4f} (%norm={g228_kinetics['ec_model_3_core5']['pct_normalization_Day14']}%)", flush=True)

    results["cohorts"]["GSE228421"] = {
        "n_samples_total": len(g228_proc),
        "total_qc_cells": int(sum(r["n_qc_cells"] for r in g228_qc_rows)),
        "total_t_cells": int(sum(r["n_t_cells"] for r in g228_qc_rows)),
        "total_myeloid_cells": int(sum(r["n_myeloid_cells"] for r in g228_qc_rows)),
        "total_ec_cells": int(sum(r["n_ec_cells"] for r in g228_qc_rows)),
        "n_donors": len(donors_228),
        "folr2_bl_nl_pos_donors": int(folr2_228_nl_pos),
        "folr2_bl_nl_cpms": folr2_228_nl_cpms,
        "sample_qc": g228_qc_rows,
        "validity_gate": {"pass": vg_228_pass, "full_thickness_pd_panel": vg_228_panel, "full_thickness_per_gene": vg_228_genes, "tcell_pd_panel": vg_228_tcell},
        "kinetics": g228_kinetics,
    }

    # =========================================================================
    # 4. Pre-Registered Cutoff Adjudication (Zero Goalpost Shifting)
    # =========================================================================
    hk_t_ok = abs(g278_panels["housekeeping_tcell"]["mean_log2FC"]) < 0.25
    hk_m_ok = abs(g278_panels["housekeeping_myeloid"]["mean_log2FC"]) < 0.25

    arm1a_mean = g278_panels["arm_1a_brake_myeloid"]["mean_log2FC"]
    arm1a_folr2 = g278_per_gene_m["FOLR2"]["mean_log2FC"]
    arm1a_folr2_donors_le_05 = int(sum(x <= -0.50 for x in g278_per_gene_m["FOLR2"]["per_donor_log2FC"]))
    arm1a_pperm = g278_perms["arm_1a_brake_myeloid"]["p_perm"]
    arm1a_228_folr2_d14 = g228_kinetics["myeloid_arm_1a_brake"]["per_gene"]["FOLR2"]["Day14_LS_vs_BL_NL"]["mean_log2FC"]
    arm1a_stress_ok = (abs(arm1a_mean) > abs(g278_panels["stress_myeloid"]["mean_log2FC"])) or (
        abs(g278_stress_adj["arm_1a_vs_stress_myeloid"]["intercept_at_zero_stress"]) >= 0.35
    )

    if not myeloid_floor_pass:
        arm1a_status = "ASSAY-BLIND IN CRAWL-OUT"
    elif (arm1a_mean <= -0.35) and (arm1a_folr2 <= -0.50) and (arm1a_folr2_donors_le_05 >= 6) and (arm1a_pperm < 0.05) and (arm1a_228_folr2_d14 <= -0.50) and arm1a_stress_ok:
        arm1a_status = "PASS"
    elif (arm1a_mean > -0.20) and (arm1a_folr2 > -0.25) and (arm1a_pperm >= 0.10):
        arm1a_status = "FAIL"
    else:
        arm1a_status = "BORDERLINE"

    arm1b_mean = g278_panels["arm_1b_t17_tcell"]["mean_log2FC"]
    arm1b_pos_donors = g278_panels["arm_1b_t17_tcell"]["n_donors_pos"]
    arm1b_pperm = g278_perms["arm_1b_t17_tcell"]["p_perm"]
    m2_trm_mean = g278_panels["model_2_trm_tcell"]["mean_log2FC"]
    arm1b_beats_m2 = (arm1b_mean > m2_trm_mean) or (
        arm1b_mean >= 0.35
        and g278_per_gene_t["ITGA1"]["mean_log2FC"] < 0.35
        and g278_per_gene_t["IFNG"]["mean_log2FC"] < 0.35
    )
    arm1b_183_dir = g183_arm1b["cleared_vs_controls_mean_log2FC"] > 0
    arm1b_183_relapse = g183_arm1b["P7_W48_relapse_vs_W12_cleared_log2FC"] > 0
    arm1b_stress_ok = (abs(arm1b_mean) > abs(g278_panels["stress_tcell"]["mean_log2FC"])) or (
        g278_stress_adj["arm_1b_vs_stress_tcell"]["intercept_at_zero_stress"] >= 0.35
    )

    if not t_floor_pass:
        arm1b_status = "CAPTURE-FLOOR FAIL"
    elif (arm1b_mean >= 0.35) and (arm1b_pos_donors >= 6) and (arm1b_pperm < 0.05) and arm1b_beats_m2 and arm1b_183_dir and arm1b_183_relapse and arm1b_stress_ok:
        arm1b_status = "PASS"
    elif (arm1b_mean < 0.20) and (arm1b_pperm >= 0.10):
        arm1b_status = "FAIL"
    else:
        arm1b_status = "BORDERLINE"

    overall_vg_pass = vg_278_pass and vg_183_pass and vg_228_pass
    spec_hk_pass = hk_t_ok and hk_m_ok

    if not overall_vg_pass:
        verdict = "INVALID / QC FAILED"
        spec_label = "NOT APPLICABLE" if not vg_278_pass else ("PASS" if spec_hk_pass else "FAIL")
    elif not spec_hk_pass:
        verdict = "FAIL — Model 1 Claim Falsified (Model 2 Wins Test #1)"
        spec_label = "FAIL"
    elif arm1a_status == "PASS" or arm1b_status == "PASS":
        verdict = "PASS — Model 1 Supported (Proceed to Test #2 Bridge)"
        spec_label = "PASS"
    elif (arm1a_status == "FAIL") and (arm1b_status == "FAIL") and t_floor_pass and myeloid_floor_pass:
        verdict = "FAIL — Model 1 Claim Falsified (Model 2 Wins Test #1)"
        spec_label = "PASS"
    else:
        verdict = "BORDERLINE / INCONCLUSIVE"
        spec_label = "PASS" if spec_hk_pass else "FAIL"

    disqualifying_caveats: list[str] = []
    if not overall_vg_pass:
        disqualifying_caveats.append(f"Validity Gate status: GSE278330={vg_278_pass}, GSE183047={vg_183_pass}, GSE228421={vg_228_pass}")
    if not myeloid_floor_pass:
        disqualifying_caveats.append(
            f"GSE278330 Myeloid Capture Floor FAILED (myeloid>=50 in {m_trios_ge50}/8 trios; FOLR2 PreTx_NL CPM>0 in {folr2_nl_pos_donors}/8) -> Arm 1A graded ASSAY-BLIND IN CRAWL-OUT"
        )
    if not t_floor_pass:
        disqualifying_caveats.append(f"GSE278330 T-cell Capture Floor FAILED ({t_trios_ge100}/8 trios >= 100 T cells)")
    if not spec_hk_pass:
        disqualifying_caveats.append(
            f"Housekeeping null panel drift >= 0.25 (T={g278_panels['housekeeping_tcell']['mean_log2FC']:+.4f}, M={g278_panels['housekeeping_myeloid']['mean_log2FC']:+.4f})"
        )
    if arm1b_status != "PASS":
        disqualifying_caveats.append(
            f"Arm 1B (T-cell poised T17) status={arm1b_status} (GSE278330 mean={arm1b_mean:+.4f}, pos={arm1b_pos_donors}/8, p_perm={arm1b_pperm:.4f}; GSE183047 cleared vs ctrl={g183_arm1b['cleared_vs_controls_mean_log2FC']:+.4f})"
        )
    if arm1a_status not in ("PASS", "ASSAY-BLIND IN CRAWL-OUT"):
        disqualifying_caveats.append(
            f"Arm 1A (Myeloid FOLR2 brake) status={arm1a_status} (GSE278330 mean={arm1a_mean:+.4f}, FOLR2={arm1a_folr2:+.4f}, p_perm={arm1a_pperm:.4f}; GSE228421 FOLR2 D14/NL={arm1a_228_folr2_d14:+.4f})"
        )

    results["adjudication"] = {
        "validity_gate_overall": "PASS" if overall_vg_pass else "FAIL",
        "validity_gate_by_cohort": {
            "GSE278330": "PASS" if vg_278_pass else "FAIL",
            "GSE183047": "PASS" if vg_183_pass else "FAIL",
            "GSE228421": "PASS" if vg_228_pass else "FAIL",
        },
        "specificity_calibration": spec_label,
        "housekeeping_null_tcell_pass": hk_t_ok,
        "housekeeping_null_myeloid_pass": hk_m_ok,
        "arm_1a_status": arm1a_status,
        "arm_1a_details": {
            "myeloid_floor_pass": myeloid_floor_pass,
            "mean_log2FC_278330": arm1a_mean,
            "FOLR2_log2FC_278330": arm1a_folr2,
            "FOLR2_donors_le_neg05": arm1a_folr2_donors_le_05,
            "p_perm": arm1a_pperm,
            "stress_ok": arm1a_stress_ok,
            "FOLR2_Day14_vs_NL_228421": arm1a_228_folr2_d14,
        },
        "arm_1b_status": arm1b_status,
        "arm_1b_details": {
            "t_floor_pass": t_floor_pass,
            "mean_log2FC_278330": arm1b_mean,
            "n_donors_pos": arm1b_pos_donors,
            "p_perm": arm1b_pperm,
            "model_2_trm_mean_log2FC_278330": m2_trm_mean,
            "beats_or_indep_of_model_2": arm1b_beats_m2,
            "stress_ok": arm1b_stress_ok,
            "GSE183047_cleared_vs_ctrl": g183_arm1b["cleared_vs_controls_mean_log2FC"],
            "GSE183047_W48_relapse_vs_W12": g183_arm1b["P7_W48_relapse_vs_W12_cleared_log2FC"],
        },
        "official_verdict": verdict,
    }

    results["summary_manifest"] = bio_stats.build_summary_manifest(
        cohorts={
            "GSE278330": {"total_qc_cells": results["cohorts"]["GSE278330"]["total_qc_cells"], "n_samples": results["cohorts"]["GSE278330"]["n_samples_total"]},
            "GSE183047": {"total_qc_cells": results["cohorts"]["GSE183047"]["total_qc_cells"], "n_samples": results["cohorts"]["GSE183047"]["n_samples_total"]},
            "GSE228421": {"total_qc_cells": results["cohorts"]["GSE228421"]["total_qc_cells"], "n_samples": results["cohorts"]["GSE228421"]["n_samples_total"]},
        },
        disqualifying_caveats=disqualifying_caveats,
        compartment_denominators={
            "GSE278330": {
                "All_QC_Cells": results["cohorts"]["GSE278330"]["total_qc_cells"],
                "Gated_T_Cells": results["cohorts"]["GSE278330"]["total_t_cells"],
                "Gated_Myeloid_Cells": results["cohorts"]["GSE278330"]["total_myeloid_cells"],
            },
            "GSE183047": {
                "All_QC_Cells": results["cohorts"]["GSE183047"]["total_qc_cells"],
                "Gated_T_Cells": results["cohorts"]["GSE183047"]["total_t_cells"],
                "Gated_Myeloid_Cells": results["cohorts"]["GSE183047"]["total_myeloid_cells"],
            },
            "GSE228421": {
                "All_QC_Cells": results["cohorts"]["GSE228421"]["total_qc_cells"],
                "Gated_T_Cells": results["cohorts"]["GSE228421"]["total_t_cells"],
                "Gated_Myeloid_Cells": results["cohorts"]["GSE228421"]["total_myeloid_cells"],
                "Gated_EC_Cells": results["cohorts"]["GSE228421"]["total_ec_cells"],
            },
        },
    )

    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n=== FINAL ADJUDICATION ===")
    print(f"  VALIDITY GATE = {results['adjudication']['validity_gate_overall']} ({results['adjudication']['validity_gate_by_cohort']})")
    print(f"  SPECIFICITY CALIBRATION = {results['adjudication']['specificity_calibration']}")
    print(f"  Arm 1A = {arm1a_status} | Arm 1B = {arm1b_status}")
    print(f"  OFFICIAL VERDICT = {verdict}")
    print(f"  Combined QC cells = {results['summary_manifest']['combined_qc_cells']:,}")
    print(f"  Saved results to {OUT_JSON} (elapsed {time.time()-t_start:.1f}s)")


if __name__ == "__main__":
    main()
