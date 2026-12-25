# Multi-Trial Bulk and Single-Cell Re-Analysis of Post-IL-23p19 Blockade Psoriasis Skin

- **Author:** Ramesh Karki (Independent Researcher, Turku, Finland)
- **ORCID:** https://orcid.org/0009-0008-2340-5269
- **Contact:** karki_ram@hotmail.com
- **Zenodo DOI:** https://doi.org/10.5281/zenodo.25612751 (`10.5281/zenodo.25612751`)
- **Version:** `1.0.0` (2026-12-24)
- **Licenses:** Code (`MIT`, see `LICENSE-MIT.txt`) | Manuscript, Figures, Protocols & Outputs (`CC-BY-4.0`, see `LICENSE-CC-BY-4.0.txt`)

## Archive Contents
- `manuscript/` — Clean IMRaD preprint (`manuscript_biorxiv.md`, `manuscript_biorxiv.html`, `manuscript_biorxiv.pdf`)
- `figures/` — 4 multi-panel publication figures in 300 DPI PNG and vector SVG (`fig1`–`fig4`)
- `protocols/` — Internally locked Stage 1 and Stage 2 JSON protocol files (`test1_protocol_lock_round1.json`, `test1_protocol_lock_round2.json`)
- `results/` — Canonical Stage 1 (`332` bulk biopsies, `89` patients) & Stage 2 (`398,594` QC single cells, `111` 10x libraries) JSON outputs, 443-GSM / 202-`SAMN`/`SRX` non-overlap provenance manifest (`gsm_provenance_manifest.json`), Tier-2 wet-lab power/EPV/CI feasibility verification (`tier2_feasibility.json`), GEO SOFT metadata (`all_geo_soft_metadata.json`), `gse305818_metadata_audit.json`, and 1:1 cited bibliography (`citations_verified.json`)
- `code/` — All 10 standalone deterministic Python analysis, biophysics check, provenance, Tier-2 feasibility, figure generation, and build scripts (zero hardcoded local paths)
- `requirements.txt` — Python 3.12 dependencies (`numpy`, `scipy`, `pandas`, `matplotlib`)
- `LICENSE`, `LICENSE-MIT.txt`, `LICENSE-CC-BY-4.0.txt`, `CITATION.cff` — Explicit dual-license and citation metadata
- `SHA256SUMS.txt` — Complete SHA-256 integrity manifest covering 100% of archived files (excluding `SHA256SUMS.txt` itself, per standard convention)

## Public Source Datasets Re-Analyzed (NCBI GEO — 443 Unique GSMs, 202/202 Unique Public-SRA SAMN/SRX, 0 Overlaps)
- **Stage 1 (Bulk):** `GSE252029` (VOYAGE 1, `181` biopsies, Affymetrix microarray), `GSE197056` (ARROW, `111` biopsies, `111` unique `SAMN`/`SRX`), `GSE102725` (PSORITUS, `40` biopsies, Affymetrix microarray)
- **Stage 2 (10x scRNA-seq):** `GSE278330` (`63` newly deposited risankizumab libraries `GSM8544932–GSM8544994`, `63` unique `SAMN`/`SRX`, `117,448` QC cells; `GSE278330_Re-used_processed_data_GSE151177_GSE183047.tar.gz` explicitly excluded), `GSE183047` (`28` libraries `GSM5550101–GSM5550128`, `28` unique `SAMN`/`SRX`, `42,130` QC cells), `GSE228421` (`20` full-thickness enzymatic libraries, `PRJNA949663`, `239,016` QC cells)

## Standalone Reproduction Inside Unzipped Archive

### A. Offline Verification, Figure Regeneration & Manuscript Rebuild (From Archived `results/*.json`)
```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python code/build_gsm_provenance.py
python code/tier2_feasibility.py
python code/generate_pub_figures.py
python code/build_publication_package.py --zenodo-doi "10.5281/zenodo.25612751"
```

### B. Full Primary Re-Grading From Raw NCBI GEO Matrices
Download the raw GEO series matrices (`GSE252029`, `GSE197056`, `GSE102725`) and individual 10x matrix directories (`GSE278330`, `GSE183047`, `GSE228421`) into `data/test_1/` (layout documented in `protocols/test1_protocol_lock_round1.json` and `protocols/test1_protocol_lock_round2.json`), then run:
```bash
python code/grade_test1_round1.py
python code/grade_test1_round2.py
```

### C. Cryptographic Integrity Check
To verify 100% of archived files against `SHA256SUMS.txt` (which excludes itself):
```bash
sha256sum -c SHA256SUMS.txt
```

## Computational Provenance & AI-Assistance Disclosure
The human author (Ramesh Karki) directed the study design, internally locked criteria, verification, and scientific interpretation. Structured multi-agent LLM workflows (*Abductive Discovery Critic v1.7.1* with *SDVAS v2.2.1* automated pre-submission checks and Stage 5.5 blinded adversarial review, executed via Google Antigravity using Gemini models) assisted with literature triage, metadata retrieval, code scaffolding, drafting, and automated internal auditing. All quantitative results, feasibility models, and figures reproduce deterministically from the standalone Python 3.12 scripts in `code/` without LLM involvement; automated checks do not substitute for independent human peer review.
