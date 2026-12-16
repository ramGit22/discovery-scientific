# ARTIFACT 3: MUTATION BRIEF (ROUND 2 OF MAX 2)

- **Mutation Round Tracker:** `Round 2 of 2 MAX` (**Hard Stop Rule:** This is the final permitted round. Engine 3 Step 19 MUST force either `Advance` (for immediate single-cell/spatial Test #1 grading) or `Reject`; NEVER emit Round 3.)
- **Broad Topic:** Treatment of alopecia barbae & off-treatment hair-follicle relapse in human alopecia areata
- **Triggering Round 1 Outcome:** Engine 4 (`artifacts/round_1/artifact_4_grade.md`) graded Round 1's whole-scalp bulk transcriptomic Test #1 (`GSE148346`, `GSE80688`, `GSE111061`) as **`INVALID / QC FAILED`** (`VALIDITY GATE = FAIL` due to absent SALT responder/non-responder metadata in public GSM headers; `SPECIFICITY CALIBRATION = FAIL` with `0/6` `N=1,000` permutation tests reaching `p_perm < 0.05` [`p_perm = 0.175–0.907`], `0/18` Model 3 genes surviving `STAT1+CXCL9+KRT35` adjustment at `FDR < 0.05`, and housekeeping genes `RPL13A`/`PPIA`/`SDHA` showing `|r_partial|` up to `0.95` with `NUPR1`/`HSPA5` due to `<5%` hair-bulb/mast-cell RNA dilution and bulk tissue cellularity covariance).

---

## Narrowed Discovery Question for Round 2 (Strictly Mechanism-Neutral)

- **Selected Specific Discovery Question (Mechanism-Neutral):** *Why do human alopecia areata hair follicles—including both scalp follicles exhibiting ~80% post-baricitinib withdrawal relapse (`NCT03570749`, `PMC11325239`) and terminal beard follicles exhibiting divergent local treatment responses (`PMID 39878244`, `PMC12950359`)—fail to maintain durable off-treatment immune privilege once whole-skin bulk transcriptomic dilution (`<5%` hair-bulb and mast-cell RNA) is eliminated, and what cell-intrinsic molecular programs inside isolated human hair-follicle keratinocytes/matrix/ORS cells (`KRT5+/SOX9+/KRT35+`) and perifollicular mast cells (`TPSAB1+/CPA3+/KIT+`) or dermal stromal niches distinguish non-lesional and lesional AA follicles from healthy human follicles independently of `IFNG`/`STAT1` T-cell infiltration?*
- **Optional Initial Lead (Unverified — Do Not Anchor):** Round 1 Wildcard survived Engine 2 reality audit without `Hard Violations` as `Unmeasured White Space` (anagen-bulb ER-proteostasis/UPR overload $\Delta J_{\text{UPR}} > 0$ coupled to NKG2D-ligand display and perifollicular mast-cell `TGF-β1+/IL-10+ -> OX40L+` state collapse), alongside perifollicular `CD8+ TRM` (`IL7R`/`IL2RB`) and intrabulbar `IL-15/IL-15Rα` guardian circuits (`PMID 38581915`). Engine 1 Round 2 must remain strictly mechanism-neutral in `artifact_1.md` and evaluate competing cell-type-resolved explanations equally.
- **Priority Novelty Focus:** `Mechanistic / Conceptual` (strictly falsifiable at single-cell / cell-type-resolved resolution in Engine 3/4).
- **Retrospective Cutoff Date (T0):** `None`

---

## Refuted Dead-Ends & Closed Cohorts to Blacklist (Do Not Re-Propose)

All items below were formally falsified, pruned as `Hard Violations`, or closed under the Bulk Stop Rule in Round 1 (`artifacts/discovery_ledger.md`) and MUST NOT be re-proposed:
1. **Beard-specific systemic baricitinib resistance (`[S4]` proxy):** Overturned by `Trecarichi 2026` (`PMC12950359`: `9/10 [90%]` `beard-ClinRO` regrowth on oral baricitinib 4 mg monotherapy, including `2/10` scalp non-responders).
2. **`SRD5A2`-driven beard AA immune failure (`[S5]` over-extrapolation):** `SRD5A1 >> SRD5A2` in beard DPCs (`PMID 18258185`); `PMC3828374` pertains to AGA balding DPC senescence, not AA immune privilege collapse.
3. **Systemic or broad `MIF` (`FB3 MIF+`) therapeutic blockade:** `Hard Violation` — human `MIF` `rs755622` shows protective/null genetics (`PMID 31154458`, `PMID 22897480`) and epithelial follicular `MIF` directly protects human hair bulbs from `CD56+NKG2D+` NK killing (`PMID 18160967`).
4. **Naive systemic inhibition of `HSPA5` (`pLI=0.988`), `ERN1` (`pLI=1.000`), `CALR` (`pLI=0.998`), or `KIT` (`pLI=1.000`), direct small-molecule drugging of `NUPR1` (`0` Open Targets pocket/ligand flags), or passive topical `mM` `4-PBA`/`TUDCA`:** All fail `gnomAD v4` safety tolerance, structural tractability, or `2.5e5–5.7e5x` dermal potency barriers (`artifacts/round_1/biophysics_check.py`).
5. **Passive topical cream barrier claims or crowded microneedle/FCL-only novelty:** Passive creams (`NCT02553330`, `NCT03354637`, `PMC13708349`) fail by generic dermal washout (`L_eff ~ 0.03–0.28 mm << 3–5 mm`), while FCL + decorin (`PMC10338624`), grooved HA TA microneedles (`PMC10385874`), and baricitinib dissolving microneedles (`PMID 40484606`) are established prior art. Retracted `Wei et al. 2024` (`PMID 38634160`, retracted `PMC12540912`) is permanently barred.
6. **Whole-scalp unstratified bulk biopsy cohorts (`CLOSED`):** Do NOT propose `GSE148346`, `GSE80688`, `GSE111061`, `GSE68801`, or `GSE45512` for Round 2 Test #1—whole-skin bulk RNA suffers from `<5%` hair-bulb/mast-cell dilution, absent clinical SALT responder GSM metadata, and severe housekeeping partial-correlation confounding (`RPL13A`/`PPIA` `|r_partial|` up to `0.95`).

---

## Mandatory Progress Requirement & Strict Held-Out Validation Quarantine

1. **Mandatory Progress Requirement for Round 2 Engine 1 (`artifact_1.md`):**
   - Retrieve and analyze **`>= 2` NEW primary cell-type-resolved, single-cell, spatial, or human hair-follicle-compartment studies** NOT used in Round 1's `[S1]`–`[S8]` (e.g., human AA single-cell / scATAC / spatial studies, human hair-follicle keratinocyte ER stress / autophagy / melanosome-stress / NKG2D-ligand biology, human perifollicular mast-cell or dermal-sheath/DP single-cell immune-privilege studies, or human hair-follicle organ-culture perturbation studies) into `data/papers/` alongside fresh cross-database cell-type-level metrics (`HPA` single-cell skin/keratinocyte/mast-cell nTPM, `Open Targets`, `Reactome`/`QuickGO`/`STRING`).
2. **CRITICAL HELD-OUT VALIDATION QUARANTINE (ZERO DATA LEAKAGE):**
   - **Engine 1 (`researcher-a`) MUST NOT download, open, inspect expression values from, or analyze `GSE316832` (March 2026 human AA scalp 10x scRNA-seq: `11 Healthy Control`, `7 Non-Lesional AA`, `12 Lesional AA`) or `GSE227632` (human AA spatial transcriptomics) in `artifact_1.md`, `artifact_2a.md`, or `artifact_2b.md`!**
   - Keep `GSE316832` (and `GSE227632` / `GSE212447` raw single-cell matrices) strictly **UNTOUCHED by Engine 1** so Engine 3 (`researcher-c`) and Engine 4 (`researcher-d`) can pre-register and grade a 100% independent, zero-leakage cell-type-resolved Test #1A + Test #1B (donor-level pseudobulk and single-cell `STAT1/IFNG`-adjusted testing inside pure `KRT5+/SOX9+` HF keratinocytes, matrix/ORS cells, `TPSAB1+/CPA3+` mast cells, and `CD8A+` T cells with matched-background permutation controls).

---

## Surviving Unmeasured White Space to Investigate in Round 2

1. **Cell-Type-Resolved Non-Lesional (`NL`) vs. Healthy Control (`HC`) Pre-Attack State:** Inside isolated human hair-follicle keratinocytes/matrix/ORS cells (eliminating the `>95%` dermal/epidermal bulk dilution that blinded Round 1), do ER-proteostasis/UPR, melanosomal-folding, oxidative/ISR, or mitochondrial-stress pathways activate in **non-lesional AA follicles (`NL vs HC`)** or `STAT1`-low follicular epithelial cells *upstream* of `IFNG` attack, or are they strictly downstream `IFNG` bystanders (`Model 2 Null`)?
2. **Mast-Cell State Conversion vs. scRNA-seq Capture Dropout:** Reconciling `[S7]` (`PMC13237675`) scRNA-seq mast-cell depletion with `[C-Mast-Bertolini]` (`PMC4022513`, `PMID 32682334`) histological increase in degranulated `OX40L+`/`tryptase+` mast cells interacting with `CD8+` T cells—specifically identifying the intercellular epithelial-to-mast-cell relay (`CALR`, `ULBP3`, `RAET1L`, `MICA`, `KITLG`/`SCF`, `TSLP`, `IL33`, `HMGB1`, or neurogenic/neuropeptide signals).
3. **Compartmentalized Protective vs. Pathogenic Cytokine & Stromal Circuits:** Explaining how intrabulbar `IL-15/IL-15Rα` immune-privilege maintenance (`PMID 38581915`), perifollicular `CD8+ TRM` (`IL7R`/`IL2RB`/`ITGAE`), and bulb-caliber geometric scaling ($d^2/d^1 = 1.5\text{--}2.5\times$ in terminal beard vs. scalp bulbs) interact at single-cell resolution without relying on pruned `MIF` blockade.

---

## Verified Core Citations Carrying Forward (Round 1 Turn 1 Audit `Verified Match` Only)

- `[R1-S1]` Karat et al. (2025) `PMID 39878244` (abstract verified: calcipotriol + IL TAC scalp `p=0.018` vs. beard `p=0.527`; full text paywalled, barred for unretrieved subgroup details).
- `[R1-S3]` King et al. (2024) `PMC11325239` / `NCT03570749` (full text verified: BRAVE-AA1 baricitinib withdrawal `0%` wk 4, `10%–11%` wk 8, `80%` loss by wk 152 vs `7%` continued).
- `[R1-S6]` Suzuki et al. (2024) `PMID 38581915` (abstract verified: intrabulbar `IL-15/IL-15Rα/γ` downregulated in AA; `rhIL-15` suppresses `MICA`, increases `α-MSH`, protects `iNKT10` via `IL-15Rα`; full text paywalled).
- `[R1-S7]` Lan, Li & Xiao (2026) `PMC13237675` (*Frontiers in Medicine* peer-reviewed full text verified: `76,727` scalp AA scRNA-seq cells across `GSE212450`/`GSE233906`, `HF`-cluster GO protein-folding/UPR suppression + epithelial `NUPR1` elevation + scRNA-seq mast-cell shift).
- `[R1-C1]` Trecarichi et al. (2026) `PMC12950359` (full text verified: `9/10 [90%]` AAU beard ClinRO regrowth on oral baricitinib 4 mg, including `2/10` scalp non-responders).
- `[R1-C-Mast]` Bertolini et al. (2014 `PMC4022513` full text verified; 2020 `PMID 32682334` abstract verified: perifollicular mast cells switch from `TGF-β1+/IL-10+` to degranulated `tryptase+/OX40L+/MHC-I+` interacting with `CD8+` T cells).
- `[R1-C4]` Rajabi et al. (2019 `PMID 31154458`), Redler et al. (2012 `PMID 22897480`), Ito et al. (2008 `PMID 18160967`), Takei et al. (2026 `PMC13194355`): epithelial `MIF` protects HF from NK attack; broad `MIF` blockade contraindicated.
- `[R1-P1/P2/P3]` Meguid et al. (2023 `PMC10338624` FCL decorin), Yim et al. (2023 `PMC10385874` grooved TA microneedles), Jeong et al. (2025 `PMID 40484606` abstract verified: baricitinib S-MAP `82%` vs `31%`).
- `[R1-CrossModal]` Verified `tmp_c2/` logs: `Open Targets` `MONDO_0005340` (`DNAJB6 0.4709`, `RAET1L 0.4665`, `ULBP3 0.0437`), `UniProt` stage I–IV melanosome + ER localization of `HSPA5` (`P11021`), `PDIA3` (`P30101`), `HSP90B1` (`P14625`), and `gnomAD v4` constraints (`HSPA5 pLI=0.988`, `ERN1 pLI=1.000`, `CALR pLI=0.998`, `KIT pLI=1.000`, `NUPR1 pLI=0.00073`).
