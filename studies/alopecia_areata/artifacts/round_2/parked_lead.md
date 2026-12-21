# PARKED LEAD RECORD — ROUND 2 (OF 2 MAX)

**Date:** 2026-12-15  
**Round:** 2 (Hard Stop Reached — Do NOT Emit Round 3)  
**Lead:** `Repaired Model 1B` — Cell-Intrinsic Human Anagen Hair-Follicle Epithelial `IL15RA`–`VTCN1`–`RAET1L` Immune-Privilege Polarity Loss & Non-Diluted Perifollicular Mast-Cell `IL10` Erosion  
**Hypothesis Status:** `NOT FALSIFIED — Untested with Available Data`  
**Graded Test #1 Outcome:** `INVALID / QC FAILED` (`VALIDITY GATE = FAIL`; `SPECIFICITY CALIBRATION = FAIL` in `GSE316832` + `GSE212447`) — see [artifact_4_grade.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/artifact_4_grade.md)

---

### Why Untestable In Silico With Available Public Cohorts
1. **Immune / Mast-Cell Depletion in `GSE316832`:** Across `51,930` QC-passing cells (`30` scalp biopsies), `GSE316832` is strongly keratinocyte-enriched (`55.49%` `KRT5+`, `61.22%` `KRT14+`), leaving only `2.75%` (`1,427`) `PTPRC+` immune cells and **`0`** gated `Mast_Cells` (`TPSAB1+/CPA3+ or KIT+/PTPRC+/CD3D-/KRT5-`; only `8` `TPSAB1+` cells across all `30` samples). Thus the non-diluted perifollicular mast-cell `IL10`/`TGFB1` arm could not be measured in `GSE316832`.
2. **Anatomical Pooling & Positive-Control Dilution (`VALIDITY GATE = FAIL`):** Marker gating (`KRT5+/KRT14+` & `SOX9+/KRT15+/CD200+/KRT35+`) pools abundant upper-ORS/interfollicular basal keratinocytes with scarce lower-bulb matrix cells (`KRT35` `4.7% -> 0.08%` in `GSE316832`), diluting canonical AA positive controls (`CXCL9`, epithelial `STAT1`, `HLA-A`) below `p < 0.05` across both `GSE316832` (`LS/HC`) and `GSE212447` (`AA/HC`, `n = 4 vs 6` mixing fresh and frozen samples).
3. **3' 10x Capture Sparsity & Post-JAKi Gap:** Low-abundance membrane/cytokine targets (`RAET1L` `0.29–0.65%` positive cells, `ULBP3` `0–0.65%`, `VTCN1` `0.39%` in `GSE212447` AA, `IL10` `0.58–0.95%` in `GSE212447` mast cells) fall near 10x dropout limits, and no public human scalp or beard scRNA-seq cohort profiles post-JAKi withdrawal (`baricitinib`/`tofacitinib` washout).

---

### Next Decisive Test (Direct Escalation to Tier 2 Wet-Lab & Spatial Assay — Test #2 / Test #3)
1. **Anatomically Segmented Human Scalp & Paired Male Beard Anagen VI Hair-Follicle Organ Culture (`Test #2`):**
   - Microdissect intact human scalp and paired male beard anagen VI hair follicles (`3–5 mm` bulb depth; honoring the Cross-Species Dimensional Scaling Gate against `0.5–1.0 mm` mouse pelage lacking `RAET1L`, `n >= 6` donors).
   - Quantify compartment-resolved bulb matrix / proximal ORS **`VTCN1`**, **`IL15RA`**, **`RAET1L`**, and perifollicular connective-tissue-sheath **`TPSAB1+ IL10+`** mast-cell density via RNAscope / quantitative IF (rather than dissociated 3' scRNA-seq).
   - Perturb via **`VTCN1` siRNA** vs. **`VTCN1-Fc`** and **`rhIL-15` / `IL-15–sIL15RA` +/- `IL15RA` siRNA** under the three locked **Node-Decoupling** arms: (i) continuous **`100 nM` baricitinib** (`p-STAT1` clamp), (ii) anti-**`CD122` (`IL2RB`)** blockade, and (iii) CTS-stripped vs. CTS-intact follicles +/- anti-**`IL-10`**.
2. **Multi-Week Post-JAKi Washout (`Test #3`):** Human scalp/beard xenografts on SCID/beige mice (`>= 8–12 week` post-baricitinib washout) testing whether epithelial `VTCN1-Fc` / intrabulbar `IL-15Rα` support cuts post-JAKi IP relapse by `>= 30–40%`.

---

### Re-Entry Trigger
Re-open in-silico grading **ONLY** if a newly deposited public human AA dataset provides: (a) **spatially resolved or laser-capture microdissected** anagen hair-bulb matrix/pORS + perifollicular CTS (`> 50` mast cells/donor and verified `CXCL9`/`STAT1`/`HLA-A` Validity Gate `p < 0.05` in `LS/HC`), **or** (b) longitudinal post-JAKi withdrawal human scalp/beard spatial/single-cell profiles with `>= 8` donors/arm.
