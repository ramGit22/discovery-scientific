# Step-by-Step Operator Execution Guide (Abductive Discovery Critic v1.8)

This guide tells you **exactly what to type into Google Antigravity chat**, what happens automatically behind the scenes, what files to inspect at each of the **3 Human Wait Gates**, and how to handle Test #1 grading, Round 2 mutations, quota resets, and calibration benchmarks.

> **Golden Rule:** You never need to copy-paste huge Markdown blocks between chats anymore. Just open Antigravity in this workspace (`c:\Users\karki\Desktop\discovery-scientific`) and follow the 6 steps below in order.

---

## Step 0: One-Time Setup Check (2 Minutes, First Run Only)

1. Open this workspace (`c:\Users\karki\Desktop\discovery-scientific`) in Google Antigravity.
2. In chat, type:
   ```text
   /agents
   ```
   Confirm you see all **7 custom subagents**:
   - `bottleneck-scout`
   - `researcher-a`
   - `researcher-b`
   - `researcher-c`
   - `researcher-d`
   - `sdvas-auditor` (Stage 5 external release assurance gate)
   - `peer-reviewer` (Stage 5.5 blinded adversarial journal peer reviewer)
3. Confirm your **4 installed Science plugins** are enabled (`Scientific Literature`, `Genomics`, `Structural Biology`, `Chemistry`).
4. *(Optional, recommended)* Save a clean baseline Git commit in PowerShell so every future discovery round is tracked cleanly:
   ```powershell
   git add .
   git commit -m "Initialize Abductive Discovery Critic v1.7 workspace"
   ```

---

## Step 1: Launch Bottleneck Scout & Clear Human Wait Gate #1

> **Multi-Study Namespace (`studies/<study>/`):** Replace `<study>` below with your project slug (e.g., `psoriasis_relapse`). Every study keeps isolated `studies/<study>/artifacts/round_<n>/`, `studies/<study>/artifacts/discovery_ledger.md`, `studies/<study>/data/papers/`, `studies/<study>/data/test_1/`, and `tmp/<study>/round_<n>/` directories.

Open a **fresh Antigravity chat** and paste this prompt (replacing `<study>` and the bracketed text with your broad topic):

```text
Using the abductive-discovery skill for study "<study>" (under studies/<study>/), run Step 0 (bottleneck-scout) for Round 1 on this broad bioscience topic:
[INSERT YOUR BROAD TOPIC HERE — e.g., "Non-responder relapse after IL-23 withdrawal in psoriasis"]

Mine terminated/null clinical trials, human genetics-vs-drug-failure gaps, and primary literature, pre-download 2-3 open-access starter PDFs into studies/<study>/data/papers/ if available, and stop at Human Wait Gate #1 with Options 1-4.
```

### What Happens Automatically
- `bottleneck-scout` queries `clinical-trials-database`, `opentargets-database`, `chembl-database`, PubMed/Europe PMC/OpenAlex/bioRxiv, and checks `studies/<study>/artifacts/discovery_ledger.md` so you don't repeat dead ends.
- It presents **3–4 unsolved bottlenecks**, **Options 1–4** (ranked from most practical to most unconventional, framed mechanism-neutrally), and a **Starter Reading & Data Kit**, then **STOPS**.

### What YOU Do at Human Wait Gate #1
1. Read Options 1–4. Pick the option that excites you most (or propose a custom mix).
2. Reply in the **same chat** with one of these:
   ```text
   I choose Option 2 (Priority Novelty Focus: Mechanistic). Please write studies/<study>/artifacts/round_1/target_problem.md and validate it with check_artifact.py.
   ```
   *(If you suspect a specific mechanism, you can mention it—`bottleneck-scout` will keep the core discovery question mechanism-neutral and quarantine your hunch under `Optional Initial Lead` so Engine 1 stays unbiased.)*
3. Wait until Antigravity confirms `studies/<study>/artifacts/round_1/target_problem.md` passed `check_artifact.py`.

---

## Step 2: Run the Autonomous Blinded Discovery Core (`pre_audit`)

Once `studies/<study>/artifacts/round_1/target_problem.md` is validated, paste this prompt in chat:

```text
Using the abductive-discovery skill, launch run_discovery_round.py via run_workflow for Round 1 with:
- study: "<study>"
- round_num: 1
- mode: "pre_audit"
- dual_seed: true
- profile: "inherit"   # optional: "neon_first" or "hybrid"
- max_retries: 2

Run automatically until Human Wait Gate #2 (after audit_turn1.md passes check_artifact.py) and summarize the Turn 1 live citation audit for my review.
```

### What Happens Automatically Behind the Scenes (Hands-Off!)
You can step away while Antigravity runs all four phases using your currently selected chat model (`model: "inherit"`) and deterministic `check_artifact.py` + JSON sidecar manifest gates after every file:
1. **Phase 1 — Blinded Evidence Packet (`artifact_1.md` + `artifact_1.manifest.json`):** `researcher-a` gathers 5–8 `[S#]` sources meeting the Mandatory Composition Quota (`>=2` failed/null/contradictory, `>=1` outlier/resilience, `>=1` orthogonal), downloads OA full texts into `studies/<study>/data/papers/` for Methods/Supplement mining, pulls raw orthogonal cross-DB metrics (Open Targets, GTEx, gnomAD, HPA, AlphaFold, ChEMBL), and writes strictly neutral evidence (**zero hypotheses**).
2. **Phase 2 — Physically Blinded Parallel Split:**
   - Fresh stateless `researcher-b` (Stage 2A) reads **ONLY** `artifact_1.md`, runs 2–3 fresh disconfirmation searches (`[C#]`), and writes `critique_2a.md` + `critique_2a.manifest.json`.
   - At the exact same time, two `researcher-a` workers run **Seed A** (Biophysical/Mechanical/Energetic) and **Seed B** (Compartmental/Evolutionary/Dynamical) writing clean UTF-8 files (`artifact_2a*.md`, `artifact_2b*.md`, `artifact_2b*.manifest.json`, `biophysics_check*.py`) into nonce-isolated `tmp/<study>/round_<n>/blind_<nonce>_seed_*/` folders—without writing to `ROUND_DIR` until Stage 2A locks! Phase 2B verifies `biophysics_check*.py` exits `0` and enforces Dual-Seed Non-Collapse before promoting files to `ROUND_DIR`.
3. **Phase 3 — Stateless Context-Engineered Critique & Split Reality Audit:** `context_digest.py` compiles a compact `<8 KB` briefing + matched `assay_gotchas.json` warnings for fresh stateless turns: Stage `2B-1` (`critique_part1.md`), Stage `2B-2a` (`critique_2b2a_reality_audit.json` — live HPA/GTEx/Open Targets/gnomAD/ChEMBL queries + Python check), and Stage `2B-2b` (`critique_part2.md` + `critique_verdict.manifest.json` — Steelman, Minimal Viable Repair, and Step 14 Verdict).
4. **Phase 4 — Live Citation & Prior-Art Audit:** `researcher-c` Turn 1 verifies every `[S#]`/`[C#]` citation live (`citation-checker`, PubMed, OpenAlex, Europe PMC, ClinicalTrials.gov), executes Engine 2's Mandatory Prior-Art Handoff (`[P#]`), requires a real clickable URL on every `Verified Match`, writes `audit_turn1.md` + `citations.json`, and **STOPS at Human Wait Gate #2**. (During `post_audit`, Turn 2A runs the blinded `probe_dataset_feasibility.py` health check -> `test1_feasibility_probe.json` before locking `ADVANCE` so doomed cohorts route cleanly to `PARK`.)

---

## Step 3: Clear Human Wait Gate #2 (Inspect Citations & Optional PDF Rescue)

### What YOU Do at Human Wait Gate #2
1. Open `studies/<study>/artifacts/round_1/audit_turn1.md` (e.g., [alopecia_areata example](../studies/alopecia_areata/artifacts/round_1/audit_turn1.md), and click the `citation-check-viewer` sidecar pill in chat if loaded).
2. Check the **Support Verdict** column:
   - **`Verified Match`:** Confirmed live with a clickable URL -> safe for Turn 2.
   - **`Mismatched-Contradicted`:** Primary source contradicted the claim -> automatically dropped.
   - **`UNVERIFIED — Paywall or Snippet Truncated`:** Real paper, but exact numbers were behind a paywall -> barred from Turn 2 primary support *unless you rescue it*.
3. *(Optional PDF Rescue)* If a critical paywalled paper was marked `UNVERIFIED — Paywall or Snippet Truncated` and you have the PDF:
   - Drop the PDF into `studies/<study>/data/papers/` (or paste the exact quote in chat), and tell Antigravity to inspect it and update `audit_turn1.md` before Turn 2A.
4. *(Optional Cross-Model Sanity Check)* Want a second opinion on a high-stakes candidate before designing experiments? Run `python .agents/skills/abductive-discovery/scripts/export_blind_review_packet.py --round-dir studies/<study>/artifacts/round_1` to generate blinded Step 1 / Step 2 packets under `tmp/<study>/round_1/cross_model_review/` and paste them into another frontier model family.
5. When satisfied, approve **Turn 2A & 2B** by pasting:

```text
Human Wait Gate #2 approved. Launch run_discovery_round.py via run_workflow for Round 1 with:
- study: "<study>"
- round_num: 1
- mode: "post_audit"
- max_retries: 2

Stop at Human Wait Gate #3 and summarize the Two-Block 0-3 Scorecard, Step 19 Final Ruling, and emitted handoff file.
```

---

## Step 4: Clear Human Wait Gate #3 (Act on the Final Ruling)

Antigravity will finish `validation_part1.md` and `validation_part2.md` (+ `validation_scorecard.manifest.json`) and present the **Step 19 Final Scientific Decision**. Follow the exact branch matching the ruling:

### Branch A: Ruling = `ADVANCE` (Run Pre-Registered Test #1 + Engine 4 Grader)
Antigravity has generated **both**:
- `studies/<study>/artifacts/round_1/advance_brief.md` (exact Test #1A + Test #1B triangulation protocol & wet-lab Test #2 bridge)
- `studies/<study>/artifacts/round_1/test1_protocol.lock.json` (machine-locked biological IDs, contrast direction, validity gate, negative-control calibration, and numeric cutoffs)

**How to execute Test #1:**
- **Option 1 — Code-First Automatic Execution (Recommended when data/APIs are public):** Paste:
  ```text
  Human Wait Gate #3 approved (ADVANCE) for study "<study>". Please fetch the pre-registered Test #1A and Test #1B datasets specified in studies/<study>/artifacts/round_1/advance_brief.md into studies/<study>/data/test_1/ (using our Science plugins or Python), then invoke researcher-d (model: inherit) to run programmatic grading (grade_test1.py) against studies/<study>/artifacts/round_1/test1_protocol.lock.json, write studies/<study>/artifacts/round_1/artifact_4_grade.md, validate it with check_artifact.py, and update studies/<study>/artifacts/discovery_ledger.md.
  ```
- **Option 2 — Manual Browser Portal Export Fallback:** If Test #1 uses a manual browser export (e.g., GEO2R TSV, DepMap CSV, or screenshot), download the exported file(s) into `studies/<study>/data/test_1/`, then paste:
  ```text
  I placed the Test #1 export files in studies/<study>/data/test_1/ ([list filenames and which contrast each file represents]). Please invoke researcher-d (model: inherit) for study "<study>" to grade them programmatically against studies/<study>/artifacts/round_1/advance_brief.md and studies/<study>/artifacts/round_1/test1_protocol.lock.json, write studies/<study>/artifacts/round_1/artifact_4_grade.md, validate it with check_artifact.py, and update studies/<study>/artifacts/discovery_ledger.md.
  ```
- **If `artifact_4_grade.md` returns `PASS — Model 1 Supported`:** `researcher-d` automatically creates `studies/<study>/artifacts/round_1/collaborator_pitch.md`—a verified 1-page wet-lab bridge brief ready for Stage 4.5/5 external release checks!

---

### Branch B: Ruling = `REVISE` or `DEFER` (Launch Round 2 Mutation — Max 2 Rounds)
Antigravity has generated `studies/<study>/artifacts/round_1/artifact_3_mutation.md` listing the narrowed question, Refuted Dead-Ends Blacklist, and mandatory new-source requirement.

To launch Round 2 (uses `dual_seed: false` to stay focused and reduce token usage):
```text
Human Wait Gate #3 approved (Round 2 Mutation) for study "<study>". Copy studies/<study>/artifacts/round_1/artifact_3_mutation.md into studies/<study>/artifacts/round_2/artifact_3_mutation.md, then run run_discovery_round.py via run_workflow with:
- study: "<study>"
- round_num: 2
- mode: "pre_audit"
- dual_seed: false
- max_retries: 2

Stop at Human Wait Gate #2 for my review.
```
*(Hard Cap Rule: Round 2 is the final mutation round—at the end of Round 2, Engine 3 must rule `ADVANCE`, `PARK`, or `REJECT`.)*

---

### Branch B2: Ruling = `PARK` (Not Falsified — Untested with Available Data)
Use this when the hypothesis has no `Hard Violation` and no valid falsification, but no available public dataset can discriminate it (e.g., Engine 4 returned `INVALID / QC FAILED`, or the 2-round cap was reached). **An invalid or underpowered test is never evidence against a hypothesis.**
Antigravity writes `studies/<study>/artifacts/round_<n>/parked_lead.md` (status `NOT FALSIFIED — Untested with Available Data`, why it is untestable in silico, next decisive wet-lab test, and a re-entry trigger) and logs the lead under **Parked Unmeasured White Space Leads** in `studies/<study>/artifacts/discovery_ledger.md` (never under Refuted Dead Ends). Take it to the pre-registered wet-lab Test #2/#3, or reopen it only when the Re-Entry Trigger occurs.

---

### Branch C: Ruling = `REJECT`
`REJECT` is reserved for a verified `Hard Violation`, a **valid** Engine 4 `FAIL` (`VALIDITY GATE = PASS`), a Turn 1 audit collapse, or unfalsifiability. `check_artifact.py` flags (`VP2_REJECT_ON_INVALID`) any rejection justified only by an invalid/inconclusive test or data gap.
Antigravity has archived `studies/<study>/artifacts/round_1/closure_postmortem.md` and recorded the refuted dead end in `studies/<study>/artifacts/discovery_ledger.md`.
Simply open a fresh chat and either pick a different Option (1–4) from Step 0 or start a brand-new topic in `round_2`!

---

## Step 5: Essential Playbooks & Troubleshooting

### 1. Resuming After a 5-Hour Gemini Pro Quota Reset
Because `run_discovery_round.py` is **checkpointed**, you never lose progress or burn tokens repeating finished stages. Once your quota refreshes, just re-run the exact same prompt:
```text
Resume run_discovery_round.py via run_workflow for study "<study>", Round 1 (mode: "pre_audit", dual_seed: true). Automatically skip any stages whose validated artifacts already exist on disk.
```

### 2. Installing Optional Python Bioinformatics Packages (On Demand)
`check_artifact.py` runs with zero extra packages. If a Code-First Test #1 requires `scipy`, `statsmodels`, `biopython`, or `openpyxl` (e.g., patient-paired responder-stratified differential expression), sync the locked environment once in PowerShell:
```powershell
uv sync --locked
```
*(Or manually with `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, and `pip install -r requirements-bio.txt`.)*

### 3. Running a Retrospective Time-Travel Calibration Benchmark (`T0`)
Want to prove the pipeline can rediscover a real 2024–2025 biological breakthrough **without** peeking at papers published after it? Supply a `cutoff_date` (`T0`) right from Step 0:
```text
Using the abductive-discovery skill in Retrospective Benchmark Mode (study: "<study>", cutoff_date: "2023-12-31"), run Step 0 (bottleneck-scout) for Round 1 on:
[HISTORICAL PRE-2024 BOTTLENECK TOPIC]
Enforce --cutoff-date 2023-12-31 in check_artifact.py across every stage so zero post-2023 citations leak in.
```
And pass `"study": "<study>", "cutoff_date": "2023-12-31"` in `run_discovery_round.py` Args—`check_artifact.py` will deterministically reject any artifact mentioning a post-`T0` citation year.

### 4. Manually Running the Validator Yourself (Optional)
You can check any artifact anytime from PowerShell:
```powershell
python .agents/skills/abductive-discovery/scripts/check_artifact.py --stage artifact_1 --file studies/<study>/artifacts/round_1/artifact_1.md --round-dir studies/<study>/artifacts/round_1
```
Run the full validator self-test suite anytime:
```powershell
python -m unittest discover -s .agents/skills/abductive-discovery/scripts -p "test_*.py" -v
```
