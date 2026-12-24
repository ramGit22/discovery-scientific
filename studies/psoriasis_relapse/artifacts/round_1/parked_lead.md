# PARKED LEAD RECORD

> **Round 1 Handoff (`psoriasis_relapse`) — Engine 4 Test #1 Verdict: `BORDERLINE / INCONCLUSIVE` (Park Rule Enforced).**
> **Hypothesis Status:** **`NOT FALSIFIED — Untested with Available Data`**
> **Evidence State:** `Analysed (Multi-Cohort / Cross-Modal Triangulated — Inconclusive)` across `GSE252029` (`181` samples / `39` subjects), `GSE197056` (`111` samples / `40` subjects), and `GSE102725` (`40` samples / `10` subjects) — all full-thickness bulk skin biopsies (`0` single-cell QC cells). `VALIDITY GATE = PASS`; `SPECIFICITY CALIBRATION = PASS`.

---

## 1. Parked Leads Preserved (Never Falsified by Bulk Resolution Limits)

1. **Parked Lead A — Model 1 (Narrowed Focal Spatial Myeloid/Mast-Cell Sanctuary):**
   - *Core Claim Preserved:* Incomplete per-patient extinction of **focal perivascular `IL4I1+CD200+CCR7+` (`IL23A+IL12B+`) DCs** and/or **refractory dermal `TPSAB1+`/`CPA3+`/`KIT+` mast-cell micro-hubs** in resolved W52/W68 PASI-100 former-plaque dermis drives exact-coordinate relapse after IL-23p19 mAb withdrawal, incrementally above trough PK, BMI, ADA, and prior withdrawals.
   - *Component Narrowed Out by Test #1A/#1B (Do Not Re-Test in Bulk Skin):* Bulk full-thickness group-mean persistence of Sub-module 1a (`CCL19`/`CCR7`/`LAMP3`/`IL4I1`/`CD200`/`IL23A`/`IL12B`) at W48 guselkumab is **refuted** (`-0.1324` Cont `n=13`, `-0.1926` Cont MR `n=11`, `p_perm = 0.994–1.000` in `GSE252029`; `-0.1269` in `GSE197056` GUS MR `n=9`; `-0.1204` in `GSE102725` V9 `n=10`), independently replicating `[P1]` (`PMC13293287`). Meanwhile, Sub-module 1b (Mast Cell) reached reproducible permutation-specific intermediate elevation (`+0.2435` Cont / `+0.3188` Cont MR, `p_one = 0.0426`, `p_perm = 0.0010` in `GSE252029`; `+0.4445` full / `+0.7986` MR in `GSE197056` SEC; `+0.1608`, `p_perm = 0.0140` in `GSE102725` V9), yet fell just shy of `+0.35` in `GSE252029` GUS, diverged in `GSE197056` W16 GUS (`+0.0457`), and showed active-plaque baseline inversion (`-0.527` / `-0.499`) implicating epidermal-mass dilution in bulk biopsies.
2. **Parked Lead B — Model 3 Wildcard (`Q-A4` Repaired Pericellular ECM/GAG IgG1 "Drug Shadow"):**
   - *Core Claim Preserved:* Localized pericellular GAG/proteoglycan/`COMP`/`COL1A1`/`VCAN`/`LOXL2` ECM crowding (`~31%` solids) in resolved former-plaque papillary dermis creates a kinetic hindered-diffusion + local TMDD `150 kDa` IgG1 "Drug Shadow" ($K \cdot D_{\text{eff}} \approx 2.45\times$, `~36 d` local washout advance) relative to adjacent NL skin.
   - *Test #1A/#1B Status:* In `GSE252029` W48 guselkumab, `8/8` ECM genes stayed positive (`+0.1587` Cont `p_perm = 0.0020`; `+0.1871` Pooled `p_one = 0.0049, p_perm = 0.0020`; `+0.1058`/`+0.1294` MR) and replicated strongly on Secukinumab (`+0.3074`/`+0.3950` in `GSE197056`; `+0.4582`, `p_perm = 0.0010` in `GSE102725` V9), yet diverged in sign in `GSE197056` W16 guselkumab (`-0.0373` full / `-0.2860` MR; `COMP +1.041` & `COL1A1 +0.794` UP vs. `DCN -0.649` & `HAS2 -0.468` DOWN). Active ECM mRNA was neither confirmed (`>= +0.35` cross-cohort GUS) nor refuted (`< +0.15` & `p_perm >= 0.10`), and passive low-turnover ECM protein persistence cannot be measured by bulk RNA.

---

## 2. Why Untestable In Silico (Exact Structural Boundaries Verified)
1. **Bulk-Tissue Rare-Cell Dilution:** In `GSE197056` bulk skin RNA-seq (`111` samples), `IL23R` is detected (`CPM >= 0.5`) in only **`0.9%` (`1/111`)** of samples and `IL12B` in only **`27.9%` (`31/111`)** of samples — proving bulk full-thickness biopsy mRNA lacks sensitivity to quantify rare focal perivascular `IL4I1+CD200+CCR7+` `IL12B+` DCs or `IL23R+` T17 cells.
2. **Epidermal-Thickness Compositional Confounding:** Dermal mast-cell transcripts (`TPSAB1`/`CPA3`/`KIT`) are negatively shifted (`-0.527` / `-0.499`) in hyperproliferative active plaques (`LS_BL vs NL_BL`) and rise during epidermal thinning, preventing bulk mRNA from separating true dermal mast-cell accumulation from shifts in dermal-to-epidermal RNA mass fraction.
3. **Zero Public W52 Biopsy + W100 Clinical Relapse Linkage:** Live NCBI GEO audit confirmed **zero** public datasets combine W52/W68 IL-23p19i resolved-skin biopsies with individual W100–W220 off-drug clinical relapse outcome labels (`GSE305818` KNOCKOUT lacks W100 outcome labels in GSM metadata).
4. **mRNA Cannot Measure Interstitial IgG1 Partitioning (`Shadow_IgG`):** Passive dermal ECM protein crowding (multi-year collagen/proteoglycan half-life) and free `150 kDa` IgG1 interstitial concentration require direct physical fluid measurement (`dOFM` + LC-MS/MS), not bulk transcriptomics.

---

## 3. Next Decisive Test (Pre-Registered Tier 2 Wet-Lab Falsifiers)
- **For Parked Lead A (Model 1 vs. Model 2 — `Test #2A`):** Multiplex FFPE spatial profiling (10x Xenium / PhenoCycler + RNAscope for `IL23A`, `IL12B`, `CCR7`, `IL4I1`, `CD200`, `CCL19`, `TPSAB1`, `CPA3`, `KIT`, `KLRB1`, `ZFP36`, `ZFP36L2`, `CD8A`, `CD4`, `CD34`) on **`N >= 40` archived human W52/W68 PASI-100 former-plaque vs. adjacent NL biopsies** from IL-23p19i withdrawal cohorts (e.g., KNOCKOUT / GUIDE / VOYAGE 2 biobanks) stratified by W100–W220 exact-site clinical relapse, normalized per `mm²` of papillary/upper-reticular dermis (eliminating epidermal-mass confounding) and adjusted for trough PK, ADA, BMI, and prior withdrawals.
  - **Falsification Boundary:** Adjusted relapse `HR <= 1.25` (`p > 0.10`, `AUC <= 0.58`).
- **For Parked Lead B (Model 3 Wildcard `Q-A4` — `Test #2B`):** Paired human dermal open-flow microperfusion (`dOFM` `[P7]` `PMID:41276181`, `PMID:38986055`) + LC-MS/MS in **`n = 12–16` steady-state PASI-100 guselkumab/risankizumab patients** sampling paired former-plaque vs. adjacent NL papillary dermis (`~0.6–0.8 mm`) at trough with a co-perfused `<2 kDa` internal size tracer (`inulin` / `1.5 kDa` FITC-dextran). Rodent skin remains formally disqualified (`25–64x` diffusive timescale mismatch).
  - **Falsification Boundary:** Paired `Shadow_IgG <= 1.20` (upper 95% CI `< 1.40`).

---

## 4. Re-Entry Trigger
Re-open this study for computational Engine 4 re-grading **ONLY** upon availability of one of the following:
1. Patient-level W100–W220 clinical relapse/remission metadata linked to **`GSE305818` / Zenodo `IL23` 10x Xenium spatial data** (`[P1]` KNOCKOUT cohort) or an equivalent W52/W68 IL-23p19i single-cell/spatial withdrawal biobank; OR
2. Empirical wet-lab results from **`Test #2A`** (dermal-area-normalized spatial perivascular DC/mast-cell density vs. W100–W220 relapse) or **`Test #2B`** (paired human dOFM `Shadow_IgG` measurements); OR
3. Explicit user authorization of a single Round 2 in-silico spatial/single-cell pivot (within the strict 2-round cap) analyzing dermal-compartment-normalized mast-cell/DC spatial localization in `Zenodo IL23` Xenium without clinical relapse labels.
