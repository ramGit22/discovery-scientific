---
name: sdvas-audit
description: >-
  Runs proportionate, evidence-traceable scientific document audits under SDVAS v2.2.1
  (Scientific Document Validation & Assurance System). Use as the optional Stage 5 external
  release gate before sharing collaborator pitches, wet-lab pilot proposals, grant applications,
  preprints, or manuscripts—or for standalone audits of any supplied scientific document, dataset,
  or code artifact. Enforces Stages 0–8, M10 Instruction Compliance, A0–A4 assurance vs. Q0–Q3
  qualification separation, specialist modules M1–M9, fail-closed verdicts, deterministic
  check_artifact.py --stage sdvas_audit validation, and release freeze.
---

# SDVAS v2.2.1 — External Scientific Document Validation & Assurance Skill

This skill integrates **SDVAS v2.2.1** ([full specification](./references/sdvas_v2_2_1_spec.md)) into the `discovery-scientific` pipeline as an **on-demand Stage 5 (Engine 5: ASSURE)** external assurance and pre-submission gate.

## When to Use (and When NOT to Use)

- **Use `sdvas-audit` for:**
  - Auditing external-facing deliverables produced after Engine 4 (`collaborator_pitch.md`, `parked_lead.md` wet-lab pilot proposals, grant applications, preprints, manuscripts, protocols, or standalone scientific documents/datasets/code supplied by the user).
  - Running a Mode 6 pre-submission readiness + M9 hypothesis/proposal verification pass before sending documents to human collaborators, journals, or funders.
  - Running targeted `T01–T30` / `NC1–NC6` QA benchmark checks on pipeline agents after prompt or tool updates.
- **Do NOT run full SDVAS inside routine internal discovery rounds (Engine 1–4):**
  - Internal rounds already enforce deterministic `check_artifact.py` gates, live `citation-checker`, blinded `researcher-b`, `biophysics_check.py`, and pre-registered `grade_test1.py` (`test1_protocol.lock.json`). Adding all 9 SDVAS stages to every internal draft adds overhead without increasing discovery rigor.

---

## Core Operating Rule (SDVAS v2.2.1)

> Classify the document, register every mandatory instruction (`M10`), plan proportionate checks (`Modes 1–6`, `M1–M9`), execute each applicable stage (`Stages 0–7`), record traceable evidence (`INS`, `SRC`, `CLM`, `CALC`, `ISS`, `DEV`), challenge material conclusions through a meaningfully distinct route (`Stage 6`), enforce fail-closed acceptance gates (`Stage 7`) + `check_artifact.py --stage sdvas_audit`, then stop (`Stopping Declaration` / Version Freeze). Run `Stage 8` only when revision is expressly authorized.

## Quick Execution Procedure

1. **Invoke `sdvas-auditor` (`Model: "inherit"`):** Pass the target document path, all linked supporting artifacts/data/code (e.g., `grade_test1_results.json`, `audit_turn1.md`, `biophysics_check.py`, `studies/<study>/data/papers/`), requested operating mode(s) (`Mode 1` default, or `Mode 6` + `M9` for outgoing proposals/pitches), and output report path (e.g., `studies/<study>/artifacts/round_<n>/<doc_stem>_sdvas_audit.md`).
2. **Enforce Proportionate Assurance (`A0–A4`) & Separate `Q0–Q3` Qualification:**
   - Assign `A0–A4` **by component** (`Completed`, `Not applicable by design`, `Not required for this release scope`, `Required but blocked`, `Not performed`, `Completed with limitations`).
   - Never self-award `A3` without inspecting source data/code + running independent reconstruction; never claim `A4` without documented qualified independent human review or empirical corroboration.
   - Always report **Framework Qualification** separately from the document's `A0–A4` assurance and verdict: cite **`Q2 — Benchmark-tested (deterministic gate & sidecar layer)`** when verified against `benchmarks/qualification_report.json` (`30/30` `T01–T30` + `6/6` `NC1–NC6` via `benchmarks/run_qualification_suite.py`), while reporting **`Q0 — Unbenchmarked`** for LLM generative/auditor recall unless empirical `T0` / multi-document agent benchmark logs exist.
3. **Separate Scientific Verdict from `M10` Instruction Compliance:**
   - **Document Verdict (fail closed):** `PASS at declared level` | `CONDITIONAL PASS` | `MAJOR REVISION REQUIRED` | `VALIDATION BLOCKED` | `CRITICAL INTEGRITY FAILURE`.
   - **M10 Compliance Outcome:** `FULL COMPLIANCE` | `QUALIFIED COMPLIANCE` | `NON-COMPLIANCE` | `INCOMPLETE`.
   - **No False Certification:** Never write `"guaranteed accurate"`, `"scientifically certified"`, or `"fully proven"`.
4. **Run Mandatory Deterministic Gate:**
   ```powershell
   python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage sdvas_audit --file <audit_report_path> --round-dir studies/<study>/artifacts/round_<n>
   ```
   Fix any flagged defects (max 2 auto-retries) before returning the report to the user.
5. **Stopping Rule & Stage 8 Freeze:**
   - Separate **Required Corrections** (tied to `ISS` IDs) from **Future Development Register** (optional enhancements—never release blockers).
   - If the user authorizes revisions, run `Stage 8` to verify closures and targeted regressions, then freeze the accepted version.

## Reference Materials
- Full consolidated specification (`Parts I–V`, `T01–T30`, `NC1–NC6`, `M1–M10`, Appendices `A–D`): [sdvas_v2_2_1_spec.md](./references/sdvas_v2_2_1_spec.md)
- Custom subagent definition: [sdvas-auditor.md](../../agents/sdvas-auditor.md)
- Deterministic gate validator: [check_artifact.py](../abductive-discovery/scripts/check_artifact.py)
