"""
Checkpointed, physically blinded Antigravity `run_workflow` script for
Abductive Discovery Critic v1.8 (Neon-to-Carbon Hardened Edition).

Invoke via Antigravity's `run_workflow` tool:
  ScriptPath: <workspace>/.agents/skills/abductive-discovery/scripts/run_discovery_round.py
  Args: {
    "study": "psoriasis_relapse", # Study slug under studies/<study>/ (null/empty falls back to legacy root artifacts/)
    "round_num": 1,
    "mode": "pre_audit",          # "pre_audit" (stops at Wait Gate #2) or "post_audit" (stops at Wait Gate #3)
    "dual_seed": true,            # True for Round 1 (Seed A + Seed B), False for Round 2 targeted mutation
    "profile": "inherit",         # "inherit" (default), "neon_first" (fast + Carbon escalation), or "hybrid"
    "model": "inherit",           # Default "inherit" uses the user's selected chat model for all stages
    "fast_model": null,           # Optional fast tier (defaults to "Gemini Neon (High)" in neon_first/hybrid)
    "deep_model": null,           # Optional frontier tier (defaults to "Gemini Carbon (High)" in hybrid)
    "escalation_model": null,     # Optional escalation target (defaults to "Gemini Carbon (High)" in neon_first/hybrid)
    "generator_model": null,      # Optional override for Engine 1 Researcher A
    "critic_model": null,         # Optional override for Engine 2 Researcher B
    "validator_model": null,      # Optional override for Engine 3 Researcher C
    "require_manifest": null,     # Defaults to True for newly initialized rounds (auto-False for legacy Markdown rounds)
    "cutoff_date": null,          # Optional "YYYY-MM-DD" for Retrospective Time-Travel Benchmark Mode
    "max_retries": 2              # Automated deterministic check_artifact.py repair loops per stage before escalation
  }
"""

import json
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_FAST_MODEL = "Gemini Neon (High)"
DEFAULT_DEEP_MODEL = "Gemini Carbon (High)"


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


def resolve_routing_profile(args_dict: dict) -> dict:
    """Resolve model assignments for `inherit` (default), `neon_first`, or `hybrid` profiles."""
    profile = str(args_dict.get("profile") or "inherit").strip().lower()
    if profile not in ("inherit", "neon_first", "hybrid"):
        raise ValueError(f"Unsupported routing profile `{profile}`. Use 'inherit', 'neon_first', or 'hybrid'.")

    base_model = str(args_dict.get("model") or "inherit").strip() or "inherit"

    if profile == "inherit":
        fast_m = str(args_dict.get("fast_model") or base_model).strip() or base_model
        deep_m = str(args_dict.get("deep_model") or base_model).strip() or base_model
        esc_m = str(args_dict.get("escalation_model") or deep_m).strip() or deep_m
        evidence_m = str(args_dict.get("evidence_model") or fast_m).strip() or fast_m
        gen_m = str(args_dict.get("generator_model") or deep_m).strip() or deep_m
        c2a_m = str(args_dict.get("critic_model") or deep_m).strip() or deep_m
        c2b1_m = str(args_dict.get("critic_model") or deep_m).strip() or deep_m
        c2b2a_m = str(args_dict.get("critic_model") or deep_m).strip() or deep_m
        c2b2b_m = str(args_dict.get("critic_model") or deep_m).strip() or deep_m
        v_aud_m = str(args_dict.get("validator_model") or deep_m).strip() or deep_m
        v_des_m = str(args_dict.get("validator_model") or deep_m).strip() or deep_m
        v_scr_m = str(args_dict.get("validator_model") or deep_m).strip() or deep_m
    elif profile == "neon_first":
        fast_m = str(args_dict.get("fast_model") or DEFAULT_FAST_MODEL).strip() or DEFAULT_FAST_MODEL
        deep_m = str(args_dict.get("deep_model") or fast_m).strip() or fast_m
        esc_m = str(args_dict.get("escalation_model") or DEFAULT_DEEP_MODEL).strip() or DEFAULT_DEEP_MODEL
        evidence_m = str(args_dict.get("evidence_model") or fast_m).strip() or fast_m
        gen_m = str(args_dict.get("generator_model") or fast_m).strip() or fast_m
        c2a_m = str(args_dict.get("critic_model") or fast_m).strip() or fast_m
        c2b1_m = str(args_dict.get("critic_model") or fast_m).strip() or fast_m
        c2b2a_m = str(args_dict.get("critic_model") or fast_m).strip() or fast_m
        c2b2b_m = str(args_dict.get("critic_model") or fast_m).strip() or fast_m
        v_aud_m = str(args_dict.get("validator_model") or fast_m).strip() or fast_m
        v_des_m = str(args_dict.get("validator_model") or fast_m).strip() or fast_m
        v_scr_m = str(args_dict.get("validator_model") or fast_m).strip() or fast_m
    else:  # hybrid
        fast_m = str(args_dict.get("fast_model") or DEFAULT_FAST_MODEL).strip() or DEFAULT_FAST_MODEL
        deep_m = str(args_dict.get("deep_model") or DEFAULT_DEEP_MODEL).strip() or DEFAULT_DEEP_MODEL
        esc_m = str(args_dict.get("escalation_model") or deep_m).strip() or deep_m
        evidence_m = str(args_dict.get("evidence_model") or fast_m).strip() or fast_m
        gen_m = str(args_dict.get("generator_model") or fast_m).strip() or fast_m
        c2a_m = str(args_dict.get("critic_model") or fast_m).strip() or fast_m
        c2b1_m = str(args_dict.get("critic_model") or deep_m).strip() or deep_m
        c2b2a_m = str(args_dict.get("critic_model") or fast_m).strip() or fast_m
        c2b2b_m = str(args_dict.get("critic_model") or deep_m).strip() or deep_m
        v_aud_m = str(args_dict.get("validator_model") or fast_m).strip() or fast_m
        v_des_m = str(args_dict.get("validator_model") or fast_m).strip() or fast_m
        v_scr_m = str(args_dict.get("validator_model") or deep_m).strip() or deep_m

    return {
        "profile": profile,
        "fast_model": fast_m,
        "deep_model": deep_m,
        "escalation_model": esc_m,
        "evidence_model": evidence_m,
        "generator_model": gen_m,
        "critic_model": c2b2b_m,
        "critic_2a_model": c2a_m,
        "critic_2b1_model": c2b1_m,
        "critic_2b2a_model": c2b2a_m,
        "critic_2b2b_model": c2b2b_m,
        "validator_model": v_scr_m,
        "validator_audit_model": v_aud_m,
        "validator_design_model": v_des_m,
        "validator_score_model": v_scr_m,
        "heterogeneous_generator_vs_critic": gen_m != c2b2b_m,
    }


def load_remediation_guide(guide_path: Path) -> list[tuple[str, str]]:
    """Parse `quick_fix_remediations.md` into `(code_prefix, remediation_prompt)` pairs."""
    if not guide_path.exists():
        return []
    pairs: list[tuple[str, str]] = []
    for line in guide_path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s.startswith("|") or s.startswith("| :---") or "Failure Code Prefix" in s:
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) >= 3:
            raw_codes = cells[0]
            prompt_hint = cells[2]
            for token in re.findall(r"`([^`]+)`", raw_codes):
                pairs.append((token.strip(), prompt_hint))
    return pairs


def lookup_remediation_hints(error_codes: list[str], guide_pairs: list[tuple[str, str]]) -> list[str]:
    """Match failed `check_artifact.py` codes against curated remediation prompts."""
    hints: list[str] = []
    seen: set[str] = set()
    for code in error_codes:
        cu = code.strip().upper()
        for pat, hint in guide_pairs:
            pu = pat.strip().upper()
            matched = False
            if pu.endswith("*"):
                matched = cu.startswith(pu[:-1])
            else:
                matched = cu == pu
            if matched and hint not in seen:
                seen.add(hint)
                hints.append(f"[{code}] {hint}")
    return hints


def should_escalate_reality_audit(ra_path: Path, min_unresolved: int = 3) -> tuple[bool, str]:
    """Check Stage 2B-2a intermediate reality audit for high ambiguity or physics script failure."""
    if not ra_path.exists():
        return False, ""
    try:
        data = json.loads(ra_path.read_text(encoding="utf-8"))
    except Exception:
        return True, "unparseable_reality_audit_json"
    ev = data.get("reality_audit_evidence", {})
    unresolved = 0
    if isinstance(ev, dict):
        for entry in ev.values():
            if isinstance(entry, dict) and str(entry.get("verdict", "")).strip() == "Unresolved":
                unresolved += 1
    if data.get("biophysics_check_ran") is True and data.get("biophysics_check_exit_code") != 0:
        return True, "biophysics_check_nonzero_exit"
    if unresolved >= min_unresolved:
        return True, f"high_ambiguity_{unresolved}_unresolved_reality_rows"
    return False, ""


WORKSPACE = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
SCRIPTS_DIR = WORKSPACE / ".agents" / "skills" / "abductive-discovery" / "scripts"
VALIDATOR = SCRIPTS_DIR / "check_artifact.py"
DIGEST_SCRIPT = SCRIPTS_DIR / "context_digest.py"
PROBE_SCRIPT = SCRIPTS_DIR / "probe_dataset_feasibility.py"
TRIAGE_SCRIPT = SCRIPTS_DIR / "wait_gate_triage.py"
REMEDIATION_GUIDE_PATH = WORKSPACE / ".agents" / "skills" / "abductive-discovery" / "references" / "quick_fix_remediations.md"
REMEDIATION_PAIRS = load_remediation_guide(REMEDIATION_GUIDE_PATH)

_RAW_STUDY = args.get("study")
STUDY = str(_RAW_STUDY).strip() if _RAW_STUDY is not None and str(_RAW_STUDY).strip() else None
if STUDY and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", STUDY):
    raise ValueError(f"Invalid study slug `{STUDY}`. Use letters, digits, underscores, or hyphens only.")

ROUND_NUM = int(args.get("round_num", 1))
MODE = str(args.get("mode", "pre_audit")).strip().lower()
DUAL_SEED = bool(args.get("dual_seed", ROUND_NUM == 1))
ROUTING = resolve_routing_profile(args)
PROFILE = ROUTING["profile"]
ESCALATION_MODEL = ROUTING["escalation_model"]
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
DIGESTS_DIR = TMP_ROUND_DIR / "digests"
EXEC_MANIFEST_PATH = ROUND_DIR / "round_execution_manifest.json"

_IS_LEGACY_MARKDOWN_ROUND = is_legacy_markdown_round(ROUND_DIR)
REQUIRE_MANIFEST = (
    bool(args["require_manifest"])
    if args.get("require_manifest") is not None
    else (not _IS_LEGACY_MARKDOWN_ROUND)
)

STAGE_TELEMETRY: dict[str, dict] = {}
if EXEC_MANIFEST_PATH.exists():
    try:
        _prev = json.loads(EXEC_MANIFEST_PATH.read_text(encoding="utf-8"))
        if isinstance(_prev, dict) and isinstance(_prev.get("stage_telemetry"), dict):
            STAGE_TELEMETRY.update(_prev["stage_telemetry"])
    except Exception:
        pass


def write_execution_manifest(mode_completed: str, extra: dict | None = None) -> None:
    if not (REQUIRE_MANIFEST or EXEC_MANIFEST_PATH.exists()):
        return
    total_retries = sum(max(0, int(t.get("attempts", 1)) - 1) for t in STAGE_TELEMETRY.values() if not t.get("skipped"))
    total_escalations = sum(1 for t in STAGE_TELEMETRY.values() if t.get("escalated"))
    total_wall = round(sum(float(t.get("wall_seconds", 0.0)) for t in STAGE_TELEMETRY.values()), 2)

    exec_manifest = {
        "schema_version": "1.8",
        "study": STUDY,
        "round": ROUND_NUM,
        "mode_completed": mode_completed,
        "dual_seed": DUAL_SEED,
        "require_manifest": REQUIRE_MANIFEST,
        "cutoff_date": CUTOFF_DATE,
        "profile": PROFILE,
        "models": ROUTING,
        "telemetry_summary": {
            "stages_recorded": len(STAGE_TELEMETRY),
            "total_retries": total_retries,
            "total_escalations": total_escalations,
            "total_wall_seconds": total_wall,
        },
        "stage_telemetry": STAGE_TELEMETRY,
    }
    if extra:
        exec_manifest.update(extra)
    EXEC_MANIFEST_PATH.write_text(json.dumps(exec_manifest, indent=2), encoding="utf-8")


def run_validator(stage: str, file_path: Path, round_dir: Path | None = None) -> tuple[bool, dict]:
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
        str(round_dir or ROUND_DIR),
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


def run_context_digest(phase_name: str, out_path: Path) -> dict:
    """Invoke context_digest.py deterministically to compress inter-phase context."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(DIGEST_SCRIPT),
        "--phase",
        phase_name,
        "--round-dir",
        str(ROUND_DIR),
        "--out",
        str(out_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(WORKSPACE))
    if proc.returncode != 0:
        log(f"[WARN] context_digest.py ({phase_name}) failed: {proc.stderr.strip()}")
        return {"digest_bytes": 0, "out_path": None}
    try:
        return json.loads(proc.stdout)
    except Exception:
        return {"digest_bytes": 0, "out_path": str(out_path)}


def run_wait_gate_triage() -> dict:
    """Run zero-LLM-token wait_gate_triage.py to build `<ROUND_DIR>/wait_gate_triage.md` before human wait gates."""
    out_md = ROUND_DIR / "wait_gate_triage.md"
    out_json = ROUND_DIR / "wait_gate_triage.json"
    cmd = [
        sys.executable,
        str(TRIAGE_SCRIPT),
        "--round-dir",
        str(ROUND_DIR),
        "--out-md",
        str(out_md),
        "--out-json",
        str(out_json),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(WORKSPACE))
    if proc.returncode != 0:
        log(f"[WARN] wait_gate_triage.py exited {proc.returncode}: {proc.stderr.strip()[:200]}")
        return {"out_md": None, "advisory_flag_count": None}
    try:
        return json.loads(proc.stdout)
    except Exception:
        return {"out_md": str(out_md), "advisory_flag_count": None}


def format_errors_with_remediation(report: dict) -> tuple[str, list[str]]:
    lines = []
    codes: list[str] = []
    for err in report.get("errors", []):
        code = str(err.get("code", "ERR"))
        codes.append(code)
        msg = err.get("message", "")
        hint = err.get("remediation", "")
        lines.append(f"- [{code}] {msg}" + (f" | Fix: {hint}" if hint else ""))
    curated = lookup_remediation_hints(codes, REMEDIATION_PAIRS)
    if curated:
        lines.append("\nCurated Remediation Rules (from quick_fix_remediations.md):")
        for ch in curated:
            lines.append(f"- {ch}")
    return ("\n".join(lines) or "Unknown validation failure."), codes


def cutoff_note() -> str:
    if not CUTOFF_DATE:
        return ""
    return (
        f"\nRETROSPECTIVE BENCHMARK MODE ACTIVE (T0 = {CUTOFF_DATE}): "
        f"Strictly exclude ALL papers, preprints, trials, or datasets published after {CUTOFF_DATE}.\n"
    )


async def run_validated_stage(
    stage_key: str,
    stage: str,
    target_path: Path,
    type_name: str,
    initial_model: str,
    role: str,
    prompt: str,
    schema: dict | None = None,
    digest_bytes: int | None = None,
    pre_escalated_reason: str | None = None,
) -> dict:
    """
    Lazy-agent validated stage runner with checkpoint skip, curated remediation retries,
    confidence-based escalation to `ESCALATION_MODEL`, and per-stage telemetry.
    Never creates an `agent()` handle if the checkpoint is already valid.
    """
    ok, report = run_validator(stage, target_path)
    if ok:
        log(f"[CHECKPOINT VALID — SKIPPED] {stage_key}: {target_path.name}")
        STAGE_TELEMETRY[stage_key] = {
            "stage": stage,
            "file": target_path.name,
            "skipped": True,
            "initial_model": initial_model,
            "final_model": initial_model,
            "attempts": 0,
            "escalated": False,
            "escalation_reason": None,
            "wall_seconds": 0.0,
            "error_codes": [],
            "digest_bytes": digest_bytes,
        }
        return {"skipped": True, "path": str(target_path)}

    t0 = time.monotonic()
    turn_schema = schema or {"type": "string"}
    cur_prompt = prompt
    all_codes: list[str] = []
    worker = agent(type_name=type_name, model=initial_model, role=role)
    attempts = 0

    try:
        for attempt in range(MAX_RETRIES + 1):
            attempts = attempt + 1
            res = await worker(cur_prompt, turn_schema)
            ok, report = run_validator(stage, target_path)
            if ok:
                wall = round(time.monotonic() - t0, 2)
                log(f"[PASS] {stage_key} ({target_path.name}) on attempt {attempts} [{initial_model}, {wall}s]")
                STAGE_TELEMETRY[stage_key] = {
                    "stage": stage,
                    "file": target_path.name,
                    "skipped": False,
                    "initial_model": initial_model,
                    "final_model": initial_model,
                    "attempts": attempts,
                    "escalated": bool(pre_escalated_reason),
                    "escalation_reason": pre_escalated_reason,
                    "wall_seconds": wall,
                    "error_codes": sorted(set(all_codes)),
                    "digest_bytes": digest_bytes,
                }
                return {"skipped": False, "path": str(target_path), "result": res}
            err_text, codes = format_errors_with_remediation(report)
            all_codes.extend(codes)
            log(f"[FAIL attempt {attempts}] {stage_key}: {codes}")
            if attempt < MAX_RETRIES:
                cur_prompt = (
                    f"Deterministic validator `check_artifact.py --stage {stage}` FAILED on `{target_path}`.\n"
                    f"Fix EVERY error listed below, overwrite `{target_path}` (and its JSON sidecar if required), and confirm:\n{err_text}"
                )
    finally:
        del worker

    # Confidence-based escalation: spawn a fresh stateless rescue agent on ESCALATION_MODEL
    if ESCALATION_MODEL and ESCALATION_MODEL != initial_model:
        err_text, codes = format_errors_with_remediation(report)
        log(f"[ESCALATE] {stage_key} failed {attempts} attempts on `{initial_model}` -> escalating to `{ESCALATION_MODEL}`")
        esc_worker = agent(type_name=type_name, model=ESCALATION_MODEL, role=f"{role} [Escalated]")
        try:
            esc_prompt = (
                f"ESCALATED RESCUE TURN (fresh stateless session on `{ESCALATION_MODEL}`).\n"
                f"Previous attempts on `{initial_model}` failed `check_artifact.py --stage {stage}` on `{target_path}`.\n"
                f"Original task instructions:\n{prompt}\n\n"
                f"Exact validation errors to fix:\n{err_text}\n\n"
                f"Inspect `{target_path}` (if present), fix ALL defects cleanly, and confirm completion."
            )
            res = await esc_worker(esc_prompt, turn_schema)
            attempts += 1
            ok, report = run_validator(stage, target_path)
            if ok:
                wall = round(time.monotonic() - t0, 2)
                log(f"[PASS ESCALATED] {stage_key} ({target_path.name}) [{ESCALATION_MODEL}, {wall}s]")
                STAGE_TELEMETRY[stage_key] = {
                    "stage": stage,
                    "file": target_path.name,
                    "skipped": False,
                    "initial_model": initial_model,
                    "final_model": ESCALATION_MODEL,
                    "attempts": attempts,
                    "escalated": True,
                    "escalation_reason": "validator_retries_exhausted",
                    "wall_seconds": wall,
                    "error_codes": sorted(set(all_codes)),
                    "digest_bytes": digest_bytes,
                }
                return {"skipped": False, "path": str(target_path), "result": res, "escalated": True}
        finally:
            del esc_worker

    err_text, _ = format_errors_with_remediation(report)
    raise RuntimeError(f"Stage `{stage_key}` failed check_artifact.py after {attempts} attempts:\n{err_text}")


async def run_seed_discover(seed_label: str, suffix: str, nonce: str) -> dict:
    """
    Execute Researcher A Turn 2A -> Turn 2B writing clean UTF-8 files directly into an
    isolated, nonce-guarded staging directory (`tmp/<study>/round_<n>/blind_<nonce>_seed_*/`),
    eliminating 40 KB JSON-string escaping hazards while keeping ROUND_DIR 100% physically blind
    during Researcher B Stage 2A.
    """
    p2a = ROUND_DIR / f"artifact_2a{suffix}.md"
    p2b = ROUND_DIR / f"artifact_2b{suffix}.md"
    if run_validator("artifact_2a", p2a)[0] and run_validator("artifact_2b", p2b)[0]:
        log(f"[CHECKPOINT VALID — SKIPPED] Researcher A ({seed_label})")
        return {"suffix": suffix, "seed_label": seed_label, "skipped": True}

    staging_dir = TMP_ROUND_DIR / f"blind_{nonce}_seed{suffix or '_std'}"
    staging_dir.mkdir(parents=True, exist_ok=True)
    staged_2a = staging_dir / f"artifact_2a{suffix}.md"
    staged_2b = staging_dir / f"artifact_2b{suffix}.md"
    staged_2b_manifest = staging_dir / f"artifact_2b{suffix}.manifest.json"
    staged_biophys = staging_dir / f"biophysics_check{suffix}.py"

    t0 = time.monotonic()
    gen_model = ROUTING["generator_model"]
    disc = agent(type_name="researcher-a", model=gen_model, role=f"Researcher A ({seed_label})")
    non_collapse = (
        "DUAL-SEED NON-COLLAPSE RULE: Stay strictly within your assigned lens and target a distinct "
        "primary causal architecture/mediator node (M) and gene/node set disjoint from textbook consensus.\n"
        if DUAL_SEED
        else ""
    )
    ack_schema = {
        "type": "object",
        "properties": {
            "written_path": {"type": "string"},
            "biophysics_script": {"type": "string"},
        },
        "required": ["written_path"],
    }

    try:
        prompt_2a = (
            f"Execute Turn 2A (Steps 4-6) ONLY for Round {ROUND_NUM}.\n"
            f"ACTIVE LENS: {seed_label}\n"
            f"{non_collapse}{cutoff_note()}"
            f"Read `{ROUND_DIR / 'artifact_1.md'}` (and `artifact_1_addendum.md` if present).\n"
            f"IMPORTANT PHYSICAL BLINDING RULE: Do NOT write anything into `{ROUND_DIR}` yet! "
            f"Write the complete Artifact 2A Markdown directly to `{staged_2a}` using `write_file`, "
            f"then finish with `{{\"written_path\": \"{staged_2a}\"}}`."
        )
        await disc(prompt_2a, ack_schema)

        manifest_2b_note = (
            f"Also write `{staged_2b_manifest}` conforming to `schema_models.py` (`schema_version: \"1.8\"`, "
            f"`active_lens`, `leading_hypothesis` with `mediator_M` & `target_genes_or_nodes`, "
            f"`bridge_b` with explicit relational equation + physical units + `biophysics_script`, "
            f"`wildcard_proposal` with `is_quarantined: true`, and `cited_source_ids`).\n"
            if REQUIRE_MANIFEST
            else ""
        )
        prompt_2b = (
            f"Proceed to Turn 2B (Steps 7-9) for Round {ROUND_NUM}.\n"
            f"ACTIVE LENS: {seed_label}\n"
            f"{non_collapse}{cutoff_note()}"
            f"Step 7 Bridge B MUST contain an explicit relational equation (`=`, `>=`, `<=`, etc.) AND physical/biological units (not bare `%`).\n"
            f"Write and execute your Python dimensional sanity check strictly at `{staged_biophys}` (verifying exit code 0; NEVER write inside `{ROUND_DIR}` during parallel execution). "
            f"If it uses any `FREE PARAMETER`, sweep it across `(0.1, 1.0, 10.0)` and print `SENSITIVITY: ROBUST | KNIFE_EDGE | IMPOSSIBLE`.\n"
            f"IMPORTANT PHYSICAL BLINDING RULE: Write the complete Artifact 2B Markdown directly to `{staged_2b}` using `write_file`.\n"
            f"{manifest_2b_note}"
            f"Finish with `{{\"written_path\": \"{staged_2b}\", \"biophysics_script\": \"{staged_biophys}\"}}`."
        )
        await disc(prompt_2b, ack_schema)
    finally:
        del disc

    return {
        "suffix": suffix,
        "seed_label": seed_label,
        "skipped": False,
        "staging_dir": str(staging_dir),
        "staged_2a": str(staged_2a),
        "staged_2b": str(staged_2b),
        "staged_2b_manifest": str(staged_2b_manifest),
        "staged_biophys": str(staged_biophys),
        "gen_wall_seconds": round(time.monotonic() - t0, 2),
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

    write_execution_manifest("pre_audit_started")

    # Phase 1: Neutral Blinded Evidence Packet
    phase("Phase 1: Engine 1 Turn 1 — Neutral Evidence Packet")
    artifact_1 = ROUND_DIR / "artifact_1.md"
    source_brief = mutation_file if mutation_file.exists() else target_file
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
    await run_validated_stage(
        stage_key="phase1_artifact_1",
        stage="artifact_1",
        target_path=artifact_1,
        type_name="researcher-a",
        initial_model=ROUTING["evidence_model"],
        role="Researcher A Turn 1 (Evidence)",
        prompt=t1_prompt,
    )

    # Phase 2: Physically Blinded Parallel Split (Engine 2 Stage 2A || Engine 1 Turn 2A-2B in nonce tmp dirs)
    phase("Phase 2: Physically Blinded Parallel Split (Critic Stage 2A || Discover Turn 2A-2B)")
    critique_2a = ROUND_DIR / "critique_2a.md"
    nonce = secrets.token_hex(4)

    async def run_blind_critic():
        manifest_c2a_note = (
            f"\nAlso write `{ROUND_DIR / 'critique_2a.manifest.json'}` conforming to `schema_models.py` "
            f"(`blind_to_hypotheses: true`, `simplest_non_novel_explanation`, and >=2 `[C#]` disconfirmations)."
            if REQUIRE_MANIFEST
            else ""
        )
        c2a_prompt = (
            f"Execute Stage 2A (Strictly Blinded Independent Assessment) ONLY for Round {ROUND_NUM}.{cutoff_note()}\n"
            f"Read ONLY `{artifact_1}` (and `artifact_1_addendum.md` if present). Do NOT inspect `tmp/` or look for Artifact 2A/2B.\n"
            f"Run 2-3 fresh disconfirmation searches ([C#]) and write `{critique_2a}`.{manifest_c2a_note}\n"
            f"STOP after Stage 2A."
        )
        return await run_validated_stage(
            stage_key="phase2_critique_2a",
            stage="critique_2a",
            target_path=critique_2a,
            type_name="researcher-b",
            initial_model=ROUTING["critic_2a_model"],
            role="Researcher B Stage 2A (Blinded)",
            prompt=c2a_prompt,
        )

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
        return await run_seed_discover(label, suffix, nonce)

    p2_results = await parallel(["CRITIC_2A", *seed_jobs], dispatch_phase2)
    seed_results = p2_results[1:]

    # Phase 2B: Promote Nonce-Staged Files + Execute/Verify biophysics_check.py + Enforce Dual-Seed Non-Collapse
    phase("Phase 2B: Promote Staged Artifacts, Verify Biophysics Scripts & Dual-Seed Diversity")
    hypothesis_files: list[Path] = []
    for sr in seed_results:
        suffix = sr["suffix"]
        p2a = ROUND_DIR / f"artifact_2a{suffix}.md"
        p2b = ROUND_DIR / f"artifact_2b{suffix}.md"
        p2b_man = ROUND_DIR / f"artifact_2b{suffix}.manifest.json"
        p_bio = ROUND_DIR / f"biophysics_check{suffix}.py"
        hypothesis_files.extend([p2a, p2b])
        if sr["skipped"]:
            continue

        for src_k, dst_p in (
            ("staged_2a", p2a),
            ("staged_2b", p2b),
            ("staged_2b_manifest", p2b_man),
            ("staged_biophys", p_bio),
        ):
            src_p = Path(sr[src_k])
            if src_p.exists():
                shutil.copyfile(src_p, dst_p)

        # Keep canonical biophysics_check.py copy available for downstream Engine 2 / SDVAS scripts
        if p_bio.exists() and not (ROUND_DIR / "biophysics_check.py").exists():
            shutil.copyfile(p_bio, ROUND_DIR / "biophysics_check.py")

        for stage_name, fpath in (("artifact_2a", p2a), ("artifact_2b", p2b)):
            await run_validated_stage(
                stage_key=f"phase2b_{stage_name}{suffix}",
                stage=stage_name,
                target_path=fpath,
                type_name="researcher-a",
                initial_model=ROUTING["generator_model"],
                role=f"Researcher A ({sr['seed_label']} Repair)",
                prompt=(
                    f"Repair `{fpath}` (and `{p2b_man}` / `{p_bio}` if applicable) for Round {ROUND_NUM} ({sr['seed_label']}).{cutoff_note()}\n"
                    f"Ensure all deterministic checks pass cleanly."
                ),
            )

    # Explicit Dual-Seed Non-Collapse Escalation Check
    dual_seed_diversity = None
    if DUAL_SEED:
        sa_man = ROUND_DIR / "artifact_2b_seed_a.manifest.json"
        sb_man = ROUND_DIR / "artifact_2b_seed_b.manifest.json"
        sb_md = ROUND_DIR / "artifact_2b_seed_b.md"
        if sa_man.exists() and sb_man.exists():
            ok_sb, rep_sb = run_validator("artifact_2b", sb_md)
            collapse_err = any(e.get("code") == "A2B_DUAL_SEED_COLLAPSE" for e in rep_sb.get("errors", []))
            if collapse_err:
                sa_data = json.loads(sa_man.read_text(encoding="utf-8"))
                sa_med = sa_data.get("leading_hypothesis", {}).get("mediator_M", "Seed A mediator")
                sa_nodes = sa_data.get("leading_hypothesis", {}).get("target_genes_or_nodes", [])
                log(f"[ESCALATE DUAL-SEED COLLAPSE] Seed B collided with Seed A (`{sa_med}`) -> regenerating Seed B on `{ESCALATION_MODEL}`")
                await run_validated_stage(
                    stage_key="phase2b_seed_b_non_collapse_escalation",
                    stage="artifact_2b",
                    target_path=sb_md,
                    type_name="researcher-a",
                    initial_model=ESCALATION_MODEL,
                    role="Researcher A (Seed B Non-Collapse Escalation)",
                    pre_escalated_reason="dual_seed_collapse",
                    prompt=(
                        f"DUAL-SEED NON-COLLAPSE ESCALATION for Round {ROUND_NUM}.\n"
                        f"Seed A already claimed primary mediator `{sa_med}` and target nodes `{sa_nodes}`.\n"
                        f"Read `{artifact_1}` and `{ROUND_DIR / 'artifact_2a_seed_b.md'}`.\n"
                        f"Regenerate `{sb_md}` AND `{sb_man}` (plus `{ROUND_DIR / 'biophysics_check_seed_b.py'}`) strictly within "
                        f"Seed B (Compartmental, Evolutionary & Dynamical Architectures) targeting a COMPLETELY DISTINCT causal mediator `M` "
                        f"with zero overlap with `{sa_nodes}`."
                    ),
                )
            # Record final diversity metric
            try:
                sys.path.insert(0, str(SCRIPTS_DIR))
                import schema_models as _sm
                dual_seed_diversity = _sm.compute_dual_seed_diversity(sa_man, sb_man)
            except Exception:
                pass

    # Phase 3: Stateless Context-Engineered Critic (Stage 2B-1 -> Stage 2B-2a -> Stage 2B-2b)
    phase("Phase 3: Engine 2 Stateless Critique & Split Reality Audit (2B-1 -> 2B-2a -> 2B-2b)")
    p3_digest_path = DIGESTS_DIR / "phase3_critic_digest.md"
    p3_digest_info = run_context_digest("phase3_critic", p3_digest_path)
    p3_bytes = p3_digest_info.get("digest_bytes")

    critique_p1 = ROUND_DIR / "critique_part1.md"
    files_list = "\n".join(f"- `{p}`" for p in hypothesis_files)
    p2b1_prompt = (
        f"Execute Stage 2B-1 (Steps 11-12: Concrete Cohort DAGs, Pairwise Tournament, Mandatory Wildcard Seat, "
        f"Functional-Synonym Prior-Art Sweep, 4-Axis Novelty Profile) for Round {ROUND_NUM} in this FRESH stateless session.{cutoff_note()}\n"
        f"First read the compact structured digest `{p3_digest_path}` (which summarizes `[S#]`, `[C#]`, candidate mediators, and matched Assay Gotchas).\n"
        f"Then read targeted details as needed from `{artifact_1}`, `{critique_2a}`, and:\n{files_list}\n"
        f"Write `{critique_p1}`."
    )
    await run_validated_stage(
        stage_key="phase3_critique_part1",
        stage="critique_part1",
        target_path=critique_p1,
        type_name="researcher-b",
        initial_model=ROUTING["critic_2b1_model"],
        role="Researcher B Stage 2B-1 (Tournament & DAG)",
        prompt=p2b1_prompt,
        digest_bytes=p3_bytes,
    )

    # Stage 2B-2a: Dedicated Live Database Reality Audit & Biophysics Execution -> JSON
    ra_json_path = ROUND_DIR / "critique_2b2a_reality_audit.json"
    p2b2a_prompt = (
        f"Execute Stage 2B-2a (Database Reality Audit & Quantitative Biophysics Check ONLY) for Round {ROUND_NUM} in this FRESH stateless session.{cutoff_note()}\n"
        f"Read `{p3_digest_path}` and `{critique_p1}`.\n"
        f"Query your installed Science plugins (`human-protein-atlas-database`, `uniprot-database`, `gtex-database`, "
        f"`chembl-database`, `pubchem-database`, `ensembl-database`, `alphafold-database-fetch-and-analyze`, `pdb-database`, "
        f"`clinical-trials-database`, `openfda-database`, `opentargets-database`, `gnomad-database`, `clinvar-database`, `alphagenome-variant-impact-score`) "
        f"and run/verify `{ROUND_DIR / 'biophysics_check.py'}`.\n"
        f"Write ONLY the structured JSON audit file `{ra_json_path}` containing:\n"
        f"- `schema_version`: `\"1.8\"`\n"
        f"- `biophysics_check_ran`: boolean, `biophysics_check_exit_code`: integer (0 if clean)\n"
        f"- `reality_audit_evidence`: object with ALL 7 keys (`subcellular_topology`, `tissue_expression`, `concentration_affinity`, "
        f"`timescale_match`, `human_orthology`, `prior_art_safety`, `human_genetics_5r`), each having `verdict` (one of the 5 Split Verdicts), "
        f"`database_or_tool` (concrete DB/tool name), and `record_id_or_metric` (retrieved accession/value).\n"
        f"Do NOT write `critique_part2.md` yet."
    )
    await run_validated_stage(
        stage_key="phase3_critique_2b2a_reality_audit",
        stage="critique_2b2a_reality_audit",
        target_path=ra_json_path,
        type_name="researcher-b",
        initial_model=ROUTING["critic_2b2a_model"],
        role="Researcher B Stage 2B-2a (DB Reality Audit)",
        prompt=p2b2a_prompt,
        digest_bytes=p3_bytes,
    )

    # Confidence-based escalation check before Stage 2B-2b verdict turn
    c2b2b_model = ROUTING["critic_2b2b_model"]
    ra_esc, ra_esc_reason = should_escalate_reality_audit(ra_json_path)
    pre_esc_reason = None
    if ra_esc and ESCALATION_MODEL != c2b2b_model:
        log(f"[CONFIDENCE ESCALATE] Stage 2B-2a triggered `{ra_esc_reason}` -> routing Stage 2B-2b to `{ESCALATION_MODEL}`")
        c2b2b_model = ESCALATION_MODEL
        pre_esc_reason = ra_esc_reason

    # Stage 2B-2b: Steelman, Minimal Viable Repair, 7 Stress Points & Final Verdict
    critique_p2 = ROUND_DIR / "critique_part2.md"
    manifest_cp2_note = (
        f" Also write `{ROUND_DIR / 'critique_verdict.manifest.json'}` (`schema_version: \"1.8\"`) embedding `reality_audit_evidence` "
        f"verbatim from `{ra_json_path}` alongside `dag`, `reality_audit`, and `models`."
        if REQUIRE_MANIFEST
        else ""
    )
    p2b2b_prompt = (
        f"Execute Stage 2B-2b (Step 13 Synthesis, Step 13.5 Steelman & Minimal Viable Repair, and Step 14 7 Stress Points Verdict) "
        f"for Round {ROUND_NUM} in this FRESH stateless session.{cutoff_note()}\n"
        f"Read `{p3_digest_path}`, `{critique_p1}`, and the verified database reality audit `{ra_json_path}`.\n"
        f"Protect genuine `Unmeasured White Space`, apply Evidence-Symmetry Guardrail in Step 13.5, and answer all 7 Stress Points.\n"
        f"Write `{critique_p2}`.{manifest_cp2_note}"
    )
    await run_validated_stage(
        stage_key="phase3_critique_part2",
        stage="critique_part2",
        target_path=critique_p2,
        type_name="researcher-b",
        initial_model=c2b2b_model,
        role="Researcher B Stage 2B-2b (Repair & Verdict)",
        prompt=p2b2b_prompt,
        digest_bytes=p3_bytes,
        pre_escalated_reason=pre_esc_reason,
    )

    # Phase 4: Engine 3 Turn 1 Live Citation & Prior-Art Audit -> PAUSE AT HUMAN WAIT GATE #2
    phase("Phase 4: Engine 3 Turn 1 — Live Citation Audit (Human Wait Gate #2)")
    audit_t1 = ROUND_DIR / "audit_turn1.md"
    t1_audit_prompt = (
        f"Execute Turn 1 (Step 17 Live Citation, Quote, Prior-Art [P#], and Execution Log Audit) ONLY for Round {ROUND_NUM}.{cutoff_note()}\n"
        f"Read `{artifact_1}`, `{critique_p1}`, and `{critique_p2}`.\n"
        f"Use your installed Science plugins (`citation-checker`, `pubmed-database`, `literature-search-openalex`, "
        f"`literature-search-europepmc`, `clinical-trials-database`, `openfda-database`, `pubchem-database`) and live search.\n"
        f"Write `{audit_t1}` (and `{ROUND_DIR / 'citations.json'}`) and STOP at Human Wait Gate #2 (do NOT run Step 15 yet)."
    )
    await run_validated_stage(
        stage_key="phase4_audit_turn1",
        stage="audit_turn1",
        target_path=audit_t1,
        type_name="researcher-c",
        initial_model=ROUTING["validator_audit_model"],
        role="Researcher C Turn 1 (Live Audit)",
        prompt=t1_audit_prompt,
    )

    triage_wg2 = run_wait_gate_triage()
    write_execution_manifest("pre_audit", extra={"dual_seed_diversity": dual_seed_diversity, "wait_gate_2_triage": triage_wg2})

    summary = {
        "status": "PAUSED_AT_HUMAN_WAIT_GATE_2",
        "study": STUDY,
        "round": ROUND_NUM,
        "dual_seed": DUAL_SEED,
        "profile": PROFILE,
        "models": ROUTING,
        "dual_seed_diversity": dual_seed_diversity,
        "audit_file": str(audit_t1),
        "wait_gate_triage_card": triage_wg2.get("out_md"),
        "wait_gate_advisory_flags": triage_wg2.get("advisory_flag_count"),
        "next_step": f"Review wait_gate_triage.md and audit_turn1.md (rescue any paywalled PDFs into {PAPERS_REL}/ if desired), then run mode='post_audit'.",
    }
    print(json.dumps(summary, indent=2))


async def run_post_audit():
    audit_t1 = ROUND_DIR / "audit_turn1.md"
    if not run_validator("audit_turn1", audit_t1)[0]:
        raise RuntimeError(f"`{audit_t1}` is missing or invalid. Run mode='pre_audit' and review Wait Gate #2 first.")

    phase("Phase 5: Engine 3 Turn 2A (Feasibility Probe + Design) & Turn 2B (Scorecard & Ruling)")
    p5_digest_path = DIGESTS_DIR / "phase5_validator_digest.md"
    p5_info = run_context_digest("phase5_validator", p5_digest_path)
    p5_bytes = p5_info.get("digest_bytes")

    val_p1 = ROUND_DIR / "validation_part1.md"
    probe_json = ROUND_DIR / "test1_feasibility_probe.json"
    t2a_prompt = (
        f"Human Wait Gate #2 approved. Execute Turn 2A (Steps 15-16) for Round {ROUND_NUM} in this FRESH stateless session.{cutoff_note()}\n"
        f"First read `{p5_digest_path}` (which explicitly lists BARRED Turn 1 UNVERIFIED IDs and matched Assay Gotchas).\n"
        f"Also inspect `{ROUND_DIR / 'critique_part2.md'}`, `{audit_t1}`, and any newly rescued PDFs in `{PAPERS_REL}/` as needed.\n"
        f"MANDATORY BLINDED PRE-LOCK FEASIBILITY PROBE: Before finalizing Test #1A/#1B, run `{PROBE_SCRIPT}` with `--remote-peek` on every candidate "
        f"GEO/ArrayExpress accession (or `--modality database_or_structural` for non-GEO sieves) and save `{probe_json}` "
        f"(strictly zero contrast/outcome computation!). If all public datasets fail feasibility (`INFEASIBLE_RECOMMEND_PARK`), "
        f"document the exact probe bottleneck in Step 15 so Turn 2B can cleanly rule `PARK` instead of locking a doomed dataset.\n"
        f"Zero UNVERIFIED Turn 1 IDs may be used as primary support. Write `{val_p1}`."
    )
    await run_validated_stage(
        stage_key="phase5_validation_part1",
        stage="validation_part1",
        target_path=val_p1,
        type_name="researcher-c",
        initial_model=ROUTING["validator_design_model"],
        role="Researcher C Turn 2A (Probe & Design)",
        prompt=t2a_prompt,
        digest_bytes=p5_bytes,
    )

    # Refresh Phase 5 digest now that test1_feasibility_probe.json exists
    p5_info_post = run_context_digest("phase5_validator", p5_digest_path)
    p5_bytes_post = p5_info_post.get("digest_bytes")

    val_p2 = ROUND_DIR / "validation_part2.md"
    manifest_vp2_note = (
        f"\nAlso write `{ROUND_DIR / 'validation_scorecard.manifest.json'}` conforming to `schema_models.py`."
        if REQUIRE_MANIFEST
        else ""
    )
    t2b_prompt = (
        f"Execute Turn 2B (Steps 18-19 + Final Handoff) for Round {ROUND_NUM} in this FRESH stateless session.{cutoff_note()}\n"
        f"Read `{p5_digest_path}`, `{val_p1}`, and `{probe_json}` (if present).\n"
        f"Enforce Two-Block 0-3 Scorecard (NEVER sum or average Block A and Block B), Dimension 1 full-text cap, Scope Shift Audit, "
        f"and Pre-Lock Feasibility Probe compliance (NEVER issue `ADVANCE` on an accession flagged infeasible in `{probe_json}` — rule `PARK` instead).\n"
        f"Emit BOTH `{val_p2}` AND the matching standalone handoff file:{manifest_vp2_note}\n"
        f"- If ADVANCE: `{ROUND_DIR / 'advance_brief.md'}` AND `{ROUND_DIR / 'test1_protocol.lock.json'}` (backed by passing `{probe_json}`)\n"
        f"- If REVISE/DEFER: `{ROUND_DIR / 'artifact_3_mutation.md'}` (Round {ROUND_NUM} of 2 MAX)\n"
        f"- If PARK (no Hard Violation / no valid falsification, or public data failed feasibility probe / 2-round cap reached): "
        f"`{ROUND_DIR / 'parked_lead.md'}` (`NOT FALSIFIED — Untested with Available Data`; log under Parked Unmeasured White Space Leads in `{LEDGER_REL}`)\n"
        f"- If REJECT (ONLY for a Hard Violation, valid Engine 4 FAIL, Turn 1 audit collapse, or unfalsifiability): "
        f"`{ROUND_DIR / 'closure_postmortem.md'}` (and update `{LEDGER_REL}`)."
    )
    await run_validated_stage(
        stage_key="phase5_validation_part2",
        stage="validation_part2",
        target_path=val_p2,
        type_name="researcher-c",
        initial_model=ROUTING["validator_score_model"],
        role="Researcher C Turn 2B (Scorecard & Ruling)",
        prompt=t2b_prompt,
        digest_bytes=p5_bytes_post,
    )

    triage_wg3 = run_wait_gate_triage()
    write_execution_manifest("post_audit", extra={"wait_gate_3_triage": triage_wg3})

    summary = {
        "status": "PAUSED_AT_HUMAN_WAIT_GATE_3",
        "study": STUDY,
        "round": ROUND_NUM,
        "profile": PROFILE,
        "validation_part1": str(val_p1),
        "validation_part2": str(val_p2),
        "wait_gate_triage_card": triage_wg3.get("out_md"),
        "wait_gate_advisory_flags": triage_wg3.get("advisory_flag_count"),
        "feasibility_probe_exists": probe_json.exists(),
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
