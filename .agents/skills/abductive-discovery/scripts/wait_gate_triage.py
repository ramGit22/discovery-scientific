#!/usr/bin/env python3
"""
Zero-LLM-Token Automated Pre-Gate Triage Card for Abductive Discovery Critic v1.8.

Generates a concise 1-page `<round_dir>/wait_gate_triage.md` (and `.json`) right
before Human Wait Gate #2 and Wait Gate #3 so the human reviewer can spot subtle
biological/LLM blind spots in ~60 seconds without auto-killing real discoveries:

  1. Biophysics Sensitivity Roll-up: Runs `biophysics_check*.py` and reports
     `ROBUST`, `KNIFE_EDGE`, `IMPOSSIBLE`, or `UNSWEPT` across 0.1x-10x sweeps.
  2. Species / Petri-Dish Alert (PubMed MeSH Cross-Check): Batched NCBI E-utilities
     MeSH lookup flagging human-tissue claims backed only by Mice/Rats or In Vitro papers.
  3. Specific Cell-Type Expression Check (HPA Single-Cell nTPM): Checks Human Protein
     Atlas single-cell expression across human cell types (flagging 0 healthy baseline
     as an inducible-check advisory, NEVER auto-pruning Unmeasured White Space).
  4. "Is This Really New?" Meter (PubMed Co-Citation Density): Counts published
     `(Disease AND Mediator/Gene)` co-citations (`0-5` = White Space vs `>250` = Canonical Hub).

Pure Python 3.12 standard library (zero external dependencies; graceful offline fallback).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Sequence

USER_AGENT = "AbductiveDiscoveryCritic/1.8 (wait-gate-triage)"

RODENT_OR_ANIMAL_MESH = frozenset({"mice", "rats", "animals", "disease models, animal", "mice, inbred c57bl", "mice, inbred balb c", "mice, knockout"})
IN_VITRO_MESH = frozenset({"cells, cultured", "cell line", "cell line, tumor", "in vitro techniques", "organoids", "primary cell culture"})


def _http_get_text(url: str, timeout: int = 15) -> tuple[str | None, str | None]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace"), None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return None, str(exc)


def _read_json_safe(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 1. Biophysics 0.1x-10x Sensitivity Roll-Up
# ---------------------------------------------------------------------------

def inspect_biophysics_scripts(round_dir: Path) -> list[dict[str, Any]]:
    """Run all `biophysics_check*.py` scripts in `round_dir` and extract sensitivity classifications."""
    results: list[dict[str, Any]] = []
    for sp in sorted(round_dir.glob("biophysics_check*.py")):
        src = sp.read_text(encoding="utf-8", errors="replace")
        has_free = bool(re.search(r"FREE[\s_]+PARAMETER", src, re.IGNORECASE))
        try:
            proc = subprocess.run(
                [sys.executable, str(sp)],
                capture_output=True,
                text=True,
                timeout=12,
                cwd=str(round_dir),
            )
            out = (proc.stdout or "") + "\n" + (proc.stderr or "")
            rc = proc.returncode
        except Exception as exc:
            out = str(exc)
            rc = -1
        has_free = has_free or bool(re.search(r"FREE[\s_]+PARAMETER", out, re.IGNORECASE))
        m_sens = re.search(r"SENSITIVITY\s*:\s*(ROBUST|KNIFE_EDGE|IMPOSSIBLE)\b", out, re.IGNORECASE)
        if rc != 0:
            label = "EXECUTION_FAILED"
        elif m_sens:
            label = m_sens.group(1).upper()
        elif has_free:
            label = "UNSWEPT_FREE_PARAMETERS"
        else:
            label = "DETERMINISTIC_OK"
        results.append(
            {
                "script": sp.name,
                "exit_code": rc,
                "uses_free_parameters": has_free,
                "sensitivity_label": label,
                "stdout_excerpt": out.strip()[:300],
            }
        )
    return results


# ---------------------------------------------------------------------------
# 2. PubMed MeSH Species / In-Vitro Context Cross-Check
# ---------------------------------------------------------------------------

def extract_round_pmids(round_dir: Path, max_pmids: int = 25) -> list[dict[str, str]]:
    """Collect unique cited PMIDs from `citations.json`, `artifact_1.manifest.json`, and `audit_turn1.md`."""
    seen: dict[str, str] = {}
    cit_data = _read_json_safe(round_dir / "citations.json")
    if cit_data and isinstance(cit_data.get("citations"), list):
        for entry in cit_data["citations"]:
            if not isinstance(entry, dict):
                continue
            cid = str(entry.get("id", ""))
            m = re.search(r"\b(?:PMID\s*:?\s*)?(\d{6,9})\b", cid, re.IGNORECASE)
            if m and "nct" not in cid.lower() and "pmc" not in cid.lower() and "gse" not in cid.lower():
                seen.setdefault(m.group(1), str(entry.get("exact_title", ""))[:100])

    a1_man = _read_json_safe(round_dir / "artifact_1.manifest.json")
    if a1_man and isinstance(a1_man.get("sources"), list):
        for s in a1_man["sources"]:
            if isinstance(s, dict):
                ident = str(s.get("identifier", ""))
                m = re.search(r"\bPMID\s*:?\s*(\d{6,9})\b", ident, re.IGNORECASE)
                if m:
                    seen.setdefault(m.group(1), str(s.get("verbatim_quote", ""))[:100])

    for fname in ("audit_turn1.md", "artifact_1.md"):
        p = round_dir / fname
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"\bPMID\s*:?\s*(\d{6,9})\b", txt, re.IGNORECASE):
                seen.setdefault(m.group(1), "")

    return [{"pmid": k, "title_hint": v} for k, v in list(seen.items())[:max_pmids]]


def parse_pubmed_mesh_xml(xml_text: str) -> dict[str, list[str]]:
    """Parse batched NCBI PubMed EFetch XML into `{pmid: [MeSH DescriptorName, ...]}`."""
    out: dict[str, list[str]] = {}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out
    for art in root.findall(".//PubmedArticle"):
        pmid_el = art.find(".//MedlineCitation/PMID")
        if pmid_el is None or not (pmid_el.text or "").strip():
            continue
        pmid = pmid_el.text.strip()
        terms: list[str] = []
        for desc in art.findall(".//MeshHeadingList/MeshHeading/DescriptorName"):
            if desc.text and desc.text.strip():
                terms.append(desc.text.strip())
        out[pmid] = terms
    return out


def classify_mesh_context(mesh_terms: Sequence[str]) -> dict[str, Any]:
    """Classify a paper's biological system strictly from its official PubMed MeSH headings."""
    low = {t.strip().lower() for t in mesh_terms if str(t).strip()}
    if not low:
        return {
            "context_class": "no_mesh_indexed",
            "advisory_flag": False,
            "note": "No MeSH headings indexed yet (e.g., very recent PubMed record or preprint).",
        }
    has_human = "humans" in low
    has_animal = bool(low.intersection(RODENT_OR_ANIMAL_MESH))
    has_in_vitro = bool(low.intersection(IN_VITRO_MESH))

    if has_human and not (has_animal or has_in_vitro):
        return {"context_class": "human_confirmed", "advisory_flag": False, "note": "MeSH confirms Humans."}
    if has_human and (has_animal or has_in_vitro):
        return {
            "context_class": "human_plus_preclinical",
            "advisory_flag": False,
            "note": "Mixed Humans + preclinical/in vitro MeSH; verify human-specific figure/cohort.",
        }
    if has_animal and not has_human:
        return {
            "context_class": "rodent_or_animal_only",
            "advisory_flag": True,
            "note": "SPECIES ALERT: Animal/rodent MeSH without Humans tag — verify cross-species extrapolation caveat.",
        }
    if has_in_vitro and not has_human:
        return {
            "context_class": "in_vitro_only",
            "advisory_flag": True,
            "note": "IN VITRO ALERT: Cultured cell/in vitro MeSH without Humans tag — confirm not overstated as in vivo human tissue.",
        }
    return {"context_class": "other_indexed", "advisory_flag": False, "note": "Indexed without explicit organism MeSH."}


def fetch_pubmed_mesh(pmids: Sequence[str], timeout: int = 15) -> tuple[dict[str, list[str]], str | None]:
    clean = [re.sub(r"\D+", "", str(p)) for p in pmids if re.sub(r"\D+", "", str(p))]
    if not clean:
        return {}, None
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={','.join(clean)}&retmode=xml"
    xml_text, err = _http_get_text(url, timeout=timeout)
    if err or not xml_text:
        return {}, f"PubMed MeSH lookup unavailable ({err})"
    return parse_pubmed_mesh_xml(xml_text), None


# ---------------------------------------------------------------------------
# 3. HPA Single-Cell nTPM Lookup
# ---------------------------------------------------------------------------

def parse_hpa_single_cell_json(payload: Any, gene: str) -> dict[str, Any]:
    """Extract top human single-cell nTPM entries from HPA JSON (`<ENSG>.json` or `search_download.php`)."""
    record: dict[str, Any] | None = None
    if isinstance(payload, dict):
        record = payload
    elif isinstance(payload, list):
        for item in payload:
            if isinstance(item, dict) and str(item.get("Gene", "")).strip().upper() == gene.strip().upper():
                record = item
                break
        if record is None and payload and isinstance(payload[0], dict):
            record = payload[0]

    if not record:
        return {"gene": gene, "found": False, "top_cell_types": [], "max_ntpm": 0.0, "zero_healthy_baseline": False, "advisory_note": "Gene not matched in HPA payload."}

    sc_map = record.get("RNA single cell type specific nTPM")
    parsed_pairs: list[tuple[str, float]] = []
    if isinstance(sc_map, dict):
        for ct, val in sc_map.items():
            try:
                parsed_pairs.append((str(ct), float(val)))
            except (TypeError, ValueError):
                continue
    elif isinstance(sc_map, str) and sc_map.strip():
        # Format like "Macrophages: 45.2; Fibroblasts: 12.1"
        for seg in sc_map.split(";"):
            if ":" in seg:
                ct, val = seg.split(":", 1)
                try:
                    parsed_pairs.append((ct.strip(), float(val.strip())))
                except ValueError:
                    continue

    parsed_pairs.sort(key=lambda x: -x[1])
    nonzero = [(ct, round(v, 2)) for ct, v in parsed_pairs if v > 0.0]
    max_ntpm = nonzero[0][1] if nonzero else 0.0
    zero_base = len(parsed_pairs) > 0 and max_ntpm == 0.0
    note = (
        "ZERO HEALTHY BASELINE nTPM: Verify whether target is disease-inducible or rare-compartment restricted (do NOT auto-prune Unmeasured White Space)."
        if zero_base
        else (f"Top healthy HPA single-cell nTPM: {', '.join(f'{ct} ({v})' for ct, v in nonzero[:4])}" if nonzero else "No single-cell nTPM field returned.")
    )
    return {
        "gene": str(record.get("Gene", gene)),
        "ensembl": record.get("Ensembl"),
        "found": True,
        "top_cell_types": [{"cell_type": ct, "ntpm": v} for ct, v in nonzero[:5]],
        "max_ntpm": max_ntpm,
        "zero_healthy_baseline": zero_base,
        "advisory_note": note,
    }


def fetch_hpa_single_cell(gene: str, ensembl_id: str | None = None, timeout: int = 15) -> tuple[dict[str, Any] | None, str | None]:
    if ensembl_id and re.fullmatch(r"ENSG\d+", ensembl_id.strip(), re.IGNORECASE):
        url = f"https://www.proteinatlas.org/{ensembl_id.strip().upper()}.json"
    else:
        q = urllib.parse.quote(gene.strip())
        url = f"https://www.proteinatlas.org/api/search_download.php?search={q}&format=json&columns=g,eg,rnatsm,scml&compress=no"
    raw, err = _http_get_text(url, timeout=timeout)
    if err or not raw:
        return None, f"HPA single-cell lookup unavailable for {gene} ({err})"
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        return None, f"HPA JSON parse error for {gene}: {exc}"
    return parse_hpa_single_cell_json(payload, gene), None


# ---------------------------------------------------------------------------
# 4. PubMed Co-Citation Novelty Density Meter
# ---------------------------------------------------------------------------

def classify_cocitation_density(count: int) -> str:
    if count <= 5:
        return "GENUINE WHITE SPACE (0-5 papers)"
    if count <= 50:
        return "UNDEREXPLORED (6-50 papers)"
    if count <= 250:
        return "MODERATELY STUDIED (51-250 papers)"
    return "CANONICAL HUB (>250 papers — verify novelty/direction)"


def fetch_pubmed_cocitation_count(disease_term: str, target_term: str, timeout: int = 15) -> tuple[int | None, str | None]:
    q = f'("{disease_term.strip()}"[Title/Abstract]) AND ("{target_term.strip()}"[Title/Abstract])'
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&rettype=count&retmode=json&term={urllib.parse.quote(q)}"
    raw, err = _http_get_text(url, timeout=timeout)
    if err or not raw:
        return None, f"PubMed co-citation lookup unavailable ({err})"
    try:
        data = json.loads(raw)
        cnt = int(data["esearchresult"]["count"])
        return cnt, None
    except Exception as exc:
        return None, f"PubMed count parse error: {exc}"


# ---------------------------------------------------------------------------
# Round Context Extraction & Triage Card Generator
# ---------------------------------------------------------------------------

def _extract_disease_topic(round_dir: Path) -> str:
    for fname in ("target_problem.md", "artifact_3_mutation.md"):
        p = round_dir / fname
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"Broad\s+Topic[^\n:]*:\s*(.+)", txt, re.IGNORECASE)
            if m:
                raw = re.sub(r"[`*]", "", m.group(1)).strip()
                # Keep first 3-4 words before punctuation/parentheses for clean PubMed query
                short = re.split(r"[:(\-—/]", raw)[0].strip()
                return " ".join(short.split()[:4]) or raw[:40]
    return ""


def _extract_candidate_genes(round_dir: Path, max_genes: int = 8) -> tuple[list[str], dict[str, str]]:
    """Collect candidate HGNC symbols and optional Ensembl IDs from lockfile & sidecar manifests."""
    genes: list[str] = []
    ens_map: dict[str, str] = {}

    def _add(sym: str) -> None:
        s = sym.strip().upper()
        # Keep plausible HGNC gene symbols (alphanumeric/hyphen, 2-12 chars)
        if re.fullmatch(r"[A-Z][A-Z0-9-]{1,11}", s) and s not in genes:
            genes.append(s)

    lock = _read_json_safe(round_dir / "test1_protocol.lock.json")
    if lock:
        emap = lock.get("ensembl_id_map") or lock.get("locked_panels", {}).get("canonical_ensembl_ids") or {}
        if isinstance(emap, dict):
            for k, v in emap.items():
                ens_map[str(k).strip().upper()] = str(v).strip().upper()
        m1 = lock.get("locked_panels", {}).get("model_1", [])
        if isinstance(m1, list):
            for g in m1:
                _add(str(g))

    for mp in sorted(round_dir.glob("artifact_2b*.manifest.json")):
        d = _read_json_safe(mp)
        if d:
            for g in d.get("leading_hypothesis", {}).get("target_genes_or_nodes", []) or []:
                _add(str(g))

    return genes[:max_genes], ens_map


def generate_wait_gate_triage(
    round_dir: Path,
    out_md: Path | None = None,
    out_json: Path | None = None,
    disease_override: str | None = None,
    fetch_live: bool = True,
    max_genes: int = 6,
) -> dict[str, Any]:
    """Run all 4 deterministic pre-gate checks and emit a concise 1-page Wait Gate Triage Card."""
    round_dir = round_dir.resolve()
    biophys = inspect_biophysics_scripts(round_dir)
    pmids = extract_round_pmids(round_dir)
    disease = (disease_override or _extract_disease_topic(round_dir)).strip()
    genes, ens_map = _extract_candidate_genes(round_dir, max_genes=max_genes)

    mesh_rows: list[dict[str, Any]] = []
    mesh_note: str | None = None
    if fetch_live and pmids:
        mesh_map, mesh_note = fetch_pubmed_mesh([p["pmid"] for p in pmids])
        for p in pmids:
            terms = mesh_map.get(p["pmid"], [])
            cls = classify_mesh_context(terms)
            mesh_rows.append({"pmid": p["pmid"], "title_hint": p["title_hint"], "mesh_sample": terms[:6], **cls})
    elif pmids:
        mesh_note = "Offline mode (--no-network): PubMed MeSH lookup skipped."

    hpa_rows: list[dict[str, Any]] = []
    hpa_notes: list[str] = []
    if fetch_live and genes:
        for g in genes:
            rec, err = fetch_hpa_single_cell(g, ensembl_id=ens_map.get(g))
            if rec:
                hpa_rows.append(rec)
            elif err:
                hpa_notes.append(err)
    elif genes:
        hpa_notes.append("Offline mode (--no-network): HPA single-cell lookup skipped.")

    cocite_rows: list[dict[str, Any]] = []
    cocite_notes: list[str] = []
    if fetch_live and disease and genes:
        for idx, g in enumerate(genes):
            if idx > 0:
                time.sleep(0.35)  # Polite NCBI E-utilities rate limit
            cnt, err = fetch_pubmed_cocitation_count(disease, g)
            if cnt is not None:
                cocite_rows.append(
                    {
                        "disease": disease,
                        "target": g,
                        "pubmed_count": cnt,
                        "novelty_tier": classify_cocitation_density(cnt),
                    }
                )
            elif err:
                cocite_notes.append(err)
    elif genes:
        cocite_notes.append("Offline mode (--no-network) or missing Broad Topic: co-citation lookup skipped.")

    alerts: list[str] = []
    for b in biophys:
        if b["sensitivity_label"] in ("KNIFE_EDGE", "IMPOSSIBLE", "UNSWEPT_FREE_PARAMETERS", "EXECUTION_FAILED"):
            alerts.append(f"Biophysics `{b['script']}`: `{b['sensitivity_label']}`")
    for m in mesh_rows:
        if m.get("advisory_flag"):
            alerts.append(f"PMID:{m['pmid']} `{m['context_class']}` — {m['note']}")
    for h in hpa_rows:
        if h.get("zero_healthy_baseline"):
            alerts.append(f"HPA single-cell `{h['gene']}`: 0 nTPM in healthy baseline (check disease-inducible state)")
    for c in cocite_rows:
        if c["pubmed_count"] > 250:
            alerts.append(f"Co-citation `{c['disease']} + {c['target']}`: {c['pubmed_count']} papers (`CANONICAL HUB`)")

    md_lines = [
        "# WAIT GATE TRIAGE CARD (AUTOMATED 60-SECOND HUMAN CHECKLIST)",
        "",
        "> **Advisory Only (Never Auto-Kills Discoveries):** Generated deterministically via Python + public APIs (zero LLM judgment). Review flagged items below before approving the next gate.",
        "",
        f"- **Round Directory:** `{round_dir}`",
        f"- **Topic Anchor:** `{disease or 'Not parsed'}` | **Target Genes Inspected:** `{genes or ['None']}`",
        f"- **Total Advisory Flags:** `{len(alerts)}`",
        "",
        "## Priority Advisory Flags",
    ]
    if alerts:
        md_lines.extend(f"- {a}" for a in alerts)
    else:
        md_lines.append("- None — zero automated red flags triggered.")
    md_lines.append("")

    md_lines.append("## 1. Biophysics 0.1x–10x Free-Parameter Sensitivity Roll-Up")
    if biophys:
        md_lines.append("| Script | Exit | Uses Free Params | Sensitivity Classification |")
        md_lines.append("| :--- | :---: | :---: | :--- |")
        for b in biophys:
            md_lines.append(f"| `{b['script']}` | `{b['exit_code']}` | `{b['uses_free_parameters']}` | **`{b['sensitivity_label']}`** |")
    else:
        md_lines.append("- No `biophysics_check*.py` script found in this round directory.")
    md_lines.append("")

    md_lines.append("## 2. Species / Petri-Dish Context Check (PubMed MeSH)")
    if mesh_rows:
        md_lines.append("| PMID | System Class | Flag | Note |")
        md_lines.append("| :--- | :--- | :---: | :--- |")
        for m in mesh_rows:
            flag_txt = "ALERT" if m["advisory_flag"] else "OK"
            md_lines.append(f"| `PMID:{m['pmid']}` | `{m['context_class']}` | **{flag_txt}** | {m['note']} |")
    else:
        md_lines.append(f"- {mesh_note or 'No PMIDs found in round artifacts.'}")
    md_lines.append("")

    md_lines.append("## 3. Single-Cell Expression Check (Human Protein Atlas nTPM)")
    if hpa_rows:
        md_lines.append("| Gene | Max Healthy nTPM | Top Cell Types & Advisory Note |")
        md_lines.append("| :--- | :---: | :--- |")
        for h in hpa_rows:
            md_lines.append(f"| `{h['gene']}` | `{h['max_ntpm']}` | {h['advisory_note']} |")
    else:
        md_lines.append(f"- {'; '.join(hpa_notes) if hpa_notes else 'No candidate genes extracted.'}")
    md_lines.append("")

    md_lines.append("## 4. Objective Prior-Art Density Meter (PubMed Co-Citations)")
    if cocite_rows:
        md_lines.append("| Query (`Disease AND Target`) | PubMed Papers | Novelty Tier |")
        md_lines.append("| :--- | :---: | :--- |")
        for c in cocite_rows:
            md_lines.append(f"| `{c['disease']}` AND `{c['target']}` | `{c['pubmed_count']}` | **{c['novelty_tier']}** |")
    else:
        md_lines.append(f"- {'; '.join(cocite_notes) if cocite_notes else 'No co-citation queries executed.'}")
    md_lines.append("")

    md_text = "\n".join(md_lines)
    report = {
        "schema_version": "1.8",
        "round_dir": str(round_dir),
        "disease_topic": disease,
        "target_genes": genes,
        "advisory_flag_count": len(alerts),
        "advisory_flags": alerts,
        "biophysics_sensitivity": biophys,
        "pubmed_mesh_context": mesh_rows,
        "hpa_single_cell": hpa_rows,
        "pubmed_cocitation_density": cocite_rows,
    }

    if out_md is not None:
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md_text, encoding="utf-8")
    if out_json is not None:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    return {"report": report, "markdown": md_text}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate automated 1-page Wait Gate Triage Card (zero LLM tokens).")
    parser.add_argument("--round-dir", required=True, type=Path, help="Round directory path.")
    parser.add_argument("--out-md", type=Path, default=None, help="Output Markdown path (default: <round-dir>/wait_gate_triage.md).")
    parser.add_argument("--out-json", type=Path, default=None, help="Output JSON path (default: <round-dir>/wait_gate_triage.json).")
    parser.add_argument("--disease", type=str, default=None, help="Optional override disease phrase for PubMed co-citation counts.")
    parser.add_argument("--no-network", action="store_true", help="Offline mode (skip live PubMed/HPA API lookups).")
    args = parser.parse_args(argv)

    out_md = args.out_md or (args.round_dir / "wait_gate_triage.md")
    out_json = args.out_json or (args.round_dir / "wait_gate_triage.json")
    res = generate_wait_gate_triage(
        args.round_dir,
        out_md=out_md,
        out_json=out_json,
        disease_override=args.disease,
        fetch_live=not args.no_network,
    )
    print(json.dumps({"out_md": str(out_md), "out_json": str(out_json), "advisory_flag_count": res["report"]["advisory_flag_count"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
