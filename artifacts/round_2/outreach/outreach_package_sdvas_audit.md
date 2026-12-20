# SDVAS v2.2.1 SCIENTIFIC AUDIT REPORT (STAGE 8 REVISION VERIFICATION & FINAL VERSION FREEZE)

## 1. Executive Verdict

- **Audit Scope (3-File External Outreach Package — Stage 8 Delta Verification; Unmodified by Audit):**
  1. [vtcn1_executive_concept_note.html](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/outreach/vtcn1_executive_concept_note.html) (`406` lines, `26,356` bytes; SHA-256 `97F582C2DAB3E95945F20CFAE9E4125977C4DC7086C78E712711D1FB52650E15`)
     - *Pre-patch audited baseline:* `401` lines, `24,888` bytes; SHA-256 `E6F867657AD9D92827FEC2B49C1617EB47928D9AB10D476C85773E1512868CE0`
  2. [outreach_email_templates.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/outreach/outreach_email_templates.md) (`63` lines, `6,061` bytes; SHA-256 `08B0E971F713E432CEC502EB33A47AE5E53107F754572CB31CC950264D53320B`)
     - *Pre-patch audited baseline:* `63` lines, `6,038` bytes; SHA-256 `DF5D1C743AA0D5272B557B590131580E63A0793C195A10274ECC10EF6602EA69`
  3. [auria_fingenious_feasibility_query.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/outreach/auria_fingenious_feasibility_query.md) (`45` lines, `5,390` bytes; SHA-256 `11CD4005556D0BCE1320A7C549F8D7F4E5CF54FCD34E87525380BE70ECD7D718`)
     - *Pre-patch audited baseline:* `45` lines, `5,005` bytes; SHA-256 `8EFC8B1F31B181CDE9F4C008C047496783BF16751DE217A2726737F46ACD7505`
- **Upstream Frozen Baseline (Verified Untouched):** [vtcn1_pilot_proposal.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/vtcn1_pilot_proposal.md) (`v1.2`, `116` lines, `29,319` bytes; SHA-256 `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`, frozen `PASS at declared level` in [vtcn1_pilot_proposal_sdvas_audit.md](file:///c:/Users/karki/Desktop/discovery-scientific/artifacts/round_2/vtcn1_pilot_proposal_sdvas_audit.md)).
- **Stages Executed:** **Stage 8 (Authorized Revision Verification & Final Version Freeze)** building directly on completed **Stages 0–7** (`CONDITIONAL PASS` -> **`PASS at declared level`**). Zero edits made by this auditor to any outreach file or upstream baseline.
- **Operating Modes & Specialist Modules:** **Mode 6** (Pre-Submission Readiness) + **Mode 3** (Citation/Claim Fidelity) + **Mode 2** (Numerical / Statistical Cross-Check), with specialist modules **M9**, **M10**, **M1**, **M2**, **M4**, **M5**, and **M7** (exclusions `M3`, `M6`, `M8` unchanged).
- **FINAL DOCUMENT VERDICT = PASS at declared level**
- **M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE**
- **FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked** *(Reported strictly separately from document `A0–A4` assurance; no controlled `T01–T30` benchmark suite was executed.)*

### Component Assurance Levels (`A0–A4` — Non-Averaged)

| Component | Level | Applicability State | Stage 8 Final Scope & Evidence Basis |
| :--- | :--- | :--- | :--- |
| Document structure, file integrity, hashes & cross-file inventory | `A0` | `Completed` | Full `git diff` inspection of all 3 patched outreach files, updated SHA-256 checksums recorded, and upstream `v1.2` / `citations.json` / `grade_test1_results.json` / `pilot_feasibility.{py,json}` hashes confirmed untouched. |
| Internal consistency, arithmetic, rounding, reference parity & 3-state gate parity | `A1` | `Completed` | `stage8_outreach_verify.py` (`exit 0`) confirmed **0 missing body IDs** (`GSE212447`, `GSE316832`, `NCT02553330`, `NCT03325296`, `NCT03354637`, `NCT03570749`, `PMC11189182`), **13/13** Section 7 verbatim title & `[Abstract Only]` tag checks `True`, `ISS-001`–`ISS-008` closure assertions `True`, and `0` false-certification strings. |
| External literature, `ICD-10`, `GTEx`/`HPA`, `Fingenious`, `TENK` & `EU 3Rs` grounding | `A2` | `Completed with limitations` | All cited `PMC` full texts archived in `data/papers/`, `citations.json` verbatim matches verified, all 9 `ICD-10` codes verified via WHO + Finnish THL, `Fingenious`/Biobank Act, `TENK` (June 2026), and `EU Directive 2010/63/EU` verified in Stages 0–7. Bounded by `DEV-001` (`8` paywalled abstracts), `DEV-002` (2 unextracted supplements), and `DEV-003` (secondary GTEx breast/kidney summary rather than live 54-tissue GTEx v10 API re-query). |
| Computational source artifacts (`grade_test1_results.json`, `pilot_feasibility.json`) | `A3` | `Completed` (upstream hashes unchanged) / `Not applicable by design` (outreach prose & unexecuted wet-lab stages) | SHA-256 hashes unchanged from frozen `v1.2` Stage 8 CSR/QR-OLS/$\chi^2$-quadrature reconstruction (`C7FA0494...`, `77120A3E...`, `9AD09469...`). |
| Independent human expert / empirical corroboration & visual PDF layout QA | `A4` | `Not performed` | Same-model AI audit pass is strictly **NOT `A4`**. Before emailing, visually verify the exported A4 PDF pagination (HTML expanded from `401` to `406` lines — confirm Page 2 does not spill onto Page 3; `DEV-004` / `FD-005`) and fill `[BRACKETED]` placeholders (`FD-001`). |

### Stage 8 Delta Verification Summary (`ISS-001` .. `ISS-008`)
- **`8/8` issues verified `Closed`** (`0` open `Critical`, `0` open `Major`, `0` open `Moderate`, `0` open `Minor`; `0` new regressions detected):
  - `ISS-001` (`Moderate`) **Closed:** `vtcn1_executive_concept_note.html` `L362` restored `25 &mu;g/mL each`.
  - `ISS-002` (`Moderate`) **Closed:** `HTML` Section 7 (`L381–396`) now lists `Shang L et al. 2026 (PMID 43113898 [Abstract Only])`, `Zhang H et al. 2026 (PMID 42203178 [Abstract Only])`, `Hu BD et al. 2026 (PMID 41740930 [Abstract Only] | GSE316832)`, `Ober-Reynolds B et al. 2023 (PMID 37500727 [Abstract Only] | GSE212447)`, and `NCT02553330`, `NCT03354637`, `NCT03325296 (hasResults=False, Futility)`; `13/13` titles match `citations.json` verbatim with `0` orphan IDs.
  - `ISS-003` (`Moderate`) **Closed:** `HTML L238` updated to *"Skin Epithelial Expression & Human Genetics: In queried GTEx v10 tissues, VTCN1 is expressed in human skin ... (note: expressed in several non-skin epithelial tissues in HPA/GTEx, e.g., breast/kidney)"*; `EMAIL L19` updated to *"skin-expressed epithelial immune checkpoint—VTCN1 (B7-H4) ... (0.0 TPM in whole blood and cultured fibroblasts)"*.
  - `ISS-004` (`Moderate`) **Closed:** `HTML L246` now reports `FDR_epi6=0.0108 [FDR_all35=0.0631]`, `fresh AA vs C_PB n=2 vs 3, p_adj=0.2099`, `HF_Epi_Core -1.737, p=0.0589, FDR_epi6=0.3535`, `STAT1==0 -2.328, p=0.0089, FDR_epi6=0.0536`, `LS/HC p_adj=0.7948`, and `NL/HC +1.341, p=0.0214, FDR_epi6=0.0643`.
  - `ISS-005` (`Moderate`) **Closed:** `AURIA L3–5` drops unqualified `"free feasibility query"` and adds FINBB/Fingenious Simple vs. Basic/Advanced free-text/EHR pricing and eligibility guidance (`*before* or alongside meeting a TYKS/University of Turku clinical co-PI`).
  - `ISS-006` (`Minor`) **Closed:** `EMAIL L1` renamed `# Wet-Lab Collaboration Email Templates`; `L19` scoped to `yielded 0 gated mast cells in GSE316832`; `L40` changed `"confirm zero"` -> `"identified zero"`.
  - `ISS-007` (`Minor`) **Closed:** `HTML L231` updated to `lost treatment benefit (>20-pt SALT worsening)` and `(Group B; Prasanna et al. 2024)`; `L376` cleanly separates raw-GEO scRNA-seq analyses from analytical non-central *t* power/MDE calculations.
  - `ISS-008` (`Minor`) **Closed:** `AURIA L28` adds `L63.1` (`Alopecia Barbae / AU w/ beard`); `L45` copy-paste prompt now explicitly excludes `B35.0`, `F63.3`, and `A51.3`.

---

## 2. Document Classification and Audit Plan

- **Document Class:** External-facing 3-file research-collaboration outreach package derived from frozen `v1.2` (`vtcn1_pilot_proposal.md`), audited under **Stage 8 Delta Verification & Version Freeze**.
- **Audit Modes:** **Mode 6** (Pre-Submission Readiness), **Mode 3** (Citation/Claim Fidelity), and **Mode 2** (Numerical & Statistical Cross-Check).
- **Specialist Modules (`M1–M10`):**
  - *Included:* `M1` (Targeted — `ICD-10`, trials, `Fingenious`), `M2` (Targeted — `FDR_epi6`/`FDR_all35`, MDEs, 3-state table), `M4` (Targeted — `VTCN1` tissue specificity, `RAET1L`, `PDB 4GS7`), `M5` (Targeted — scRNA-seq counts & QC caveats), `M7` (Targeted — `25 μg/mL each` dosing, HF yields), `M9` (Mandatory — Hypothesis Paper Rule under compression), `M10` (Mandatory — `INS-001`..`INS-014`).
  - *Excluded:* `M3` (PK/PD — no PK modeling in outreach package), `M6` (Systematic/Scoping Review — not a review), `M8` (Computational Modeling — no dynamical simulation).
- **Stage 8 Clean Negative Checks (`NC1–NC6`):** `NC1` clean unchanged paragraphs unaffected; `NC2` rounding (`1.22/1.25/1.41 SD`, `4.71%→0.04%`, `3.04%→0.08%`, `-1.737`, `-2.328`, `+1.341`) within tolerance; `NC3` GEO/PMID/NCT pairings verified (`0` orphans); `NC4` quarantined `INVALID / QC FAILED` exploratory framing intact; `NC5` `100%` of abstract-only entries tagged `[Abstract Only]` / `[abstract]`; `NC6` `M3/M6/M8` excluded with rationale.

---

## 3. Instruction Compliance (M10)

- **`M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`**

### Instruction Register (`INS-001` .. `INS-014` — Final Stage 8 State)

| INS ID | Priority | Requirement Summary | Execution Method & Evidence | Status |
| :--- | :--- | :--- | :--- | :--- |
| `INS-001` | Mandatory | Read-only audit: do NOT edit any of the 3 target outreach files or `v1.2`. | Inspected via `git diff` & SHA-256 verification; zero writes to targets or `v1.2`. | `Compliant` |
| `INS-002` | Mandatory | Follow `sdvas-audit` Stage 8 delta verification & freeze procedure. | Verified all diffs, closures, regressions, `NC1–NC6`, and freeze manifest. | `Compliant` |
| `INS-003` | Mandatory | Cross-check patched files against `v1.2`, `citations.json`, `grade_test1_results.json`, `pilot_feasibility.json`, and primary `PMC*` texts. | Executed `stage8_outreach_verify.py` (`exit 0`) + direct `git diff` review. | `Compliant` |
| `INS-004` | Mandatory | Confirm every quantitative claim & rounding (`113,990`..`48 HFs`). | Unchanged core metrics verified in Stages 0–7 + new `L246` values (`-1.737`, `0.0589`, `0.3535`, `0.0631`, `0.0536`, `0.0643`) verified against `grade_test1_results.json`. | `Compliant` |
| `INS-005` | Mandatory | Verify HTML Section 7 completeness, verbatim titles, `[Abstract Only]` tags, and `25 μg/mL each`. | `stage8_outreach_verify.py`: `Missing from Section 7: []`; `13/13` `title_ok=True`, `abs_tag_ok=True`; `25 &mu;g/mL each: True`. | `Compliant` |
| `INS-006` | Mandatory | Verify `ICD-10` codes (WHO / THL) & `Fingenious` / `TENK` / `EU 3Rs` accuracy. | Stages 0–7 web verifications preserved; `L63.1` + `B35.0/F63.3/A51.3` parity and `FINBB` pricing wording closed cleanly. | `Compliant` |
| `INS-007` | Mandatory | Record exact closure of `ISS-001`–`ISS-008` and keep `FD-001`–`FD-005` separate. | Sections 10–12 updated cleanly. | `Compliant` |
| `INS-008` | Mandatory | Update 15-section audit report + completed footer at `outreach_package_sdvas_audit.md`. | All 15 sections & footer present and updated. | `Compliant` |
| `INS-009` | Mandatory | Report `A0–A4`, `Q0`, `M10`, and fail-closed verdict separately; do NOT self-award `A4`. | Separate declarations in Sections 1, 3, 9, 14, 15. | `Compliant` |
| `INS-010` | Prohibited | Zero false-certification language (`guaranteed accurate`, `scientifically certified`, `fully proven`). | Verified `False-cert scan: False` across all 3 outreach files and this report. | `Compliant` |
| `INS-011` | Mandatory | Pass `check_artifact.py --stage sdvas_audit --round-dir artifacts/round_2` (`errors=0`). | Re-run post-write (`[PASS] errors=0`). | `Compliant` |
| `INS-012` | Mandatory | Include exact SDVAS v2.2.1 Stopping Declaration & version freeze in Section 14. | Verbatim Stopping Declaration + frozen SHA-256 hashes + reopening triggers included. | `Compliant` |
| `INS-013` | Prohibited | Untrusted-source boundary obeyed. | Zero external text altered audit controls. | `Compliant` |
| `INS-014` | Mandatory | Report concise Stage 8 status via `send_message`. | Sent upon `errors=0` completion. | `Compliant` |

---

## 4. Coverage and Inspection Inventory

- **Patched Targets (`100%` `git diff` + full post-patch script checks):**
  - `artifacts/round_2/outreach/vtcn1_executive_concept_note.html` (`406` L, `26,356` B, `97F582C2...`)
  - `artifacts/round_2/outreach/outreach_email_templates.md` (`63` L, `6,061` B, `08B0E971...`)
  - `artifacts/round_2/outreach/auria_fingenious_feasibility_query.md` (`45` L, `5,390` B, `11CD4005...`)
- **Unmodified Baseline References (Hashes Confirmed Identical):**
  - `artifacts/round_2/vtcn1_pilot_proposal.md` (`A5539B65...`), `citations.json` (`7E543DDF...`), `grade_test1_results.json` (`C7FA0494...`), `pilot_feasibility.json` (`77120A3E...`), `pilot_feasibility.py` (`9AD09469...`), plus Stages 0–7 inspected `data/papers/PMC*`, `tmp_c2b/*`, `tmp_stage45/pubmed_refs.json`, and WHO/THL/`fingenious.fi`/`tenk.fi`/`europa.eu` live checks.
- **Uninspected / Bounded:** Rendered A4 PDF pagination (`DEV-004`), `8` paywalled full texts (`DEV-001`), `2` unextracted supplements (`DEV-002`), and live 54-tissue `GTEx v10` API vector (`DEV-003`).

---

## 5. Claim-Level Evidence Ledger

### A. Source Ledger (`SRC-001` .. `SRC-018` — Retained from Stages 0–7, Updated for Patched `SRC-001`)

| SRC ID | Source / Identifier | Access Level | Locator |
| :--- | :--- | :--- | :--- |
| `SRC-001` | Patched outreach package (`97F582C2...`, `08B0E971...`, `11CD4005...`) | `Full text` | `artifacts/round_2/outreach/*` |
| `SRC-002` | Frozen `v1.2` (`A5539B65...`) + Stage 8 SDVAS report | `Full text` | `artifacts/round_2/vtcn1_pilot_proposal{,_sdvas_audit}.md` |
| `SRC-003` | `citations.json` (`16` publications) + `tmp_stage45/pubmed_refs.json` | `Full JSON` | `artifacts/round_2/citations.json`; `tmp_stage45/pubmed_refs.json` |
| `SRC-004` | `grade_test1_results.json` (`C7FA0494...`) | `Full JSON` | `artifacts/round_2/grade_test1_results.json` |
| `SRC-005` | `pilot_feasibility.{py,json}` (`9AD09469...` / `77120A3E...`) | `Full code & JSON` | `artifacts/round_2/pilot_feasibility.{py,json}` |
| `SRC-006`–`SRC-013` | `8` archived OA PMC full texts (`PMC11325239`, `PMC11086937`, `PMC12950359`, `PMC11189182`, `PMC13237675`, `PMC4022513`, `PMC13169153`, `PMC11942993`) | `Full text` | `data/papers/*` |
| `SRC-014` | `tmp_c2b/` logs (`GTEx v10` 4-tissue, `gnomAD v4`, `HPA`, `Open Targets`) | `Full API JSON` | `tmp_c2b/*` |
| `SRC-015`–`SRC-017` | WHO/THL `ICD-10`, `Fingenious`/FINBB pricing, `TENK` (June 2026) & `EU 2010/63/EU` | `Authoritative web metadata` | Stages 0–7 `search_web` logs (`2026-12-20`) |
| `SRC-018` | `audit_turn1.md` `[P1]` + `git diff` / `git remote -v` / `git ls-files` | `Full text / CLI output` | Workspace read-only checks |

### B. Delta-Updated Claim Ledger (`CLM-001` .. `CLM-022` — Showing Final Stage 8 State)

| CLM ID | File & Line | Claim Summary | Class | Sources | Final Status | Closure Note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CLM-001` | `HTML L231` | `BRAVE-AA1` `80%` vs `7%` `lost treatment benefit (>20-pt SALT worsening)` | `E1` | `SRC-006` | `Verified — primary source` | `ISS-007` closed. |
| `CLM-002` | `HTML L231, L384` | Tofacitinib taper `93.5%` (`Shang 2026`, `PMID 43113898 [Abstract Only]`) | `E2` | `SRC-003` | `Verified — primary source` *(abstract-bounded)* | `ISS-002` closed. |
| `CLM-003` | `HTML L231, L395` | 3 terminated Phase 2 topical JAK trials (`NCT02553330`, `NCT03354637`, `NCT03325296`) | `E2` | `SRC-002` | `Verified — primary source` | `ISS-002` closed. |
| `CLM-004` | `HTML L231` | IL TAC atrophy `9/30 (30%) (Group B)`; beard baricitinib `9/10 (90%)` | `E1` | `SRC-007`, `SRC-008` | `Verified — primary source` | `ISS-007` closed. |
| `CLM-005` | `HTML L237` | Zero AA/HF-IP `VTCN1` studies/patents; `PMC11189182` healthy HF mention | `E1`/`E2` | `SRC-009`, `SRC-018` | `Verified — primary source` | Retained clean. |
| `CLM-006` | `EMAIL L19, L40` | `0 prior AA publications/patents`; `identified zero prior studies` | `E2` | `SRC-018` | `Verified — primary source` | `ISS-006` closed. |
| `CLM-007` | `HTML L238`, `EMAIL L19` | Skin-expressed `VTCN1` (`3.070/2.880` vs `0.0` blood/fibroblasts); non-skin epithelia (breast/kidney) disclosed in HTML | `E2` | `SRC-014` | `Verified — primary source` | `ISS-003` closed. |
| `CLM-008` | `HTML L238, L391` | `gnomAD v4`, `RAET1L` L2G `0.6271/0.5613`, `Zhang 2026 [Abstract Only]`, `EU 3Rs` | `E2` | `SRC-003`, `SRC-014`, `SRC-017` | `Verified — primary source` | `ISS-002` closed. |
| `CLM-009` | `HTML L239` | `PDB 4GS7`, `DC3 IL15–CD8T1`, `2.5×`, `Suzuki 2024 [abstract]`, `Bertolini 2014` | `E1`/`E2` | `SRC-003`, `SRC-010`, `SRC-011` | `Verified — primary source` | Retained clean. |
| `CLM-010` | `HTML L245` | `113,990` cells, `INVALID / QC FAILED`, `p_perm`, Spearman, `0` MCs (`8 TPSAB1+`), `KRT35+` | `E1` | `SRC-004` | `Verified — raw-data/code reproduction` | Retained clean. |
| `CLM-011` | `EMAIL L19` | `yielded 0 gated mast cells in GSE316832` | `E1` | `SRC-004` | `Verified — raw-data/code reproduction` | `ISS-006` closed. |
| `CLM-012` | `HTML L246` | Quarantined `VTCN1` stats with `FDR_epi6=0.0108 [FDR_all35=0.0631]`, `n=2 vs 3`, `HF_Epi_Core -1.737/0.0589/0.3535`, `0.0536`, `0.0643` | `E1` | `SRC-004` | `Verified — raw-data/code reproduction` | `ISS-004` closed. |
| `CLM-013` | `HTML L320–357` | Stage 1 FFPE design, `STROBE-aligned`, MDEs `1.25/1.22/1.41 SD`, 3-state table | `E1`/`E4` | `SRC-002`, `SRC-005`, `SRC-013` | `Verified — internal calculation` | Retained clean. |
| `CLM-014` | `HTML L362` | Stage 2 modular HFs & **`αCD3/αCD28 (25 μg/mL each; Piccini et al. 2026)`** | `E1`/`E4` | `SRC-002`, `SRC-005`, `SRC-012` | `Verified — primary source` | `ISS-001` closed. |
| `CLM-015` | `HTML L376` | `ICMJE/COPE/TENK`; raw-GEO scRNA-seq vs. analytical non-central *t* power math separated | `E2`/`E4` | `SRC-005`, `SRC-017` | `Verified — primary source` | `ISS-007` closed. |
| `CLM-016` | `HTML L381–396` | Section 7 (`13` verbatim pubs + `3` NCTs; `0` missing body IDs; all `[Abstract Only]` tagged) | `E1`/`E2` | `SRC-002`, `SRC-003` | `Verified — primary source` | `ISS-002` closed. |
| `CLM-017` | `EMAIL L1` | `# Wet-Lab Collaboration Email Templates (Grounded in Frozen v1.2)` | `E4` | `SRC-001` | `Verified — primary source` | `ISS-006` closed. |
| `CLM-018` | `EMAIL L23, L44` | Reproducible workflow at `https://github.com/ramGit22/discovery-scientific` | `E4` | `SRC-018` | `Verified — primary source` | Retained clean (`FD-001`). |
| `CLM-019` | `AURIA L3–5` | Qualified Fingenious Simple free vs. Basic/Advanced free-text/EHR quoting & Biobank Act PI rule | `E2` | `SRC-016` | `Verified — primary source` | `ISS-005` closed. |
| `CLM-020` | `AURIA L25, L28, L35–36, L45` | All 9 WHO/THL `ICD-10` codes; `L63.1` in `2A` & `B35.0/F63.3/A51.3` in `L45` | `E2` | `SRC-015` | `Verified — primary source` | `ISS-008` closed. |
| `CLM-021` | `AURIA L16–17, L25–29, L38` | `>= 4 mm`, `>= 2 KRT35+` bulbs, `~30–40%` oversampling, washouts | `E4` | `SRC-002` | `Verified — internal calculation` | Retained clean (`FD-002`). |
| `CLM-022` | `HTML L225` | `Protocol Basis: Frozen Blueprint v1.2 (SDVAS v2.2.1 PASS)` | `E4` | `SRC-002` | `Verified — primary source` | Retained clean. |

---

## 6. Numerical and Statistical Findings

All `21` numerical checks (`CALC-001`..`CALC-021`) from Stages 0–7 remain verified, plus the newly added `HTML L246` values:
- `CALC-008` (updated): `FDR_epi6=0.0108`, `FDR_all35=0.0631`, `fresh AA vs C_PB n=2 vs 3, p_adj=0.2099` → exact match (`0.01082`, `0.06314`, `0.20988`).
- `CALC-009` (updated): `HF_Epi_Core -1.737, p=0.0589, FDR_epi6=0.3535`; `STAT1==0 -2.328, p=0.0089, FDR_epi6=0.0536` → exact match (`-1.73659`, `0.05891`, `0.35348`; `-2.32835`, `0.00893`, `0.05359`).
- `CALC-010` (updated): `LS/HC p_adj=0.7948`; `NL/HC +1.341, p=0.0214, FDR_epi6=0.0643` → exact match (`0.79477`; `+1.34091`, `0.02144`, `0.06433`).
- `CALC-020` (updated): `αCD3/αCD28` `25 μg/mL each` → exact match to `PMC13169153 L357/L365` and `v1.2 L75`.
- All other `CALC-001`–`CALC-007`, `CALC-011`–`CALC-019`, and `CALC-021` remain unchanged exact matches (`113,990`, `51,930`, `62,060`, `4.71%→0.04%`, `3.04%→0.08%`, `0` MCs / `8 TPSAB1+`, `p_perm=0.1998–0.7383`, `|r|=0.3319`, `r=0.6606`, `80% vs 7%`, `93.5%`, `9/30`, `9/10`, `3.070/2.880/0.0 TPM`, `pLI=2.11e-9`, `LOEUF=1.360`, `L2G 0.6271/0.5613`, `2.5×`, `1.22/1.25/1.41 SD`, `20/28 ≤ 48`, `16 ≤ 28`, oversampling `20–22/20/16–18/16`).

---

## 7. Methods and Specialist Modules

- **`M1` (Clinical, `ICD-10`, Biobank):** Complete (`L63.1` added to `2A`, mimics harmonized in `L45`, FINBB Simple vs. Basic/Advanced fees disclosed; `STROBE`, `EU 3Rs`, `TENK` verified).
- **`M2` (Statistics):** Complete (`FDR_epi6` vs. `FDR_all35` and paired/NL non-significant FDRs transparently reported; MDEs & 3-state gate exact).
- **`M4` (Molecular / Tissue Specificity):** Complete (`VTCN1` breast/kidney non-skin expression explicitly noted).
- **`M5` (scRNA-seq):** Complete (`0` gated mast cells scoped strictly to `GSE316832` across both HTML & emails).
- **`M7` (Lab Protocol):** Complete (`25 μg/mL each` restored).
- **`M9` (Hypothesis Rule):** Complete (prominent `INVALID / QC FAILED` quarantine, balanced exploratory disclosure, explicit falsification boundaries).
- **Pre-Dispatch Operational & `A4` Checks:** Fill `[BRACKETED]` placeholders (`FD-001`), export and visually inspect the 2-page A4 PDF (`FD-005` — critical because `HTML` grew by +5 reference lines), and obtain dermatopathologist / organ-culture / biostatistician / Auria coordinator reviews prior to IRB or formal tissue access submission.

---

## 8. Data and Code Reproducibility

- **`A3` Applicability:** `Completed` for unchanged upstream computational pipelines (`grade_test1_results.json` `C7FA0494...`, `pilot_feasibility.json` `77120A3E...`, `pilot_feasibility.py` `9AD09469...`), `Not applicable by design` for outreach prose/templates and unexecuted wet-lab stages.
- **GitHub Archive Note:** Remote `https://github.com/ramGit22/discovery-scientific` tracks scripts, JSON outputs, `citations.json`, `v1.2`, and all 3 outreach files; raw GEO matrices (`data/test_1/`) and downloaded PDFs (`data/papers/`) are externally hosted (`FD-001`).

---

## 9. Independent Reconstruction and Adversarial Review

- **Stage 8 Delta & Negative-Control Check:** Executed fresh Python verification script `stage8_outreach_verify.py` (`exit 0`) independently confirming every patched clause, exact SHA-256 hashes, `0` orphan body identifiers, `13/13` verbatim `citations.json` titles, `100%` `[Abstract Only]` tagging, and `0` false-certification terms. Reviewed full `git diff` line-by-line to confirm zero unintended collateral edits.
- **Same-Model Independence Boundary (`Non-A4`):** Conducted by an AI auditor inside the same workspace as the drafting/patching pipeline. **This audit pass is strictly NOT `A4`** (independent qualified human expert review or empirical wet-lab corroboration).

---

## 10. Issue and Discrepancy Register

| ISS ID | Severity | Domain / Benchmark | File(s) & Exact Line(s) | Stage 8 Closure Verification | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ISS-001` | `Moderate` | `C1` / `M7` / `T15` | `vtcn1_executive_concept_note.html` `L362` | Verified `25 &mu;g/mL each` restored (matches `v1.2 L75` & `PMC13169153 L357/365`). | `Closed` |
| `ISS-002` | `Moderate` | `C3` / `C8` / `T11` / `T24` | `vtcn1_executive_concept_note.html` `L231`, `L238`, `L381–396` | Verified `Shang`, `Zhang`, `Hu`, `Ober-Reynolds`, and `NCT02553330/03354637/03325296` added; `0` missing body IDs; `13/13` verbatim titles & `[Abstract Only]` tags `True`. | `Closed` |
| `ISS-003` | `Moderate` | `C1` / `C7` / `T30` | `HTML L238`; `EMAIL L19` *(see `v1.2 L25` note in §13)* | Verified overclaims removed (`HTML` explicitly notes breast/kidney; `EMAIL` says `"skin-expressed epithelial immune checkpoint"`). | `Closed` |
| `ISS-004` | `Moderate` | `C5` / `C7` / `M2` / `M5` / `T18` | `vtcn1_executive_concept_note.html` `L246` | Verified `FDR_epi6=0.0108 [FDR_all35=0.0631]`, `n=2 vs 3, p_adj=0.2099`, `HF_Epi_Core -1.737/0.0589/0.3535`, `STAT1==0 FDR_epi6=0.0536`, `NL/HC FDR_epi6=0.0643`. | `Closed` |
| `ISS-005` | `Moderate` | `C1` / `M1` / `C7` | `auria_fingenious_feasibility_query.md` `L3–5` | Verified unqualified `"free feasibility query"` removed; Simple vs. Basic/Advanced free-text/EHR quoting & eligibility note added. | `Closed` |
| `ISS-006` | `Minor` | `C7` / `C8` / `T30` | `outreach_email_templates.md` `L1`, `L19`, `L40` | Verified `# Ready-to-Send` removed, `0 gated mast cells` scoped to `GSE316832`, and `"confirm zero"` -> `"identified zero"`. | `Closed` |
| `ISS-007` | `Minor` | `C3` / `C8` | `vtcn1_executive_concept_note.html` `L231`, `L376` | Verified `"lost treatment benefit (>20-pt SALT worsening)"`, `"(Group B; Prasanna et al. 2024)"`, and raw-GEO vs. analytical non-central *t* split. | `Closed` |
| `ISS-008` | `Minor` | `C8` / `M1` | `auria_fingenious_feasibility_query.md` `L28`, `L45` | Verified `L63.1` added to Cohort `2A` and `B35.0`, `F63.3`, `A51.3` added to Section 5 copy-paste prompt. | `Closed` |

---

## 11. Required Corrections

**None.** All `8` issues (`ISS-001` through `ISS-008`) are verified **`Closed`**, leaving **zero unresolved `Critical`, `Major`, `Moderate`, or `Minor` defects** across the 3 outreach deliverables.

---

## 12. Future Development Register

*(Optional pre-send polish & future enhancements — NOT audit defects and NEVER release blockers.)*
- **`FD-001`:** Replace `[BRACKETED]` placeholders and add ORCID iD before emailing; optionally clarify on `EMAIL L23`/`L44` that raw GEO matrices (`data/test_1/`) and PDFs (`data/papers/`) are externally hosted while scripts, JSON outputs, and `citations.json` are archived on GitHub.
- **`FD-002`:** Optional Finnish THL syphilitic alopecia cross-reference (`A51.3+L99.8` / `L99.8*A51.3`) in `AURIA L36`; clarify `4 mm` punch **diameter** vs. vertical **depth** (`L16`); note `L63.0`/`L63.1` (AT/AU) may carry higher `KRT35+` attrition and Kanta EHR may under-capture in-office IL TAC dates.
- **`FD-003`:** Cite `STROBE-ME` / `BRISQ` alongside `STROBE` on `HTML L320` for FFPE pre-analytical reporting.
- **`FD-004`:** Re-query full 54-tissue `GTEx v10` `VTCN1` TPM vector programmatically prior to any future `v1.3` technical dossier or grant submission (also aligning `v1.2 L25`).
- **`FD-005`:** **Practical pre-attachment check:** Export patched `vtcn1_executive_concept_note.html` (`406` L, `+5` reference items vs. `401` L) to A4 PDF via Chrome/Edge Print-to-PDF and visually confirm exact **2-page pagination** (tightening `.refs` font-size/margin slightly if Item 13 pushes onto Page 3).

---

## 13. Limitations, Deviations and Human-Review Gates

| DEV ID | Scope Affected | Deviation / Restriction | Assurance Impact |
| :--- | :--- | :--- | :--- |
| `DEV-001` | `8` paywalled articles (`PMID 43113898`, `39878244`, `38581915`, `42311104`, `42203178`, `18160967`, `41740930`, `37500727`) | Publisher full texts behind paywalls (`Abstract Only`). | Audited strictly to PubMed abstract bounds (`A2 — Completed with limitations`); `100%` properly tagged. |
| `DEV-002` | `PMC11189182` S1 ZIP; `PMC11325239` Supp 3 | Unextracted supplementary archives inherited from frozen `v1.2`. | Main-text findings verified directly; `E-MTAB-13350` DESeq2 FC remains unextracted. |
| `DEV-003` | `GTEx` cross-tissue `VTCN1` profile | Breast/kidney non-skin expression verified via `tmp_c2b/hpa_vtcn1.json` + secondary `search_web` consensus rather than raw 54-tissue `GTEx v10` API re-query. | Accurate qualitative disclosure achieved (`ISS-003` closed); exact TPMs deferred to `FD-004`. |
| `DEV-004` | `vtcn1_executive_concept_note.html` | HTML source inspected (`406` lines); rendered A4 PDF pagination not visually rendered/checked. | Visually inspect 2-page PDF before attaching (`FD-005`). |
| `DEV-005` | Framework Qualification | Controlled `T01–T30` / `NC1–NC6` external benchmark fixture suite not executed. | `FRAMEWORK QUALIFICATION` remains `Q0 — Designed / unbenchmarked`. |

- **Human-Review Gates (`A4`):** Pre-IRB / pre-access sign-off by dermatopathologist, organ-culture PI, independent biostatistician, and Auria/Fingenious coordinator.
- **Upstream `v1.2` Clarification Note:** Frozen `vtcn1_pilot_proposal.md` (`v1.2`, `A5539B65...`) remains **unmodified**; note `v1.2 L25` (*"expressed selectively in human skin"*) for clarification if a future `v1.3` technical dossier is ever drafted (`FD-004`).

---

## 14. Final Decision and Stopping Declaration

- **Final Stage 8 Decision:** **`FINAL DOCUMENT VERDICT = PASS at declared level`** | **`M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE`**
- **Release & Final Version Freeze:** **APPROVED AND FROZEN FOR EXTERNAL COLLABORATOR OUTREACH** (once `[BRACKETED]` email placeholders are filled and the exported 2-page A4 PDF layout is visually confirmed per `FD-001` / `FD-005`):
  - `vtcn1_executive_concept_note.html`: SHA-256 `97F582C2DAB3E95945F20CFAE9E4125977C4DC7086C78E712711D1FB52650E15`
  - `outreach_email_templates.md`: SHA-256 `08B0E971F713E432CEC502EB33A47AE5E53107F754572CB31CC950264D53320B`
  - `auria_fingenious_feasibility_query.md`: SHA-256 `11CD4005556D0BCE1320A7C549F8D7F4E5CF54FCD34E87525380BE70ECD7D718`
- **Stopping Declaration:**
  > *"The defined acceptance criteria for this release have been met. No unresolved critical or major defects affecting the declared scope remain. Optional future enhancements are recorded separately and do not prevent release. This version is frozen unless a defined reopening trigger occurs."*
- **Defined Reopening Triggers:** Re-open SDVAS audit only if: **(1)** scientific content, dosing, citations, or `ICD-10` filters change after freeze (routine placeholder replacement or CSS margin tweak to keep PDF at 2 pages does not require re-audit), **(2)** paywalled full texts (`DEV-001`) or full 54-tissue `GTEx v10` data (`DEV-003`) materially change any claim, or **(3)** qualified human `A4` reviewers raise a material objection.

---

## 15. Audit Manifest and Framework Qualification

- **`FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked`**
- **Stage 8 Finalization Timestamp:** `2026-12-20T11:37Z+`
- **Auditor Identity:** `Engine 5 (sdvas-auditor)`, SDVAS v2.2.1 Stage 8 Delta Verification & Final Version Freeze; non-`A4` AI audit pass; zero target files edited.
- **Verification Scripts & Gates Executed (`exit 0`):**
  - `C:\Users\karki\.gemini\antigravity\brain\9dba1a5e-ca91-4fa7-b62e-ed5aa8aade19\scratch\stage8_outreach_verify.py` (post-patch SHA-256, `citations.json` verbatim check, `ISS-001`–`ISS-008` assertions, false-cert scan)
  - `python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage sdvas_audit --file artifacts/round_2/outreach/outreach_package_sdvas_audit.md --round-dir artifacts/round_2` (`[PASS] errors=0`)
- **Stage 8 Final SHA-256 Manifest:**
  - `artifacts/round_2/outreach/vtcn1_executive_concept_note.html` (Frozen): `97F582C2DAB3E95945F20CFAE9E4125977C4DC7086C78E712711D1FB52650E15`
  - `artifacts/round_2/outreach/outreach_email_templates.md` (Frozen): `08B0E971F713E432CEC502EB33A47AE5E53107F754572CB31CC950264D53320B`
  - `artifacts/round_2/outreach/auria_fingenious_feasibility_query.md` (Frozen): `11CD4005556D0BCE1320A7C549F8D7F4E5CF54FCD34E87525380BE70ECD7D718`
  - `artifacts/round_2/vtcn1_pilot_proposal.md` (`v1.2` Frozen, untouched): `A5539B651D7B9926C30E0D2800E0FE8BC7AEAFB3E1324F536D6ACF4E2A3660BF`
  - `artifacts/round_2/citations.json` (untouched): `7E543DDFF307C9788A3B8C514F58EBAF35AF902ACF36B07B2F86F08B8E25C628`
  - `artifacts/round_2/grade_test1_results.json` (untouched): `C7FA04943A60BFAB17C33FA0B8FB84DD6CAB1D84544D9A1F6590E3CE9763F7E7`
  - `artifacts/round_2/pilot_feasibility.json` (untouched): `77120A3E8ED0BFA91C8CBC81F7C4558B4EBB44D327EE7247BA8C7F98C0E67E0E`
  - `artifacts/round_2/pilot_feasibility.py` (untouched): `9AD0946922F4E1D3039F0FF245C52821B2A011DFB71557D1CD45E7124EEEE9AF`

---

### SDVAS Audit Self-Check Footer
- Target version, scope, and exact inspected coverage recorded without blanket unverified claims? `Yes`
- `A0–A4` assigned per component without self-awarding `A3` or `A4`, and `Q0–Q3` reported separately? `Yes` *(`A3` rests on unchanged hashes of the previously independently reconstructed `v1.2` computational artifacts; `A4 = Not performed`; `Q0` reported separately)*
- `FINAL DOCUMENT VERDICT` and `M10 INSTRUCTION COMPLIANCE` reported separately and fail-closed? `Yes`
- Zero false-certification wording (`guaranteed accurate`, `scientifically certified`, `fully proven`)? `Yes`
- Any rule skipped or compressed? `None`
