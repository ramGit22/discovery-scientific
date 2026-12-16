# ENGINE 3 VALIDATION — PART 2 (SCORECARD, RULING & HANDOFF)

**Round:** 1  
**Evaluation Date:** 2026-12-14  
**Inputs Audited:** [artifact_1.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/artifact_1.md), [critique_part1.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/critique_part1.md), [critique_part2.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/critique_part2.md), [audit_turn1.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/audit_turn1.md), [validation_part1.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/validation_part1.md), [biophysics_check.py](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/biophysics_check.py), and Turn 2A database logs (`tmp_c2/`).  
**Turn 1 Audit Compliance:** All Turn 1 `UNVERIFIED` IDs (`[S1-FullText]`, `[S6-FullText]`, `[C1-Moussa]`, `[C3-LeDuff]`, `[P3-FullText]`, `[P4]`, `[P5]`) and retracted `PMID 38634160` (`PMC12540912`) remain barred/excluded from primary support.

---

### Step 18: Anchored Multi-Dimensional Candidate Evaluation (Two-Block 0–3 Scorecard)

Each surviving hypothesis from Engine 2 Step 14 and Turn 1 Audit—**Model 3 (Mandatory Wildcard Seat, Repaired: Epithelial ER-Proteostasis/UPR Overload & Mast-Cell State-Collapse Switch)** and **Model 1 (Repaired Secondary Benchmarker: Physical Follicular-Bypass Delivery + Non-`MIF` Stromal `DCN` & Local `CD8+ TRM` Niche)**—is scored independently on an integer `0` to `3` scale across nine orthogonal dimensions grouped strictly into **Block A (Epistemic Maturity Profile)** and **Block B (Discovery Upside Profile)**. Block A and Block B are never summed, averaged, or collapsed.

**Strict Anti-Drift Anchors Applied:**
- **Dimension 1 (`Evidence Quality`):** Hard-capped at `1` if no full text was `Retrieved` directly testing the core target-context claim (`Model 3`: `0` prior AA UPR studies retrieved; `[S7]` `PMC13237675` and `[C-Mast-Bertolini]` `PMC4022513` provide only indirect observational/histological anchors in scalp AA without beard AA data -> **hard-capped at `1`**). `Model 1` scores `2` based on retrieved peer-reviewed full texts for FCL/microneedle physical delivery and JAKi withdrawal relapse (`PMC11086937`, `[P1]` `PMC10338624`, `[P2]` `PMC10385874`, `[S3]` `PMC11325239`, `[C1]` `PMC12950359`), capped below `3` due to paywalled `[S1-FullText]`/`[P3-FullText]`/`[S6-FullText]` and zero direct human beard `C_bulb` PK measurements.
- **Dimension 5 (`Formal Causal Support`):** `Model 3` scores `0` (zero directional UPR or mast-cell causal perturbations yet executed in AA); `Model 1` scores `2` (direct physical bypass rescue in 1 human RCT `PMC11086937` + 1 murine baricitinib S-MAP study `[P3]`, while `TRM`-depletion efficacy in AA remains clinically unverified `[C3]`).

| Block & Dimension (0–3 Scale) | Model 3 (Wildcard Seat, Repaired — Primary Discovery Candidate: Epithelial ER-UPR Overload & Mast-Cell Switch) | Model 1 (Repaired Secondary Benchmarker: Physical Follicular-Bypass Delivery + `TRM`/`DCN` Niche) | Anchoring Justification & Turn 1 Verified Evidence Basis |
| :--- | :---: | :---: | :--- |
| **Block A — Epistemic Maturity Profile** | | | *Measures current empirical/translational readiness* |
| `1. Evidence Quality` | **`1`** | **`2`** | **Model 3** hard-capped at `1` (`0` retrieved full-text studies test the core UPR->mast AA/beard driver; supported indirectly by retrieved `[S7]` `PMC13237675` `HF` folding loss & `NUPR1`, `[C-Mast-Bertolini]` `PMC4022513`, and `tmp_c2/` `Open Targets`/`UniProt` records). **Model 1** has retrieved FCL/MN RCT/preclinical full texts (`PMC11086937`, `[P1]`, `[P2]`, `[S3]`), limited by paywalled `[S1-FullText]`/`[P3-FullText]`/`[S6-FullText]`. |
| `2. Reproducibility` | **`1`** | **`2`** | **Model 3:** `[S7]` integrates 2 small scalp scRNA-seq datasets (`N=15`) and shows an unresolved mast-cell direction conflict vs. `[C-Mast-Bertolini]` (`PMC4022513`); longitudinal bulk replication (`GSE148346`/`GSE80688`/`GSE111061`) is untested prior to Test #1. **Model 1:** FCL/MN rescue and `4–8.5 wk` post-JAKi relapse replicate across `[S3]`, `PMC5033755`, `PMC11086937`, `[P1]`–`[P3]`, though `[C3-Relapse-Synthesis]` warns `TRM–IL-15` relapse remains a hypothesis. |
| `5. Formal Causal Support` | **`0`** | **`2`** | **Model 3:** Pure observational/mechanistic white-space synthesis; zero `do(UPR)` or `do(mast-cell)` causal AA perturbations exist (`0` per strict anchor). **Model 1:** Direct physical delivery perturbation demonstrated in `PMC11086937` and `[P3]`, but `TRM` depletion lacks posted clinical trial proof (`NCT06018428`/`NCT05589610`, `[C3]`). |
| `8. Safety & Selectivity Margins` | **`1`** | **`2`** | **Model 3:** Systemic `HSPA5` (`pLI=0.988`), `ERN1` (`pLI=1.000`), `CALR` (`pLI=0.998`), and `KIT` (`pLI=1.000`) inhibition fail `gnomAD v4` LoF tolerance; `NUPR1` is SM-undruggable (`0` OT flags); passive `4-PBA`/`TUDCA` face `2.5e5–5.7e5x` potency gaps (`biophysics_check.py`). Viable margins require localized anagen `C_fold` support or `OX40L`/mast-cell stabilization. **Model 1:** Physical bypass avoids systemic JAKi `[C5-FDA]` boxed warnings and `30%` IL TAC atrophy (`PMC11086937`), though FCL induced `26.6%` hyperpigmentation (`PMC11086937`), calcipotriol irritates facial skin (`[C2]`), and `MIF` blockade was pruned (`[C4]`). |
| **Block B — Discovery Upside Profile** | | | *Measures novelty, explanatory leverage & testability* |
| `3. Novelty Profile` | **`3`** | **`1`** | **Model 3:** High conceptual/mechanistic novelty (`0` PubMed hits for `UPR`/`ER stress`/`NUPR1` in AA; integrates `UniProt` stage I–IV melanosome `HSPA5`/`PDIA3`/`HSP90B1` co-localization + $d^2/d^1$ bulb-caliber load scaling + mast-cell `OX40L` switch). **Model 1:** Heavily crowded by `[P1]` (`PMC10338624` FCL+decorin), `[P2]` (`PMC10385874` TA microneedles), `[P3]` (`PMID 40484606` baricitinib S-MAP), `IL-15`/`IL-7R` trials (`[C3]`), and `[C1]` refuting `[S4]` beard resistance. |
| `4. Explanatory & Discriminating Power` | **`2`** | **`2`** | **Model 3:** Accounts for `[S7]` `HF` folding loss + `NUPR1` + `Mast` shift, `[C-Mast-Bertolini]` mast activation, `[S3]`/`PMC5033755` `4–8.5 wk` anagen relapse lag, and `Open Targets` `DNAJB6`/`RAET1L`/`ULBP3` GWAS context; intercellular relay and beard specificity remain untested. **Model 1:** Explains `[S2]`/`[C5-NCT03354637]`/`[C2]` passive topical futility and `[S3]` relapse via `TRM` niche, but cannot explain `[C1]`'s `2/10` AAU beard regrowth in scalp non-responders or `[S7]`/`[S6]` epithelial signals. |
| `6. Feasibility of Falsification` | **`3`** | **`2`** | **Model 3:** Cleanly and rapidly falsifiable at `$0` in `1–2 hr` via Code-First `STAT1/CXCL9/KRT35`-adjusted decoupling in `GSE148346` (`Test #1A`) + `GSE80688`/`GSE111061` (`Test #1B`) with dual negative-control/permutation calibration, followed by human HF organ culture (`Test #2`). **Model 1:** Secondary `IL7R`/`IL2RB`/`ITGAE`/`DCN` persistence is co-testable in Test #1A/#1B, while direct human beard vs. scalp `C_bulb` LC-MS/MS requires prospective tissue. |
| `7. Biophysical & Translational Viability` | **`2`** | **`2`** | **Model 3:** Bulb-caliber Load/Supply scaling (`1.5x–2.5x`, `biophysics_check.py`) is physically coherent and `OX40L`/mast stabilization or anagen-localized chaperone rescue bypasses systemic toxicity and passive `mM` `4-PBA`/`TUDCA` barriers, though potent anagen-selective folding enhancers require engineering. **Model 1:** `L_eff ~ 0.03–0.28 mm << 3–5 mm` bulb depth and microneedle/FCL bypass are biophysically and clinically validated (`PMC11086937`, `[P2]`, `[P3]`). |
| `9. Expected Information Gain (EIG)` | **`3`** | **`1`** | **Model 3:** Highest EIG across the entire discovery space—Test #1A/#1B sharply separates `IFNG`-independent proteostatic/mast-cell fuse (`Model 3`) from `IFNG`/`KRT35` bystander (`Model 2 Null`) and `TRM`-only (`Model 1`) in untapped placebo-controlled RCT & RNA-seq human cohorts. **Model 1:** Re-testing `TRM`/`DCN` alone confirms mostly established `IL-7R`/`IL-15` relapse hypotheses (`[C3]`) and `FCL` decorin restoration (`[P1]`). |

**Scorecard Decision Rule Application:** Under the explicit Two-Block rule, **Model 3 Wildcard** exhibits **Low Epistemic Maturity in Block A (`1, 1, 0, 1`) paired with High Discovery Upside in Block B (`3, 2, 3, 2, 3`)**, zero surviving `Hard Violations`, full Turn 1 survival, and a `$0` pre-registered Test #1A/#1B discriminator—making it a **Priority for Rapid Falsification (`ADVANCE`)**. **Model 1 Repaired** (`Block A: 2, 2, 2, 2` | `Block B: 1, 2, 2, 2, 1`) is retained solely as a **secondary benchmarker panel** inside the same pre-registered lockfile.

---

### Step 19: Final Rulings

1. **Publication-Readiness Status:** `Further verification required`  
   *(Core Model 3 mechanism has `0` formal causal support and requires Code-First falsification in Test #1A/#1B followed by human HF organ culture Test #2 before any manuscript-grade mechanistic claim.)*
2. **Final Scientific Decision:** `Advance`  
   - **Decisive Reason:** Model 3 Wildcard cleanly satisfies the Low-Maturity / High-Upside `ADVANCE` rule (`0` prior AA UPR publications, zero surviving `Hard Violations` after Step 13.5 separation from naive systemic `HSPA5`/`NUPR1`/`4-PBA` drugging, coherent $d^2/d^1$ bulb-caliber scaling, and `UniProt` melanosome-ER chaperone localization) and can be immediately falsified or supported at zero marginal wet-lab cost in untouched human longitudinal AA cohorts (`GSE148346`, `GSE80688`, `GSE111061`).
   - **Exact Result Required to Change Decision:** If Test #1A (`GSE148346`) and Test #1B (`GSE80688` + `GSE111061`) yield `FAIL` (`< 2` Model 3 genes surviving `STAT1+CXCL9+KRT35` adjustment at `FDR < 0.05` or failing `p_perm < 0.05` specificity calibration), Model 3 is immediately rejected in Engine 4 (pivoting strictly to `Model 1` `TRM` persistence if `IL7R`/`IL2RB`/`ITGAE` passes, or closing under `Model 2 Null`). If Test #1A/`#1B` yields `BORDERLINE / INCONCLUSIVE` due to bulk cellularity mixing, the ruling shifts to `Revise` (Round 2 `artifact_3_mutation.md`) targeting single-cell `GSE316832` keratinocyte/mast-cell pseudobulk resolution.

---

# ADVANCE EXECUTION BRIEF

**Round:** 1  
**Date:** 2026-12-14  
**Handoff Target:** Engine 4 (`researcher-d`) Pre-Registered Test #1A/#1B Grading -> Tier 2 Human HF Organ Culture (`Test #2`)  
**Machine-Enforced Lockfile:** [test1_protocol.lock.json](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_1/test1_protocol.lock.json)

### 1. Surviving Hypothesis & Epistemic Calibration Label

- **Primary Advancing Discovery Candidate (`Model 3 Wildcard — Repaired`):** **Epithelial ER-Proteostasis/UPR Overload ($\Delta J_{\text{UPR}} = J_{\text{UPR}} - C_{\text{fold}} > 0$) & Non-Autonomous Mast-Cell State-Collapse Switch.** High constitutive secretory, keratinizing, and melanosomal protein-folding demand in active anagen hair bulbs (where `HSPA5`, `PDIA3`, and `HSP90B1` physically reside in both ER lumen and stage I–IV melanosomes per `UniProt` `PubMed:12643545`, scaling geometrically as $d^2/d^1 = 1.5\text{--}2.5\times$) outstrips epithelial chaperone reserve (`C_fold`), creating **`IFNG`-independent proteostatic imbalance** (`NUPR1`/`DDIT3`/`ATF4` vs. chaperone reserve) coupled non-autonomously to NKG2D-ligand (`ULBP3`/`MICA`/`RAET1L`) induction and perifollicular mast-cell state collapse (`TGF-β1+/IL-10+` resting phenotype $\to$ degranulated `OX40L+`/`TNFSF4+`, reconciling `[S7]` and `[C-Mast-Bertolini]`) that re-ignites post-JAKi withdrawal relapse (`4–8.5 weeks`, `[S3]`, `PMC5033755`).
  - **Epistemic Calibration Label:** `Quarantined Divergent Concept` (grounded by `Observational / Correlational Support` in `[S7]`/`[C-Mast-Bertolini]` and `Portal/Data Inference from Retrieved Records` in `tmp_c2/`).
- **Retained Secondary Benchmarker (`Model 1 — Repaired`):** **Physical Follicular-Bypass Delivery + Non-`MIF` Stromal `DCN` & Local `CD8+ TRM` (`IL7R`, `IL2RB`, `IL15`, `ITGAE`, `CD69`) Niche.**
  - **Epistemic Calibration Label:** `Mechanistically Plausible Untested Hypothesis` (`Directly Demonstrated Causal Relationship` for physical bypass delivery in `PMC11086937`, `[P1]`–`[P3]`).

### 2. Scope Shift / Reframing Audit

Between Prompt 0 (`target_problem.md`) and Engine 3 (`validation_part1.md` / `validation_part2.md`), five initial premises were pruned or restricted and the discovery scope was explicitly reframed:
1. **Pruned Beard Baricitinib-Resistance Premise (`[S4]`):** Overturned (`Hard Violation`) by `[C1]` (`Trecarichi 2026`, `PMC12950359`: `90%` [`9/10`] `beard-ClinRO` response on baricitinib 4 mg monotherapy, including `2/10` scalp non-responders); `[S4]` lacked baseline beard scoring (`[S-Step3-STA2R]`) and measured scalp `SALT<=20`.
2. **Pruned `SRD5A2`-Driven Beard AA Attribution (`[S5]`):** Restricted (`[C5-Liu]`, `[S5-Frontal-p16]`) to AGA dermal-papilla senescence (`SRD5A1 >> SRD5A2` in beard DPCs; wild-type frontal DPC `p16INK4a` non-significant without AR overexpression).
3. **Pruned `MIF+ FB3 -> CD74+ DC3` Therapeutic Blockade (`[S7]`):** Overturned (`Hard Violation`) by `[C4]` (`PMID 31154458`, `22897480`, `18160967`, `PMC13194355`), showing protective/null `MIF` human genetics and epithelial HF `MIF` protection against `CD56+NKG2D+` NK killing.
4. **Pruned Systemic `HSPA5`/`ERN1` Inhibition, Direct `NUPR1` SM Drugging & Passive `mM` `4-PBA`/`TUDCA`:** Overturned (`Hard Violation`) by `gnomAD v4` LoF intolerance (`pLI 0.988–1.000`), `0` Open Targets `NUPR1` SM/AB flags, and `biophysics_check.py` `2.5e5–5.7e5x` potency gaps.
5. **Reframed Target Scope:** Shifted cleanly from unsubstantiated beard-specific baricitinib resistance or `MIF` inhibition toward the **shared anagen-bulb proteostatic overload (`ΔJ_UPR > 0`) & mast-cell state-collapse (`OX40L+`) relapse-fuse mechanism (`Model 3 Wildcard`)**, which scales with terminal bulb caliber ($d^2/d^1 = 1.5\text{--}2.5\times$) and is tested first in longitudinal human scalp JAKi cohorts (`GSE148346`, `GSE80688`, `GSE111061`) given the verified absence of public beard AA transcriptomics (`artifact_1.md`).

### 3. Winning Orthogonal Sieve (Test #1A + Test #1B)

- **Test #1A (`GSE148346`, `GPL570`, `N = 129` / `46` patients — Never Used by Engine 1):** `https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE148346` (`GSE148346_series_matrix.txt.gz` + `GPL570.annot.gz`). Randomized double-blind placebo-controlled trial (`PF-06651600` ritlecitinib, `PF-06700841` brepocitinib, `Placebo`): `15` paired `NL_W0` vs `LS_W0` + `32` paired `LS_W0 -> LS_W24` (`25` active JAKi, `7` Placebo). *Stratification Rule:* Group `NL_W0` strictly by `tissue disease state == "NL"`, never by dummy `treatment: Placebo`.
- **Test #1B (`GSE80688` + `GSE111061` + Cross-Modal Anchor — Never Used by Engine 1):**
  - `GSE80688` (`https://ftp.ncbi.nlm.nih.gov/geo/series/GSE80nnn/GSE80688/suppl/GSE80688_normalized_counts.txt.gz`, `GPL11154` RNA-seq, `N = 56`, `28` paired `pre{1..28}` vs `post{1..28}` wk-8 tofacitinib).
  - `GSE111061` (`https://ftp.ncbi.nlm.nih.gov/geo/series/GSE111nnn/GSE111061/suppl/GSE111061_Tofa_RNA_seq_processed.txt.gz`, `GPL16791` RNA-seq FPKM, `N = 18`, `6` paired `T0` vs `T24/T36` + `6` Healthy Scalp Controls).
  - Cross-Modal Anchor: `Open Targets` `MONDO_0005340` (`DNAJB6 0.4709`, `RAET1L 0.4665`, `ULBP3 0.0437`) & `UniProt`/`HPA` melanosome-ER protein localization (`HSPA5`, `PDIA3`, `HSP90B1`).
- **Locked Biological IDs & Contrasts (Synchronized with `test1_protocol.lock.json`):**
  - `Model 3 Primary Target Panel (locked_panels.model_1)`: `HSPA5` (`ENSG00000044574`, `P11021`), `HSP90B1` (`ENSG00000166598`, `P14625`), `PDIA3` (`ENSG00000167004`, `P30101`), `CALR` (`ENSG00000179218`, `P27797`), `XBP1` (`ENSG00000100219`, `P17861`), `ERN1` (`ENSG00000178607`, `O75460`), `DNAJB6` (`ENSG00000105993`, `O75190`), `NUPR1` (`ENSG00000176046`, `O60356`), `DDIT3` (`ENSG00000175197`, `P35638`), `ATF4` (`ENSG00000128272`, `P18848`), `ULBP3` (`ENSG00000131019`, `Q9BZM4`), `MICA` (`ENSG00000204520`, `Q29983`), `RAET1L` (`ENSG00000155918`, `Q5VY80`, Test #1B RNA-seq only), `TPSAB1` (`ENSG00000172236`, `Q15661`), `TPSB2` (`ENSG00000197253`, `P20231`), `CPA3` (`ENSG00000163751`, `P15088`), `KIT` (`ENSG00000157404`, `P10721`), `TNFSF4` (`ENSG00000117586`, `P23510`).
  - `Model 2 Null / Validity Gate & Covariates (locked_panels.model_2_null)`: `CXCL9` (`ENSG00000138755`, `Q07325`), `STAT1` (`ENSG00000115415`, `P42224`), `CXCL10` (`ENSG00000169245`, `P02778`), `IFNG` (`ENSG00000111537`, `P01579`), `CD8A` (`ENSG00000153563`, `P01732`), `GZMB` (`ENSG00000100453`, `P10144`), `KRT35` (`ENSG00000197079`, `Q92764`), `KRT32` (`ENSG00000108759`, `Q14532`), `KRT85` (`ENSG00000135443`, `P78386`).
  - `Model 1 Secondary Benchmarker (locked_panels.model_3_covariates)`: `IL7R` (`ENSG00000168685`, `P16871`), `IL2RB` (`ENSG00000100385`, `P14784`), `IL15` (`ENSG00000164136`, `P40933`), `ITGAE` (`ENSG00000083457`, `P38570`), `CD69` (`ENSG00000110848`, `Q07108`), `DCN` (`ENSG00000011465`, `P07585`).
  - `Negative-Control Null Panel`: `TBP` (`ENSG00000112592`, `P20226`), `HPRT1` (`ENSG00000165704`, `P00492`), `SDHA` (`ENSG00000073578`, `P31040`), `PPIA` (`ENSG00000196262`, `P62937`), `RPL13A` (`ENSG00000142541`, `P40429`) + `N = 1,000` expression-decile-matched background permutation.
- **Validity Gate, Specificity Calibration & Locked Cutoffs:**
  - *Validity Gate:* `GSE148346` active JAKi (`LS_W24/LS_W0`, `n=25`) MUST show `CXCL9` `paired mean log2FC < -1.0` (`FDR < 0.05`) AND `KRT35` `> +0.5` (`FDR < 0.05`) while `Placebo` (`n=7`) shows `CXCL9` `FDR >= 0.05`; `GSE80688` (`n=28`) and `GSE111061` (`n=6`) MUST show `CXCL9` `paired mean log2FC < -0.5` (`p < 0.05`).
  - *Specificity Calibration:* Null panel `median |residual log2FC| < 0.25` (<=1 gene `|log2FC| >= 0.5, FDR < 0.05`; median `|r_partial| < 0.25`) AND Model 3 panel ranks top 5% (`p_perm < 0.05`) vs 1,000 expression-matched random gene sets.
  - *Pass Cutoff:* Both Validity Gate and Dual Specificity Calibration pass, AND in `GSE148346` plus `>=1` Test #1B cohort (`GSE80688`/`GSE111061`), `>=3` Model 3 genes spanning `>=2` sub-axes show `STAT1/CXCL9/KRT35`-adjusted `FDR < 0.05` (`|residual log2FC| >= 0.35` or `|r_partial| >= 0.40`) with `p_perm < 0.05`.
  - *Fail Cutoff:* Validity Gate passes, but Specificity Calibration fails OR `<2` Model 3 genes survive `STAT1+CXCL9+KRT35` adjustment across Test #1A/#1B.

### 4. Decisive Wet-Lab Falsification Assay (`Test #2` -> `Test #3`)

Paired microdissected human scalp & male beard anagen HF organ culture (`n >= 6` donors; avoiding unscaled mouse pelage missing `MICA`) co-cultured with autologous dermal mast cells + `CD8+` T cells under `100 nM baricitinib` (`p-STAT1` clamp) plus Node-Decoupling arms (mast-cell-depleted vs intact; anti-`OX40L`/mast stabilizer vs `XBP1s`/anagen proteostasis rescue), measuring `ULBP3`/`MICA` and `OX40L+/TGF-β1+` mast-cell degranulation (`24–72 h`) and `>=8–12 wk` post-JAKi washout durability (`Test #3`).

### 5. Block A vs. Block B Scores & Audited Key References

- **Model 3 (Advancing Primary Discovery Candidate):** Block A (`1, 1, 0, 1`) | Block B (`3, 2, 3, 2, 3`).
- **Model 1 (Secondary Benchmarker):** Block A (`2, 2, 2, 2`) | Block B (`1, 2, 2, 2, 1`).
- **Verified Turn 1 URLs:** `[S3]` https://pmc.ncbi.nlm.nih.gov/articles/PMC11325239/ | `[S7]` https://pmc.ncbi.nlm.nih.gov/articles/PMC13237675/ | `[C-Mast-Bertolini]` https://pmc.ncbi.nlm.nih.gov/articles/PMC4022513/ | `[C1]` https://pmc.ncbi.nlm.nih.gov/articles/PMC12950359/ | `[C2]` https://pmc.ncbi.nlm.nih.gov/articles/PMC13708349/ | `[C4]` https://pubmed.ncbi.nlm.nih.gov/31154458/ | `[P1]` https://pmc.ncbi.nlm.nih.gov/articles/PMC10338624/ | `[P2]` https://pmc.ncbi.nlm.nih.gov/articles/PMC10385874/ | `[P3]` https://pubmed.ncbi.nlm.nih.gov/40484606/ | `PMC5033755` `https://insight.jci.org/articles/view/89776` | `PMID 34863853` `https://pubmed.ncbi.nlm.nih.gov/34863853/` | `PMID 29452121` `https://pubmed.ncbi.nlm.nih.gov/29452121/`.

---

### Turn 2B Self-Audit Footer
- Block A and Block B kept separate (not averaged or summed)? `Yes`
- Dimension 1 hard-capped at 1 if no full text was retrieved for the core target-context claim? `Yes`
- Scope Shift / Reframing Audit included in Final Handoff Section? `Yes`
- Matching Final Handoff Section (and `test1_protocol.lock.json` if ADVANCE) included cleanly? `Yes`
- Any rule skipped or compressed? `None`
