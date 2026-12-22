"""
Checkpointed, physically blinded Antigravity `run_workflow` script for
Abductive Discovery Critic v1.7 (SOTA Discovery Edition).

Invoke via Antigravity's `run_workflow` tool:
  ScriptPath: <workspace>/.agents/skills/abductive-discovery/scripts/run_discovery_round.py
  Args: {
    "study": "psoriasis_relapse", # Study slug under studies/<study>/ (null/empty falls back to legacy root artifacts/)
    "round_num": 1,
    "mode": "pre_audit",       # "pre_audit" (stops at Wait Gate #2) or "post_audit" (stops at Wait Gate #3)
    "dual_seed": true,         # True for Round 1 (Seed A + Seed B), False for Round 2 targeted mutation
    "model": "inherit",        # Default "inherit" uses the user's selected chat model for all stages
    "generator_model": null,   # Optional override for Engine 1 Researcher A (e.g., distinct family from critic)
    "critic_model": null,      # Optional override for Engine 2 Researcher B (cross-model adversarial critique)
    "validator_model": null,   # Optional override for Engine 3 Researcher C
    "require_manifest": null,  # Defaults to True for newly initialized rounds (auto-False for legacy Markdown-only rounds)
    "cutoff_date": null,       # Optional "YYYY-MM-DD" for Retrospective Time-Travel Benchmark Mode
    "max_retries": 2           # Automated deterministic check_artifact.py repair loops per stage
  }
"""

import json
import re
import subprocess
import sys
from pathlib import Path

WORKSPACE = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
VALIDATOR = WORKSPACE / ".agents" / "skills" / "abductive-discovery" / "scripts" / "check_artifact.py"

_RAW_STUDY = args.get("study")
STUDY = str(_RAW_STUDY).strip() if _RAW_STUDY is not None and str(_RAW_STUDY).strip() else None
if STUDY and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", STUDY):
    raise ValueError(f"Invalid study slug `{STUDY}`. Use letters, digits, underscores, or hyphens only.")

ROUND_NUM = int(args.get("round_num", 1))
MODE = str(args.get("mode", "pre_audit")).strip().lower()
DUAL_SEED = bool(args.get("dual_seed", ROUND_NUM == 1))
MODEL = str(args.get("model") or "inherit").strip() or "inherit"
FAST_MODEL = str(args.get("fast_model") or MODEL).strip() or MODEL
DEEP_MODEL = str(args.get("deep_model") or MODEL).strip() or MODEL
EVIDENCE_MODEL = str(args.get("evidence_model") or FAST_MODEL).strip() or FAST_MODEL
GENERATOR_MODEL = str(args.get("generator_model") or DEEP_MODEL).strip() or DEEP_MODEL
CRITIC_MODEL = str(args.get("critic_model") or DEEP_MODEL).strip() or DEEP_MODEL
VALIDATOR_MODEL = str(args.get("validator_model") or DEEP_MODEL).strip() or DEEP_MODEL
CUTOFF_DATE = args.get("cutoff_date")
MAX_RETRIES = int(args.get("max_retries", 2))

STUDY_ROOT = (WORKSPACE / "studies" / STUDY) if STUDY else WORKSPACE
ARTIFACTS_DIR = STUDY_ROOT / "artifacts"
LEDGER_PATH = ARTIFACTS_DIR / "discovery_ledger.md"
PAPERS_DIR = STUDY_ROOT / "data" / "papers"
TEST1_DIR = STUDY_ROOT / "data" / "test_1"
ROUND_DIR = ARTIFACTS_DIR / f"round_{ROUND_NUM}"
ROUND_DIR.mkdir(parents=True, exist_ok=True)
PAPERS_DIR.mkdir(parents=True, exist_ok=True)
TEST1_DIR.mkdir(parents=True, exist_ok=True)

LEDGER_REL = LEDGER_PATH.relative_to(WORKSPACE).as_posix()
PAPERS_REL = PAPERS_DIR.relative_to(WORKSPACE).as_posix()
TMP_ROUND_DIR = (WORKSPACE / "tmp" / STUDY / f"round_{ROUND_NUM}") if STUDY else (WORKSPACE / "tmp" / f"round_{ROUND_NUM}")
EXEC_MANIFEST_PATH = ROUND_DIR / "round_execution_manifest.json"


def is_legacy_markdown_round(round_dir: Path) -> bool:
    """
    Return True only for pre-v1.7 Markdown-only rounds (`artifact_1.md` present without
    `artifact_1.manifest.json` AND without `round_execution_manifest.json`), so mid-Phase-1
    resumes of newly initialized rounds remain strict.
    """
    return (
        (round_dir / "artifact_1.md").exists()
        and not (round_dir / "artifact_1.manifest.json").exists()
        and not (round_dir / "round_execution_manifest.json").exists()
    )


def write_execution_manifest(mode_completed: str) -> None:
    if not (REQUIRE_MANIFEST or EXEC_MANIFEST_PATH.exists()):
        return
    exec_manifest = {
        "study": STUDY,
        "round": ROUND_NUM,
        "mode_completed": mode_completed,
        "dual_seed": DUAL_SEED,
        "require_manifest": REQUIRE_MANIFEST,
        "cutoff_date": CUTOFF_DATE,
        "models": {
            "evidence_model": EVIDENCE_MODEL,
            "generator_model": GENERATOR_MODEL,
            "critic_model": CRITIC_MODEL,
            "validator_model": VALIDATOR_MODEL,
            "heterogeneous_generator_vs_critic": GENERATOR_MODEL != CRITIC_MODEL,
        },
    }
    EXEC_MANIFEST_PATH.write_text(json.dumps(exec_manifest, indent=2), encoding="utf-8")


# Default to strict JSON sidecar manifests on newly initialized rounds while preserving
# 100% backward compatibility with existing legacy Markdown-only rounds (e.g., round_1, round_2).
_IS_LEGACY_MARKDOWN_ROUND = is_legacy_markdown_round(ROUND_DIR)
REQUIRE_MANIFEST = (
    bool(args["require_manifest"])
    if args.get("require_manifest") is not None
    else (not _IS_LEGACY_MARKDOWN_ROUND)
)


def run_validator(stage: str, file_path: Path) -> tuple[bool, dict]:
    """Run check_artifact.py deterministically and return (passed, report_dict)."""
    if not file_path.exists():
        return False, {"passed": False, "errors": [{"code": "FILE_MISSING", "message": f"Missing file: {file_path}"}]}
    cmd = [
        sys.executable,
        str(VALIDATOR),
        "--stage",
        stage,
        "--file",
        str(file_path),
        "--round-dir",
        str(ROUND_DIR),
        "--json",
    ]
    if CUTOFF_DATE:
        cmd.extend(["--cutoff-date", str(CUTOFF_DATE)])
    if REQUIRE_MANIFEST:
        cmd.append("--require-manifest")
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(WORKSPACE))
    try:
        report = json.loads(proc.stdout)
    except json.JSONDecodeError:
        report = {
            "passed": proc.returncode == 0,
            "errors": [{"code": "VALIDATOR_CRASH", "message": proc.stderr or proc.stdout}],
        }
    return proc.returncode == 0, report


def format_errors(report: dict) -> str:
    lines = []
    for err in report.get("errors", []):
        code = err.get("code", "ERR")
        msg = err.get("message", "")
        hint = err.get("remediation", "")
        lines.append(f"- [{code}] {msg}" + (f" | Fix: {hint}" if hint else ""))
    return "\n".join(lines) or "Unknown validation failure."


def cutoff_note() -> str:
    if not CUTOFF_DATE:
        return ""
    return (
        f"\nRETROSPECTIVE BENCHMARK MODE ACTIVE (T0 = {CUTOFF_DATE}): "
        f"Strictly exclude ALL papers, preprints, trials, or datasets published after {CUTOFF_DATE}.\n"
    )


async def run_validated_turn(
    worker,
    stage: str,
    target_path: Path,
    prompt: str,
    schema: dict | None = None,
) -> dict:
    """Run a stateful worker turn with checkpoint skip + bounded deterministic repair retries."""
    ok, report = run_validator(stage, target_path)
    if ok:
        log(f"[CHECKPOINT VALID — SKIPPED] {stage}: {target_path.name}")
        return {"skipped": True, "path": str(target_path)}

    turn_schema = schema or {"type": "string"}
    cur_prompt = prompt
    for attempt in range(MAX_RETRIES + 1):
        res = await worker(cur_prompt, turn_schema)
        ok, report = run_validator(stage, target_path)
        if ok:
            log(f"[PASS] {stage} ({target_path.name}) on attempt {attempt + 1}")
            return {"skipped": False, "path": str(target_path), "result": res}
        err_text = format_errors(report)
        log(f"[FAIL attempt {attempt + 1}] {stage}: {err_text}")
        if attempt < MAX_RETRIES:
            cur_prompt = (
                f"Deterministic validator `check_artifact.py --stage {stage}` FAILED on `{target_path}`.\n"
                f"Fix EVERY error listed below, overwrite `{target_path}`, and confirm completion:\n{err_text}"
            )
    raise RuntimeError(f"Stage `{stage}` failed check_artifact.py after {MAX_RETRIES + 1} attempts:\n{format_errors(report)}")


async def run_seed_discover(seed_label: str, suffix: str) -> dict:
    """
    Execute Researcher A Turn 2A -> Turn 2B into return payloads WITHOUT writing to ROUND_DIR
    yet, guaranteeing physical blinding while Researcher B runs Stage 2A in parallel.
    """
    p2a = ROUND_DIR / f"artifact_2a{suffix}.md"
    p2b = ROUND_DIR / f"artifact_2b{suffix}.md"
    if run_validator("artifact_2a", p2a)[0] and run_validator("artifact_2b", p2b)[0]:
        log(f"[CHECKPOINT VALID — SKIPPED] Researcher A ({seed_label})")
        return {"suffix": suffix, "skipped": True}

    disc = agent(
        type_name="researcher-a",
        model=GENERATOR_MODEL,
        role=f"Researcher A ({seed_label})",
    )
    non_collapse = (
        "DUAL-SEED NON-COLLAPSE RULE: Stay strictly within your assigned lens and target a distinct "
        "primary causal architecture/mediator node (M) rather than defaulting to textbook consensus.\n"
        if DUAL_SEED
        else ""
    )
    a2a_schema = {"type": "object", "properties": {"markdown": {"type": "string"}}, "required": ["markdown"]}
    a2b_schema = {"type": "object", "properties": {"markdown": {"type": "string"}}, "required": ["markdown"]}

    prompt_2a = (
        f"Execute Turn 2A (Steps 4-6) ONLY for Round {ROUND_NUM}.\n"
        f"ACTIVE LENS: {seed_label}\n"
        f"{non_collapse}{cutoff_note()}"
        f"Read `{ROUND_DIR / 'artifact_1.md'}` (and `artifact_1_addendum.md` if present).\n"
        f"IMPORTANT PHYSICAL BLINDING RULE: Do NOT write `artifact_2a*.md` or `artifact_2b*.md` into `{ROUND_DIR}` yet! "
        f"Return the COMPLETE raw Markdown contents of Artifact 2A in the `markdown` field of your finish JSON."
    )
    r2a = await disc(prompt_2a, a2a_schema)

    seed_scratch = TMP_ROUND_DIR / f"blind_seed{suffix or '_std'}"
    prompt_2b = (
        f"Proceed to Turn 2B (Steps 7-9) for Round {ROUND_NUM}.\n"
        f"ACTIVE LENS: {seed_label}\n"
        f"{non_collapse}{cutoff_note()}"
        f"If Bridge B uses quantitative parameters, run your Python dimensional sanity check strictly inside `{seed_scratch}/biophysics_check.py` (NEVER inside `{ROUND_DIR}` during parallel execution).\n"
        f"IMPORTANT PHYSICAL BLINDING RULE: Do NOT write `artifact_2b*.md`, `biophysics_check.py`, or any hypothesis files into `{ROUND_DIR}` yet! "
        f"Return the COMPLETE raw Markdown contents of Artifact 2B in the `markdown` field of your finish JSON."
    )
    r2b = await disc(prompt_2b, a2b_schema)
    return {
        "suffix": suffix,
        "seed_label": seed_label,
        "skipped": False,
        "disc": disc,
        "a2a_md": r2a["markdown"],
        "a2b_md": r2b["markdown"],
    }


async def run_pre_audit():
    target_file = ROUND_DIR / "target_problem.md"
    mutation_file = ROUND_DIR / "artifact_3_mutation.md"
    if ROUND_NUM == 1 and not target_file.exists():
        raise RuntimeError(f"Missing `{target_file}`. Complete Prompt 0 (Human Wait Gate #1) first.")
    if ROUND_NUM >= 2 and not (mutation_file.exists() or target_file.exists()):
        raise RuntimeError(
            f"Missing both `{mutation_file}` and `{target_file}` for Round {ROUND_NUM}. "
            f"Copy Round {ROUND_NUM - 1}'s `artifact_3_mutation.md` into `{ROUND_DIR}` first."
        )

    # Lock round execution manifest BEFORE Phase 1 so mid-Phase-1 resumes retain REQUIRE_MANIFEST
    write_execution_manifest("pre_audit_started")

    # Phase 1: Neutral Blinded Evidence Packet
    phase("Phase 1: Engine 1 Turn 1 — Neutral Evidence Packet")
    artifact_1 = ROUND_DIR / "artifact_1.md"
    if not run_validator("artifact_1", artifact_1)[0]:
        ra_t1 = agent(type_name="researcher-a", model=EVIDENCE_MODEL, role="Researcher A Turn 1 (Evidence)")
        source_brief = (
            ROUND_DIR / "artifact_3_mutation.md"
            if (ROUND_DIR / "artifact_3_mutation.md").exists()
            else target_file
        )
        manifest_a1_note = (
            f"\nAlso write `{ROUND_DIR / 'artifact_1.manifest.json'}` conforming to `schema_models.py` (`contains_hypotheses: false`, 5-8 `[S#]` entries)."
            if REQUIRE_MANIFEST
            else ""
        )
        t1_prompt = (
            f"Execute Turn 1 (Steps 1-3) ONLY for Round {ROUND_NUM}.{cutoff_note()}\n"
            f"Read `{source_brief}` and `{LEDGER_REL}`.\n"
            f"Use your installed Science plugins (including `paper-finder`/`paper-processing` for OA full text "
            f"into `{PAPERS_REL}/` and cross-database raw metrics) and write `{artifact_1}`.{manifest_a1_note}\n"
            f"STRICTLY EXCLUDE all hypotheses, counterfactuals, and Novelty Expansion ideas."
        )
        await run_validated_turn(ra_t1, "artifact_1", artifact_1, t1_prompt)
        del ra_t1
    else:
        log(f"[CHECKPOINT VALID — SKIPPED] artifact_1: {artifact_1.name}")

    # Phase 2: Physically Blinded Parallel Split (Engine 2 Stage 2A || Engine 1 Turn 2A/2B)
    phase("Phase 2: Physically Blinded Parallel Split (Critic Stage 2A || Discover Turn 2A-2B)")
    critique_2a = ROUND_DIR / "critique_2a.md"
    critic = agent(type_name="researcher-b", model=CRITIC_MODEL, role="Researcher B (Adversarial Critic)")

    async def run_blind_critic():
        c2a_prompt = (
            f"Execute Stage 2A (Strictly Blinded Independent Assessment) ONLY for Round {ROUND_NUM}.{cutoff_note()}\n"
            f"Read ONLY `{artifact_1}` (and `artifact_1_addendum.md` if present). "
            f"Run 2-3 fresh disconfirmation searches ([C#]) and write `{critique_2a}`.\n"
            f"STOP after Stage 2A; do NOT look for or reference Artifact 2A/2B."
        )
        return await run_validated_turn(critic, "critique_2a", critique_2a, c2a_prompt)

    if DUAL_SEED:
        seed_jobs = [
            ("Seed A: Biophysical, Mechanical & Energetic Constraints", "_seed_a"),
            ("Seed B: Compartmental, Evolutionary & Dynamical Architectures", "_seed_b"),
        ]
    else:
        seed_jobs = [("Standard", "")]

    async def dispatch_phase2(job):
        if job == "CRITIC_2A":
            return await run_blind_critic()
        label, suffix = job
        return await run_seed_discover(label, suffix)

    p2_results = await parallel(["CRITIC_2A", *seed_jobs], dispatch_phase2)
    seed_results = p2_results[1:]

    # Now that Stage 2A is complete and verified, flush Artifact 2A/2B to disk and validate!
    phase("Phase 2B: Materialize & Validate Artifact 2A / 2B")
    hypothesis_files = []
    for sr in seed_results:
        suffix = sr["suffix"]
        p2a = ROUND_DIR / f"artifact_2a{suffix}.md"
        p2b = ROUND_DIR / f"artifact_2b{suffix}.md"
        hypothesis_files.extend([p2a, p2b])
        if sr["skipped"]:
            continue
        p2a.write_text(sr["a2a_md"], encoding="utf-8")
        p2b.write_text(sr["a2b_md"], encoding="utf-8")
        disc = sr["disc"]
        # Validate and auto-repair if needed now that Stage 2A is done
        for stage_name, fpath in [("artifact_2a", p2a), ("artifact_2b", p2b)]:
            ok, rep = run_validator(stage_name, fpath)
            if not ok:
                err_txt = format_errors(rep)
                fix_prompt = (
                    f"Deterministic validator `check_artifact.py --stage {stage_name}` FAILED on `{fpath}`.\n"
                    f"Fix EVERY error below, overwrite `{fpath}` directly on disk, and confirm:\n{err_txt}"
                )
                await run_validated_turn(disc, stage_name, fpath, fix_prompt)
            else:
                log(f"[PASS] {stage_name} ({fpath.name})")
        del disc

    # Phase 3: Unlock Hypotheses in the SAME Stateful Researcher B Session
    phase("Phase 3: Engine 2 Stage 2B-1 & 2B-2 (Unlock & Reality Audit)")
    critique_p1 = ROUND_DIR / "critique_part1.md"
    critique_p2 = ROUND_DIR / "critique_part2.md"
    files_list = "\n".join(f"- `{p}`" for p in hypothesis_files)

    p2b1_prompt = (
        f"Stage 2A is locked and validated (`{critique_2a}`). Now unlock Researcher A's hypotheses for Round {ROUND_NUM}.{cutoff_note()}\n"
        f"Read `{artifact_1}`, `{critique_2a}`, and ALL hypothesis dossiers below:\n{files_list}\n"
        f"Execute Stage 2B-1 (Steps 11-12: Concrete Cohort DAGs, Pairwise Tournament, Mandatory Wildcard Seat, "
        f"Functional-Synonym Prior-Art Sweep, 4-Axis Novelty Profile) and write `{critique_p1}`."
    )
    await run_validated_turn(critic, "critique_part1", critique_p1, p2b1_prompt)

    manifest_cp2_note = (
        f" Also write `{ROUND_DIR / 'critique_verdict.manifest.json'}` conforming to `schema_models.py`."
        if REQUIRE_MANIFEST
        else ""
    )
    p2b2_prompt = (
        f"Proceed to Stage 2B-2 (Steps 13, 13.5, and 14) for Round {ROUND_NUM}.{cutoff_note()}\n"
        f"Execute the mandatory 6-Point Biological Reality Sanity Audit + 5R Human Genetic Triangulation "
        f"(with Python dimensional check if quantitative parameters are contested), protect genuine "
        f"`Unmeasured White Space`, run Step 13.5 Steelman + Minimal Viable Repair, and answer all 7 Stress Points.\n"
        f"Write `{critique_p2}`.{manifest_cp2_note}"
    )
    await run_validated_turn(critic, "critique_part2", critique_p2, p2b2_prompt)
    del critic

    # Phase 4: Engine 3 Turn 1 Live Citation & Prior-Art Audit -> PAUSE AT HUMAN WAIT GATE #2
    phase("Phase 4: Engine 3 Turn 1 — Live Citation Audit (Human Wait Gate #2)")
    audit_t1 = ROUND_DIR / "audit_turn1.md"
    auditor = agent(type_name="researcher-c", model=VALIDATOR_MODEL, role="Researcher C Turn 1 (Live Audit)")
    t1_audit_prompt = (
        f"Execute Turn 1 (Step 17 Live Citation, Quote, Prior-Art [P#], and Execution Log Audit) ONLY for Round {ROUND_NUM}.{cutoff_note()}\n"
        f"Read `{artifact_1}`, `{critique_p1}`, and `{critique_p2}`.\n"
        f"Use your installed Science plugins (`citation-checker`, `pubmed-database`, `literature-search-openalex`, "
        f"`literature-search-europepmc`, `clinical-trials-database`, `openfda-database`, `pubchem-database`) and live search.\n"
        f"Write `{audit_t1}` and STOP at Human Wait Gate #2 (do NOT run Step 15 yet)."
    )
    await run_validated_turn(auditor, "audit_turn1", audit_t1, t1_audit_prompt)
    del auditor

    write_execution_manifest("pre_audit")

    summary = {
        "status": "PAUSED_AT_HUMAN_WAIT_GATE_2",
        "study": STUDY,
        "round": ROUND_NUM,
        "dual_seed": DUAL_SEED,
        "models": {
            "generator": GENERATOR_MODEL,
            "critic": CRITIC_MODEL,
            "validator": VALIDATOR_MODEL,
        },
        "audit_file": str(audit_t1),
        "next_step": f"Review audit_turn1.md (rescue any paywalled PDFs into {PAPERS_REL}/ if desired), then run mode='post_audit'.",
    }
    print(json.dumps(summary, indent=2))


async def run_post_audit():
    audit_t1 = ROUND_DIR / "audit_turn1.md"
    if not run_validator("audit_turn1", audit_t1)[0]:
        raise RuntimeError(f"`{audit_t1}` is missing or invalid. Run mode='pre_audit' and review Wait Gate #2 first.")

    phase("Phase 5: Engine 3 Turn 2A & 2B — Experimental Design, Scorecard & Ruling (Human Wait Gate #3)")
    validator_agent = agent(type_name="researcher-c", model=VALIDATOR_MODEL, role="Researcher C Turn 2A-2B (Validate)")

    val_p1 = ROUND_DIR / "validation_part1.md"
    t2a_prompt = (
        f"Human Wait Gate #2 approved. Execute Turn 2A (Steps 15-16) for Round {ROUND_NUM}.{cutoff_note()}\n"
        f"Read `{ROUND_DIR / 'artifact_1.md'}`, `{ROUND_DIR / 'critique_part1.md'}`, `{ROUND_DIR / 'critique_part2.md'}`, "
        f"`{audit_t1}`, and any newly rescued PDFs in `{PAPERS_REL}/`.\n"
        f"Zero UNVERIFIED Turn 1 IDs may be used as primary support. Design Test #1A + Test #1B orthogonal triangulation "
        f"with locked Negative-Control / Background Specificity Calibration.\n"
        f"Write `{val_p1}`."
    )
    await run_validated_turn(validator_agent, "validation_part1", val_p1, t2a_prompt)

    val_p2 = ROUND_DIR / "validation_part2.md"
    manifest_vp2_note = (
        f"\nAlso write `{ROUND_DIR / 'validation_scorecard.manifest.json'}` conforming to `schema_models.py`."
        if REQUIRE_MANIFEST
        else ""
    )
    t2b_prompt = (
        f"Proceed to Turn 2B (Steps 18-19 + Final Handoff) for Round {ROUND_NUM}.{cutoff_note()}\n"
        f"Enforce Two-Block 0-3 Scorecard (NEVER sum or average Block A and Block B), Dimension 1 full-text cap, "
        f"Scope Shift Audit, and emit BOTH `{val_p2}` AND the matching standalone handoff file:{manifest_vp2_note}\n"
        f"- If ADVANCE: `{ROUND_DIR / 'advance_brief.md'}` AND `{ROUND_DIR / 'test1_protocol.lock.json'}`\n"
        f"- If REVISE/DEFER: `{ROUND_DIR / 'artifact_3_mutation.md'}` (Round {ROUND_NUM} of 2 MAX)\n"
        f"- If PARK (no Hard Violation / no valid falsification, but untestable with available data or 2-round cap reached): "
        f"`{ROUND_DIR / 'parked_lead.md'}` (status `NOT FALSIFIED — Untested with Available Data`; log under Parked Unmeasured White Space Leads in `{LEDGER_REL}`)\n"
        f"- If REJECT (ONLY for a Hard Violation, valid Engine 4 FAIL, Turn 1 audit collapse, or unfalsifiability; NEVER for an INVALID/inconclusive test or data gap): "
        f"`{ROUND_DIR / 'closure_postmortem.md'}` (and update `{LEDGER_REL}`)."
    )
    await run_validated_turn(validator_agent, "validation_part2", val_p2, t2b_prompt)
    del validator_agent

    write_execution_manifest("post_audit")

    summary = {
        "status": "PAUSED_AT_HUMAN_WAIT_GATE_3",
        "study": STUDY,
        "round": ROUND_NUM,
        "validation_part1": str(val_p1),
        "validation_part2": str(val_p2),
        "advance_brief_exists": (ROUND_DIR / "advance_brief.md").exists(),
        "lockfile_exists": (ROUND_DIR / "test1_protocol.lock.json").exists(),
        "mutation_brief_exists": (ROUND_DIR / "artifact_3_mutation.md").exists(),
        "parked_lead_exists": (ROUND_DIR / "parked_lead.md").exists(),
        "closure_exists": (ROUND_DIR / "closure_postmortem.md").exists(),
    }
    print(json.dumps(summary, indent=2))


async def main():
    if MODE == "pre_audit":
        await run_pre_audit()
    elif MODE == "post_audit":
        await run_post_audit()
    else:
        raise ValueError(f"Unsupported mode `{MODE}`. Use 'pre_audit' or 'post_audit'.")


await main()
