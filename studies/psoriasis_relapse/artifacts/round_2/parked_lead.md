# PARKED UNMEASURED WHITE SPACE LEAD — ROUND 2 OF 2 MAX (`psoriasis_relapse`)

- **Study:** `psoriasis_relapse`
- **Round:** `Round 2 of 2 MAX` (Final Computational Discovery Round — Strict 2-Round Mutation Cap Reached)
- **Date:** `2026-12-24`
- **Disposition:** **`PARK`** (`NOT FALSIFIED — Untested with Available Data` — *Absence of Evidence ≠ Evidence of Absence*)
- **Pre-Registered Test #1 Verdict:** **`INVALID / QC FAILED`** (`artifact_4_grade.md` | `grade_test1_results.json`)
- **Epistemic Status:** `Analysed (Multi-Cohort / Cross-Modal Triangulated — Inconclusive / QC Failed)`
- **External Release Status:** Internal parked research dossier (NOT a wet-lab collaborator pitch; do NOT send externally without completing Stage 4.5 `pilot_feasibility.py` + Stage 5 SDVAS v2.2.1 assurance).

---

## 1. Parked Hypotheses (Not Falsified — Routed to Wet-Lab Test #2)

1. **Primary Parked Lead — Repaired Model 1 (*Cell-Intrinsic Dermal `FOLR2+` Macrophage Brake Deficit & Rare Poised `KLRB1+`/`IL23R+`/`CXCR6+` T17 Disinhibition*):**
   - **Why Parked (Not Rejected):** In held-out risankizumab Week 28 scRNA-seq (`GSE278330`, `117,448` `All_QC_Cells` across `63` samples; `13,188` `Gated_T_Cells` [`11.23%` of `All_QC_Cells`], `5,796` `Gated_Myeloid_Cells` [`4.93%` of `All_QC_Cells`]), **both pre-registered capture floors failed**, and the myeloid housekeeping null panel failed catastrophically (`-1.3707` vs. `|log2FC| < 0.25`) because `Psoriasis07` yielded **`0`** `Gated_Myeloid_Cells` at `PostTx_W28_LS`. Specifically, non-enzymatic skin-emigration crawl-out (`GSE278330`, `GSE183047`) is quantitatively **assay-blind** to sessile dermal `FOLR2+` macrophages (`FOLR2 CPM > 0` in only **`2/8`** `GSE278330` `PreTx_NL` myeloid pseudobulks [`0–3` raw UMIs] and **`2/10`** `GSE183047` `Control01–10` controls), directly confirming `[S8]` (`PMC9096112`). In stark contrast, full-thickness enzymatic `GSE228421` (`239,016` `All_QC_Cells` across `20` samples; `15,033` `Gated_Myeloid_Cells` [`6.29%` of `All_QC_Cells`]) detected `FOLR2` in **`5/5` (`100%`) `BL_NL` donors (`36.85–185.75` CPM)** and replicated baseline active-plaque depletion (`FOLR2 BL_LS / BL_NL = -0.6919`, `MRC1 = -0.6441`, `CD163 = -0.7514`; `[S3]` `PMC13830431`), yet Day 14 was too early for clinical/molecular clearance (`GSE228421` Validity Gate `FAIL`: `mean = -0.6171`, `2/5 <= -1.0`). Thus, **W28–W52 full-thickness dermal `FOLR2+` macrophage recovery remains completely unmeasured in human skin.**
2. **Secondary Quarantined Exploratory Lead — Repaired Model 3 Wildcard (`Q-STD-1`: *Active `IGFBP7hi` `C1`/`C2` Capillary EC Luminal Glycocalyx Erosion*):**
   - **Why Parked (Low Priority Secondary Arm Only):** Zero W28–W52 full-thickness human endothelial glycocalyx ($h_g$) or TEM datasets exist (`GSE278330` and `GSE183047` contain `0` ECs). However, exploratory early-kinetic EC data in `GSE228421` (`16,543` `Gated_EC_Cells`, `6.92%` of `239,016` `All_QC_Cells`) **further lower Model 3's prior** (alongside Turn 1 `[P8]` `PMC7619278` and `[P9a]` `PMID:41175846`), as detailed in the Balanced-Exploratory Disclosure below.

---

## 2. Exact Diagnostic Summary & Balanced-Exploratory Disclosure (All `398,594` QC Cells)

Every disqualifying caveat from `grade_test1_results.json` (`summary_manifest`) is disclosed verbatim alongside exploratory findings so no future researcher over-interprets QC-failed data:

- **Combined Programmatic Totals (`grade_test1_results.json`):** `398,594` `All_QC_Cells` across `111` GSM samples (`GSE278330`: `117,448` / `63`; `GSE183047`: `42,130` / `28`; `GSE228421`: `239,016` / `20`).
- **Pre-Registered Gate Failures (`OFFICIAL VERDICT = INVALID / QC FAILED`):**
  1. `VALIDITY GATE = FAIL` overall: `GSE278330` primary `n = 9` **PASS** (`-1.2046`, `p_one = 0.00182`, `8/9` neg), **but** `GSE183047` `n = 4` **FAIL** (`-0.9179`, `1/4 <= -1.0`; `IL17A = -2.3643` in `4/4` offset by `IL22 = +0.3804`) and `GSE228421` Day 14 `n = 5` **FAIL** (`-0.6171`, `2/5 <= -1.0`: `P1/P5` cleared while `P2–P4` remained active).
  2. `GSE278330` Capture Floors **FAIL**: Myeloid `>= 50` in `1/8` trios (`Psoriasis07` = `0` W28 myeloid cells) & `FOLR2 > 0` in `2/8` `PreTx_NL` (`Arm 1A = ASSAY-BLIND IN CRAWL-OUT`); T cells `>= 100` in `2/8` trios (`PreTx_NL` = `4–32` `Gated_T_Cells` in `6/8` trios, compounded by ambient `LYZ` soup — `10.30%` cross-lineage rate in `GSM8544932`, `69.9%` `LYZ+` `All_QC_Cells`).
  3. `SPECIFICITY CALIBRATION = FAIL`: `GSE278330` Myeloid housekeeping null = `-1.3707` (`|>= 0.25|`; `GSE183047` myeloid HK = `+1.2858`), `[S8]` stress shifts (`T = -0.5745`, `M = -1.4468`) exceeded Model 1 shifts, and all decile-matched permutations were null (`Arm 1A p_perm = 0.5954`; `Arm 1B p_perm = 0.8052`; `Model 2 TRM p_perm = 0.4046`).
- **Sobering Exploratory Signals (Strict Balanced Disclosure — NOT Proof, Used to Prioritize Test #2):**
  1. **Arm 1B (Poised T17) Underperformed Model 2 (`ITGA1+` TRM) in Clean-HK T Cells:** Within `GSE278330` `Gated_T_Cells` (where T-cell housekeeping null passed cleanly at `-0.0701`), Arm 1B showed near-zero W28 persistence (`+0.1190`, `p_perm = 0.8052`, `IL23R = -0.3420`, `Delta_frac(KLRB1+IL23R+ | Gated_T_Cells) = -0.0014`, `0.26%` vs `0.39%`), whereas **Model 2 TRM** showed `+0.4812` (`ITGA1 = +1.8781`, `Delta_frac(ITGA1+ | Gated_T_Cells) = +0.0502`, `10.09%` vs `5.07%` in `6/8` donors; `GZMB = +1.1181`) alongside preserved `FOXP3+` Tregs (`+0.9093`, NB-GLM `p = 0.00377`). In `GSE183047` `Psoriasis07` W48 clinical relapse (`PASI 5.7` vs W12 `PASI 0`), Arm 1B stayed flat (`+0.0225`) while Model 2 TRM (`+0.3810`, `IFNG = +2.0899`) and acute `IL17A` (`+4.3972`) surged.
  2. **Arm 1A Early Full-Thickness Kinetics (`GSE228421`):** Within full-thickness `Gated_Myeloid_Cells`, `FOLR2` depleted at baseline (`-0.6919`) and already normalized `52.93%` by Day 14 (`-0.3257`), whereas pan-M2 brake markers `MRC1` (`-0.6441 -> -0.6619`, `-2.77%` norm) and `CD163` (`-0.7514 -> -0.7381`, `+1.77%` norm) showed zero Day-14 recovery (`Arm 1A panel = -0.4351`). Future Test #2 tissue staining MUST quantify **`FOLR2`, `MRC1`, and `CD163`** jointly in `CD68+` dermal macrophages rather than relying on `FOLR2` alone!
  3. **Model 3 Exploratory EC Kinetics (`GSE228421` `Gated_EC_Cells`):** Core-5 EC panel (`IGFBP7`, `ICAM1`, `PRCP`, `LGALS1`, `HLA-DQA2`) was **not elevated at baseline** (`BL_LS / BL_NL = -0.0272`; `ICAM1 = -0.5038`, `HLA-DQA2 = -0.8950`), `SDC1` mRNA was **elevated** (`+0.6668 -> +0.5781`, opposite to transcriptional loss), and only `EC HPSE` (`+0.9898 -> +0.7308`, `26.2%` norm) and `IGFBP7` (`+0.3188 -> +0.3176`) remained positive. Model 3 should NOT receive standalone wet-lab funding unless piggybacked onto already-collected W28–W52 biopsies.

---

## 3. Closed Computational Assays (Do Not Repeat)

- **Whole-skin bulk biopsy mRNA (`GSE252029`, `GSE197056`, `GSE102725`):** Closed in Round 1 (`99.1%` `IL23R` dropout; dermal fibroblast masking of `ITGA1`/`ITGAE`/`IGFBP7`; epidermal mass dilution).
- **Non-enzymatic skin-emigration crawl-out scRNA-seq (`GSE278330`, `GSE183047`):** Closed in Round 2 as structurally assay-blind to sessile dermal `FOLR2+` macrophages and severely under-powered in `PreTx_NL` / cleared `PostTx` immune cell yields under ambient-`LYZ` filtering.
- **Early Day-14 full-thickness scRNA-seq (`GSE228421`):** Closed in Round 2 as an insufficient timepoint for W28–W52 deep remission persistence (`3/5` donors still PD-active at Day 14).

---

## 4. Single Decisive Next Wet-Lab Step (Pre-Registered Test #2 — Zero Further Public Transcriptomics Loops)

- **Assay:** Prospective or biobanked **paired full-thickness 4-mm punch biopsies (`PostTx_LS` vs. anatomically matched `PreTx_NL`) at Week 28–52** of clinical IL-23p19 or IL-17 blockade (`PASI 90/100` deep responders prior to withdrawal, `N = 16` paired donors, processed without 48 h crawl-out emigration).
- **Primary Readout (Directly Testing Model 1 vs. Model 2 Without Capture Bias):**
  1. **Multiplex Spatial IF / Spatial Transcriptomics (FFPE/fresh-frozen full dermis):** Quantify papillary dermal **`FOLR2+CD68+`**, **`MRC1+CD68+`**, and **`CD163+CD68+`** resident macrophage density (`cells/mm²`), local pericellular **`FN1`**, and rare **`CD3+KLRB1+IL23R+CXCR6+`** T17 vs. **`CD8+ITGA1+ITGAE+IFNG+`** TRM (Model 2) + **`FOXP3+`** Tregs in the same tissue sections.
  2. **Optional Piggybacked Model 3 Readout (Low Marginal Cost on Split Biopsy):** Lanthanum-nitrate TEM capillary luminal glycocalyx thickness $h_g$ (`nm`, calibrated against the `43.3–80.7 nm` cliff) + dual `CD31+` endothelial vs. `CD45+` leukocyte `10e4`-HS/`SDC1` MFI (`[P8]`).
- **Pre-Registered Go / Kill Gate for Test #2:**
  - **Proceed to Test #3 (`do(M)` human cleared-skin explant perturbation)** ONLY if paired W28–W52 full-thickness biopsies confirm `>= 40%` persistent depletion of papillary dermal `FOLR2+`/`MRC1+`/`CD163+` `CD68+` macrophages (`p < 0.05`) OR `>= 1.5-fold` excess of spatial `KLRB1+IL23R+CXCR6+` T17 clusters independent of `ITGA1+` TRM.
  - **Close Model 1 permanently (Model 2 Wins)** if dermal `FOLR2+`/`MRC1+`/`CD163+` macrophage density recovers to `>= 85%` of `PreTx_NL` (`p > 0.10`) AND `KLRB1+IL23R+` T17 frequency shows `< 1.25-fold` excess while `ITGA1+ITGAE+IFNG+` TRM + pharmacokinetic washout govern post-withdrawal relapse.
