# ADVANCE EXECUTION BRIEF

**Round:** 1  
**Date:** 2026-12-14  
**Handoff Target:** Engine 4 (`researcher-d`) Pre-Registered Test #1A/#1B Grading -> Tier 2 Human HF Organ Culture (`Test #2`)  
**Machine-Enforced Lockfile:** [test1_protocol.lock.json](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/test1_protocol.lock.json)

---

### 1. Surviving Hypothesis & Epistemic Calibration Label

- **Primary Advancing Discovery Candidate (`Model 3 Wildcard — Repaired`):** **Epithelial ER-Proteostasis/UPR Overload ($\Delta J_{\text{UPR}} = J_{\text{UPR}} - C_{\text{fold}} > 0$) & Non-Autonomous Mast-Cell State-Collapse Switch.** High constitutive secretory, keratinizing, and melanosomal protein-folding demand in active anagen hair bulbs (where `HSPA5`, `PDIA3`, and `HSP90B1` physically localize to both ER lumen and stage I–IV melanosomes per `UniProt` `PubMed:12643545`, scaling geometrically with bulb diameter as $d^2/d^1 = 1.5\text{--}2.5\times$ in terminal/beard follicles) overwhelms epithelial chaperone reserve (`C_fold`), driving `IFNG`-independent proteostatic imbalance (`NUPR1`/`DDIT3`/`ATF4` ISR activation vs. chaperone reserve dysregulation) coupled non-autonomously to NKG2D-ligand (`ULBP3`/`MICA`/`RAET1L`) display and perifollicular mast-cell state collapse (`TGF-β1+/IL-10+` resting state $\to$ degranulated `OX40L+`/`TNFSF4+` phenotype, reconciling `[S7]` scRNA-seq dropout with `[C-Mast-Bertolini]` histological activation) to re-ignite post-JAKi withdrawal relapse (`4–8.5 weeks`, `[S3]`, `PMC5033755`).
  - **Epistemic Calibration Label:** `Quarantined Divergent Concept` (supported by `Observational / Correlational Support` in `[S7]`/`[C-Mast-Bertolini]` and `Portal/Data Inference from Retrieved Records` in `tmp_c2/` `GTEx v10`, `HPA`, `UniProt`, and `Open Targets` `MONDO_0005340`, with `0` prior AA UPR publications and `0` formal causal tests).
- **Retained Secondary Benchmarker (`Model 1 — Repaired`):** **Physical Follicular-Bypass Delivery + Non-`MIF` Stromal `DCN` & Local `CD8+ TRM` (`IL7R`, `IL2RB`, `IL15`, `ITGAE`, `CD69`) Niche.**
  - **Epistemic Calibration Label:** `Mechanistically Plausible Untested Hypothesis` (for `TRM`-driven relapse persistence; physical microneedle/FCL bypass is `Directly Demonstrated Causal Relationship` in `PMC11086937`, `[P1]`–`[P3]`, heavily narrowed in novelty).

---

### 2. Scope Shift / Reframing Audit

This round underwent a decisive, evidence-driven **Scope Shift** between Prompt 0 (`target_problem.md`) and Engine 3 (`validation_part1.md` / `validation_part2.md`):
1. **Pruned Initial Premises:**
   - **Beard-Specific Systemic Baricitinib Resistance (`[S4]`):** Overturned (`Hard Violation`) by `[C1]` (`Trecarichi 2026`, `PMC12950359`: `90%` [`9/10`] `beard-ClinRO` regrowth on baricitinib 4 mg monotherapy, including `2/10` scalp non-responders). `[S4]`'s lower `58.8%` scalp `SALT<=20` reflected AU confounding and absent baseline beard scoring (`[S-Step3-STA2R]`).
   - **Beard `SRD5A2` Senescence Divergence (`[S5]`):** Restricted (`[C5-Liu]`, `[S5-Frontal-p16]`) to AGA lineage resistance (`SRD5A1 >> SRD5A2` in cultured beard DPCs; wild-type frontal DPC `p16INK4a` change non-significant without AR overexpression), not AA immune failure.
   - **Pathogenic `MIF+ FB3 -> CD74+ DC3` Blockade (`[S7]`):** Pruned (`Hard Violation`) by `[C4]` (`PMID 31154458`, `22897480`, `18160967`, `PMC13194355`), showing human `MIF` `rs755622` protective/null genetics and epithelial `MIF` protection against `CD56+NKG2D+` NK killing.
   - **Naive `HSPA5`/`ERN1` Inhibitors, Direct `NUPR1` SM Drugs & Passive `mM` Topical `4-PBA`/`TUDCA`:** Pruned (`Hard Violation`) via `gnomAD v4` LoF intolerance (`pLI 0.988–1.000`), `Open Targets` `0` `NUPR1` pocket flags, and `biophysics_check.py` `2.5e5–5.7e5x` potency deficit.
   - **Crowded Delivery/Calcipotriol Claims:** Passive cream failure reflects generic dermal washout (`L_eff ~ 0.03–0.28 mm << 3–5 mm`, `biophysics_check.py`) + calcipotriol facial irritancy/TSLP (`[C2]`), while FCL+decorin (`[P1]`) and HA microneedle baricitinib/TAC (`[P2]`, `[P3]`) are already established prior art.
2. **Resulting Reframed Discovery Target:** Rather than pursuing an invalidated `beard-resistance` or hazardous `MIF`-blockade hypothesis, the pipeline pivoted cleanly onto the **shared, non-immunosuppressive anagen-bulb proteostatic overload (`ΔJ_UPR > 0`) & mast-cell state-collapse (`OX40L+`) relapse-fuse mechanism (`Model 3 Wildcard`)**, which scales with bulb caliber ($d^2/d^1 = 1.5\text{--}2.5\times$) across terminal beard/scalp bulbs and is directly testable in **public human longitudinal scalp JAKi cohorts (`GSE148346`, `GSE80688`, `GSE111061`)** despite the verified absence of public beard AA omics (`artifact_1.md`).

---

### 3. Winning Orthogonal Sieve (Pre-Registered Test #1A + Test #1B)

- **Test #1A (Primary Code-First Longitudinal & Paired-Tissue Cohort — Untouched by Engine 1):** **`GSE148346`** (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE148346`; Matrix `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE148nnn/GSE148346/matrix/GSE148346_series_matrix.txt.gz`; Platform `GPL570.annot.gz`). `N = 129` scalp biopsies (`46` patients) in randomized double-blind placebo-controlled trial (`PF-06651600` ritlecitinib `n=18`, `PF-06700841` brepocitinib `n=16`, `Placebo` `n=12`), including `15` paired `NL_W0` vs `LS_W0` and `32` longitudinal `LS` pairs (`25` active JAKi + `7` Placebo `W0 -> W24`).
- **Test #1B (Independent Cross-Platform/Cross-Drug Replication + Healthy Control Anchor + Genetics — Untouched by Engine 1):**
  - **Cohort 1B-1:** **`GSE80688`** (`https://ftp.ncbi.nlm.nih.gov/geo/series/GSE80nnn/GSE80688/suppl/GSE80688_normalized_counts.txt.gz`, Illumina `GPL11154` RNA-seq, `N = 56`, `28` paired `pre{1..28}` vs `post{1..28}` week-8 oral tofacitinib 5 mg BID).
  - **Cohort 1B-2:** **`GSE111061`** (`https://ftp.ncbi.nlm.nih.gov/geo/series/GSE111nnn/GSE111061/suppl/GSE111061_Tofa_RNA_seq_processed.txt.gz`, Illumina `GPL16791` RNA-seq FPKM, `N = 18`, `6` paired `T0` vs `T24/T36` tofacitinib + `6` Healthy Scalp Controls).
  - **Cross-Modal Anchor:** `Open Targets` `MONDO_0005340` (`DNAJB6 0.4709`, `RAET1L 0.4665`, `ULBP3 0.0437`) & `UniProt`/`HPA` melanosome-ER co-localization (`HSPA5`, `PDIA3`, `HSP90B1`).
- **Locked Biological Panels (All Verified in `tmp_c2/` & Lockfile):**
  - *Advancing Model 3 Target Panel (`locked_panels.model_1` slot):* `HSPA5` (`ENSG00000044574`, `P11021`), `HSP90B1` (`ENSG00000166598`, `P14625`), `PDIA3` (`ENSG00000167004`, `P30101`), `CALR` (`ENSG00000179218`, `P27797`), `XBP1` (`ENSG00000100219`, `P17861`), `ERN1` (`ENSG00000178607`, `O75460`), `DNAJB6` (`ENSG00000105993`, `O75190`), `NUPR1` (`ENSG00000176046`, `O60356`), `DDIT3` (`ENSG00000175197`, `P35638`), `ATF4` (`ENSG00000128272`, `P18848`), `ULBP3` (`ENSG00000131019`, `Q9BZM4`), `MICA` (`ENSG00000204520`, `Q29983`), `RAET1L` (`ENSG00000155918`, `Q5VY80`, RNA-seq only), `TPSAB1` (`ENSG00000172236`, `Q15661`), `TPSB2` (`ENSG00000197253`, `P20231`), `CPA3` (`ENSG00000163751`, `P15088`), `KIT` (`ENSG00000157404`, `P10721`), `TNFSF4` (`ENSG00000117586`, `P23510`).
  - *Model 2 Null / Validity Gate & Covariates (`locked_panels.model_2_null`):* `CXCL9` (`ENSG00000138755`, `Q07325`), `STAT1` (`ENSG00000115415`, `P42224`), `CXCL10` (`ENSG00000169245`, `P02778`), `IFNG` (`ENSG00000111537`, `P01579`), `CD8A` (`ENSG00000153563`, `P01732`), `GZMB` (`ENSG00000100453`, `P10144`), `KRT35` (`ENSG00000197079`, `Q92764`), `KRT32` (`ENSG00000108759`, `Q14532`), `KRT85` (`ENSG00000135443`, `P78386`).
  - *Model 1 Repaired Secondary Comparator (`locked_panels.model_3_covariates` slot):* `IL7R` (`ENSG00000168685`, `P16871`), `IL2RB` (`ENSG00000100385`, `P14784`), `IL15` (`ENSG00000164136`, `P40933`), `ITGAE` (`ENSG00000083457`, `P38570`), `CD69` (`ENSG00000110848`, `Q07108`), `DCN` (`ENSG00000011465`, `P07585`).
  - *Negative-Control Null Panel (`negative_control_calibration`):* `TBP` (`ENSG00000112592`, `P20226`), `HPRT1` (`ENSG00000165704`, `P00492`), `SDHA` (`ENSG00000073578`, `P31040`), `PPIA` (`ENSG00000196262`, `P62937`), `RPL13A` (`ENSG00000142541`, `P40429`) + `N = 1,000` expression-matched background permutation.
- **Exact Metrics & GSM-Stratification Rules:** Compute log2 RMA median-per-symbol (`GSE148346`), `log2(count + 1)` (`GSE80688`), and `log2(FPKM + 1)` (`GSE111061`). Group `GSE148346` `NL_W0` strictly by `tissue disease state == "NL"` (never by dummy `treatment: Placebo`). Evaluate paired `Delta_tx = Post_JAKi - Baseline_W0`, unpaired residual scar (`W24_Active / NL_W0` and `T24 / Healthy_Control`), paired `LS_W0 / NL_W0`, and multivariable OLS residuals/partial correlations adjusting for `STAT1`, `CXCL9`, and `KRT35`.
- **Validity Gate:** `GSE148346` active JAKi (`LS_W24/LS_W0`, `n=25`) MUST show `CXCL9` `paired mean log2FC < -1.0` (`FDR < 0.05`) AND `KRT35` `> +0.5` (`FDR < 0.05`) while `Placebo` (`n=7`) shows `CXCL9` `FDR >= 0.05`; `GSE80688` (`n=28`) and `GSE111061` (`n=6`) MUST show `CXCL9` `paired mean log2FC < -0.5` (`p < 0.05`).
- **Negative-Control Specificity Calibration:** Across cohorts, the 5 null genes maintain `median |residual log2FC| < 0.25` (<=1 gene at `|log2FC| >= 0.5, FDR < 0.05`; median `|r_partial| < 0.25`), AND the Model 3 panel ranks in the top 5% (`p_perm < 0.05`) vs 1,000 expression-decile-matched random skin gene sets.
- **Locked Pass/Fail Cutoff:**
  - `PASS`: Validity Gate + Dual Specificity Calibration pass, AND in both `GSE148346` and `>=1` Test #1B cohort (`GSE80688`/`GSE111061`), `>=3` Model 3 genes spanning `>=2` sub-axes show `STAT1/CXCL9/KRT35`-adjusted `FDR < 0.05` (`|residual log2FC| >= 0.35` or `|r_partial| >= 0.40`) exceeding matched random background (`p_perm < 0.05`).
  - `FAIL`: Validity Gate passes, but Specificity Calibration fails (`>=2` null controls perturbed OR `p_perm >= 0.05`) OR `<2` Model 3 genes survive `STAT1+CXCL9+KRT35` adjustment across Test #1A/#1B.

---

### 4. Decisive Wet-Lab Falsification Assay (If Test #1 Passes -> Test #2 / Test #3)

Paired human microdissected scalp & male beard anagen hair-follicle organ culture (`n >= 6` donors; honoring Cross-Species Dimensional Scaling Gate against `0.5–1.0 mm` mouse pelage lacking `MICA`) with autologous dermal mast-cell + `CD8+` T-cell co-culture under `JAK1/2` clamp (`100 nM baricitinib`, `p-STAT1` suppressed) plus Node-Decoupling arms (mast-cell-depleted vs intact; anti-`OX40L`/mast stabilizer vs `XBP1s`/local ER-proteostasis rescue). Primary endpoint: `ULBP3`/`MICA` induction and `OX40L+`/`TGF-β1+` mast-cell degranulation ratio (`24–72 h`), followed by `>=8–12 wk` post-JAKi washout relapse durability in humanized HF skin grafts (`Test #3`).

---

### 5. Two-Block 0–3 Scorecard Summary (Kept Strictly Separate)

- **Model 3 (Advancing Primary Discovery Candidate):** Block A Epistemic Maturity (`1, 1, 0, 1`) | Block B Discovery Upside (`3, 2, 3, 2, 3`).
- **Model 1 (Repaired Secondary Benchmarker):** Block A Epistemic Maturity (`2, 2, 2, 2`) | Block B Discovery Upside (`1, 2, 2, 2, 1`).

---

### 6. Audited Key References (Turn 1 Verified Match URLs Only)

- `[S3]` King et al. (2024) BRAVE-AA1 Withdrawal: https://pmc.ncbi.nlm.nih.gov/articles/PMC11325239/
- `[S7]` Lan, Li & Xiao (2026) AA scRNA-seq (`HF` folding loss & `NUPR1`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13237675/
- `[C-Mast-Bertolini]` Bertolini et al. (2014) Mast-cell phenotype switch: https://pmc.ncbi.nlm.nih.gov/articles/PMC4022513/
- `[C1]` Trecarichi et al. (2026) Beard ClinRO baricitinib response: https://pmc.ncbi.nlm.nih.gov/articles/PMC12950359/
- `[C2]` Laçej et al. (2026) Topical calcipotriol skin retention/irritancy: https://pmc.ncbi.nlm.nih.gov/articles/PMC13708349/
- `[C4]` Rajabi et al. (2019) `MIF` protective genetics: https://pubmed.ncbi.nlm.nih.gov/31154458/ (with `PMID 18160967` & `22897480`)
- `[P1]` Meguid et al. (2023) FCL monotherapy vs FCL+vitD3/TA & decorin: https://pmc.ncbi.nlm.nih.gov/articles/PMC10338624/
- `[P2]` Yim et al. (2023) Grooved HA TA microneedles: https://pmc.ncbi.nlm.nih.gov/articles/PMC10385874/
- `[P3]` Jeong et al. (2025) Baricitinib HA S-MAP (`abstract verified`): https://pubmed.ncbi.nlm.nih.gov/40484606/
- `PMC5033755` Crispin et al. (2016) `GSE80688` tofacitinib trial & `8.5-wk` relapse: `https://insight.jci.org/articles/view/89776`
- `PMID 34863853` / `PMC12368755` (`GSE148346` ritlecitinib/brepocitinib RCT): `https://pubmed.ncbi.nlm.nih.gov/34863853/`
- `PMID 29452121` (`GSE111061` tofacitinib + healthy control cohort): `https://pubmed.ncbi.nlm.nih.gov/29452121/`
