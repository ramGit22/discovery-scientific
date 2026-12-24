# ENGINE 3 VALIDATION — PART 2 (SCORECARD, RULING & HANDOFF)

- **Study:** `psoriasis_relapse`
- **Round:** `Round 2 of 2 MAX` (Engine 3 Turn 2B — Anchored Two-Block Scorecard, Separate Step 19 Rulings & Matching Final Handoff)
- **Date:** `2026-12-23`
- **Retrospective Cutoff Date (`T0`):** `None`
- **Turn 1 Audit Hygiene:** Zero Turn 1 `UNVERIFIED` citations (`[S7]`, `[C4]`, `[P6]`, `[P7]`) are used as primary support (none rescued at Human Wait Gate #2; all four excluded). All Turn 1 newly retrieved/verified prior-art anchors (`[P1]`–`[P5]`, `[P8]`, `[P9a]`/`[P9b]`) are incorporated directly into Step 18 scoring.
- **Anti-Averaging Rule Notice:** Block A (Epistemic Maturity Profile) and Block B (Discovery Upside Profile) are reported strictly as two separate integer profiles and are never averaged, summed, or collapsed into a single metric.

---

## Step 18: Anchored Multi-Dimensional Candidate Evaluation (Two-Block 0–3 Scorecard)

### Candidate 1: Model 1 (Repaired/Narrowed — *Cell-Intrinsic Dermal `FOLR2+` Macrophage Brake Deficit & Rare Poised `KLRB1+`/`IL23R+`/`CXCR6+` T17 Disinhibition*)

#### Block A — Epistemic Maturity Profile (Model 1)

| Dimension | Score (`0–3`) | Strict Anti-Drift Anchor Justification (Turn 1 Verified Sources Only) |
| :--- | :---: | :--- |
| **1. Evidence Quality** | `2` | `>= 1` retrieved peer-reviewed studies with primary metrics verified in Turn 1 (`[S3]` `PMC13830431` full text showing `FOLR2+` depletion across `126,440` skin cells & `FN1`/`CD44`-Th17 suppression; `[S1]`, `[S5]`, `[S6]`, `[S8]`, `[C2]`, `[C6]` retrieved; GTEx/Open Targets `Analysed` confirming `FOLR2` `6.214` TPM skin / `0.000` fibroblasts and `IL23R` `OT_Gen=0.927` / `0.000` TPM bulk skin). Full-text cap (`<= 1`) does not bind because `7` full texts were retrieved in `artifact_1.md`; capped below `3` because zero independent longitudinal W28–W52 cleared-skin cohorts confirm persistence yet. |
| **2. Reproducibility** | `1` | Active-plaque `FOLR2+` depletion replicates across `GSE173706`/`GSE230842`/`GSE117468`+mIF in `[S3]` and `KLRB1` withdrawal rebound appeared in Round 1 `[R1-E4]` (`GSE102725`), but longitudinal W28–W52 human single-cell persistence has zero independent cohort replication yet (weak/preliminary). |
| **5. Formal Causal Support** | `1` | `IL23R` holds strong indirect human genetic causality (`OT_Gen=0.927`), and `[S3]` demonstrated macrophage `cKI Folr2` suppression in acute murine IMQ dermatitis; however, direct `do(M)` causal perturbation in the **post-biologic clearance / withdrawal relapse** context has not yet been performed (anchored conservatively at `1`). |
| **8. Safety & Selectivity Margins** | `2` | Post-Step 13.5 Minimal Viable Repair, `FOLR2` is cleanly myeloid-specific (`6.214` TPM skin vs. `0.000` TPM fibroblasts), LoF-tolerant (`LOEUF=1.071`, Open Targets `safetyLiabilities=[]`, `0` single-gene ClinVar pathogenic SNVs), and localized cutaneous `CD44` (`LOEUF=0.700`) avoids pruned systemic `FN1` (`pLI=1.000`). Clear translational gaps remain on human cutaneous delivery and selectivity (`2`, not `3`). |

#### Block B — Discovery Upside Profile (Model 1)

| Dimension | Score (`0–3`) | Anchored Upside Justification |
| :--- | :---: | :--- |
| **3. Novelty Profile** | `2` | Calibrated `Potentially Underexplored` on Mechanistic and Empirical axes (zero longitudinal W28–W52 human single-cell data testing `FOLR2+` macrophage recovery or fibroblast-unmasked `KLRB1+`/`IL23R+`/`CXCR6+` T17 poise), appropriately narrowed from `3` by `[P1]` (`PMID:33524368` ECLIPSE GUS/SEC flow), `[S3]` (active-plaque `FOLR2+`), `[P3a]` (`PMC12180085` M2 review), and `[C8]` (`PMID:43223774`). |
| **4. Explanatory & Discriminating Power** | `2` | Resolves exact-site recurrence despite W48 bulk normalization (`[R1-E4]`), `99.1%` `IL23R` bulk dropout, `<= 1 yr` non-methylation relapse (`[C1]`), `CD64` saturation (`[S5]`), and GUS Treg preservation (`[P1]`), with sharp falsifiable single-cell contrast against Model 2; capped at `2` because Model 2 remains a strong parsimonious null and `[C2]` dual IL-17A/F parity constrains IL-23-only narratives. |
| **6. Feasibility of Falsification** | `3` | Decisively falsifiable at zero cost in hours via quarantined held-out donor-paired human scRNA-seq cohorts `GSE278330` (`n = 8` W28 risankizumab trios), `GSE183047` (secukinumab cleared + W48 relapse), and `GSE228421` (`n = 5` full-thickness enzymatic skin), complete with locked Validity Gate, Crawl-Out Capture Floor QC, and dual Lipsitch Negative-Control Calibration. |
| **7. Biophysical & Translational Viability** | `2` | `biophysics_check.py` confirms rare-cell `IL23R+` bulk dilution (`0.05–0.20` TPM) and shows `FOLR2+` brake deficit persists through 1 year if niche-blocked ($\tau_{\text{mac}} \ge 365\text{ d}$), though fast turnover ($\tau_{\text{mac}} \le 90\text{ d}$) and `4–6 yr` relapse (`[S6]`) remain real kinetic vulnerabilities and cutaneous brake restoration is early-stage. |
| **9. Expected Information Gain (EIG)** | `3` | High immediate EIG: executing Code-First Test #1A + #1B eliminates Round 1's bulk-resolution bottleneck (`99.1%` `IL23R` dropout, epidermal-thickness confounding) and cleanly separates Model 1 from Model 2 across two biologic classes and two tissue-capture protocols before wet-lab investment. |

---

### Candidate 2: Model 3 Wildcard (Repaired `Q-STD-1` — *Active `IGFBP7hi` `C1`/`C2` Capillary EC Glycocalyx Polymer-Brush Adhesion Cliff*)

#### Block A — Epistemic Maturity Profile (Model 3 Wildcard)

| Dimension | Score (`0–3`) | Strict Anti-Drift Anchor Justification (Incorporating Turn 1 `[P8]` & `[P9a]`/`[P9b]`) |
| :--- | :---: | :--- |
| **1. Evidence Quality** | `1` | While `[S2]` (`PMC10145935`) is a retrieved full text in active human psoriasis ECs, Turn 1 Handoff #3 retrieved `[P8]` (`PMC7619278`, *Science Signaling* Nov 2025) directly contradicting endothelial HS loss in IMQ skin (*"endothelial heparan sulfate expression is not affected"* beyond ~50% `SDC1` drop), and `[P9a]` (`PMID:41175846`) shows human `HPA1`/`HPSE` already normalizes under anti-TNF-α; zero longitudinal human cleared-skin EC/glycocalyx data exist. |
| **2. Reproducibility** | `0` | Directly discordant across independent murine IMQ studies (`[S2]` endothelial HS cleavage vs. `[P8]` intact endothelial HS / leukocyte HS cleavage) with zero human remission replication. |
| **5. Formal Causal Support** | `1` | Acute murine IMQ anti-`IGFBP7` rescue (`[S2]`) is directly counterbalanced by `[P8]`'s murine causal finding that two heparanase inhibitors (`Tet-29`, `Tri-6j`) **exacerbated** psoriasiform skin inflammation by blocking Treg recruitment (`IL-10` drop) and `[P9b]`'s null macroscopic `λ-CO` lesion outcome. |
| **8. Safety & Selectivity Margins** | `1` | Severe documented safety liabilities across three linked nodes: `ClinVar 1252043` / `OMIM 614224` (`IGFBP7` biallelic `RAMSVPS` arterial/pulmonary vascular disease `[P5]`), `efalizumab` `LFA-1` withdrawal rebound & PML (`[P4]`), AND Turn 1's new `[P8]` Treg-blockade exacerbation hazard for pan-tissue `HPSE` inhibition; `[P2]` (`NCT06982196` oral sulodexide) has zero posted safety/efficacy results. |

#### Block B — Discovery Upside Profile (Model 3 Wildcard)

| Dimension | Score (`0–3`) | Anchored Upside Justification |
| :--- | :---: | :--- |
| **3. Novelty Profile** | `2` | `Potentially Underexplored` on longitudinal W28–W52 sub-50 nm human luminal glycocalyx thickness ($h_g$), but translational novelty is sharply narrowed by active Phase 3 RCT `[P2]` (`NCT06982196` oral sulodexide post-secukinumab withdrawal) and `[S2]`. |
| **4. Explanatory & Discriminating Power** | `2` | Uniquely accounts for exact anatomical border fidelity despite epidermal TRM17 depletion (`[R1-S1]`) and normal blood leukocyte ratios (`[S1]`), but loses explanatory force on `[P8]`'s Treg-dependent harm and `[P4]`/`[C5]` macro-vascular remodeling. |
| **6. Feasibility of Falsification** | `1` | Low zero-cost in-silico falsifiability for W28–W52 remission: immune crawl-out `GSE278330`/`GSE183047` contain `0` ECs, and full-thickness `GSE228421` reaches only Day 14 early kinetics; true W28–W52 falsification requires costly human biopsy TEM/IF (`Test #2`). |
| **7. Biophysical & Translational Viability** | `1` | `biophysics_check.py` proves passive glycocalyx heals `>= 99.9995%` by Day 365 (requiring ongoing active degradation $k_{\text{deg}}/k_{\text{syn}} \ge 5\times$), yet `[P9a]` shows human `HPA1`/`HPSE` normalizes on biologics and `[P8]` shows inhibiting `HPSE` harms Treg recruitment. |
| **9. Expected Information Gain (EIG)** | `2` | Moderate EIG strictly as a secondary exploratory early-kinetic EC arm inside full-thickness `GSE228421` (`IGFBP7`/`ICAM1`/`SDC1` + EC-vs-myeloid `HPSE`), without warranting standalone advancement over Model 1. |

**Scorecard Decision Rule Synthesis:** Model 1 exhibits **Low-to-Moderate Block A Maturity (`2, 1, 1, 2`) paired with High Block B Discovery Upside (`2, 2, 3, 2, 3`, including `3/3` Feasibility of Falsification and `3/3` EIG)** -> textbook **Priority for Rapid Falsification (`ADVANCE`)** under the Two-Block Scorecard Decision Rule and Round 2 of 2 MAX Hard Stop Rule. Model 3 Wildcard carries severe Turn 1 `[P8]`/`[P9a]`/`[P5]` pressure and low in-silico W28–W52 falsifiability (`1/3`), yet has **no verified human cleared-skin falsification** — therefore, under Absence-of-Evidence ≠ Evidence-of-Absence, Model 3 is NOT falsely rejected, but is demoted to a bounded secondary exploratory early-kinetic EC sieve inside full-thickness `GSE228421` while Model 1 advances as the primary target.

---

## Step 19: Final Rulings (Reported Separately)

1. **Publication-Readiness Status:** `Further verification required` *(human longitudinal W28–W52 single-cell persistence of `FOLR2+` macrophage brake deficit and poised `KLRB1+`/`IL23R+`/`CXCR6+` T17 states has not yet been empirically evaluated).*
2. **Final Scientific Decision:** **Advance** *(advancing **Repaired Model 1** into immediate zero-cost Code-First Engine 4 grading on pre-registered Test #1A `GSE278330` + Test #1B-i `GSE183047` + Test #1B-ii `GSE228421`, with Model 3 Wildcard piggybacked strictly as an exploratory early-kinetic EC check in `GSE228421`).*
   - **Decisive Reason:** Round 2 is the final permitted discovery round (`Round 2 of 2 MAX`), Model 1 survived Engine 2 Step 13.5 Minimal Viable Repair and Engine 3 Turn 1 Audit cleanly with zero unresolved `Hard Violations`, and three zero-leakage, donor-paired human single-cell cohorts (`GSE278330`, `GSE183047`, `GSE228421`) are immediately available to resolve Round 1's bulk-skin bottleneck at zero cost.
   - **Exact Result Required to Change Decision:**
     - *To confirm `PASS` -> advance to Wet-Lab Test #2:* `VALIDITY GATE = PASS`, `NEGATIVE-CONTROL CALIBRATION = PASS`, and either Arm 1A (`FOLR2` brake suppression `<= -0.35`, `FOLR2 <= -0.50`, `p_perm < 0.05` + `GSE228421` lag) OR Arm 1B (`T17` poise elevation `>= +0.35`, `p_perm < 0.05`, beating Model 2 `ITGA1`/`IFNG` TRM + `GSE183047` cleared/relapse replication).
     - *To flip to `REJECT` (Model 2 Null wins):* `VALIDITY GATE = PASS`, `NEGATIVE-CONTROL CALIBRATION = PASS`, BOTH Capture Floors `= PASS`, and complete normalization of BOTH Model 1 arms in `GSE278330` (`Arm 1A > -0.20` and `Arm 1B < +0.20`, `p_perm >= 0.10`).
     - *To flip to `PARK` (Absence-of-Evidence ≠ Evidence-of-Absence):* `BORDERLINE / INCONCLUSIVE` outcome (e.g., Arm 1A `ASSAY-BLIND IN CRAWL-OUT` while Arm 1B is null, intermediate effect sizes `0.20 <= |log2FC| < 0.35`, or bimodal donor split `3–5/8`), routing Model 1 directly to wet-lab Test #2 without blacklisting.

---

# ADVANCE EXECUTION BRIEF

*(Standalone identical copy written to `studies/psoriasis_relapse/artifacts/round_2/advance_brief.md`; machine-enforced pre-registration lock written to `studies/psoriasis_relapse/artifacts/round_2/test1_protocol.lock.json`.)*

### 1. Surviving Hypothesis & Epistemic Calibration Label
- **Primary Advancing Hypothesis (Repaired Model 1):** *Cell-Intrinsic Dermal `FOLR2+` Macrophage Brake Deficit & Rare Poised `KLRB1+`/`IL23R+`/`CXCR6+` T17 Disinhibition* — `Mechanistically Plausible Untested Hypothesis` (`[S3]`, `[R1-E4]`, Artifact 1 Step 3.2).
- **Competing Null Benchmark (Model 2):** *Systemic mAb PK Washout + Persistent Established `ITGA1+`/`ITGAE+`/`IFNG+` & Low-Copy Cytokine-Competent TRM + Clinical/Trigger Confounders* (`[C1]`–`[C3]`, `[C6]`, `[C7]`, `[C9]`, `[P1]`, `[S5]`, `[S6]`).
- **Secondary Exploratory Wildcard Arm (Repaired Model 3 `Q-STD-1`):** *Active `IGFBP7hi` `C1`/`C2` Capillary EC Glycocalyx Erosion* — `Quarantined Divergent Concept` (exploratory early-kinetic EC sieve in `GSE228421` only; severely pressured by `[P8]`, `[P9a]`, `[P5]`, `[P2]`).

### 2. Scope Shift / Reframing Audit
- **Refinements Logged Transparently (Zero Silent Goalpost Moving):** Pruned `CD14+` DC3 persistence / `IL-1β` monotherapy (`[P1]`), binary IL-23p19 vs. IL-17 class narrative (`[C2]`), `>= 5 yr` CpG methylation necessity (`[C1]`), and systemic `FN1`/`IGFBP7`/`LFA-1` modalities (`gnomAD pLI=1.000`, `[P5]`, `[P4]`). Clarified Test #1 scope: **`GSE278330`** profiles **Week 28 end-of-dosing-interval skin-emigrating immune cells** (`0` ECs; potential sessile `FOLR2+` macrophage crawl-out under-sampling `[S8]`), guarded via a locked **Myeloid Capture Floor QC** + independent full-thickness enzymatic triangulation (**`GSE228421`**, Day 14 kinetics) + cross-class cleared & clinical relapse (**`GSE183047`**, `PASI 5.7`), while reserving W28–W52 full-thickness sessile macrophage and luminal glycocalyx ($h_g$) validation for wet-lab **Test #2**.

### 3. Winning Orthogonal Sieve (Test #1A + Test #1B Pre-Registered Lock)
- **Test #1A (`GSE278330`, `NCT04630652`):** https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE278330 (`n = 8` donor-paired trios `Psoriasis07, 10, 13, 21, 22, 23, 27, 28`, technical replicates pooled per donor×condition; contrast `PostTx_W28_LS / PreTx_NL`; `n = 9` with `Psoriasis26` for `PostTx_W28_LS / PreTx_LS` Validity Gate).
- **Test #1B-i (`GSE183047`, `NCT03131570`):** https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183047 (`n = 4` cleared `PASI <= 1.3` vs. `Control01–10` + separate `Psoriasis07` W48 relapse `PASI 5.7`).
- **Test #1B-ii (`GSE228421`):** https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE228421 (`n = 5` full-thickness paired `BL_LS`/`BL_NL`/`D3_LS`/`D14_LS`; sessile `FOLR2+` macrophages + `PECAM1+`/`CDH5+`/`VWF+` ECs + EC-vs-myeloid `HPSE`).
- **Canonical Panels, Validity Gate, Negative-Control Calibration & Pass/Fail Cutoffs:** Locked verbatim in `test1_protocol.lock.json` (`IL17A`/`IL17F`/`IL22`/`IL26` PD Validity Gate `mean log2FC <= -1.0, p < 0.05`; Model 1 Arm 1A `FOLR2`/`MRC1`/`CD163`/`C1QA` `<= -0.35`, `FOLR2 <= -0.50` conditional on Myeloid Capture Floor QC; Model 1 Arm 1B `KLRB1`/`IL23R`/`CXCR6`/`CD44`/`RORC`/`CCR6` `>= +0.35` beating Model 2 `ITGA1`/`ITGAE`/`CD69`/`IFNG`/`GZMB`/`CXCR3`/`ZNF683`; `1,000`-permutation decile-matched background `p_perm < 0.05` + housekeeping null panel `|log2FC| < 0.25` + `[S8]` stress covariate).

### 4. Decisive Wet-Lab Falsification Assay (Test #2 & Test #3)
- **Test #2:** Paired full-thickness W28–W52 cleared human biopsies (`N = 16`, `PostTx_LS` vs. `PreTx_NL`) for spatial multiplex IF (`FOLR2`/`CD68`/`FN1`/`CD44` + `KLRB1`/`IL23R`/`CXCR6` vs. `ITGA1`/`ITGAE`/`IFNG`) and lanthanum-TEM $h_g$ + dual `CD31+` EC vs. `CD45+` leukocyte `10e4`-HS/`SDC1` MFI (`[P8]`).
- **Test #3:** 2×2 Node-Decoupled human ex vivo cleared-skin explants & humanized xenografts post `>= 5` half-life PK washout (`< 1%` tissue $C_{\max}$), rejecting acute 6-day murine IMQ on Cross-Species Scaling Gate failure.

### 5. Block A vs. Block B Scores & Audited Key References
- **Model 1:** Block A (`2, 1, 1, 2`) | Block B (`2, 2, 3, 2, 3`). **Model 3 Wildcard:** Block A (`1, 0, 1, 1`) | Block B (`2, 2, 1, 1, 2`). *(Kept strictly separate; never summed or averaged.)*
- **Key Verified URLs:** `[S1]` https://pubmed.ncbi.nlm.nih.gov/34279540/ | `[S2]` https://pubmed.ncbi.nlm.nih.gov/36917196/ | `[S3]` https://pubmed.ncbi.nlm.nih.gov/43123486/ | `[S5]` https://pubmed.ncbi.nlm.nih.gov/41904387/ | `[S6]` https://pubmed.ncbi.nlm.nih.gov/42201600/ | `[S8]` https://pubmed.ncbi.nlm.nih.gov/35573685/ | `[C1]` https://pubmed.ncbi.nlm.nih.gov/41881197/ | `[C2]` https://pmc.ncbi.nlm.nih.gov/articles/PMC13046916/ | `[C3]` https://clinicaltrials.gov/study/NCT03410992 | `[C6]` https://pmc.ncbi.nlm.nih.gov/articles/PMC13850849/ | `[C9]` https://pmc.ncbi.nlm.nih.gov/articles/PMC13335552/ | `[P1]` https://pubmed.ncbi.nlm.nih.gov/33524368/ | `[P2]` https://clinicaltrials.gov/study/NCT06982196 | `[P5]` https://www.ncbi.nlm.nih.gov/clinvar/variation/1252043/ | `[P8]` https://pmc.ncbi.nlm.nih.gov/articles/PMC7619278/ | `[P9a]` https://pubmed.ncbi.nlm.nih.gov/41175846/

---

### Turn 2B Self-Audit Footer
- Block A and Block B kept separate (not averaged or summed)? **Yes (reported strictly as separate integer profiles in Markdown and in `validation_scorecard.manifest.json` with zero composite/total keys).**
- Dimension 1 hard-capped at 1 if no full text was retrieved for the core target-context claim? **N/A for Model 1 (`7` primary OA full texts including `[S3]` were retrieved locally in `artifact_1.md` and `6` additional OA full texts including `[C2]`, `[C5]`, `[C6]`, `[C9]`, `[P3a]`, and `[P8]` were retrieved in Turn 1 -> Model 1 scored `2`, capped below `3` due to absent longitudinal remission cohorts; Model 3 scored `1` due to `[P8]`/`[P9a]` discordance and absent remission EC data).**
- Scope Shift / Reframing Audit included in Final Handoff Section? **Yes (Section 2 of `ADVANCE EXECUTION BRIEF` in both `validation_part2.md` and `advance_brief.md`).**
- Matching Final Handoff Section (and `test1_protocol.lock.json` if ADVANCE) included cleanly? **Yes (`ADVANCE EXECUTION BRIEF` embedded in `validation_part2.md` + standalone `advance_brief.md` + `test1_protocol.lock.json` + `validation_scorecard.manifest.json`).**
- If REJECT: rejection basis is a Hard Violation, valid FAIL, audit collapse, or unfalsifiability (NOT an INVALID/inconclusive test or data gap)? **N/A (Final Scientific Decision is `Advance`, and Model 3 Wildcard is preserved as an exploratory secondary EC arm rather than rejected on absent W28–W52 data).**
- Any rule skipped or compressed? **None**
