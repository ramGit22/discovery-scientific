#!/usr/bin/env python3
"""
Blinded Pre-Lock Dataset Feasibility Probe for Abductive Discovery Critic v1.8.

Executed during Engine 3 Turn 2A BEFORE writing `test1_protocol.lock.json` to
eliminate doomed Test #1 rounds (prefix-level pruning) without ever peeking at
group outcomes, fold changes, or p-values.

Strict Blinding Invariant:
  - Inspects ONLY dataset metadata (GEO SOFT / Series Matrix headers), protocol
    text against `references/assay_gotchas.json`, and strictly POOLED (group-blind)
    marginal gene detection / compartment cell counts.
  - Physically computes ZERO case-vs-control contrasts, treatment deltas,
    responder splits, correlations, or p-values.
  - Emits `"blinded_no_contrast_computed": true` and script SHA-256 provenance in
    `<round_dir>/test1_feasibility_probe.json`.

Pure Python 3.12 standard library (with optional scipy fast-path for 10x .mtx.gz).
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Sequence

REFERENCES_DIR = Path(__file__).resolve().parent.parent / "references"
DEFAULT_GOTCHAS_PATH = REFERENCES_DIR / "assay_gotchas.json"

FORBIDDEN_CONTRAST_KEYS = frozenset(
    {
        "log2fc",
        "logfc",
        "fold_change",
        "p_value",
        "pval",
        "padj",
        "fdr",
        "t_stat",
        "z_score",
        "responder_vs_nonresponder",
        "case_vs_control",
        "treatment_vs_control",
        "effect_size",
        "delta_mean",
    }
)

VALID_PROBE_VERDICTS = (
    "FEASIBLE",
    "METADATA_ONLY_UNPROBED_MATRIX",
    "UNDERPOWERED_OR_SPARSE",
    "METADATA_MISSING",
    "COMPARTMENT_BLIND",
    "INFEASIBLE",
)

INFEASIBLE_VERDICTS = frozenset(
    {
        "UNDERPOWERED_OR_SPARSE",
        "METADATA_MISSING",
        "COMPARTMENT_BLIND",
        "INFEASIBLE",
    }
)

def _norm_key(key: str) -> str:
    return re.sub(r"[_\-/]+", " ", key).strip()


DONOR_KEY_RE = re.compile(
    r"\b(?:patient|donor|subject|individual|participant|case)\b",
    re.IGNORECASE,
)
RESPONSE_KEY_RE = re.compile(
    r"\b(?:pasi|salt|easi|acr|responder|response|remission|relapse|outcome|severity|spga|iga)\b",
    re.IGNORECASE,
)
TIMEPOINT_KEY_RE = re.compile(
    r"\b(?:timepoint|time\s+point|week|day|visit|month|baseline|post\s+treatment|withdrawal|follow\s+up)\b",
    re.IGNORECASE,
)


def _script_sha256() -> str:
    try:
        return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    except OSError:
        return ""


def load_assay_gotchas(gotchas_path: Path | None = None) -> list[dict[str, Any]]:
    path = gotchas_path or DEFAULT_GOTCHAS_PATH
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("gotchas", [])
        return [g for g in items if isinstance(g, dict)]
    except Exception:
        return []


def match_protocol_hazards(
    protocol_text: str,
    gotchas_path: Path | None = None,
    target_genes: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    """Scan protocol/overall-design text against `assay_gotchas.json` protocol_hazard_regex rules."""
    if not protocol_text.strip():
        return []
    hits: list[dict[str, Any]] = []
    gene_set = {g.strip().upper() for g in (target_genes or []) if str(g).strip()}
    for g in load_assay_gotchas(gotchas_path):
        rx = g.get("protocol_hazard_regex")
        if not rx:
            continue
        m = re.search(rx, protocol_text, re.IGNORECASE)
        if not m:
            continue
        severity = str(g.get("severity", "WARNING")).upper()
        # Only escalate crawl-out to BLOCKING if myeloid/macrophage/mast markers or sessile compartment requested
        gid = str(g.get("id", ""))
        if gid == "skin_crawlout_scrna" and gene_set:
            sessile_markers = {"FOLR2", "MRC1", "CD163", "C1QA", "TPSAB1", "CPA3", "KIT", "COL1A1", "DCN", "PECAM1"}
            if not gene_set.intersection(sessile_markers):
                severity = "WARNING"
        hits.append(
            {
                "gotcha_id": gid,
                "title": g.get("title", ""),
                "severity": severity,
                "matched_text": m.group(0),
                "warning": g.get("warning", ""),
                "mitigation": g.get("mitigation", ""),
            }
        )
    return hits


def parse_geo_soft_metadata(text: str) -> dict[str, Any]:
    """
    Parse GEO SOFT (`acc.cgi?...&form=text`) OR `*_series_matrix.txt` header text.
    Extracts strictly group-blind structural metadata: sample counts, platforms,
    organism, characteristic keys, estimated donor count, and extraction protocol text.
    """
    series_title = ""
    series_summary: list[str] = []
    overall_design: list[str] = []
    platforms: set[str] = set()
    organisms: set[str] = set()
    sample_ids: set[str] = set()
    extract_protocols: list[str] = []
    char_keys: set[str] = set()
    donor_tokens: set[str] = set()
    timepoint_values: set[str] = set()
    response_values_found = False
    supp_files: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("!series_matrix_table_begin"):
            break

        # SOFT format (`!Series_key = value` / `!Sample_key = value`) vs Matrix TSV (`!Sample_key\t"val1"\t"val2"`)
        if "\t" in line and line.startswith("!"):
            parts = line.split("\t")
            key = parts[0].strip()
            vals = [p.strip().strip('"') for p in parts[1:] if p.strip().strip('"')]
        elif "=" in line and (line.startswith("!") or line.startswith("^")):
            k, v = line.split("=", 1)
            key = k.strip()
            vals = [v.strip().strip('"')]
        else:
            continue

        kl = key.lower()
        if kl == "!series_title" and vals:
            series_title = vals[0]
        elif kl == "!series_summary":
            series_summary.extend(vals)
        elif kl == "!series_overall_design":
            overall_design.extend(vals)
        elif kl in ("!series_platform_id", "!sample_platform_id"):
            for v in vals:
                for pm in re.findall(r"\bGPL\d+\b", v, re.IGNORECASE):
                    platforms.add(pm.upper())
        elif kl in ("!series_sample_id", "!sample_geo_accession", "^sample"):
            for v in vals:
                for sm in re.findall(r"\bGSM\d+\b", v, re.IGNORECASE):
                    sample_ids.add(sm.upper())
        elif kl == "!sample_organism_ch1":
            for v in vals:
                if v:
                    organisms.add(v)
        elif kl in ("!sample_extract_protocol_ch1", "!sample_treatment_protocol_ch1", "!sample_source_name_ch1"):
            for v in vals:
                if v and v not in extract_protocols:
                    extract_protocols.append(v)
        elif kl in ("!series_supplementary_file", "!sample_supplementary_file"):
            for v in vals:
                if v and v.upper() != "NONE" and v not in supp_files:
                    supp_files.append(v)
        elif kl == "!sample_characteristics_ch1":
            for v in vals:
                if ":" in v:
                    ck, cv = v.split(":", 1)
                    ck_clean = ck.strip()
                    ck_norm = _norm_key(ck_clean)
                    cv_clean = cv.strip()
                    if ck_clean:
                        char_keys.add(ck_clean)
                    if DONOR_KEY_RE.search(ck_norm) and cv_clean and cv_clean.lower() not in ("na", "n/a", "none", "unknown"):
                        donor_tokens.add(cv_clean)
                    if RESPONSE_KEY_RE.search(ck_norm) and cv_clean and cv_clean.lower() not in ("na", "n/a", "none", "unknown"):
                        response_values_found = True
                    if TIMEPOINT_KEY_RE.search(ck_norm) and cv_clean:
                        timepoint_values.add(cv_clean)
                else:
                    if RESPONSE_KEY_RE.search(_norm_key(v)):
                        response_values_found = True
        elif kl == "!sample_title":
            for v in vals:
                # Fallback heuristic for donor IDs in sample titles like "Psoriasis07_W28" or "Patient_01_BL"
                dm = re.search(r"\b((?:Psoriasis|Patient|Donor|Subject|Control|Healthy|AA|P)\s*[_-]?\d{1,3})\b", v, re.IGNORECASE)
                if dm:
                    donor_tokens.add(dm.group(1).upper())
                tm = re.search(r"\b((?:Week|Wk|W|Day|D|Month|M|Visit|V)\s*[_-]?\d+|Baseline|BL|PreTx|PostTx)\b", v, re.IGNORECASE)
                if tm:
                    timepoint_values.add(tm.group(1))

    has_donor_pairing = bool(donor_tokens) or any(DONOR_KEY_RE.search(_norm_key(k)) for k in char_keys)
    has_clinical_response = response_values_found or any(RESPONSE_KEY_RE.search(_norm_key(k)) for k in char_keys)
    has_timepoint = bool(timepoint_values) or any(TIMEPOINT_KEY_RE.search(_norm_key(k)) for k in char_keys)

    protocol_combined = "\n".join(
        [series_title, *series_summary[:4], *overall_design[:4], *extract_protocols[:12]]
    ).strip()

    return {
        "series_title": series_title,
        "organisms": sorted(organisms),
        "platforms": sorted(platforms),
        "n_samples": len(sample_ids),
        "characteristics_keys": sorted(char_keys),
        "has_donor_pairing_field": has_donor_pairing,
        "has_clinical_response_field": has_clinical_response,
        "has_timepoint_field": has_timepoint,
        "estimated_n_donors": len(donor_tokens) if donor_tokens else None,
        "timepoints_observed": sorted(timepoint_values)[:20],
        "supplementary_files_count": len(supp_files),
        "supplementary_files_sample": supp_files[:10],
        "protocol_text_excerpt": protocol_combined[:2500],
    }


def fetch_geo_soft_header(accession: str, timeout: int = 20) -> tuple[str | None, str | None]:
    """Fetch lightweight GEO Series + GSM brief SOFT text from NCBI without downloading raw counts."""
    acc = accession.strip().upper()
    if not re.fullmatch(r"GSE\d+", acc):
        return None, f"Unsupported GEO accession format: `{accession}`"
    url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={acc}&targ=all&form=text&view=brief"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "AbductiveDiscoveryCritic/1.8 (blinded-feasibility-probe)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        return raw, None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return None, f"GEO network fetch unavailable ({exc}); supply --soft-file or local matrix for offline probe."


def _open_text_maybe_gz(path: Path) -> io.TextIOBase:
    if path.suffix.lower() == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open("rt", encoding="utf-8", errors="replace")


def _probe_delimited_stream(
    fh: io.TextIOBase,
    target_genes: Sequence[str],
    min_gene_detection_pct: float = 10.0,
    source_label: str = "stream",
) -> dict[str, Any]:
    """
    Strictly group-blind pooled marginal detection probe for TSV/CSV/GEO series matrix streams.
    Computes ONLY overall non-zero sample detection % and pooled median expression (never group deltas).
    """
    wanted = {g.strip().upper(): g.strip() for g in target_genes if str(g).strip()}
    found_stats: dict[str, dict[str, Any]] = {}
    n_cols = 0
    total_rows = 0

    header_line = None
    for line in fh:
        s = line.strip()
        if not s or s.startswith("!") or s.startswith("#"):
            continue
        header_line = s
        break
    if header_line is None:
        return {"format": "delimited_table", "matrix_file": source_label, "error": "Empty expression matrix file.", "n_samples_in_matrix": 0}

    delim = "\t" if header_line.count("\t") >= header_line.count(",") else ","
    header_cells = next(csv.reader([header_line], delimiter=delim))
    n_cols = max(0, len(header_cells) - 1)

    reader = csv.reader(fh, delimiter=delim)
    for row in reader:
        if not row:
            continue
        first = row[0].strip().strip('"')
        if not first or first.startswith("!"):
            continue
        total_rows += 1
        gu = first.upper()
        if gu not in wanted:
            continue
        vals: list[float] = []
        nonzero = 0
        for cell in row[1:]:
            c = cell.strip().strip('"')
            if not c or c.upper() in ("NA", "NAN", "NULL"):
                continue
            try:
                v = float(c)
            except ValueError:
                continue
            vals.append(v)
            if v > 0.0:
                nonzero += 1
        denom = len(vals) if vals else n_cols
        pct_det = round((100.0 * nonzero / denom), 2) if denom > 0 else 0.0
        vals_sorted = sorted(vals)
        med = round(vals_sorted[len(vals_sorted) // 2], 4) if vals_sorted else 0.0
        found_stats[wanted[gu]] = {
            "n_samples_measured": denom,
            "n_samples_nonzero": nonzero,
            "pct_detected_pooled": pct_det,
            "pooled_median": med,
            "passes_detection_floor": pct_det >= min_gene_detection_pct,
        }

    missing_genes = [orig for orig in wanted.values() if orig not in found_stats]
    sparse_genes = [g for g, st in found_stats.items() if not st["passes_detection_floor"]]
    return {
        "format": "delimited_table",
        "matrix_file": source_label,
        "n_features_total": total_rows,
        "n_samples_in_matrix": n_cols,
        "min_gene_detection_pct": min_gene_detection_pct,
        "pooled_gene_detection": found_stats,
        "missing_genes": sorted(missing_genes),
        "sparse_genes": sorted(sparse_genes),
    }


def _probe_delimited_table(
    matrix_path: Path,
    target_genes: Sequence[str],
    min_gene_detection_pct: float = 10.0,
) -> dict[str, Any]:
    with _open_text_maybe_gz(matrix_path) as fh:
        return _probe_delimited_stream(
            fh,
            target_genes=target_genes,
            min_gene_detection_pct=min_gene_detection_pct,
            source_label=matrix_path.name,
        )


def parse_tar_member_headers(prefix_bytes: bytes) -> list[dict[str, Any]]:
    """
    Parse leading 512-byte POSIX/USTAR tar member headers from a small HTTP Range prefix
    (e.g., 64 KB) without downloading multi-gigabyte GEO RAW.tar archives.
    """
    members: list[dict[str, Any]] = []
    offset = 0
    total = len(prefix_bytes)
    while offset + 512 <= total:
        block = prefix_bytes[offset : offset + 512]
        if block == b"\x00" * 512:
            break
        raw_name = block[0:100].split(b"\x00", 1)[0].decode("utf-8", errors="replace").strip()
        raw_size = block[124:136].split(b"\x00", 1)[0].decode("ascii", errors="replace").strip()
        if not raw_name:
            break
        try:
            size = int(raw_size, 8) if raw_size else 0
        except ValueError:
            break
        members.append({"name": raw_name, "size_bytes": size})
        blocks_for_data = (size + 511) // 512
        offset += 512 * (1 + blocks_for_data)
    return members


def _normalize_geo_url(url: str) -> str:
    u = url.strip()
    if u.lower().startswith("ftp://ftp.ncbi.nlm.nih.gov/"):
        return "https://ftp.ncbi.nlm.nih.gov/" + u[len("ftp://ftp.ncbi.nlm.nih.gov/"):]
    return u


def peek_remote_geo_supplementary(
    supp_urls: Sequence[str],
    target_genes: Sequence[str],
    min_gene_detection_pct: float = 10.0,
    max_stream_bytes: int = 4_000_000,
    timeout: int = 15,
) -> dict[str, Any]:
    """
    Lightweight remote peek into GEO supplementary files without downloading multi-GB archives:
      - Runs HTTP HEAD to check `Content-Length`.
      - Small tabular/feature files (<= max_stream_bytes): streams in-memory and runs strictly
        group-blind pooled gene presence/detection check.
      - Large `.tar` archives (> max_stream_bytes): fetches ONLY `Range: bytes=0-65535` (64 KB)
        to preview leading tar member filenames (confirming 10x triplets vs .h5 vs .CEL).
    """
    headers = {"User-Agent": "AbductiveDiscoveryCritic/1.8 (blinded-remote-peek)"}
    inspected: list[dict[str, Any]] = []
    best_matrix_probe: dict[str, Any] | None = None

    for raw_url in list(supp_urls)[:5]:
        url = _normalize_geo_url(raw_url)
        if not url.lower().startswith("https://"):
            continue
        fname = url.rsplit("/", 1)[-1]
        entry: dict[str, Any] = {"url": url, "file": fname, "mode": "skipped"}

        # 1. HTTP HEAD for size check
        content_len: int | None = None
        try:
            head_req = urllib.request.Request(url, method="HEAD", headers=headers)
            with urllib.request.urlopen(head_req, timeout=timeout) as hresp:
                cl = hresp.headers.get("Content-Length")
                if cl and cl.isdigit():
                    content_len = int(cl)
        except Exception as exc:
            entry["head_error"] = str(exc)
            inspected.append(entry)
            continue

        entry["size_bytes"] = content_len
        fl = fname.lower()

        # 2. Large .tar archive -> 64 KB HTTP Range peek for member filenames only
        if fl.endswith(".tar") and (content_len is None or content_len > max_stream_bytes):
            try:
                rng_req = urllib.request.Request(url, headers={**headers, "Range": "bytes=0-65535"})
                with urllib.request.urlopen(rng_req, timeout=timeout) as rresp:
                    prefix = rresp.read(65536)
                members = parse_tar_member_headers(prefix)
                entry["mode"] = "http_range_64kb_tar_preview"
                entry["member_preview"] = members[:15]
            except Exception as exc:
                entry["range_error"] = str(exc)
            inspected.append(entry)
            continue

        # 3. Small tabular/feature file -> bounded in-memory pooled gene check
        is_small_table = (
            content_len is not None
            and content_len <= max_stream_bytes
            and any(fl.endswith(ext) for ext in (".tsv", ".csv", ".txt", ".tsv.gz", ".csv.gz", ".txt.gz"))
            and not fl.endswith(".tar.gz")
        )
        if is_small_table and target_genes:
            try:
                get_req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(get_req, timeout=timeout) as gresp:
                    raw_bytes = gresp.read(max_stream_bytes + 1)
                if len(raw_bytes) <= max_stream_bytes:
                    text = gzip.decompress(raw_bytes).decode("utf-8", errors="replace") if fl.endswith(".gz") else raw_bytes.decode("utf-8", errors="replace")
                    if "features" in fl or "genes" in fl:
                        # Feature-list only: check exact gene symbol presence
                        present_syms = set()
                        for ln in text.splitlines():
                            parts = ln.strip().split("\t")
                            for p in parts[:2]:
                                if p.strip():
                                    present_syms.add(p.strip().upper())
                        wanted = [g.strip() for g in target_genes if str(g).strip()]
                        missing = [g for g in wanted if g.upper() not in present_syms]
                        entry["mode"] = "in_memory_feature_list_check"
                        entry["n_features_total"] = len(present_syms)
                        entry["missing_genes"] = sorted(missing)
                    else:
                        probe_res = _probe_delimited_stream(
                            io.StringIO(text),
                            target_genes=target_genes,
                            min_gene_detection_pct=min_gene_detection_pct,
                            source_label=fname,
                        )
                        entry["mode"] = "in_memory_pooled_table_probe"
                        entry["missing_genes"] = probe_res.get("missing_genes", [])
                        entry["sparse_genes"] = probe_res.get("sparse_genes", [])
                        if best_matrix_probe is None and probe_res.get("n_samples_in_matrix", 0) > 0:
                            best_matrix_probe = probe_res
            except Exception as exc:
                entry["stream_error"] = str(exc)
        inspected.append(entry)

    return {"inspected_files": inspected, "remote_matrix_probe": best_matrix_probe}


def _probe_10x_directory(
    mtx_dir: Path,
    target_genes: Sequence[str],
    lineage_gates: dict[str, Sequence[str]] | None = None,
    min_compartment_cells: int = 50,
    min_gene_detection_pct: float = 1.0,
) -> dict[str, Any]:
    """
    Strictly group-blind pooled marginal probe for a 10x Genomics triplet directory
    (matrix.mtx[.gz], features/genes.tsv[.gz], barcodes.tsv[.gz]).
    """
    mtx_candidates = list(mtx_dir.glob("*matrix*.mtx*"))
    feat_candidates = list(mtx_dir.glob("*features*.tsv*")) + list(mtx_dir.glob("*genes*.tsv*"))
    bc_candidates = list(mtx_dir.glob("*barcodes*.tsv*"))
    if not (mtx_candidates and feat_candidates and bc_candidates):
        return {"format": "10x_triplet", "error": f"Incomplete 10x triplet in {mtx_dir}"}

    genes: list[str] = []
    with _open_text_maybe_gz(feat_candidates[0]) as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if parts:
                sym = parts[1].strip() if len(parts) >= 2 and parts[1].strip() else parts[0].strip()
                genes.append(sym.upper())

    n_barcodes = 0
    with _open_text_maybe_gz(bc_candidates[0]) as fh:
        for line in fh:
            if line.strip():
                n_barcodes += 1

    wanted_upper = {g.strip().upper(): g.strip() for g in target_genes if str(g).strip()}
    gate_genes_upper: dict[str, set[str]] = {}
    if lineage_gates:
        for comp, markers in lineage_gates.items():
            gate_genes_upper[comp] = {m.strip().upper() for m in markers if str(m).strip()}

    wanted_idx: dict[int, str] = {}
    gate_idx: dict[str, set[int]] = {comp: set() for comp in gate_genes_upper}
    for idx, sym in enumerate(genes, start=1):  # MatrixMarket is 1-indexed
        if sym in wanted_upper and idx not in wanted_idx:
            wanted_idx[idx] = wanted_upper[sym]
        for comp, gset in gate_genes_upper.items():
            if sym in gset:
                gate_idx[comp].add(idx)

    gene_nonzero_cells: dict[str, int] = {orig: 0 for orig in wanted_upper.values()}
    comp_cell_hits: dict[str, set[int]] = {comp: set() for comp in gate_genes_upper}
    cell_umis: dict[int, float] = {}

    with _open_text_maybe_gz(mtx_candidates[0]) as fh:
        header_seen = False
        for line in fh:
            s = line.strip()
            if not s or s.startswith("%"):
                continue
            if not header_seen:
                header_seen = True
                continue
            parts = s.split()
            if len(parts) < 3:
                continue
            row_i = int(parts[0])
            col_j = int(parts[1])
            val = float(parts[2])
            if val <= 0:
                continue
            cell_umis[col_j] = cell_umis.get(col_j, 0.0) + val
            if row_i in wanted_idx:
                gene_nonzero_cells[wanted_idx[row_i]] += 1
            for comp, rset in gate_idx.items():
                if row_i in rset:
                    comp_cell_hits[comp].add(col_j)

    n_cells_active = max(n_barcodes, len(cell_umis))
    qc_cells = sum(1 for u in cell_umis.values() if u >= 500)
    pooled_gene_detection: dict[str, dict[str, Any]] = {}
    genes_present_set = set(genes)
    missing_genes: list[str] = []
    sparse_genes: list[str] = []
    for gu, orig in wanted_upper.items():
        if gu not in genes_present_set:
            missing_genes.append(orig)
            continue
        nz = gene_nonzero_cells.get(orig, 0)
        pct = round(100.0 * nz / n_cells_active, 3) if n_cells_active > 0 else 0.0
        passes = pct >= min_gene_detection_pct
        pooled_gene_detection[orig] = {
            "n_cells_nonzero": nz,
            "n_cells_total": n_cells_active,
            "pct_detected_pooled": pct,
            "passes_detection_floor": passes,
        }
        if not passes:
            sparse_genes.append(orig)

    compartment_counts: dict[str, dict[str, Any]] = {}
    failed_compartments: list[str] = []
    for comp, cells in comp_cell_hits.items():
        cnt = len(cells)
        passes = cnt >= min_compartment_cells
        compartment_counts[comp] = {
            "pooled_positive_cells": cnt,
            "min_compartment_cells": min_compartment_cells,
            "passes_capture_floor": passes,
        }
        if not passes:
            failed_compartments.append(comp)

    return {
        "format": "10x_triplet",
        "matrix_dir": mtx_dir.name,
        "n_features_total": len(genes),
        "n_cells_total": n_cells_active,
        "n_cells_umi_ge_500": qc_cells,
        "min_gene_detection_pct": min_gene_detection_pct,
        "pooled_gene_detection": pooled_gene_detection,
        "missing_genes": sorted(missing_genes),
        "sparse_genes": sorted(sparse_genes),
        "compartment_capture": compartment_counts,
        "failed_compartments": sorted(failed_compartments),
    }


def probe_pooled_expression_matrix(
    matrix_path: Path,
    target_genes: Sequence[str],
    lineage_gates: dict[str, Sequence[str]] | None = None,
    min_compartment_cells: int = 50,
    min_gene_detection_pct: float = 10.0,
) -> dict[str, Any]:
    """Dispatch pooled (group-blind) expression matrix probing to 10x directory or delimited table parser."""
    if matrix_path.is_dir():
        return _probe_10x_directory(
            matrix_path,
            target_genes=target_genes,
            lineage_gates=lineage_gates,
            min_compartment_cells=min_compartment_cells,
            min_gene_detection_pct=min_gene_detection_pct,
        )
    return _probe_delimited_table(
        matrix_path,
        target_genes=target_genes,
        min_gene_detection_pct=min_gene_detection_pct,
    )


def probe_geo_candidate(
    accession: str,
    target_genes: Sequence[str] = (),
    soft_text: str | None = None,
    soft_file: Path | None = None,
    matrix_path: Path | None = None,
    lineage_gates: dict[str, Sequence[str]] | None = None,
    require_donor_pairing: bool = False,
    require_clinical_response: bool = False,
    require_timepoint: bool = False,
    min_donors: int = 5,
    min_samples: int = 6,
    min_compartment_cells: int = 50,
    min_gene_detection_pct: float = 10.0,
    fetch_live: bool = True,
    remote_peek: bool = False,
    gotchas_path: Path | None = None,
) -> dict[str, Any]:
    """Run blinded pre-lock feasibility checks on a GEO/ArrayExpress transcriptomic candidate."""
    acc = accession.strip().upper()
    fetch_note = None
    if soft_text is None and soft_file is not None and soft_file.exists():
        with _open_text_maybe_gz(soft_file) as fh:
            soft_text = fh.read()
    elif soft_text is None and fetch_live and acc.startswith("GSE"):
        soft_text, fetch_note = fetch_geo_soft_header(acc)

    metadata: dict[str, Any] = parse_geo_soft_metadata(soft_text) if soft_text else {}
    hazards = match_protocol_hazards(
        metadata.get("protocol_text_excerpt", ""),
        gotchas_path=gotchas_path,
        target_genes=target_genes,
    )
    matrix_probe = (
        probe_pooled_expression_matrix(
            matrix_path,
            target_genes=target_genes,
            lineage_gates=lineage_gates,
            min_compartment_cells=min_compartment_cells,
            min_gene_detection_pct=min_gene_detection_pct,
        )
        if matrix_path is not None and matrix_path.exists()
        else None
    )
    remote_peek_info = None
    if matrix_probe is None and remote_peek and fetch_live and metadata.get("supplementary_files_sample"):
        remote_peek_info = peek_remote_geo_supplementary(
            metadata["supplementary_files_sample"],
            target_genes=target_genes,
            min_gene_detection_pct=min_gene_detection_pct,
        )
        if remote_peek_info.get("remote_matrix_probe"):
            matrix_probe = remote_peek_info["remote_matrix_probe"]

    reasons: list[str] = []
    verdict = "FEASIBLE"

    # 1. Blocking compartment / protocol hazards
    blocking_hazards = [h for h in hazards if h["severity"] == "BLOCKING"]
    if blocking_hazards:
        verdict = "COMPARTMENT_BLIND"
        reasons.extend(f"Blocking assay hazard `{h['gotcha_id']}`: {h['title']}" for h in blocking_hazards)

    if matrix_probe and matrix_probe.get("failed_compartments"):
        verdict = "COMPARTMENT_BLIND"
        reasons.append(
            f"Compartment capture floor (<{min_compartment_cells} cells) failed for: {', '.join(matrix_probe['failed_compartments'])}"
        )

    # 2. Required clinical/pairing metadata presence
    if metadata:
        if require_donor_pairing and not metadata.get("has_donor_pairing_field"):
            if verdict == "FEASIBLE":
                verdict = "METADATA_MISSING"
            reasons.append("Required donor/patient pairing metadata field absent from GSM characteristics/titles.")
        if require_clinical_response and not metadata.get("has_clinical_response_field"):
            if verdict == "FEASIBLE":
                verdict = "METADATA_MISSING"
            reasons.append("Required clinical response metadata (PASI/SALT/responder) absent from GSM characteristics.")
        if require_timepoint and not metadata.get("has_timepoint_field"):
            if verdict == "FEASIBLE":
                verdict = "METADATA_MISSING"
            reasons.append("Required longitudinal timepoint metadata absent from GSM characteristics.")

        # 3. Sample / donor power floors
        n_samples = metadata.get("n_samples", 0)
        est_donors = metadata.get("estimated_n_donors")
        if n_samples and n_samples < min_samples:
            if verdict == "FEASIBLE":
                verdict = "UNDERPOWERED_OR_SPARSE"
            reasons.append(f"Sample count ({n_samples}) below minimum floor ({min_samples}).")
        if est_donors is not None and est_donors < min_donors:
            if verdict == "FEASIBLE":
                verdict = "UNDERPOWERED_OR_SPARSE"
            reasons.append(f"Estimated donor count ({est_donors}) below minimum donor floor ({min_donors}).")

    # 4. Pooled gene detection / missingness floor
    if matrix_probe and target_genes:
        n_targets = len({g.strip().upper() for g in target_genes if str(g).strip()})
        n_bad = len(matrix_probe.get("missing_genes", [])) + len(matrix_probe.get("sparse_genes", []))
        if n_targets > 0 and (n_bad / n_targets) >= 0.5:
            if verdict == "FEASIBLE":
                verdict = "UNDERPOWERED_OR_SPARSE"
            reasons.append(
                f"Pooled target sparsity failure: {n_bad}/{n_targets} target genes missing or below {min_gene_detection_pct}% pooled detection "
                f"(missing={matrix_probe.get('missing_genes', [])}, sparse={matrix_probe.get('sparse_genes', [])})."
            )

    if verdict == "FEASIBLE" and matrix_probe is None:
        verdict = "METADATA_ONLY_UNPROBED_MATRIX"
        if not metadata and fetch_note:
            verdict = "METADATA_MISSING"
            reasons.append(fetch_note)

    return {
        "accession": acc,
        "modality": "geo_transcriptomics",
        "verdict": verdict,
        "feasible_for_lock": verdict in ("FEASIBLE", "METADATA_ONLY_UNPROBED_MATRIX"),
        "reasons": reasons,
        "fetch_note": fetch_note,
        "metadata": metadata,
        "protocol_hazards": hazards,
        "pooled_matrix_probe": matrix_probe,
        "remote_supplementary_peek": remote_peek_info,
    }


def probe_database_candidate(
    accession_or_source: str,
    target_ids: Sequence[str],
    artifact1_identifiers: Sequence[str] | None = None,
    verified_record_count: int = 1,
    notes: str = "",
) -> dict[str, Any]:
    """Feasibility & orthogonality check for non-GEO sieves (Open Targets, HPA, GTEx, gnomAD, ChEMBL, AlphaFold)."""
    src = accession_or_source.strip()
    a1_norm = {s.strip().upper() for s in (artifact1_identifiers or []) if str(s).strip()}
    overlaps = [tid for tid in target_ids if str(tid).strip().upper() in a1_norm]
    reasons: list[str] = []
    if not src or not target_ids or verified_record_count <= 0:
        verdict = "INFEASIBLE"
        reasons.append("Missing target identifiers or zero retrievable records in target database/portal.")
    else:
        verdict = "FEASIBLE"
        if overlaps:
            reasons.append(f"Note: target ID(s) {overlaps} also appeared in Artifact 1; confirm orthogonal modality.")

    return {
        "accession": src,
        "modality": "database_or_structural",
        "target_ids": list(target_ids),
        "verified_record_count": int(verified_record_count),
        "verdict": verdict,
        "feasible_for_lock": verdict == "FEASIBLE",
        "reasons": reasons,
        "notes": notes,
    }


def build_feasibility_probe_report(
    candidates: list[dict[str, Any]],
    study: str | None = None,
    round_num: int = 1,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Assemble and optionally write `test1_feasibility_probe.json`."""
    feasible_accs = [c["accession"] for c in candidates if c.get("feasible_for_lock") is True]
    infeasible_accs = [c["accession"] for c in candidates if c.get("feasible_for_lock") is not True]
    overall = "FEASIBLE" if feasible_accs else "INFEASIBLE_RECOMMEND_PARK"

    report = {
        "schema_version": "1.8",
        "study": study,
        "round": int(round_num),
        "blinded_no_contrast_computed": True,
        "probe_script_sha256": _script_sha256(),
        "overall_status": overall,
        "feasible_accessions": feasible_accs,
        "infeasible_accessions": infeasible_accs,
        "candidates": candidates,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def _parse_lineage_gates(raw_gates: list[str] | None) -> dict[str, list[str]]:
    gates: dict[str, list[str]] = {}
    for item in raw_gates or []:
        if ":" not in item:
            continue
        comp, genes_csv = item.split(":", 1)
        glist = [g.strip() for g in genes_csv.split(",") if g.strip()]
        if comp.strip() and glist:
            gates[comp.strip()] = glist
    return gates


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Blinded pre-lock dataset feasibility probe (zero outcome/contrast computation)."
    )
    parser.add_argument("--modality", choices=("geo_transcriptomics", "database_or_structural"), default="geo_transcriptomics")
    parser.add_argument("--accession", action="append", required=True, help="GEO accession (GSE...) or database source name.")
    parser.add_argument("--soft-file", type=Path, default=None, help="Optional local GEO SOFT or series_matrix file.")
    parser.add_argument("--matrix-file", type=Path, default=None, help="Optional local TSV/CSV/GZ table or 10x directory.")
    parser.add_argument("--genes", type=str, default="", help="Comma-separated target gene symbols or entity IDs.")
    parser.add_argument("--lineage-gate", action="append", default=[], help="Compartment gate spec `Name:GENE1,GENE2` (repeatable).")
    parser.add_argument("--require-pairing", action="store_true", help="Require donor/patient pairing metadata in GSM characteristics.")
    parser.add_argument("--require-response-metadata", action="store_true", help="Require clinical response/severity metadata in GSM characteristics.")
    parser.add_argument("--require-timepoint", action="store_true", help="Require longitudinal timepoint metadata.")
    parser.add_argument("--min-donors", type=int, default=5, help="Minimum estimated donor count (default: 5).")
    parser.add_argument("--min-samples", type=int, default=6, help="Minimum sample count (default: 6).")
    parser.add_argument("--min-compartment-cells", type=int, default=50, help="Minimum pooled cells passing lineage gate (default: 50).")
    parser.add_argument("--min-detection-pct", type=float, default=10.0, help="Minimum pooled gene non-zero detection % (default: 10.0).")
    parser.add_argument("--verified-records", type=int, default=1, help="Verified record count for database_or_structural mode.")
    parser.add_argument("--no-network", action="store_true", help="Disable live NCBI GEO HTTPS fetch (offline/local mode).")
    parser.add_argument("--remote-peek", action="store_true", help="Run bounded HTTP HEAD / 64 KB Range tar preview & <=4 MB in-memory gene/table peek on GEO supplementary URLs.")
    parser.add_argument("--study", type=str, default=None, help="Study slug.")
    parser.add_argument("--round-num", type=int, default=1, help="Round number.")
    parser.add_argument("--out", type=Path, default=None, help="Output path for test1_feasibility_probe.json.")
    args = parser.parse_args(argv)

    genes = [g.strip() for g in args.genes.split(",") if g.strip()]
    gates = _parse_lineage_gates(args.lineage_gate)
    candidates: list[dict[str, Any]] = []

    for acc in args.accession:
        if args.modality == "database_or_structural":
            candidates.append(
                probe_database_candidate(
                    accession_or_source=acc,
                    target_ids=genes or [acc],
                    verified_record_count=args.verified_records,
                )
            )
        else:
            candidates.append(
                probe_geo_candidate(
                    accession=acc,
                    target_genes=genes,
                    soft_file=args.soft_file,
                    matrix_path=args.matrix_file,
                    lineage_gates=gates or None,
                    require_donor_pairing=args.require_pairing,
                    require_clinical_response=args.require_response_metadata,
                    require_timepoint=args.require_timepoint,
                    min_donors=args.min_donors,
                    min_samples=args.min_samples,
                    min_compartment_cells=args.min_compartment_cells,
                    min_gene_detection_pct=args.min_detection_pct,
                    fetch_live=not args.no_network,
                    remote_peek=args.remote_peek,
                )
            )

    rep = build_feasibility_probe_report(candidates, study=args.study, round_num=args.round_num, out_path=args.out)
    print(json.dumps(rep, indent=2))
    return 0 if rep["overall_status"] == "FEASIBLE" else 2


if __name__ == "__main__":
    sys.exit(main())
