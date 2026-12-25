---
name: abductive-discovery
description: >-
  Orchestrates the Abductive Discovery Critic v1.8 bioscience discovery pipeline in Google Antigravity
  using 7 custom subagents (bottleneck-scout, researcher-a, researcher-b, researcher-c, researcher-d,
  sdvas-auditor, peer-reviewer), user-selected model inheritance (`inherit`) with optional `neon_first`
  and `hybrid` routing + confidence-based escalation, nonce-isolated physically blinded `run_workflow`
  parallelism, blinded pre-lock dataset feasibility probing (`probe_dataset_feasibility.py`), compact
  `context_digest.py` + `assay_gotchas.json` compression, deterministic `check_artifact.py` & JSON
  sidecar manifest gates (`T01-T36`), installed Science plugins, and 3 strategic Human Wait Gates. Use
  when running a bioscience discovery round, bottleneck scouting, hypothesis stress-testing, live
  citation auditing, or pre-registered Test #1 grading.
---

# Abductive Discovery Critic v1.7 — Orchestrator Skill

This skill replaces the manual browser Order of Operations with a Git-backed, file-driven Antigravity pipeline engineered for **maximum true biological novelty** and **minimum wasted effort on faulty LLM hypotheses**.

## Model Selection & Routing Profiles (User-Selected Model by Default)

Always default to `profile="inherit"` / `model="inherit"` in `invoke_subagent` and `run_workflow` so every subagent runs on **the user's currently selected chat model**. When the user explicitly requests fast-model optimization, pass `"profile": "neon_first"` (runs all stages on `fast_model`, defaulting to `"Gemini Neon (High)"`, with automatic confidence-based escalation to `escalation_model`, defaulting to `"Gemini Carbon (High)"`, on exhausted retries, Dual-Seed collapse, or `>=3` unresolved Stage 2B-2a reality-audit rows) or `"profile": "hybrid"` (routes mechanical/evidence/DB-lookup/design turns to `fast_model` and high-judgment tournament/verdict/scorecard turns to `deep_model`). All model strings remain overridable via `Args`.

| Stage / Subagent | Default Model | Notes |
| :--- | :--- | :--- |
| `bottleneck-scout` (Prompt 0) | `inherit` | Runs on the user-selected chat model. |
| `researcher-a` Turn 1 (`artifact_1.md`) | `inherit` | Runs on the user-selected chat model (optional `fast_model` override in `Args`). |
| `researcher-a` Turn 2A & 2B (`artifact_2a*.md`, `artifact_2b*.md`) | `inherit` | Runs on the user-selected chat model (optional `deep_model` override in `Args`). |
| `researcher-b` Stages 2A, 2B-1, 2B-2 (`critique_*.md`) | `inherit` | Runs on the user-selected chat model (optional `deep_model` override in `Args`). |
| `researcher-c` Turns 1, 2A, 2B (`audit_turn1.md`, `validation_*.md`) | `inherit` | Runs on the user-selected chat model (optional `deep_model` override in `Args`). |
| `researcher-d` Engine 4 (`artifact_4_grade.md`) | `inherit` | Runs on the user-selected chat model. |
| `sdvas-auditor` Engine 5 (`*_sdvas_audit.md`, optional external gate) | `inherit` | Runs on the user-selected chat model. |
| `peer-reviewer` Engine 5.5 (`*_peer_review.md`, blinded Reviewer #2) | `inherit` | Runs strictly blind to internal round/SDVAS drafts on external preprints/manuscripts. |

---

## End-to-End Execution Procedure

> **Study Namespacing:** Every project lives under `studies/<study>/` (e.g., `studies/psoriasis_relapse/`), with its own `artifacts/round_<n>/`, `artifacts/discovery_ledger.md`, `data/papers/`, and `data/test_1/`. Always pass `"study": "<study>"` to `run_discovery_round.py` (omitting `study` falls back to legacy root `artifacts/`).

### Stage 0 — Bottleneck Scouting & Human Wait Gate #1
1. Invoke `bottleneck-scout` with the target study slug (`studies/<study>/`), the user's broad bioscience topic (and optional `cutoff_date` `T0` if running a Retrospective Benchmark).
2. `bottleneck-scout` mines terminated/null Phase 2–3 trials (`clinical-trials-database`), human-genetics-vs-drug-failure gaps (`opentargets-database`, `chembl-database`), and primary literature, optionally pre-downloading 2–3 OA full-text PDFs into `studies/<study>/data/papers/`.
3. **HUMAN WAIT GATE #1**: Present Options 1–4 and the Starter Kit to the user. Wait for their chosen option (or custom mix).
4. Resume the same `bottleneck-scout` subagent via `send_message` to write `studies/<study>/artifacts/round_<n>/target_problem.md` (applying the Anti-Anchoring Custom-Mix Rule) and pass:
   ```powershell
   python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage target_problem --file studies/<study>/artifacts/round_1/target_problem.md --round-dir studies/<study>/artifacts/round_1
   ```

### Stages 1–3A — Autonomous Blinded Core via `run_workflow` (`pre_audit`)
Launch [run_discovery_round.py](./scripts/run_discovery_round.py) using `run_workflow` with `ScriptPath` pointing to its absolute path and `Args`:
```json
{
  "study": "<study>",
  "round_num": 1,
  "mode": "pre_audit",
  "dual_seed": true,
  "profile": "inherit",
  "cutoff_date": null,
  "max_retries": 2
}
```
*(Set `"dual_seed": false` for targeted Round 2 mutations; optionally set `"profile": "neon_first"` or `"hybrid"` when explicitly requested.)*

What `run_discovery_round.py` executes automatically (with **Checkpointed Resumability** and lazy `agent()` creation so skipped checkpoints never fail `run_workflow`):
1. **Phase 1 (`researcher-a`)**: Builds blinded `artifact_1.md` + `artifact_1.manifest.json` (5–8 `[S#]` sources meeting the Mandatory Composition Quota, OA full-text/supplement mining, cross-DB raw metrics, zero hypotheses) -> validates with `check_artifact.py`.
2. **Phase 2 (Physically Blinded `parallel()`)**:
   - Fresh stateless `researcher-b` executes Stage 2A reading **ONLY** `artifact_1.md` -> writes `critique_2a.md` + `critique_2a.manifest.json` (`[C#]` 2025–2026 disconfirmation searches + simplest non-novel explanation).
   - Concurrently, `researcher-a` runs Dual-Seeded **Seed A** and **Seed B** (or `Standard`) Turn 2A -> Turn 2B writing clean UTF-8 files (`artifact_2a*.md`, `artifact_2b*.md`, `artifact_2b*.manifest.json`, `biophysics_check*.py`) into per-run nonce-isolated `tmp/<study>/round_<n>/blind_<nonce>_seed_*/` folders so `ROUND_DIR` remains physically devoid of hypotheses during Stage 2A without 40 KB JSON-string escaping.
   - In Phase 2B, `biophysics_check*.py` is promoted and verified (`exit code 0`), files move to `ROUND_DIR`, `check_artifact.py` validates every artifact, and **Dual-Seed Non-Collapse** (`A2B_DUAL_SEED_COLLAPSE`) automatically escalates Seed B if it converged on Seed A's mediator `M`.
3. **Phase 3 (Stateless Context-Engineered `researcher-b` Split: `2B-1` -> `2B-2a` -> `2B-2b`)**:
   - `context_digest.py` generates a compact `<8 KB` Phase 3 digest plus matched tissue/assay pitfalls from `references/assay_gotchas.json`.
   - Fresh stateless Stage `2B-1` writes `critique_part1.md` (DAGs, Pairwise Tournament, Wildcard Seat, Functional-Synonym Prior-Art).
   - Fresh stateless Stage `2B-2a` executes live database queries (`HPA`, `GTEx`, `Open Targets`, `gnomAD`, `ClinVar`, `ChEMBL`, `UniProt`, `AlphaFold`) + `biophysics_check.py` -> writes `critique_2b2a_reality_audit.json`.
   - Fresh stateless Stage `2B-2b` consumes `critique_part1.md` + `critique_2b2a_reality_audit.json` (auto-escalating on `>=3` `Unresolved` rows) -> writes `critique_part2.md` + `critique_verdict.manifest.json` (`schema_version: "1.8"` with DB provenance).
4. **Phase 4 (`researcher-c` Turn 1)**: Executes Step 17 Live Citation, Quote, Prior-Art (`[P#]`), and Execution Log Audit -> writes `audit_turn1.md` + `citations.json` -> validates URL presence for every `Verified Match` -> **HALTS for Human Wait Gate #2**.

### Human Wait Gate #2 — Live Audit Inspection, Triage Card & Optional PDF Rescue
1. Present `studies/<study>/artifacts/round_<n>/wait_gate_triage.md` (auto-generated zero-LLM-token 1-page advisory card covering `0.1x–10x` biophysics sensitivity, PubMed MeSH species/in-vitro alerts, HPA single-cell `nTPM` checks, and PubMed `(Disease AND Target)` co-citation counts) alongside `studies/<study>/artifacts/round_<n>/audit_turn1.md` (and open `citation-check-viewer` with its `sidecar://` link if generated).
2. Let the user review `UNVERIFIED — Paywall or Snippet Truncated` rows and optionally drop missing full-text PDFs into `studies/<study>/data/papers/` (or paste verbatim quotes) to rescue key claims.
3. Wait for explicit user approval to proceed to Turn 2A/2B.

### Stage 3B — Experimental Design, Scorecard & Final Ruling (`post_audit`)
Run [run_discovery_round.py](./scripts/run_discovery_round.py) with:
```json
{
  "study": "<study>",
  "round_num": 1,
  "mode": "post_audit",
  "cutoff_date": null,
  "max_retries": 2
}
```
This runs stateless `researcher-c` Turn 2A (seeded with a verified-only `context_digest.py` briefing + matched `assay_gotchas.json` warnings, running the mandatory blinded `probe_dataset_feasibility.py` -> `test1_feasibility_probe.json` BEFORE locking any dataset, designing `validation_part1.md`) and fresh stateless Turn 2B (`validation_part2.md` + `validation_scorecard.manifest.json`: non-averaged Two-Block 0–3 Scorecard, Dimension 1 full-text cap, pre-lock feasibility compliance, Step 19 rulings routing infeasible public datasets cleanly to `PARK`, and matching standalone handoff file).

### Human Wait Gate #3 — Execute Final Ruling
- **If `ADVANCE`**:
  1. Review `studies/<study>/artifacts/round_<n>/advance_brief.md` and `studies/<study>/artifacts/round_<n>/test1_protocol.lock.json`.
  2. Download/stage Test #1A (and Test #1B) datasets or portal exports into `studies/<study>/data/test_1/` (or let `researcher-d` fetch public APIs/matrices directly via Code-First Python).
  3. Invoke `researcher-d` (`model="inherit"`) to execute programmatic grading (`grade_test1.py`), Negative-Control Specificity Calibration, and `artifact_4_grade.md` validated against `test1_protocol.lock.json`.
  4. On verified `PASS`, `researcher-d` updates `studies/<study>/artifacts/discovery_ledger.md` and emits `studies/<study>/artifacts/round_<n>/collaborator_pitch.md`.
- **If `REVISE` or `DEFER`**:
  1. Review `studies/<study>/artifacts/round_<n>/artifact_3_mutation.md` (strictly capped at **Round 2 of 2 MAX**).
  2. After user approval, copy `artifact_3_mutation.md` as the Round 2 seed into `studies/<study>/artifacts/round_2/` and run `run_discovery_round.py` with `"study": "<study>", "round_num": 2, "dual_seed": false`.
- **If `PARK`** (no `Hard Violation` and no valid falsification, but no available public data can discriminate the hypothesis, an Engine 4 grade was `INVALID / QC FAILED` or `INCONCLUSIVE`, or the 2-round cap was reached):
  1. Review `studies/<study>/artifacts/round_<n>/parked_lead.md` (`NOT FALSIFIED — Untested with Available Data`).
  2. Confirm the lead is logged under **Parked Unmeasured White Space Leads** in `studies/<study>/artifacts/discovery_ledger.md` (never under Refuted Dead Ends).
  3. Route the lead to its pre-registered wet-lab Test #2/#3 or its Re-Entry Trigger; do not start another in-silico round.
- **If `REJECT`** (only for a verified `Hard Violation`, a **valid** Engine 4 `FAIL` with `VALIDITY GATE = PASS`, Turn 1 audit collapse, or unfalsifiability; **never** for an `INVALID`/inconclusive test or data gap):
  1. Archive `studies/<study>/artifacts/round_<n>/closure_postmortem.md`, ensure `studies/<study>/artifacts/discovery_ledger.md` is updated, and choose a new Option from Prompt 0.

### Stage 4.5 (External Deliverable Drafting Protocol — Pre-SDVAS Gate)
Run **ONLY** when drafting **any** external-facing deliverable — `collaborator_pitch.md`, wet-lab pilot proposals (`*_proposal*.md`), executive concept notes (`*_concept_note*`), outreach emails, biobank/registry queries (`studies/<study>/artifacts/round_<n>/outreach/*`), grant briefs, or preprints — **NEVER** inside routine internal Engines 1–2 discovery rounds (keeping creative abductive exploration and Wildcard White-Space Protection 100% untouched):
1. **Canonical Citations (`citations.json`)**: Populate or verify `studies/<study>/artifacts/round_<n>/citations.json` directly from live PubMed/Europe PMC/ClinicalTrials APIs. Copy titles, journals, and access labels (`Retrieved Local Full Text` vs `Retrieved Live OA` vs `Abstract Only`) **verbatim** into the References section (zero paraphrasing, zero `...` truncation, zero orphan in-text IDs). Only claim a paper is *"archived locally"* if its file physically exists in `studies/<study>/data/papers/`. Verify any domain/billing/ontology codes (e.g., `ICD-10`) against live registries before outreach.
2. **Deterministic Rendering (`render_external_doc.py`) — Prefer JSON Injection Over Re-Typing**: Whenever drafting a new external proposal, concept note, or outreach template from canonical JSONs (`citations.json`, `grade_test1_results.json`, `pilot_feasibility.json`), use [render_external_doc.py](./scripts/render_external_doc.py) to inject verbatim references, `[Abstract Only]` tags, exact cell counts, QC caveats, MDEs, and decision tables via `{{...}}` slots instead of manually re-typing verified numbers or titles.
3. **Balanced-Exploratory & Exact-Integer Sync**: Pull cohort/combined cell & sample counts directly from `grade_test1_results.json` (`summary_manifest`). Whenever citing exploratory metrics from an `INVALID / QC FAILED` run, report the disqualifying caveats in the same block (failed Validity Gate/Spearman `|r|`, primary null contrast, exact `n_case/n_ctrl`, and explicit `%` denominators).
4. **Wet-Lab Pre-Draft Feasibility Script (`pilot_feasibility.py` / `tier2_feasibility.py`)**: Before writing prose for a wet-lab pilot—**including proposed prospective wet-lab protocols embedded inside a manuscript's Discussion**—run a lightweight Python script computing:
   - **Power, MDE & EPV calibration** (informational, NOT a small-`n` ban: calculates 80% power MDE, Cox events-per-variable, and equivalence-bound sample size so small-`n` pilots place noisy mid-range effects into `INDETERMINATE / EXPAND` instead of falsely killing a real discovery at `p >= 0.05` or `p > 0.10`).
   - **Directional sign & tissue/assay feasibility** (verifying protective/deficit biomarkers are reverse-coded before sharing a positive risk threshold, verifying single-donor yield limits, and distinguishing validated assays from preliminary planning assumptions).
   - **Mutually exclusive, disjoint 3-state decision partition** (`GO / SUPPORTIVE`, `INDETERMINATE / EXPAND`, `KILL / FALSIFICATION BOUND`) with zero overlapping CI regions and zero dead zones, plus operational clinical washout/inclusion and IRB/biosafety checks.
5. **Deterministic Pre-Flight Gate (`external_proposal`)**: Validate proposals before calling `sdvas-auditor`:
   ```powershell
   python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage external_proposal --file studies/<study>/artifacts/round_<n>/<proposal>.md --round-dir studies/<study>/artifacts/round_<n>
   ```

### Stage 5 (External Release Gate — Never Bypass for Send-Ready Files) — SDVAS v2.2.1 Assurance (`sdvas-audit`)
Run **only** when preparing an external-facing deliverable (proposals, pitches, concept notes, outreach emails, biobank queries under `studies/<study>/artifacts/round_<n>/outreach/*`, grant applications, preprints, or manuscript drafts) — **never** label an external file *"send-ready"* until it passes Stage 5, and do **not** run full SDVAS inside routine Engine 1–4 rounds. GitHub Actions CI (`.github/workflows/validate_artifacts.yml`) automatically runs unit tests, the Q2 qualification suite, and `check_artifact.py` on every push/PR to `main`.
1. Invoke `sdvas-auditor` (`model="inherit"`) using the [sdvas-audit](../sdvas-audit/SKILL.md) skill (`Mode 6` + `M9` for proposals/pitches/outreach, or `Mode 1` for full manuscripts), linking the draft and all underlying evidence files (`grade_test1_results.json`, `audit_turn1.md`, `citations.json`, `pilot_feasibility.json`, `studies/<study>/data/papers/`).
2. Validate the generated audit report deterministically:
   ```powershell
   python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage sdvas_audit --file studies/<study>/artifacts/round_<n>/<doc_stem>_sdvas_audit.md --round-dir studies/<study>/artifacts/round_<n>
   ```
3. Resolve any `Critical` or `Major` `ISS-###` items (if authorized via `Stage 8`), freeze the accepted version with the Stopping Declaration, and stop.

### Stage 5.5 (Blinded Adversarial Journal Peer Review — v1.7.1, Preprints & Manuscripts)
Run between Stage 5 SDVAS audit and Stage 8 Release Freeze on every preprint/manuscript (`studies/<study>/publication/manuscript*.md`):
1. Run deterministic manuscript hygiene check:
   ```powershell
   python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage external_manuscript --file studies/<study>/publication/manuscript_biorxiv.md --round-dir studies/<study>/publication
   ```
2. Invoke `peer-reviewer` (`model="inherit"`) strictly blind to internal discovery-round drafts (`artifact_1..3`, `critique_*`, `*_sdvas_audit.md`) to interrogate all 7 adversarial peer-review axes (clinical endpoint scope, inferential restraint, across-study causal boundaries, registration integrity, GSM provenance non-overlap, statistical/QC specification, presentation/portability) and write `<doc_stem>_peer_review.md`, validated by `check_artifact.py --stage peer_review`.
3. Export a zero-API cross-model Reviewer #2 packet via `export_manuscript_peer_review.py` (`tmp/<study>/publication/cross_model_peer_review.md`) so an independent frontier model family (ChatGPT/Claude) can audit the manuscript before Stage 8 Freeze.
4. Resolve all `REV-MAJ-###` concerns, run a clean-room standalone Zenodo bundle smoke test outside the repo, and execute Stage 8 Freeze.

---

## Automated Gate Retry Loop
Whenever `check_artifact.py` fails (exit code `1`), pass its JSON error list and remediation hints from [quick_fix_remediations.md](./references/quick_fix_remediations.md) back to the same subagent (max 2 auto-repairs). If a gate still fails after 2 retries, stop and escalate cleanly to the user.

## Optional Cross-Model Sanity Check (High-Stakes Wet-Lab Candidates)
To eliminate single-model blind spots without paying for multiple external API keys:
1. **Inside Antigravity (`run_discovery_round.py` `Args`)**: You can optionally pass `"generator_model"` and `"critic_model"` to route Engine 1 and Engine 2 to distinct models (recorded in `round_execution_manifest.json`), while defaulting to `"inherit"`.
2. **Zero-API External Blind-Review Export**: Run [export_blind_review_packet.py](./scripts/export_blind_review_packet.py) to bundle two verified, leak-checked review files into `tmp/<study>/round_<n>/cross_model_review/`:
   ```powershell
   python .agents/skills/abductive-discovery/scripts/export_blind_review_packet.py --round-dir studies/<study>/artifacts/round_<n>
   ```
   First paste `step1_blinded_evidence_only.md` (strictly blinded Stage 2A check) into an independent frontier model's web UI, then paste `step2_adversarial_tournament.md` and compare against `critique_part1.md` and `critique_part2.md`.
