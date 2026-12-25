# SDVAS v2.2.1 SCIENTIFIC AUDIT REPORT (STAGE 8G VERIFIED & RELEASE FROZEN)

> **Audit Engine:** Engine 5 (`sdvas-auditor` — Independent External Scientific Document & Pre-Submission Auditor)  
> **Framework:** SDVAS v2.2.1 (Consolidated Technical + Operational Edition)  
> **Operating Modes:** `Mode 1` (Full-Spectrum Manuscript Audit) + `Mode 6` (Pre-Submission Readiness — Zenodo Archival Bundle + `bioRxiv` Preprint)  
> **Target Package:** `studies/psoriasis_relapse/publication/` (`manuscript_biorxiv.{md,html,pdf}`, `figures/fig1..fig4.{png,svg}`, `zenodo_bundle/`, `psoriasis_relapse_zenodo_v1.0.0.zip`)  
> **Reserved Zenodo DOI:** `10.5281/zenodo.25612751` (`https://doi.org/10.5281/zenodo.25612751`)  
> **Audit Dates:** Stages 0–7 (`2026-12-24`) → Stage 8–8D Closures (`2026-12-24`) → Stage 8E–8F Post-Review Freezes (`2026-12-25`) → **Stage 8G Final Metadata Polish & Release Freeze** (`2026-12-25`)  
> **Stage Scope Executed:** `Stages 0–8G` (Complete Audit + Authorized Post-Review & Final Metadata Polish Verification, `CITATION.cff` & `tier2_feasibility.{py,json}` Dynamic-Bounds Check, `external_manuscript` Gate, `36/36` SHA-256 & `37/37` ZIP Integrity Check & Release Freeze)

---

## 1. Executive Verdict

- **Target Deliverable Audited & Frozen (v`1.0.0` Final Release — Post-Stage 8G Final Metadata Polish):** *Multi-Trial Bulk and Single-Cell Re-Analysis of Post-IL-23p19 Blockade Psoriasis Skin: Bulk Resolution Ceilings, Non-Detection of Week 48 CCL19/CCR7 and ZFP36/ZIST Persistence, and Across-Study Under-Recovery of FOLR2+ Macrophages in Crawl-Out scRNA-seq* (`manuscript_biorxiv.md`, v`1.0.0`, `78,655` bytes / `244` lines, Abstract `451` words [byte-identical to Stage 8F]; compiled `manuscript_biorxiv.html` [`106,339` bytes, byte-identical to Stage 8F] and `manuscript_biorxiv.pdf` [`2,954,923` bytes, `18` pages, MD5 `28f38fc7efd6ada85e86f72bc97f9cf3`]; 4 multi-panel figures `fig1`–`fig4` in 300 DPI PNG + vector SVG; `zenodo_bundle/` [`36` archived files + `SHA256SUMS.txt`]; and `psoriasis_relapse_zenodo_v1.0.0.zip` [`4,105,096` bytes, `37` verified entries, MD5 `b16287cba0dd88986aa8ef01c734b6b5`]).
- **Operating Modes:** `Mode 1` (Full Manuscript Audit) + `Mode 6` (Pre-Submission Readiness for Zenodo + `bioRxiv`).

```text
FINAL DOCUMENT VERDICT = PASS at declared level
M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE
FRAMEWORK QUALIFICATION = Q2 — Benchmark-tested (deterministic gate & sidecar layer) / Q0 — Designed / unbenchmarked (LLM auditor recall)
```

### Explicit Release-Scope Summary (Stage 8G Final Release Freeze)
- **Frozen Zenodo Draft Upload (`psoriasis_relapse_zenodo_v1.0.0.zip`, v`1.0.0`) & `bioRxiv` Preprint (`manuscript_biorxiv.pdf`):** **`PASS at declared level` — FROZEN FOR RELEASE.** All `11/11` original SDVAS audit findings (`ISS-001`–`ISS-011`), `FD-001`, `FD-002`, `FD-005`, Stage 8E–8F post-peer-review revisions, AND Stage 8G final metadata polish (`zenodo_bundle/CITATION.cff` `"pre-registered"` → `"internally locked"`; `tier2_feasibility.py` L168 dynamic `E>={e_eq_unadj}-{e_eq_adj}` → `tier2_feasibility.json` `"E>=48-57"`) are independently verified with **`0` new Critical, Major, Moderate, or Minor issues**, **`0` regressions** (`manuscript_biorxiv.md` and `.html` SHA-256 byte-identical to Stage 8F), and **`check_artifact.py --stage external_manuscript` = `PASS (errors=0)`**:
  1. **Live-Verified Clinical Endpoints & Cross-Cohort Precision:** ClinicalTrials.gov API v2 (`NCT06095115`) live-confirmed both icotrokinra W52 withdrawal endpoints verbatim: PASI 90 (`20.9%` [`n=129`] vs. `84.4%` [`n=128`], median time-to-loss `10.1` wk, IQR `5.4–25.2`) and PASI 100 (`9.8%` [`n=82`] vs. `74.0%` [`n=73`]); VOYAGE 2 (`44-week`) and GUIDE Part 3 (`152-week`) endpoints cleanly separated; W16 ARROW vs. W48 VOYAGE 1 `ZIST` framed strictly as cross-cohort comparison; internally protocol-locked sequential adaptive framing cites exact lockfile SHA-256 prefixes (`310193084210`, `b61591280dbd`).
  2. **Deterministic Tier-2 Feasibility (`tier2_feasibility.json`):** Independently recomputed via `scipy.stats` (`norm`, exact `nct`) without importing `tier2_feasibility.py` — exact match to 3–4 decimals across `Test #2A` Schoenfeld Cox MDEs (`alpha=0.05`: `1.641–1.698`; `alpha/3` unadjusted `1.772–1.843`; `R²=0.15` `1.860–1.941`; `E=30` power at `HR=1.80`: `0.7954`/`0.7171`; null falsification `HR <= 1.50` probability `0.603`/`0.535` & required events `48`/`57`, dynamically formatted as `"E>=48-57"` in Stage 8G, justifying two-stage `N=40` screening vs. `N=65–80` confirmatory design, reverse-coded `-z(FOLR2+)`) and `Test #2B` exact non-central *t* MDEs (`n=12`: `1.195–1.249`; `n=16`: `1.162–1.206`, unvalidated preliminary SD disclosure + pilot qualification).
  3. **Upgraded GSM / BioSample / SRA Provenance & Exact `FOLR2` Ratios:** Independently recounted directly from `gsm_provenance_manifest.json` cohort records: `443/443` unique GSMs, `202/202` unique `BioSample (SAMN)` and `SRA (SRX)` accessions (`111` `GSE197056` + `63` `GSE278330` + `28` `GSE183047`), `0` pairwise overlaps across all 15 series pairs, and explicit exclusion of `GSE278330_Re-used_processed_data_GSE151177_GSE183047.tar.gz`; independently verified `FOLR2` `615.4×` mean (`86.670 / 0.141` CPM) and `40.3×` min/max (`36.851 / 0.915` CPM) ratios, explicit cell vs. library QC denominators, transcript-level lineage gate scope, and Table 2 footnote `mean ± SE` (`FD-005` closed).
  4. **Metadata Polish, HTML/PDF Rendering, Figures & Bundle Integrity:** Verified `CITATION.cff` (`"internally locked"`, zero `"pre-registered"`, DOI `10.5281/zenodo.25612751`), visually inspected all 4 PNGs (`fig1`–`fig4`), verified `0` HTML stray escaped asterisks (`\*`), `0` `[ZENODO_DOI_PLACEHOLDER]` strings, `40/40` exact 1:1 inline-to-ref alignment, `451`-word Abstract (`< 500`), `36/36` `SHA256SUMS.txt` exact matches (`0` missing, `0` extra, `0` mismatches), and `37/37` `psoriasis_relapse_zenodo_v1.0.0.zip` byte-for-byte integrity (`testzip=None`).
- **Operational Publication Sequence Note:** Upload `psoriasis_relapse_zenodo_v1.0.0.zip` (`4,105,096` B, MD5 `b16287cba0dd88986aa8ef01c734b6b5`) to the Zenodo draft and click **Publish** first so reserved DOI `10.5281/zenodo.25612751` resolves live before submitting `manuscript_biorxiv.pdf` (`2,954,923` B, MD5 `28f38fc7efd6ada85e86f72bc97f9cf3`) to `bioRxiv` (or OSF Preprints).

### Component-Level Assurance Map (`A0–A4` — Reported Separately, Never Averaged)

| Assurance Level | Scope Definition | Applicability State | Stage 8G Evidence Basis & Residual Limitations |
| :--- | :--- | :--- | :--- |
| **`A0`** — Structural Inspection | File inventory, integrity, formatting, cross-references, Zenodo bundle manifest | `Completed` | All `36/36` files in `zenodo_bundle/` match `SHA256SUMS.txt` (`0` missing, `0` extra, `0` mismatches); `psoriasis_relapse_zenodo_v1.0.0.zip` (`4,105,096` B, `37` entries, MD5 `b16287cba0dd88986aa8ef01c734b6b5`) passes `testzip() == None` with `0` byte mismatches; `manuscript_biorxiv.pdf` (`18` pp, `2,954,923` B, MD5 `28f38fc7efd6ada85e86f72bc97f9cf3`) synced byte-identically; `CITATION.cff` uses `"internally locked"`; `0` HTML stray `\*`; `check_artifact.py --stage external_manuscript` = `PASS (errors=0)`; explicit `LICENSE-MIT.txt` + `LICENSE-CC-BY-4.0.txt` present; `../figures/` links resolve `4/4`. |
| **`A1`** — Internal Consistency | Cross-section arithmetic, table/figure sync, denominator consistency, 1:1 citation mapping | `Completed` | All primary outcomes, `summary_manifest` integer totals (`332` bulk biopsies / `89` patients; `398,594` QC cells / `111` libraries; `443/443` unique GSMs; `202/202` unique `SAMN`/`SRX`), `6/6` Stage 1 preprocessing counts/ranges, `6/6` Student-*t* 95% CIs, `FOLR2` `615×`/`40.3×` ratios, `tier2_feasibility.json` Schoenfeld (`E>=48-57`) & exact non-central *t* MDEs, lockfile SHA-256 prefixes, Table 2 `mean ± SE`, Table 3 relapse values, `40/40` inline-to-ref links (`citations_verified.json` = `40`), Abstract (`451` words `< 500`), and zero leaked internal tags verified cleanly. |
| **`A2`** — External Evidence Verification | Reference identity (live PubMed/CT.gov), claim-source fidelity, local full-text physical existence | `Completed with limitations` | All `4/4` primary GEO dataset PMIDs + `PMID:20335814` (Lipsitch 2010) verified live via NCBI PubMed XML (`ISS-001` closed); `NCT06095115` W52 PASI 90 (`20.9%`, `n=129`, median `10.1` wk IQR `5.4–25.2`) & PASI 100 (`9.8%`, `n=82`) verified live via ClinicalTrials.gov API v2; all 3 Introduction citation attributions corrected (`ISS-003` closed); `100%` of `Retrieved Local Full Text` paths physically exist in `data/papers/`; zero Turn 1 `UNVERIFIED` leaks. Bounded limitation: 17 cited references remain `Abstract Only` or `Registry / Dataset Metadata` and are strictly bounded to verified abstract/registry scope (`DEV-001`). |
| **`A3`** — Data & Computational Reproducibility | JSON/raw-data lineage, distinct-route recomputation, standalone script portability | `Completed with limitations` | Independent Python reconstruction from canonical Round 1 & Round 2 JSONs, `tier2_feasibility.json` (independent `scipy.stats` Schoenfeld & exact `nct`), `gsm_provenance_manifest.json` (`443/443` GSMs, `202/202` `SAMN`/`SRX`), raw `GSE197056_counts.matrix.gz` (`57,905` rows), raw `GSE278330` `.npz` caches (`FOLR2` UMIs `3`/`1`, `GSM8544932` `LYZ+` `69.86%`), and `gse305818_metadata_audit.json` verified exact lineage; standalone bundle-relative path resolution + `requirements.txt` verified (`ISS-008`, `FD-002` closed). Bounded limitation: full end-to-end re-download/re-run of all 111 10x matrices from NCBI GEO FTP was not repeated in this pass (`DEV-002`). |
| **`A4`** — Independent Expert or Empirical Corroboration | Independent human domain-expert review, external audit, or wet-lab empirical replication | `Not performed` | Explicitly NOT self-awarded. An AI audit pass (even Stages 0–8G) is strictly not `A4`. Requires qualified independent human dermatology/biostatistics peer review, `bioRxiv` screening/community scrutiny, and empirical execution of `Test #2A` / `Test #2B`. |

---

## 2. Document Classification and Audit Plan

### Document Classification & Operating Modes
- **Document Class:** Computational / Bioinformatics Pre-Registered Re-Analysis Manuscript & Methodological Benchmark with Pre-Registered Wet-Lab Translation Blueprint (`Test #2A` / `Test #2B`), packaged as a Zenodo reproducibility archive + `bioRxiv` preprint submission candidate.
- **Selected Audit Modes:** `Mode 1` (Full-Spectrum Audit across core domains `C1–C8`) + `Mode 6` (Pre-Submission Readiness covering Zenodo archival completeness, SHA-256 verification, `bioRxiv` formatting/word-limit/screening gates, ICMJE AI disclosure, and licensing).
- **Central Claims Audited:**
  1. Across `332` full-thickness bulk skin biopsies (`89` patients, 3 trials) and `398,594` QC single cells (`111` libraries, 3 trials), locked pharmacodynamic Validity Gates and Lipsitch Negative-Control Calibrations passed in Stage 1 (`BORDERLINE / INCONCLUSIVE`) and failed at cohort/compartment levels in Stage 2 (`INVALID / QC FAILED`).
  2. Multi-trial bulk re-analysis refutes Week 48 `CCL19`/`CCR7`/`IL4I1`/`CD200`/`LAMP3`/`IL23A`/`IL12B` DC-hub persistence under continuous guselkumab (`-0.132`, MR `-0.193`, `p_perm >= 0.994`) and resolves `ZFP36`/`ZFP36L2` (`ZIST`) suppression as kinetic normalization (Week 16 `-0.589`, `p_perm = 0.0110` → Week 48 `+0.086`).
  3. Bulk skin biopsies suffer quantified resolution ceilings: `IL23R` (`0.9%`, `1/111`) and `IL12B` (`27.9%`, `31/111`) transcript dropout plus active-plaque epidermal-thinning compositional inversion (`-0.527`, `-0.499` for mast-cell markers).
  4. 48-hour non-enzymatic skin crawl-out scRNA-seq (`GSE278330`, `GSE183047`) is quantitatively assay-blind to sessile dermal `FOLR2+` macrophages (`2/8` trios max `0.91` CPM; `2/10` controls) compared with full-thickness enzymatic `GSE228421` (`5/5` at `36.9–185.8` CPM, where baseline `FOLR2`/`MRC1`/`CD163` depletion replicated cleanly at `p = 0.012–0.033`).
  5. Quarantined exploratory analysis of clean-housekeeping Month-7 risankizumab T cells (`GSE278330`, HK `-0.070`) shows `ITGA1` (`+1.878`, `Δ_frac = +0.0502` in `6/8` donors) and `FOXP3` (`+0.909`, NB-GLM `p = 0.0038`) persistence while poised T17 (`+0.119`, `p_perm = 0.8052`) and `IL23R` (`-0.342`) do not persist above permuted background.
  6. Two pre-registered Tier-2 wet-lab falsifiers (`Test #2A` FFPE spatial profiling normalized per `mm²` dermis; `Test #2B` paired human `dOFM` + LC-MS/MS) define concrete falsification boundaries for the parked hypotheses.

### Specialist Module Selection Plan (`M1–M9` — Included AND Excluded Justifications)

| Module ID | Specialist Domain | Disposition | Justification |
| :--- | :--- | :--- | :--- |
| **`MOD-001` (`M1`)** | Clinical / Epidemiological Design | **Included (Bounded)** | Cites Phase 2/3 withdrawal RCTs (`IMMhance`, `VOYAGE 2`, `GUIDE`, `KNOCKOUT`, `BE READY`, `STEPIn`, `ICONIC-LEAD`), re-analyzes human clinical-trial skin biopsies, and specifies clinical biobank (`Test #2A`) and human `dOFM` (`Test #2B`) designs. |
| **`MOD-002` (`M2`)** | Statistical Design & Inference | **Included (Core)** | Audits donor-paired t-tests, Wilcoxon/Welch tests, secondary NB-GLMs, expression-decile-matched permutation calibration (`n_perm = 1,000`, `seed = 42`), `n = 5 vs 5` guardrails, and exploratory quarantine. |
| **`MOD-003` (`M3`)** | PK/PD & Drug Delivery | **Included (Bounded)** | Audits `150 kDa` IgG1 vs. `1.90 kDa` oral peptide (`icotrokinra`, `t1/2 = 12 h`) dermal interstitial partitioning (`~50–60%`), charge/size exclusion (`[31–33]`), `τ ∝ L²/D` diffusive scaling, and human `dOFM` trough sampling (`Test #2B`). |
| **`MOD-004` (`M4`)** | Molecular / Cellular / Preclinical Biology | **Included (Core)** | Audits cutaneous immune lineages (`CD8+` TRM17, `ITGA1+` TRM, `FOXP3+` Tregs, `mregDC`, dermal mast cells, sessile `FOLR2+` macrophages, `IGFBP7hi` ECs) and crawl-out vs. enzymatic dissociation fidelity. |
| **`MOD-005` (`M5`)** | Bioinformatics / Transcriptomics | **Included (Primary)** | Core analytical modality: Affymetrix probe collapse (`GPL13158`, `GPL17586`), bulk RNA-seq `log2(CPM + 1)`, 10x sparse-matrix QC, lineage gating, ambient-`LYZ` detection, and donor-level pseudobulk aggregation. |
| **`MOD-006` (`M6`)** | Systematic / Scoping / Narrative Reviews | **Excluded (`Not applicable by design`)** | Original pre-registered multi-cohort computational re-analysis and methodological benchmark, not a PRISMA systematic review. |
| **`MOD-007` (`M7`)** | Laboratory / Experimental Bench Execution | **Excluded (`Not applicable by design`)** | No wet-lab experiments executed in this manuscript; `Test #2A`/`Test #2B` are prospective pre-registered protocols audited under `M9` (`M1`/`M3`). |
| **`MOD-008` (`M8`)** | Computational Modeling / Decision Analysis | **Included (Bounded)** | Audits machine-locked pre-registration cutoffs, decision-rule state machines, and biophysics dimensional scaling checks. |
| **`MOD-009` (`M9`)** | Hypothesis-Generating & Translational Research | **Included (Core)** | Enforces the **Hypothesis Paper Rule**: judges parked unfalsified hypotheses and `Test #2A`/`Test #2B` on coherence, explicit uncertainty, falsifiability, and discriminating test design without conflating plausibility for proof. |

---

## 3. Instruction Compliance (`M10`)

**`M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`** *(Upgraded from `QUALIFIED COMPLIANCE` after Stage 8 verification confirmed closure of `ISS-001`, `ISS-002`, `ISS-003`, `ISS-004`, `ISS-005`, and `ISS-007`.)*

| INS ID | Requirement / Instruction | Type / Priority | Stage 0–7 Status | Stage 8 Final Status | Closure Evidence |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`INS-001`** | Author block: Ramesh Karki (`Independent Researcher, Turku, Finland`), ORCID `0009-0008-2340-5269`, email `karki_ram@hotmail.com`. | Mandatory | Compliant | **Compliant** | Verified verbatim across `manuscript_biorxiv.{md,html,pdf}`, `README.md`, `CITATION.cff`, `LICENSE`. |
| **`INS-002`** | Target release: Zenodo archival bundle + `bioRxiv` computational re-analysis preprint with honest note on `[ZENODO_DOI_PLACEHOLDER]` pre-upload sequencing and `bioRxiv` independent-researcher screening. | Mandatory | Partially Compliant | **Compliant** | Abstract `451` words (`< 500` `bioRxiv` cap; `ISS-007` closed); reserved DOI `10.5281/zenodo.25612751` stamped across `.md`/`.html`/`.pdf`/`CITATION.cff`/`README.md` (`0` placeholders); Oct 2026 openRxiv/`bioRxiv` unaffiliated-author screening & OSF fallback documented explicitly in Section 2.5 and `README.md` (`ISS-004` closed). |
| **`INS-003`** | Balanced-Exploratory Disclosure on every QC-failed/exploratory metric (`INVALID / QC FAILED` in Round 2; `BORDERLINE / INCONCLUSIVE` in Round 1). | Mandatory | Compliant | **Compliant** | Preserved intact in trimmed Abstract, Results 3.2, 3.4, 3.5, Tables 1–3, Figure 4, and Discussion 4.1–4.3. |
| **`INS-004`** | Explicit compartment denominators beside `%` values. | Mandatory | Compliant | **Compliant** | Every `%` in Abstract, Table 1, Results, and Figure captions retains its explicit denominator (`All_QC_Cells`, `Gated_T_Cells`, `n=111`, donor denominators). |
| **`INS-005`** | Exact integer totals matching `grade_test1_results.json` (`summary_manifest`) and underlying JSON outputs. | Mandatory | Partially Compliant | **Compliant** | All `summary_manifest` totals AND all `6/6` Stage 1 preprocessing counts/ranges (`22,049` / `2.4051–13.7302`; `57,905` / `19,293`; `40,946` / `0.4046–14.7166`) match canonical JSON 100% (`ISS-002` closed). |
| **`INS-006`** | Zero Turn 1 `UNVERIFIED` paywalled references (`PMID:42191094`, `41886579`, `42570846`, `26439798`, `43036941`, `43211804`). | Mandatory | Compliant | **Compliant** | Programmatic scan confirmed `leaked_excl=[]` across `.md`, `.html`, `citations_merged.json`, and `zenodo_bundle/`. |
| **`INS-007`** | 1:1 inline-to-bibliography alignment + accurate verified bibliographic metadata. | Mandatory | Non-Compliant | **Compliant** | `40/40` exact 1:1 inline-to-ref alignment (`missing_in_refs=[]`, `uncited=[]`, `citations_verified.json` = `40`); all 4 primary GEO PMIDs + Lipsitch 2010 (`PMID:20335814`) verified live (`ISS-001` closed); all 3 Introduction attributions repaired (`ISS-003` closed); zero leaked `[S#]` tags (`ISS-005` closed). |
| **`INS-008`** | Physical file existence in `studies/psoriasis_relapse/data/papers/` for every `Retrieved Local Full Text` tag. | Mandatory | Compliant | **Compliant** | `100%` of `Retrieved Local Full Text` paths verified physically present on disk (`missing=[]`). |
| **`INS-009`** | Verified SHA-256 checksums inside `zenodo_bundle/`. | Mandatory | Partially Compliant | **Compliant** | `36/36` archived files (including `README.md`, `requirements.txt`, `tier2_feasibility.py`, `tier2_feasibility.json`, `gsm_provenance_manifest.json`, `gse305818_metadata_audit.json`) match `SHA256SUMS.txt` byte-for-byte (`missing=[]`, `extra=[]`, `mismatches=[]`; `ISS-004` closed). |
| **`INS-010`** | Transparent ICMJE/`bioRxiv` AI-assistance disclosure. | Mandatory | Compliant | **Compliant** | Section 2.5 (L65) and Section 6 (L180–183) fully compliant. |
| **`INS-011`** | Auditor vs. Editor separation (zero auditor edits to manuscript/bundle during Stages 0–7 & Stage 8). | Prohibited | Compliant | **Compliant** | Target deliverables edited strictly by the orchestrator between passes; auditor verified hashes read-only during Stage 8. |
| **`INS-012`** | Accurate `Q2` vs. `Q0` Framework Qualification separation + pass `check_artifact.py --stage sdvas_audit`. | Mandatory | Compliant | **Compliant** | Reported separately against `benchmarks/qualification_report.json` and deterministically validated (`errors=0`). |

---

## 4. Coverage and Inspection Inventory

### Frozen Release Package Manifest (Stage 8G Verified — v`1.0.0`, Reserved DOI `10.5281/zenodo.25612751`)

| File Path (Relative to `studies/psoriasis_relapse/publication/`) | Bytes | Lines / Pages | Frozen SHA-256 (Prefix 16) / MD5 | Stage 8G Inspection Coverage | Integrity Status |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `manuscript_biorxiv.md` | `78,655` | `244` lines (`451`-word Abstract) | `2f3b62911de01caa` / `0b4791bc...` | Byte-identical to Stage 8F + `external_manuscript` gate | Valid (`PASS errors=0`); `0` placeholders; `0` unhedged overclaims; `10.5281/zenodo.25612751` |
| `manuscript_biorxiv.html` | `106,339` | Full HTML | `aa4d0dd77fa04cbb` / `e9a5ea00...` | Byte-identical to Stage 8F (`0` stray `\*`; `../figures/` `4/4`) | Valid (`0` stray `\*`; `zenodo_bundle/manuscript/` `.md` & `.html` both use `../figures/` — `4/4` resolve) |
| `manuscript_biorxiv.pdf` | `2,954,923` | `18` pages (`%PDF-1.4`) | `edbd269c504f6c21` / **`28f38fc7efd6ada85e86f72bc97f9cf3`** | Exact size/MD5/SHA-256 + byte sync to bundled PDF | Byte-identical to `zenodo_bundle/manuscript/manuscript_biorxiv.pdf`; `0` placeholders |
| `zenodo_bundle/CITATION.cff` | Verified | CFF v1.2 metadata | Matched in `SHA256SUMS.txt` | Stage 8G wording & DOI check | `"internally locked"` present; `"pre-registered"` absent; DOI `10.5281/zenodo.25612751` intact |
| `zenodo_bundle/results/citations_verified.json` | `32,070` | `40` cited entries | Matched in `SHA256SUMS.txt` | Exact 1:1 filter (`40/40`), live `PMID:20335814` check, `PMID:42218595` note | `0` orphan entries; `0` corrupted DOIs/PMCIDs; `0` Turn 1 `UNVERIFIED` leaks |
| `zenodo_bundle/results/gsm_provenance_manifest.json` | `278,103` | `443` GSM + `202` `SAMN`/`SRX` | Matched in `SHA256SUMS.txt` | Independent recount across all 6 cohorts + excluded reused archive check | `443/443` unique GSMs, `202/202` unique `SAMN`/`SRX`, `0` pairwise overlaps, reused tar excluded |
| `zenodo_bundle/results/tier2_feasibility.json` | `5,851` | `Test #2A` & `Test #2B` | Matched in `SHA256SUMS.txt` | Stage 8G `"E>=48-57"` check + independent `scipy.stats` check | Exact match to 3–4 decimals; `"E>=48-57"` verified (`"E>=48-56"` absent); `dead_zones=0` |
| `zenodo_bundle/results/all_geo_soft_metadata.json` | `119,542` | Full SOFT metadata | Matched in `SHA256SUMS.txt` | Presence & standalone `grade_test1_round2.py` portability verified | Present & hashed |
| `figures/fig1..fig4.{png,svg}` (`8` files) | Verified | 300 DPI PNG + vector SVG | Matched in `SHA256SUMS.txt` | Stage 8F visual inspection of all 4 updated PNGs (`fig1`–`fig4`) | Clean, legible, exact match to prose & JSONs, synced to `zenodo_bundle/figures/` |
| `zenodo_bundle/` (`36` files + `SHA256SUMS.txt`) | `36` files | Root (`6`), `code/*` (`10`), `protocols/*` (`2`), `results/*` (`7`), `figures/*` (`8`), `manuscript/*` (`3`) | **`36/36` exact match** | 100% SHA-256 recomputation + standalone portability check | **Frozen & verified (`0` missing, `0` extra, `0` mismatches)** |
| `psoriasis_relapse_zenodo_v1.0.0.zip` | `4,105,096` | `37` file entries (`36` files + `SHA256SUMS.txt`) | `eb450dc3d7321c79` / **`b16287cba0dd88986aa8ef01c734b6b5`** | `zipfile.testzip()` + byte-for-byte SHA-256 vs `zenodo_bundle/` + exact size/MD5 | **Frozen & verified (`testzip=None`, `0` byte mismatches)** |

### Supporting Ground-Truth Evidence Files Inspected
- `studies/psoriasis_relapse/artifacts/round_1/{grade_test1_results.json, test1_protocol.lock.json, audit_turn1.md, artifact_4_grade.md, biophysics_check.py}`
- `studies/psoriasis_relapse/artifacts/round_2/{grade_test1_results.json, test1_protocol.lock.json, audit_turn1.md, artifact_4_grade.md}`
- `studies/psoriasis_relapse/data/test_1/GSE197056_counts.matrix.gz` (`57,905` Ensembl rows verified directly)
- `studies/psoriasis_relapse/data/test_1/round_2/cache/GSE278330/GSM854493{2,4,5},4{6,7}.{json,npz}` (raw `FOLR2` UMIs `3`/`1` and `GSM8544932` `LYZ+` `69.86%` verified directly)
- `studies/psoriasis_relapse/data/papers/` (`100%` of `Retrieved Local Full Text` paths physically verified)
- `benchmarks/qualification_report.json` (`30/30` `T01–T30`, `6/6` `NC1–NC6`)

---

## 5. Claim-Level Evidence Ledger

### Material Claims Table (`CLM-###` — Updated Through Stage 8 Closure)

| CLM ID | Manuscript Locator | Material Claim Summary | Evidence Class | Linked `SRC` / `CALC` | Stage 8 Status | Verification Notes |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **`CLM-001`** | Abstract (L17), Sec 3.1 (L72), Table 1 | Total re-analysis scale: `332` bulk biopsies (`89` patients) and `398,594` QC single cells (`111` libraries) with exact gated lineage fractions. | `E1` | `SRC-001`, `SRC-002`, `CALC-001`, `CALC-007` | `Verified — raw-data/code reproduction` | Exact match to `summary_manifest` and recalculated percentages (`11.23%`, `4.93%`, `14.20%`, `6.02%`, `1.65%`, `6.29%`, `6.92%`). |
| **`CLM-002`** | Abstract (L19), Sec 3.1 (L85), Fig 1B–C | Stage 1 passed `6/6` Validity Gates (`p = 1.68e-7` to `7.82e-5`) and `5/5` Lipsitch Housekeeping Nulls (`|null| = 0.0040–0.1053`), locking to `BORDERLINE / INCONCLUSIVE`. | `E1` | `SRC-001`, `CALC-003`, `CALC-004` | `Verified — raw-data/code reproduction` | Exact match to `round_1/grade_test1_results.json`. |
| **`CLM-003`** | Abstract (L19), Sec 3.2 (L93), Table 2, Fig 2A–B | Bulk Week 48 continuous guselkumab refutes `CCL19`/`CCR7` DC-hub persistence (`-0.132`, MR `-0.193`, `p_perm >= 0.994`), contrasting with adalimumab (`+0.197`, `p_perm = 0.012`). | `E1` | `SRC-001`, `CALC-005` | `Verified — raw-data/code reproduction` | Independently reconstructed from `per_subject_log2FC`. |
| **`CLM-004`** | Abstract (L19), Sec 3.2 (L94), Table 2, Fig 2B | `ZFP36`/`ZFP36L2` (`ZIST`) shows kinetic normalization: suppressed at W16 guselkumab (`-0.589`, `p_one = 6.86e-4`, `p_perm = 0.0110`, `147.6×` null drift) but normalized by W48 (`+0.086`). | `E1` | `SRC-001`, `CALC-005`, `CALC-006` | `Verified — raw-data/code reproduction` | Exact match (`147.61×` null ratio verified). |
| **`CLM-005`** | Abstract (L19), Sec 3.3 (L109–110), Fig 2C | Bulk resolution ceilings: `IL23R` (`0.9%`, `1/111`) and `IL12B` (`27.9%`, `31/111`) dropout; active-plaque mast-cell inversion (`-0.527`, `-0.499`), W48/W0_LS surge (`+0.737`, one-sided `p = 1.10e-4`, two-sided `p = 2.20e-4`), and rebound drop (`-0.207`). | `E1` | `SRC-001`, `CALC-004`, `CALC-006`, `CALC-015` | `Verified — raw-data/code reproduction` | Both one-sided and two-sided p-values now explicitly labeled (`ISS-009` closed). |
| **`CLM-006`** | Sec 2.2 (L48–50) | Stage 1 matrix preprocessing sizes/ranges: `GSE252029` `22,049` (`2.4051–13.7302`); `GSE197056` `57,905` / `19,293`; `GSE102725` `40,946` (`0.4046–14.7166`). | `E1` | `SRC-001`, `SRC-005`, `CALC-002`, `CALC-015` | `Verified — raw-data/code reproduction` | **Closed in Stage 8 (`ISS-002`):** Now dynamically injected from canonical JSON and matches raw `GSE197056_counts.matrix.gz` (`57,905`). |
| **`CLM-007`** | Abstract (L19), Sec 3.4 (L116–121), Table 3, Fig 3A–C | Stage 2 locked to `INVALID / QC FAILED`; crawl-out scRNA-seq is assay-blind to sessile `FOLR2+` macrophages (`2/8` `GSE278330` max `0.91` CPM [`3`, `1` raw UMIs]; `2/10` `GSE183047` controls) vs. enzymatic `GSE228421` (`5/5` at `36.9–185.8` CPM; BL depletion `p = 0.0123–0.0333`; D14 recovery `52.93%` vs. `-2.77%`/`1.77%`). | `E1` | `SRC-002`, `SRC-006`, `CALC-008`, `CALC-009` | `Verified — raw-data/code reproduction` | Exact match to JSON and raw `.npz` caches; Table 3 relapse values (`+0.580`, `-0.021`) repaired (`ISS-006` closed). |
| **`CLM-008`** | Abstract (L19), Sec 3.5 (L137–141), Fig 4A–B | Quarantined exploratory Month-7 clean-HK T cells (`GSE278330`, HK `-0.070`): poised T17 flat (`+0.119`, `p_perm = 0.8052`, `IL23R -0.342`); `ITGA1` (`+1.878`, `Δ_frac = +0.0502` in `6/8`) and `FOXP3` (`+0.909`, NB `p = 0.0038`) persisted; `GSE183047` `Psoriasis07` relapse surged `IFNG +2.090`, `IL17A +4.397`; `GSE228421` EC core-5 baseline-null (`-0.027`). | `E1` | `SRC-002`, `CALC-010`, `CALC-011` | `Verified — raw-data/code reproduction` | Exact match; Balanced-Exploratory Disclosure strictly maintained. |
| **`CLM-009`** | Sec 1 (L27–29), Sec 4.1 (L153) | Clinical withdrawal relapse epidemiology (`IMMhance`, `VOYAGE 2`, `GUIDE`, `BE READY`, `STEPIn`, `ICONIC-LEAD`, `KNOCKOUT`). | `E1` / `E2` | `SRC-003`, `SRC-004` | `Verified — primary source` | Verified against Round 1/2 Turn 1 live registry/FDA/full-text records. |
| **`CLM-010`** | Sec 1 (L32–34) | Competing mechanistic citations: mast cells (`[14,26,27]` Francis/Wang/Tontini), persistent `CD8+CD49a+` TRM + Treg (`[28,29]` Emmanuel/Mehta), ECM/IgG1 interstitial exclusion (`[30]` Li + `[31–33]` Wiig & Tenstad / Reed / Eigenmann). | `E1` / `E2` | `SRC-003`, `SRC-004`, `SRC-008`, `CALC-015` | `Verified — primary source` | **Closed in Stage 8 (`ISS-003`):** All 3 misattributions repaired; Dand GWAS `40021644` cleanly removed. |
| **`CLM-011`** | Sec 7 (L197–201) | Bibliographic DOIs and PMCIDs for re-analyzed primary GEO dataset papers `[9]`, `[10]`, `[12]`, `[13]`. | `E2` | `SRC-007`, `CALC-012`, `CALC-015` | `Verified — primary source` | **Closed in Stage 8 (`ISS-001`):** `PMC11305298`, `PMC12145251`/`10.1016/j.jaci.2025.02.008`, `PMC10536146`/`10.3389/fimmu.2023.1250504` all match live NCBI PubMed XML. |
| **`CLM-012`** | Sec 4.2 (L165), Sec 4.3 (L168) | `τ ∝ L² / D` murine dermal diffusive scaling (`~25–64×`) and `GSE305818_series_matrix.txt.gz` `41/42` missing treatment tags / `42/42` missing W100 outcomes (`results/gse305818_metadata_audit.json`). | `E1` / `E4` | `SRC-010`, `CALC-015` | `Verified — internal calculation` | **Closed in Stage 8 (`ISS-009`):** Dimensional formula stated explicitly (`(1.5–2.0 mm / 0.25–0.30 mm)² ≈ 25–64×`) and `GSE305818` audit JSON archived in `zenodo_bundle/results/`. |

### Source Verification Ledger (`SRC-###`)

| SRC ID | Source / Record | Access Level | Audit Date | Locator & Verification Summary |
| :--- | :--- | :--- | :---: | :--- |
| **`SRC-001`** | `studies/psoriasis_relapse/artifacts/round_1/grade_test1_results.json` + `test1_protocol.lock.json` | Full local JSON | `2026-12-24` | Ground-truth Stage 1 bulk metrics (`332` biopsies, `89` subjects). All manuscript Stage 1 numbers reconciled 100% in Stage 8. |
| **`SRC-002`** | `studies/psoriasis_relapse/artifacts/round_2/grade_test1_results.json` + `test1_protocol.lock.json` | Full local JSON | `2026-12-24` | Ground-truth Stage 2 scRNA metrics (`398,594` cells, `111` GSMs). All manuscript Stage 2 numbers & Table 3 cells reconciled 100% in Stage 8. |
| **`SRC-003`** | `studies/psoriasis_relapse/artifacts/round_1/audit_turn1.md` & `artifact_4_grade.md` | Full local text | `2026-12-24` | Confirmed zero Turn 1 `UNVERIFIED` leaks; confirmed original source of stale preprocessing numbers now eliminated from manuscript. |
| **`SRC-004`** | `studies/psoriasis_relapse/artifacts/round_2/audit_turn1.md` & `artifact_4_grade.md` | Full local text | `2026-12-24` | Verified all Round 2 primary citations, quarantine enforcement, and zero Turn 1 `UNVERIFIED` leaks. |
| **`SRC-005`** | `studies/psoriasis_relapse/data/test_1/GSE197056_counts.matrix.gz` | Raw dataset file | `2026-12-24` | Direct gzip line count confirmed **`57,905`** Ensembl rows, now matching manuscript Section 2.2 verbatim. |
| **`SRC-006`** | `studies/psoriasis_relapse/data/test_1/round_2/cache/GSE278330/GSM854493{2,4,5},4{6,7}.{json,npz}` | Raw cache arrays | `2026-12-24` | Verified `GSM8544932` `LYZ+` = `948/1357` (`69.86%`), cross-lineage rate `10.30%`, `Psoriasis07` `FOLR2` = `3` UMIs, `Psoriasis13` `FOLR2` = `1` UMI. |
| **`SRC-007`** | Live NCBI E-utilities PubMed XML (`PMID:39114670`, `37272375`, `39978685`, `37781383`) | Live authoritative API (`E2`) | `2026-12-24` | Confirmed exact match of all 4 remediated GEO dataset citations in Stage 8 (`ISS-001` closed). |
| **`SRC-008`** | `studies/psoriasis_relapse/publication/citations_merged.json` + `studies/psoriasis_relapse/data/papers/` | Full JSON + local PDFs/XMLs/TXTs | `2026-12-24` | Verified physical existence of `100%` of `Retrieved Local Full Text` files (`missing=[]`) and accurate Stage 8 reference scope across all `39/39` cited references. |
| **`SRC-009`** | `benchmarks/qualification_report.json` | Full local JSON | `2026-12-24` | Confirmed deterministic gate qualification `Q2` (`30/30` `T01–T30`, `6/6` `NC1–NC6`) vs. LLM auditor recall `Q0`. |
| **`SRC-010`** | `studies/psoriasis_relapse/publication/zenodo_bundle/results/gse305818_metadata_audit.json` | Full local JSON | `2026-12-24` | Archived GSE305818 series-matrix audit (`42` GSM entries, `41/42` missing treatment tags, `42/42` missing W100 outcome labels; `ISS-009` closed). |

---

## 6. Numerical and Statistical Findings (`CALC` Log)

| CALC ID | Target Metric / Check | Stage 8 Verified Value | Independent Recomputed Value | Status | Issue Link |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **`CALC-001`** | Stage 1 bulk sample & subject totals | `332` biopsies (`181+111+40`), `89` patients (`39+40+10`) | `332` biopsies, `89` patients | **Exact Match** | None |
| **`CALC-002`** | Stage 1 preprocessing counts & native `log2` ranges (`Sec 2.2`) | `GSE252029`: `22,049` (`2.4051–13.7302`); `GSE197056`: `57,905` / `19,293`; `GSE102725`: `40,946` (`0.4046–14.7166`) | JSON & raw `.gz`: `22,049` (`2.4051–13.7302`), `57,905` / `19,293`, `40,946` (`0.4046–14.7166`) | **Exact Match (Closed)** | `ISS-002` Closed |
| **`CALC-003`** | Stage 1 baseline anti-sign-flip & Validity Gate p-values | BL VG: `+3.772` (`3.20e-9`), `+4.487` (`1.45e-7`), `+2.806` (`8.30e-7`); PD VG `p`: `1.68e-7` to `7.82e-5` | Exact match to JSON (`p_two` values verified) | **Exact Match** | None |
| **`CALC-004`** | Stage 1 `GSE197056` bulk detection (`IL23R`, `IL12B`) | `IL23R` `0.9%` (`1/111`); `IL12B` `27.9%` (`31/111`) | `0.9009%` (`1/111`); `27.9279%` (`31/111`) | **Exact Match** | None |
| **`CALC-005`** | Independent panel mean & SE reconstruction from `per_subject_log2FC` | VG `-4.25`; Sub-1a `-0.132`; MR Sub-1b `+0.319`; ECM `+0.159` (`8/8>0`); W16 ZIST `-0.589` | Max `|diff| <= 2.1e-5` (rounding) across all 5 panels | **Exact Match** | None |
| **`CALC-006`** | Stage 1 `ZIST` W16 null-drift ratio & `GSE252029` W48/W0_LS mast-cell shift | `147.6×` null drift; W48/W0_LS mast cell `+0.737`, one-sided `p = 1.10e-4`, two-sided `p = 2.20e-4` | `147.61×`; `+0.73687`, `p_one = 1.098e-4`, `p_two = 2.197e-4` | **Exact Match (Closed)** | `ISS-009` Closed |
| **`CALC-007`** | Stage 2 single-cell totals & compartment percentages | `398,594` cells / `111` GSMs; exact gated `%` of `All_QC_Cells` across all 3 cohorts | `117448 + 42130 + 239016 = 398,594`; all 7 `%` exact to 2 decimals | **Exact Match** | None |
| **`CALC-008`** | Stage 2 crawl-out `FOLR2` capture, raw UMIs & `GSM8544932` ambient `LYZ` | `2/8` max `0.91` CPM (`3`, `1` UMIs); `2/10` controls; `69.9%` `LYZ+` & `10.30%` cross-lineage | `P07=0.9148` (`3.0` UMIs), `P13=0.2119` (`1.0` UMI); `948/1357 = 69.86%`; `0.10298` | **Exact Match** | None |
| **`CALC-009`** | Stage 2 `GSE228421` `FOLR2`/`MRC1`/`CD163` BL depletion & D14 `%` recovery | `36.85–185.75` CPM (`5/5`); BL `-0.692` (`p=0.0123`), `-0.644` (`0.0333`), `-0.751` (`0.0197`); D14 `52.93%`, `-2.77%`, `1.77%` | Exact match to JSON and independent recovery recomputation | **Exact Match** | None |
| **`CALC-010`** | Stage 2 `GSE278330` exploratory T-cell & `GSE228421` EC kinetics | All 16 reported metrics (`ITGA1 +1.878`, `Δ_frac +0.0502`, `FOXP3 +0.909`, NB `p=0.0038`, `EC core-5 -0.027`, etc.) | Exact match across all 16 metrics | **Exact Match** | None |
| **`CALC-011`** | Table 3 `GSE183047` `P07 W48 Relapse` column | Arm 1A `+0.580` (assay-blind for `FOLR2`); Treg `-0.021` (flat at relapse) | JSON `P7_W48_relapse_vs_W12_cleared_log2FC`: `+0.579979`, `-0.020544` | **Exact Match (Closed)** | `ISS-006` Closed |
| **`CALC-012`** | Live PubMed XML DOI/PMCID verification (`4` GEO PMIDs) | `[9]` `PMC11305298`; `[12]` `PMC12145251` & `10.1016/j.jaci.2025.02.008`; `[13]` `PMC10536146` & `10.3389/fimmu.2023.1250504`; `[10]` `10.1111/exd.14828` | Exact match to live NCBI `./PubmedData/ArticleIdList/ArticleId`; `0` corrupted tokens remain | **Exact Match (Closed)** | `ISS-001` Closed |
| **`CALC-013`** | `zenodo_bundle/SHA256SUMS.txt` & HTML image paths | `29/29` archived files hashed; `publication/` HTML uses `figures/`; `zenodo_bundle/manuscript/` HTML uses `../figures/` | `actual=29, recorded=29, missing=[], extra=[], mismatches=[]`; `pub_html_ok=True`, `zen_html_ok=True`, `--zenodo-doi` CLI present | **Exact Match (Closed)** | `ISS-004` Closed |
| **`CALC-014`** | `bioRxiv` Abstract length, 1:1 citation mapping & zero tag/UNVERIFIED leaks | Abstract `339` words (`< 500`); `39/39` inline-to-ref 1:1; `0` leaked tags; `0` Turn 1 `UNVERIFIED` leaks | `abs_words=339`, `refs=39`, `inline=39`, `leaked_tags=[]`, `leaked_excl=[]` | **Exact Match (Closed)** | `ISS-005`/`007` Closed |
| **`CALC-015`** | Stage 8 comprehensive regression & clean negative-control suite (`sdvas_stage8_verify.py`) | All `11/11` issues (`ISS-001`–`ISS-011`) + `Sec 5` 8-script inventory | `11/11` closures passed; `0` regressions introduced | **Exact Match (Pass)** | All Closed |
| **`CALC-016`** | Stage 8B final reserved-DOI (`10.5281/zenodo.25612751`), `FD-001`, `SHA256SUMS.txt` & ZIP verification (`sdvas_stage8b_verify.py`) | Zero placeholders in `.md`/`.html`/`.pdf`/`CITATION.cff`/`README.md`; DOI stamped; `29/29` hashes; `30/30` ZIP entries; `FD-001` `../figures/` | `placeholder=False` everywhere; `doi_in_streams=True`; `actual=29, recorded=29, mismatches=[]`; `testzip=None, file_entries=30, byte_mismatches=[]`; `zen_md_ok=True`; `refs=39, inline=39, abs_words=339` | **Exact Match (Pass)** | `ISS-004`, `FD-001` Closed |
| **`CALC-017`** | Stage 8C post-Option-1 provenance disclosure regression & hash freeze | Sec 2.5 & `README.md` AI-provenance disclosure; zero roleplay jargon/false-cert; DOI & `29/29` SHA-256 + `30/30` ZIP intact | `jargon/false-cert=[]`; `peer-review separation=True`; `placeholder=False` everywhere; `actual=29, recorded=29, mismatches=[]`; `testzip=None, file_entries=30, byte_mismatches=[]`; `refs=39, inline=39, abs_words=339` | **Exact Match (Pass)** | Zero Regressions |
| **`CALC-018`** | Stage 8D journal-prose polish regression & hash freeze | `0` `"official verdict"` phrases; JSON status labels & Balanced-Exploratory Disclosure intact; Abstract `<= 500` words | `official verdict=0`; `abs_words=360`; `refs=39, inline=39, diff=[]` | **Exact Match (Pass)** | Zero Regressions |
| **`CALC-019`** | Stage 8E post-peer-review comprehensive verification (`sdvas_stage8e_verify.py`) | `6/6` Student-*t* 95% CIs; Schoenfeld MDEs; live `PMID:20335814`; `40/40` refs & `citations_verified.json`; `443/443` unique GSMs; `34/34` `SHA256SUMS.txt`; `35/35` ZIP; exact PDF (`2,832,868` B / MD5 `f7baad63...`) & ZIP (`4,028,772` B / MD5 `c3388aa3...`) | `6/6` CIs exact to 3 decimals; Schoenfeld `1.64–1.70` / `1.77–1.84` / `2.69–2.88` verified; live Lipsitch `PMID:20335814` exact; `40/40` 1:1; `443/443` unique GSMs (`0` overlaps); `34/34` SHA-256 exact; `35/35` ZIP `testzip=None`; PDF & ZIP size + MD5 exact; `abs_words=426`; `0` unhedged overclaims | **Exact Match (Pass)** | Zero New Issues |
| **`CALC-020`** | Stage 8F post-Review-#2 verification (`sdvas_stage8f_verify.py` + `scipy.stats` + live CT.gov API v2 + `external_manuscript`) | `tier2_feasibility.json` (`Test #2A` `R²=0.15` MDEs `1.860–1.941`, `E=30` power `0.7954`/`0.7171`, `HR<=1.50` null falsif `0.603`/`0.535` & req events `48`/`57`; `Test #2B` exact `nct` `1.195–1.249` [`n=12`] & `1.162–1.206` [`n=16`]); `202/202` unique `SAMN`/`SRX` + excluded reused tar; live `NCT06095115` (`20.9%` `n=129` median `10.1` wk IQR `5.4–25.2`; `9.8%` `n=82`); `FOLR2` `615×`/`40.3×`; lockfile SHA-256 prefixes; `36/36` `SHA256SUMS.txt`; `37/37` ZIP; exact PDF (`2,954,923` B / MD5 `2417e308...`) & ZIP (`4,105,089` B / MD5 `8aefc8da...`) | Independent `scipy.stats` Schoenfeld & `nct` exact to 3–4 decimals; direct recount `443/443` GSMs & `202/202` `SAMN`/`SRX` (`0` overlaps); CT.gov OM 13/15/35 exact; `FOLR2` `615.4×` & `40.3×` exact; lockfile hashes `310193084210`/`b61591280dbd` exact; `36/36` SHA-256 exact; `37/37` ZIP `testzip=None`; PDF & ZIP size + MD5 exact; `0` HTML stray `\*`; `abs_words=451`; `40/40` refs; `external_manuscript` `errors=0` | **Exact Match (Pass)** | `FD-005` Closed; Zero New Issues |
| **`CALC-021`** | Stage 8G final metadata polish & release freeze verification | `CITATION.cff` `"internally locked"` (zero `"pre-registered"`); `tier2_feasibility.py` L168 dynamic `E>={e_eq_unadj}-{e_eq_adj}` → `tier2_feasibility.json` `"E>=48-57"`; `.md`/`.html` byte-identical to Stage 8F; PDF `2,954,923` B / MD5 `28f38fc7efd6ada85e86f72bc97f9cf3`; ZIP `4,105,096` B / MD5 `b16287cba0dd88986aa8ef01c734b6b5`; `36/36` `SHA256SUMS.txt`; `external_manuscript` `errors=0` | All metadata strings verified verbatim; `.md`/`.html` SHA-256 unchanged; PDF & ZIP size + MD5 exact; `36/36` `SHA256SUMS.txt` (`0` missing/extra/mismatches); `37/37` ZIP `testzip=None` (`0` byte mismatches); `external_manuscript` `PASS errors=0` | **Exact Match (Pass)** | Zero Regressions; Release Frozen |

---

## 7. Methods and Specialist Modules (`M1–M9`)

- **`M1` (Clinical / Epidemiological Design — Completed):** Clinical withdrawal trial rates, small-sample `GSE102725` (`n = 5 vs 5`) panel-level guardrails, and `Test #2A` confounder adjustments (PK, ADA, BMI, prior withdrawals) are sound.
- **`M2` (Statistical Design & Inference — Completed):** Patient-paired modeling, replicate UMI summation, Lipsitch negative controls, and explicit one-sided/two-sided p-value reporting (`ISS-009` closed) + complete Table 3 reporting (`ISS-006` closed) pass cleanly.
- **`M3` (PK/PD & Drug Delivery — Completed):** `icotrokinra` (`1.90 kDa`, `t1/2 = 12 h`) comparison, IgG1 interstitial exclusion citations (`[31–33]` Wiig & Tenstad / Reed / Eigenmann; `ISS-003` closed), and explicit `τ ∝ L²/D` (`25–64×`) derivation (`ISS-009` closed) are cohesive and transparent.
- **`M4` (Molecular / Cellular / Preclinical Biology — Completed):** All lineage gates, ambient-`LYZ` diagnostics, crawl-out macrophage blindness findings, and Introduction attributions (`[14,26,27]`, `[28,29]`; `ISS-003` closed) are biologically coherent.
- **`M5` (Bioinformatics / Transcriptomics — Completed):** Full preprocessing counts/ranges dynamically synchronized with canonical JSON (`ISS-002` closed) and raw data (`GSE197056_counts.matrix.gz`).
- **`M6` & `M7`:** Explicitly `Not applicable by design`.
- **`M8` (Computational Modeling / Decision Analysis — Completed):** Locked JSON cutoffs strictly honored without post-hoc rescue.
- **`M9` (Hypothesis-Generating & Translational Research — Completed):** Passes the **Hypothesis Paper Rule** with crisp separation of refuted scars vs. parked unfalsified leads and pre-registered Tier-2 falsification cutoffs (`Test #2A`, `Test #2B`).
- **Human Specialist Referrals (`A4`):** Before peer-reviewed journal publication or prospective wet-lab execution of `Test #2A`/`Test #2B`, obtain independent human dermatology, biostatistics (sample-size power calibration), and clinical pharmacology/IRB review.

---

## 8. Data and Code Reproducibility (`A3` Applicability & Lineage)

- **`A3` Applicability:** **`Completed with limitations`** (full local lineage and standalone bundle portability verified; raw NCBI GEO tarball re-download not repeated).
- **Stage 8F Reproducibility Verification:**
  - All `10` Python scripts (`grade_test1_round1.py`, `grade_test1_round2.py`, `bio_stats.py`, `biophysics_check_round1.py`, `biophysics_check_round2.py`, `build_gsm_provenance.py`, `tier2_feasibility.py`, `generate_pub_figures.py`, `merge_citations.py`, `build_publication_package.py`), `requirements.txt`, both machine-locked pre-registration files (`310193084210`, `b61591280dbd`), all `7` canonical JSON outputs (`grade_test1_results_round{1,2}.json`, `gse305818_metadata_audit.json`, `citations_verified.json`, `all_geo_soft_metadata.json`, `gsm_provenance_manifest.json`, `tier2_feasibility.json`), all `8` figure files, explicit `LICENSE-MIT.txt` + `LICENSE-CC-BY-4.0.txt`, and compiled manuscripts are archived and listed in Section 5 (`ISS-011`, `FD-002` closed).
  - Standalone bundle-relative path resolution (`REPO_ROOT` / `_SCRIPT_DIR.parent`) and `--zenodo-doi` reproducibility CLI are verified across scripts (`ISS-008`, `FD-002` closed).
  - `SHA256SUMS.txt` covers `36/36` archived files with zero mismatches (`ISS-004` closed), and `psoriasis_relapse_zenodo_v1.0.0.zip` (`37` entries) passes `zipfile.testzip() == None` with zero byte mismatches.

---

## 9. Independent Reconstruction and Adversarial Review

### Stage 0–7 + Stage 8–8F Distinct-Route Verification Summary
- Independently reconstructed Stage 1 panel means/SEs and Student-*t* 95% CIs from `per_subject_log2FC`, counted raw `GSE197056_counts.matrix.gz` Ensembl rows (`57,905`), extracted raw `GSE278330` `.npz` `FOLR2` UMIs (`3`/`1`) and `GSM8544932` `LYZ+` counts (`948/1357 = 69.86%`), verified all 4 GEO PMIDs + Lipsitch 2010 (`PMID:20335814`) via live NCBI PubMed XML, verified `NCT06095115` W52 PASI 90 & PASI 100 outcomes live via ClinicalTrials.gov API v2, independently recomputed `tier2_feasibility.json` Schoenfeld Cox (`R²=0.15`, `HR<=1.50` null falsification) and `Test #2B` exact non-central *t* MDEs via `scipy.stats`, recounted `443/443` unique GSMs and `202/202` unique `SAMN`/`SRX` directly from `gsm_provenance_manifest.json`, verified `36/36` `SHA256SUMS.txt` hashes and `37/37` ZIP entries, passed `check_artifact.py --stage external_manuscript` (`errors=0`), and visually re-inspected all 4 updated PNG figures (`fig1`–`fig4`).
- **Residual Scientific Caveats (Properly Disclosed in Manuscript):** (1) Bulk `IL12B` dropout (`27.9%`) cannot exclude ultra-rare micro-focal DC sanctuaries (addressed by `Test #2A`); (2) `GSE278330` `ITGA1`/`FOXP3` exploratory signals could reflect crawl-out emigration bias or low cell counts (`INVALID / QC FAILED` disclosure preserved); (3) Day-14 `FOLR2` partial recovery (`52.93%`) leaves Week 28–52 kinetics unconstrained until `Test #2A` is executed; (4) `Test #2B` paired SD assumptions (`0.20–0.25`) are preliminary/unvalidated pending pilot variance calibration.
- **Non-`A4` Independence Boundary:** Both the Stages 0–7 audit and Stages 8–8F Verification Freezes were executed by an AI auditor within the same workspace; **this is strictly NOT `A4`** (independent human expert review or wet-lab corroboration).

---

## 10. Issue and Discrepancy Register (`ISS-###` — Stage 8 Closure Table)

| ISS ID | Severity | Benchmark / Domain | Original Defect Summary | Stage 8 Verification Evidence | Final Status |
| :--- | :---: | :---: | :--- | :--- | :---: |
| **`ISS-001`** | **Major** | `T09` / `C3` | `merge_citations.py` XML XPath bug corrupted DOIs/PMCIDs on `[9]`, `[12]`, `[13]`. | Verified live-matched IDs in `citations_merged.json`, `zenodo_bundle/results/citations_verified.json`, and `manuscript_biorxiv.md` (`PMC11305298`, `PMC12145251`/`10.1016/j.jaci.2025.02.008`, `PMC10536146`/`10.3389/fimmu.2023.1250504`); `0` corrupted tokens remain (`CALC-012`). | **Closed (Stage 8 Verified)** |
| **`ISS-002`** | **Major** | `T01` / `T25` | 6 hardcoded Stage 1 preprocessing counts/ranges in Sec 2.2 disagreed with canonical JSON & raw `GSE197056_counts.matrix.gz`. | Verified all 6/6 dynamically injected values (`22,049`, `2.4051–13.7302`, `57,905`, `19,293`, `40,946`, `0.4046–14.7166`) match JSON verbatim (`CALC-002`). | **Closed (Stage 8 Verified)** |
| **`ISS-003`** | **Major** | `C3` / `T10` | 3 misattributed Introduction citations (`[31]` Dand GWAS for IgG1 exclusion; `[26,27]` for mast cells; `[29]` Mehta for `ITGA1+` TRM). | Verified exact Stage 8 citations: `[14,26,27]` Francis/Wang/Tontini (mast cells), `[28,29]` Emmanuel/Mehta (`CD8+CD49a+` TRM + Tregs), `[30]` Li + `[31–33]` Wiig & Tenstad / Reed / Eigenmann (ECM/IgG1 exclusion); Dand `40021644` absent from `.md`. | **Closed (Stage 8 Verified)** |
| **`ISS-004`** | **Major** | `C8` / `M10` | `README.md` missing from `SHA256SUMS.txt` (`26/27`); broken `figures/*.png` paths in `zenodo_bundle/manuscript/manuscript_biorxiv.html`; `--zenodo-doi` rebuild step needed pre-`bioRxiv`. | Verified `29/29` files hashed in `SHA256SUMS.txt` (`missing=[]`, `mismatches=[]`), `zenodo_bundle/manuscript/manuscript_biorxiv.html` uses `../figures/` (`4/4` resolve), and `--zenodo-doi` CLI workflow implemented (`CALC-013`). External Zenodo upload → DOI injection stays as the sole post-freeze `bioRxiv` condition. | **Closed (Stage 8 Verified)** |
| **`ISS-005`** | **Moderate** | `C8` | Leaked internal pipeline tag `` `[S8]` `` on line 116. | Verified `leaked_tags=[]`; replaced with `[37]` (`PMID:35573685`, L116). | **Closed (Stage 8 Verified)** |
| **`ISS-006`** | **Moderate** | `T22` / `C5` | Table 3 `GSE183047 P07 W48 Relapse` column mislabeled computed Arm 1A (`+0.580`) and Treg (`-0.021`) as `N/A`. | Verified Table 3 L125 & L128 now display `+0.580 (assay-blind for FOLR2)` and `-0.021 (flat at relapse)` (`CALC-011`). | **Closed (Stage 8 Verified)** |
| **`ISS-007`** | **Moderate** | `Mode 6` / `M10` | Abstract was `514` words (`> 500` `bioRxiv` portal cap). | Verified Abstract is `339` words (`< 500`), retaining both verdicts and Balanced-Exploratory Disclosure; `README.md` documents ORCID screening & OSF fallback (`CALC-014`). | **Closed (Stage 8 Verified)** |
| **`ISS-008`** | **Moderate** | `C6` / `A3` | `5/8` archived scripts hardcoded monorepo paths; missing `requirements.txt`. | Verified bundle-relative path fallback in `generate_pub_figures.py` & `build_publication_package.py` + `requirements.txt` archived in `zenodo_bundle/` (`CALC-015`). | **Closed (Stage 8 Verified)** |
| **`ISS-009`** | **Moderate** | `C5` / `C1` | Unlabeled one-sided `p = 1.10e-4` (L110); unarchived `25–64×` derivation and `GSE305818` `41/42` audit. | Verified L110 states `one-sided paired p = 1.10e-4, two-sided p = 2.20e-4`, L165 states `τ ∝ L² / D` (`25–64×`), and `zenodo_bundle/results/gse305818_metadata_audit.json` is archived and hashed (`CALC-006`, `CALC-015`). | **Closed (Stage 8 Verified)** |
| **`ISS-010`** | **Minor** | `C8` | Slight Fig 2C bar-label/error-bar overlap; Fig 3A `+0.1` pseudocount unstated. | Visually re-verified Fig 2C (`+0.32`/`+0.80` cleanly above error bars) and Fig 3A (`Myeloid FOLR2 [log10(CPM + 0.1), ticks in CPM]`). | **Closed (Stage 8 Verified)** |
| **`ISS-011`** | **Minor** | `Mode 6` / `C8` | Section 5 listed 6 of 8 scripts in `code/`. | Verified Section 5 (L174) lists all 8 scripts + `requirements.txt` + `gse305818_metadata_audit.json` (`CALC-015`). | **Closed (Stage 8 Verified)** |

---

## 11. Required Corrections (Acceptance-Blocking Items Only)

- **None (`0` open acceptance-blocking defects).** All `11/11` original audit issues (`ISS-001`–`ISS-011`), `FD-001`, `FD-002`, `FD-005`, reserved Zenodo DOI injection (`10.5281/zenodo.25612751`), and all Stage 8E–8G revisions are independently verified closed across `manuscript_biorxiv.{md,html,pdf}`, `zenodo_bundle/` (`36/36` files), and `psoriasis_relapse_zenodo_v1.0.0.zip` (`37/37` entries), with `check_artifact.py --stage external_manuscript` passing (`errors=0`).
- **Operational Upload Order (Human Author):** Upload `psoriasis_relapse_zenodo_v1.0.0.zip` (`4,105,096` B, MD5 `b16287cba0dd88986aa8ef01c734b6b5`) to the Zenodo draft and click **Publish** so `https://doi.org/10.5281/zenodo.25612751` resolves publicly, then upload `manuscript_biorxiv.pdf` (`2,954,923` B, MD5 `28f38fc7efd6ada85e86f72bc97f9cf3`) to `bioRxiv` (or OSF Preprints).

---

## 12. Future Development Register (Optional Enhancements — Never Release Blockers)

- **`FD-001` (`Closed in Stage 8B`):** Rewrote image paths inside `zenodo_bundle/manuscript/manuscript_biorxiv.md` from `figures/` to `../figures/` (`4/4` verified resolving).
- **`FD-002` (`Closed in Stage 8E`):** Added standalone bundle-relative `REPO_ROOT` support + archived `all_geo_soft_metadata.json` across `grade_test1_round1.py` and `grade_test1_round2.py`.
- **`FD-003`:** Deposit a companion supplementary table CSV/XLSX containing all 34 Stage 1 genes and 58 Stage 2 genes across all contrasts for one-click reviewer inspection.
- **`FD-004`:** Prepare a brief 1-paragraph `bioRxiv` cover note referencing ORCID `0009-0008-2340-5269`, computational re-analysis scope, and live Zenodo DOI `10.5281/zenodo.25612751` for smooth independent-researcher screening.
- **`FD-005` (`Closed in Stage 8F`):** Table 2 footnote (`manuscript_biorxiv.md` L118) now explicitly states `mean ± SE` beside both `GSE102725` values (`-0.077 ± 0.138, mean ± SE` and `-0.507 ± 0.495, mean ± SE`).

---

## 13. Limitations, Deviations (`DEV`), and Human-Review Gates

### Audit Deviations Log (`DEV-###`)

| DEV ID | Stage | Deviation Description | Impact on Verdict | Mitigation |
| :--- | :---: | :--- | :--- | :--- |
| **`DEV-001`** | Stage 3 / `A2` | Live NCBI PubMed XML verification covered all 4 GEO dataset PMIDs (`39114670`, `37272375`, `39978685`, `37781383`) plus Lipsitch 2010 (`PMID:20335814`), and live ClinicalTrials.gov API v2 verified `NCT06095115` W52 PASI 90/100 endpoints, while the remaining 35 cited references relied on Round 1 & Round 2 live Turn 1 audit records (`audit_turn1.md`) plus physical local-file checks (`100%` of `Retrieved Local Full Text` paths verified). | Bounded; Turn 1 live verification occurred within 72 hours (`2026-12-22`–`23`) and `A2` is recorded honestly as `Completed with limitations`. | Zero corrupted IDs or Turn 1 `UNVERIFIED` leaks remain. |
| **`DEV-002`** | Stage 6 / `A3` | Full raw re-download and re-execution of `grade_test1_round2.py` from live NCBI GEO FTP across all 111 10x matrices was not repeated in this pass. | Bounded; local `.npz` caches, raw `GSE197056_counts.matrix.gz`, `per_subject_log2FC` vectors, `gsm_provenance_manifest.json`, and `tier2_feasibility.json` verified downstream lineage (`A3` recorded as `Completed with limitations`). | Full analysis scripts and exact `SHA256SUMS.txt` (`36/36`) archived in `zenodo_bundle/`. |
| **`DEV-003`** | Stage 0 / `A0` | `manuscript_biorxiv.pdf` (`18` pages) was verified via binary header, page count, decompressed stream DOI/placeholder scan, byte sync, and HTML/4-PNG source visual inspection rather than rasterizing all 18 PDF pages into images. | Low; deterministically printed via headless Chrome from verified HTML (`0` stray `\*`) + 300 DPI PNGs. | Human author should do a quick visual skim of the final 18-page PDF before `bioRxiv` upload. |

### Human-Review Gates
1. **Zenodo → `bioRxiv` Upload Gate (Human Author):** Upload frozen `psoriasis_relapse_zenodo_v1.0.0.zip` (`MD5 b16287cba0dd88986aa8ef01c734b6b5`) to the Zenodo draft and click **Publish** to activate `10.5281/zenodo.25612751`, perform a quick visual skim of the frozen 18-page `manuscript_biorxiv.pdf` (`MD5 28f38fc7efd6ada85e86f72bc97f9cf3`), and submit to `bioRxiv` (or OSF Preprints).
2. **Independent Human Expert Review (`A4`):** Required prior to peer-reviewed journal publication or prospective clinical execution of `Test #2A`/`Test #2B`.

---

## 14. Final Decision and Stopping Declaration

- **Final Decision:**
  - **`FINAL DOCUMENT VERDICT = PASS at declared level`** (Frozen for immediate Zenodo draft upload of `psoriasis_relapse_zenodo_v1.0.0.zip` and—once Zenodo Publish activates `10.5281/zenodo.25612751`—direct `bioRxiv` / OSF Preprints submission of `manuscript_biorxiv.pdf`).
  - **`M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`** (`12/12` requirements met; `11/11` `ISS-001`–`ISS-011` + `FD-001`, `FD-002`, `FD-005` + Stage 8G metadata polish closed with zero regressions; `external_manuscript` `errors=0`; zero placeholders remaining).
- **Stopping Declaration (Signed at Stage 8G Final Release Freeze — `2026-12-25`):**
  > *"The defined acceptance criteria for this release have been met. No unresolved critical or major defects affecting the declared scope remain. Optional future enhancements are recorded separately and do not prevent release. This version is frozen unless a defined reopening trigger occurs."*
- **Defined Reopening Triggers:** (1) Reserved Zenodo DOI `10.5281/zenodo.25612751` changes or fails to activate on Zenodo Publish; (2) Discovery of any new post-freeze discrepancy in underlying NCBI GEO source matrices or cited clinical-trial records; (3) Substantive peer-review or `bioRxiv` screening feedback requiring scientific revision.

---

## 15. Audit Manifest and Framework Qualification

| Manifest Field | Recorded Value |
| :--- | :--- |
| **Audit Report Path** | `studies/psoriasis_relapse/publication/manuscript_biorxiv_sdvas_audit.md` |
| **Reserved Zenodo DOI** | `10.5281/zenodo.25612751` (`https://doi.org/10.5281/zenodo.25612751`) |
| **Frozen Manuscript Markdown (`v1.0.0`)** | `manuscript_biorxiv.md` (`78,655` B, `244` lines, MD5 `0b4791bc1d512a8f4f3001482a5030cf`, SHA-256 `2f3b62911de01caa919a8d1fa6b309500457e5d55a6eb1b62fd7bc1d06200d28`) |
| **Frozen Manuscript HTML (`v1.0.0`)** | `manuscript_biorxiv.html` (`106,339` B, `0` stray `\*`, MD5 `e9a5ea00096930e9abf827f55707d1fb`, SHA-256 `aa4d0dd77fa04cbb6e3dfae14807d2b6a7a17de1b4afff26f6ca922314508545`) |
| **Frozen Manuscript PDF (`v1.0.0`)** | `manuscript_biorxiv.pdf` (`2,954,923` B, `18` pp, **MD5 `28f38fc7efd6ada85e86f72bc97f9cf3`**, SHA-256 `edbd269c504f6c21f8cd72aa979bb3b4c2c7128f2a6c7265dbb34129629668e7`) |
| **Frozen Zenodo ZIP Archive (`v1.0.0`)** | `psoriasis_relapse_zenodo_v1.0.0.zip` (`4,105,096` B, `37` entries, `testzip=None`, **MD5 `b16287cba0dd88986aa8ef01c734b6b5`**, SHA-256 `eb450dc3d7321c79323059e55aea353ebbee01cd4bf924389ac52e64c5c6848a`) |
| **Frozen Zenodo Bundle (`zenodo_bundle/`)** | `36/36` files verified byte-for-byte against `SHA256SUMS.txt` (`0` missing, `0` extra, `0` mismatches) |
| **Audit Framework** | `SDVAS v2.2.1` (`.agents/skills/sdvas-audit/references/sdvas_v2_2_1_spec.md`) |
| **Framework Qualification (Separate from Document `A0–A4`)** | **`FRAMEWORK QUALIFICATION = Q2 — Benchmark-tested (deterministic gate & sidecar layer) / Q0 — Designed / unbenchmarked (LLM auditor recall)`** — Verified against `benchmarks/qualification_report.json` (`30/30` positive defect fixtures `T01–T30`, sensitivity `1.0`, false-pass rate `0.0`; `6/6` negative controls `NC1–NC6`, specificity `1.0`, false-positive rate `0.0`). LLM auditor recall itself remains `Q0`. |
| **Independent Verification Scripts Executed** | Stages 0–7: `sdvas_audit_verify.py`, `sdvas_audit_verify2.py` \| Stage 8: `sdvas_stage8_verify.py` \| Stages 8B–8D: `sdvas_stage8b_verify.py` \| Stage 8E: `sdvas_stage8e_verify.py` \| Stage 8F–8G: `sdvas_stage8f_verify.py` + independent `scipy.stats` Schoenfeld & exact `nct` + live CT.gov `NCT06095115` + direct `202/202` `SAMN`/`SRX` recount + Stage 8G `CITATION.cff`/`tier2_feasibility.{py,json}`/`SHA256SUMS.txt`/ZIP check + `check_artifact.py --stage external_manuscript` (`errors=0`) |
| **Deterministic Gate Command** | `.venv\Scripts\python.exe .agents/skills/abductive-discovery/scripts/check_artifact.py --stage sdvas_audit --file studies/psoriasis_relapse/publication/manuscript_biorxiv_sdvas_audit.md --round-dir studies/psoriasis_relapse/publication` |

---

### SDVAS Audit Self-Check Footer
- Target version, scope, and exact inspected coverage recorded without blanket unverified claims? `Yes`
- `A0–A4` assigned per component without self-awarding `A3` or `A4`, and `Q0–Q3` reported separately? `Yes` (`A0` & `A1` `Completed`, `A2` & `A3` `Completed with limitations`, `A4` `Not performed`; `Q2` deterministic gate / `Q0` LLM recall reported separately.)
- `FINAL DOCUMENT VERDICT` and `M10 INSTRUCTION COMPLIANCE` reported separately and fail-closed? `Yes` (`FINAL DOCUMENT VERDICT = PASS at declared level`; `M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`.)
- Zero false-certification wording (`guaranteed accurate`, `scientifically certified`, `fully proven`)? `Yes`
- Any rule skipped or compressed? `None` (All Stages 0–8G executed; bounded deviations `DEV-001`–`DEV-003` logged transparently in Section 13.)
