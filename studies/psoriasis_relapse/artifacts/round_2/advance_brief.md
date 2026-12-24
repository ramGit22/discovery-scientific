# ADVANCE EXECUTION BRIEF

- **Study:** `psoriasis_relapse`
- **Round:** `Round 2 of 2 MAX` (Engine 3 Turn 2B Final Handoff -> Engine 4 Pre-Registered Grading)
- **Date:** `2026-12-23`
- **Machine Lockfile:** `studies/psoriasis_relapse/artifacts/round_2/test1_protocol.lock.json`
- **Turn 1 Audit Hygiene:** Zero Turn 1 `UNVERIFIED` citations (`[S7]`, `[C4]`, `[P6]`, `[P7]`) are used as primary support (all four remain barred and excluded).

---

## 1. Surviving Hypothesis & Epistemic Calibration Label
- **Primary Advancing Hypothesis (Repaired Model 1):** *Cell-Intrinsic Dermal `FOLR2+` Macrophage Brake Deficit & Rare Poised `KLRB1+`/`IL23R+`/`CXCR6+` T17 Disinhibition* — Incomplete recovery of myeloid-specific `FOLR2+` resident macrophages (`6.214` TPM normal skin, `0.000` TPM fibroblasts `[S3]`) coupled to rare, bulk-invisible `KLRB1+`/`IL23R+`/`CXCR6+`/`CD44+` T17 transcriptional poise persists in clinically cleared human psoriatic skin at Week 28 of IL-23p19 blockade despite acute `IL17A`/`IL17F`/`IL22` shutdown, lowering the local threshold for exact-site recurrence upon pharmacokinetic washout.
  - **Epistemic Calibration Label:** `Mechanistically Plausible Untested Hypothesis` *(grounded in `Observational / Correlational Support` in active human plaques & `Directly Demonstrated Causal Relationship` in acute murine `cKI Folr2` IMQ skin `[S3]`, plus `Portal/Data Inference from Retrieved Records` on `IL23R` `99.1%` bulk dropout `[R1-E4]` and `OT_Gen=0.927`)*.
- **Competing Null Benchmark (Model 2):** *Systemic mAb PK Washout + Persistent Established Skin-Resident `ITGA1+`/`ITGAE+`/`IFNG+` & Low-Copy Cytokine-Competent TRM + Clinical/Trigger Confounders* (`[C1]`–`[C3]`, `[C6]`, `[C7]`, `[C9]`, `[P1]`, `[S5]`, `[S6]`).
- **Secondary Wildcard Disposition (Repaired Model 3 `Q-STD-1` — *Active `IGFBP7hi` `C1`/`C2` Capillary EC Glycocalyx Polymer-Brush Adhesion Cliff*):** Retained strictly as a `Quarantined Divergent Concept` / exploratory early-kinetic EC sieve inside full-thickness `GSE228421` (NOT advanced as primary target due to Turn 1 Handoff #3 discoveries `[P8]` `PMC7619278` contradicting endothelial HS loss and demonstrating Treg-blocking harm of heparanase inhibitor `Tet-29`, `[P9a]` showing human `HPA1`/`HPSE` normalization on therapy, `[P5]` `ClinVar 1252043` `RAMSVPS` safety barrier, and `[P2]` Phase 3 `NCT06982196` prior art).

---

## 2. Scope Shift / Reframing Audit
- **Original Round 2 Discovery Question (Mechanism-Neutral):** Why do `~85–89%` of plaque psoriasis patients relapse at exact former plaque coordinates off IL-23p19 blockade despite W48–W52 bulk normalization of `CD8+` TRM17 counts, `CCL19`/`CCR7` myeloid transcripts, and `ZFP36`/`ZFP36L2` (`ZIST`), and what cell-intrinsic immune or structural niche states persist once epidermal-thickness dilution and rare-cell bulk dropout are eliminated?
- **Exact Scope Refinements Enforced Across Engines 1 -> 2 -> 3 (Transparent Audit Trail):**
  1. **Pruned Sub-Nodes (No Quiet Goalpost Moving):** Dropped `CD14+` DC3 persistence and `IL-1β` monotherapy (`Hard Violation` vs. `[P1]` `PMID:33524368` longitudinal flow cytometry showing `CD14bright` myeloid drop on both GUS and SEC), dropped binary IL-23p19 vs. IL-17 class extrapolation (`Hard Violation` vs. `[C2]` bimekizumab `RR 5.36` ~ guselkumab `RR 7.45`), dropped `>= 5 yr` keratinocyte CpG methylation necessity (`Hard Violation` vs. `[C1]` `79.2%` PASI 90 loss in `<= 1 yr` new-onset disease), and pruned systemic `FN1` (`gnomAD pLI=1.000`), systemic `IGFBP7` (`[P5]` `ClinVar 1252043` `RAMSVPS`), and systemic `LFA-1` (`[P4]` efalizumab FAERS rebound/PML).
  2. **Compartment & Timescale Scope Clarification for Test #1:** Held-out primary cohort **`GSE278330`** (`NCT04630652`) measures **Week 28 (3 months post-last risankizumab injection)** skin-emigrating immune cells (zero epidermal/fibroblast dilution, `0` endothelial cells) rather than post-withdrawal Week 100 full-thickness biopsies. Therefore: (a) Test #1A tests *pre-withdrawal end-of-dosing-interval immune persistence* (`PostTx_W28_LS / PreTx_NL`) rather than direct post-withdrawal clinical relapse; (b) crawl-out capture may under-sample tightly sessile dermal `FOLR2+` macrophages (`[S8]`), guarded by an explicit **Myeloid Capture Floor QC** + full-thickness enzymatic triangulation in **`GSE228421`** (Day 14 early kinetics); and (c) cross-class clearance & clinical relapse (`PASI 5.7`) are triangulated in **`GSE183047`** (secukinumab). This explicitly narrows in-silico Test #1 to **immune-compartment persistence + early full-thickness macrophage/EC kinetics**, routing definitive W28–W52 full-thickness sessile macrophage and luminal glycocalyx ($h_g$) validation cleanly to wet-lab **Test #2**.

---

## 3. Winning Orthogonal Sieve (Test #1A + Test #1B Pre-Registered Lock)
*(Full machine-readable specification locked in `test1_protocol.lock.json`)*

- **Test #1A (Primary Sieve — Code-First Python):** Held-out **`GSE278330`** (`NCT04630652`, https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE278330 ; `GSE278330_RAW.tar`), `n = 8` fully donor-paired trios (`Psoriasis07, 10, 13, 21, 22, 23, 27, 28`; pool technical replicates per donor×condition before normalization) for primary contrast `PostTx_W28_LS / PreTx_NL` (`delta_persist = log2(CPM_PostTx_W28_LS + 1) - log2(CPM_PreTx_NL + 1)`), plus `n = 9` (`+ Psoriasis26`) for `PostTx_W28_LS / PreTx_LS` Validity Gate and `n = 18` baseline `PreTx_LS / PreTx_NL` pairs.
- **Test #1B (Dual Independent Replication & Full-Thickness Triangulation):**
  - **Test #1B-i (`GSE183047`, `NCT03131570`):** https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183047 — secukinumab cleared (`n = 4` `PASI <= 1.3`: `GSM5550104, 106, 109, 115`) vs. `Control01–10` (`GSM5550119–128`) + separate W48 clinical relapse (`GSM5550110`, `PASI 5.7`).
  - **Test #1B-ii (`GSE228421`):** https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE228421 — full-thickness enzymatic risankizumab (`n = 5` `P1–P5`, `GSM7120449–468`, `BL_LS`/`BL_NL`/`D3_LS`/`D14_LS`) testing sessile `FOLR2+` macrophage recovery (Model 1) and `PECAM1+`/`CDH5+`/`VWF+` EC `IGFBP7`/`ICAM1`/`PRCP`/`LGALS1`/`HLA-DQA2`/`SDC1` + EC-vs-myeloid `HPSE` (Model 3 exploratory early-kinetic sieve per `[S2]`, `[P8]`, `[P9a]`).
- **Locked Canonical Panels (Live-Verified Ensembl GRCh38 IDs):**
  - *Validity Gate (T cells):* `IL17A` (`ENSG00000112115`), `IL17F` (`ENSG00000112116`), `IL22` (`ENSG00000127318`), `IL26` (`ENSG00000111536`) — MUST show `mean paired log2FC <= -1.0` & one-sided paired `p < 0.05` (`>= 7/9` donors in `GSE278330`).
  - *Model 1 Arm 1A (Myeloid Brake — suppressed `log2FC < 0`):* `FOLR2` (`ENSG00000165457`), `MRC1` (`ENSG00000260314`), `CD163` (`ENSG00000177575`), `C1QA` (`ENSG00000173372`) + reciprocal covariates `FN1` (`ENSG00000115414`), `CD207` (`ENSG00000116031`). *Capture Floor QC:* `>= 50` myeloid cells/donor×condition in `>= 6/8` trios AND `FOLR2 CPM > 0` in `>= 4/8` `PreTx_NL` myeloid pseudobulks (else grade Arm 1A `ASSAY-BLIND IN CRAWL-OUT`, never false `FAIL`).
  - *Model 1 Arm 1B (T-cell Poised T17 — elevated `log2FC > 0`):* `KLRB1` (`ENSG00000111796`), `IL23R` (`ENSG00000162594`), `CXCR6` (`ENSG00000172215`), `CD44` (`ENSG00000026508`), `RORC` (`ENSG00000143365`), `CCR6` (`ENSG00000112486`). *Capture Floor QC:* `>= 100` T cells/donor×condition in `>= 7/8` trios.
  - *Model 2 Comparator (T-cell Established TRM):* `ITGA1` (`ENSG00000213949`), `ITGAE` (`ENSG00000083457`), `CD69` (`ENSG00000110848`), `IFNG` (`ENSG00000111537`), `GZMB` (`ENSG00000100453`), `CXCR3` (`ENSG00000186810`), `ZNF683` (`ENSG00000176083`) + Treg covariates `FOXP3`, `IL2RA`, `CTLA4`.
  - *Negative-Control / Specificity Calibration:* `n_perm = 1,000` (seed `42`) within-compartment 10-decile expression-matched background permutation (`p_perm < 0.05`) + housekeeping null panel (`RPL13A`, `EEF1A1`, `PPIA`, `B2M`, `GAPDH`, `HPRT1`: `|mean paired log2FC| < 0.25`) + `[S8]` stress covariate (`FOS`, `JUN`, `JUNB`, `HSPA1A`, `HSPA1B`).
- **Locked Pass / Fail / Borderline Cutoffs:**
  - **`PASS`:** `VALIDITY GATE = PASS` AND `NEGATIVE-CONTROL CALIBRATION = PASS`, AND either **Arm 1A** (`Myeloid Capture Floor PASS`, `mean log2FC <= -0.35`, `FOLR2 <= -0.50` in `>= 6/8` donors, `p_perm < 0.05`, concordant `GSE228421` `Day14_LS / BL_NL <= -0.50`) **OR Arm 1B** (`mean log2FC >= +0.35` in `>= 6/8` donors, `p_perm < 0.05`, outperforms or persists independently of Model 2 `ITGA1`/`IFNG` TRM, directional replication `> 0` vs `Control01–10` in cleared `GSE183047` + rebound in `Psoriasis07` W48 relapse).
  - **`FAIL`:** `VALIDITY GATE = PASS`, `NEGATIVE-CONTROL CALIBRATION = PASS`, BOTH Capture Floors `= PASS`, AND **both** Model 1 arms normalize (`Arm 1A > -0.20` / `FOLR2 > -0.25` / `p_perm >= 0.10` AND `Arm 1B < +0.20` / `p_perm >= 0.10`).
  - **`BORDERLINE / INCONCLUSIVE`:** Mixed arm results (including Arm 1B null while Arm 1A is `ASSAY-BLIND IN CRAWL-OUT`), intermediate `0.20 <= |log2FC| < 0.35`, bimodal donor split (`3–5/8`), or cross-cohort discordance -> `Park` and route to wet-lab Test #2.

---

## 4. Decisive Wet-Lab Falsification Assay (Test #2 & Test #3)
- **Test #2 (Human W28–W52 Full-Thickness Biopsy Spatial/Multiplex IF + TEM, `N = 16` paired `PostTx_LS` vs. `PreTx_NL`):** Quantifies papillary dermal `FOLR2+CD68+` density (`cells/mm²`), pericellular `FN1`, and `KLRB1+IL23R+CXCR6+CD44+` T17 vs. `ITGA1+ITGAE+IFNG+` TRM (Model 2) + lanthanum-TEM capillary luminal glycocalyx thickness $h_g$ (`nm`) and dual `CD31+` EC vs. `CD45+` leukocyte `10e4`-HS/`SDC1` MFI (`[P8]`).
- **Test #3 (2×2 Node-Decoupled Human Ex Vivo Cleared-Skin Explants & Xenografts Post `>= 5` Half-Life PK Washout):** Rejects acute 6-day murine IMQ (Cross-Species Scaling Gate failure) and tests autologous `FOLR2+` brake reconstitution / localized `CD44`–`FN1` blockade vs. `KLRB1+` T17 depletion vs. `ITGA1+` TRM depletion (Model 2), requiring verified tissue drug `< 1%` $C_{\max}$ (`>= 20 wk` post-risankizumab).

---

## 5. Block A vs. Block B Scorecard Summary (Kept Strictly Separate — Never Averaged or Summed)
- **Model 1 (Primary Advancing Lead):**
  - **Block A — Epistemic Maturity Profile:** `Dim 1 (Evidence Quality) = 2` | `Dim 2 (Reproducibility) = 1` | `Dim 5 (Formal Causal Support) = 1` | `Dim 8 (Safety & Selectivity Margins) = 2`
  - **Block B — Discovery Upside Profile:** `Dim 3 (Novelty Profile) = 2` | `Dim 4 (Explanatory & Discriminating Power) = 2` | `Dim 6 (Feasibility of Falsification) = 3` | `Dim 7 (Biophysical & Translational Viability) = 2` | `Dim 9 (Expected Information Gain) = 3`
- **Model 3 Wildcard (Secondary Exploratory EC Arm Only):**
  - **Block A — Epistemic Maturity Profile:** `Dim 1 = 1` | `Dim 2 = 0` | `Dim 5 = 1` | `Dim 8 = 1`
  - **Block B — Discovery Upside Profile:** `Dim 3 = 2` | `Dim 4 = 2` | `Dim 6 = 1` | `Dim 7 = 1` | `Dim 9 = 2`

---

## 6. Audited Key References (Turn 1 Verified Match URLs Only)
- **`[S1]`** Nakamizo et al. (2021, *J Exp Med*, `PMID:34279540`, `PMC8292131`, `Retrieved`): https://pubmed.ncbi.nlm.nih.gov/34279540/
- **`[S2]`** Li et al. (2023, *J Clin Invest*, `PMID:36917196`, `PMC10145935`, `Retrieved`): https://pubmed.ncbi.nlm.nih.gov/36917196/
- **`[S3]`** Zhao et al. (2026, *Mol Biomed*, `PMID:43123486`, `PMC13830431`, `Retrieved`): https://pubmed.ncbi.nlm.nih.gov/43123486/
- **`[S5]`** Cohen-Solal et al. (2026, *Mol Med*, `PMID:41904387`, `PMC13151102`, `Retrieved`): https://pubmed.ncbi.nlm.nih.gov/41904387/
- **`[S6]`** Hsu et al. (2026, *Dermatol Ther*, `PMID:42201600`, `PMC13280268`, `Retrieved`): https://pubmed.ncbi.nlm.nih.gov/42201600/
- **`[S8]`** Burja et al. (2022, *Front Cell Dev Biol*, `PMID:35573685`, `PMC9096112`, `Retrieved`): https://pubmed.ncbi.nlm.nih.gov/35573685/
- **`[C1]`** Iversen et al. (2026, *JAAD*, `PMID:41881197`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/41881197/
- **`[C2]`** de Sena et al. (2026, *Dermatol Ther*, `PMID:41851588`, `PMC13046916`, `Retrieved`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13046916/
- **`[C3]`** BE READY Phase 3 (`NCT03410992`, `Analysed`): https://clinicaltrials.gov/study/NCT03410992
- **`[C5]`** Doppegieter et al. (2026, *Lasers Surg Med*, `PMID:43007366`, `PMC13867673`, `Retrieved`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13867673/
- **`[C6]`** Aydemir & Kundakcı (2027, *Int J Dermatol*, `PMID:42218595`, `PMC13850849`, `Retrieved`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13850849/
- **`[C7]`** Ma et al. (2026, *BioDrugs*, `PMID:42545602`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/42545602/
- **`[C8]`** Jiang et al. (2026, *Trends Immunol*, `PMID:43223774`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/43223774/
- **`[C9]`** Liang et al. (2026, *Adv Sci*, `PMID:41990265`, `PMC13335552`, `Retrieved`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13335552/
- **`[P1]`** Mehta et al. (2021, *J Invest Dermatol*, `PMID:33524368`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/33524368/
- **`[P2]`** Xijing Hospital Phase 3 Sulodexide Recurrence RCT (`NCT06982196`, `Analysed`): https://clinicaltrials.gov/study/NCT06982196
- **`[P3a]`** Alshihmani et al. (2025, *Immun Inflamm Dis*, `PMID:40539722`, `PMC12180085`, `Retrieved`): https://pmc.ncbi.nlm.nih.gov/articles/PMC12180085/
- **`[P4]`** Zhang et al. (2027, *Photoacoustics*, `PMID:43225123`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/43225123/
- **`[P5]`** ClinVar Variation `1252043` (`rs764942670`, `IGFBP7` `p.Gly277Ser`, `OMIM 614224`): https://www.ncbi.nlm.nih.gov/clinvar/variation/1252043/
- **`[P8]`** Priestley et al. (2025, *Science Signaling*, `PMID:41187220`, `PMC7619278`, `Retrieved`): https://pmc.ncbi.nlm.nih.gov/articles/PMC7619278/
- **`[P9a]`** Main et al. (2025, *Int Immunopharmacol*, `PMID:41175846`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/41175846/
- **`[P9b]`** Daviaud et al. (2026, *Biomed Pharmacother*, `PMID:41496359`, `Inspected`): https://pubmed.ncbi.nlm.nih.gov/41496359/
