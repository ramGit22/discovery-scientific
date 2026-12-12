# Programmatic Quick-Fix Remediation Guide

Mapped 1-to-1 to `check_artifact.py` failure codes (replaces manual browser Quick Fix Lines). When a deterministic validation gate returns exit code `1`, feed the corresponding remediation instruction directly back to the subagent that wrote the artifact.

| Failure Code Prefix | Artifact Stage | Targeted Remediation Prompt |
| :--- | :--- | :--- |
| `TP_LEADING_QUESTION` | `target_problem` | Rewrite `Selected Specific Discovery Question (Mechanism-Neutral)` as an open bottleneck question (`Why does X fail/diverge...`) and move any suspected mechanism under `Optional Initial Lead (Unverified — Do Not Anchor)`. |
| `A1_QUOTA_*` | `artifact_1` | Step 2 is missing one or more Mandatory Composition Quota sources (`>=2` failed/null/contradictory, `>=1` outlier/resilience/discordant subgroup, `>=1` orthogonal-field). Add the missing source(s) with immutable `[S#]` anchors and `<=25`-word verbatim quotes (or log the exact search gap) and rewrite `artifact_1.md`. |
| `A1_QUOTE_TOO_LONG` | `artifact_1` | Trim every verbatim quote in the Step 2 table to `<=25` words while preserving exact metrics and identifiers. |
| `A1_BLINDING_LEAK` | `artifact_1` | Remove ALL favored hypotheses, counterfactual narratives, Novelty Expansion ideas, Bridge B analogies, Wildcard Seats, and candidate rankings from `artifact_1.md`. Keep it strictly neutral evidence. |
| `A1_INVALID_STATE` | `artifact_1` | Replace invalid Verification State labels using ONLY: `Discovered`, `Inspected`, `Retrieved`, `Analysed`, or `Independently Replicated`. |
| `A2A_MISSING_ANOMALY` | `artifact_2a` | Explicitly interrogate all 9 anomaly categories in Step 4 (including category `9. Assay Blindness`) and rewrite `artifact_2a*.md`. |
| `A2B_BRIDGE_NO_MATH` | `artifact_2b` | Bridge B reads like a verbal analogy. Rewrite Step 7 Cross-Disciplinary Bridge B with an explicit mathematical equation, scaling threshold, or boundary condition naming biological variables WITH explicit units (e.g., `μm`, `nM`, `s`, `Pa`, `kT`), or delete the proposal. |
| `A2B_NO_WILDCARD` | `artifact_2b` | Explicitly quarantine Step 7 proposals from evidence-backed claims and clearly flag ONE single strongest Quarantined Step 7 Proposal for Engine 2's `Wildcard Seat`. |
| `C2A_BLINDING_LEAK` | `critique_2a` | Stage 2A MUST be strictly blinded to Engine 1 hypotheses. Remove all references to `Artifact 2A`, `Artifact 2B`, `Step 7`, `Wildcard Seat`, or `Leading Candidate Hypothesis` and regenerate purely from `artifact_1.md` + fresh `[C#]` searches. |
| `C2A_FEW_DISCONFIRM` | `critique_2a` | Run 2–3 fresh disconfirmation searches hunting for 2025–2026 trials, reanalyses, retractions, or negative cohorts, label them `[C1]`, `[C2]`, ... with Evidence State labels, and update `critique_2a.md`. |
| `CP1_DAG_INCOMPLETE` | `critique_part1` | Name concrete measured variables from Artifact 1's actual cohorts for Confounders (`C`) and Colliders (`S`) (or explicitly state `none identified`), and include Biomarker vs. Driver and Attractor/Feedback audits. |
| `CP1_NO_WILDCARD` | `critique_part1` | Populate Model 3 (`Mandatory Wildcard Seat`) in the Step 11 Head-to-Head table with the strongest Quarantined Step 7 proposal on equal formal footing. |
| `CP2_REALITY_AUDIT` | `critique_part2` | Complete all 7 rows of the Step 13 6-Point Biological Reality Sanity Audit + 5R Human Genetic Triangulation (Subcellular Topology, Tissue/Cell Expression, Concentration/Affinity + Python check, Timescale Match, Human Orthology, Synonym/Safety, Human Genetics) separating `Hard Violation` from `Unmeasured White Space`. |
| `AUD_MISSING_URL` | `audit_turn1` | Every `Verified Match` row in the Step 17 table MUST include a real clickable `http://` or `https://` Retrieved URL. Verify via live search or re-tag as `UNVERIFIED — No Hit` / `UNVERIFIED — Paywall or Snippet Truncated` and bar it from Turn 2. |
| `VP1_UNVERIFIED_LEAK` | `validation_part1` | Remove the flagged Turn 1 `UNVERIFIED` ID(s) from primary support in `validation_part1.md`; build Steps 15–16 strictly on Turn 1 verified claims. |
| `VP1_NO_NEG_CONTROL` | `validation_part1` | Add a locked Negative-Control / Background Specificity Calibration (null negative-control panel or matched-background permutation rank test) to the Test #1 protocol in Step 15A. |
| `VP2_AVERAGED_SCORE` | `validation_part2` | NEVER sum, average, or compute a composite score across Block A and Block B in Step 18. Report Block A (Epistemic Maturity) and Block B (Discovery Upside) separately. |
| `VP2_DIM1_CAP` | `validation_part2` | No primary source in `artifact_1.md` was `Retrieved` as full text; hard-cap Dimension 1 (Evidence Quality) at `1` and reprint Step 18. |
| `VP2_MUTATION_CAP` | `validation_part2` | Hard Stop Violation: Mutation rounds are strictly capped at 2 MAX. Force either `ADVANCE` or `REJECT` instead of emitting Round 3. |
| `A4_VALIDITY_VIOLATION` | `artifact_4_grade` | `VALIDITY GATE = FAIL` forbids awarding `PASS — Model 1 Supported`. Downgrade the official Step 22 verdict to `INVALID / QC FAILED` and execute Step 23 escalation. |
| `A4_LOCK_MISSING_ID` | `artifact_4_grade` | Every biological ID locked in `test1_protocol.lock.json` MUST appear verbatim in the Step 21 Target Extraction Table (tagged `MISSING` if absent from the dataset). Never drop locked markers silently. |
| `CUTOFF_T0_LEAK` | `any` | Retrospective Benchmark Violation: Remove all citations, preprints, or trial results published after `cutoff_date` (`T0`) and regenerate strictly using pre-`T0` evidence. |
| `FOOTER_INCOMPLETE` | `any` | Complete every checklist line in the Mandatory Self-Audit Footer (replacing all `[Yes/No]` placeholders with explicit answers). |
