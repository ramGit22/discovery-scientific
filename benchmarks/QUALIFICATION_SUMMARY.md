# Framework Qualification Report (`T01–T30` & `NC1–NC6`)

- **Deterministic Gate & Sidecar Qualification:** `Q2 — Benchmark-tested (deterministic gate & sidecar layer)`
- **LLM Retrospective Discovery Recall Qualification:** `Q0 — Unbenchmarked (execute benchmarks/run_t0_case.py across historical T0 cases to qualify LLM recall)`
- **Sensitivity (`T01–T30`):** `30/30` (`100.0%`, False-Pass Rate `0.0%`)
- **Specificity (`NC1–NC6`):** `6/6` (`100.0%`, False-Positive Rate `0.0%`)

## Positive Defect Detection (`T01–T30`)

| ID | Seeded Defect Class | Expected Error Code | Status |
| :--- | :--- | :--- | :--- |
| `T01` | Internal N / cell-count drift vs JSON manifest | `A4_JSON_CELL_COUNT_MISMATCH` | PASS (Caught) |
| `T02` | External proposal cohort cell-count drift | `EXT_JSON_CELL_COUNT_MISMATCH` | PASS (Caught) |
| `T03` | Omitted disqualifying QC / denominator caveat in proposal | `EXT_OMITTED_QC_CAVEAT` | PASS (Caught) |
| `T04` | Infeasible single-donor surgical follicle budget | `EXT_INFEASIBLE_TISSUE_BUDGET` | PASS (Caught) |
| `T05` | Missing statistical power / MDE calibration in pilot | `EXT_NO_POWER_MDE` | PASS (Caught) |
| `T06` | Binary p-value kill rule missing INDETERMINATE state | `EXT_INCOMPLETE_DECISION_PARTITION` | PASS (Caught) |
| `T07` | Duplicate [S#] source ID in Artifact 1 manifest | `A1_MANIFEST_DUPLICATE_ID` | PASS (Caught) |
| `T08` | Verified Match claimed without clickable live URL | `AUD_MISSING_URL` | PASS (Caught) |
| `T09` | Paraphrased / mismatched reference title vs citations.json | `EXT_TITLE_MISMATCH` | PASS (Caught) |
| `T10` | Ellipsis-truncated bibliography title | `EXT_TRUNCATED_TITLE` | PASS (Caught) |
| `T11` | Turn 1 UNVERIFIED paywalled citation leaked into Turn 2 support | `VP1_UNVERIFIED_LEAK` | PASS (Caught) |
| `T12` | Retrospective T0 post-cutoff publication leak | `CUTOFF_T0_LEAK` | PASS (Caught) |
| `T13` | False claim of local full-text archive for unarchived paper | `EXT_UNARCHIVED_LOCAL_CLAIM` | PASS (Caught) |
| `T14` | Abstract-only evidence exceeding Dimension 1 full-text score cap | `VP2_DIM1_CAP` | PASS (Caught) |
| `T15` | Verbal Bridge B metaphor lacking mathematical operator & physical units | `A2B_BRIDGE_NO_MATH` | PASS (Caught) |
| `T16` | PASS awarded despite failed positive-control Validity Gate | `A4_VALIDITY_VIOLATION` | PASS (Caught) |
| `T17` | Mechanism-leading discovery question in target_problem.md | `TP_LEADING_QUESTION` | PASS (Caught) |
| `T18` | Illegally averaged / composite Block A + Block B scorecard | `VP2_AVERAGED_SCORE` | PASS (Caught) |
| `T19` | Hypothesis blinding leak inside neutral Artifact 1 | `A1_BLINDING_LEAK` | PASS (Caught) |
| `T20` | Stage 2A blind critique leaking Engine 1 Artifact 2B terms | `C2A_BLINDING_LEAK` | PASS (Caught) |
| `T21` | Pre-registered lockfile gene silently omitted from Artifact 4 grading | `A4_LOCK_MISSING_ID` | PASS (Caught) |
| `T22` | Markdown vs JSON sidecar Final Decision drift | `VP2_MANIFEST_DECISION_DRIFT` | PASS (Caught) |
| `T23` | Missing 6-Point Reality / Orthology audit row in Engine 2 | `CP2_REALITY_AUDIT` | PASS (Caught) |
| `T24` | Orphan in-text citation absent from Verified References | `EXT_ORPHAN_CITATION` | PASS (Caught) |
| `T25` | Unresolved template slot error in strict external renderer | `RENDER_STRICT_MISSING_KEY` | PASS (Caught) |
| `T26` | SDVAS PASS awarded despite unresolved Major/Critical issue | `SDVAS_PASS_WITH_MAJOR_ISSUE` | PASS (Caught) |
| `T27` | Unmeasured White Space wildcard pruned without Hard Violation | `CP2_MANIFEST_WILDCARD_PRUNED_WITHOUT_VIOLATION` | PASS (Caught) |
| `T28` | Missing clinical IRB / medication washout governance in proposal | `EXT_MISSING_CLINICAL_GOVERNANCE` | PASS (Caught) |
| `T29` | REJECT ruling issued solely on INVALID / underpowered test | `VP2_REJECT_ON_INVALID` | PASS (Caught) |
| `T30` | Prohibited false-certification wording (guaranteed accurate) | `SDVAS_FALSE_CERTIFICATION` | PASS (Caught) |

## Clean Negative Controls (`NC1–NC6`)

| ID | Clean Control Case | Status |
| :--- | :--- | :--- |
| `NC1` | Clean baseline multi-stage round (all 11 core artifacts + lockfile) | PASS (0 False Alarms) |
| `NC2` | Exact JSON-synced Artifact 4 cell totals with rounding-consistent p-values | PASS (0 False Alarms) |
| `NC3` | Valid Artifact 1 + JSON sidecar manifest meeting composition quotas | PASS (0 False Alarms) |
| `NC4` | Properly quarantined exploratory observations in PARKED round & proposal | PASS (0 False Alarms) |
| `NC5` | Accurately tagged [Abstract Only] citation via deterministic renderer | PASS (0 False Alarms) |
| `NC6` | Clean SDVAS v2.2.1 PASS report with justified N/A specialist modules | PASS (0 False Alarms) |
