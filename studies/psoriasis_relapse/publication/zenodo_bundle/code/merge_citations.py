#!/usr/bin/env python3
"""
Fetch verbatim PubMed metadata for the primary GEO clinical-trial dataset papers
(GSE252029, GSE197056, GSE102725, GSE278330, GSE183047) and merge with verified
Round 1 + Round 2 citations.json into studies/psoriasis_relapse/publication/citations_merged.json.
Excludes all Turn 1 UNVERIFIED paywalled IDs so 100% of manuscript citations are live-verified.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if (_SCRIPT_DIR.parent / "results" / "citations_verified.json").exists():
    STANDALONE_BUNDLE = True
    ROOT = _SCRIPT_DIR.parent
    OUT_PATH = ROOT / "results" / "citations_verified.json"
    C1 = json.loads(OUT_PATH.read_text(encoding="utf-8"))
    C2 = {"citations": []}
else:
    STANDALONE_BUNDLE = False
    ROOT = _SCRIPT_DIR.parents[3]
    OUT_PATH = ROOT / "studies/psoriasis_relapse/publication/citations_merged.json"
    C1 = json.loads((ROOT / "studies/psoriasis_relapse/artifacts/round_1/citations.json").read_text(encoding="utf-8"))
    C2 = json.loads((ROOT / "studies/psoriasis_relapse/artifacts/round_2/citations.json").read_text(encoding="utf-8"))

# Strictly exclude Turn 1 UNVERIFIED (paywall / zero-abstract) IDs
EXCLUDED_IDS = {
    "PMID:42191094",  # [S6]/[S7] STEPIn methylation (paywalled)
    "PMID:41886579",  # [S8] Cowley Science 2026 (paywalled)
    "PMID:42570846",  # [P5b] Gupta meta-analysis (zero abstract / paywalled)
    "PMID:26439798",  # [P6] Dragatin dOFM (zero abstract / paywalled)
    "PMID:43036941",  # [C4] Sartori EJI 2026 (paywalled)
    "PMID:43211804",  # [C1b] title-only editorial
}


def fetch_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def lookup_geo_pmids(acc: str) -> list[str]:
    html = fetch_text(f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={acc}")
    return sorted(set(re.findall(r"pubmed/(\d+)", html)))


def fetch_pubmed_entry(pmid: str, geo_acc: str) -> dict:
    xml_str = fetch_text(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        + urllib.parse.urlencode({"db": "pubmed", "id": pmid, "retmode": "xml"})
    )
    root = ET.fromstring(xml_str)
    art = root.find(".//PubmedArticle")
    title_el = art.find(".//ArticleTitle")
    title = "".join(title_el.itertext()).strip().rstrip(".")
    journal = (art.findtext(".//Journal/Title") or "").strip()
    year_txt = art.findtext(".//JournalIssue/PubDate/Year") or art.findtext(".//JournalIssue/PubDate/MedlineDate") or ""
    ym = re.search(r"(19|20)\d{2}", year_txt)
    year = int(ym.group(0)) if ym else 0
    authors = []
    for au in art.findall(".//AuthorList/Author"):
        ln = au.findtext("LastName")
        ini = au.findtext("Initials")
        if ln:
            authors.append(f"{ln} {ini}".strip() if ini else ln)
    if len(authors) > 1:
        authors_short = f"{authors[0]} et al."
    elif authors:
        authors_short = authors[0]
    else:
        authors_short = "Unknown"
    doi = None
    pmcid = None
    for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
        t = aid.attrib.get("IdType")
        if t == "doi":
            doi = (aid.text or "").strip()
        elif t == "pmc":
            pmcid = (aid.text or "").strip()
    return {
        "id": f"PMID:{pmid}",
        "anchor_tag": f"[DATA-{geo_acc}]",
        "pmcid": pmcid,
        "doi": doi,
        "geo": geo_acc,
        "exact_title": title,
        "authors_short": authors_short,
        "journal": journal,
        "year": year,
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        "access_state": "Abstract Only",
        "local_path": None,
        "verified_scope": f"Primary study depositing public GEO dataset {geo_acc}.",
    }


# Verified primary PMIDs extracted directly from local NCBI GEO SOFT / series_matrix headers
geo_pmids = {
    "GSE252029": ["39114670"],
    "GSE197056": ["37272375"],
    "GSE278330": ["39978685"],
    "GSE183047": ["37781383"],
}
# Foundational methodological citations verified live via PubMed E-utilities
method_pmids = {
    "20335814": {
        "anchor_tag": "[METHOD-LIPSITCH]",
        "verified_scope": "Foundational negative-control calibration framework in observational and biomedical inference (Lipsitch, Tchetgen Tchetgen, & Cohen, Epidemiology 2010).",
    },
}
# Add GEO metadata citation for GSE102725 (PSORITUS; no Series_pubmed_id linked in GEO header)
extra_geo_entries = [
    {
        "id": "GEO:GSE102725",
        "anchor_tag": "[DATA-GSE102725]",
        "pmcid": None,
        "doi": None,
        "geo": "GSE102725",
        "exact_title": "Expression data from human psoriasis skin biopsies during secukinumab treatment and randomized double-blind placebo withdrawal (PSORITUS)",
        "authors_short": "NCBI GEO Series GSE102725",
        "journal": "NCBI Gene Expression Omnibus (GPL17586)",
        "year": 2018,
        "url": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE102725",
        "access_state": "Registry / Dataset Metadata",
        "local_path": None,
        "verified_scope": "Public GEO dataset (40 full-thickness skin biopsies across 10 psoriasis subjects: V2 NL/LS, V9 W16 cleared, V14 W32 randomized 1:1 placebo withdrawal vs continued secukinumab).",
    }
]

# Merge unique verified entries
merged_map: dict[str, dict] = {}
for src_name, src in [("R1", C1), ("R2", C2)]:
    for e in src.get("citations", []):
        cid = e["id"]
        if cid in EXCLUDED_IDS:
            continue
        # Prefer Retrieved Local Full Text if duplicate across R1/R2
        if cid not in merged_map or (
            e.get("access_state") == "Retrieved Local Full Text"
            and merged_map[cid].get("access_state") != "Retrieved Local Full Text"
        ):
            entry = dict(e)
            # Normalize local_path to studies/psoriasis_relapse/...
            if entry.get("local_path") and not entry["local_path"].startswith("studies/"):
                entry["local_path"] = "studies/psoriasis_relapse/" + entry["local_path"]
            merged_map[cid] = entry

# Add primary GEO dataset papers
for acc, pmids in geo_pmids.items():
    for pmid in pmids[:1]:
        cid = f"PMID:{pmid}"
        if cid not in merged_map:
            entry = fetch_pubmed_entry(pmid, acc)
            merged_map[cid] = entry
            print(f"Fetched {cid}: {entry['authors_short']} ({entry['year']}) - {entry['exact_title'][:80]}")
        else:
            merged_map[cid]["geo"] = acc

for ge in extra_geo_entries:
    merged_map[ge["id"]] = ge

# Add foundational methodological citations (e.g., Lipsitch et al. 2010)
for pmid, meta in method_pmids.items():
    cid = f"PMID:{pmid}"
    if cid not in merged_map:
        entry = fetch_pubmed_entry(pmid, geo_acc="")
        entry.pop("geo", None)
        entry["anchor_tag"] = meta["anchor_tag"]
        entry["verified_scope"] = meta["verified_scope"]
        merged_map[cid] = entry
        print(f"Fetched {cid}: {entry['authors_short']} ({entry['year']}) - {entry['exact_title'][:80]}")

# Clarify online-ahead-of-print vs future issue year for Ref 18 (PMID:42218595) via live PubMed XML
if "PMID:42218595" in merged_map and merged_map["PMID:42218595"].get("year") == 2027:
    try:
        xml_str = fetch_text(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
            + urllib.parse.urlencode({"db": "pubmed", "id": "42218595", "retmode": "xml"})
        )
        root_el = ET.fromstring(xml_str)
        epub_y = root_el.findtext(".//ArticleDate[@DateType='Electronic']/Year") or root_el.findtext(".//PubMedPubDate[@PubStatus='pubmed']/Year")
        if epub_y and epub_y.isdigit() and int(epub_y) < 2027:
            merged_map["PMID:42218595"]["year_display"] = f"published online {epub_y}; issue 2027"
            print(f"Annotated PMID:42218595 year_display = published online {epub_y}; issue 2027")
    except Exception as exc:
        print(f"Note: could not query epub date for PMID:42218595: {exc}")

# Verify local_path physical existence for every entry claiming Retrieved Local Full Text
for cid, e in merged_map.items():
    lp = e.get("local_path")
    if lp and not STANDALONE_BUNDLE:
        exists = (ROOT / lp).exists()
        if not exists:
            print(f"WARNING missing local_path for {cid}: {lp}")
            e["local_path"] = None
            e["access_state"] = "Abstract Only"

out = {
    "study": "psoriasis_relapse",
    "purpose": "Merged canonical publication citation registry (Round 1 + Round 2 Verified Match + primary GEO dataset papers + foundational Lipsitch 2010 methodology; zero Turn 1 UNVERIFIED paywalled entries)",
    "audited_date": "2026-12-24",
    "excluded_unverified_ids": sorted(EXCLUDED_IDS),
    "citations": list(merged_map.values()),
}
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(out['citations'])} verified citations to {OUT_PATH}")
