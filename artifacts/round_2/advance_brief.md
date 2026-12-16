# ADVANCE EXECUTION BRIEF

**Round:** 2 (Mutation Round 2 of 2 MAX — Final In-Silico Round)  
**Date:** 2026-12-15  
**Handoff Target:** Engine 4 (`researcher-d`) Pre-Registered Test #1A/#1B Grading -> Tier 2 Human HF Organ Culture (`Test #2`)  
**Machine-Enforced Lockfile:** [test1_protocol.lock.json](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/test1_protocol.lock.json)

---

### 1. Surviving Hypothesis & Epistemic Calibration Label

- **Primary Advancing Discovery Candidate (`Repaired Model 1B`):** **Cell-Intrinsic Hair-Follicle Epithelial `IL15RA`–`VTCN1`–`RAET1L` Immune-Privilege Polarity Loss & Non-Diluted Mast-Cell `IL10` Erosion.** Once `<5%` whole-skin bulk transcriptomic dilution (`Round 1`) and `2.5×` lympho-myeloid denominator compression (`[C4]`) are eliminated, human anagen hair-follicle epithelial cells (`KRT5+/SOX9+/KRT15+/KRT35+`) lose membrane immune-privilege guardians—specifically **`VTCN1` (`B7-H4`)** and cis-retaining **`IL15RA`** (`PDB 4GS7` non-overlapping receptor face; `[Step12-Suzuki-Abs]` polarity opposing perifollicular `DC3` `IL15` excess)—while upregulating human-specific NKG2D stress ligands (**`RAET1L`**, `ULBP3`, `MICA`) either in clinically non-lesional (`NL`) follicles or independently of cell-intrinsic `STAT1` signaling, coupled with pre-lesional `IL10`/`TGFB1` loss in non-diluted `TPSAB1+/CPA3+` mast cells (`[S5]`) that leaves resident `CD8+` T cells (`[S4-Farudodstat]`, `[C2-Kageyama]`) poised to trigger IP collapse.
  - **Epistemic Calibration Label:** `Mechanistically Plausible Untested Hypothesis` (grounded by `Portal/Data Inference from Retrieved Records` in `GTEx v10`/`HPA`/`Open Targets`/`PDB 4GS7`, `Observational / Correlational Support` in `[S5]`/`[S6]`/`[C4]`, and `Directly Demonstrated Causal Relationship` for ex vivo `IL-15Rα` rescue in `[Step12-Suzuki-Abs]`/`[P4]`, with **zero** prior AA/HF `VTCN1` studies and **zero** Turn 1 `UNVERIFIED` sources used as support).
- **Primary Null Comparator (`Model 2 Null`):** **Established `CD8+ CD69+ CD103+ TRM` / `LAMP3+ FSCN1+ DC3` (`IL15`) / `IL4R` Th2 PK-Washout + `IFNG`/`STAT1` Epithelial Bystander & Compositional Dilution** (`[C2-Shang-Abs]` `93.5%` structured tapering durability, `[C4]`, `[C5-Xi]`, `[C6-ROSE-S-Core]`).
  - **Epistemic Calibration Label:** `Established Biological Knowledge` (for `IFNG`/`STAT1`/`TRM`/`JAKi` taper framework) vs. `Observational / Correlational Support` (for `DC3`/`Th2` endotype persistence).

---

### 2. Scope Shift / Reframing Audit

Between Round 1, Round 2 Engine 1 (`artifact_2b.md`), and Engine 3 (`validation_part1.md` / `validation_part2.md`), the following surgical prunes and reframings occurred:
1. **Closed Bulk Cohorts & Round 1 Dead Ends Permanently Retired:** Whole-scalp unstratified bulk datasets (`GSE148346`, `GSE80688`, `GSE111061`, `GSE68801`, `GSE45512`) closed in Round 1 (`INVALID / QC FAILED` due to `<5%` bulb RNA dilution, absent clinical SALT GSM metadata, and `RPL13A`/`PPIA` covariance `|r_partial|` up to `0.95`), alongside pruned `MIF` blockade, systemic `HSPA5`/`ERN1`/`CALR`/`KIT`, `NUPR1` SM drugging, passive `mM` `4-PBA`/`TUDCA`, beard baricitinib resistance, and retracted `PMID 38634160`.
2. **Pruned `DHODH` / Farudodstat Systemic Selectivity (`M1c`):** Pruned as a `Hard Violation` in Engine 2 Step 13 (`biophysics_check.py`): ChEMBL `PPB = 99.0%` requires `7.0 μM` total plasma concentration for `70 nM` free drug (`[S4-Farudodstat]`) vs. `152 nM` (`THP-1`) and `486.6 nM` (`L02` hepatocytes) free cytotoxicity, `20–47×` rodent-human potency shift, `10%–13%` clinical `teriflunomide` alopecia & `6,087` FAERS `ALOPECIA` reports (`[C1-FDA-CT]`), and stalled `NCT05865041` (`UNKNOWN`, `hasResults: false`).
3. **Pruned `MC <-> CD8+` Hysteretic Bistable ON-Attractor (`Proposal 7.3`):** Pruned as a `Hard Violation` because ex vivo `MC–CD8+` functional assays were inconclusive (`[S5]` `Result S7`), anti-`OX40L` failed (`NCT06444451` terminated `[S2-CT]`), and structured tofacitinib tapering maintained `93.5%` `SALT <= 10` at week 48 (`[C2-Shang-Abs]`), refuting irreversible bistable lock-in.
4. **Pruned `Model 3` (`Proposal 7.1`: `UK-5099` -> `ATF4`/`SLC7A11`↑ + $\lambda_{\text{RD}}$ `IL-10` Collapse):** Pruned in Step 13.5 Minimal Viable Repair because `40 μM` `UK-5099` (`80:1` `ISRIB`, `[S6]`) carries `Brenk/NIH` Michael-acceptor/olefin alerts, human AA *represses* bulk `SLC7A11` across 4 lesional cohorts (`[C5-Xi]`, tightened in Turn 1) and downregulates HF keratinocyte UPR (`[C4]`), `rs570019233` (`GCST90480473`) is a rare (`AF = 0.001062`) un-replicated PheCode intron variant (`[S8-Genetics-MVP]`), and bulk `IL10` rises (`[C2-Kim-Abs]`). Its unmeasured `VTCN1` (`B7-H4`) epithelial checkpoint loss was explicitly salvaged into **Repaired Model 1B**, while `ATF4`/`SLC7A11`/`NUPR1`/`DDIT3`/`HSPA5` remain tracked as an auxiliary single-cell closure panel (`locked_panels.model_3_covariates`).
5. **Tightened Regional Beard & `IL-15RA` Context (`[C6]` & `[P4]`):** Reframed beard divergence from intrinsic immune privilege differences to facial delivery/diagnostic confounding (`[C6-ROSE-S-Core]` `87.8%` persistence & `75.0% -> 48.1%` monotherapy; `[C6-FFA]` male FFA overlap), and incorporated Turn 1 `[P4]` (`PMID 42311104`: `PM10`/ROS induces `IL-15RA` in ORS cells) as a direct directional discriminator against intrabulbar `IL15RA` depletion (`[Step12-Suzuki-Abs]`). Given the verified absence of public beard AA scRNA-seq cohorts (`artifact_1.md`), Test #1A/#1B isolates cell-type-resolved scalp cohorts first before paired scalp/beard organ culture (`Test #2`).

---

### 3. Winning Orthogonal Sieve (Pre-Registered Test #1A + Test #1B)

- **Test #1A (Primary Code-First Cell-Type-Resolved Sieve — Untouched by Engine 1 or 2):** **`GSE316832`** (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE316832`; `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE316nnn/GSE316832/suppl/GSE316832_RAW.tar`, `442.6 MB`, `GPL34281`, `PMID 41740930`). `30` human scalp 10x scRNA-seq biopsies (`41,067` cells): `11` Healthy Controls (`CON*`), `7` Non-Lesional (`NL*`), `12` Lesional (`LS*`), including **`6` within-donor matched `NL`–`LS` pairs** (`328, 420, 432, 564, 591, 722`). *Critical Droplet QC Rule:* `CON586..CON679` (`GSM9460802`–`GSM9460807`) were deposited as unfiltered raw droplet matrices (`417,198` barcodes in `CON586`), whereas `CON456..LS435` are filtered matrices; apply uniform QC (`n_genes >= 300`, `n_UMIs >= 500`, `pct_mito < 20%`) across all `30` GSMs before gating.
- **Test #1B (Independent Replication + Cross-Modal Triangulation — Untouched by Engine 1):**
  - **Cohort 1B-1:** **`GSE212447`** (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE212447`; `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE212nnn/GSE212447/suppl/GSE212447_RAW.tar`, `535.0 MB`, `GPL21697`, `PMID 37500727`). `10` human scalp 10x scRNA-seq biopsies (`4` active AA [`AA2, AA4` fresh; `AA7, AA8` frozen] vs. `6` controls [`3 C_PB` fresh punch + `3 C_SD` fresh surgical discard]). Run mandatory `AA vs C_PB` depth-matched and `fresh vs frozen` sensitivity checks.
  - **Cross-Modal Anchor 1B-2:** `Open Targets` `MONDO_0005340` (`RAET1L` `GCST000719`/`GCST004866`, TWAS `PMID 42203178`), `GTEx v10` & `HPA` (`VTCN1` epithelial exclusivity `2.88–3.07 TPM` vs `0.0` blood/fibroblast; `KRT35` `"Hair": "medium"`), and `PDB 4GS7` interface geometry (`IL-15RA` cis vs `sIL-15RA` splice caution).
  - *(Excluded from Test #1 gating: `GSE227632` missing `VTCN1`/`RAET1L`/`TPSAB1` & GEO spot coordinates; `GSE233906` CTRL/AA title-filename swaps; `GSE277469` PBMCs; `E-MTAB-13350` bulk HFs; Round 1 bulk cohorts.)*
- **Locked Biological Panels (100% Feature-Verified in `GSE316832` & `GSE212447`; Synchronized with `test1_protocol.lock.json`):**
  - *Model 1B Targets (`locked_panels.model_1`):* `VTCN1` (`ENSG00000134258`, `Q7Z7D3`), `IL15RA` (`ENSG00000134470`, `Q13261`), `RAET1L` (`ENSG00000155918`, `Q5VY80`), `ULBP3` (`ENSG00000131019`, `Q9BZM4`), `MICA` (`ENSG00000204520`, `Q29983`), `CD200` (`ENSG00000091972`, `P41217`), `IL10` (`ENSG00000136634`, `P22301`), `TGFB1` (`ENSG00000105329`, `P01137`), `TNFSF4` (`ENSG00000117586`, `P23510`), `TPSAB1` (`ENSG00000172236`, `Q15661`).
  - *Model 2 Null / Validity & Covariates (`locked_panels.model_2_null`):* `CXCL9` (`ENSG00000138755`, `Q07325`), `STAT1` (`ENSG00000115415`, `P42224`), `IFNG` (`ENSG00000111537`, `P01579`), `HLA-A` (`ENSG00000206503`, `P04439`), `B2M` (`ENSG00000166710`, `P61769`), `KRT35` (`ENSG00000197079`, `Q92764`), `IL15` (`ENSG00000164136`, `P40933`), `LAMP3` (`ENSG00000078081`, `Q9UQV4`), `CD8A` (`ENSG00000153563`, `P01732`), `CD69` (`ENSG00000110848`, `Q07108`), `ITGAE` (`ENSG00000083457`, `P38570`), `IL4R` (`ENSG00000077238`, `P24394`).
  - *Pruned Model 3 Auxiliary Check & Gating Anchors (`locked_panels.model_3_covariates`):* `ATF4` (`ENSG00000128272`, `P18848`), `SLC7A11` (`ENSG00000151012`, `Q9UPY5`), `NUPR1` (`ENSG00000176046`, `O60356`), `DDIT3` (`ENSG00000175197`, `P35638`), `HSPA5` (`ENSG00000044574`, `P11021`), `KRT5` (`ENSG00000186081`, `P13647`), `SOX9` (`ENSG00000125398`, `P48436`), `CPA3` (`ENSG00000163751`, `P15088`).
  - *Negative-Control Null Panel (`negative_control_calibration`):* `TBP` (`ENSG00000112592`, `P20226`), `HPRT1` (`ENSG00000165704`, `P00492`), `SDHA` (`ENSG00000073578`, `P31040`), `PPIA` (`ENSG00000196262`, `P62937`), `RPL13A` (`ENSG00000142541`, `P40429`) + `N = 1,000` expression-decile-matched permutation draws.
- **Exact Gating, Metrics, Validity Gate, Specificity Calibration & Cutoffs:**
  - Gate `HF_Epi_Core` (`KRT5+ or KRT14+` AND `[SOX9+ or KRT15+ or CD200+ or KRT35+]`, `PTPRC-/COL1A1-/PECAM1-`; plus `Total_Keratinocyte` sensitivity), `Mast_Cells` (`TPSAB1+` AND `[CPA3+ or KIT+]`, `PTPRC+/CD3D-/KRT5-`), `Myeloid_DC3` (`LAMP3+ or FSCN1+ or LYZ+`, `PTPRC+/CD3D-/TPSAB1-/KRT5-`), and `CD8_T_Cells` (`CD3D+/CD8A+`, `KRT5-/TPSAB1-`). Compute donor pseudobulk `log2(CPM + 1)`, `STAT1 + KRT35`-adjusted OLS residuals, `STAT1 == 0` epithelial sub-gating, within-donor paired `LS - NL` (`n = 6`), and `Delta_polarity = log2FC_epi_IL15RA - log2FC_DC3_IL15`.
  - *Validity Gate:* Median `>= 500` cells/sample (`>= 8 HC, >= 5 NL, >= 8 LS` in `GSE316832`; `>= 4 HC, >= 3 AA` in `GSE212447`); and in `LS/HC` + `AA/HC`, `CXCL9` `log2FC > +1.0 (p < 0.05)`, epithelial `STAT1` `> +0.5 (p < 0.05)`, and epithelial `HLA-A` `> +0.3 (p < 0.05)`.
  - *Specificity Calibration:* Null panel `median |log2FC| < 0.25` (`<= 1/5` at `|log2FC| >= 0.5, FDR < 0.05`; median Spearman `|r| < 0.30`) AND 6-gene Model 1B epithelial panel ranks top 5% (`p_perm < 0.05`) across `N = 1,000` expression-matched background draws in `GSE316832`.
  - *Pass Cutoff:* Validity Gate + Dual Specificity Calibration pass, AND EITHER (1) `>= 2` Model 1B epithelial targets pass (`|log2FC| >= 0.35, FDR < 0.05, p_perm < 0.05`) in `GSE316832` (`NL vs HC` or `STAT1`-adjusted/`STAT1 == 0` `LS vs HC`), `>= 1` replicates (`|log2FC_adj| >= 0.35, p < 0.05`) in `GSE212447` (`C_PB` sign conserved), and `Delta_polarity < 0`, OR (2) `Mast_Cells` `IL10` (or `TGFB1`) drops in `NL vs HC` (`log2FC <= -0.5, FDR < 0.05`) without `Mast / Total_Cells` or `Mast / NonImmune_Cells` decline (`p >= 0.05`) plus directional `GSE212447` replication.
  - *Fail Cutoff:* Validity Gate passes, but Specificity Calibration fails OR `< 2` Model 1B epithelial targets pass (`IL15RA` moves positively with `STAT1` as a bystander) AND non-diluted `Mast_Cells` show zero `NL IL10/TGFB1` decline or replication.

---

### 4. Decisive Wet-Lab Falsification Assay (`Test #2` -> `Test #3`)

Primary human microdissected scalp & paired male beard anagen VI hair-follicle organ culture (`n >= 6` donors; honoring **Cross-Species Dimensional Scaling Gate** against `0.5–1.0 mm` mouse pelage lacking `RAET1L`) perturbed via `VTCN1` siRNA vs. `VTCN1-Fc` and `rhIL-15` / `IL-15–sIL15RA` +/- `IL15RA` siRNA under `αCD3/αCD28` resident T-cell activation (`[S4-Farudodstat]`) or `PM10`/ROS (`[P4]` `PMID 42311104`), enforcing the three **Node-Decoupling** arms (`baricitinib 100 nM` `p-STAT1` clamp, anti-`CD122` `IL2RB` block, and CTS-stripped vs CTS-intact +/- anti-`IL-10`), followed by `>= 8–12 week` post-JAKi washout durability in human SCID/beige HF xenografts (`Test #3`).

---

### 5. Two-Block 0–3 Scorecard Summary (Kept Strictly Separate)

- **Repaired Model 1B (Advancing Primary Candidate):** Block A Epistemic Maturity (`1, 1, 1, 2`) | Block B Discovery Upside (`2, 2, 3, 2, 3`).
- **Model 2 (Parsimonious Clinical Null Benchmarker):** Block A Epistemic Maturity (`2, 2, 2, 2`) | Block B Discovery Upside (`1, 2, 2, 3, 1`).

---

### 6. Audited Key References (Turn 1 Verified Match URLs Only)

- `[S1-PM-OA]` King et al. (2025) Etrasimod Phase 2 RCT (`PMC12105423`): https://pmc.ncbi.nlm.nih.gov/articles/PMC12105423/
- `[S2-CT]` Terminated Anti-OX40L Trial (`NCT06444451`): https://clinicaltrials.gov/study/NCT06444451
- `[S2-R1-Anchors]` King et al. (2024) BRAVE-AA1 Withdrawal (`PMC11325239`): https://pmc.ncbi.nlm.nih.gov/articles/PMC11325239/
- `[S3]` Trecarichi et al. (2026) Beard Baricitinib (`PMC12950359`): https://pmc.ncbi.nlm.nih.gov/articles/PMC12950359/
- `[S4-Farudodstat]` Piccini et al. (2026) Resident HF T Cells (`PMC13169153`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13169153/
- `[S5]` Bertolini et al. (2014) Perifollicular Mast Cells (`PMC4022513`): https://pmc.ncbi.nlm.nih.gov/articles/PMC4022513/
- `[S6]` Pye et al. (2024) Human HF ISR / `VTCN1` (`PMC11189182`): https://pmc.ncbi.nlm.nih.gov/articles/PMC11189182/
- `[C1-FDA-CT]` `NCT05865041` & openFDA Teriflunomide Alopecia: https://clinicaltrials.gov/study/NCT05865041
- `[C2-Shang-Abs]` Shang et al. (2026) Structured JAKi Tapering (`PMID 43113898`): https://pubmed.ncbi.nlm.nih.gov/43113898/
- `[C2-Kageyama]` Kageyama et al. (2026) Cutaneous `CD8+ CD103+ TRM` (`PMC12816445`): https://pmc.ncbi.nlm.nih.gov/articles/PMC12816445/
- `[C2-Kim-Abs]` Kim et al. (2024) Cutaneous `IL10`/`OX40` (`PMID 39115359`): https://pubmed.ncbi.nlm.nih.gov/39115359/
- `[C4]` Lan et al. (2026) AA Scalp scRNA-seq (`PMC13237675`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13237675/
- `[C5-Xi]` Xi et al. (2025) 4-Cohort AA Meta-Analysis (`PMC12525155`): https://pmc.ncbi.nlm.nih.gov/articles/PMC12525155/
- `[C5-Novak-Zhang-Abs]` Zhang et al. (2026) `RAET1L` Keratinocyte TWAS (`PMID 42203178`): https://pubmed.ncbi.nlm.nih.gov/42203178/
- `[C6-ROSE-S-Core]` Vañó-Galván et al. (2026) `ROSE-S` Baricitinib (`PMC13780322`): https://pmc.ncbi.nlm.nih.gov/articles/PMC13780322/
- `[Step12-Suzuki-Abs]` Suzuki et al. (2024) Intrabulbar `IL-15Rα` (`PMID 38581915`): https://pubmed.ncbi.nlm.nih.gov/38581915/
- `[P4]` Kim et al. (2026) `PM10` ROS & `IL-15RA` in ORS (`PMID 42311104`): https://pubmed.ncbi.nlm.nih.gov/42311104/ (plus `PMID 40869132` https://pubmed.ncbi.nlm.nih.gov/40869132/ & `PMID 41579939` https://pubmed.ncbi.nlm.nih.gov/41579939/)
