#!/usr/bin/env python3
"""Automated unit test suite for check_artifact.py (all 11 stages + SOTA cross-file gates)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import check_artifact as ca  # noqa: E402


VALID_TARGET_PROBLEM = """# TARGET PROBLEM TO INVESTIGATE

- **Broad Topic:** Chronic inflammatory relapse after biologic withdrawal
- **Selected Specific Discovery Question (Mechanism-Neutral):** Why do 40% of human responders relapse within 12 weeks of IL-23 withdrawal while others sustain remission?
- **Optional Initial Lead (Unverified — Do Not Anchor):** None
- **Priority Novelty Focus:** Mechanistic
- **Retrospective Cutoff Date (T0):** None
- **Key Known Bottlenecks & Constraints:** Bulk skin biopsies conflate dermal and epidermal niches.
- **Recommended Starter Open-Access Papers & Portal/Dataset Leads:**
  - PMC1234567 (2024), GSE199999, Open Targets EFO_0000676
"""

VALID_ARTIFACT_1 = """# ARTIFACT 1: BLINDED EVIDENCE PACKET

### Step 1: Define the Search Space & Discovery Question
Broad Goal: Understand relapse heterogeneity. Specific Discovery Question: Why do responders diverge after withdrawal?

### Step 2: Build a Reproducible Evidence & Dataset Inventory
| ID | Source & Identifier | Type | Population / System | Exact Key Metrics / Verbatim Quote (<=25 words) | Quality / Confounders | Verification State |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [S1] | Smith et al. (2024) PMID:38000001 | RCT | Human skin, N=180 | "Relapse occurred in 42% by week 16 despite cleared baseline plaques." | Open-label withdrawal | Retrieved |
| [S2] | Lee et al. (2023) NCT04000002 | Failed Trial | Human, N=120 | "Primary endpoint missed; no difference vs placebo (p=0.61)." | High dropout | Retrieved |
| [S3] | Patel et al. (2024) DOI:10.1000/null | Null Replication | Human biopsy, N=64 | "Bulk IL17A expression did not predict relapse duration (AUC=0.52)." | Bulk averaging | Inspected |
| [S4] | Gomez et al. (2023) PMID:37000004 | Outlier Cohort | Human super-responders, N=18 | "Durable 3-year remission linked to preserved barrier lipid profile." | Small N | Retrieved |
| [S5] | Chen et al. (2022) DOI:10.1000/ortho | Orthogonal Physics | Epithelial mechanics, N=12 | "Basement membrane stiffness jumped 2.4-fold across fibrotic patches." | Ex vivo tissue | Inspected |

### Step 3: Code-First Local Data Inspection & Cross-DB Checks
Inspected downloaded supplement tables in `data/papers/`; noted baseline PASI confounders neutrally.
Zero hypotheses included.

### Turn 1 Self-Audit Footer
- Discordant Quota IDs: Failed/null ([S2], [S3]), Outlier/resilience ([S4]), Orthogonal-field ([S5]).
- Discovery Question framed mechanism-neutrally and hypotheses/narratives excluded from Artifact 1? Yes
- Any rule skipped or compressed? None
"""

VALID_ARTIFACT_2A = """# ARTIFACT 2A: ANOMALIES & COUNTERFACTUALS
**Active Seed Lens:** Seed A: Biophysical, Mechanical & Energetic Constraints

### Step 4: Systematic Blind-Spot Search (All 9 Anomaly Categories)
1. Contradictory Evidence: [S1] vs [S3]
2. Outliers & Unusual Resilience: [S4] super-responders
3. Responders vs. Non-Responders: [S1] divergence
4. Negative & Failed Experiments: [S2] failed trial
5. Missing Variables & Unmeasured Timescales: post-clearance washout kinetics
6. Hidden Confounding & Misleading Proxies: bulk-averaging in [S3]
7. Cross-Domain Disconnects: mechanical stiffness [S5] ignored in cytokine trials
8. Stage & Context Overgeneralization: acute vs maintenance tissue state
9. Assay Blindness: Bulk RNA-seq is blind to matrix stiffness gradients and sub-micron lipid packing.

### Step 5: Construct & Triage the Blind-Spot Ledger
Top 2 triaged anomalies: BS-1 ([S1], [S5]) and BS-2 ([S4]).

### Step 6: Counterfactual Discovery Process
(a) Initiation vs Maintenance Inversion: Matrix stiffening maintains Trm retention after cytokine drop.
Directional prediction: Mechanical softening alters relapse kinetics without acute IL-17 blockade.

### Turn 2A Self-Audit Footer
- All 9 anomaly categories explicitly interrogated? Yes
- Top 1-3 triaged anomalies selected (or data collection recommended)? Yes
- Any rule skipped or compressed? None
"""

VALID_ARTIFACT_2B = """# ARTIFACT 2B: NOVELTY EXPANSION & LEADING HYPOTHESIS
**Active Seed Lens:** Seed A: Biophysical, Mechanical & Energetic Constraints

### Step 7: Novelty Expansion Engine
1. Cross-Disciplinary Mechanism Transfer (A -> B -> C):
   - Bridge B Quantitative Invariant: Reaction-diffusion retention length L = sqrt(D * tau) >= 120 um when ECM stiffness E > 15 kPa and ligand concentration C_free = 25 nM (FREE PARAMETER verified via biophysics_check.py).
   - Status: Quarantined proposal.
   - Flagged for Engine 2 **Wildcard Seat**: Proposal W1 (Viscoelastic Percolation Trap).

### Step 8: Multiscale Causal Deconstruction & Leading Hypothesis
Organismal Phenotype -> Tissue Microenvironment -> Cellular States -> Molecular Networks.
Explicit cross-species and cross-tissue extrapolation gap flagged: [S5] ex vivo mechanics has not been measured in human relapsing dermis.
Leading Candidate Hypothesis: Persistent dermal matrix crosslinking traps resident memory cells post-withdrawal.

### Step 9: Preliminary Intervention Candidates
Provisional target: LOXL2 local modulation to interrupt maintenance.

### Turn 2B Self-Audit Footer
- Step 7 proposals strictly quarantined from evidence-backed claims? Yes
- Bridge B contains an explicit equation/threshold/boundary condition with units? Yes
- Single strongest Quarantined Step 7 Proposal flagged for Wildcard Seat? Yes — Proposal W1 (Viscoelastic Percolation Trap)
- Cross-disease/tissue/species extrapolations explicitly flagged in Step 8? Yes
- Any rule skipped or compressed? None
"""

VALID_CRITIQUE_2A = """# ENGINE 2 STAGE 2A: BLINDED INDEPENDENT ASSESSMENT

1. Independent Anti-Anchoring Disconfirmation Search:
- [C1] Kim et al. (2025) PMID:39111111 — "Residual serum drug half-life explained 70% of early remission variability." (Inspected)
- [C2] Alvarez et al. (2026) NCT05999999 — "Anti-fibrotic adjunct failed to delay clinical relapse (HR=0.98)." (Discovered)

2. Blind Baseline Read:
(a) Combined evidence points to pharmacokinetic washout variability.
(b) Simplest non-novel explanation: Residual mAb trough concentration and baseline severity confounding explain relapse timing without invoking a new tissue mechanism.
(c) Competing causal mechanisms: Slow drug clearance vs resident T-cell persistence.
(d) Key missing evidence: Paired drug trough levels at week 12.
(e) Novelty warranted only if PK washout is controlled.
"""

VALID_CRITIQUE_PART1 = """# ENGINE 2 CRITIQUE HANDOFF — PART 1 (CAUSAL MODELS & NOVELTY)

Stage 2A Disconfirmation Additions: [C1] (PK washout) and [C2] (failed anti-fibrotic trial).

### Step 11: Formal Causal Inference Architecture & Competing Models
- Causal Path: X -> M -> Y
- Confounders (C): Baseline PASI severity score and prior biologic exposure from [S1] cohort.
- Colliders (S): Responder-only withdrawal enrollment gating in [S1] cohort.
- Biomarker vs. Driver Audit: Bulk IL17A is a non-causal epiphenomenon; matrix stiffness requires do(M) evidence.
- Attractor & Feedback Audit: Bidirectional feedback arm lacks washout perturbation evidence; loop stripped.

| Row | Model 1 (Leading) | Model 2 (Simpler/Null) | Model 3 (Mandatory Wildcard Seat — W1) |
| :--- | :--- | :--- | :--- |
| DAG | X -> ECM -> Y | PK trough -> Y | X -> Percolation Trap -> Y |

### Step 12: Functional-Synonym Prior-Art Review & Four-Axis Novelty Profile
- Conceptual Novelty: Potentially Underexplored
- Mechanistic Novelty: Candidate Novelty
- Empirical Novelty: Incremental Extension
- Translational Novelty: Potentially Underexplored
Overall Calibrated Label: Potentially Underexplored

### Stage 2B-1 Self-Audit Footer
- Stage 2A [C#] additions & blind disagreements summarized? Yes
- Concrete Artifact 1 cohort variables named for Confounders (C) and Colliders (S)? Yes
- Model 3 Wildcard Seat assigned to Quarantined Step 7 proposal? Yes — Proposal W1
- Step 12 live functional-synonym prior-art/patent search executed (or Mandatory Engine 3 Prior-Art Handoff emitted)? Yes
- Any rule skipped or compressed? None
"""

VALID_CRITIQUE_PART2 = """# ENGINE 2 CRITIQUE HANDOFF — PART 2 (FEASIBILITY, REPAIR & VERDICT)

### Step 13: Biophysical, Pharmacological & Biological Reality Pruning (Split Verdict Rule)
| Reality Dimension | Assessment | Split Verdict Label |
| :--- | :--- | :--- |
| Subcellular / Compartment Topology | Extracellular matrix localization confirmed via HPA/UniProt | Demonstrated |
| Tissue & Cell-Type Expression Presence | Dermal fibroblast expression confirmed (GTEx TPM=48) | Demonstrated |
| Concentration / Affinity Scale & Python Check | Free tissue exposure vs IC50 unmeasured | Unmeasured White Space |
| Timescale Match | Matrix turnover (weeks) matches relapse window | Supported Extrapolation |
| Human Orthology & Conservation | 94% human-mouse ortholog identity | Demonstrated |
| Prior-Art & Safety Red Flags | No severe openFDA safety block | Unresolved |
| Human Genetic Triangulation (5R) | Open Targets L2G neutral; no opposite Mendelian phenocopy | Unmeasured White Space |

Note: [C2] indicates a Hard Violation only for systemic broad-spectrum inhibition, not localized niche remodeling.

### Step 13.5: Steelman & Minimal Viable Repair
Steelman: Localized dermal niche stiffness persists independently of systemic cytokines.
Minimal Viable Repair: Restrict target node to dermal papillary niche rather than systemic fibrosis; repaired model survives.

### Step 14: Independent Adversarial Summary (7 Stress Points)
1. Weakest causal link: Mechanical-to-Trm signaling step.
2. Strongest simpler alternative: mAb PK washout [C1].
3. Most fragile assumption: Free local concentration (Unmeasured White Space).
4. Primary confounding/artifact risk: Responder-only gating collider.
5. Closest prior art: [C2].
6. Primary biophysical failure point: Systemic delivery toxicity (repaired in Step 13.5).
7. Survival Verdict: Model 1 (repaired) and Model 3 (Wildcard) survive to Engine 3.

### Stage 2B-2 Self-Audit Footer
- Step 13 6-Point Biological Reality Audit + 5R Genetic Triangulation completed, separating Hard Violation from Unmeasured White Space? Yes
- Step 13.5 Steelman + Minimal Viable Repair completed before any rejection (with Evidence-Symmetry Guardrail applied)? Yes
- All 7 Stress Points answered in Step 14? Yes
- Any rule skipped or compressed? None
"""

VALID_AUDIT_TURN1 = """# ENGINE 3 TURN 1: STEP 17 LIVE CITATION, QUOTE, PRIOR-ART & LOG AUDIT

| ID | Cited Claim & Verbatim Quote/Metric | Live Search Result | Retrieved URL | Support Verdict | Action Taken |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [S1] | Relapse in 42% by week 16 | Smith et al. (2024) | https://pubmed.ncbi.nlm.nih.gov/38000001/ | Verified Match | Retained |
| [S3] | Bulk IL17A AUC=0.52 | Patel et al. (2024) | https://doi.org/10.1000/null | UNVERIFIED — Paywall or Snippet Truncated | Barred from primary Turn 2 support |
| [C1] | Residual serum half-life | Kim et al. (2025) | https://pubmed.ncbi.nlm.nih.gov/39111111/ | Verified Match | Retained |

2. Execution Log Honesty Check: All Analysed claims backed by logged Python outputs.
3. Bounded Scientific Repair & Prior-Art Handoff: Logged [P1] https://pubmed.ncbi.nlm.nih.gov/36000009/.
4. Survival Check: Core Model 1 and Model 3 claims survive; [S3] is paywall-truncated and excluded from primary Turn 2 proof.

### Turn 1 Self-Audit Footer
- Every Verified Match row includes a real Retrieved URL? Yes
- Paywall/snippet-truncated items separated cleanly from Mismatched-Contradicted items, and all UNVERIFIED items barred from primary Turn 2 support? Yes
- Engine 2 Mandatory Prior-Art / Physicochemical Handoff executed (if present)? Yes
- Unlogged Analysed claims downgraded? None found
"""

VALID_VALIDATION_PART1 = """# ENGINE 3 VALIDATION — PART 1 (EXPERIMENTAL DESIGN & LABELS)

### Step 15: Information-Theoretic Experimental Selection
#### A. Multi-Model Discrimination Matrix
| Candidate Test / Portal Lookup | Prediction: Model 1 (Leading) | Prediction: Model 2 (Simpler/Null) | Prediction: Model 3 (Wildcard/Alt) | Models Separated | Tier |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Test #1A: GSE200100 Paired RNA-seq | LOXL2/COL1A1 elevated | Null after PK adjustment | Percolation signature up | M1 vs M2 vs M3 | Tier 0 |

Test #1A Protocol: GSE200100 paired responder reanalysis (Code-First Python), locked Pre-Registered Pass/Fail Cutoff: >=2 of 2 Model 1 genes log2FC > 0.75, padj < 0.05.
Test #1B Triangulation: Human Protein Atlas dermal fibroblast protein expression check.
Negative-Control & Background Specificity Calibration: Locked null negative-control panel (ACTB, GAPDH) must remain |log2FC| < 0.3 plus matched-background permutation rank p < 0.05.
Note: [S3] was excluded as UNVERIFIED from primary support.

#### B. Formal Falsification Protocol
1. Cross-Species Dimensional Scaling Gate: Rescale human dermal thickness (1500 um) to mouse back skin (250 um).
2. Node-Decoupling Rule: Include local dermal-only comparator arm to decouple skin niche from draining lymph node.
3. Quantitative Falsification Boundary: Failure to shift relapse hazard by >=30% rejects Model 1.
4. Independent Replication & Washout Durability: Verify post-clearance washout >5 half-lives.
5. Explicit Decision Branches: Outcome A (proceed to Test #2), Outcome B (falsify Model 1), Outcome C (inconclusive — calibrate assay).

### Step 16: Cross-Cutting Evidence Calibration Labels
- Core niche persistence claim: Mechanistically Plausible Untested Hypothesis.

### Turn 2A Self-Audit Footer
- Zero UNVERIFIED Turn 1 claims used as primary support? Yes
- Test #1A/#1B uses a zero-cost dataset/portal NEVER used in Engine 1 with exact ID, metric name, Negative-Control Calibration, locked Pass/Fail cutoff, and GEO2R Feasibility Guardrail checked (if applicable)? Yes
- Cross-Species Dimensional Scaling Gate and Node-Decoupling Rule checked in Step 15B? Yes
- Any rule skipped or compressed? None
"""

VALID_VALIDATION_PART2 = """# ENGINE 3 VALIDATION — PART 2 (SCORECARD, RULING & HANDOFF)

### Step 18: Anchored Multi-Dimensional Candidate Evaluation (Two-Block 0-3 Scorecard)
Block A and Block B are kept separate and never summed or averaged.

**Block A — Epistemic Maturity Profile (Model 1)**
- 1. Evidence Quality: 2
- 2. Reproducibility: 1
- 5. Formal Causal Support: 1
- 8. Safety & Selectivity Margins: 2

**Block B — Discovery Upside Profile (Model 1)**
- 3. Novelty Profile: 2
- 4. Explanatory & Discriminating Power: 2
- 6. Feasibility of Falsification: 3
- 7. Biophysical & Translational Viability: 2
- 9. Expected Information Gain (EIG): 3

### Step 19: Final Rulings
1. Publication-Readiness Status: Further verification required
2. Final Scientific Decision: Advance

# ADVANCE EXECUTION BRIEF
- Surviving Hypothesis & Epistemic Label: Localized dermal ECM remodeling (Mechanistically Plausible Untested Hypothesis).
- Scope Shift / Reframing Audit: Narrowed from systemic fibrosis to local papillary dermis niche per Step 13.5 repair.
- Winning Orthogonal Sieve: Test #1A GSE200100 + Test #1B HPA protein check.

### Turn 2B Self-Audit Footer
- Block A and Block B kept separate (not averaged or summed)? Yes
- Dimension 1 hard-capped at 1 if no full text was retrieved for the core target-context claim? N/A
- Scope Shift / Reframing Audit included in Final Handoff Section? Yes
- Matching Final Handoff Section (and test1_protocol.lock.json if ADVANCE) included cleanly? Yes
- Any rule skipped or compressed? None
"""

VALID_PARKED_LEAD_SECTION = """
# PARKED LEAD RECORD
- Hypothesis Status: NOT FALSIFIED — Untested with Available Data
- Parked Hypothesis & Epistemic Label: Localized dermal ECM remodeling (Mechanistically Plausible Untested Hypothesis); no Hard Violation found in Step 13.5.
- Why Untestable In Silico: Engine 4 returned INVALID / QC FAILED because whole-tissue bulk cohorts dilute the target cells below 5% and lack responder metadata.
- Next Decisive Test: Paired organ-culture assay (n >= 6 donors) with locked falsification criterion.
- Re-Entry Trigger: Release of a cell-type-resolved cohort with responder labels.
"""

VALIDATION_PART2_PARK = VALID_VALIDATION_PART2.replace(
    "2. Final Scientific Decision: Advance", "2. Final Scientific Decision: Park"
).split("# ADVANCE EXECUTION BRIEF")[0] + VALID_PARKED_LEAD_SECTION + """
### Turn 2B Self-Audit Footer
- Block A and Block B kept separate (not averaged or summed)? Yes
- Dimension 1 hard-capped at 1 if no full text was retrieved for the core target-context claim? N/A
- Scope Shift / Reframing Audit included in Final Handoff Section? N/A
- Matching Final Handoff Section (and test1_protocol.lock.json if ADVANCE) included cleanly? Yes
- Any rule skipped or compressed? None
"""

VALID_LOCKFILE = {
    "round": 1,
    "hypothesis_id": "Model 1",
    "test_1a_source": "GSE200100",
    "test_1b_triangulation": "HPA dermal IHC",
    "contrast_direction": "Relapse / Remission",
    "validity_gate": {
        "applicable": True,
        "marker": "IL17A",
        "criterion": "log2FC > 1.0 and padj < 0.05",
    },
    "negative_control_calibration": {
        "method": "null_panel",
        "markers_or_n_perm": ["ACTB", "GAPDH"],
        "criterion": "|log2FC| < 0.3",
    },
    "locked_panels": {
        "model_1": ["LOXL2", "COL1A1"],
        "model_2_null": ["PK_TROUGH"],
        "model_3_covariates": ["TNC"],
    },
    "pass_cutoff": "2/2 Model 1 genes log2FC > 0.75, padj < 0.05",
    "fail_cutoff": "0/2 Model 1 genes pass",
}

VALID_ARTIFACT_4 = """# ARTIFACT 4: TEST #1 PRE-REGISTERED GRADING REPORT

### Step 20: Input Integrity, Contrast Direction, Validity Gate & Negative-Control Audit
1. File / Input Inventory: Parsed `data/test_1/gse200100_paired.tsv` via `grade_test1.py` (18,420 rows).
2. Contrast Direction Verification: Confirmed Relapse / Remission positive log2FC via metadata and IL17A positive control.
3. VALIDITY GATE = PASS
4. SPECIFICITY CALIBRATION = PASS

### Step 21: Pre-Registered Target Extraction Table
| Panel | Biological ID | Source File / Contrast | Raw Value | Direction-Verified Value | Significance | Pre-Registered Criterion | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Validity Gate | IL17A | gse200100_paired.tsv | +2.10 | +2.10 | padj=0.001 | log2FC > 1.0, padj < 0.05 | PASS |
| Model 1 | LOXL2 | gse200100_paired.tsv | +1.25 | +1.25 | padj=0.004 | log2FC > 0.75, padj < 0.05 | PASS |
| Model 1 | COL1A1 | gse200100_paired.tsv | +1.05 | +1.05 | padj=0.012 | log2FC > 0.75, padj < 0.05 | PASS |
| Model 2 | PK_TROUGH | clinical_meta.tsv | -0.10 | -0.10 | p=0.72 | Null | PASS |
| Model 3 | TNC | gse200100_paired.tsv | +0.42 | +0.42 | padj=0.18 | Exploratory covariate | FAIL |
| Control | ACTB | gse200100_paired.tsv | +0.05 | +0.05 | padj=0.91 | |log2FC| < 0.3 | PASS |
| Control | GAPDH | gse200100_paired.tsv | -0.04 | -0.04 | padj=0.94 | |log2FC| < 0.3 | PASS |

### Step 22: Locked Cutoff Adjudication & Epistemic Update
1. Exact Rule Check: 2/2 Model 1 genes passed; Validity Gate passed; Negative Controls passed.
2. Official Test #1 Verdict: **PASS — Model 1 Supported (Proceed to Test #2 Bridge)**
3. Epistemic Status Update: Analysed (Multi-Cohort / Cross-Modal Triangulated — Passed). Does not prove direct wet-lab causality.

### Step 23: Fallback-Dataset, Unpaired-GEO2R Stop Rule & Next Move
Updated `artifacts/discovery_ledger.md` and emitted `collaborator_pitch.md`.

### Grading Self-Audit Footer
- All reported numbers parsed directly from uploaded files/pasted outputs via script (zero invented values)? Yes
- Contrast sign / direction of effect verified explicitly before grading? Yes
- Locked Pass/Fail cutoffs and Negative-Control Calibration applied verbatim without moving goalposts or adding rescue genes? Yes
- Exploratory observations (if any) strictly quarantined outside the official verdict? None
- Any rule skipped or compressed? None
"""


class TestCheckArtifact(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.round_dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, content: str) -> Path:
        p = self.round_dir / name
        p.write_text(content, encoding="utf-8")
        return p

    def test_all_11_valid_fixtures_pass(self) -> None:
        (self.round_dir / "test1_protocol.lock.json").write_text(
            json.dumps(VALID_LOCKFILE), encoding="utf-8"
        )
        fixtures = [
            ("target_problem", "target_problem.md", VALID_TARGET_PROBLEM),
            ("artifact_1", "artifact_1.md", VALID_ARTIFACT_1),
            ("artifact_2a", "artifact_2a.md", VALID_ARTIFACT_2A),
            ("artifact_2b", "artifact_2b.md", VALID_ARTIFACT_2B),
            ("critique_2a", "critique_2a.md", VALID_CRITIQUE_2A),
            ("critique_part1", "critique_part1.md", VALID_CRITIQUE_PART1),
            ("critique_part2", "critique_part2.md", VALID_CRITIQUE_PART2),
            ("audit_turn1", "audit_turn1.md", VALID_AUDIT_TURN1),
            ("validation_part1", "validation_part1.md", VALID_VALIDATION_PART1),
            ("validation_part2", "validation_part2.md", VALID_VALIDATION_PART2),
            ("artifact_4_grade", "artifact_4_grade.md", VALID_ARTIFACT_4),
        ]
        for stage, fname, body in fixtures:
            path = self.write(fname, body)
            res = ca.validate_artifact(stage, path, round_dir=self.round_dir)
            self.assertTrue(res["passed"], f"Expected PASS for {stage}, got errors: {res['errors']}")

    def test_target_problem_rejects_leading_mechanism(self) -> None:
        bad = VALID_TARGET_PROBLEM.replace(
            "Why do 40% of human responders relapse within 12 weeks of IL-23 withdrawal while others sustain remission?",
            "Does LOXL2 matrix stiffening explain relapse after IL-23 withdrawal?",
        )
        res = ca.validate_artifact("target_problem", self.write("tp.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("TP_LEADING_QUESTION", codes)

    def test_artifact_1_catches_blinding_leak_and_long_quote(self) -> None:
        long_quote = " ".join(["word"] * 28)
        bad = VALID_ARTIFACT_1.replace(
            '"Relapse occurred in 42% by week 16 despite cleared baseline plaques."',
            f'"{long_quote}"',
        ) + "\n## Leading Candidate Hypothesis\nECM drives relapse.\n"
        res = ca.validate_artifact("artifact_1", self.write("a1.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("A1_QUOTE_TOO_LONG", codes)
        self.assertIn("A1_BLINDING_LEAK", codes)

    def test_artifact_2b_rejects_verbal_metaphor_without_units(self) -> None:
        bad = VALID_ARTIFACT_2B.replace(
            "Reaction-diffusion retention length L = sqrt(D * tau) >= 120 um when ECM stiffness E > 15 kPa and ligand concentration C_free = 25 nM",
            "Tissue acts like a sticky sponge holding cells in place like glue",
        )
        res = ca.validate_artifact("artifact_2b", self.write("a2b.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("A2B_BRIDGE_NO_MATH", codes)

    def test_critique_2a_rejects_blinding_leak(self) -> None:
        bad = VALID_CRITIQUE_2A + "\nI disagree with Artifact 2B and the Wildcard Seat.\n"
        res = ca.validate_artifact("critique_2a", self.write("c2a.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("C2A_BLINDING_LEAK", codes)

    def test_critique_part2_catches_missing_reality_audit(self) -> None:
        bad = VALID_CRITIQUE_PART2.replace("Subcellular / Compartment Topology", "Misc Check").replace("Compartment", "Misc")
        res = ca.validate_artifact("critique_part2", self.write("cp2.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("CP2_REALITY_AUDIT", codes)

    def test_audit_turn1_rejects_verified_match_without_url(self) -> None:
        bad = VALID_AUDIT_TURN1.replace("https://pubmed.ncbi.nlm.nih.gov/38000001/", "N/A")
        res = ca.validate_artifact("audit_turn1", self.write("aud.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("AUD_MISSING_URL", codes)

    def test_validation_part1_catches_unverified_citation_leak(self) -> None:
        self.write("audit_turn1.md", VALID_AUDIT_TURN1)
        bad = VALID_VALIDATION_PART1 + "\nPrimary mechanistic rationale relies directly on [S3] bulk biomarkers.\n"
        res = ca.validate_artifact("validation_part1", self.write("vp1.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("VP1_UNVERIFIED_LEAK", codes)

    def test_validation_part2_catches_averaged_score_dim1_cap_and_round3(self) -> None:
        # Abstract-only artifact_1 (zero Retrieved rows)
        abstract_only_a1 = VALID_ARTIFACT_1.replace("Retrieved", "Inspected")
        self.write("artifact_1.md", abstract_only_a1)
        bad = (
            VALID_VALIDATION_PART2
            + "\n- Composite Score: 18/27\n"
            + "\n# ARTIFACT 3: MUTATION BRIEF (Round 3 of 2 MAX)\n"
        )
        res = ca.validate_artifact("validation_part2", self.write("vp2.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("VP2_AVERAGED_SCORE", codes)
        self.assertIn("VP2_DIM1_CAP", codes)
        self.assertIn("VP2_MUTATION_CAP", codes)

    def test_artifact_4_enforces_validity_gate_and_lockfile_ids(self) -> None:
        (self.round_dir / "test1_protocol.lock.json").write_text(
            json.dumps(VALID_LOCKFILE), encoding="utf-8"
        )
        # Drop COL1A1 from table AND set VALIDITY GATE = FAIL while claiming PASS
        bad = (
            VALID_ARTIFACT_4
            .replace("VALIDITY GATE = PASS", "VALIDITY GATE = FAIL")
            .replace("| Model 1 | COL1A1 | gse200100_paired.tsv | +1.05 | +1.05 | padj=0.012 | log2FC > 0.75, padj < 0.05 | PASS |\n", "")
        )
        res = ca.validate_artifact("artifact_4_grade", self.write("a4.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("A4_VALIDITY_VIOLATION", codes)
        self.assertIn("A4_LOCK_MISSING_ID", codes)

    def test_validation_part2_park_ruling_passes_with_complete_record(self) -> None:
        res = ca.validate_artifact("validation_part2", self.write("vp2_park.md", VALIDATION_PART2_PARK), round_dir=self.round_dir)
        self.assertTrue(res["passed"], f"Expected PASS for PARK ruling, got: {res['errors']}")

    def test_validation_part2_park_requires_status_and_fields(self) -> None:
        bad = (
            VALIDATION_PART2_PARK
            .replace("NOT FALSIFIED — Untested with Available Data", "Inconclusive")
            .replace("Re-Entry Trigger", "Later")
            .replace("Next Decisive Test", "Something")
        )
        res = ca.validate_artifact("validation_part2", self.write("vp2_park_bad.md", bad), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("VP2_PARK_NO_STATUS", codes)
        self.assertIn("VP2_PARK_NO_REENTRY", codes)
        self.assertIn("VP2_PARK_NO_NEXT_TEST", codes)

    def test_validation_part2_reject_on_invalid_test_is_flagged(self) -> None:
        base = VALID_VALIDATION_PART2.split("# ADVANCE EXECUTION BRIEF")[0].replace(
            "2. Final Scientific Decision: Advance", "2. Final Scientific Decision: Reject"
        )
        footer = VALID_VALIDATION_PART2.split("### Turn 2B Self-Audit Footer")[1]
        bad = (
            base
            + "\n# CLOSURE & POST-MORTEM RECORD\nRejected because Test #1 was INVALID / QC FAILED and data were underpowered.\n"
            + "\n### Turn 2B Self-Audit Footer"
            + footer
        )
        res = ca.validate_artifact("validation_part2", self.write("vp2_rej_bad.md", bad), round_dir=self.round_dir)
        self.assertIn("VP2_REJECT_ON_INVALID", {e["code"] for e in res["errors"]})

        good = bad.replace(
            "Rejected because Test #1 was INVALID / QC FAILED and data were underpowered.",
            "Rejected due to a verified Hard Violation (human genetics direction-of-effect contradicts the model).",
        )
        res = ca.validate_artifact("validation_part2", self.write("vp2_rej_good.md", good), round_dir=self.round_dir)
        self.assertNotIn("VP2_REJECT_ON_INVALID", {e["code"] for e in res["errors"]})

    def test_retrospective_cutoff_date_catches_future_leak(self) -> None:
        path = self.write("a1.md", VALID_ARTIFACT_1)
        res = ca.validate_artifact("artifact_1", path, round_dir=self.round_dir, cutoff_date="2023-12-31")
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("CUTOFF_T0_LEAK", codes)

    def test_retrospective_cutoff_date_not_bypassed_by_nct0_substring(self) -> None:
        issues: list[ca.Issue] = []
        ca.check_cutoff_date("Trial NCT05865041 (2025) reported results on 2026-01-15.", "2022-07-01", issues)
        self.assertIn("CUTOFF_T0_LEAK", {i.code for i in issues})
        # Genuine standalone T0 metadata line remains exempt
        issues_meta: list[ca.Issue] = []
        ca.check_cutoff_date("- **Retrospective Cutoff Date (T0):** 2022-07-01 (exclude 2024+)", "2022-07-01", issues_meta)
        self.assertEqual(issues_meta, [])

    def test_external_proposal_relative_round_dir_resolves_study_local_paths(self) -> None:
        import os
        r2_dir = Path(__file__).resolve().parents[4] / "studies" / "alopecia_areata" / "artifacts" / "round_2"
        prop = r2_dir / "vtcn1_pilot_proposal.md"
        if not prop.exists():
            self.skipTest("Migrated alopecia_areata round_2 fixtures not present")
        orig_cwd = os.getcwd()
        try:
            os.chdir(r2_dir)
            res = ca.validate_artifact("external_proposal", Path("vtcn1_pilot_proposal.md"), round_dir=Path("."))
            self.assertTrue(res["passed"], f"Expected relative round_dir '.' to resolve study local paths, got: {res['errors']}")
        finally:
            os.chdir(orig_cwd)

    def test_sdvas_audit_valid_pass_passes(self) -> None:
        valid_sdvas = """# SDVAS v2.2.1 SCIENTIFIC AUDIT REPORT

## 1. Executive Verdict
FINAL DOCUMENT VERDICT = PASS at declared level
M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE
FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked

| Component | Target | Achieved | Status |
| :--- | :--- | :--- | :--- |
| Document structure & math | A1 | A1 | Completed |
| External citations | A2 | A2 | Completed |
| Pilot scRNA reanalysis | A3 | A3 | Completed |
| Wet-lab corroboration | A4 | N/A | Not required for this release scope |

## 2. Document Classification and Audit Plan
Document class: Protocol / proposal (Mode 6 + M9). Included: M4, M5, M9; Excluded: M1 (no clinical trial data), M6, M8.

## 3. Instruction Compliance (M10)
| INS ID | Instruction | Status |
| :--- | :--- | :--- |
| INS-001 | Verify all numbers against grade_test1_results.json | Completed |

## 4. Coverage and Inspection Inventory
Inspected target proposal v1.0 (lines 1-95) and grade_test1_results.json completely.

## 5. Claim-Level Evidence Ledger
| CLM ID | Claim | SRC ID | Evidence | Status |
| :--- | :--- | :--- | :--- | :--- |
| CLM-001 | VTCN1 dropped in GSE212447 (adj -1.01, p=0.0018) | SRC-001 | E1 | Verified — raw-data/code reproduction |

## 6. Numerical and Statistical Findings
| CALC ID | Variable | Output | Status |
| :--- | :--- | :--- | :--- |
| CALC-001 | VTCN1 GSE212447 adj log2FC | -1.0140 matches -1.01 | Verified |

## 7. Methods and Specialist Modules
M9 Hypothesis Paper Rule satisfied; clinical pathology human referral noted for IHC scoring.

## 8. Data and Code Reproducibility
A3 completed via grade_test1.py and grade_test1_results.json.

## 9. Independent Reconstruction and Adversarial Review
Distinct recalculation performed; this single-model audit pass is explicitly NOT A4 human corroboration.

## 10. Issue and Discrepancy Register
| ISS ID | Severity | Finding | Status |
| :--- | :--- | :--- | :--- |
| ISS-001 | Minor | Rounded p=0.0018 vs 0.00182 | Closed |

## 11. Required Corrections
None — all mandatory criteria met.

## 12. Future Development Register
Optional: add power curve figure for Stage 2 organ culture.

## 13. Limitations, Deviations and Human-Review Gates
DEV-001: Wet-lab IHC staining awaits pathology lab execution (not required for pre-submission proposal scope).

## 14. Final Decision and Stopping Declaration
Stopping Declaration: The defined acceptance criteria for this release have been met. No unresolved critical or major defects affecting the declared scope remain. Optional future enhancements are recorded separately and do not prevent release. This version is frozen unless a defined reopening trigger occurs.

## 15. Audit Manifest and Framework Qualification
SDVAS v2.2.1; FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked.

### SDVAS Audit Self-Check Footer
- Target version, scope, and exact inspected coverage recorded without blanket unverified claims? Yes
- A0-A4 assigned per component without self-awarding A3 or A4, and Q0-Q3 reported separately? Yes
- FINAL DOCUMENT VERDICT and M10 INSTRUCTION COMPLIANCE reported separately and fail-closed? Yes
- Zero false-certification wording (guaranteed accurate, scientifically certified, fully proven)? Yes
- Any rule skipped or compressed? None
"""
        res = ca.validate_artifact("sdvas_audit", self.write("sdvas_ok.md", valid_sdvas), round_dir=self.round_dir)
        self.assertTrue(res["passed"], f"Expected valid SDVAS report to pass, got: {res['errors']}")

    def test_sdvas_audit_fail_closed_catches_violations(self) -> None:
        bad_sdvas = """# SDVAS v2.2.1 SCIENTIFIC AUDIT REPORT

## 1. Executive Verdict
FINAL DOCUMENT VERDICT = PASS at declared level
M10 INSTRUCTION COMPLIANCE = NON-COMPLIANCE
The manuscript is guaranteed accurate across A1-A2.

## 2. Document Classification and Audit Plan
Mode 1.
## 3. Instruction Compliance (M10)
INS-001 pending.
## 4. Coverage and Inspection Inventory
Partial.
## 5. Claim-Level Evidence Ledger
CLM-001 checked.
## 6. Numerical and Statistical Findings
CALC-001 checked.
## 7. Methods and Specialist Modules
M9.
## 8. Data and Code Reproducibility
A3 N/A.
## 9. Independent Reconstruction and Adversarial Review
Checked.
## 10. Issue and Discrepancy Register
| ISS ID | Severity | Finding | Status |
| :--- | :--- | :--- | :--- |
| ISS-001 | Major | Denominator mismatch | Open |
| ISS-002 | Critical | Fabricated DOI | Unresolved |
## 11. Required Corrections
Fix ISS-001 and ISS-002.
## 12. Future Development Register
None.
## 13. Limitations, Deviations and Human-Review Gates
DEV-001.
## 14. Final Decision and Stopping Declaration
Release approved.
## 15. Audit Manifest and Framework Qualification
Version 1.0.

### SDVAS Audit Self-Check Footer
- Target version, scope, and exact inspected coverage recorded without blanket unverified claims? Yes
- Any rule skipped or compressed? None
"""
        res = ca.validate_artifact("sdvas_audit", self.write("sdvas_bad.md", bad_sdvas), round_dir=self.round_dir)
        codes = {e["code"] for e in res["errors"]}
        self.assertIn("SDVAS_NO_Q_STATUS", codes)
        self.assertIn("SDVAS_FALSE_CERTIFICATION", codes)
        self.assertIn("SDVAS_PASS_WITH_NONCOMPLIANCE", codes)
        self.assertIn("SDVAS_PASS_WITH_MAJOR_ISSUE", codes)
        self.assertIn("SDVAS_PASS_WITH_CRITICAL_ISSUE", codes)
        self.assertIn("SDVAS_MISSING_STOPPING_DECLARATION", codes)

    def test_artifact_4_json_cell_count_sync_catches_drift(self) -> None:
        (self.round_dir / "test1_protocol.lock.json").write_text(
            json.dumps(VALID_LOCKFILE), encoding="utf-8"
        )
        results_json = {
            "summary_manifest": {
                "cohorts": {
                    "GSE212447": {"total_qc_cells": 62060, "n_samples": 10},
                    "GSE316832": {"total_qc_cells": 51930, "n_samples": 30},
                },
                "combined_qc_cells": 113990,
                "disqualifying_caveats": ["GSE212447 median housekeeping Spearman |r|=0.3319 >= 0.30"],
            }
        }
        (self.round_dir / "grade_test1_results.json").write_text(json.dumps(results_json), encoding="utf-8")

        drifted = VALID_ARTIFACT_4 + "\nCohort summary: GSE212447 had 62,058 QC cells (combined 113,988 QC cells).\n"
        res_bad = ca.validate_artifact("artifact_4_grade", self.write("a4_drift.md", drifted), round_dir=self.round_dir)
        self.assertIn("A4_JSON_CELL_COUNT_MISMATCH", {e["code"] for e in res_bad["errors"]})

        exact = VALID_ARTIFACT_4 + "\nCohort summary: GSE212447 had 62,060 QC cells (combined 113,990 QC cells).\n"
        res_ok = ca.validate_artifact("artifact_4_grade", self.write("a4_exact.md", exact), round_dir=self.round_dir)
        self.assertTrue(res_ok["passed"], f"Expected exact JSON match to pass, got: {res_ok['errors']}")

    def test_external_proposal_valid_and_regression_suite(self) -> None:
        # Setup canonical citations.json, grade_test1_results.json, and pilot_feasibility.json
        local_paper = self.round_dir / "pmc11189182.txt"
        local_paper.write_text("full text", encoding="utf-8")

        citations = {
            "round": 2,
            "citations": [
                {
                    "id": "PMID 42311104",
                    "exact_title": "Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence.",
                    "authors_short": "Kim et al.",
                    "journal": "J Invest Dermatol",
                    "year": 2026,
                    "access_state": "Abstract Only",
                    "local_path": None,
                },
                {
                    "id": "PMC11189182",
                    "exact_title": "Transcriptomic profiling of human hair follicles identifies novel immune-regulatory pathways.",
                    "authors_short": "Pye et al.",
                    "journal": "PLoS One",
                    "year": 2024,
                    "access_state": "Retrieved Local Full Text",
                    "local_path": str(local_paper),
                },
                {
                    "id": "PMC11942993",
                    "exact_title": "Baricitinib improves beard hair regrowth in adults with severe alopecia areata.",
                    "authors_short": "King et al.",
                    "journal": "J Am Acad Dermatol",
                    "year": 2025,
                    "access_state": "Retrieved Live OA (not archived locally)",
                    "local_path": None,
                },
            ],
        }
        results_json = {
            "summary_manifest": {
                "cohorts": {
                    "GSE212447": {"total_qc_cells": 62060, "n_samples": 10},
                    "GSE316832": {"total_qc_cells": 51930, "n_samples": 30},
                },
                "combined_qc_cells": 113990,
                "disqualifying_caveats": ["GSE212447 housekeeping Spearman |r|=0.3319 >= 0.30"],
            }
        }
        feasibility_ok = {
            "power_mde": {"stage1_n_per_group": 10, "alpha_bonf": 0.0167, "mde_sd_80pct": 1.62},
            "tissue_budget": {"required_follicles_per_donor": 36, "max_single_donor_yield": 48, "feasible": True},
            "decision_partition": {"states": ["GO", "INDETERMINATE", "KILL"], "dead_zones": 0},
        }
        (self.round_dir / "citations.json").write_text(json.dumps(citations), encoding="utf-8")
        (self.round_dir / "grade_test1_results.json").write_text(json.dumps(results_json), encoding="utf-8")
        (self.round_dir / "pilot_feasibility.json").write_text(json.dumps(feasibility_ok), encoding="utf-8")

        valid_prop = """# Wet-Lab Pilot Proposal (v1.1)

## 1. Rationale & Exploratory Screen
Round 2 scRNA-seq across GSE316832 (51,930 QC cells) and GSE212447 (62,060 QC cells; combined 113,990 QC cells) was ruled `INVALID / QC FAILED` (including failed housekeeping Spearman |r| = 0.3319 >= 0.30 in GSE212447). Supporting context includes PMID 42311104, PMC11189182, and PMC11942993 (Retrieved Live OA).

## 2. Stage 1 FFPE RNAscope/IF & Feasibility
Calibrated 80% power MDE is 1.62 SD at alpha=0.0167; clinical inclusion requires a 4-week topical and 12-week systemic JAKi/steroid washout under IRB-approved Helsinki protocols.
- **GO**: Verified bulb expression and significant downregulation.
- **INDETERMINATE / EXPAND**: Mid-range signal requiring donor expansion.
- **KILL**: Target absent from anagen bulb or reversed direction.

## 5. Verified References
1. Kim et al. (2026). Long-term particulate matter exposure and risk of alopecia areata: a nationwide epidemiological study with preliminary in vitro evidence. J Invest Dermatol. PMID 42311104. [Abstract Only]
2. Pye et al. (2024). Transcriptomic profiling of human hair follicles identifies novel immune-regulatory pathways. PLoS One. PMC11189182. [Retrieved Local Full Text]
3. King et al. (2025). Baricitinib improves beard hair regrowth in adults with severe alopecia areata. J Am Acad Dermatol. PMC11942993. [Retrieved Live OA (not archived locally)]
4. GEO datasets: GSE316832 and GSE212447.
"""
        res_ok = ca.validate_artifact("external_proposal", self.write("prop_ok.md", valid_prop), round_dir=self.round_dir)
        self.assertTrue(res_ok["passed"], f"Expected valid external_proposal to pass, got: {res_ok['errors']}")

        # Regression failure fixture catching ISS-001..ISS-010 classes simultaneously
        feasibility_bad = dict(feasibility_ok, tissue_budget={"required_follicles_per_donor": 108, "max_single_donor_yield": 48, "feasible": False})
        (self.round_dir / "pilot_feasibility.json").write_text(json.dumps(feasibility_bad), encoding="utf-8")

        bad_prop = """# Wet-Lab Pilot Proposal (v1.0 Bad)

## 1. Rationale
Exploratory analysis of GSE212447 (62,058 QC cells; combined 113,988 QC cells) is guaranteed accurate. Also see PMID 18160967 and PMC11942993 (archived locally).

## 2. Stage 1 FFPE RNAscope
- **GO**: p < 0.05.
- **KILL**: p >= 0.05.

## 5. Verified References
1. Kim et al. (2026). Particulate matter induces ROS and IL-15RA... PMID 42311104.
2. King et al. (2025). Baricitinib improves beard hair regrowth in adults with severe alopecia areata. PMC11942993.
3. GSE212447.
"""
        res_bad = ca.validate_artifact("external_proposal", self.write("prop_bad.md", bad_prop), round_dir=self.round_dir)
        codes = {e["code"] for e in res_bad["errors"]}
        for expected_code in (
            "EXT_ORPHAN_CITATION",
            "EXT_TRUNCATED_TITLE",
            "EXT_TITLE_MISMATCH",
            "EXT_UNARCHIVED_LOCAL_CLAIM",
            "EXT_JSON_CELL_COUNT_MISMATCH",
            "EXT_OMITTED_QC_CAVEAT",
            "EXT_INFEASIBLE_TISSUE_BUDGET",
            "EXT_NO_POWER_MDE",
            "EXT_INCOMPLETE_DECISION_PARTITION",
            "EXT_MISSING_CLINICAL_GOVERNANCE",
            "EXT_FALSE_CERTIFICATION",
        ):
            self.assertIn(expected_code, codes, f"Missing expected error code {expected_code}; got {codes}")

    def test_external_manuscript_and_peer_review_gates(self) -> None:
        valid_ms = """# Clean Calibrated Preprint Title

**ORCID:** [0009-0008-2340-5269](https://orcid.org/0009-0008-2340-5269)

## Abstract
**Results:** The tested bulk contrasts did not detect a persistent group-level signal at Week 48 (mean +0.086, 95% CI [-0.10, +0.27]). Stage 2 was ruled `INVALID / QC FAILED`; secondary single-cell findings are strictly exploratory [1].

## 1. Introduction
Background citing clinical trials and Lipsitch negative-control principles [1].

## 2. Methods
Statistical specification with exact locked parameters [1].

## 3. Results
Across-study crawl-out cohorts showed lower FOLR2 detection than the enzymatic comparator, consistent with under-recovery.

## 4. Discussion
We outline two proposed prospective falsification protocols (`Test #2A` and `Test #2B`) for future wet-lab testing.

## 5. Data and Code Availability
Archived at Zenodo DOI 10.5281/zenodo.25612751.

## 6. References
1. Lipsitch M et al. (2010). Negative controls: a tool for detecting confounding and bias in observational studies. Epidemiology. PMID:20335814.
"""
        res_ok = ca.validate_artifact("external_manuscript", self.write("ms_ok.md", valid_ms), round_dir=self.round_dir)
        self.assertTrue(res_ok["passed"], f"Expected clean manuscript to pass, got: {res_ok['errors']}")

        # Bad manuscript triggering overclaim, unregistered Tier-2 pre-reg, uncited Lipsitch, path leak, internal tag, out-of-range cite
        bundle_code = self.round_dir / "zenodo_bundle" / "code"
        bundle_code.mkdir(parents=True, exist_ok=True)
        (bundle_code / "leaky_script.py").write_text('ROOT = r"C:\\Users\\alice\\repo"\n', encoding="utf-8")
        bundle_ms = self.round_dir / "zenodo_bundle" / "manuscript"
        bundle_ms.mkdir(parents=True, exist_ok=True)
        (bundle_ms / "manuscript_biorxiv.md").write_text("![Fig 1](figures/fig1.png)\n", encoding="utf-8")
        (self.round_dir / "zenodo_bundle" / "SHA256SUMS.txt").write_text("0" * 64 + "  code/leaky_script.py\n", encoding="utf-8")

        bad_ms = """# Overclaimed Draft

## Abstract
Continuous therapy refuted bulk DC persistence and completely normalized ZIST [S8] [9].

## 1. Introduction
Using Lipsitch Negative-Control Calibration with `[ZENODO_DOI_PLACEHOLDER]`.

## 2. Methods
Ran script from C:\\Users\\alice\\project.

## 3. Results
48-hour crawl-out proved physically blind to macrophages.

## 4. Discussion
We pre-register two Tier-2 wet-lab falsifiers without any registry link.
Falsification boundary: adjusted HR <= 1.25 (p > 0.10, AUC <= 0.58).

## 5. Data and Code Availability
See code.

## 6. References
1. Smith et al. (2025). Example paper.
"""
        res_bad = ca.validate_artifact("external_manuscript", self.write("ms_bad.md", bad_ms), round_dir=self.round_dir)
        codes = {e["code"] for e in res_bad["errors"]}
        for expected in (
            "MS_DOI_PLACEHOLDER",
            "MS_HARDCODED_LOCAL_PATH",
            "MS_INTERNAL_TAG_LEAK",
            "MS_OVERCLAIM_REFUTES",
            "MS_OVERCLAIM_PROTOCOL_PROOF",
            "MS_UNREGISTERED_PREREG_CLAIM",
            "MS_UNCITED_LIPSITCH",
            "MS_CITATION_INDEX_OUT_OF_RANGE",
            "MS_BUNDLE_CODE_HARDCODED_PATH",
            "MS_INVALID_NULL_PVAL_FALSIFICATION",
            "MS_BUNDLE_BROKEN_FIGURE_LINK",
            "MS_BUNDLE_SHA256_MISMATCH",
            "MS_BUNDLE_SHA256_UNLISTED",
        ):
            self.assertIn(expected, codes, f"Missing expected manuscript gate code {expected}; got {codes}")

        valid_pr = """# INDEPENDENT ADVERSARIAL PEER REVIEW REPORT (STAGE 5.5)

## 1. Executive Assessment & Decision
PEER REVIEW DECISION = MINOR REVISION

## 2. Seven-Axis Review Matrix
| Axis | Rating | Notes |
| :--- | :---: | :--- |
| 1. Clinical Scope | Pass | Verified |

## 3. Major Concerns (Blocking Revision Required)
None.

## 4. Minor Concerns & Presentation Improvements
- `REV-MIN-001`: Slightly increase table font size.

## 5. Standalone Archive & Reproducibility Spot-Check
Verified clean-room execution and GSM manifest.

### Peer Review Self-Check Footer
- Audited strictly blind to internal discovery-round drafts and SDVAS reports? Yes
- All 7 adversarial review axes interrogated with concrete locators? Yes
- Fail-closed decision obeyed (`ACCEPT` only if zero open `REV-MAJ-###` concerns)? Yes
- Any rule skipped or compressed? None
"""
        pr_ok = ca.validate_artifact("peer_review", self.write("pr_ok.md", valid_pr), round_dir=self.round_dir)
        self.assertTrue(pr_ok["passed"], f"Expected valid peer review to pass, got: {pr_ok['errors']}")

        bad_pr = valid_pr.replace("MINOR REVISION", "ACCEPT").replace("None.", "- `REV-MAJ-001`: Unresolved overclaim in Abstract.")
        pr_bad = ca.validate_artifact("peer_review", self.write("pr_bad.md", bad_pr), round_dir=self.round_dir)
        self.assertIn("PR_ACCEPT_WITH_MAJOR_CONCERN", {e["code"] for e in pr_bad["errors"]})

    def test_v18_semantic_gates_bridge_ratio_biophysics_exec_and_feasibility_probe(self) -> None:
        # 1. Superficial bare-% ratio ("50% drop in A/B ratio") must fail A2B_BRIDGE_NO_MATH
        superficial = VALID_ARTIFACT_2B.replace(
            "Reaction-diffusion retention length L = sqrt(D * tau) >= 120 um when ECM stiffness E > 15 kPa and ligand concentration C_free = 25 nM (FREE PARAMETER verified via biophysics_check.py).",
            "We expect a 50% drop in A/B ratio.",
        )
        res_ratio = ca.validate_artifact("artifact_2b", self.write("a2b_ratio.md", superficial), round_dir=self.round_dir)
        self.assertIn("A2B_BRIDGE_NO_MATH", {e["code"] for e in res_ratio["errors"]})

        # 2. Broken biophysics_check.py fails A2B_BIOPHYSICS_SCRIPT_FAILED
        (self.round_dir / "biophysics_check.py").write_text("raise RuntimeError('unit mismatch')\n", encoding="utf-8")
        res_bio = ca.validate_artifact("artifact_2b", self.write("artifact_2b.md", VALID_ARTIFACT_2B), round_dir=self.round_dir)
        self.assertIn("A2B_BIOPHYSICS_SCRIPT_FAILED", {e["code"] for e in res_bio["errors"]})
        (self.round_dir / "biophysics_check.py").write_text("print('L=120 um OK')\n", encoding="utf-8")
        res_bio_ok = ca.validate_artifact("artifact_2b", self.round_dir / "artifact_2b.md", round_dir=self.round_dir)
        self.assertTrue(res_bio_ok["passed"], res_bio_ok["errors"])

        # 3. ADVANCE under require_manifest=True requires test1_feasibility_probe.json
        (self.round_dir / "test1_protocol.lock.json").write_text(json.dumps(VALID_LOCKFILE), encoding="utf-8")
        (self.round_dir / "validation_scorecard.manifest.json").write_text(
            json.dumps(
                {
                    "block_a": {"dim1_evidence_quality": 2, "dim2_reproducibility": 2, "dim5_formal_causal_support": 1, "dim8_safety_selectivity_margins": 2},
                    "block_b": {"dim3_novelty_profile": 3, "dim4_explanatory_discriminating_power": 2, "dim6_feasibility_of_falsification": 3, "dim7_biophysical_translational_viability": 2, "dim9_expected_information_gain": 3},
                    "primary_support_ids": ["[S1]"],
                    "final_decision": "ADVANCE",
                    "handoff_file": "advance_brief.md",
                }
            ),
            encoding="utf-8",
        )
        vp2_path = self.write("validation_part2.md", VALID_VALIDATION_PART2)
        res_no_probe = ca.validate_artifact("validation_part2", vp2_path, round_dir=self.round_dir, require_manifest=True)
        self.assertIn("LOCKFILE_MISSING_FEASIBILITY_PROBE", {e["code"] for e in res_no_probe["errors"]})

        # 4. Stage 2B-2a intermediate reality audit JSON validates cleanly via check_artifact
        ra_ok = self.round_dir / "critique_2b2a_reality_audit.json"
        ra_ok.write_text(
            json.dumps(
                {
                    "reality_audit_evidence": {
                        k: {"verdict": "Supported Extrapolation", "database_or_tool": "HPA / GTEx / Open Targets", "record_id_or_metric": "Verified"}
                        for k in ca.schema_models.MANDATORY_REALITY_KEYS
                    },
                    "biophysics_check_ran": True,
                    "biophysics_check_exit_code": 0,
                }
            ),
            encoding="utf-8",
        )
        res_ra = ca.validate_artifact("critique_2b2a_reality_audit", ra_ok, round_dir=self.round_dir)
        self.assertTrue(res_ra["passed"], res_ra["errors"])

    def test_v181_biophysics_free_parameter_sensitivity_sweep_gate(self) -> None:
        a2b_man = {
            "schema_version": "1.8",
            "active_lens": "Standard",
            "leading_hypothesis": {
                "name": "ECM Trap",
                "exposure_X": "Withdrawal",
                "mediator_M": "ECM steric exclusion",
                "outcome_Y": "Relapse",
                "target_genes_or_nodes": ["LOXL2"],
            },
            "bridge_b": {"equation": "L = sqrt(D * tau) >= 120 um", "variables_with_units": ["L=120 um"], "biophysics_script": "biophysics_check.py"},
            "wildcard_proposal": {"name": "W1", "mediator_M": "Percolation", "is_quarantined": True, "falsifiable_prediction": "P"},
            "cited_source_ids": ["[S1]"],
        }
        (self.round_dir / "artifact_2b.manifest.json").write_text(json.dumps(a2b_man), encoding="utf-8")
        a2b_p = self.write("artifact_2b.md", VALID_ARTIFACT_2B)

        # Free parameter without 0.1x-10x sweep -> fails A2B_BIOPHYSICS_NO_SENSITIVITY_SWEEP
        (self.round_dir / "biophysics_check.py").write_text(
            "D = 10.0  # FREE PARAMETER\nprint('L =', (D * 1440)**0.5, 'um')\n",
            encoding="utf-8",
        )
        res_no_sweep = ca.validate_artifact("artifact_2b", a2b_p, round_dir=self.round_dir, require_manifest=True)
        self.assertIn("A2B_BIOPHYSICS_NO_SENSITIVITY_SWEEP", {e["code"] for e in res_no_sweep["errors"]})

        # Sweep printing SENSITIVITY: IMPOSSIBLE -> fails A2B_BIOPHYSICS_IMPOSSIBLE
        (self.round_dir / "biophysics_check.py").write_text(
            "D = 10.0  # FREE PARAMETER\nfor s in (0.1, 1.0, 10.0): print(f'{s}x')\nprint('SENSITIVITY: IMPOSSIBLE')\n",
            encoding="utf-8",
        )
        res_imp = ca.validate_artifact("artifact_2b", a2b_p, round_dir=self.round_dir, require_manifest=True)
        self.assertIn("A2B_BIOPHYSICS_IMPOSSIBLE", {e["code"] for e in res_imp["errors"]})

        # Proper 0.1x-10x sweep printing SENSITIVITY: KNIFE_EDGE -> passes cleanly
        (self.round_dir / "biophysics_check.py").write_text(
            "D = 10.0  # FREE PARAMETER\nfor s in (0.1, 1.0, 10.0): print(f'{s}x -> {D*s}')\nprint('SENSITIVITY: KNIFE_EDGE')\n",
            encoding="utf-8",
        )
        res_ok = ca.validate_artifact("artifact_2b", a2b_p, round_dir=self.round_dir, require_manifest=True)
        self.assertTrue(res_ok["passed"], res_ok["errors"])


if __name__ == "__main__":
    unittest.main()
