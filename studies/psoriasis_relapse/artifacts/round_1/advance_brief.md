# ADVANCE EXECUTION BRIEF

> **Round 1 Handoff (`psoriasis_relapse`) — Final Scientific Decision: `ADVANCE` (Rapid Zero-Cost Orthogonal Falsification via Engine 4: Test #1A + Test #1B).** Machine-enforced pre-registration lockfile: `studies/psoriasis_relapse/artifacts/round_1/test1_protocol.lock.json`. Zero Turn 1 `UNVERIFIED` IDs (`[S6]`, `[S8]`, `[P5b]`, `[P6]`, `[P8]`) are used as primary support.

---

### 1. Surviving Hypotheses & Epistemic Calibration Labels
- **Primary Advancing Hypothesis — Model 1 (Repaired & Narrowed):** *Incomplete per-patient extinction of focal perivascular dermal `IL4I1+CD200+CCR7+` (`IL23A+IL12B+`) DCs, refractory `TPSAB1+`/`CPA3+`/`KIT+` mast cells, and residual fibroblast IL-17A / focal `CCL19+` niches in resolved PASI-100 skin drives exact-coordinate relapse after IL-23p19 mAb withdrawal.*
  - **Epistemic Label:** **`Mechanistically Plausible Untested Hypothesis`**
- **Co-Tested Wildcard Seat — Model 3 (`Q-A4` Repaired):** *Localized pericellular GAG/proteoglycan/`COMP` ECM crowding (`~31%` solids) in resolved former-plaque papillary dermis creates a kinetic hindered-diffusion + local TMDD `150 kDa` IgG1 "Drug Shadow" ($K \cdot D_{\text{eff}} \approx 2.45\times$, `~36 d` local washout advance) relative to adjacent NL skin, partially bypassed by `<2 kDa` oral `IL23R` peptides (`icotrokinra` `~9.6 wk` post-washout margin).*
  - **Epistemic Label:** **`Quarantined Divergent Concept`**
- **Competing Null Baseline — Model 2 (Stage 2A Blind Baseline):** *Systemic PK/weight/ADA washout + prior-withdrawal history (`[C1]`, `[C2]`) + cell-intrinsic `ZFP36`/`ZFP36L2` (`ZIST`) de-repression (`[C5]`) and baseline/residual `KLRB1`/`IL12RB1` T17 readiness (`[C6]`, `[C7]`).*

---

### 2. Scope Shift / Reframing Audit
1. **Model 1 Narrowed From "Global W52 `CCL19`/DC3 Persistence + Allee Extinction Loop" $\rightarrow$ "Inter-Individual Residual Focal `CCR7+` (`IL23A+IL12B+`) DC / Mast-Cell / Fibroblast IL-17A Hub Persistence":** Forced by Turn 1 full-text retrieval of `[P1]` (`PMC13293287`, *Immunity* Jun 2026), which confirmed group-mean W52 `APOE+/IL34+` (`CCL19+`) fibroblast and venule `CCL19`/`CCL21` decline in KNOCKOUT (`GSE305818`), while leaving `IL4I1+CD200+CCR7+` (`IL12B+`) DCs (`[C4]`) and mast cells unanalyzed (`0` hits). Unsupported Allee/wind-up attractor framing was stripped.
2. **Systemic `CCR7` Blockade & Systemic `COMP` Ablation Permanently Dropped (`Hard Violations`):** Forced by Step 13 live GTEx/ClinVar audit (`CCR7` whole-blood TPM `26.74` = `18–20x` skin; `COMP` `258` ClinVar pathogenic skeletal-dysplasia variants). Translational probes narrowed to clinically validated `TYK2`/localized myeloid-hub silencing and FDA-approved `1.90 kDa` `icotrokinra` (`[P5a]`).
3. **Model 3 (`Q-A4`) Repaired From "60%-Solid Bulk Equilibrium Ogston Exclusion Preventing 1-Year Relapse" $\rightarrow$ "31%-Solid Pericellular Kinetic Hindered-Diffusion + TMDD Sink (`~36 d` Local Washout Advance)":** Forced by `biophysics_check.py` (equilibrium chemical-potential equality + realistic dermal hydration) and Turn 1 Handoff #3 (`[P5a]` `NCT06095115` ICONIC-LEAD: `90.2%` W52 PASI-100 loss off `icotrokinra`, falsifying absolute 1-year cure via size bypass alone while leaving a narrower `~9.6 wk` post-washout durability margin).
4. **Paywalled Claims Excluded:** `[S6]`, `[S8]`, `[P5b]`, `[P6]`, and `[P8]` remain barred from primary support pending full-text rescue.

---

### 3. Winning Orthogonal Sieve (Test #1A + Test #1B — Zero Overlap With Engine 1)
- **Test #1A (Primary Sieve — Code-First Patient-Paired Python):**
  - **Accession & URL:** `GSE252029` (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE252029`; VOYAGE 1 Phase 3 `NCT02207231`, `PMID:39114670`; `GPL13158` Affymetrix HT HG-U133+ PM; `40/40` features verified).
  - **Matrix URL:** `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE252nnn/GSE252029/matrix/GSE252029_series_matrix.txt.gz`
  - **Paired Cohorts & Contrast:** Continuous Guselkumab (`n=13` paired `WK_48 LS / WK_0 NL` & `WK_48 LS / WK_0 LS`), Pooled Guselkumab (`n=22` paired `WK_48 LS / WK_0 NL`, `n=21` `WK_48 LS / WK_0 LS`), Adalimumab comparator (`n=10` paired), plus Molecular-Responder sensitivity subgroup (`mean paired log2FC_VG <= -2.0`).
- **Test #1B-1 (Independent Cross-Platform Replication — Bulk RNA-seq):**
  - **Accession & URL:** `GSE197056` (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE197056`; ARROW Phase 2a, `PMID:37272375`; `GPL24676` Illumina RNA-seq; `34/34` Ensembl `ENSG` IDs verified).
  - **Counts URL:** `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE197nnn/GSE197056/suppl/GSE197056_counts.matrix.gz`
  - **Paired Cohorts & Contrast:** Guselkumab (`n=17` paired `W16 LS / BL NL`, `n=15` `W16 LS / BL LS`) and Secukinumab (`n=17` paired `W16 LS / BL NL`, `n=16` `W16 LS / BL LS`), normalized as `log2(CPM + 1)`.
- **Test #1B-2 (Direct Post-Withdrawal Rebound Triangulation — Randomized Placebo Withdrawal):**
  - **Accession & URL:** `GSE102725` (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE102725`; PSORITUS 16w secukinumab + 16w double-blind placebo withdrawal; `GPL17586`; `40/40` features verified).
  - **Matrix URL:** `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE102nnn/GSE102725/matrix/GSE102725_series_matrix.txt.gz`
  - **Paired Cohorts & Contrast:** `V9 W16 Cleared / V2 BL` (`n=10`) and post-withdrawal rebound `Delta_rebound = mean(V14_Placebo - V9) [n=5] - mean(V14_Verum - V9) [n=5]` (panel-level directional & permutation statistics only per `n < 8/group` guardrail).
- **Locked Canonical Biological Panels (34 Live-Verified HGNC / Ensembl / UniProt IDs):**
  - **Validity Gate:** `KRT16` (`ENSG00000186832`), `S100A7` (`ENSG00000143556`), `PI3` (`ENSG00000124102`), `DEFB4A` (`ENSG00000171711`), `CXCL1` (`ENSG00000163739`).
  - **Model 1 (Full 10-gene panel = Sub-module 1a + Sub-module 1b):**
    - *1a (Myeloid/Stromal `CCL19`–`CCR7` IL-23 Hub):* `CCL19` (`ENSG00000172724`), `CCR7` (`ENSG00000126353`), `IL4I1` (`ENSG00000104951`), `CD200` (`ENSG00000091972`), `LAMP3` (`ENSG00000078081`), `IL23A` (`ENSG00000110944`), `IL12B` (`ENSG00000113302`).
    - *1b (Refractory Mast-Cell Sanctuary):* `TPSAB1` (`ENSG00000172236`), `CPA3` (`ENSG00000163751`), `KIT` (`ENSG00000157404`).
  - **Model 2 (Null / T17 `ZIST` & Readiness):** `ZFP36` (`ENSG00000128016`), `ZFP36L2` (`ENSG00000152518`) [predicted `<= -0.35`] + `KLRB1` (`ENSG00000111796`), `IL12RB1` (`ENSG00000096996`), `IL23R` (`ENSG00000162594`) [predicted `>= +0.35`].
  - **Model 3 Wildcard (Pericellular ECM/GAG Cuff):** `COMP` (`ENSG00000105664`), `COL1A1` (`ENSG00000108821`), `COL6A5` (`ENSG00000172752`), `DCN` (`ENSG00000011465`), `VCAN` (`ENSG00000038427`), `HAS2` (`ENSG00000170961`), `LOXL2` (`ENSG00000134013`), `TNC` (`ENSG00000041982`).
  - **Negative-Control Null Panel (Lipsitch):** `RPL13A` (`ENSG00000142541`), `PPIA` (`ENSG00000196262`), `HPRT1` (`ENSG00000165704`), `TBP` (`ENSG00000112592`), `POLR2A` (`ENSG00000181222`), `RPLP0` (`ENSG00000089157`).
- **Locked Validity Gate:** `GSE252029` mean paired `log2FC(WK_48 LS / WK_0 LS) <= -1.50` (`p < 0.001`, `>=4/5` genes `<= -1.0`); `GSE197056` `<= -1.00` (`p < 0.01`); `GSE102725` `V9/V2_LS <= -1.50` (`p < 0.001`) AND `Delta_rebound > +0.50`.
- **Locked Negative-Control / Background Specificity Calibration:** (A) Null Panel `|mean paired log2FC(LS_post / NL_BL)| < 0.25` (zero individual null genes `|log2FC| > 0.50` & `p < 0.05`); (B) Matched-Background Permutation Rank Test (`n_perm = 1000`, `seed = 42`, matched to `NL_baseline` expression decile) requiring empirical one-sided `p_perm < 0.05` AND `|panel mean log2FC| >= 2.0 * |Null panel mean log2FC|`.
- **Locked Pass/Fail Cutoff:**
  - **PASS (Model 1):** Validity Gate = `PASS` & Negative-Control Calibration = `PASS`, AND `GSE252029` W48 Guselkumab (full arm & molecular-responder subgroup) Model 1 full panel or Sub-module 1a or Sub-module 1b achieves `mean paired log2FC(WK_48 LS / WK_0 NL) >= +0.35`, one-sided `p < 0.05`, `p_perm < 0.05`, replicated in `GSE197056` W16 Guselkumab (`>= +0.35`, `p_perm < 0.05`) OR rebounding selectively in `GSE102725` (`Delta_rebound >= +0.35`, `p_perm < 0.05`).
  - **FAIL (Model 1):** Validity Gate = `PASS` & Negative-Control = `PASS`, YET neither Model 1 sub-module reaches `+0.15` (`p_perm < 0.10`) in `GSE252029` or `GSE197056`, AND `GSE102725` `Delta_rebound < +0.25` (`p_perm >= 0.10`), while Model 2 (`ZFP36`/`ZFP36L2 <= -0.35` or `KLRB1`/`IL12RB1 >= +0.35`, `p_perm < 0.05`) or Model 3 (`>= +0.35`, `p_perm < 0.05`) clears specificity.
  - **Model 3 Wildcard Parallel Cutoff:** Transcriptional `PASS` if 8-gene ECM panel achieves `mean paired log2FC >= +0.35`, `p < 0.05`, `p_perm < 0.05` in `GSE252029` replicated in `GSE197056`; if `< +0.15` (`p_perm >= 0.10`), active ECM transcription is refuted (narrowing Model 3 strictly to passive protein turnover testable via wet-lab dOFM Test #2B).

---

### 4. Decisive Wet-Lab Falsification Assays (Test #2A & Test #2B)
- **Test #2A (Model 1 vs. Model 2):** Multiplex FFPE spatial profiling (Xenium / PhenoCycler + RNAscope) on `N >= 40` W52/W68 PASI-100 former-plaque vs. adjacent NL skin biopsies from withdrawal cohorts stratified by W100–W220 clinical relapse, adjusted for serum trough PK, ADA titers, BMI, and prior withdrawals (Falsification Boundary: adjusted `HR <= 1.25`, `AUC <= 0.58`).
- **Test #2B (Model 3 Wildcard):** Paired human dermal open-flow microperfusion (`dOFM` `[P7]` `PMID:41276181`, `PMID:38986055`) + LC-MS/MS in `n=12–16` steady-state PASI-100 guselkumab/risankizumab patients sampling paired former-plaque vs. adjacent NL papillary dermis (`~0.6–0.8 mm`) with co-perfused `<2 kDa` internal size tracer (Binary Falsification Boundary: `Shadow_IgG <= 1.20`, upper 95% CI `< 1.40`; mouse skin formally disqualified by Cross-Species Dimensional Scaling Gate).

---

### 5. Non-Averaged Two-Block Scorecard Profile
- **Model 1 (Repaired & Narrowed):** Block A (`Dim 1, 2, 5, 8`) = `2, 1, 1, 2` | Block B (`Dim 3, 4, 6, 7, 9`) = `1, 2, 3, 2, 3`
- **Model 3 Wildcard (`Q-A4` Repaired):** Block A (`Dim 1 [capped], 2, 5, 8`) = `1, 0, 0, 2` | Block B (`Dim 3, 4, 6, 7, 9`) = `3, 2, 3, 2, 3`

---

### 6. Audited Key References (Turn 1 Verified URLs Only)
- **[S1]** Blauvelt et al. (*Nat Commun* 2025/2026; KNOCKOUT `NCT05283135`, `PMC12819383`): https://pubmed.ncbi.nlm.nih.gov/41381642/
- **[S2]** IMMhance Phase 3 (`NCT02672852`): https://clinicaltrials.gov/study/NCT02672852
- **[S3]** Eyerich et al. (*JAMA Dermatol* 2024; GUIDE `NCT03818035`): https://pubmed.ncbi.nlm.nih.gov/39083288/
- **[S4]** Francis et al. (*Nat Commun* 2024; `GSE228421`, `PMC10828502`): https://pubmed.ncbi.nlm.nih.gov/38291032/
- **[S5]** Emmanuel et al. (*Int J Mol Sci* 2024; `GSE137218`, `PMC11172747`): https://pubmed.ncbi.nlm.nih.gov/38892277/
- **[S7]** Dand et al. (*Nat Commun* 2025; Psoriasis GWAS/TWAS): https://pubmed.ncbi.nlm.nih.gov/40021644/
- **[C1]** Huang et al. (*Am J Clin Dermatol* 2024; `N=991` withdrawal cohort): https://pubmed.ncbi.nlm.nih.gov/39283586/
- **[C2]** FDA Prescribing Information (`SKYRIZI` & `TREMFYA`, Oct 2026): https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=7148c8eb-b39e-e20a-6494-a6df82392858
- **[C3]** VOYAGE 2 Phase 3 (`NCT02207244`): https://clinicaltrials.gov/study/NCT02207244
- **[C4]** Sun et al. (*Nat Commun* 2025; `CCR7+` `IL23A+IL12B+` DCs, `PMC12356920`): https://pmc.ncbi.nlm.nih.gov/articles/PMC12356920/
- **[C5]** Cook et al. (*Cell Rep Med* 2022; `ZFP36`/`ZFP36L2` `ZIST`, `PMC9418858`): https://pmc.ncbi.nlm.nih.gov/articles/PMC9418858/
- **[C6]** Wang et al. (*JAAD* 2026; baseline `KLRB1`/`IL12RB1`): https://pubmed.ncbi.nlm.nih.gov/41319713/
- **[C7]** Qiao et al. (*Front Immunol* 2026; blood-tissue relapse framework, `PMC13591776`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13591776/
- **[P1]** Jiang, Blauvelt, Gudjonsson et al. (*Immunity* Jun 2026; KNOCKOUT spatial atlas, `PMC13293287`): https://pubmed.ncbi.nlm.nih.gov/42208526/
- **[P2]** Ma et al. (*Nat Commun* 2023; `CCL19+` fibroblast–`CCR7+` DC network, `PMC10261041`): https://pmc.ncbi.nlm.nih.gov/articles/PMC10261041/
- **[P4]** Eigenmann et al. (*J Physiol* 2017; interstitial IgG PBPK `~50–60%` skin ISF): https://pubmed.ncbi.nlm.nih.gov/28960303/
- **[P5a]** ICONIC-LEAD Phase 3 (`NCT06095115`) & FDA `ICOTYDE` (`icotrokinra`) label: https://clinicaltrials.gov/study/NCT06095115
- **[P7]** Schwagerle et al. (*J Control Release* 2026; dOFM mAb bioavailability): https://pubmed.ncbi.nlm.nih.gov/41276181/
