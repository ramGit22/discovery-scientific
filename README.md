# Abductive Discovery Critic v1.8 — Google Antigravity Workspace

A Git-backed, multi-agent bioscience discovery pipeline designed to surface **high-novelty, falsifiable biological mechanisms** while ruthlessly eliminating LLM confabulations, citation hallucinations, and post-hoc goalpost shifting.

> **New here? Open the complete step-by-step playbook with copy-paste chat prompts:**
> **[docs/EXECUTION_GUIDE.md](./docs/EXECUTION_GUIDE.md)**

---

## 60-Second Quickstart

1. **One-time check:** In Antigravity chat, type `/agents` and verify all 7 custom subagents appear (`bottleneck-scout`, `researcher-a`, `researcher-b`, `researcher-c`, `researcher-d`, `sdvas-auditor`, `peer-reviewer`).
2. **Start a discovery run:** Open a fresh Antigravity chat in this workspace and paste:
   ```text
   Using the abductive-discovery skill for study "psoriasis_relapse" (under studies/psoriasis_relapse/), run Step 0 (bottleneck-scout) for Round 1 on this broad bioscience topic:
   [REPLACE WITH YOUR BROAD TOPIC, e.g., "Non-responder relapse after IL-23 withdrawal in psoriasis"]
   Stop at Human Wait Gate #1 and present Options 1-4.
   ```
3. **Follow the 3 Human Wait Gates:** Antigravity handles all literature mining, blinded parallel critique, live citation checks, and deterministic `check_artifact.py` validation automatically—pausing ONLY at the 3 checkpoints below.

---

## Pipeline Map: When You Act vs. What Runs Automatically

| Stage | Who Acts | Output File(s) |
| :--- | :--- | :--- |
| **Step 0 — Bottleneck Scout** | **You** provide a study slug + broad topic -> **Agent** mines failed trials & genetics gaps | Options 1–4 + Starter Kit |
| **Human Wait Gate #1** | **You** pick Option 1–4 (or custom mix) | `studies/<study>/artifacts/round_1/target_problem.md` |
| **Engines 1 -> 2 -> 3A (`pre_audit`)** | **Fully Autonomous** (`run_discovery_round.py`, optional `profile="inherit" \| "neon_first" \| "hybrid"`): blinded `artifact_1.md` (+ sidecar manifest) -> parallel blinded `critique_2a.md` + nonce-isolated Dual-Seed `artifact_2a/2b` + `biophysics_check.py` check & Non-Collapse gate -> stateless `context_digest.py` + split Stage 2B-1 / 2B-2a (live DB Reality Audit) / 2B-2b (Steelman & Verdict) -> Engine 3 Turn 1 live URL/citation audit | `artifact_1.md`, `artifact_2a/2b*.md`, `critique_2a.md`, `critique_part1/2.md`, `critique_2b2a_reality_audit.json`, `audit_turn1.md` |
| **Human Wait Gate #2** | **You** review `audit_turn1.md` (and `citation-check-viewer` sidecar), optionally drop paywalled PDFs into `studies/<study>/data/papers/`, and approve Turn 2 | Approved Turn 1 Audit |
| **Engine 3B (`post_audit`)** | **Fully Autonomous**: blinded pre-lock `probe_dataset_feasibility.py` (`test1_feasibility_probe.json`) -> EIG Test #1A + #1B design with Negative-Control Calibration -> Two-Block 0–3 Scorecard -> Final Ruling + Lockfile (or automatic `PARK` if public data fail feasibility) | `test1_feasibility_probe.json`, `validation_part1/2.md`, plus `advance_brief.md` + `test1_protocol.lock.json` (or `artifact_3_mutation.md` / `parked_lead.md` / `closure_postmortem.md`) |
| **Human Wait Gate #3** | **You** review the ruling: run **Test #1 + Engine 4 (`researcher-d`)** if `ADVANCE`, approve **Round 2** if `REVISE/DEFER`, review the **parked lead** (`parked_lead.md`, routed to wet-lab Test #2/#3) if `PARK`, or pick a new Option if `REJECT` (reserved for Hard Violations / valid FAILs — never for invalid or underpowered tests) | `artifact_4_grade.md`, `collaborator_pitch.md` (on PASS), `studies/<study>/artifacts/discovery_ledger.md` |

---

## Workspace Directory Map

- `AGENTS.md` — Always-on scientific guardrails (zero fabrication, blinding, mandatory gate checks, Science plugin routing).
- `.agents/agents/` — The 7 custom subagents (`bottleneck-scout`, `researcher-a`, `researcher-b`, `researcher-c`, `researcher-d`, `sdvas-auditor`, `peer-reviewer`).
- `.agents/skills/abductive-discovery/` — Orchestrator `SKILL.md`, `scripts/run_discovery_round.py`, blinded pre-lock probe `scripts/probe_dataset_feasibility.py` (with `--remote-peek`), automated 1-page pre-gate triage card `scripts/wait_gate_triage.py`, inter-phase compressor `scripts/context_digest.py`, retrievable `references/assay_gotchas.json`, deterministic validator `scripts/check_artifact.py`, sidecar schema validator `scripts/schema_models.py`, biostatistics toolkit `scripts/bio_stats.py`, external renderer `scripts/render_external_doc.py`, cross-model blind exporter `scripts/export_blind_review_packet.py`, and unit tests (`test_*.py`).
- `.agents/skills/sdvas-audit/` — Stage 5 external release assurance skill (`SDVAS v2.2.1`).
- `studies/<study>/artifacts/round_<n>/` — All structured handoff artifacts and `test1_protocol.lock.json` for Round `<n>` of `<study>` (e.g., `studies/alopecia_areata/`, `studies/psoriasis_relapse/`).
- `studies/<study>/artifacts/discovery_ledger.md` — Permanent per-study ledger of tested leads, blacklisted dead ends, and parked `Unmeasured White Space`.
- `studies/<study>/data/papers/` — Downloaded open-access full-text PDFs/XMLs (drop paywalled rescue PDFs here at Wait Gate #2).
- `studies/<study>/data/test_1/` — Raw datasets or portal exports (TSV/CSV/GZ/Excel/matrices) graded by Engine 4 (`researcher-d`).
- `docs/EXECUTION_GUIDE.md` — Full step-by-step operator manual with exact copy-paste prompts.
- `docs/source_prompts/` — Your original unmodified v1.6 `.docx` prompts archived for provenance.
