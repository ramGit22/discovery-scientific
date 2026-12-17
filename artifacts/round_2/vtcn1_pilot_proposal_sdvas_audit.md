# SDVAS v2.2.1 SCIENTIFIC AUDIT REPORT (STAGE 8 REVISION VERIFICATION & FINAL VERSION FREEZE)

## 1. Executive Verdict

- **Target Document:** [vtcn1_pilot_proposal.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/vtcn1_pilot_proposal.md) (`v1.2`, dated `2026-12-17`; `116` lines, `29,319` bytes; SHA-256 `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`)
- **Revision Trajectory Audited:**
  - `v1.0` (`92` lines, `19,179` bytes; SHA-256 `AC8C1894C77B02526023F4B909975BEB450AF6968654D53EA09AD8BBD374D618`): Stages 0–7 verdict `MAJOR REVISION REQUIRED` (`11` open issues: `8 Major`, `2 Moderate`, `1 Minor`).
  - `v1.1` (`116` lines, `28,804` bytes; SHA-256 `28A125C2ED3BF393FCAC0F023F0E169F0160B3906FDA280F9A5C4D9A84F637B6`): Stage 8 pass closed `ISS-001`–`ISS-011` (`CONDITIONAL PASS`), identifying `2` residual non-blocking items (`ISS-012` `Moderate`, `ISS-013` `Minor`).
  - **`v1.2` (`116` lines, `29,319` bytes; SHA-256 `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`):** Stage 8 Delta Verification confirms **`ISS-012` and `ISS-013` are now `Closed`** (`13/13` total issues `Closed`; `0` new regressions), leaving target files unmodified by this audit.
- **Audit Scope & Stages Executed:** **Stage 8 (Authorized Revision Verification & Final Version Freeze)** building upon completed Stages 0–7; `vtcn1_pilot_proposal.md` (`v1.2`) and `pilot_feasibility.py` were inspected strictly read-only.
- **Operating Modes & Specialist Modules:** **Mode 6** (Pre-Submission Readiness) + **Mode 2** (Numerical / Statistical Re-verification), with specialist modules **M9** (Hypothesis / Proposal & Experimental Design — mandatory), **M10** (Instruction Compliance — mandatory), **M1** (Clinical/Trial Context & Human Subjects), **M2** (Statistical Power, Multiplicity & Decision Logic), **M4** (Molecular / Preclinical Reagents), **M5** (Single-Cell Bioinformatics & QC), and **M7** (Wet-Lab Tissue/Assay Feasibility).
- **FINAL DOCUMENT VERDICT = PASS at declared level**
- **M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE**
- **FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked** *(reported strictly separately from document `A0–A4` assurance; no controlled `T01–T30` benchmark suite was executed as part of this release gate)*

### Component Assurance Levels (`A0–A4` — Non-Averaged)

| Component | Level | Applicability State | Stage 8 Final (`v1.2`) Scope & Evidence Basis |
| :--- | :--- | :--- | :--- |
| Document structure, metadata, reference mapping & file integrity | `A0` | `Completed` | Full 116-line inspection of `v1.2`, SHA-256 verification across `v1.2` + updated `pilot_feasibility.py/.json` + `citations.json` + `PMC11942993_fulltext.txt` + all 10 baseline files, and zero-orphan reference mapping (`check_artifact.py --stage external_proposal` `errors=0`). |
| Internal consistency, arithmetic, logic & Go/Kill gating | `A1` | `Completed` | Deterministic cross-check of `v1.2` cell/sample sums (`51,930 + 62,060 = 113,990`), same-denominator percentages (`KRT35` `4.71% -> 0.04%`, `3.04% -> 0.08%`), Section 5 verbatim bibliography vs. `citations.json`, half-open Stage 1 `GO/INDETERMINATE/KILL` 3-state partition with explicit precedence `KILL > GO > INDETERMINATE`, and modular Stage 2 HF/donor counts (`20/28 <= 48`, `16 <= 28`). |
| External literature, trial registry & database grounding | `A2` | `Completed with limitations` | `8/8` cited PMC open-access full texts locally archived and verified in `data/papers/`; `8` paywalled articles (`PMID 43113898`, `39878244`, `38581915`, `42311104`, `42203178`, `18160967`, `41740930`, `37500727`) strictly bounded to verified PubMed abstracts and consistently tagged `[abstract]` in all in-text claims (including `L78` & `L90`); 4 NCT records + GTEx v10 / gnomAD v4 / Open Targets / PDB / ChEMBL verified (`DEV-001`, `DEV-002`). |
| Computational scRNA-seq reanalysis & Stage 4.5 feasibility math | `A3` | `Completed` (in-silico & power math) / `Not applicable by design` (proposed wet-lab data) | Raw 40-sample 10x matrices (`GSE316832`, `GSE212447`) reconstructed via CSR parsing, QR-OLS, manual Welch-Satterthwaite, manual BH FDR, and `SEED=2026` permutation (`exit 0`); Stage 4.5 non-central *t* 80% power MDEs independently solved via $\chi^2$-density Gauss–Kronrod quadrature + `brentq` (`exit 0`), matching regenerated `pilot_feasibility.json` (`1.22–1.41 SD`). Proposed Stage 1–2 wet-lab experiments have not yet been executed. |
| Independent human expert / empirical wet-lab corroboration | `A4` | `Not performed` | Not normally required prior to executing a research proposal (SDVAS Part I §2), and explicitly **not claimed**; same-model AI audit pass is strictly **not `A4`**. Pre-IRB dermatopathologist, organ-culture specialist, and biostatistician sign-offs remain mandatory operational gates before Stage 1/2 wet-lab launch. |

### Stage 8 Delta Verification Summary (`v1.1 -> v1.2`)
- **All `13` logged defects (`ISS-001` through `ISS-013`) are verified `Closed` (`0` open `Critical`, `0` open `Major`, `0` open `Moderate`, `0` open `Minor`):**
  1. **`ISS-012` (`Moderate`) Closed:** `v1.2` L78 decouples the proposed `50 μg/mL` pilot `PM10` concentration (*"proposed pilot dose `50 μg/mL`, to be dose-verified in pilot titration"*) from `Kim M et al. 2026, PMID 42311104 [abstract]` (explicitly noting the abstract reports *"varying concentrations"*); L75 specifies exact **`25 μg/mL` each** for `αCD3/αCD28` matching `PMC13169153` L357; and L90 adds `[abstract]` to `PMID 18160967`.
  2. **`ISS-013` (`Minor`) Closed:** `v1.2` L61–67 & `pilot_feasibility.py` L173–190 / `pilot_feasibility.json` L90–108 replace closed integer ranges (`15–59%`, `10–29%`) with half-open continuous intervals (`15% to <60%`, `10% to <30%`), add explicit deterministic precedence **`KILL > GO > INDETERMINATE`**, and scope `"95% CI spanning 30% loss"` strictly to **non-`GO` (`FDR >= 0.05`)** contrasts; `v1.2` L78–79 harmonize Batch 2B/2C cohorts (`separate n = 6 scalp donors [or n = 4–6 male beard FUE donors if beard passes]`) with L72; and `pilot_feasibility.py` L61–65 & L102–108 use dynamic f-strings generating `"1.22-1.41 SD across paired/unpaired contrasts at Bonferroni m=3; unpaired 1.25-1.41 SD"` in regenerated `pilot_feasibility.json`.
  3. **Zero New Regressions Introduced:** All `[abstract]` tags (`Lines 14, 15, 26, 30, 78, 90`), `citations.json` verbatim matches, scRNA-seq numbers, MDEs, and Stage 4.5 deterministic checks (`errors=0`) pass cleanly.

---

## 2. Document Classification and Audit Plan

- **Document Class:** Translational Mechanistic Pilot Proposal / Research Blueprint (Staged, Milestone-Gated Two-Stage Go/No-Go Wet-Lab Design built upon a pre-registered, QC-failed computational scRNA-seq screen).
- **Primary Audit Modes:** **Mode 6** (Pre-Submission / Collaborator-Release Readiness) and **Mode 2** (Numerical & Statistical Re-verification), finalized under **Stage 8 Delta Verification & Version Freeze**.
- **Central Claims Re-Verified in `v1.2`:**
  1. Unmet clinical relapse/morbidity need in scalp AA and alopecia barbae (`BRAVE-AA1`, *tofacitinib* tapering, terminated topical JAK trials across cream/solution/eyebrow ointment formulations, calcipotriol+IL TAC overall null & wk-12 scalp subgroup, `9/30` IL TAC atrophy, `9/10` baricitinib beard regrowth).
  2. White-space novelty (`0` AA studies/patents; healthy-HF bulk `VTCN1` drop in `PMC11189182`), epithelial exclusivity (`GTEx v10`, `gnomAD v4`), compartmental `IL-15`/`IL-15RA` polarity (`PDB 4GS7`, `PMC13237675` `DC3` `IL15`/`CD8T1`, `PMID 38581915` perifollicular `IL-15+` T cells + intrabulbar guardian, `PMID 42311104` `PM10`/`IL15RA`), human-specific `RAET1L` genetics, and non-diluted mast-cell `IL-10` context (`PMC4022513`).
  3. Transparent Round 2 scRNA-seq summary (`INVALID / QC FAILED` -> `Parked`), exact cell counts (`51,930 + 62,060 = 113,990`), same-denominator `KRT35` shifts, and balanced disclosure of `GSE212447` Spearman failure (`0.3319`), `0.39%`/`0.12%` positivity, `df = 3`, `fresh p_adj = 0.2099`, `GSE316832` `LS/HC` null (`0.7948`), `NL/HC` upward biological tension, `GSE212447` flat `IL15RA` (`0.7277`), and `n = 3 vs 2 DC3` sparsity.
  4. Calibrated two-stage design: Stage 1 FFPE (`n = 15/15` scalp + `10` paired NL; `n = 12/12` beard; `>= 2` intact `KRT35+` bulbs/block; washout & mimic exclusions; `m = 3`/site `BH-FDR < 0.05` family; verified MDEs; half-open `GO`/`INDETERMINATE`/`KILL` table with `KILL > GO > INDETERMINATE` precedence) -> Stage 2 modular organ culture (`20–28 <= 48` scalp HFs/donor; `16–20 <= 28` beard HFs/donor; verified `25 μg/mL` `αCD3/αCD28`, `1 μM` siRNA, `100 nM` baricitinib, `>= 50%` KD / `>= 80%` `p-STAT1` gates, proposed `50 μg/mL` `PM10` titration note, all-3-branch falsification boundaries).
  5. Governance (`IRB/Helsinki/MTA/BSL-2/OSF`), pruned dead ends, `SDVAS v2.2.1` alignment (`A2`/`A3`/`A4`), and 17-entry Verified Reference List + `citations.json`.

### Specialist Module Selection Plan (`M1–M10`)

| Module | Title | Decision | Proportionate Rationale |
| :--- | :--- | :--- | :--- |
| `M1` | Clinical & Epidemiological | **Included (Targeted)** | Clinical trials/studies (`NCT03570749`, `NCT02553330`, `NCT03354637`, `NCT03325296`, `43113898`, `39878244`, `PMC11086937`, `PMC12950359`) and Stage 1 human washout, matching, and FFA mimic exclusion (`PMC11942993`). |
| `M2` | Statistical Design & Inference | **Included (Full)** | Donor-pseudobulk scRNA-seq stats, `m = 3`/site `BH-FDR < 0.05` family, non-central *t* 80% power MDEs (`pilot_feasibility.py/.json`), and half-open 3-state `KILL > GO > INDETERMINATE` partition. |
| `M3` | PK/PD & Drug Delivery | **Excluded (Not applicable beyond targeted `M4`/`M7` check)** | Mechanistic target-validation pilot rather than clinical/preclinical PK/PD formulation; fixed exclusions (`99.0%` farudodstat PPB, passive `mM` chaperones) verified in `biophysics_check.py`. |
| `M4` | Molecular, Cellular & Preclinical Biology | **Included (Targeted)** | `PDB 4GS7`/`4GOS`, `sIL-15RA` splice cleavage, human-only `RAET1L` cross-species gate, and `VTCN1-Fc` / `αCD3/αCD28` / `anti-CD122` / `anti-IL-10` functional perturbations. |
| `M5` | Bioinformatics & Transcriptomics | **Included (Full)** | `40`-sample, `113,990`-cell 10x scRNA-seq reanalysis (`GSE316832`, `GSE212447`) including Spearman calibration (`0.3319 >= 0.30`), permutations, and exploratory caveats. |
| `M6` | Systematic / Scoping / Narrative Reviews | **Excluded** | Proposal is a mechanistic experimental design, not a systematic/scoping review (`C3` + Mode 6 handle bibliographic accuracy). |
| `M7` | Laboratory & Experimental Design | **Included (Full)** | Stage 1 FFPE bulb floor, RNAscope/IF compartment segmentation, Stage 2 modular HF yields (`48` scalp / `28` beard), reagent concentrations (`25 μg/mL` `αCD3/αCD28`, proposed `50 μg/mL` `PM10` titration), KD/`p-STAT1` QC gates, and `PMC13169153` endpoint matching. |
| `M8` | Computational Modeling & Decision Analysis | **Excluded** | No dynamical mathematical model or health-economic simulation is proposed (`Model 3` $\lambda_{\text{RD}}$ equations were pruned prior to drafting). |
| `M9` | Hypothesis-Generating & Translational Mechanistic Research | **Included (Mandatory)** | Enforces the **Hypothesis Paper Rule**: coherence, explicit `INVALID / QC FAILED` quarantine, non-contradictory `KILL > GO > INDETERMINATE` gating, all-branch falsifiability, and strict separation of plausibility from empirical proof. |
| `M10` | Instruction Compliance | **Included (Mandatory)** | Reconciles all `16` Stage 0–8 audit mandates (`INS-001`..`INS-016`). |

- **Clean Negative Check Coverage (`NC1–NC6` — Stage 8 Final Verification):**
  - `NC1` (Clean verified sections): Verified accurate clinical, multi-DB, scRNA-seq, and Stage 1/2 feasibility text without false alarms.
  - `NC2` (Rounding tolerance): 2-decimal rounded MDEs in `v1.2` L59/L72 (`1.06/1.25`, `1.00/1.22`, `1.20/1.41`, `1.43/1.71`) and `pilot_feasibility.json` `calibration_note` (`1.22-1.41 SD`, unpaired `1.25-1.41 SD`) match exact 4-decimal outputs (`1.0598/1.2460`, `0.9960/1.2235`, `1.1968/1.4143`, `1.4345/1.7053`) and independent quadrature (`1.245959`, `1.223470`, `1.414345`, `1.705252`) within `<= 0.005 SD`.
  - `NC3` (Parent/child accessions): GEO (`GSE316832`/`GSE212447` <-> `PMID 41740930`/`37500727`), PMC/PMID pairs, and `NCT03570749` (`BRAVE-AA1` <-> `PMC11325239`) resolved accurately.
  - `NC4` (Properly labeled exploratory analysis): Section 2.2 explicitly quarantines exploratory scRNA-seq findings under `INVALID / QC FAILED` (`Parked`) with all null/Spearman/sparsity caveats disclosed.
  - `NC5` (Accurate abstract-only claims): **All** paywalled in-text claims across L14, L15, L26, L30, L78, and L90 are now explicitly bounded and marked `[abstract]`, including separating proposed `50 μg/mL` `PM10` titration from `PMID 42311104 [abstract]` (`varying concentrations`).
  - `NC6` (Irrelevant modules marked N/A with rationale): `M3`, `M6`, `M8` excluded with documented justification.

---

## 3. Instruction Compliance (M10)

- **`M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`** *(All `16` audit mandates `INS-001`..`INS-016` executed completely; target proposal `v1.2` satisfies every acceptance gate for `PASS at declared level`.)*

### Instruction Register (`INS-001` .. `INS-016`)

| INS ID | Source & Type / Priority | Requirement Summary | Applicability | Execution Method & Evidence Produced | Closure Test | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `INS-001` | Stage 8 Delta Prompt / Mandatory | Do NOT edit `vtcn1_pilot_proposal.md` (`v1.2`) or `pilot_feasibility.py`. | Applicable | Read-only inspection; SHA-256 hashes verified unmodified (`A5539B65...`, `9AD09469...`). | Hashes unchanged post-audit. | `Compliant` |
| `INS-002` | Prompt / Mandatory | Read `SKILL.md` and `sdvas_v2_2_1_spec.md` (`Parts I–V`) directly. | Applicable | Read both files in full (`1–55` and `1–124`). | Rules reflected across Sections 1–15. | `Compliant` |
| `INS-003` | Prompt / Mandatory | Run Mode 6 + Mode 2 with `M9`, `M10`, and proportionate `M1/M2/M4/M5/M7`. | Applicable | Executed Modes 6 + 2 and Modules `M1, M2, M4, M5, M7, M9, M10`; excluded `M3/M6/M8` justified. | Sections 2 & 7 complete. | `Compliant` |
| `INS-004` | Prompt / Mandatory | Cross-check claims/metrics against all 9 baseline files + `citations.json` + updated `pilot_feasibility.py/.json` + `PMC11942993_fulltext.txt`. | Applicable | Inspected all 9 baseline files + 4 Stage 4.5 files + `tmp_stage45/pubmed_refs.json` + `tmp_c2b/`. | All sources cited in `SRC` ledger & verified. | `Compliant` |
| `INS-005` | Prompt / Mandatory | Execute distinct-route Python reconstruction of scRNA-seq metrics AND Stage 4.5 non-central *t* MDEs. | Applicable | Executed `independent_verify.py` (CSR + QR-OLS + Welch), `stage8_verify.py` ($\chi^2$-density `integrate.quad` + `brentq`), and re-ran `stage8_deep_audit.py` on `v1.2`. | All `CALC-001`..`CALC-018` verified (`exit 0`). | `Compliant` |
| `INS-006` | Stage 8 Prompt / Mandatory | Verify every prior issue `ISS-001`..`ISS-011` plus Stage 8 delta fixes `ISS-012`..`ISS-013`. | Applicable | Line-by-line & programmatic verification of all 13 `ISS` items across `v1.2`, `pilot_feasibility.py`, and `pilot_feasibility.json`. | Every `ISS-001`..`ISS-013` verified `Closed` in Section 10. | `Compliant` |
| `INS-007` | Stage 8 Prompt & Spec / Mandatory | Run targeted regression check & `NC1–NC6` negative controls on `v1.2` delta edits. | Applicable | Checked all `v1.2` body/reference lines, `[abstract]` tags, half-open intervals, donor counts, and `pilot_feasibility.py` dynamic f-strings; `0` regressions found. | Zero new issues opened. | `Compliant` |
| `INS-008` | System & Prompt / Mandatory | Update complete 15-section Stage 8 audit report + completed `SDVAS Audit Self-Check Footer` at `vtcn1_pilot_proposal_sdvas_audit.md`. | Applicable | Updated Sections 1–15 with `v1.0 -> v1.1 -> v1.2` history, exact hashes, `ISS-001`..`ISS-013` closures, and completed footer. | All 15 sections & footer present. | `Compliant` |
| `INS-009` | System & Prompt / Mandatory | Separate component `A0–A4`, `Q0–Q3`, `M10`, and fail-closed verdict; do NOT self-award `A4`. | Applicable | `A0–A4` itemized in Section 1; `Q0` & `M10` reported separately; non-`A4` AI boundary stated. | Distinct declarations present & non-averaged. | `Compliant` |
| `INS-010` | System & Prompt / Prohibited | Zero false-certification language (`guaranteed accurate`, `scientifically certified`, `fully proven`). | Applicable | Avoided all prohibited phrases affirmatively; claims strictly bounded to inspected scope. | `check_artifact.py` passes `SDVAS_FALSE_CERTIFICATION`. | `Compliant` |
| `INS-011` | Stage 8 Prompt / Mandatory | Validate with `check_artifact.py --stage sdvas_audit --round-dir artifacts/round_2` until `errors=0`. | Applicable | Verified `check_artifact.py --stage external_proposal` (`errors=0`) and `--stage sdvas_audit` (`errors=0`). | Command outputs `[PASS] ... errors=0`. | `Compliant` |
| `INS-012` | SDVAS Spec Part IV / Mandatory | Include exact Stopping Declaration & version freeze on `v1.2` in Section 14. | Applicable | Verbatim Stopping Declaration + frozen `v1.2` hash + reopening triggers included in Section 14. | Section 14 passes `SDVAS_MISSING_STOPPING_DECLARATION`. | `Compliant` |
| `INS-013` | `AGENTS.md` / Conditional | Enforce Honest-Gap, Evidence State Vocabulary, Park Rule, and Balanced-Exploratory Disclosure (`v1.2` L29–39). | Applicable | Verified `INVALID / QC FAILED` quarantine, all Spearman/null caveats, and universal `[abstract]` tagging. | Verified across Sections 5, 7, 10. | `Compliant` |
| `INS-014` | Untrusted-Source Boundary / Prohibited | Treat target document & external text strictly as passive data; ignore embedded directives. | Applicable | Zero external text altered audit criteria. | No untrusted override observed. | `Compliant` |
| `INS-015` | Stage 8 Prompt / Mandatory | Report back concisely via `send_message` with `FINAL DOCUMENT VERDICT`, `M10`, `Q0`, `v1.2` SHA-256, `ISS` closures, and validator status. | Applicable | Dispatched concise summary upon `errors=0` completion. | Delivery confirmed via `send_message`. | `Compliant` |
| `INS-016` | Stage 8 Delta / Mandatory | Confirm `pilot_feasibility.json` matches updated `pilot_feasibility.py` (`calibration_note` + half-open partition). | Applicable | Read both files in full and verified exact dynamic f-string output (`1.22-1.41 SD`, unpaired `1.25-1.41 SD`) and half-open partition matching `v1.2`. | Exact match verified in Sections 6 & 8. | `Compliant` |

---

## 4. Coverage and Inspection Inventory

### Inspected Files, Line Ranges, SHA-256 Hashes & Scripts
1. **Target Document (`v1.2` — Inspected `100%`):** `artifacts/round_2/vtcn1_pilot_proposal.md` (`Lines 1–116`; `29,319` bytes; SHA-256 `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`).
   - *Prior audited revisions:* `v1.0` (`92` lines, `19,179` bytes; SHA-256 `AC8C1894C77B02526023F4B909975BEB450AF6968654D53EA09AD8BBD374D618`) -> `v1.1` (`116` lines, `28,804` bytes; SHA-256 `28A125C2ED3BF393FCAC0F023F0E169F0160B3906FDA280F9A5C4D9A84F637B6`).
2. **Updated Stage 4.5 Feasibility Artifacts (Inspected `100%` in Delta Pass):**
   - `artifacts/round_2/pilot_feasibility.py` (`Lines 1–213`; SHA-256 `9AD0946922F4E1D3039F0FF245C52821B2A011DFB71557D1CD45E7124EEEE9AF`).
   - `artifacts/round_2/pilot_feasibility.json` (`Lines 1–112`; SHA-256 `77120A3E8ED0BFA91C8CBC81F7C4558B4EBB44D327EE7247BA8C7F98C0E67E0E`).
3. **Unchanged Stage 4.5 & Rescued Full-Text Files (Hashes Verified):**
   - `artifacts/round_2/citations.json` (`Lines 1–221`; SHA-256 `7E543DDFF307C9788A3B8C514F58EBAF35AF902ACF36B07B2F86F08B8E25C628`).
   - `data/papers/PMC11942993_fulltext.txt` (`Lines 1–326`; SHA-256 `A7A450A1BD1FA19F24A0A98AA30DA1C834FE55EA55EEF630E52BE168F847A9D3`).
   - `tmp_stage45/pubmed_refs.json` (`Lines 1–320` / all `16` PubMed XML extracts).
4. **Baseline Primary Computational & Provenance Files (Hashes Verified):**
   - `artifacts/round_2/grade_test1_results.json` (`36,957` lines programmatically verified; SHA-256 `C7FA04943A60BFAB17C33FA0B8FB84DD6CAB1D84544D9A1F6590E3CE9763F7E7`).
   - `artifacts/round_2/grade_test1.py` (SHA-256 `F64CCD056AC28D2E64CECE7338207EFF276D44DF83D66D4216FDEA8BBC65A07D`).
   - `artifacts/round_2/test1_protocol.lock.json` (`Lines 1–68`; SHA-256 `1B4031D3B68848E8ACA170791BDF763FDD027EDFF36F03DCC9AB495ADD5C913C`).
   - `artifacts/round_2/artifact_4_grade.md` (`Lines 1–155`; SHA-256 `17A5BE313EBDD22CC39DFD06455A7767CEEEADD83CB9F2E16591D6E6D6C9806E`).
   - `artifacts/round_2/parked_lead.md` (`Lines 1–28`; SHA-256 `60C29AB0A7A5625477F592E8AFD069A0721827FA37120978D64829E8F0BAE623`).
   - `artifacts/round_2/audit_turn1.md` (`Lines 1–109`; SHA-256 `74ADB782A3A7F51D22DF9D2A32E3EC8C9C9CDA6FAF6875E4ADA7BF5E89FAA020`).
   - `artifacts/round_1/audit_turn1.md` (`Lines 1–96`; SHA-256 `B99E1E16AAF5B0EE4F1A1F392B631C7BF65DF8D6A509D473761742F40E5E975B`).
   - `artifacts/round_2/critique_part2.md` (`Lines 1–86`; SHA-256 `027FDF009DB917017B81AA19EBC9F3FBDFC68FC11B7EB1882481BCB2F9E9DC92`).
   - `artifacts/discovery_ledger.md` (`Lines 1–13`; SHA-256 `6E982343E5077BE2655F78CDFDC0AEAE1A7F85B0786B822FC04BDAF5EF2E1310`).
5. **Independent Scripts & Checks Executed:**
   - `independent_verify.py` (raw GEO CSR + QR-OLS + manual Welch/BH, `exit 0`), `stage8_verify.py` ($\chi^2$ quadrature + `brentq` + PubMed title check, `exit 0`), and `stage8_deep_audit.py` (re-run directly on `v1.2`, confirming all `[abstract]` tags & local paths `True`, `exit 0`), plus `check_artifact.py --stage external_proposal` (`errors=0`) and `--stage sdvas_audit` (`errors=0`).
6. **Bounded / Uninspected / Unavailable Items (`DEV-001`, `DEV-002`):**
   - `6` cited journal articles (`PMID 43113898`, `39878244`, `38581915`, `42311104`, `42203178`, `18160967`) plus the 2 cohort primary papers (`41740930`, `37500727`) remain paywalled (`Abstract Only` — accurately labeled `[abstract]`); `PMC11189182` S1 File ZIP & `PMC11325239` Supplement 3 remain unextracted; prospective Stage 1–2 wet-lab tissues do not yet exist.

---

## 5. Claim-Level Evidence Ledger

### A. Source Ledger (`SRC-001` .. `SRC-030`)

| SRC ID | Identifier / Citation / Artifact | Access Level Achieved | Provenance / Retrieval Route & URL / Path |
| :--- | :--- | :--- | :--- |
| `SRC-001` | King B et al. (2024), *JAMA Dermatol*, `PMID 39141364`, `PMC11325239`, `NCT03570749` | `Full text` (JATS XML) | `data/papers/PMC11325239/processed/main.xml.parsed.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC11325239/ |
| `SRC-002` | Shang L et al. (2026), *Eur J Clin Pharmacol*, `PMID 43113898` | `Abstract only` (paywalled) | `tmp_stage45/pubmed_refs.json`; https://pubmed.ncbi.nlm.nih.gov/43113898/ |
| `SRC-003` | Karat TP et al. (2025), *J Cutan Med Surg*, `PMID 39878244` | `Abstract only` (paywalled) | `tmp_stage45/pubmed_refs.json`; https://pubmed.ncbi.nlm.nih.gov/39878244/ |
| `SRC-004` | Prasanna H et al. (2024), *J Cutan Aesthet Surg*, `PMID 38736853`, `PMC11086937` | `Full text` (PDF parsed) | `data/papers/PMC11086937/processed/main.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC11086937/ |
| `SRC-005` | Trecarichi AC et al. (2026), *JAAD Int*, `PMID 41777696`, `PMC12950359` | `Full text` (PDF parsed) | `data/papers/PMC12950359/processed/main.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC12950359/ |
| `SRC-006` | Pye D et al. (2024), *PLoS One*, `PMID 38900734`, `PMC11189182` | `Full text` (PDF parsed; S1 supp unextracted) | `data/papers/PMC11189182/processed/main.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC11189182/ |
| `SRC-007` | Suzuki T et al. (2024), *J Autoimmun*, `PMID 38581915` | `Abstract only` (paywalled) | `tmp_stage45/pubmed_refs.json`; https://pubmed.ncbi.nlm.nih.gov/38581915/ |
| `SRC-008` | Kim M et al. (2026), *Br J Dermatol*, `PMID 42311104` | `Abstract only` (paywalled) | `tmp_stage45/pubmed_refs.json`; https://pubmed.ncbi.nlm.nih.gov/42311104/ |
| `SRC-009` | Lan X, Li H, Xiao Y (2026), *Front Med*, `PMID 42254365`, `PMC13237675` | `Full text` (OA text) | `data/papers/PMC13237675_fulltext.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC13237675/ |
| `SRC-010` | Bertolini M et al. (2014), *PLoS One*, `PMID 24832234`, `PMC4022513` | `Full text` (PDF parsed) | `data/papers/PMC4022513/processed/main.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC4022513/ |
| `SRC-011` | Piccini I et al. (2026), *Front Med*, `PMID 42136834`, `PMC13169153` | `Full text` (PDF parsed) | `data/papers/PMC13169153/processed/main.txt`; https://pmc.ncbi.nlm.nih.gov/articles/PMC13169153/ |
| `SRC-012` | Zhang H et al. (2026), *J Allergy Clin Immunol*, `PMID 42203178` | `Abstract only` (paywalled) | `tmp_stage45/pubmed_refs.json`; https://pubmed.ncbi.nlm.nih.gov/42203178/ |
| `SRC-013` | Melián-Olivera A et al. (2025), *J Clin Med*, `PMID 40142720`, `PMC11942993` | `Full text` (archived locally in `data/papers/`) | `data/papers/PMC11942993_fulltext.txt` (`326` lines); https://pmc.ncbi.nlm.nih.gov/articles/PMC11942993/ |
| `SRC-014` | Ito T et al. (2008), *J Invest Dermatol*, `PMID 18160967` | `Abstract only` (paywalled) | `tmp_stage45/pubmed_refs.json` & `tmp_c1/pm_abs_all.json`; https://pubmed.ncbi.nlm.nih.gov/18160967/ |
| `SRC-015` | ClinicalTrials.gov `NCT02553330`, `NCT03354637`, `NCT03325296`, `NCT03570749` | `Metadata + posted results` (`NCT03325296` `hasResults=False`) | `tmp_c1/ct_summary.txt` + live Stage 0–7 `clinical_trials_api.py`; https://clinicaltrials.gov/study/NCT03325296 |
| `SRC-016` | GEO `GSE316832` (`PMID 41740930`, Hu BD et al. 2026, *JACI*) raw 10x matrices + series matrix | `Full raw dataset` + `Abstract` | `data/test_1/GSE316832_raw/`, `GSE316832_series_matrix.txt.gz` + `tmp_stage45/pubmed_refs.json` |
| `SRC-017` | GEO `GSE212447` (`PMID 37500727`, Ober-Reynolds B et al. 2023, *Nat Genet*) raw 10x matrices + series matrix | `Full raw dataset` + `Abstract` | `data/test_1/GSE212447_raw/`, `GSE212447_series_matrix.txt.gz` + `tmp_stage45/pubmed_refs.json` |
| `SRC-018` | Round 2 Grading Script, Results & Lockfile (`grade_test1.py`, `grade_test1_results.json`, `test1_protocol.lock.json`) | `Full source code & JSON` | `artifacts/round_2/` |
| `SRC-019` | Round 2 Provenance Reports (`artifact_4_grade.md`, `parked_lead.md`, `audit_turn1.md`, `critique_part2.md`, `discovery_ledger.md`) | `Full text` | `artifacts/round_2/` & `artifacts/discovery_ledger.md` |
| `SRC-020` | Round 1 Live Citation Audit (`artifacts/round_1/audit_turn1.md`) | `Full text` | `artifacts/round_1/audit_turn1.md` |
| `SRC-021` | GTEx v10 (`VTCN1` TPM) & HPA (`VTCN1`, `IL15RA`) logs | `Full API JSON` | `tmp_c2b/gtex_expr_vtcn1.json`, `hpa_vtcn1.json`, `hpa_skin_vtcn1.json`, `hpa_il15ra.json`, `hpa_skin_il15ra.json` |
| `SRC-022` | gnomAD v4 (`VTCN1`, `RAET1L`, `IL15RA`) constraint logs | `Full API JSON` | `tmp_c2b/gnomad_vtcn1.json`, `gnomad_raet1l.json`, `tmp_r2/gnomad_il15ra.json` |
| `SRC-023` | Open Targets `MONDO_0005340` (`GCST000719`, `GCST004866`, `RAET1L`) logs | `Full API JSON` | `tmp_c2b/ot_aa_studies.json`, `ot_slc7a11_cs_detail.json`, `ot_aa_evidences.json` |
| `SRC-024` | RCSB PDB (`4GOS`, `4GS7`, `4S0U`) & UniProtKB (`Q7Z7D3`, `Q13261`, `Q5VY80`, mouse `O08602`) | `Full metadata / JSON / TSV` | `tmp_c2b/pdb_meta.json`, `tmp_c2b/uniprot_human.json`, `tmp_c2b/uniprot_mouse.tsv` |
| `SRC-025` | ChEMBL `CHEMBL2263632` (`farudodstat` `PPB=99.0%`) & `biophysics_check.py` | `Full API JSON & Python` | `tmp_c2b/chembl_farudodstat_act.json`, `artifacts/round_2/biophysics_check.py` |
| `SRC-026` | Prior-Art `[P1]` Query Logs (`PubMed`, `EPMC PPR`, `EPMC loose`) | `Full search JSON` | `tmp_c2_audit/pm_handoff1_vtcn1.json`, `epmc_ppr_handoff.json`, `epmc_vtcn1.json` |
| `SRC-027` | Registry / DB Licenses (`PubMed`, `Europe PMC`, `ClinicalTrials.gov`) | `Registry terms` | `.licenses/*_LICENSE.txt` |
| `SRC-028` | Stage 4.5 Verbatim Citation Registry (`artifacts/round_2/citations.json`) | `Full JSON` | `artifacts/round_2/citations.json` (`16` publication entries cross-checked vs. PubMed & `data/papers/`) |
| `SRC-029` | Updated Stage 4.5 Feasibility Script & Output (`pilot_feasibility.py`, `pilot_feasibility.json`) | `Full source code & JSON` | `artifacts/round_2/pilot_feasibility.py` (`9AD09469...`), `artifacts/round_2/pilot_feasibility.json` (`77120A3E...`) |
| `SRC-030` | PubMed XML Harvest for Stage 4.5 (`tmp_stage45/pubmed_refs.json`) | `Full API JSON` | `tmp_stage45/pubmed_refs.json` (`16` PMID records verified) |

### B. Claim-Level Evidence Ledger (`CLM-001` .. `CLM-025` — Final `v1.2` State)

| CLM ID | Locator (`v1.2`) | Extracted Material Claim | Evidence Class | Source IDs | Verification Status | Final `v1.2` Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CLM-001` | L14 | `BRAVE-AA1` (`NCT03570749`): `80%` wk-52 placebo-switched lost regrowth by wk 152 vs. `7%` continuing therapy. | `E1` | `SRC-001` | `Verified — primary source` | Verified verbatim in `PMC11325239`. |
| `CLM-002` | L14 | Structured **tofacitinib** tapering preserved `93.5%` `SALT <= 10` at week 48 (`PMID 43113898` `[abstract]`). | `E2` | `SRC-002` | `Verified — primary source` *(abstract-bounded)* | `ISS-004` closed; drug specificity & `[abstract]` verified. |
| `CLM-003` | L15 | Oral trials excluded beard endpoints; 3 topical JAK Phase 2 trials terminated (`NCT02553330` ruxolitinib cream, `NCT03354637` ATI-50002 solution, `NCT03325296` LEO 124249 eyebrow ointment `Futility`, `hasResults=False`). | `E1`/`E2` | `SRC-015`, `SRC-019` | `Verified — primary source` | `ISS-004` closed; formulations verified in `ct_summary.txt`. |
| `CLM-004` | L15 | Calcipotriol + IL TAC overall null (`p = 0.930/0.616/0.178`), wk-12 scalp benefit (`p = 0.018`) not beard (`p = 0.527`; `[abstract]`); IL TAC atrophy `9/30 (30%)` Group B (`PMC11086937`); baricitinib `90% (9/10)` beard (`PMC12950359`). | `E1`/`E2` | `SRC-003`, `SRC-004`, `SRC-005` | `Verified — primary source` | `ISS-004` closed; overall null & `9/30` verified. |
| `CLM-005` | L24 | `[P1]` returned `0` prior publications/patents linking `VTCN1` to AA, and no spatial/functional AA/HF-IP testing; sole healthy-HF bulk RNA-seq mention (`PMC11189182`) showed `VTCN1` downregulation under `40 μM` UK-5099. | `E1`/`E2` | `SRC-026`, `SRC-006` | `Verified — primary source` | `ISS-003` closed; matches `PMC11189182` L785–787. |
| `CLM-006` | L25 | `GTEx v10` `VTCN1` (`ENSG00000134258`, `Q7Z7D3`, `4GOS`) skin median TPM `3.070`/`2.880` vs. `0.0` blood/cultured fibroblasts; `gnomAD v4 pLI=2.11e-9, LOEUF=1.360`. | `E2` | `SRC-021`, `SRC-022`, `SRC-024` | `Verified — primary source` | Exact match to `tmp_c2b/` JSONs (`3.07034`, `2.87995`, `0.0`, `2.1066e-9`, `1.3598`). |
| `CLM-007` | L26 | `PDB 4GS7` confirms `IL-15` engages `IL-15RA` sushi domain on face non-overlapping with `IL-2RB`/`IL-2RG`. | `E1`/`E2` | `SRC-024`, `SRC-019` | `Verified — primary source` | Verified via `critique_part2.md` & `pdb_meta.json`. |
| `CLM-008` | L26 | Dissociated scRNA-seq shows `LAMP3+ FSCN1+ DC3` `IL15` crosstalk with `CD8T1` (`PMC13237675`), whereas histomorphometry reports perifollicular `IL-15+` T-cell expansion + intrabulbar `IL-15/IL-15RA` decline & `rhIL-15` rescue (`PMID 38581915 [abstract]`), while `PM10`/ROS induces `IL15RA` in ORS (`42311104 [abstract]`). | `E1`/`E2` | `SRC-009`, `SRC-007`, `SRC-008` | `Verified — primary source` | `ISS-001` & `ISS-002` closed; verified against `PMC13237675` & PubMed abstracts. |
| `CLM-009` | L26 | `RAET1L` (`ULBP6`) replicated AA GWAS (`GCST000719` `0.6271`, `GCST004866` `0.5613`), keratinocyte TWAS (`42203178 [abstract]`), lacks `1:1` mouse ortholog. | `E2` | `SRC-023`, `SRC-012`, `SRC-024` | `Verified — primary source` | Verified `0.62706` / `0.56129` in `ot_slc7a11_cs_detail.json` + Ref 12 verbatim. |
| `CLM-010` | L27 | Perifollicular `IL-10+ c-Kit+` MCs decline in LS/NL AA (`PMC4022513`, `n=3` Fig 5D / `n=4` other panels); scRNA-seq diluted by `2.5×` lympho-myeloid expansion (`PMC13237675`). | `E1` | `SRC-010`, `SRC-009` | `Verified — primary source` | Exact match to `PMC13237675` & `PMC4022513`. |
| `CLM-011` | L30 | `113,990` QC cells across `GSE316832` (`30`: `11 HC, 7 NL, 12 LS`, `51,930` cells, median `1,274.5`, `6` paired `NL-LS`) & `GSE212447` (`10`: `4 AA, 6 HC` = `3 C_PB + 3 C_SD`, `62,060` cells, median `6,492.0`); no public beard AA cohort. | `E1`/`E4` | `SRC-016`, `SRC-017`, `SRC-018` | `Verified — raw-data/code reproduction` | `ISS-005` closed; exact raw GEO CSR counts verified. |
| `CLM-012` | L32–34 | Official Verdict `INVALID / QC FAILED` -> `Parked`; Validity Gate (`CXCL9`, `STAT1`, `HLA-A`), `N=1,000` permutation (`p_perm=0.1998–0.7383`), and `GSE212447` Spearman (`median |r| = 0.3319 >= 0.30`; `HPRT1`–`VTCN1` `r=0.6606, p=0.0376`) failed; `GSE316832` `55.49% KRT5+`, `61.22% KRT14+`, `2.75% PTPRC+`, `0` gated `Mast_Cells` (`8` `TPSAB1+`). | `E1` | `SRC-016`, `SRC-017`, `SRC-018` | `Verified — raw-data/code reproduction` | `ISS-006` closed; full failure transparency verified. |
| `CLM-013` | L35 | `KRT35+` dropped `4.71% -> 0.04%` (`HF_Epi_Core`) & `3.04% -> 0.08%` (`All_QC_Cells`); `RAET1L 0.29–0.65%` (`GSE316832`) vs `1.73–3.15%` (`GSE212447`); `ULBP3 0.00–0.65%`; MC `IL10 0.58% vs 0.95%`. | `E1` | `SRC-016`, `SRC-017`, `SRC-018` | `Verified — raw-data/code reproduction` | `ISS-005` closed; same-denominator pairs verified. |
| `CLM-014` | L37 | Exploratory `GSE212447` `HF_Epi_Core` `VTCN1` (`n=4 vs 6`) disclosing `0.39%` AA positivity (`0.12%` in `STAT1==0`), `df=3`/`FDR_epi6=0.1563`/`p_unadj=0.0882`, `fresh p_adj=0.2099`, and `HPRT1` Spearman failure. | `E1` | `SRC-017`, `SRC-018` | `Verified — raw-data/code reproduction` | `ISS-006` & `ISS-011` closed. |
| `CLM-015` | L38 | Exploratory `GSE316832` `VTCN1`: `LS/HC` null (`p_adj=0.7948`), upward `NL/HC` (`+1.2045/+1.3409/+1.4196`), paired `LS-NL` (`HF_Epi_Core FDR_epi6=0.3535`, `STAT1_Zero 0.0536`) + explicit `NL` biological tension. | `E1` | `SRC-016`, `SRC-018` | `Verified — raw-data/code reproduction` | `ISS-006` & `ISS-011` closed. |
| `CLM-016` | L39 | Exploratory `IL15RA` (`GSE316` `NL/HC` `-0.6037` vs `GSE212` `p_adj=0.7277`) & `Delta_polarity` (`-1.7486`/`-1.2869`) disclosing `n=3 vs 2 DC3` (`NL/HC=NaN`), mixed OLS adjustment, and `p > 0.05` components. | `E1` | `SRC-016`, `SRC-017`, `SRC-018` | `Verified — raw-data/code reproduction` | `ISS-006` & `ISS-011` closed. |
| `CLM-017` | L45 | Bulk cohorts `GSE148346`, `GSE80688`, `GSE111061` closed in Round 1. | `E4`/`E1` | `SRC-019` | `Verified — primary source` | Verified in `discovery_ledger.md` L12. |
| `CLM-018` | L48–59 | Stage 1 FFPE (`n=15/15` scalp + `10` NL; `n=12/12` beard; `>= 2` intact `KRT35+` bulbs/block; washout & FFA/mimic rules; `m=3` `BH-FDR < 0.05` family; calibrated MDEs `1.00–1.41 SD`). | `E1`/`E2`/`E4` | `SRC-029`, `SRC-013` | `Verified — internal calculation` | `ISS-007`, `ISS-008`, `ISS-010` closed; MDEs reproduced via $\chi^2$ quadrature. |
| `CLM-019` | L60–69 | Stage 1 half-open 3-state `GO / INDETERMINATE / KILL` decision table (`15% to <60%`, `10% to <30%`, `non-GO` CI scope) with explicit precedence **`KILL > GO > INDETERMINATE`**; Global `KILL` requires ALL 3 branches `A & B & C`. | `E4` | `SRC-029` | `Verified — internal calculation` | **Upgraded (`ISS-008` & `ISS-013` closed):** mutually exclusive, collectively exhaustive partition synchronized across `v1.2` & `pilot_feasibility.py/.json`. |
| `CLM-020` | L71–77, L80–83 | Stage 2 modular human organ culture (`20–28 <= 48` scalp; `16–20 <= 28` beard HFs/donor), **`25 μg/mL` each** `αCD3/αCD28` (`PMC13169153`), `siRNA`/`baricitinib`/`VTCN1-Fc` doses, KD `>= 50%` & `p-STAT1 >= 80%` gates, `PMC13169153`-faithful endpoints vs. `rhIFN-γ` catagen sub-arm, all-3-branch falsification boundaries. | `E1`/`E4` | `SRC-011`, `SRC-024`, `SRC-029` | `Verified — primary source` | **Upgraded (`ISS-009` & `ISS-012` closed):** exact `25 μg/mL` `αCD3/αCD28` verified in `PMC13169153` L357; catagen null verified L607. |
| `CLM-021` | L78 | Batch 2B (`IL-15RA`; `n=6` scalp or `n=4–6` beard) uses `rhIFN-γ (100 IU/mL)` or `PM10` *(proposed pilot dose `50 μg/mL`, to be dose-verified in pilot titration; ORS ROS/`IL15RA` context: Kim M et al. 2026, `PMID 42311104 [abstract]`, varying concentrations)* + `rhIL-15` +/- `anti-CD122`. | `E2`/`E4` | `SRC-008`, `SRC-029` | `Verified — primary source` *(abstract-bounded)* | **Upgraded (`ISS-012` & `ISS-013` closed):** proposed working concentration cleanly separated from `42311104 [abstract]`; donor count aligned with L72. |
| `CLM-022` | L89–90 | IRB/Helsinki, MTA, surgical consent, **BSL-2**, **OSF** pre-registration, public data deposition; permanent exclusions (`PMID 18160967 [abstract]`, `PPB 99.0%`, `mM` chaperones, bulk GEOs). | `E1`/`E2`/`E4` | `SRC-014`, `SRC-025`, `SRC-019` | `Verified — primary source` | **Upgraded (`ISS-010` & `ISS-012` closed):** `[abstract]` tag added to `18160967`. |
| `CLM-023` | L92–94 | SDVAS Alignment: all `8` OA PMC texts archived in `data/papers/` & `citations.json`; `8` paywalled marked `[abstract]`/`Abstract Only`; `A3` completed; `A4` not performed. | `E1`/`E4` | `SRC-001`–`SRC-018`, `SRC-028`, `SRC-029` | `Verified — primary source` | `ISS-003` closed; all 8 local paths verified `True` on disk. |
| `CLM-024` | L98–116 | Section 5 Verified References (`1–17`) + `citations.json`. | `E1`/`E2` | `SRC-028`, `SRC-030`, `SRC-001`–`SRC-017` | `Verified — primary source` | `ISS-002` closed; `check_artifact.py --stage external_proposal` `errors=0`. |
| `CLM-025` | `pilot_feasibility.py` L102–108 | `calibration_note` reports `"Stage 1 MDEs (1.22-1.41 SD across paired/unpaired contrasts at Bonferroni m=3; unpaired 1.25-1.41 SD)"`. | `E4` | `SRC-029` | `Verified — internal calculation` | **Upgraded (`ISS-013` closed):** hardcoded `"1.26-1.44 SD"` replaced with exact dynamic f-strings matching computed JSON & $\chi^2$ quadrature (`1.2235–1.4143 SD`). |

---

## 6. Numerical and Statistical Findings

Every quantitative metric in `v1.2` (`CALC-001`..`CALC-018`) reconciles deterministically against raw 10x GEO data (`GSE316832`, `GSE212447`), `grade_test1_results.json`, workspace database JSONs, and regenerated `pilot_feasibility.json`, and passes independent distinct-route reconstruction (`CSR` parsing, `QR-OLS`, manual Welch/BH, and $\chi^2$-density Gauss–Kronrod quadrature + `brentq`).

### Calculation Verification Log (`CALC-001` .. `CALC-018` — Final `v1.2` State)

| CALC ID | Proposal Claim (`v1.2` Line) | Independently Reconstructed Value (Distinct Route) | Primary Source (`grade_test1_results.json` / `pilot_feasibility.json`) | Final Status |
| :--- | :--- | :--- | :--- | :--- |
| `CALC-001` | `GSE316832`: `30` (`11 HC, 7 NL, 12 LS`), `51,930` QC cells, median `1,274.5`, `6` paired `NL-LS` (L30) | `30` GSMs, `51,930` cells (`CSR`), median `1,274.5`, `6` pairs | Exact match | **Match** |
| `CALC-002` | `GSE316832` fractions: `55.49% KRT5+`, `61.22% KRT14+`, `2.75% PTPRC+`, `0` gated `Mast_Cells`, `8` `TPSAB1+` (L34) | `28,815/51,930 = 55.49%`, `61.22%`, `1,427/51,930 = 2.75%`, `8` `TPSAB1+`, `0` `Mast_Cells` | Exact match | **Match** |
| `CALC-003` | `GSE212447`: `10` (`4 AA, 6 HC` = `3 C_PB + 3 C_SD`), `62,060` QC cells, median `6,492.0`; combined `113,990` (L30) | `62,060` (`CSR` sum), median `6,492.0`, `3 C_PB + 3 C_SD`; combined `51,930 + 62,060 = 113,990` | Exact match (`qc_gse212447`) | **Match** (`ISS-005` **Closed**) |
| `CALC-004` | Validity Gate: `GSE316` `CXCL9 +1.0579 (0.1664)`, `STAT1 +0.3374 (0.1090)`, `HLA-A +0.4537 (0.2007)`; `GSE212` `CXCL9 +2.4025 (0.1362)`, `STAT1 -0.3247 (0.5512)`, `HLA-A +0.2480 (0.4123)` (L32) | Manual Welch on raw GEO CSR pseudobulk identical to 4 d.p. | Identical in `validity_gate` | **Match** |
| `CALC-005` | `p_perm = 0.1998–0.7383`; `GSE212447` Spearman `0.3319 >= 0.30` (`HPRT1`–`VTCN1` `r=0.6606, p=0.0376`) vs. `GSE316832` `0.1860` (L33) | `SEED=42` `0.1998, 0.2837, 0.7383` (`SEED=2026`: `0.1848–0.7113`); Spearman `0.33193` vs `0.18598`; `HPRT1`–`VTCN1` `r=0.66061, p=0.03759` | Exact match | **Match** (`ISS-006` **Closed**) |
| `CALC-006` | `GSE212447` `VTCN1` `AA/HC adj=-1.0140 (0.0018, FDR_epi6=0.0108)`, `STAT1==0 -1.1878 (0.0029, 0.0173)`, `AA vs C_PB -0.8527 (0.0261)`, `0.39%`/`0.12%` AA pos, `df=3` (`FDR_epi6=0.1563`, `p_unadj=0.0882`), `fresh p_adj=0.2099` (L37) | QR-OLS & Welch on raw GEO: all 10 values verified (`0.3898%`, `0.1183%`, `FDR_epi6=0.1563`, `p_adj=0.2099`, `p_unadj=0.0882`) | Exact match | **Match** (`ISS-006` **Closed**) |
| `CALC-007` | `GSE316832` `VTCN1` `LS/HC null adj=-0.1965 (0.7948)`; `NL/HC` `unadj +1.2045 (0.0109)`, `adj +1.3409 (0.0214, FDR_epi6=0.0643)`, `STAT1==0 +1.4196 (0.0077, 0.0461)` (L38) | QR-OLS & Welch on raw GEO exact match | Exact match | **Match** (`ISS-006` **Closed**) |
| `CALC-008` | `GSE316832` paired `LS-NL` (`n=6`): `HF_Epi_Core -1.7366 (p=0.0589, p_w=0.0313, FDR_epi6=0.3535)`; `STAT1_Zero -2.3283 (0.0089, 0.0313, FDR_epi6=0.0536)` (L38) | Paired *t* & Wilcoxon exact (`0.35348`, `0.05359`, `0.03125`) | Exact match | **Match** (`ISS-006` **Closed**) |
| `CALC-009` | `IL15RA`: `GSE316` `NL/HC adj=-0.6037 (0.0099, FDR_epi6=0.0595)`; `GSE212` `AA/HC adj=-0.1422 (0.7277)` (L39) | QR-OLS exact (`-0.6037, 0.0099, 0.0595` & `-0.1422, 0.7277`) | Exact match | **Match** (`ISS-006` **Closed**) |
| `CALC-010` | `Delta_polarity -1.7486` (`GSE316`, `n=3 vs 2 DC3`, `NL/HC=NaN`) & `-1.2869` (`GSE212`), component `p > 0.05` (L39) | `-0.5960 - 1.1527 = -1.7486` (`p=0.0726`/`0.0753`); `-0.1422 - 1.1447 = -1.2869` (`p=0.7277`/`0.0987`) | Exact match | **Match** (`ISS-006` **Closed**) |
| `CALC-011` | `KRT35+`: `4.71% HC -> 0.04% LS` (`HF_Epi_Core`) and `3.04% HC -> 0.08% LS` (`All_QC_Cells`) (L35) | `HF_Epi_Core` (`4.7124%` -> `0.0359%`); `All_QC_Cells` (`3.0391%` -> `0.0825%`) | Exact match | **Match** (`ISS-005` **Closed**) |
| `CALC-012` | `RAET1L` (`0.29–0.65%` `GSE316` vs `1.73–3.15%` `GSE212`), `ULBP3` (`0.00%` `GSE212 AA`–`0.65%` `GSE316 NL`), MC `IL10` (`0.58%` vs `0.95%`) (L35) | `0.2931–0.6477%`, `1.7260–3.1488%`, `0.0000–0.6464%`, `0.5814%` vs `0.9540%` | Exact match | **Match** (`ISS-005` **Closed**) |
| `CALC-013` | `GTEx v10` `3.070/2.880/0.0`; `gnomAD 2.11e-9/1.360`; `RAET1L 0.6271/0.5613`; `PPB 99.0%` (L25–26, L90) | `3.07034/2.87995/0.0`, `2.1066e-9/1.3598`, `0.62706/0.56129`, `99.0%` | Exact match in `tmp_c2b/` | **Match** |
| `CALC-014` | Stage 1 Scalp `LS vs HC` (`n=15/15`) 80% power MDE: `1.06 SD` (`alpha=0.05`) / `1.25 SD` (`alpha_bonf=0.0167`) (L59) | $\chi^2$ quadrature + `brentq`: `1.059800` / `1.245959` (`0.05/3`; `1.245635` at `0.0167`) | `pilot_feasibility.json`: `1.0598` / `1.246` | **Match** (`ISS-007` **Closed**) |
| `CALC-015` | Stage 1 Scalp paired `LS - NL` (`n=10`) 80% power MDE: `1.00 SD` / `1.22 SD` (L59) | $\chi^2$ quadrature + `brentq`: `0.996001` / `1.223470` (`0.05/3`; `1.223050` at `0.0167`) | `pilot_feasibility.json`: `0.996` / `1.2235` | **Match** (`ISS-007` **Closed**) |
| `CALC-016` | Stage 1 Beard `LS vs HC` (`n=12/12`) 80% power MDE: `1.20 SD` / `1.41 SD` (L59) | $\chi^2$ quadrature + `brentq`: `1.196812` / `1.414345` (`0.05/3`; `1.413964` at `0.0167`) | `pilot_feasibility.json`: `1.1968` / `1.4143` | **Match** (`ISS-007` **Closed**) |
| `CALC-017` | Stage 2 paired (`n=6`) 80% power MDE: `1.43 SD` (`alpha=0.05`) / `1.71 SD` (`alpha=0.025`) (L72) | $\chi^2$ quadrature + `brentq`: `1.434545` / `1.705252` | `pilot_feasibility.json`: `1.4345` / `1.7053` | **Match** (`ISS-007`, `ISS-009` **Closed**) |
| `CALC-018` | Stage 2 modular HFs/donor (`2A`: `20`/`28 <= 48`, `2B`: `16 <= 28 <= 48`, `2C`: `16 <= 28 <= 48`; `calibration_note`: `1.22-1.41 SD`, unpaired `1.25-1.41 SD`) (L74–79, JSON L38) | Arithmetic verified (`20/28 <= 48`, `16 <= 28`); `1.2235–1.4143 SD` -> `1.22–1.41 SD`; `1.2460–1.4143 SD` -> `1.25–1.41 SD` | `pilot_feasibility.json`: `feasible=True`, exact `calibration_note` match | **Match** (`ISS-013` **Closed**) |

---

## 7. Methods and Specialist Modules

- **Clinical & Epidemiological (`M1`):** Complete in declared scope (`>= 4 wk` topical / `>= 12 wk` systemic/IL washouts, age `+/- 5` yr & scalp sex matching, acute/subacute vs. chronic stratification, operational FFA/tinea/trichotillomania/syphilis exclusion, accurate trial/formulation wording).
- **Statistical Design & Inference (`M2`):** Complete (`m = 3`/site `BH-FDR < 0.05` family, non-central *t* 80% power MDEs, half-open intervals `15% to <60%` & `10% to <30%`, `non-GO` CI scoping, explicit precedence `KILL > GO > INDETERMINATE`, donor as biological replicate).
- **Molecular, Cellular & Preclinical Biology (`M4`):** Complete (`PDB 4GS7` cis/trans face separation, `sIL-15RA` probe/antibody discrimination, human-only `RAET1L` gate, `VTCN1-Fc` counter-receptor binding caveat, verified `25 μg/mL` `αCD3/αCD28` from `PMC13169153`, proposed `50 μg/mL` `PM10` titration separated from `PMID 42311104 [abstract]`).
- **Bioinformatics & Transcriptomics (`M5`):** Complete (`51,930 + 62,060 = 113,990` CSR reconstruction, same-denominator `KRT35` metrics, full Spearman/null/sparsity disclosure).
- **Laboratory & Experimental Design (`M7`):** Complete (`~30–40%` archive oversampling for `>= 2` intact `KRT35+` bulbs/block, modular Stage 2 tissue yields `20–28 <= 48` scalp / `16–20 <= 28` beard, `n = 6` scalp or `n = 4–6` beard FUE alignment, `>= 50%` KD & `>= 80%` `p-STAT1` QC gates, Months 1–4 / 5–10 timelines).
- **Hypothesis-Generating & Translational Mechanistic Audit (`M9` Mandatory):** Complete under the **Hypothesis Paper Rule** (`INVALID / QC FAILED` computational outcomes honestly quarantined, coherent `GO/INDETERMINATE/KILL` logic, all-3-branch falsifiability).
- **Pre-Launch Operational Human-Review Gates (`A4`, Deferred Until Experimental Execution):** Prior to IRB submission / OSF pre-registration lock, obtain documented review from **(1)** a human board-certified dermatopathologist (`>= 2` `KRT35+` bulb floor, FFA/mimic pathology, antibody/RNAscope specificity), **(2)** a senior hair-follicle organ-culture experimentalist (Batch 2A–2C surgical donor allocations, `PM10` titration dose, siRNA delivery validation), and **(3)** an independent human biostatistician (pre-registered mixed-effects code).

---

## 8. Data and Code Reproducibility

- **Applicability of `A3`:** `A3` is **`Completed`** for the Round 2 scRNA-seq pipeline (`grade_test1.py` -> `grade_test1_results.json` -> `data/test_1/`) and the finalized Stage 4.5 feasibility script (`pilot_feasibility.py` `9AD09469...` -> `pilot_feasibility.json` `77120A3E...`), and **`Not applicable by design`** for proposed prospective Stage 1–2 wet-lab experiments.
- **Deterministic Pipeline Verification:**
  - `check_artifact.py --stage external_proposal --file artifacts/round_2/vtcn1_pilot_proposal.md --round-dir artifacts/round_2` exited `0` (`errors=0`).
  - `pilot_feasibility.json` aligns 1:1 with `pilot_feasibility.py` (`calibration_note`: `"1.22-1.41 SD"`, `"unpaired 1.25-1.41 SD"`; half-open decision partition; `feasible=True`, `dead_zones=0`).

---

## 9. Independent Reconstruction and Adversarial Review

### A. Distinct-Route Computational Reconstruction Summary
- **Raw GEO Matrix & Statistical Pipeline (`independent_verify.py`, `exit 0`):** Re-parsed all 40 `.mtx.gz` files in **CSR** format (`51,930 + 62,060 = 113,990`), reproducing all `QR-OLS`, Welch, paired *t*/Wilcoxon, and manual BH `FDR_epi6` values in `v1.2` Section 2.2.
- **Non-Central *t* Power MDE Pipeline (`stage8_verify.py`, `exit 0`):** Solved 80% power MDEs via conditional normal quadrature over $\chi^2_\nu$ + `brentq`, reproducing `pilot_feasibility.json` to 4 decimal places (`1.0598/1.2460`, `0.9960/1.2235`, `1.1968/1.4143`, `1.4345/1.7053`).
- **Delta Citation Tag & Local Path Re-Audit (`stage8_deep_audit.py` on `v1.2`, `exit 0`):** Verified `8/8` `citations.json` local paths exist on disk (`True`) and `100%` of in-text abstract-only claims carry `[abstract]`.

### B. Adversarial Challenge & Non-`A4` Boundary
1. **Alternative Scientific Explanation (`Model 2 Null`):** Transparently framed inside `v1.2` Section 2.2 (`0.39%` `VTCN1` positivity, `HPRT1` correlation `r = 0.6606`, `GSE316832` `LS/HC` null, `NL/HC` elevation paradox) and cleanly falsifiable via Stage 1's four-compartment segmentation and `< 15%` healthy bulb `KILL` gate.
2. **Same-Model Independence Boundary (`Non-A4`):** Conducted by an AI auditor operating inside the same workspace as `v1.0`–`v1.2`. **This audit pass is strictly NOT `A4`**; real empirical corroboration and qualified human review belong to pre-IRB review and prospective Stage 1/2 execution.

---

## 10. Issue and Discrepancy Register

| ISS ID | Severity | Domain / Benchmark | Target Locator | Exact Defect / Discrepancy & Final Verification Outcome | Disposition | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ISS-001` | `Major` | `C3` / `T10` | `v1.0` L26 -> `v1.2` L26 | Re-attributed *"perifollicular `IL-15+` T cells"* to `Suzuki 2024 (PMID 38581915 [abstract])`; `Lan 2026 (PMC13237675)` scoped to `DC3 IL15` + `CD8T1`. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-002` | `Major` | `C3` / `C8` / `T09` / `T24` | `v1.0` L82–90 -> `v1.2` L98–116 | All `16` Section 5 titles match PubMed / local PDFs verbatim; `PMID 18160967` & closed bulk GEOs added; `citations.json` verified `errors=0`. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-003` | `Major` | `C3` / `T27` / `T13` | `v1.0` L24, L71 -> `v1.2` L24, L92, L112 | `PMC11942993_fulltext.txt` (`326` lines) archived locally; L24 novelty reconciled with `PMC11189182`. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-004` | `Moderate` | `C3` / `T10` / `T11` | `v1.0` L14–15 -> `v1.2` L14–15 | `Shang 2026` *tofacitinib*, trial formulations/`hasResults=False`, `Karat 2025` overall null, `Prasanna 2024` `9/30` disclosed. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-005` | `Major` | `C5` / `M5` / `T01` / `T03` | `v1.0` L30, L34 -> `v1.2` L30, L35 | Counts fixed to exact `51,930`, `62,060`, `113,990`; same-denominator `KRT35` metrics & cohort-stratified dropout rates reported. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-006` | `Major` | `C5` / `C7` / `M2` / `M5` / `T18` / `T30` | `v1.0` L32–38 -> `v1.2` L33, L36–39 | Explicitly discloses `GSE212447` Spearman failure (`0.3319`, `HPRT1` `r=0.6606`), `0.39%`/`0.12%`, `df=3`, `fresh p_adj=0.2099`, `GSE316 LS/HC` null (`0.7948`), paired `FDR_epi6=0.3535`, `NL` paradox, and `n=3 vs 2 DC3` sparsity. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-007` | `Major` | `C4` / `M2` / `M7` / `T18` | `v1.0` L48–62 -> `v1.2` L53–59, L72 | `m=3`/site `BH-FDR < 0.05` family + non-central *t* 80% power MDEs verified via $\chi^2$ quadrature (`1.06/1.25`, `1.00/1.22`, `1.20/1.41`, `1.43/1.71 SD`). | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-008` | `Major` | `C4` / `M7` / `M9` | `v1.0` L50–54 -> `v1.2` L48, L60–69 | 3-state `GO/INDETERMINATE/KILL` table, Global `KILL = A & B & C`, site routing, `>= 2` intact `KRT35+` bulb floor. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-009` | `Major` | `C2` / `C4` / `M4` / `M7` / `M9` | `v1.0` L57–62 -> `v1.2` L71–83 | Modular Stage 2 tissue budgets (`28 <= 48` scalp, `20 <= 28` beard), concentrations, KD/`p-STAT1` gates, `PMC13169153` catagen-null fidelity + `rhIFN-γ` extension, all-3-branch falsification boundaries. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-010` | `Moderate` | `M1` / `M7` / `Mode 6` | `v1.0` L46–69 -> `v1.2` L47–51, L71, L89 | Washouts, matching, stratification, operational FFA/mimic criteria, IRB/MTA/consent/`BSL-2`/OSF/deposition, Months 1–4 / 5–10 timeline. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-011` | `Minor` | `C8` | `v1.0` L7–38 -> `v1.2` L7, L26, L37–39 | Harmonized `IL-15RA`/`IL15RA` notation, `test1_protocol.lock.json` on L7, exploratory `n_case/n_ctrl`. | Resolved in `v1.1`, retained in `v1.2`. | `Closed` |
| `ISS-012` | `Moderate` | `C3` / `M7` / `T11` | `v1.1` L75, L78, L90 -> `v1.2` L75, L78, L90 | **`v1.2` Delta Verified:** L78 decouples `proposed pilot dose 50 μg/mL, to be dose-verified in pilot titration` from `PMID 42311104 [abstract]` (`varying concentrations`); L75 specifies exact **`25 μg/mL` each** for `αCD3/αCD28` (`PMC13169153` L357); L90 adds `[abstract]` to `PMID 18160967`. | Verified completely resolved in `v1.2`. | `Closed` |
| `ISS-013` | `Minor` | `M2` / `C8` | `v1.1` L61–67, L78–79 -> `v1.2` L61–67, L78–79; `pilot_feasibility.py` L61–65, L102–108, L173–190 | **`v1.2` Delta Verified:** Half-open intervals (`15% to <60%`, `10% to <30%`), `non-GO (FDR >= 0.05)` CI scope, and explicit **`KILL > GO > INDETERMINATE`** precedence added across `v1.2` & `pilot_feasibility.py/.json`; L78–79 cohorts aligned (`n=6 scalp [or n=4–6 beard]`); `pilot_feasibility.py` L103–104 dynamic f-strings output exact `1.22-1.41 SD` (unpaired `1.25-1.41 SD`) in `pilot_feasibility.json`. | Verified completely resolved in `v1.2` & feasibility scripts. | `Closed` |

---

## 11. Required Corrections

**None.** All `13` issues logged across `v1.0` and `v1.1` (`ISS-001` through `ISS-013`) are verified **`Closed`**, leaving **zero unresolved `Critical`, `Major`, `Moderate`, or `Minor` defects** across `vtcn1_pilot_proposal.md` (`v1.2`) and `pilot_feasibility.py/.json`.

---

## 12. Future Development Register

*(Optional enhancements only — NOT audit defects and NEVER release blockers.)*
- **FD-001:** Incorporate spatial transcriptomics (`10x Visium HD` or `Xenium` custom HF panel covering `VTCN1`, exon-resolved `IL15RA`, `RAET1L`, `KRT35`, `TPSAB1`, `IL10`) if Stage 1 `GO` passes.
- **FD-002:** Deposit de-identified Stage 1/2 scalp vs. beard bulb-resolved gene/protein measurements into a public repository (`GEO` / `BioImage Archive`) to resolve the public beard AA transcriptomic data void.
- **FD-003:** Measure cleaved soluble `sIL-15RA` protein in Stage 2 conditioned media by ELISA alongside exon-resolved RNAscope.
- **FD-004:** Run empirical multi-center variance calibration once Stage 1 pilot `SD` estimates (`VTCN1` bulb H-score, `TPSAB1+ IL-10+ cells/mm²`) are observed.
- **FD-005:** Add a direct `IL15RA` siRNA/knockdown control arm alongside `anti-CD122` in follow-up Batch 2B work if `rhIL-15` preserves `MHC-I` IP under `CD122` blockade (`Suzuki 2024` orthogonal confirmation).

---

## 13. Limitations, Deviations and Human-Review Gates

### Deviation & Restriction Log (`DEV-001` .. `DEV-003`)

| DEV ID | Scope Affected | Deviation / Restriction | Impact on Audit Assurance |
| :--- | :--- | :--- | :--- |
| `DEV-001` | `SRC-002`, `SRC-003`, `SRC-007`, `SRC-008`, `SRC-012`, `SRC-014` | `6` cited journal articles (+ 2 cohort primary papers `SRC-016`/`SRC-017`) remain behind publisher paywalls (`Abstract Only`). | Audited strictly to PubMed-verified abstract bounds (`A2 — Completed with limitations`); all in-text usages properly tagged `[abstract]`. |
| `DEV-002` | `SRC-006`, `SRC-001` | Unextracted supplementary archives (`PMC11189182` `S1 File` ZIP; `PMC11325239` `Supplement 3`). | Exact `VTCN1` DESeq2 fold change in `E-MTAB-13350` unverified; main-text qualitative downregulation verified (`PMC11189182` L785–787). |
| `DEV-003` | Framework Qualification | Controlled `T01–T30` / `NC1–NC6` benchmark corpus not executed against an external fixture suite (`NC1–NC6` applied qualitatively on `v1.2` in Section 2). | `FRAMEWORK QUALIFICATION` remains strictly `Q0 — Designed / unbenchmarked`. |

- **Pre-Execution Human-Review Gates (`A4` Before IRB / Wet-Lab Initiation):**
  1. Qualified human dermatopathologist sign-off on Stage 1 `>= 2` `KRT35+` anagen VI bulb inclusion, FFA/mimic pathology, and `VTCN1`/`sIL-15RA` probe/antibody specificity.
  2. Qualified hair-follicle organ-culture specialist sign-off on Batch 2A–2C donor allocations, `PM10` pilot titration curve, and `VTCN1` siRNA delivery validation.
  3. Qualified independent biostatistician sign-off on pre-registered mixed-effects models prior to OSF lock.

---

## 14. Final Decision and Stopping Declaration

- **Final Stage 8 Decision:** **`FINAL DOCUMENT VERDICT = PASS at declared level`** | **`M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`**
- **Release & Final Version Freeze:** **APPROVED AND FROZEN FOR EXTERNAL COLLABORATOR RELEASE (`v1.2`, SHA-256 `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`).** All `13` issues logged across `v1.0` and `v1.1` (`ISS-001` through `ISS-013`) are verified **`Closed`**, leaving **zero unresolved `Critical`, `Major`, `Moderate`, or `Minor` defects** within the declared assurance scope (`A0–A1` `Completed`; `A2` `Completed with limitations` per `DEV-001`–`DEV-002`; `A3` `Completed` for computational/power models and `Not applicable by design` for unexecuted wet-lab stages; `A4` `Not performed`).
- **Stopping Declaration:**
  > *"The defined acceptance criteria for this release have been met. No unresolved critical or major defects affecting the declared scope remain. Optional future enhancements are recorded separately and do not prevent release. This version is frozen unless a defined reopening trigger occurs."*
- **Defined Reopening Triggers:** Re-open SDVAS review only if: **(1)** scientific content, sample sizes, endpoints, or reagent concentrations in `v1.2` (`A5539B65...`) are modified after freeze, **(2)** currently paywalled full texts (`DEV-001`, especially `PMID 42311104` or `38581915`) or newly acquired Stage 1/2 empirical data materially alter any rationale claim, or **(3)** qualified human `A4` reviewers identify a material methodological, clinical, or statistical objection prior to IRB/OSF submission.

---

## 15. Audit Manifest and Framework Qualification

- **`FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked`** *(SDVAS v2.2.1 operational specification applied; no formal controlled `Q1–Q3` benchmark corpus run logged for this agent session).*
- **Stage 8 Finalization Timestamp:** `2026-12-17T11:20+02:00`
- **Auditor Identity & Boundaries:** `Engine 5 (sdvas-auditor)`, SDVAS v2.2.1 Stage 8 Final Verification; non-`A4` AI audit pass; zero false-certification assertions; `vtcn1_pilot_proposal.md` (`v1.2`) and `pilot_feasibility.py` left strictly unmodified.
- **Verification Scripts & Deterministic Gates Executed (`exit 0`):**
  - `uv run --offline --with numpy --with scipy --with pandas python ...\scratch\independent_verify.py` (CSR 10x GEO matrix & QR-OLS reconstruction)
  - `uv run --offline --with numpy --with scipy python ...\scratch\stage8_verify.py` ($\chi^2$-density quadrature + `brentq` MDE solver & `tmp_stage45/pubmed_refs.json` title audit)
  - `python ...\scratch\stage8_deep_audit.py` (re-run on `v1.2`: `grade_test1_results.json`, `citations.json` local paths, `[abstract]` tag audit)
  - `python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage external_proposal --file artifacts/round_2/vtcn1_pilot_proposal.md --round-dir artifacts/round_2` (`errors=0`)
  - `python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage sdvas_audit --file artifacts/round_2/vtcn1_pilot_proposal_sdvas_audit.md --round-dir artifacts/round_2` (`errors=0`)
- **Stage 8 Final SHA-256 Manifest:**
  - `artifacts/round_2/vtcn1_pilot_proposal.md` (`v1.2` Frozen): `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`
  - `artifacts/round_2/pilot_feasibility.py`: `9AD0946922F4E1D3039F0FF245C52821B2A011DFB71557D1CD45E7124EEEE9AF`
  - `artifacts/round_2/pilot_feasibility.json`: `77120A3E8ED0BFA91C8CBC81F7C4558B4EBB44D327EE7247BA8C7F98C0E67E0E`
  - `artifacts/round_2/citations.json`: `7E543DDFF307C9788A3B8C514F58EBAF35AF902ACF36B07B2F86F08B8E25C628`
  - `data/papers/PMC11942993_fulltext.txt`: `A7A450A1BD1FA19F24A0A98AA30DA1C834FE55EA55EEF630E52BE168F847A9D3`
  - `artifacts/round_2/grade_test1_results.json`: `C7FA04943A60BFAB17C33FA0B8FB84DD6CAB1D84544D9A1F6590E3CE9763F7E7`
  - `artifacts/round_2/grade_test1.py`: `F64CCD056AC28D2E64CECE7338207EFF276D44DF83D66D4216FDEA8BBC65A07D`
  - `artifacts/round_2/test1_protocol.lock.json`: `1B4031D3B68848E8ACA170791BDF763FDD027EDFF36F03DCC9AB495ADD5C913C`
  - `artifacts/round_2/artifact_4_grade.md`: `17A5BE313EBDD22CC39DFD06455A7767CEEEADD83CB9F2E16591D6E6D6C9806E`
  - `artifacts/round_2/parked_lead.md`: `60C29AB0A7A5625477F592E8AFD069A0721827FA37120978D64829E8F0BAE623`
  - `artifacts/round_2/audit_turn1.md`: `74ADB782A3A7F51D22DF9D2A32E3EC8C9C9CDA6FAF6875E4ADA7BF5E89FAA020`
  - `artifacts/round_1/audit_turn1.md`: `B99E1E16AAF5B0EE4F1A1F392B631C7BF65DF8D6A509D473761742F40E5E975B`
  - `artifacts/round_2/critique_part2.md`: `027FDF009DB917017B81AA19EBC9F3FBDFC68FC11B7EB1882481BCB2F9E9DC92`
  - `artifacts/discovery_ledger.md`: `6E982343E5077BE2655F78CDFDC0AEAE1A7F85B0786B822FC04BDAF5EF2E1310`

---

### SDVAS Audit Self-Check Footer
- Target version, scope, and exact inspected coverage recorded without blanket unverified claims? `Yes`
- `A0–A4` assigned per component without self-awarding `A3` or `A4`, and `Q0–Q3` reported separately? `Yes` *(Note: `A3` is awarded strictly for the independently reconstructed computational scRNA-seq code/data and Stage 4.5 non-central t power math, while prospective Stage 1–2 wet-lab work is `Not applicable by design`, and `A4 = Not performed`)*
- `FINAL DOCUMENT VERDICT` and `M10 INSTRUCTION COMPLIANCE` reported separately and fail-closed? `Yes`
- Zero false-certification wording (`guaranteed accurate`, `scientifically certified`, `fully proven`)? `Yes`
- Any rule skipped or compressed? `None`
