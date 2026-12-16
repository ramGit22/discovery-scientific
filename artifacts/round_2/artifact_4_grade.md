# ARTIFACT 4: TEST #1 PRE-REGISTERED GRADING REPORT

**Round:** 2 (Mutation Round 2 of 2 MAX — Final In-Silico Round)  
**Date:** 2026-12-15  
**Grader:** Researcher D (Pre-Registered Outcome Auditor, Engine 4)  
**Pre-Registration Lockfile:** [test1_protocol.lock.json](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/test1_protocol.lock.json)  
**Analysis Script & Output:** [grade_test1.py](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/grade_test1.py) | [grade_test1_results.json](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/grade_test1_results.json)

---

### Step 20: Input Integrity, Contrast Direction, Validity Gate & Negative-Control Audit

#### 1. File / Input Inventory
All files were parsed programmatically via deterministic Python (`grade_test1.py`, `SEED = 42`, `N_PERM = 1000`, `numpy`/`scipy`/`pandas` offline via `uv`) directly from `data/test_1/` without inspecting browser summaries or calling `.toarray()` on unfiltered droplet matrices:
- **Test #1A (`GSE316832`):**
  - Metadata: `data/test_1/GSE316832_series_matrix.txt.gz` (`30` GSM entries: `GSM9460802`–`GSM9460831`).
  - Expression matrices: `data/test_1/GSE316832_raw/` (`90` files = `30` 10x triplets `barcodes.tsv.gz`, `features.tsv.gz` [`38,606` features; columns: `Ensembl ID`, `Gene Symbol`, `Feature Type`], `matrix.mtx.gz`).
  - Droplet QC (`n_genes >= 300`, `n_UMIs >= 500`, `pct_mito < 20%`): Removed `~2.19M` empty ambient droplets across unfiltered `CON586..CON679` (`318,441–444,185` raw barcodes/sample -> `539–1,869` QC cells/sample) and uniformly filtered `CON456..LS435`, yielding **`51,930` QC-passing cells** across `30` samples (median **`1,274.5` QC cells/sample**; range `160` in `LS722` to `8,248` in `CON492`).
- **Test #1B-1 (`GSE212447`):**
  - Metadata: `data/test_1/GSE212447_series_matrix.txt.gz` (`10` GSM entries: `GSM6532919`–`GSM6532928`).
  - Expression matrices: `data/test_1/GSE212447_raw/` (`30` files = `10` 10x triplets; `33,538` features; columns: `Ensembl ID`, `Gene Symbol`, `Feature Type`).
  - Uniform QC yielded **`62,058` QC-passing cells** across `10` samples (median **`6,492.0` QC cells/sample**; range `2,514` in `C_SD2` to `9,392` in `AA7`).
- **Feature Mapping Verification:** `35/35` locked biological IDs + `10/10` gating genes mapped uniquely (`1:1` symbol-to-row) in both `GSE316832` (`38,606` features) and `GSE212447` (`33,538` features).

#### 2. Contrast Direction Verification
Exact numerator vs. denominator direction was verified directly from `!Sample_characteristics_ch1`, `!Sample_title`, and `!Sample_supplementary_file_1` headers in both `series_matrix.txt.gz` files:
- **`GSE316832`:** `cell type: Healthy Control` (`CON*`, `n = 11` HC) vs. `cell type: Nonlesional` (`NL*`, `n = 7` NL) vs. `cell type: Lesional` (`LS*`, `n = 12` LS), with `6` within-donor matched `NL–LS` pairs verified by sample tag suffixes (`328, 420, 432, 564, 591, 722`). Contrasts computed strictly as **`NL - HC`**, **`LS - HC`**, and **`Paired LS - NL`**. Positive-control direction check: `CXCL9` overall `LS - HC` = `+1.0579` (immune `LS - HC` = `+2.0530`), `KRT35` `HF_Epi_Core` `LS - HC` = `-3.1249`, `B2M` `HF_Epi_Core` `LS - HC` = `+0.6774` — confirming AA lesional inflammatory upregulation and hair-matrix keratin loss match numerator `LS` vs. denominator `HC`.
- **`GSE212447`:** `disease state: AA` (`AA2, AA4` fresh; `AA7, AA8` frozen; `n = 4`) vs. `HC` (`n = 6`: `C_PB1–3` fresh punch biopsies + `C_SD1–3` fresh surgical discards). Contrasts computed strictly as **`AA - HC`**, **`AA - C_PB`**, and **`fresh AA - HC`**. Positive-control direction check: `CXCL9` overall `AA - HC` = `+2.4025` (`HLA-A` overall = `+0.6259, p = 0.0323`; `KRT35` `HF_Epi_Core` = `-3.3000`). Zero sign flips occurred (`Direction-Verified Value == Raw Value`).

#### 3. Pre-Registered Validity / Sanity-Check Gate
Evaluated strictly against `test1_protocol.lock.json` (`validity_gate`) BEFORE grading Model 1B:
1. **Cell-Capture & Donor Gate (`PASS`):**
   - `GSE316832`: Median `1,274.5` QC cells/sample (`>= 500`); `11 HC` (`>= 8`), `7 NL` (`>= 5`), and `12 LS` (`>= 8`) donors all yielded `>= 10` `HF_Epi_Core` cells/donor (range `41–5,204`).
   - `GSE212447`: Median `6,492.0` QC cells/sample (`>= 500`); `6 HC` (`>= 4`) and `4 AA` (`>= 3`) donors all yielded `>= 10` `HF_Epi_Core` cells/donor (range `227–1,834`).
2. **AA Biology Positive Control Gate (`FAIL`):**
   - `GSE316832` (`LS / HC`, `n = 12 vs 11`):
     - `CXCL9` (`All_QC_Cells`): `log2FC = +1.0579`, `p_welch = 0.1664` (`p_mwu = 0.0529`) — **FAILS `p < 0.05`** (`Immune_Cells`, `n = 10 vs 8`: `log2FC = +2.0530`, `p_welch = 0.0656` — also fails `p < 0.05`).
     - Epithelial (`HF_Epi_Core`) `STAT1`: `log2FC = +0.3374`, `p_welch = 0.1090` — **FAILS BOTH `> +0.5` AND `p < 0.05`** (`Total_Keratinocyte` sensitivity: `+0.3722, p = 0.0609`, also fails).
     - Epithelial (`HF_Epi_Core`) `HLA-A`: `log2FC = +0.4537`, `p_welch = 0.2007` — **FAILS `p < 0.05`**.
   - `GSE212447` (`AA / HC`, `n = 4 vs 6`):
     - `CXCL9` (`All_QC_Cells`): `log2FC = +2.4025`, `p_welch = 0.1362` — **FAILS `p < 0.05`** (`Immune_Cells`: `+1.3941, p = 0.3364`).
     - Epithelial (`HF_Epi_Core`) `STAT1`: `log2FC = -0.3247`, `p_welch = 0.5512` — **FAILS BOTH `> +0.5` (negative sign) AND `p < 0.05`**.
     - Epithelial (`HF_Epi_Core`) `HLA-A`: `log2FC = +0.2480`, `p_welch = 0.4123` — **FAILS BOTH `> +0.3` AND `p < 0.05`**.
   - **Compartment Diagnostic:** `GSE316832` is heavily epidermal/keratinocyte-enriched (`55.49%` `KRT5+`, `61.22%` `KRT14+`, only `2.75%` `PTPRC+` immune cells, `0.28%` `CXCL9+` cells, and **`0` gated `Mast_Cells`** across all 30 biopsies; only `8` `TPSAB1+` cells total = `0.02%`), while `HF_Epi_Core` (`KRT5+/KRT14+` & `SOX9+/KRT15+/CD200+/KRT35+`) pools abundant upper-ORS/interfollicular keratinocytes with scarce anagen bulb matrix (`KRT35` `4.7%` HC -> `0.08%` LS), diluting epithelial `STAT1`/`HLA-A` below significance. `GSE212447` (`n = 4 AA` vs `6 HC`, mixing fresh/frozen `AA`) is small-sample underpowered at donor pseudobulk (`p > 0.13` for `CXCL9`/`STAT1`/`HLA-A`).

VALIDITY GATE = FAIL

#### 4. Negative-Control & Background Specificity Calibration
1. **Null Housekeeping Panel (`TBP`, `HPRT1`, `SDHA`, `PPIA`, `RPL13A`) inside `HF_Epi_Core`:**
   - Magnitude & FDR check **passes**: median `|log2FC|` is `0.1477` (`NL/HC` unadj), `0.0994` (`NL/HC` `STAT1+KRT35`-adj), `0.0692` (`LS/HC` `STAT1+KRT35`-adj), and `0.1257` (`AA/HC` `STAT1+KRT35`-adj) — all `< 0.25` — with **`0/5`** genes reaching `|log2FC| >= 0.5` at `FDR < 0.05`.
   - Donor-level Spearman `|r|` against the 6 Model 1B epithelial genes: `GSE316832` median `|r| = 0.1860` (`< 0.30`, passes), **but `GSE212447` median `|r| = 0.3319` (`>= 0.30`, FAILS `< 0.30` threshold)**.
2. **`N = 1,000` Expression-Decile-Matched Permutation Rank Test (`GSE316832` `HF_Epi_Core`, `SEED = 42`):**
   - Across `20,881` detected `HF_Epi_Core` genes (`mean log2(CPM+1) >= 0.25`; all 6 Model 1B epithelial genes met `>= 0.25`: `VTCN1 = 3.53`, `IL15RA = 3.02`, `RAET1L = 0.46`, `ULBP3 = 0.56`, `MICA = 4.18`, `CD200 = 5.42`), the 6-gene Model 1B panel failed to beat random decile-matched draws (`top 5%`, `p_perm < 0.05`):
     - `NL vs HC` (unadjusted): `obs mean(|t|) = 1.0765` vs perm mean `0.8503` (95th pct `1.3365`), **`p_perm = 0.1998`** (`FAIL`).
     - `NL vs HC` (`STAT1+KRT35`-adj): `obs mean(|t_resid|) = 1.2374` vs perm mean `1.0742` (95th pct `1.6473`), **`p_perm = 0.2837`** (`FAIL`).
     - `LS vs HC` (`STAT1+KRT35`-adj): `obs mean(|t_resid|) = 0.9175` vs perm mean `1.1801` (95th pct `1.8150`), **`p_perm = 0.7383`** (`FAIL`).

SPECIFICITY CALIBRATION = FAIL

---

### Step 21: Pre-Registered Target Extraction Table

All values below are exact programmatic outputs from `artifacts/round_2/grade_test1_results.json`. Because all contrasts were coded explicitly as `Case - Control` (`NL - HC`, `LS - HC`, `AA - HC`), `Direction-Verified Value` equals `Raw Value` (zero sign flips). `FDR_epi6` denotes Benjamini–Hochberg across the 6 Model 1B epithelial genes; `FDR_all35` denotes BH across all 35 locked identifiers.

| Panel (Model 1 / Model 2 / Model 3 / Control) | Biological ID (Gene / Variant / Metric) | Source File / Contrast | Raw Value (e.g., log2FC / Score) | Direction-Verified Value | Significance (e.g., padj / p-value) | Pre-Registered Criterion | Status (PASS / FAIL / MISSING) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Model 1** | `VTCN1` (`ENSG00000134258`) | `GSE316832` `HF_Epi_Core` (`NL/HC` unadj / adj) | `+1.2045` / `+1.3409` | `+1.2045` / `+1.3409` (opposite) | `p = 0.0109` (`FDR_epi6 = 0.0655`) / `p_adj = 0.0214` (`FDR_epi6 = 0.0643`) | `log2FC <= -0.35`, `FDR < 0.05`, `p_perm < 0.05` | **FAIL** (Opposite `↑` in `NL`) |
| **Model 1** | `VTCN1` (`ENSG00000134258`) | `GSE316832` `HF_Epi_Core` (`LS/HC` adj / `STAT1==0` / paired `LS-NL`) | `-0.1965` / `-1.0105` / `-1.7366` | `-0.1965` / `-1.0105` / `-1.7366` | `p_adj = 0.7948` (`FDR = 0.7948`) / `p = 0.1066` / `p_pair = 0.0589` | `log2FC_adj <= -0.35`, `FDR < 0.05` | **FAIL** |
| **Model 1** | `VTCN1` (`ENSG00000134258`) | `GSE212447` `HF_Epi_Core` (`AA/HC` adj / `AA/C_PB` adj / `STAT1==0`) | `-1.0140` / `-0.8527` / `-1.1878` | `-1.0140` / `-0.8527` / `-1.1878` | `p_adj = 0.0018` (`FDR_epi6 = 0.0108`) / `p_adj = 0.0261` / `p = 0.0029` | Rep `\|log2FC_adj\| >= 0.35`, `p < 0.05` (`C_PB` same sign) | **PASS** (1B rep only; `0.39%` AA cells) |
| **Model 1** | `IL15RA` (`ENSG00000134470`) | `GSE316832` `HF_Epi_Core` (`NL/HC` adj / `LS/HC` adj / `GSE212447` `AA/HC` adj) | `-0.6037` / `-0.5960` / `-0.1422` | `-0.6037` / `-0.5960` / `-0.1422` | `p_adj = 0.0099` (`FDR_epi6 = 0.0595`) / `p_adj = 0.0726` / `p_adj = 0.7277` | `log2FC <= -0.35`, `FDR < 0.05`, `p_perm < 0.05` | **FAIL** (Nominal `NL` `p<0.01`, fails `FDR`/`p_perm`) |
| **Model 1** | `RAET1L` (`ENSG00000155918`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-0.1758` / `-0.2713` / `-0.7656` | `-0.1758` / `-0.2713` / `-0.7656` (opposite) | `p = 0.5374` / `p_adj = 0.3232` / `p_adj = 0.0503` (`p_welch = 0.0257`) | `log2FC >= +0.35`, `FDR < 0.05` | **FAIL** (`0.3–0.4%` pos cells; trends `↓`) |
| **Model 1** | `ULBP3` (`ENSG00000131019`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-0.0594` / `-0.1579` / `-0.2073` | `-0.0594` / `-0.1579` / `-0.2073` | `p = 0.8434` / `p_adj = 0.5852` / `p_adj = 0.0632` (`p_welch = 0.0131`) | `log2FC >= +0.35`, `FDR < 0.05` | **FAIL** (`0–0.6%` pos cells) |
| **Model 1** | `MICA` (`ENSG00000204520`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `+0.1189` / `+0.1605` / `+0.1558` | `+0.1189` / `+0.1605` / `+0.1558` | `p = 0.4955` / `p_adj = 0.3031` / `p_adj = 0.3650` | `log2FC >= +0.35`, `FDR < 0.05` | **FAIL** |
| **Model 1** | `CD200` (`ENSG00000091972`) | `GSE316832` `HF_Epi_Core` (`NL/HC` adj / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-0.4017` / `-0.1935` / `+0.0066` | `-0.4017` / `-0.1935` / `+0.0066` | `p_adj = 0.2366` / `p_adj = 0.4848` / `p_adj = 0.9887` | `log2FC <= -0.35`, `FDR < 0.05` | **FAIL** |
| **Model 1** | `IL10` (`ENSG00000136634`) | `GSE316832` `Mast_Cells` (`0` cells) / `GSE212447` `Mast_Cells` (`n=4 vs 6`) | `NaN` / `-0.4642` | `MISSING` / `-0.4642` | `N/A` / `p = 0.7337` (`0.58%` vs `0.95%` pos) | `NL` `log2FC <= -0.5, FDR < 0.05` + `GSE212447` rep | **MISSING** (`GSE316832` `0` mast cells) / **FAIL** (`GSE212447`) |
| **Model 1** | `TGFB1` (`ENSG00000105329`) | `GSE316832` `Mast_Cells` (`0` cells) / `GSE212447` `Mast_Cells` / `GSE316832` `HF_Epi_Core` `LS/HC` adj | `NaN` / `+0.3811` / `-0.7833` | `MISSING` / `+0.3811` / `-0.7833` | `N/A` / `p = 0.4075` / `p_adj = 0.0291` (`FDR_35 = 0.2543`) | `NL` `Mast_Cells` `<= -0.5, FDR < 0.05` | **MISSING** (`GSE316832` Mast) / **FAIL** (`GSE212447`) |
| **Model 1** | `TNFSF4` (`ENSG00000117586`) | `GSE316832` `Mast_Cells` (`0` cells) / `GSE212447` `Mast_Cells` (`n=4 vs 6`) | `NaN` / `+0.5618` | `MISSING` / `+0.5618` | `N/A` / `p = 0.3910` (`0.32%` vs `0.00%` pos) | Directional `↑` (`p < 0.05`) in `GSE212447` | **MISSING** (`GSE316832` Mast) / **FAIL** (`GSE212447`) |
| **Model 1** | `TPSAB1` (`ENSG00000172236`) | `GSE316832` (`Mast/Total` `0/51,930`) / `GSE212447` (`Mast/NonImm`, `Mast_Cells`) | `0.0` (`8` UMI total) / `log2FC = +0.3821` | `0.0` / `+0.3821` | `N/A` / `Mast/NonImm p = 0.8441`, `expr p = 0.5353` | Mast gate + `Mast/NonImmune` unchanged (`p >= 0.05`) | **MISSING** (`GSE316832` depleted) / **PASS** (`GSE212447` non-diluted) |
| **Model 1 (Metric)** | `Delta_polarity` (`Epi IL15RA - DC3 IL15`) | `GSE316832` (`LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-1.7486` / `-1.2869` | `-1.7486` / `-1.2869` | `Epi p_adj = 0.0726 / 0.7277`; `DC3 IL15 p = 0.0753 / 0.0987` | `Delta_polarity < 0` | **PASS** (directional; `p > 0.05`) |
| **Model 2 (Validity)** | `CXCL9` (`ENSG00000138755`) | `GSE316832` (`All` / `Imm` `LS/HC`) & `GSE212447` (`All` / `Imm` `AA/HC`) | `+1.0579` (`+2.0530`) / `+2.4025` (`+1.3941`) | `+1.0579` (`+2.0530`) / `+2.4025` (`+1.3941`) | `p = 0.1664` (`0.0656`) / `p = 0.1362` (`0.3364`) | Validity Gate: `log2FC > +1.0` & `p < 0.05` in BOTH | **FAIL** (Validity Gate `p >= 0.05`) |
| **Model 2 (Validity)** | `STAT1` (`ENSG00000115415`) | `GSE316832` `HF_Epi_Core` (`LS/HC`) & `GSE212447` `HF_Epi_Core` (`AA/HC`) | `+0.3374` / `-0.3247` | `+0.3374` / `-0.3247` | `p = 0.1090` / `p = 0.5512` | Validity Gate: `log2FC > +0.5` & `p < 0.05` in BOTH | **FAIL** (Validity Gate) |
| **Model 2 (Validity)** | `HLA-A` (`ENSG00000206503`) | `GSE316832` `HF_Epi_Core` (`LS/HC`) & `GSE212447` `HF_Epi_Core` (`AA/HC`) | `+0.4537` / `+0.2480` | `+0.4537` / `+0.2480` | `p = 0.2007` / `p = 0.4123` (`All_QC` `p = 0.0323`) | Validity Gate: `log2FC > +0.3` & `p < 0.05` in BOTH | **FAIL** (Validity Gate) |
| **Model 2 (Null)** | `IFNG` (`ENSG00000111537`) | `GSE316832` (`All` `LS/HC`) & `GSE212447` (`All` / `CD8` `AA/HC`) | `+0.5364` / `+2.5441` (`CD8 +1.6926`) | `+0.5364` / `+2.5441` (`+1.6926`) | `p = 0.0583` / `p = 0.0784` (`CD8 p = 0.0831`) | Effector comparator (`↑` in AA) | **FAIL** (`p > 0.05`) |
| **Model 2 (Null)** | `B2M` (`ENSG00000166710`) | `GSE316832` `HF_Epi_Core` (`LS/HC`) & `GSE212447` (`All` / `Epi` `AA/HC`) | `+0.6774` / `+0.5667` (`Epi +0.1991`) | `+0.6774` / `+0.5667` (`+0.1991`) | `p = 0.0103` / `p = 0.0144` (`Epi p = 0.4975`) | MHC-I IP readout (`↑` in AA) | **PASS** (`GSE316832` Epi; `GSE212447` All) |
| **Model 2 (Null)** | `KRT35` (`ENSG00000197079`) | `GSE316832` `HF_Epi_Core` (`LS/HC`) & `GSE212447` (`AA/HC` / `STAT1==0`) | `-3.1249` / `-3.3000` (`-4.0219`) | `-3.1249` / `-3.3000` (`-4.0219`) | `p = 0.0615` / `p = 0.0841` (`STAT1==0 p = 0.0167`) | Matrix mass covariate (`↓` in LS/AA) | **PASS** (`GSE212447` `STAT1==0`) |
| **Model 2 (Null)** | `IL15` (`ENSG00000164136`) | `GSE316832` `DC3` (`LS/HC`) & `GSE212447` `DC3` (`AA/HC`) / `Epi` (`NL/HC` adj) | `+1.1527` / `+1.1447` / `-0.9436` | `+1.1527` / `+1.1447` / `-0.9436` | `p = 0.0753` / `p = 0.0987` / `p_adj = 0.0193` | `DC3` trans-presentation (`> 0` for polarity) | **PASS** (directional `> 0` in `DC3`; `p > 0.05`) |
| **Model 2 (Null)** | `LAMP3` (`ENSG00000078081`) | `GSE316832` `DC3` (`LS/HC`) / `Epi` (`LS/HC`) & `GSE212447` `DC3` (`AA/HC`) | `+4.1841` / `-0.6723` / `+0.6379` | `+4.1841` / `-0.6723` / `+0.6379` | `p = 0.4083` / `p = 0.0144` / `p = 0.2635` | `DC3` maturity comparator | **FAIL** (`DC3 p > 0.05`) |
| **Model 2 (Null)** | `CD8A` (`ENSG00000153563`) | `GSE316832` (`All` `LS/HC`) & `GSE212447` (`All` / `CD8` `AA/HC`) | `+0.7141` / `+1.7736` (`-0.4384`) | `+0.7141` / `+1.7736` (`-0.4384`) | `p = 0.0261` / `p = 0.1047` (`CD8 p = 0.0362`) | `CD8+` infiltration anchor (`↑` overall) | **PASS** (`GSE316832` All `p<0.05`) |
| **Model 2 (Null)** | `CD69` (`ENSG00000110848`) | `GSE316832` `HF_Epi_Core` (`LS/HC`) & `GSE212447` `CD8` (`AA/HC`) | `+0.5105` / `-0.0957` | `+0.5105` / `-0.0957` | `p = 0.0454` / `p = 0.8188` | `TRM` residency comparator | **FAIL** (`CD8` `p > 0.05`; `GSE316832` `CD8` `n_ctrl=0`) |
| **Model 2 (Null)** | `ITGAE` (`ENSG00000083457`) | `GSE316832` `HF_Epi_Core` (`LS/HC` / paired) & `GSE212447` `CD8` (`AA/HC`) | `-0.1041` (`-0.3472`) / `+1.3599` | `-0.1041` (`-0.3472`) / `+1.3599` | `p = 0.5162` (`p_pair = 0.0583`) / `p = 0.1918` | `CD103` `TRM` comparator | **FAIL** (`p > 0.05`) |
| **Model 2 (Null)** | `IL4R` (`ENSG00000077238`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` `CD8` (`AA/HC`) | `-0.6409` / `-0.8746` / `+0.0366` | `-0.6409` / `-0.8746` / `+0.0366` | `p = 0.0373` / `p_adj = 0.0085` (`FDR_35 = 0.1495`) / `p = 0.8933` | Th2 axis comparator | **FAIL** (`FDR > 0.05`) |
| **Model 3 (Aux)** | `ATF4` (`ENSG00000128272`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-0.0560` / `-0.1940` / `+0.0731` | `-0.0560` / `-0.1940` / `+0.0731` | `p = 0.5610` / `p_adj = 0.1067` / `p_adj = 0.8771` | Auxiliary ISR closure (pruned) | **FAIL** (Null; confirms M3 closure) |
| **Model 3 (Aux)** | `SLC7A11` (`ENSG00000151012`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` unadj/adj) | `-0.7481` / `-0.9802` / `-0.7710` (`+0.1319`) | `-0.7481` / `-0.9802` / `-0.7710` (`+0.1319`) | `p = 0.2295` / `p_adj = 0.0711` / `p = 0.2341` (`p_adj = 0.6961`) | Auxiliary ISR closure (expected null/repressed) | **FAIL** (No `↑`; confirms M3 closure) |
| **Model 3 (Aux)** | `NUPR1` (`ENSG00000176046`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-0.2077` / `-0.1020` / `+0.1333` | `-0.2077` / `-0.1020` / `+0.1333` | `p = 0.1048` / `p_adj = 0.6275` / `p_adj = 0.7124` | Auxiliary ISR closure (pruned) | **FAIL** (Null; confirms M3 closure) |
| **Model 3 (Aux)** | `DDIT3` (`ENSG00000175197`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `+0.5160` / `+0.7189` / `-0.6191` | `+0.5160` / `+0.7189` / `-0.6191` | `p = 0.1679` / `p_adj = 0.0435` (`FDR_35 = 0.2881`) / `p_adj = 0.4495` | Auxiliary ISR closure (pruned) | **FAIL** (`FDR > 0.05`, opposite `GSE212447`) |
| **Model 3 (Aux)** | `HSPA5` (`ENSG00000044574`) | `GSE316832` `HF_Epi_Core` (`NL/HC` / `LS/HC` adj) & `GSE212447` (`AA/HC` adj) | `-0.0340` / `-0.1105` / `-0.2413` | `-0.0340` / `-0.1105` / `-0.2413` | `p = 0.8284` / `p_adj = 0.5488` / `p_adj = 0.4633` | Auxiliary UPR closure (pruned) | **FAIL** (Null; confirms M3 closure) |
| **Model 3 (Gate)** | `KRT5` (`ENSG00000186081`) | `GSE316832` `HF_Epi_Core` (`LS/HC` adj) & `GSE212447` (`AA/HC`) | `-0.9161` / `+0.4584` | `-0.9161` / `+0.4584` | `p_adj = 0.0000` (`FDR_35 = 0.0014`) / `p = 0.0235` | Lineage gate (`55.49%` of `GSE316832`) | **PASS** (Gate anchor present) |
| **Model 3 (Gate)** | `SOX9` (`ENSG00000125398`) | `GSE316832` `HF_Epi_Core` (`LS/HC` adj) & `GSE212447` (`AA/HC`) | `-0.2162` / `-0.0461` | `-0.2162` / `-0.0461` | `p_adj = 0.4139` / `p = 0.9002` | ORS/bulge lineage gate (`21.96%` of `GSE316832`) | **PASS** (Gate anchor present) |
| **Model 3 (Gate)** | `CPA3` (`ENSG00000163751`) | `GSE316832` (`9` cells total) & `GSE212447` `Mast_Cells` (`AA/HC`) | `NaN` (`0` Mast) / `+0.1388` | `MISSING` (`GSE316832`) / `+0.1388` | `N/A` / `p = 0.6405` (`98.2%` vs `96.3%` pos) | Mast co-gating anchor | **MISSING** (`GSE316832` Mast) / **PASS** (`GSE212447`) |
| **Control (Null)** | `TBP` (`ENSG00000112592`) | `GSE316832` (`NL` / `LS` adj) & `GSE212447` (`AA` adj) `HF_Epi_Core` | `+0.1472` / `-0.0190` / `+0.1986` | `+0.1472` / `-0.0190` / `+0.1986` | `p = 0.3012` / `p_adj = 0.8786` / `p_adj = 0.5474` (`FDR > 0.50`) | `\|log2FC\| < 0.25`, null `FDR >= 0.05` | **PASS** (Stable null) |
| **Control (Null)** | `HPRT1` (`ENSG00000165704`) | `GSE316832` (`NL` / `LS` adj) & `GSE212447` (`AA` adj) `HF_Epi_Core` | `+0.2543` / `+0.0692` / `-0.3989` | `+0.2543` / `+0.0692` / `-0.3989` | `p = 0.0852` / `p_adj = 0.5383` / `p_adj = 0.1925` (`FDR >= 0.24`) | Null (`< 0.5` at `FDR < 0.05`) | **PASS** (Null; `GSE212447` trend) |
| **Control (Null)** | `SDHA` (`ENSG00000073578`) | `GSE316832` (`NL` / `LS` adj) & `GSE212447` (`AA` adj) `HF_Epi_Core` | `+0.3076` / `+0.2081` / `+0.1257` | `+0.3076` / `+0.2081` / `+0.1257` | `p = 0.1815` / `p_adj = 0.3666` / `p_adj = 0.7176` (`FDR >= 0.45`) | Null (`< 0.5` at `FDR < 0.05`) | **PASS** (Stable null) |
| **Control (Null)** | `PPIA` (`ENSG00000196262`) | `GSE316832` (`NL` / `LS` adj) & `GSE212447` (`AA` adj) `HF_Epi_Core` | `-0.0301` / `+0.1197` / `+0.0022` | `-0.0301` / `+0.1197` / `+0.0022` | `p = 0.8442` / `p_adj = 0.4374` / `p_adj = 0.9868` (`FDR >= 0.84`) | `\|log2FC\| < 0.25`, null `FDR >= 0.05` | **PASS** (Stable null) |
| **Control (Null)** | `RPL13A` (`ENSG00000142541`) | `GSE316832` (`NL` / `LS` adj) & `GSE212447` (`AA` adj) `HF_Epi_Core` | `-0.1477` / `-0.0010` / `+0.0577` | `-0.1477` / `-0.0010` / `+0.0577` | `p = 0.4447` / `p_adj = 0.9948` / `p_adj = 0.7600` (`FDR >= 0.55`) | `\|log2FC\| < 0.25`, null `FDR >= 0.05` | **PASS** (Stable null) |
| **Control (Perm)** | `N = 1,000` Matched Background | `GSE316832` `HF_Epi_Core` (`NL/HC` unadj / adj; `LS/HC` adj) | `obs = 1.0765 / 1.2374 / 0.9175` | `p_perm = 0.1998 / 0.2837 / 0.7383` | `p_perm >= 0.20` across all 3 models | `p_perm < 0.05` (`top 5%`) | **FAIL** |

---

### Step 22: Locked Cutoff Adjudication & Epistemic Update

#### 1. Exact Rule Check
- **Locked `pass_cutoff` (`test1_protocol.lock.json`):**
  > `"Validity Gate = PASS AND Dual Specificity Calibration (Null Panel + p_perm < 0.05) = PASS AND EITHER: (1) Inside GSE316832 HF_Epi_Core (NL vs HC OR STAT1-adjusted LS vs HC OR STAT1==0 epithelial sub-gate), >= 2 Model 1B epithelial genes (VTCN1 down, IL15RA down, RAET1L up, ULBP3 up, MICA up, CD200 down) shift in pre-registered direction (|log2FC| >= 0.35, FDR < 0.05, p_perm < 0.05), >= 1 core epithelial gene independently replicates in the same direction (|log2FC_adj| >= 0.35, p < 0.05) in GSE212447 (retaining sign in C_PB-only check), AND epithelial IL15RA shifts negatively relative to DC3 LAMP3+ myeloid IL15 (Delta_polarity < 0); OR (2) Inside GSE316832 Mast_Cells (TPSAB1+/CPA3+), intra-mast-cell IL10 (or TGFB1) decreases in NL vs HC (log2FC <= -0.5, FDR < 0.05) while Mast/Total_Cells and Mast/NonImmune_Cells stay unchanged (p >= 0.05), paired with directional Mast_Cells replication (IL10 down or TNFSF4 up, p < 0.05) in GSE212447."`
- **Locked `fail_cutoff` (`test1_protocol.lock.json`):**
  > `"Validity Gate = PASS AND EITHER (a) Specificity Calibration fails (>= 2/5 housekeeping controls at |log2FC| >= 0.5 and FDR < 0.05 OR p_perm >= 0.05), OR (b) < 2 Model 1B epithelial genes survive NL vs HC or STAT1-adjusted/STAT1==0 LS vs HC in GSE316832 (despite adequate detection >= 10% cells or >= 5 donors/group) or IL15RA correlates positively with STAT1 across both cohorts (Model 2/PMID 42311104 bystander) AND Mast_Cells (>= 5 cells/donor in >= 5 donors/group) show zero NL vs HC IL10/TGFB1 loss (FDR >= 0.05) or zero replication in GSE212447."`
- **Exact Tally:**
  - `VALIDITY GATE` = **`FAIL`** (`0/6` positive-control marker-cohort pairs reached `p < 0.05`: `GSE316832` `CXCL9` `p = 0.1664`, `STAT1` `p = 0.1090`, `HLA-A` `p = 0.2007`; `GSE212447` `CXCL9` `p = 0.1362`, `STAT1` `-0.3247, p = 0.5512`, `HLA-A` `p = 0.4123`; plus `0` gated `Mast_Cells` in `GSE316832`).
  - `SPECIFICITY CALIBRATION` = **`FAIL`** (`p_perm = 0.1998–0.7383 >= 0.05` across all 3 `GSE316832` models; `GSE212447` median Spearman `|r| = 0.3319 >= 0.30`).
  - Model 1B Epithelial Criterion in `GSE316832`: **`0/6`** passed `FDR < 0.05` + `p_perm < 0.05` in pre-registered direction (`IL15RA` `NL/HC` adj `-0.6037`, `p = 0.0099`, `FDR_epi6 = 0.0595`; `VTCN1` shifted *opposite* in `NL/HC` `+1.2045`, `p = 0.0109`; `RAET1L`/`ULBP3` sparse `< 0.7%` cells and trended negative). Note that in `GSE212447`, `VTCN1` replicated downward (`adj = -1.0140, p = 0.0018, FDR_epi6 = 0.0108`; `AA vs C_PB` `adj = -0.8527, p = 0.0261`; `STAT1==0` `-1.1878, p = 0.0029, FDR_epi6 = 0.0173`) and `Delta_polarity` was negative (`-1.7486` / `-1.2869`), while `IL15RA` vs `STAT1` correlation was weak/non-significant (`r = 0.236, p = 0.209` in `GSE316832`; `r = 0.527, p = 0.117` in `GSE212447`).
  - Model 1B Mast-Cell Criterion: **`MISSING`** in `GSE316832` (`0` gated mast cells; `8` `TPSAB1+` cells across `51,930` QC cells) and **`0/3`** (`IL10` `-0.4642, p = 0.7337`, `0.58%` vs `0.95%`; `TGFB1` `+0.3811, p = 0.4075`; `TNFSF4` `+0.5618, p = 0.3910`) significant in `GSE212447` (despite non-diluted `Mast/NonImmune` `p = 0.8441`).
  - **Hard Lock Enforcement:** Because `VALIDITY GATE = FAIL` (and both `pass_cutoff` and `fail_cutoff` explicitly require `Validity Gate = PASS`), neither `PASS` nor `FAIL` may be awarded.

#### 2. Official Test #1 Verdict
`INVALID / QC FAILED`

#### 3. Epistemic Status Update
- **Evidence State Label:** `Analysed (Multi-Cohort / Cross-Modal Triangulated — Inconclusive / Validity Gate & Specificity Failed)`
- **What Test #1 Proved:**
  1. `GSE316832` (`30` samples, `51,930` QC cells) is heavily keratinocyte-enriched (`55.49%` `KRT5+`, `61.22%` `KRT14+`) with severe immune/mast depletion (`2.75%` `PTPRC+`, **`0`** gated `Mast_Cells`), making it structurally unable to test the mast-cell `IL10`/`TGFB1` branch of Repaired Model 1B.
  2. Broad marker gating (`KRT5+/KRT14+` & `SOX9+/KRT15+/CD200+/KRT35+`) pools abundant upper-ORS/epidermal keratinocytes with scarce lower-bulb hair-matrix cells (`KRT35` `4.7% -> 0.08%`), diluting canonical AA `STAT1`/`HLA-A` positive controls below `p < 0.05` across both `GSE316832` and small-sample `GSE212447` (`n = 4 vs 6`).
  3. Standard 3' 10x scRNA-seq severely under-captures low-abundance Model 1B transcripts (`RAET1L` `0.29–0.65%` cells, `ULBP3` `0–0.65%`, `VTCN1` `0.39%` in `GSE212447` AA, `IL10` `0.58–0.95%` in `GSE212447` mast cells).
  4. Auxiliary Model 3 closure confirmed: `ATF4`, `SLC7A11`, `NUPR1`, `DDIT3`, and `HSPA5` showed zero `FDR < 0.05` upregulation in `NL` or `LS`/`AA` `HF_Epi_Core`, sealing Model 3's permanent closure.
- **What Test #1 Did NOT Prove:** It did **not** falsify `Repaired Model 1B` inside intact microdissected human anagen hair bulbs or perifollicular connective-tissue-sheath mast cells, nor did it refute `Model 2 Null`.

#### 4. Optional Exploratory Note (`EXCLUDED FROM VERDICT`)
*EXCLUDED FROM VERDICT:* `VTCN1` showed opposite signs across `GSE316832` `NL/HC` (`+1.2045, p = 0.0109`) vs. paired `LS - NL` (`-1.7366, p = 0.0589`) and `GSE212447` `AA/HC` (`-1.0140, p = 0.0018`, `AA vs C_PB` `-0.8527, p = 0.0261`, `STAT1==0` `-1.1878, p = 0.0029`), while `KRT35` dropped sharply (`-3.12` / `-3.30`) — suggesting bulb-matrix architectural loss and stage-dependent epidermal vs. follicular `VTCN1` dynamics that bulk dissociated `KRT5+` pseudobulk cannot resolve.

---

### Step 23: Fallback-Dataset, Unpaired-GEO2R Stop Rule & Next Move

- **Fallback-Dataset & Unpaired-GEO2R Stop Rule Compliance:** Per Engine 4 rules, we do **NOT** loop into additional unpaired bulk GEO2R cohorts (`GSE148346`, `GSE80688`, `GSE111061`, `GSE68801`, `GSE45512` already closed in Round 1) or unsuitable/confounded public scRNA-seq/spatial exports (`GSE227632` missing `VTCN1`/`RAET1L`/`TPSAB1` & spot coordinates; `GSE233906` CTRL/AA swap; `GSE277469` PBMCs; `E-MTAB-13350` bulk HFs). Both `GSE316832` (for perifollicular mast-cell / unsegmented bulb matrix profiling) and `GSE212447` (`n = 4 AA` pseudobulk underpowering) are logged as structurally closed for in-silico Tier 1 gating.
- **Round 2 of 2 MAX Hard Stop & Absence-of-Evidence Park Rule:**
  - Because `INVALID / QC FAILED` is **NOT** evidence against the hypothesis, and Round 2 is the strict **2-round maximum** (never emit Round 3), the final ruling is **`Park`** (`NOT FALSIFIED — Untested with Available Data`).
  - `Repaired Model 1B` is **NOT** added to `Refuted Dead Ends`. Instead, it is logged under `Parked Unmeasured White Space Leads` in [discovery_ledger.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/discovery_ledger.md) and documented in [parked_lead.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/parked_lead.md), routing directly to **Test #2** (spatial RNAscope / laser-capture microdissection of human anagen VI bulbs + primary human microdissected scalp & paired male beard HF organ culture under `baricitinib 100 nM` + `CD122` decoupling clamps).

---

### Grading Self-Audit Footer
- All reported numbers parsed directly from uploaded files/pasted outputs via script (zero invented values)? **Yes** (`artifacts/round_2/grade_test1.py` -> `artifacts/round_2/grade_test1_results.json`)
- Contrast sign / direction of effect verified explicitly before grading? **Yes** (verified via GSM `series_matrix.txt.gz` metadata and positive-control `CXCL9`/`KRT35`/`B2M` direction; zero sign flips)
- Locked Pass/Fail cutoffs and Negative-Control Calibration applied verbatim without moving goalposts or adding rescue genes? **Yes** (`VALIDITY GATE = FAIL` and `SPECIFICITY CALIBRATION = FAIL` enforced strictly -> `INVALID / QC FAILED`)
- Exploratory observations (if any) strictly quarantined outside the official verdict? **Yes** (Step 22.4 `EXCLUDED FROM VERDICT`)
- Any rule skipped or compressed? **None**
