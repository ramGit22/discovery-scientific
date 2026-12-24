# Multi-Trial Bulk and Single-Cell Re-Analysis of Post-IL-23p19 Blockade Psoriasis Skin

- **Author:** Ramesh Karki (Independent Researcher, Turku, Finland)
- **ORCID:** https://orcid.org/0009-0008-2340-5269
- **Contact:** karki_ram@hotmail.com
- **Zenodo DOI:** https://doi.org/10.5281/zenodo.25612751 (`10.5281/zenodo.25612751`)
- **Version:** `1.0.0` (2026-12-24)
- **Licenses:** Code (`MIT`) | Manuscript, Figures, Protocols & Outputs (`CC-BY-4.0`)

## Contents
- `manuscript/` — Clean IMRaD preprint (`manuscript_biorxiv.md`, `manuscript_biorxiv.html`, `manuscript_biorxiv.pdf`)
- `figures/` — 4 multi-panel publication figures in 300 DPI PNG and vector SVG (`fig1`–`fig4`)
- `protocols/` — Machine-locked pre-registration files (`test1_protocol_lock_round1.json`, `test1_protocol_lock_round2.json`)
- `results/` — Canonical Stage 1 (`332` bulk biopsies, `89` patients) & Stage 2 (`398,594` QC single cells, `111` 10x libraries) JSON outputs, `gse305818_metadata_audit.json`, and `citations_verified.json`
- `code/` — All 8 deterministic Python analysis, biophysics check, figure generation, and build scripts
- `requirements.txt` — Python dependencies (`numpy`, `scipy`, `pandas`, `matplotlib`)
- `SHA256SUMS.txt` — Complete SHA-256 integrity manifest covering 100% of archived files (including `README.md`)

## Public Source Datasets Re-Analyzed (NCBI GEO)
- Stage 1 (Bulk): `GSE252029` (VOYAGE 1, `181` biopsies), `GSE197056` (ARROW, `111` biopsies), `GSE102725` (PSORITUS, `40` biopsies)
- Stage 2 (10x scRNA-seq): `GSE278330` (`63` libraries, `117,448` QC cells), `GSE183047` (`28` libraries, `42,130` QC cells), `GSE228421` (`20` libraries, `239,016` QC cells)

## Standalone Reproduction Inside Unzipped Bundle
```bash
pip install -r requirements.txt
python code/generate_pub_figures.py
python code/build_publication_package.py --zenodo-doi "10.5281/zenodo.XXXXXXX"
```

## Computational Provenance & AI-Assistance Disclosure
The human author (Ramesh Karki) directed the study design, pre-registration criteria, verification, and scientific interpretation. Structured multi-agent LLM workflows (*Abductive Discovery Critic v1.7* and *SDVAS v2.2.1* automated pre-submission checks, executed via Google Antigravity using Gemini models) assisted with literature triage, metadata retrieval, code scaffolding, drafting, and automated internal auditing. All quantitative results and figures reproduce deterministically from the standalone Python 3.12 scripts in `code/` without LLM involvement; automated checks do not substitute for independent human peer review.

## Upload Sequence (Zero-Fee Open Science)
1. Upload this `zenodo_bundle/` archive to **Zenodo** (https://zenodo.org) to mint a permanent DOI.
2. Re-run `python code/build_publication_package.py --zenodo-doi "<MINTED_DOI>"` to inject your Zenodo DOI and recompile `manuscript_biorxiv.pdf`.
3. Upload the finalized PDF to **bioRxiv** (Immunology / Bioinformatics; ensure your ORCID profile is publicly populated for independent-researcher screening) or **OSF Preprints** ($0).
