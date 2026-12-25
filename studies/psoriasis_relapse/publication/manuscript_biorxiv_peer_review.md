# INDEPENDENT ADVERSARIAL PEER REVIEW REPORT (STAGE 5.5)

**Target Manuscript:** `studies/psoriasis_relapse/publication/manuscript_biorxiv.md` (*Multi-Trial Bulk and Single-Cell Re-Analysis of Post-IL-23p19 Blockade Psoriasis Skin: Bulk Resolution Ceilings, Non-Detection of Week 48 CCL19/CCR7 and ZFP36/ZIST Persistence, and Across-Study Under-Recovery of FOLR2+ Macrophages in Crawl-Out scRNA-seq*)  
**Figures Reviewed:** `figures/fig1_study_design_and_gates.png` through `figures/fig4_month7_tcell_and_wetlab_blueprint.png`  
**Public Archive Audited:** `studies/psoriasis_relapse/publication/zenodo_bundle/` (`README.md`, `LICENSE*`, `CITATION.cff`, `requirements.txt`, `SHA256SUMS.txt`, `protocols/`, `results/`, `code/`, `manuscript/`) plus `results/tier2_feasibility.json` and `results/gsm_provenance_manifest.json`  
**Review Standard:** Selective Translational Immunology / Computational Biology Journal (*Nature Medicine* / *Immunity* / *JCI*)  
**Review Round:** Re-Review #2 (Comprehensive Post-External-Revision Verification Across All 7 Axes)  
**Blinding Status:** Strictly blinded to internal discovery-round drafts and internal SDVAS audit reports.

---

## 1. Executive Assessment & Decision

PEER REVIEW DECISION = ACCEPT

### Post-Revision Assessment & Summary of Verified Checks
This revised preprint, its four publication figures, and its companion Zenodo reproducibility archive (`36/36` files cryptographically verified against `SHA256SUMS.txt`, zero errors) now satisfy high-tier translational immunology and computational reproducibility standards across **all seven adversarial review axes** with **zero open Major Concerns**.

Key methodological and editorial upgrades verified directly in the revised manuscript, figures, JSON manifests, and Python scripts:
1. **Clinical Endpoint & Trial Denominator Fidelity (Axis 1):** Introduction (L27) and Discussion (L166) cleanly separate VOYAGE 2 (`NCT02207244`, 44-week withdrawal W28->W72, `11.5%` PASI 90 maintenance among `n = 181` withdrawn vs. `86%` among `n = 193` continuous) from GUIDE Part 3 (`NCT03818035`, 152-week withdrawal W68->W220 among `N = 273` Super Responders, `~2.93%` pooled `PASI < 3`), and report both primary ICONIC-LEAD (`NCT06095115`) 28-week withdrawal endpoints side by side: Week 52 PASI 90 maintenance `20.9%` (`n = 129`) vs. `84.4%` (`n = 128`, median loss `10.1` weeks, IQR `5.4–25.2`) and Week 52 PASI 100 maintenance `9.8%` (`n = 82`) vs. `74.0%` (`n = 73`), while explicitly distinguishing whole-body PASI/sPGA relapse from anatomically mapped exact-site recurrence (L15, L27, L177).
2. **Cross-Cohort vs. Longitudinal Restraint & Nested Subset Transparency (Axis 2):** Week 16 ARROW RNA-seq (`GSE197056`) vs. Week 48 VOYAGE 1 microarray (`GSE252029`) `ZIST` contrasts are framed strictly as cross-cohort comparisons across independent trials, patients, and platforms rather than longitudinal within-patient kinetics (Abstract L19; Results L103, L107; Fig 2B; Discussion L166; Limitations L184). `GSE252029` is explicitly identified as the sole Week 48 IL-23p19 bulk cohort (L106, L184), and nested Molecular Responder (MR) and overlapping Pooled Guselkumab (`n = 22`, containing `n = 13` continuous) subsets are clearly disclosed as secondary sensitivity strata rather than independent replication cohorts (Methods L50; Results L106–107; Table 2 L118).
3. **Causal Boundaries & Single-Cell Rigor (Axes 3 & 6):** Across-study crawl-out vs. enzymatic `FOLR2` comparison now reports exact verified ratios (`86.67 / 0.141 = 615×` ratio of cohort means; `36.85 / 0.915 = 40.3×` min enzymatic vs. max crawl-out; L19, L132–134, Fig 3A) and explicitly caveats `GSE228421`'s un-decontaminated `skin_default` cross-lineage co-expression alongside paired split-biopsy requirements (L134, L174, L184). Section 2.3 (L57–64) strictly separates cell-level QC rates from library-warning proportions (`GSE278330`: `1,955/118,381 = 1.651%` cells vs. `2/63 = 3.17%` libraries; `GSE183047`: `1,226/42,427 = 2.890%` vs. `4/28 = 14.29%`; `GSE228421`: `65,596/239,418 = 27.398%` vs. `19/20 = 95.00%`), explicitly notes that `0/239,418` (`0.000%`) high-MAD outliers do **not** imply zero biological doublets (L60), and scopes broad transcript gates (`Gated_T_Cells`, `Gated_Myeloid_Cells`) strictly to transcript-level observations (`ITGA1`, `FOXP3`, `FOLR2`; L62–64, L150–152, Table 3, Fig 4A).
4. **Internally Protocol-Locked Architecture & Tier-2 Feasibility Integrity (Axis 4):** All instances of `"pre-registered"` were replaced (`0` remaining in manuscript) with accurate **"internally protocol-locked sequential adaptive analysis"** framing backed by verified SHA-256 prefixes of both archived lockfiles (`310193084210` for Round 1; `b61591280dbd` for Round 2; L45, L184), strictly separated from unregistered proposed prospective wet-lab protocols (`Test #2A` and `Test #2B`, L176–181). Independent recomputation confirms every power, EPV, MDE, and disjoint CI-partition metric in `code/tier2_feasibility.py` and `results/tier2_feasibility.json`:
   - `Test #2A`: exact-site anatomically mapped recurrence primary endpoint vs. whole-body PASI secondary endpoint; reverse-coded `-z(FOLR2+)` deficit aligning all 3 primary risk scores to `HR > 1.0`; separate single-biomarker Firth/Ridge-penalized Cox models with Holm-Bonferroni (`alpha/3 = 0.0167`) + Uno IPCW time-dependent AUC; two-stage cohort design (`N = 40`, `28–32` events, `EPV = 10.0` screening vs. `N = 65–80`, `48–57` events required for `>= 80%` power to exclude `HR > 1.50` under true null and support 5 covariates at `EPV = 9.3`); disjoint `HR >= 1.80` (CI `> 1`, Holm `p < 0.05`) vs. `upper 95% CI <= 1.50` & Uno `AUC <= 0.60`.
   - `Test #2B`: explicitly labels paired log-ratio `SD = 0.20–0.25` as an **unvalidated preliminary planning assumption** (neither Ref 39 nor Ref 40 validates human papillary dermal IgG1 `Shadow_IgG` repeatability), mandates an analytical qualification + `n = 3–4` human pilot before main-cohort sizing, verifies exact non-central *t* 80%-power MDE (`1.16–1.21×` at `n = 16`, `1.20–1.25×` at `n = 12`), and enforces the strictly disjoint `1.20` CI threshold rule.
5. **Sample-Level `GSM`, `SAMN`, and `SRX` Non-Overlap Provenance (Axis 5):** Verified `443/443` unique GSM accessions, `202/202` unique `BioSample` (`SAMN`) and `SRA Experiment` (`SRX`) identifiers across all public-SRA cohorts (`111` `GSE197056` + `63` `GSE278330` + `28` `GSE183047`), `0` pairwise GSM/SAMN/SRX/title overlaps, and explicit exclusion of `GSE278330_Re-used_processed_data_GSE151177_GSE183047.tar.gz` (L47; `results/gsm_provenance_manifest.json`).
6. **Presentation, Figures & Standalone Archive Readiness (Axis 7):** Visual inspection of all four figures (`fig1`–`fig4`) confirms print-scale legibility, accurate updated titles/legends/annotations, and zero overlapping text; `README.md` features clean separated `bash` fences and an explicit `SHA256SUMS.txt` self-exclusion note; `citations_verified.json` is 1:1 with `40/40` inline citations and References 1–40 (Ref 19 clarifying `published online 2026; issue 2027`); Abstract is `450` words (`<= 500`); and all `10` scripts in `zenodo_bundle/code/` plus `36/36` SHA-256 hashes pass verification cleanly.

---

## 2. Seven-Axis Review Matrix

| Axis | Review Dimension | Rating | Manuscript / Archive Locators | Re-Review #2 Verification |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **Clinical & Endpoint Scope Fidelity** | **Pass** | Abstract L15; Intro L27, L29; Discussion L166; Refs 1–4, 20–24 | VOYAGE 2 vs. GUIDE Part 3 cleanly separated; ICONIC-LEAD `NCT06095115` reports both W52 PASI 90 (`20.9%` [`n=129`] vs. `84.4%` [`n=128`]) and PASI 100 (`9.8%` [`n=82`] vs. `74.0%` [`n=73`]) across 28-week withdrawal (W24–W52); whole-body vs. exact-site recurrence cleanly delineated. |
| **2** | **Inferential Restraint on Null / Inconclusive Results** | **Pass** | Abstract L19–21; Methods L50; Results L103–118, L149–154; Discussion L165–166; Limitations L184 | Zero unhedged overclaims; W16 ARROW vs. W48 VOYAGE 1 `ZIST` framed strictly as cross-cohort across independent trials/platforms; `GSE252029` identified as sole W48 bulk cohort; nested MR and overlapping Pooled subsets disclosed; `GSE102725` ECM `Delta_rebound = +0.430` decomposed in Table 2 L118. |
| **3** | **Study-Design Causal Boundaries** | **Pass** | Abstract L19; Results L128–134; Fig 3A; Discussion L174, L184 | Observational across-study crawl-out vs. enzymatic framing maintained with exact `615×` mean and `40.3×` min/max `FOLR2` ratios, explicit `GSE228421` `skin_default` contamination caveat, and paired split-biopsy requirement for causal isolation. |
| **4** | **Registration & Decision-Rule Integrity** | **Pass** | Abstract L17; Methods L45; Discussion L176–181; Limitations L184; Fig 4C; `results/tier2_feasibility.json`; `code/tier2_feasibility.py` | Internally protocol-locked sequential adaptive framing (verified lockfile SHA-256 prefixes `310193084210` & `b61591280dbd`; `0` `"pre-registered"` overclaims) separated from unregistered `Test #2A`/`Test #2B`; `Test #2A` sign-aligned (`-z(FOLR2+)`), exact-site primary endpoint, two-stage EPV/power (`N=40` screen vs. `N=65–80` / `E=48–57` confirmatory), disjoint `HR >= 1.80` vs. `upper CI <= 1.50` + Uno AUC `<= 0.60`; `Test #2B` unvalidated `SD` disclosure, mandatory `n=3–4` pilot, verified non-central *t* MDE `1.16–1.21×` (`n=16`), disjoint `1.20` CI rule. |
| **5** | **Sample Provenance & Non-Overlap Audit** | **Pass** | Abstract L17; Methods L47; Table 1 L87–96; `results/gsm_provenance_manifest.json` | Verified `443/443` unique GSMs and `202/202` unique public-SRA `SAMN`/`SRX` records (`0` pairwise overlaps across all 6 series; `0` shared GSM/SAMN/SRX/titles between `GSE278330` and `GSE183047`; `GSE278330_Re-used_processed_data_GSE151177_GSE183047.tar.gz` explicitly excluded). |
| **6** | **Statistical, QC & Methodological Reproducibility** | **Pass** | Methods L57–75; Results L129–134, L150–152; `code/bio_stats.py`; `code/grade_test1_round2.py`; `code/tier2_feasibility.py` | Separate cell-level vs. library-level QC denominators verified (`1,955/118,381 = 1.651%` vs. `2/63 = 3.17%`; `65,596/239,418 = 27.398%` vs. `19/20 = 95.00%`); `0%` high-MAD outliers ≠ zero doublets explicitly stated; transcript-level wording applied across `ITGA1`/`FOXP3`/`FOLR2`; operational Lipsitch adaptation (`B2M`/`GAPDH` caveats) and gene-set permutation scope clearly specified; independent check confirms all `tier2_feasibility.py` formulas. |
| **7** | **Presentation, Citation Hygiene & Archive Portability** | **Pass** | Section 2.5 L78; Section 5 L190; Refs 1–40; Figs 1–4; `zenodo_bundle/README.md`; `SHA256SUMS.txt` | All 4 figures visually verified crisp and legible; `40/40` inline-to-reference 1:1 mapping; Ref 19 online-2026/issue-2027 date intact; Abstract `450` words (`<= 500`); October 2026 openRxiv/`bioRxiv` affiliation-screening note included; `README.md` clean bash blocks + `SHA256SUMS.txt` self-exclusion note; `36/36` SHA-256 hashes verified cleanly across all 10 scripts and outputs. |

---

## 3. Major Concerns (Blocking Revision Required)

None.

---

## 4. Minor Concerns & Presentation Improvements

None.

All prior minor concerns (`REV-MIN-001`–`007`) are verified **CLOSED** (`0` open Major, `0` open Minor):
- **`REV-MIN-006` (CLOSED):** `zenodo_bundle/CITATION.cff` (L2, L4) now reads *"internally locked protocols"* / *"Internally Locked Protocols"*, matching the manuscript, `README.md`, and Figure 1B uniformly.
- **`REV-MIN-007` (CLOSED):** `code/tier2_feasibility.py` (L168) now injects `E>={e_eq_unadj}-{e_eq_adj}` programmatically, yielding `E>=48-57` in both root and bundled `results/tier2_feasibility.json` (L78) in exact agreement with `required_events_80pct_falsification_r2_0_15 = 57` (L72) and manuscript L179; `SHA256SUMS.txt` re-verified `36/36` (`0` mismatches, `0` missing, `0` unlisted).

---

## 5. Standalone Archive & Reproducibility Spot-Check

| Archive Verification Item | Outcome | Direct Evidence Inspected |
| :--- | :---: | :--- |
| **Protocol Lockfile SHA-256 Prefixes** | **PASS** | `protocols/test1_protocol_lock_round1.json` -> `310193084210...` (matches L45); `protocols/test1_protocol_lock_round2.json` -> `b61591280dbd...` (matches L45). |
| **GSM + BioSample (`SAMN`) + SRA (`SRX`) Provenance** | **PASS** | `results/gsm_provenance_manifest.json` (root == bundle): `443/443` unique GSMs (`332` bulk + `111` scRNA-seq), `202/202` unique `SAMN` and `SRX` across `GSE197056` (`111`), `GSE278330` (`63`), and `GSE183047` (`28`); `0` pairwise GSM/SAMN/SRX/title overlaps; `GSE278330_Re-used_processed_data_GSE151177_GSE183047.tar.gz` excluded. |
| **Tier-2 Feasibility Math Verification** | **PASS** | Independently recomputed all Schoenfeld MDEs (`1.641–1.698`, `1.772–1.843`, `1.860–1.941`, `2.693–2.883`, `3.139–3.397`), null-falsification event counts (`48` unadj / `57` at `R² = 0.15`), Stage 1 null probabilities (`0.603` / `0.535`), and exact non-central *t* paired ratios (`1.162–1.206×` at `n=16`; `1.195–1.249×` at `n=12`) — 100% agreement with `results/tier2_feasibility.json` and manuscript L177–181. |
| **SHA-256 Integrity Manifest & Archive Packaging** | **PASS** | `SHA256SUMS.txt`: `36/36` files verified (`0` bad hashes, `0` missing, `0` unlisted); `README.md` has clean separated `bash` blocks and explicit `SHA256SUMS.txt` self-exclusion note; `zenodo_bundle/manuscript/manuscript_biorxiv.md` matches root manuscript identically after `figures/` -> `../figures/`. |
| **Licenses, Citations & Figures** | **PASS** | Dual licenses (`LICENSE`, `LICENSE-MIT.txt`, `LICENSE-CC-BY-4.0.txt`) match `README.md` and Section 5; `40/40` inline citations map 1:1 to `References 1–40` and `results/citations_verified.json`; Ref 19 displays `published online 2026; issue 2027`; Abstract = `450` words (`<= 500`); all 4 figures visually verified crisp and consistent with prose. |

---

### Peer Review Self-Check Footer
- Audited strictly blind to internal discovery-round drafts and SDVAS reports? Yes
- All 7 adversarial review axes interrogated with concrete locators? Yes
- Fail-closed decision obeyed (`ACCEPT` only if zero open `REV-MAJ-###` concerns)? Yes
- Any rule skipped or compressed? None
