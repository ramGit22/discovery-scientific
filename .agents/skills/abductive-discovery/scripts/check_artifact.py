#!/usr/bin/env python3
"""
Deterministic Artifact Gate Validator for Abductive Discovery Critic v1.7 (SOTA Edition).

Uses ONLY the Python 3.12 standard library (zero external dependencies).
Enforces blinding, source quotas, <=25-word quotes, quantitative Bridge B units,
6-Point Biological Reality Audit, live Retrieved URLs, UNVERIFIED leakage prevention,
non-averaged Block A/B scorecards, Dimension 1 full-text caps, 2-round mutation caps,
Validity Gate & Negative-Control locks, test1_protocol.lock.json cross-verification,
and optional Retrospective Benchmark (--cutoff-date T0) leak detection.

Usage:
  python check_artifact.py --stage <stage> --file <path> [--round-dir <dir>] [--cutoff-date YYYY-MM-DD] [--json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

import schema_models


STAGES = (
    "target_problem",
    "artifact_1",
    "artifact_2a",
    "artifact_2b",
    "critique_2a",
    "critique_part1",
    "critique_2b2a_reality_audit",
    "critique_part2",
    "audit_turn1",
    "validation_part1",
    "validation_part2",
    "artifact_4_grade",
    "external_proposal",
    "external_manuscript",
    "sdvas_audit",
    "peer_review",
)

VALID_EVIDENCE_STATES = (
    "Discovered",
    "Inspected",
    "Retrieved",
    "Analysed",
    "Independently Replicated",
)

UNFILLED_PLACEHOLDER_PATTERNS = (
    re.compile(r"\[Yes/No(?:/N/A|/None|[^\]]*)?\]", re.IGNORECASE),
    re.compile(r"\[List explicitly or write \"None\"\]", re.IGNORECASE),
    re.compile(r"\[INSERT\s+[A-Z0-9 _/()-]+\]", re.IGNORECASE),
)

UNIT_PATTERN = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:μm|um|mm|cm|nm|pM|nM|μM|uM|mM|M|ms|sec|s|min|hr|h|days?|Pa|kPa|MPa|pN|nN|kT|kcal|kJ|J|mol|mmol|μmol|umol|Da|kDa|mV|Hz|mL|μL|uL|L|ng|mg|μg|ug|kg|TPM|FPKM|CPM|bp|kb|Mb|°C|K|%)\b)"
    r"|(?:(?:μm|um|mm|nm|nM|μM|uM|mM|pM|kPa|Pa|kT|kDa|mV|TPM|mg/mL|ng/mL|μm\^?2/s|um\^?2/s|s\^-1|min\^-1|h\^-1))",
)

MATH_OP_PATTERN = re.compile(r"(?:[=<>≤≥∝~]|<=|>=|\bsqrt\b|\blog\b|\bexp\b|/|[\^×\*])")


@dataclass
class Issue:
    code: str
    message: str
    remediation: str = ""
    severity: str = "ERROR"  # ERROR or WARNING


def parse_markdown_tables(text: str) -> list[dict]:
    """Parse GitHub-flavored Markdown tables into lists of header + dict rows."""
    tables: list[dict] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        line = lines[i].strip()
        next_line = lines[i + 1].strip()
        if "|" in line and re.match(r"^\|?[\s:\-|\+]+\|?$", next_line) and "-" in next_line:
            headers = [c.strip() for c in line.strip("|").split("|")]
            rows: list[dict[str, str]] = []
            raw_rows: list[list[str]] = []
            j = i + 2
            while j < len(lines):
                rline = lines[j].strip()
                if not rline or "|" not in rline:
                    break
                cells = [c.strip() for c in rline.strip("|").split("|")]
                raw_rows.append(cells)
                row_map = {}
                for idx, h in enumerate(headers):
                    row_map[h] = cells[idx] if idx < len(cells) else ""
                rows.append(row_map)
                j += 1
            tables.append({"headers": headers, "rows": rows, "raw_rows": raw_rows})
            i = j
        else:
            i += 1
    return tables


def extract_section(text: str, heading_regex: str) -> str:
    """Return text from the first heading matching heading_regex until the next same-or-higher heading."""
    lines = text.splitlines()
    start_idx = None
    start_level = None
    pat = re.compile(heading_regex, re.IGNORECASE)
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if m and pat.search(m.group(2)):
            start_idx = idx
            start_level = len(m.group(1))
            break
    if start_idx is None:
        return ""
    out = [lines[start_idx]]
    for line in lines[start_idx + 1 :]:
        m = re.match(r"^(#{1,6})\s+", line.strip())
        if m and len(m.group(1)) <= start_level:
            break
        out.append(line)
    return "\n".join(out)


def check_required_patterns(text: str, patterns: Iterable[tuple[str, str, str, str]], issues: list[Issue]) -> None:
    for code, regex, message, remediation in patterns:
        if not re.search(regex, text, re.IGNORECASE | re.MULTILINE):
            issues.append(Issue(code=code, message=message, remediation=remediation))


def check_footer_complete(text: str, issues: list[Issue], footer_regex: str = r"Self-Audit Footer") -> None:
    if not re.search(footer_regex, text, re.IGNORECASE):
        issues.append(
            Issue(
                code="FOOTER_MISSING",
                message="Mandatory Self-Audit Footer section is missing.",
                remediation="Add and complete the Mandatory Self-Audit Footer before closing the artifact.",
            )
        )
        return
    footer = extract_section(text, footer_regex) or text[-1200:]
    for pat in UNFILLED_PLACEHOLDER_PATTERNS:
        m = pat.search(footer)
        if m:
            issues.append(
                Issue(
                    code="FOOTER_INCOMPLETE",
                    message=f"Unfilled placeholder found in Self-Audit Footer: {m.group(0)}",
                    remediation="Replace every [Yes/No] or template placeholder in the Self-Audit Footer with an explicit answer.",
                )
            )
            break


def check_cutoff_date(text: str, cutoff_date: str | None, issues: list[Issue]) -> None:
    if not cutoff_date:
        return
    m_cut = re.match(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$", cutoff_date.strip())
    if not m_cut:
        issues.append(
            Issue(
                code="CUTOFF_FORMAT_INVALID",
                message=f"Invalid --cutoff-date `{cutoff_date}` (expected YYYY-MM-DD).",
            )
        )
        return
    cutoff_year = int(m_cut.group(1))
    cutoff_month = int(m_cut.group(2)) if m_cut.group(2) else 12
    cutoff_day = int(m_cut.group(3)) if m_cut.group(3) else 31
    cutoff_tuple = (cutoff_year, cutoff_month, cutoff_day)

    leaked_tokens: set[str] = set()
    for line in text.splitlines():
        if re.search(r"cutoff\s*date|\bT0\b|Anti-Anchoring Note|stress-test against newer", line, re.IGNORECASE):
            continue
        for dm in re.finditer(r"\b(20\d{2})-(0[1-9]|1[0-2])(?:-([0-2]\d|3[01]))?\b", line):
            yr_d = int(dm.group(1))
            mo_d = int(dm.group(2))
            dy_d = int(dm.group(3)) if dm.group(3) else 1
            if yr_d <= 2035 and (yr_d, mo_d, dy_d) > cutoff_tuple:
                leaked_tokens.add(dm.group(0))
        for ym in re.finditer(r"(?:\b(20\d{2})\b)", line):
            yr = int(ym.group(1))
            if cutoff_year < yr <= 2035:
                leaked_tokens.add(str(yr))
    if leaked_tokens:
        toks = ", ".join(sorted(leaked_tokens))
        issues.append(
            Issue(
                code="CUTOFF_T0_LEAK",
                message=f"Retrospective Benchmark T0 ({cutoff_date}) violated: detected post-T0 date/year(s): {toks}.",
                remediation=f"Remove all citations, preprints, or trial results published after {cutoff_date}.",
            )
        )


def validate_target_problem(text: str, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("TP_MISSING_BROAD", r"Broad Topic", "Missing `Broad Topic` field.", "Include `- **Broad Topic:** ...`."),
            ("TP_MISSING_Q", r"Selected Specific Discovery Question", "Missing `Selected Specific Discovery Question`.", "Include mechanism-neutral Selected Specific Discovery Question."),
            ("TP_MISSING_LEAD", r"Optional Initial Lead", "Missing `Optional Initial Lead (Unverified — Do Not Anchor)`.", "Include the quarantined Optional Initial Lead field (or `None`)."),
            ("TP_MISSING_NOVELTY", r"Priority Novelty Focus", "Missing `Priority Novelty Focus`.", "Specify Conceptual, Mechanistic, Empirical, or Translational."),
            ("TP_MISSING_BOTTLENECKS", r"Key Known Bottlenecks", "Missing `Key Known Bottlenecks & Constraints`.", "List key bottlenecks and constraints."),
            ("TP_MISSING_KIT", r"Recommended Starter", "Missing `Recommended Starter Open-Access Papers` section.", "List starter papers and dataset/portal leads."),
        ],
        issues,
    )
    q_match = re.search(r"Selected Specific Discovery Question[^\n:]*:\s*(.+)", text, re.IGNORECASE)
    if q_match:
        q_val = re.sub(r"^[\s\*_`\"']+", "", q_match.group(1)).strip()
        if re.search(r"^(?:Does|Do|Is|Are|Can)\b.+\b(?:explain|cause|drive|mediate|underlie)\b", q_val, re.IGNORECASE):
            issues.append(
                Issue(
                    code="TP_LEADING_QUESTION",
                    message=f"Discovery question appears mechanism-leading instead of mechanism-neutral: `{q_val}`",
                    remediation="Reframe as an open bottleneck question (`Why does X fail/diverge...`) and move any suspected mechanism to `Optional Initial Lead`.",
                )
            )


def validate_artifact_1(text: str, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("A1_NO_STEP1", r"#{2,4}\s+Step 1\b", "Missing `Step 1` heading.", "Add `### Step 1: Define the Search Space & Discovery Question`."),
            ("A1_NO_STEP2", r"#{2,4}\s+Step 2\b", "Missing `Step 2` heading.", "Add `### Step 2: Build a Reproducible Evidence & Dataset Inventory`."),
            ("A1_NO_STEP3", r"#{2,4}\s+Step 3\b", "Missing `Step 3` heading.", "Add `### Step 3` inspection section."),
        ],
        issues,
    )

    tables = parse_markdown_tables(text)
    source_rows: list[dict[str, str]] = []
    for tbl in tables:
        for row in tbl["rows"]:
            first_val = next(iter(row.values()), "")
            if re.search(r"\[S\d+\]", first_val):
                source_rows.append(row)

    if not (5 <= len(source_rows) <= 8):
        issues.append(
            Issue(
                code="A1_SOURCE_COUNT",
                message=f"Expected 5 to 8 material [S#] source rows in Step 2 table, found {len(source_rows)}.",
                remediation="Include 5 to 8 material sources with immutable [S1]..[S8] IDs in the Step 2 table.",
            )
        )

    for row in source_rows:
        sid = next(iter(row.values()), "[S?]")
        # Check quote length <= 25 words for any double-quoted verbatim excerpts
        quote_col = ""
        state_col = ""
        for k, v in row.items():
            kl = k.lower()
            if "quote" in kl or "metric" in kl:
                quote_col = v
            if "state" in kl or "verification" in kl:
                state_col = v
        for qm in re.finditer(r'"([^"]+)"', quote_col):
            words = qm.group(1).strip().split()
            if len(words) > 25:
                issues.append(
                    Issue(
                        code="A1_QUOTE_TOO_LONG",
                        message=f"Verbatim quote in {sid} has {len(words)} words (limit is 25).",
                        remediation=f"Trim the verbatim quote in {sid} to <=25 words.",
                    )
                )
        if state_col and not any(st.lower() in state_col.lower() for st in VALID_EVIDENCE_STATES):
            issues.append(
                Issue(
                    code="A1_INVALID_STATE",
                    message=f"Row {sid} has invalid Verification State `{state_col}`.",
                    remediation=f"Use only: {', '.join(VALID_EVIDENCE_STATES)}.",
                )
            )

    # Check Mandatory Composition Quota declaration in Self-Audit Footer
    footer = extract_section(text, r"Turn 1 Self-Audit Footer") or ""
    if footer:
        failed_line = re.search(r"Failed/null\s*\(([^)]+)\)", footer, re.IGNORECASE)
        if failed_line:
            ids = re.findall(r"\[S\d+\]", failed_line.group(1))
            if len(ids) < 2 and "gap" not in failed_line.group(1).lower():
                issues.append(
                    Issue(
                        code="A1_QUOTA_FAILED",
                        message=f"Mandatory Composition Quota requires >=2 failed/null/contradictory sources (or explicit search gap); found {len(ids)}.",
                        remediation="Add >=2 failed/null/contradictory [S#] sources or log the exact search gap.",
                    )
                )
        elif "quota" not in footer.lower():
            issues.append(
                Issue(
                    code="A1_QUOTA_MISSING",
                    message="Turn 1 Self-Audit Footer does not report Discordant Quota IDs.",
                    remediation="List Failed/null ([S#], [S#]), Outlier/resilience ([S#]), and Orthogonal-field ([S#]) in the footer.",
                )
            )

    # Blinding gate: exclude disclaimer lines and ONLY the Self-Audit Footer block itself
    body_lines = []
    in_footer = False
    footer_level = 3
    for line in text.splitlines():
        hm = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if hm:
            if re.search(r"Turn 1 Self-Audit Footer", hm.group(2), re.IGNORECASE):
                in_footer = True
                footer_level = len(hm.group(1))
                continue
            elif in_footer and len(hm.group(1)) <= footer_level:
                in_footer = False
        if in_footer:
            continue
        if re.search(r"STRICTLY EXCLUDE|excluded from Artifact 1|no hypotheses|zero hypotheses", line, re.IGNORECASE):
            continue
        body_lines.append(line)
    body = "\n".join(body_lines)
    blinding_terms = [
        r"\bLeading Candidate Hypothesis\b",
        r"\bNovelty Expansion Engine\b",
        r"\bWildcard Seat\b",
        r"\bBridge B\b",
        r"\bCounterfactual Discovery Process\b",
        r"#{2,4}\s+Step\s+[4-9]\b",
    ]
    for pat in blinding_terms:
        m = re.search(pat, body, re.IGNORECASE)
        if m:
            issues.append(
                Issue(
                    code="A1_BLINDING_LEAK",
                    message=f"Artifact 1 blinding violation: detected hypothesis/novelty term `{m.group(0)}`.",
                    remediation="Remove all favored hypotheses, counterfactuals, and Novelty Expansion ideas from artifact_1.md.",
                )
            )

    check_footer_complete(text, issues, r"Turn 1 Self-Audit Footer")


def validate_artifact_2a(text: str, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("A2A_NO_LENS", r"Active\s+(?:Seed\s+)?Lens", "Missing Active Seed Lens label at top of Artifact 2A.", "Include `Active Seed Lens: Standard | Seed A | Seed B`."),
            ("A2A_NO_STEP4", r"#{2,4}\s+Step 4\b", "Missing `Step 4` heading.", "Add Step 4 Systematic Blind-Spot Search."),
            ("A2A_NO_STEP5", r"#{2,4}\s+Step 5\b", "Missing `Step 5` heading.", "Add Step 5 Blind-Spot Ledger."),
            ("A2A_NO_STEP6", r"#{2,4}\s+Step 6\b", "Missing `Step 6` heading.", "Add Step 6 Counterfactual Discovery Process."),
            ("A2A_NO_ANCHORS", r"\[S\d+\]", "No [S#] source anchors cited in Artifact 2A.", "Cite sources strictly using immutable [S#] IDs from Artifact 1."),
        ],
        issues,
    )
    anomaly_checks = [
        ("Contradictory", r"Contradictory"),
        ("Outliers / Resilience", r"Outlier|Resilience"),
        ("Responders vs. Non-Responders", r"Responder"),
        ("Negative & Failed Experiments", r"Negative|Failed"),
        ("Missing Variables / Timescales", r"Missing Variable|Timescale"),
        ("Hidden Confounding / Proxies", r"Confounding|Prox(?:y|ies)"),
        ("Cross-Domain Disconnects", r"Cross-Domain"),
        ("Stage & Context Overgeneralization", r"Stage|Overgeneralization"),
        ("Assay Blindness", r"Assay Blindness"),
    ]
    missing = [name for name, pat in anomaly_checks if not re.search(pat, text, re.IGNORECASE)]
    if missing:
        issues.append(
            Issue(
                code="A2A_MISSING_ANOMALY",
                message=f"Step 4 is missing required anomaly category/categories: {', '.join(missing)}.",
                remediation="Explicitly interrogate all 9 anomaly categories (including 9. Assay Blindness).",
            )
        )
    check_footer_complete(text, issues, r"Turn 2A Self-Audit Footer")


def _verify_biophysics_script(
    script_path: Path,
    issues: list[Issue],
    code: str = "A2B_BIOPHYSICS_SCRIPT_FAILED",
    require_sensitivity_sweep: bool = False,
) -> None:
    if not script_path.exists():
        issues.append(
            Issue(
                code=code,
                message=f"Referenced Python dimensional check `{script_path.name}` is missing from round directory.",
                remediation=f"Write and execute `{script_path.name}` cleanly (exit code 0) in the round directory.",
            )
        )
        return
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=15,
            cwd=str(script_path.parent),
        )
    except Exception as exc:
        issues.append(
            Issue(
                code=code,
                message=f"Execution of `{script_path.name}` failed with exception: {exc}",
                remediation=f"Fix runtime errors in `{script_path.name}` so it exits cleanly with code 0.",
            )
        )
        return
    if proc.returncode != 0:
        err_snip = (proc.stderr or proc.stdout or "").strip()[:200]
        issues.append(
            Issue(
                code=code,
                message=f"`{script_path.name}` exited with non-zero code {proc.returncode}: {err_snip}",
                remediation=f"Debug and re-run `{script_path.name}` so it exits with code 0.",
            )
        )
        return

    # v1.8.1 Free-parameter 0.1x-10x sensitivity sweep check
    src_text = script_path.read_text(encoding="utf-8", errors="replace")
    combined_out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    has_free_param = bool(re.search(r"FREE[\s_]+PARAMETER", src_text + "\n" + combined_out, re.IGNORECASE))
    sens_match = re.search(r"SENSITIVITY\s*:\s*(ROBUST|KNIFE_EDGE|IMPOSSIBLE)\b", combined_out, re.IGNORECASE)
    if sens_match and sens_match.group(1).upper() == "IMPOSSIBLE":
        issues.append(
            Issue(
                code="A2B_BIOPHYSICS_IMPOSSIBLE",
                message=f"`{script_path.name}` reported `SENSITIVITY: IMPOSSIBLE` across the 0.1x-10x physiological sweep.",
                remediation="Mechanism violates physical bounds across the full 0.1x-10x range; prune as a Hard Violation or revise Bridge B.",
            )
        )
    elif require_sensitivity_sweep and has_free_param:
        has_range_tokens = bool(
            re.search(r"0\.1x?", combined_out + "\n" + src_text, re.IGNORECASE)
            and re.search(r"10x?", combined_out + "\n" + src_text, re.IGNORECASE)
        )
        if not (sens_match and has_range_tokens):
            issues.append(
                Issue(
                    code="A2B_BIOPHYSICS_NO_SENSITIVITY_SWEEP",
                    message=(
                        f"`{script_path.name}` uses `FREE PARAMETER` estimate(s) without printing a 0.1x-10x sensitivity sweep "
                        f"classification (`SENSITIVITY: ROBUST | KNIFE_EDGE | IMPOSSIBLE`)."
                    ),
                    remediation="Sweep every FREE PARAMETER across 0.1x, 1.0x, and 10.0x in `biophysics_check*.py` and print `SENSITIVITY: ROBUST | KNIFE_EDGE | IMPOSSIBLE`.",
                )
            )


def validate_artifact_2b(
    text: str,
    issues: list[Issue],
    round_dir: Path | None = None,
    file_path: Path | None = None,
    require_manifest: bool = False,
) -> None:
    check_required_patterns(
        text,
        [
            ("A2B_NO_LENS", r"Active\s+(?:Seed\s+)?Lens", "Missing Active Seed Lens label.", "Include `Active Seed Lens: ...` at top of Artifact 2B."),
            ("A2B_NO_STEP7", r"#{2,4}\s+Step 7\b", "Missing `Step 7` heading.", "Add Step 7 Novelty Expansion Engine."),
            ("A2B_NO_STEP8", r"#{2,4}\s+Step 8\b", "Missing `Step 8` heading.", "Add Step 8 Multiscale Causal Deconstruction & Leading Hypothesis."),
            ("A2B_NO_STEP9", r"#{2,4}\s+Step 9\b", "Missing `Step 9` heading.", "Add Step 9 Preliminary Intervention Candidates."),
            ("A2B_NO_QUARANTINE", r"Quarantin", "Step 7 proposals are not explicitly marked Quarantined.", "Keep divergent proposals strictly Quarantined from evidence-backed claims."),
            ("A2B_NO_WILDCARD", r"Wildcard Seat", "Missing single flagged Quarantined Step 7 Proposal for Engine 2's Wildcard Seat.", "Explicitly flag ONE strongest Quarantined Step 7 Proposal for Engine 2's Wildcard Seat."),
            ("A2B_STEP8_EXTRAP", r"cross-species|cross-tissue|cross-disease|extrapolation", "Step 8 missing explicit cross-disease/tissue/species extrapolation flag.", "Explicitly flag cross-disease, cross-tissue, or cross-species extrapolation gaps in Step 8."),
        ],
        issues,
    )
    step7 = extract_section(text, r"Step 7") or text
    # v1.8 tightened Quantitative Bridge B check: require an explicit relational/equality operator
    # (=, <=, >=, <, >, ~, etc.) AND a physical/biological dimensional unit (excluding bare `%` alone).
    has_rel_eq = bool(schema_models.RELATIONAL_EQ_RE.search(step7))
    has_dim_units = bool(schema_models.DIMENSIONAL_UNIT_RE.search(step7))
    if not (has_rel_eq and has_dim_units):
        issues.append(
            Issue(
                code="A2B_BRIDGE_NO_MATH",
                message="Step 7 Bridge B fails Quantitative Bridge Rule (requires BOTH explicit relational equation/threshold operator AND physical/biological dimensional units beyond bare `%`).",
                remediation="Rewrite Bridge B with an explicit equation or scaling boundary (e.g., `L = sqrt(D * tau) >= 120 um`) naming biological variables with physical units (`μm`, `nM`, `s`, `Pa`, `kPa`, `kDa`, `kT`), or delete the proposal.",
            )
        )

    # Execute & verify matching biophysics_check*.py script if present (or required under strict manifest mode)
    if round_dir is not None:
        stem = file_path.stem if file_path is not None else "artifact_2b"
        suffix = ""
        if stem.endswith("_seed_a"):
            suffix = "_seed_a"
        elif stem.endswith("_seed_b"):
            suffix = "_seed_b"
        candidates = [round_dir / f"biophysics_check{suffix}.py"]
        if suffix:
            candidates.append(round_dir / "biophysics_check.py")
        found_script = next((c for c in candidates if c.exists()), None)
        if found_script is not None:
            _verify_biophysics_script(
                found_script,
                issues,
                code="A2B_BIOPHYSICS_SCRIPT_FAILED",
                require_sensitivity_sweep=require_manifest,
            )
        elif require_manifest and re.search(r"biophysics_check", step7, re.IGNORECASE):
            _verify_biophysics_script(
                candidates[0],
                issues,
                code="A2B_BIOPHYSICS_SCRIPT_FAILED",
                require_sensitivity_sweep=require_manifest,
            )

        # Dual-Seed Non-Collapse cross-check when both Seed A and Seed B manifests exist
        seed_a_m = round_dir / "artifact_2b_seed_a.manifest.json"
        seed_b_m = round_dir / "artifact_2b_seed_b.manifest.json"
        if seed_a_m.exists() and seed_b_m.exists():
            for mi in schema_models.validate_dual_seed_non_collapse(seed_a_m, seed_b_m):
                issues.append(Issue(code=mi.code, message=mi.message, remediation=mi.remediation, severity=mi.severity))

    check_footer_complete(text, issues, r"Turn 2B Self-Audit Footer")


def validate_critique_2a(text: str, issues: list[Issue]) -> None:
    c_ids = sorted(set(re.findall(r"\[C\d+\]", text)))
    if len(c_ids) < 2:
        issues.append(
            Issue(
                code="C2A_FEW_DISCONFIRM",
                message=f"Stage 2A requires >=2 fresh disconfirmation searches labeled [C1], [C2], ...; found {len(c_ids)}.",
                remediation="Run 2-3 fresh disconfirmation searches hunting for 2025-2026 trials, reanalyses, retractions, or negative cohorts labeled [C1], [C2], ...",
            )
        )
    if not any(re.search(rf"\b{re.escape(st)}\b", text, re.IGNORECASE) for st in VALID_EVIDENCE_STATES):
        issues.append(
            Issue(
                code="C2A_MISSING_STATE",
                message="Stage 2A [C#] additions are missing honest Evidence State labels.",
                remediation=f"Label each [C#] finding with one of: {', '.join(VALID_EVIDENCE_STATES)}.",
            )
        )
    if not re.search(r"simplest\s+non-novel|non-novel\s+explanation|null\s+explanation", text, re.IGNORECASE):
        issues.append(
            Issue(
                code="C2A_NO_SIMPLE_ALT",
                message="Stage 2A does not explicitly state the simplest non-novel explanation.",
                remediation="Explicitly state (b) the simplest non-novel explanation before seeing Engine 1 hypotheses.",
            )
        )
    # Blinding check: strip any legitimate STOP/wait-gate instruction line mentioning Artifact 2A/2B
    body_lines = [
        ln for ln in text.splitlines()
        if not re.search(r"WAIT GATE|do NOT|before seeing|to begin Stage 2B|unlock", ln, re.IGNORECASE)
    ]
    body = "\n".join(body_lines)
    for pat in (r"\bArtifact\s+2[AB]\b", r"\bStep\s+7\b", r"\bWildcard Seat\b", r"\bLeading Candidate Hypothesis\b", r"\bNovelty Expansion\b"):
        m = re.search(pat, body, re.IGNORECASE)
        if m:
            issues.append(
                Issue(
                    code="C2A_BLINDING_LEAK",
                    message=f"Stage 2A blinding violation: found reference to `{m.group(0)}`.",
                    remediation="Regenerate Stage 2A reading ONLY artifact_1.md with zero references to Artifact 2A/2B or Engine 1 hypotheses.",
                )
            )


def validate_critique_part1(text: str, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("CP1_NO_C_SUMMARY", r"\[C\d+\]", "Missing Stage 2A [C#] disconfirmation additions summary.", "Summarize Stage 2A [C#] additions and core blind disagreements at the top."),
            ("CP1_NO_STEP11", r"#{2,4}\s+Step 11\b", "Missing `Step 11` heading.", "Add Step 11 Formal Causal Inference Architecture."),
            ("CP1_NO_STEP12", r"#{2,4}\s+Step 12\b", "Missing `Step 12` heading.", "Add Step 12 Prior-Art Review & Four-Axis Novelty Profile."),
            ("CP1_DAG_CONFOUNDER", r"Confounder", "Step 11 DAG missing Confounders (C) audit.", "Name concrete measured Artifact 1 cohort variables for Confounders (C), or state none identified."),
            ("CP1_DAG_COLLIDER", r"Collider", "Step 11 DAG missing Colliders (S) audit.", "Name concrete Artifact 1 selection variables for Colliders (S), or state none identified."),
            ("CP1_BIOMARKER_DRIVER", r"Biomarker\s+vs\.?\s+Driver", "Step 11 missing Biomarker vs. Driver Audit.", "Include the Biomarker vs. Driver Audit."),
            ("CP1_ATTRACTOR", r"Attractor|Feedback", "Step 11 missing Attractor & Feedback Audit.", "Include the Attractor & Feedback Audit."),
            ("CP1_NO_WILDCARD", r"Model\s*3.*Wildcard|Wildcard\s*Seat", "Step 11 Head-to-Head table missing Model 3 Mandatory Wildcard Seat.", "Pit Model 1, Model 2 (Null), and Model 3 (Mandatory Wildcard Seat) head-to-head."),
        ],
        issues,
    )
    missing_axes = [ax for ax in ("Conceptual", "Mechanistic", "Empirical", "Translational") if not re.search(rf"{ax}\s+Novelty", text, re.IGNORECASE)]
    if missing_axes:
        issues.append(
            Issue(
                code="CP1_NOVELTY_AXES",
                message=f"Step 12 missing orthogonal novelty dimension(s): {', '.join(missing_axes)}.",
                remediation="Rate Conceptual, Mechanistic, Empirical, and Translational Novelty independently.",
            )
        )
    check_footer_complete(text, issues, r"Stage 2B-1 Self-Audit Footer")


def validate_critique_part2(text: str, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("CP2_NO_STEP13", r"#{2,4}\s+Step 13\b", "Missing `Step 13` heading.", "Add Step 13 Biophysical, Pharmacological & Biological Reality Pruning."),
            ("CP2_NO_STEP13_5", r"#{2,4}\s+Step 13\.5\b", "Missing `Step 13.5` heading.", "Add Step 13.5 Steelman & Minimal Viable Repair."),
            ("CP2_NO_STEP14", r"#{2,4}\s+Step 14\b", "Missing `Step 14` heading.", "Add Step 14 Independent Adversarial Summary (7 Stress Points)."),
            ("CP2_SPLIT_VERDICT", r"Unmeasured White Space|Hard Violation", "Step 13 must explicitly apply Split Verdict terminology (`Unmeasured White Space` vs. `Hard Violation`).", "Classify assumptions using Demonstrated, Supported Extrapolation, Unresolved, Unmeasured White Space, or Hard Violation."),
            ("CP2_NO_STEELMAN", r"Steelman", "Step 13.5 missing Steelman pass.", "Include Steelman + Minimal Viable Repair before any rejection verdict."),
            ("CP2_NO_MVR", r"Minimal Viable Repair", "Step 13.5 missing Minimal Viable Repair.", "Run Minimal Viable Repair with Evidence-Symmetry Guardrail."),
            ("CP2_NO_VERDICT", r"Survival Verdict", "Step 14 missing explicit Survival Verdict.", "Answer all 7 Stress Points and state a clear Survival Verdict."),
        ],
        issues,
    )
    step13 = extract_section(text, r"Step 13\b") or text
    reality_checks = [
        ("Subcellular/Compartment Topology", r"Subcellular|Compartment"),
        ("Tissue/Cell Expression Presence", r"Expression"),
        ("Concentration/Affinity Scale", r"Concentration|Affinity|Pharmacology|Potency"),
        ("Timescale Match", r"Timescale"),
        ("Human Orthology/Conservation", r"Ortholog|Conservation|Species"),
        ("Human Genetic Triangulation (5R)", r"Genetic|Open Targets|gnomAD|ClinVar|5R"),
    ]
    missing_rc = [name for name, pat in reality_checks if not re.search(pat, step13, re.IGNORECASE)]
    if missing_rc:
        issues.append(
            Issue(
                code="CP2_REALITY_AUDIT",
                message=f"Step 13 missing 6-Point Biological Reality / 5R Genetic Audit dimension(s): {', '.join(missing_rc)}.",
                remediation="Complete all rows of the Step 13 6-Point Biological Reality Sanity Audit + 5R Human Genetic Triangulation.",
            )
        )
    check_footer_complete(text, issues, r"Stage 2B-2 Self-Audit Footer")


def extract_unverified_ids(audit_text: str) -> set[str]:
    """Parse audit_turn1.md table rows and return all [S#]/[C#]/[P#] IDs tagged UNVERIFIED."""
    unverified: set[str] = set()
    for tbl in parse_markdown_tables(audit_text):
        for row in tbl["rows"]:
            joined = " ".join(row.values())
            if re.search(r"\bUNVERIFIED\b", joined, re.IGNORECASE):
                first_val = next(iter(row.values()), "")
                for sid in re.findall(r"\[[SCP]\d+\]", first_val):
                    unverified.add(sid)
    return unverified


def validate_audit_turn1(text: str, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("AUD_NO_EXEC_LOG", r"Execution Log Honesty Check", "Missing `Execution Log Honesty Check`.", "Add section 2: Execution Log Honesty Check."),
            ("AUD_NO_SURVIVAL", r"Survival Check", "Missing `Survival Check`.", "Add section 4: Survival Check."),
        ],
        issues,
    )
    tables = parse_markdown_tables(text)
    audit_rows: list[dict[str, str]] = []
    for tbl in tables:
        hdr = " ".join(tbl["headers"]).lower()
        if "verdict" in hdr or "retrieved url" in hdr:
            audit_rows.extend(tbl["rows"])

    if not audit_rows:
        issues.append(
            Issue(
                code="AUD_NO_TABLE",
                message="Step 17 Live Source & Identifier Verification Table not found.",
                remediation="Include the Markdown table with ID, Cited Claim, Live Search Result, Retrieved URL, Support Verdict, and Action Taken.",
            )
        )
    else:
        for row in audit_rows:
            row_id = next(iter(row.values()), "[?]")
            verdict_val = ""
            url_val = ""
            for k, v in row.items():
                kl = k.lower()
                if "verdict" in kl:
                    verdict_val = v
                if "url" in kl:
                    url_val = v
            if re.search(r"Verified\s+Match", verdict_val, re.IGNORECASE):
                if not re.search(r"https?://\S+", url_val):
                    issues.append(
                        Issue(
                            code="AUD_MISSING_URL",
                            message=f"Row `{row_id}` is marked `Verified Match` without a real clickable `http(s)://` Retrieved URL.",
                            remediation=f"Verify `{row_id}` via live search and add a real URL, or re-tag it `UNVERIFIED — No Hit` / `UNVERIFIED — Paywall or Snippet Truncated`.",
                        )
                    )
    check_footer_complete(text, issues, r"Turn 1 Self-Audit Footer")


def validate_validation_part1(text: str, round_dir: Path | None, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("VP1_NO_STEP15", r"#{2,4}\s+Step 15\b", "Missing `Step 15` heading.", "Add Step 15 Information-Theoretic Experimental Selection."),
            ("VP1_NO_STEP16", r"#{2,4}\s+Step 16\b", "Missing `Step 16` heading.", "Add Step 16 Cross-Cutting Evidence Calibration Labels."),
            ("VP1_NO_MATRIX", r"Model\s*1.*Model\s*2.*Model\s*3", "Missing Multi-Model Discrimination Matrix comparing Model 1, Model 2, and Model 3.", "Include the Step 15A Discrimination Matrix table across Model 1, Model 2, and Model 3."),
            ("VP1_NO_CUTOFF", r"Pass/Fail\s*Cutoff|Pre-Registered.*Cutoff", "Missing locked Pre-Registered Pass/Fail Cutoff for Test #1.", "Specify an exact locked Pre-Registered Pass/Fail Cutoff before execution."),
            ("VP1_NO_NEG_CONTROL", r"Negative[- ]Control|Specificity\s+Calibration|matched[- ]background\s+permutation", "Missing locked Negative-Control / Background Specificity Calibration in Test #1.", "Add a locked null negative-control panel or matched-background permutation rank test."),
            ("VP1_NO_SCALING", r"Scaling\s+Gate|Cross-Species", "Step 15B missing Cross-Species Dimensional Scaling Gate check.", "Explicitly evaluate the Cross-Species Dimensional Scaling Gate in Step 15B."),
            ("VP1_NO_DECOUPLING", r"Node-Decoupling|decoupling\s+control", "Step 15B missing Node-Decoupling Rule check.", "Explicitly evaluate the Node-Decoupling Rule in Step 15B."),
            ("VP1_NO_WASHOUT", r"Washout|Durability|Replication", "Step 15B missing Independent Replication & Washout/Durability check.", "Specify Test #1B replication and post-clearance washout durability."),
            ("VP1_NO_BRANCHES", r"Outcome\s*A.*Outcome\s*B.*Outcome\s*C", "Step 15B missing explicit Decision Branches (Outcome A, B, C).", "Specify exact next moves for Outcome A, Outcome B, and Outcome C."),
        ],
        issues,
    )

    # Cross-file check: ensure zero UNVERIFIED Turn 1 IDs leak into primary support
    if round_dir and (round_dir / "audit_turn1.md").exists():
        unverified_ids = extract_unverified_ids((round_dir / "audit_turn1.md").read_text(encoding="utf-8", errors="replace"))
        if unverified_ids:
            for line in text.splitlines():
                if re.search(r"excluded|barred|unverified|dropped|rescued|not used|omitted|audit", line, re.IGNORECASE):
                    continue
                for uid in sorted(unverified_ids):
                    if uid in line:
                        issues.append(
                            Issue(
                                code="VP1_UNVERIFIED_LEAK",
                                message=f"Turn 1 UNVERIFIED citation `{uid}` appears as support in validation_part1.md: `{line.strip()[:100]}`",
                                remediation=f"Remove `{uid}` from primary support in validation_part1.md (barred by Turn 1 Audit).",
                            )
                        )
                        break

    check_footer_complete(text, issues, r"Turn 2A Self-Audit Footer")


def artifact1_has_fulltext(round_dir: Path | None) -> bool | None:
    """Return True if artifact_1.md has >=1 Retrieved/Analysed/Independently Replicated row, False if none, None if file missing."""
    if not round_dir or not (round_dir / "artifact_1.md").exists():
        return None
    a1_text = (round_dir / "artifact_1.md").read_text(encoding="utf-8", errors="replace")
    found_rows = False
    for tbl in parse_markdown_tables(a1_text):
        for row in tbl["rows"]:
            first_val = next(iter(row.values()), "")
            if not re.search(r"\[S\d+\]", first_val):
                continue
            found_rows = True
            for k, v in row.items():
                if "state" in k.lower() or "verification" in k.lower():
                    if re.search(r"\b(?:Retrieved|Analysed|Independently Replicated)\b", v, re.IGNORECASE):
                        return True
    return False if found_rows else None


def validate_lockfile(lock_path: Path, issues: list[Issue]) -> dict | None:
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
    except Exception as exc:
        issues.append(
            Issue(
                code="LOCKFILE_INVALID_JSON",
                message=f"Could not parse `{lock_path.name}` as JSON: {exc}",
                remediation="Fix JSON syntax in test1_protocol.lock.json.",
            )
        )
        return None
    required_keys = ("contrast_direction", "validity_gate", "negative_control_calibration", "locked_panels", "pass_cutoff", "fail_cutoff")
    missing = [k for k in required_keys if k not in data]
    if missing:
        issues.append(
            Issue(
                code="LOCKFILE_SCHEMA_INCOMPLETE",
                message=f"`{lock_path.name}` missing required key(s): {', '.join(missing)}.",
                remediation="Populate all required keys in test1_protocol.lock.json per Researcher C Turn 2B schema.",
            )
        )
    return data


def validate_validation_part2(
    text: str,
    round_dir: Path | None,
    issues: list[Issue],
    require_manifest: bool = False,
) -> None:
    check_required_patterns(
        text,
        [
            ("VP2_NO_STEP18", r"#{2,4}\s+Step 18\b", "Missing `Step 18` Two-Block Scorecard heading.", "Add Step 18 Anchored Two-Block 0-3 Scorecard."),
            ("VP2_NO_STEP19", r"#{2,4}\s+Step 19\b", "Missing `Step 19` Final Rulings heading.", "Add Step 19 Final Rulings."),
            ("VP2_NO_BLOCK_A", r"Block\s*A", "Missing `Block A — Epistemic Maturity Profile`.", "Group dimensions 1, 2, 5, 8 under Block A."),
            ("VP2_NO_BLOCK_B", r"Block\s*B", "Missing `Block B — Discovery Upside Profile`.", "Group dimensions 3, 4, 6, 7, 9 under Block B."),
            ("VP2_NO_PUB_STATUS", r"Publication-Readiness\s+Status", "Missing Step 19 `Publication-Readiness Status`.", "Report Publication-Readiness Status separately."),
            ("VP2_NO_DECISION", r"Final\s+Scientific\s+Decision", "Missing Step 19 `Final Scientific Decision`.", "Select Advance, Revise, Defer, Park, or Reject."),
        ],
        issues,
    )

    step18 = extract_section(text, r"Step 18") or text
    # Anti-averaging gate across the entire Turn 2B document (ignore instructional disclaimer text)
    for line in text.splitlines():
        if re.search(r"never|do not|not averaged|kept separate", line, re.IGNORECASE):
            continue
        if re.search(r"\b(?:Composite|Total|Average|Overall|Combined|Mean)\s+Score\b|/\s*27\b", line, re.IGNORECASE):
            issues.append(
                Issue(
                    code="VP2_AVERAGED_SCORE",
                    message=f"Step 18 anti-averaging violation detected: `{line.strip()}`",
                    remediation="Do NOT sum, average, or compute a composite score across Block A and Block B.",
                )
            )
            break

    # Check Dimension 1 full-text hard cap if artifact_1.md is available
    has_ft = artifact1_has_fulltext(round_dir)
    if has_ft is False:
        # Look for Dimension 1 score values like "| 1. Evidence Quality | 2 |" or "1. Evidence Quality: 2/3"
        for m in re.finditer(r"1\.\s*Evidence\s+Quality[^\n]{0,80}", step18, re.IGNORECASE):
            seg = m.group(0)
            nums = [int(n) for n in re.findall(r"(?:(?:\|\s*)|(?::\s*)|(?:\*\*))([0-3])(?:\s*/\s*3)?(?:\s*\||\*\*|\b)", seg)]
            if any(n > 1 for n in nums):
                issues.append(
                    Issue(
                        code="VP2_DIM1_CAP",
                        message=f"Dimension 1 (Evidence Quality) scored >1 (`{seg.strip()}`) despite zero `Retrieved` full-text sources in artifact_1.md.",
                        remediation="Hard-cap Dimension 1 at 1 when no full text was retrieved for the core target-context claim.",
                    )
                )
                break

    # Matching handoff section check
    has_advance = bool(re.search(r"ADVANCE EXECUTION BRIEF", text, re.IGNORECASE))
    has_mutation = bool(re.search(r"ARTIFACT 3:\s*MUTATION BRIEF", text, re.IGNORECASE))
    has_closure = bool(re.search(r"CLOSURE\s*&\s*POST-MORTEM", text, re.IGNORECASE))
    has_parked = bool(re.search(r"PARKED\s+LEAD\s+RECORD", text, re.IGNORECASE))
    if not (has_advance or has_mutation or has_closure or has_parked):
        issues.append(
            Issue(
                code="VP2_NO_HANDOFF",
                message="Missing matching Final Handoff Section (`ADVANCE EXECUTION BRIEF`, `ARTIFACT 3: MUTATION BRIEF`, `PARKED LEAD RECORD`, or `CLOSURE & POST-MORTEM RECORD`).",
                remediation="Append the exact matching handoff section for your Step 19 Final Scientific Decision.",
            )
        )
    if has_parked:
        if not re.search(r"NOT\s+FALSIFIED\s*[—\-]+\s*Untested\s+with\s+Available\s+Data", text, re.IGNORECASE):
            issues.append(
                Issue(
                    code="VP2_PARK_NO_STATUS",
                    message="PARKED LEAD RECORD is missing the mandatory status `NOT FALSIFIED — Untested with Available Data`.",
                    remediation="State `Hypothesis Status: NOT FALSIFIED — Untested with Available Data` verbatim in the Parked Lead Record.",
                )
            )
        for code, pat, label in (
            ("VP2_PARK_NO_REASON", r"Why\s+Untestable", "`Why Untestable In Silico`"),
            ("VP2_PARK_NO_NEXT_TEST", r"Next\s+Decisive\s+Test", "`Next Decisive Test`"),
            ("VP2_PARK_NO_REENTRY", r"Re-?Entry\s+Trigger", "`Re-Entry Trigger`"),
        ):
            if not re.search(pat, text, re.IGNORECASE):
                issues.append(
                    Issue(
                        code=code,
                        message=f"PARKED LEAD RECORD is missing the mandatory {label} field.",
                        remediation=f"Add the {label} field to the Parked Lead Record.",
                    )
                )
    if has_closure:
        # Absence-of-evidence guard: REJECT may never rest on an invalid / inconclusive test or a data gap.
        closure_sec = re.split(r"CLOSURE\s*&\s*POST-MORTEM", text, maxsplit=1, flags=re.IGNORECASE)[-1]
        basis_ok = re.search(
            r"Hard\s+Violation|valid\s+(?:Engine\s*4\s+)?FAIL|Turn\s*1\s+Audit\s+Collapse|audit\s+collapse|unfalsifiab",
            closure_sec,
            re.IGNORECASE,
        )
        invalid_basis = re.search(
            r"(?:INVALID\s*/\s*QC\s+FAILED|INCONCLUSIVE|insufficient\s+data|underpowered|data\s+gap)",
            closure_sec,
            re.IGNORECASE,
        )
        if invalid_basis and not basis_ok:
            issues.append(
                Issue(
                    code="VP2_REJECT_ON_INVALID",
                    message="CLOSURE & POST-MORTEM justifies rejection by an INVALID / inconclusive / underpowered test or data gap without a Hard Violation, valid FAIL, audit collapse, or unfalsifiability.",
                    remediation="Absence of evidence is not evidence of absence. Rule `Park` (write `PARKED LEAD RECORD` + `parked_lead.md`) instead of `Reject`, or cite the genuine rejection basis.",
                )
            )
    if has_advance and not re.search(r"Scope\s+Shift|Reframing\s+Audit", text, re.IGNORECASE):
        issues.append(
            Issue(
                code="VP2_NO_SCOPE_SHIFT",
                message="ADVANCE EXECUTION BRIEF is missing the mandatory `Scope Shift / Reframing Audit`.",
                remediation="Include the Scope Shift / Reframing Audit inside the Advance Execution Brief.",
            )
        )
    if has_mutation:
        if re.search(r"Round\s+[3-9]\b", text, re.IGNORECASE):
            issues.append(
                Issue(
                    code="VP2_MUTATION_CAP",
                    message="Hard Stop Violation: ARTIFACT 3 MUTATION BRIEF exceeds the 2-round maximum cap.",
                    remediation="After Round 2, force ADVANCE, PARK, or REJECT; never emit Round 3.",
                )
            )
    lock_data = None
    if has_advance and round_dir and (round_dir / "test1_protocol.lock.json").exists():
        lock_data = validate_lockfile(round_dir / "test1_protocol.lock.json", issues)

    # Pre-lock blinded feasibility probe gate (v1.8): enforce whenever probe exists or strict manifest mode is active
    if has_advance and round_dir is not None:
        probe_path = round_dir / "test1_feasibility_probe.json"
        if probe_path.exists():
            for mi in schema_models.validate_feasibility_probe_manifest(probe_path, lock_data=lock_data):
                issues.append(Issue(code=mi.code, message=mi.message, remediation=mi.remediation, severity=mi.severity))
        elif require_manifest:
            issues.append(
                Issue(
                    code="LOCKFILE_MISSING_FEASIBILITY_PROBE",
                    message="ADVANCE decision requires a blinded pre-lock `test1_feasibility_probe.json` generated by `probe_dataset_feasibility.py`.",
                    remediation="Run `probe_dataset_feasibility.py` on candidate Test #1A/#1B accessions before locking ADVANCE (or rule `PARK` if public data are infeasible).",
                )
            )

    check_footer_complete(text, issues, r"Turn 2B Self-Audit Footer")


def validate_artifact_4_grade(text: str, round_dir: Path | None, issues: list[Issue]) -> None:
    check_required_patterns(
        text,
        [
            ("A4_NO_STEP20", r"#{2,4}\s+Step 20\b", "Missing `Step 20` heading.", "Add Step 20 Input Integrity, Contrast Direction & Validity Gate Audit."),
            ("A4_NO_STEP21", r"#{2,4}\s+Step 21\b", "Missing `Step 21` heading.", "Add Step 21 Pre-Registered Target Extraction Table."),
            ("A4_NO_STEP22", r"#{2,4}\s+Step 22\b", "Missing `Step 22` heading.", "Add Step 22 Locked Cutoff Adjudication & Epistemic Update."),
            ("A4_NO_STEP23", r"#{2,4}\s+Step 23\b", "Missing `Step 23` heading.", "Add Step 23 Fallback-Dataset & Unpaired-GEO2R Stop Rule."),
        ],
        issues,
    )

    vg_match = re.search(r"VALIDITY\s+GATE\s*=\s*(PASS|FAIL|NOT\s+APPLICABLE)", text, re.IGNORECASE)
    if not vg_match:
        issues.append(
            Issue(
                code="A4_NO_VALIDITY_GATE",
                message="Missing explicit `VALIDITY GATE = [PASS / FAIL / NOT APPLICABLE]` line in Step 20.",
                remediation="State `VALIDITY GATE = PASS`, `FAIL`, or `NOT APPLICABLE` explicitly in Step 20.",
            )
        )
    vg_val = vg_match.group(1).upper() if vg_match else ""

    spec_match = re.search(r"SPECIFICITY\s+CALIBRATION\s*=\s*(PASS|FAIL|NOT\s+APPLICABLE)", text, re.IGNORECASE)
    if not spec_match:
        issues.append(
            Issue(
                code="A4_NO_SPECIFICITY_CHECK",
                message="Missing explicit `SPECIFICITY CALIBRATION = [PASS / FAIL / NOT APPLICABLE]` line in Step 20.",
                remediation="Execute and report the locked Negative-Control / Background Specificity Calibration in Step 20.",
            )
        )
    spec_val = spec_match.group(1).upper() if spec_match else ""

    # Step 21 Extraction table check (must include Raw Value and Direction-Verified Value columns)
    tables = parse_markdown_tables(text)
    step21_table = None
    for tbl in tables:
        hdr = " ".join(tbl["headers"]).lower()
        if "raw value" in hdr and "direction-verified" in hdr:
            step21_table = tbl
            break
    if step21_table is None:
        issues.append(
            Issue(
                code="A4_NO_EXTRACTION_TABLE",
                message="Step 21 Pre-Registered Target Extraction Table missing required `Raw Value` and `Direction-Verified Value` columns (Anti-Sign-Flip Rule).",
                remediation="Include both Raw Value and Direction-Verified Value columns in the Step 21 extraction table.",
            )
        )

    # Step 22 Official Verdict check
    verdict_patterns = {
        "PASS": r"PASS\s*[—\-]+\s*Model\s*1\s+Supported",
        "FAIL": r"FAIL\s*[—\-]+\s*Model\s*1\s+Claim\s+Falsified",
        "BORDERLINE": r"BORDERLINE\s*/\s*INCONCLUSIVE",
        "INVALID": r"INVALID\s*/\s*QC\s+FAILED",
    }
    step22 = extract_section(text, r"Step 22") or text
    matched_verdicts = [k for k, pat in verdict_patterns.items() if re.search(pat, step22, re.IGNORECASE)]
    if not matched_verdicts:
        issues.append(
            Issue(
                code="A4_NO_VERDICT",
                message="Step 22 does not contain one of the four locked Official Test #1 Verdicts.",
                remediation="Select exactly one: PASS — Model 1 Supported | FAIL — Model 1 Claim Falsified | BORDERLINE / INCONCLUSIVE | INVALID / QC FAILED.",
            )
        )

    # Hard Validity Gate & Specificity Lock: never award PASS if Validity Gate or Specificity Calibration FAILED
    if "PASS" in matched_verdicts and (vg_val == "FAIL" or spec_val == "FAIL"):
        issues.append(
            Issue(
                code="A4_VALIDITY_VIOLATION",
                message=f"Cannot award `PASS — Model 1 Supported` when VALIDITY GATE = `{vg_val}` or SPECIFICITY CALIBRATION = `{spec_val}`.",
                remediation="Downgrade Step 22 verdict to `INVALID / QC FAILED` (if Validity Gate failed) or `FAIL` (if Specificity Calibration failed).",
            )
        )

    # Machine Pre-Registration Lock cross-verification against test1_protocol.lock.json
    if round_dir and (round_dir / "test1_protocol.lock.json").exists():
        lock = validate_lockfile(round_dir / "test1_protocol.lock.json", issues)
        if lock and step21_table is not None:
            table_blob = "\n".join(" ".join(r.values()) for r in step21_table["rows"])
            locked_ids: list[str] = []
            panels = lock.get("locked_panels", {})
            for panel_key in ("model_1", "model_2_null", "model_3_covariates"):
                vals = panels.get(panel_key, [])
                if isinstance(vals, list):
                    locked_ids.extend(str(v) for v in vals if str(v).strip())
            vg = lock.get("validity_gate", {})
            if isinstance(vg, dict) and vg.get("applicable") and vg.get("marker"):
                locked_ids.append(str(vg["marker"]))
            nc = lock.get("negative_control_calibration", {})
            if isinstance(nc, dict) and isinstance(nc.get("markers_or_n_perm"), list):
                locked_ids.extend(str(v) for v in nc["markers_or_n_perm"] if str(v).strip())

            missing_ids = [lid for lid in locked_ids if not re.search(rf"\b{re.escape(lid)}\b", table_blob, re.IGNORECASE)]
            if missing_ids:
                issues.append(
                    Issue(
                        code="A4_LOCK_MISSING_ID",
                        message=f"Pre-registered ID(s) from test1_protocol.lock.json missing from Step 21 table: {', '.join(missing_ids)}.",
                        remediation="List EVERY locked biological ID verbatim in Step 21 (tag as `MISSING` if absent from the file; never drop silently).",
                    )
                )

    # Exact-integer sync against grade_test1_results.json (if present in round_dir)
    if round_dir and (round_dir / "grade_test1_results.json").exists():
        _check_json_cell_counts(text, round_dir / "grade_test1_results.json", issues, code_prefix="A4")

    check_footer_complete(text, issues, r"Grading Self-Audit Footer")


def _extract_json_qc_totals(json_path: Path) -> tuple[dict[str, int], int | None, bool]:
    """Extract canonical per-cohort and combined QC cell counts + Spearman failure flag from grade_test1_results.json."""
    try:
        data = json.loads(json_path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}, None, False

    cohort_totals: dict[str, int] = {}
    combined_total: int | None = None
    spearman_failed = False

    manifest = data.get("summary_manifest")
    if isinstance(manifest, dict):
        cohorts_m = manifest.get("cohorts", {})
        if isinstance(cohorts_m, dict):
            for cid, cinfo in cohorts_m.items():
                if isinstance(cinfo, dict) and isinstance(cinfo.get("total_qc_cells"), int):
                    cohort_totals[str(cid).upper()] = int(cinfo["total_qc_cells"])
        if isinstance(manifest.get("combined_qc_cells"), int):
            combined_total = int(manifest["combined_qc_cells"])
        caveats = manifest.get("disqualifying_caveats", [])
        if isinstance(caveats, list) and any("spearman" in str(c).lower() or "housekeeping" in str(c).lower() for c in caveats):
            spearman_failed = True

    # Backward-compatible fallback: derive totals directly from cohort sample tables if summary_manifest is absent
    if not cohort_totals:
        for top_key, val in data.items():
            m_qc_list = re.match(r"^(?:qc_)?(GSE\d+)$", str(top_key), re.IGNORECASE)
            if m_qc_list and isinstance(val, list):
                cid = m_qc_list.group(1).upper()
                tot = 0
                found_any = False
                for s in val:
                    if isinstance(s, dict):
                        for k in ("n_cells_qc", "qc_cells", "cells_post_qc", "n_qc_cells"):
                            if isinstance(s.get(k), (int, float)):
                                tot += int(s[k])
                                found_any = True
                                break
                if found_any:
                    cohort_totals[cid] = tot
                continue
            if not isinstance(val, dict):
                continue
            if re.match(r"^GSE\d+$", str(top_key), re.IGNORECASE):
                samples = val.get("samples") or val.get("sample_qc") or val.get("per_sample_qc")
                if isinstance(samples, list):
                    tot = 0
                    found_any = False
                    for s in samples:
                        if isinstance(s, dict):
                            for k in ("n_cells_qc", "qc_cells", "cells_post_qc", "n_qc_cells"):
                                if isinstance(s.get(k), (int, float)):
                                    tot += int(s[k])
                                    found_any = True
                                    break
                    if found_any:
                        cohort_totals[str(top_key).upper()] = tot
                elif isinstance(samples, dict):
                    tot = 0
                    found_any = False
                    for s in samples.values():
                        if isinstance(s, dict):
                            for k in ("n_cells_qc", "qc_cells", "cells_post_qc", "n_qc_cells"):
                                if isinstance(s.get(k), (int, float)):
                                    tot += int(s[k])
                                    found_any = True
                                    break
                    if found_any:
                        cohort_totals[str(top_key).upper()] = tot
                # Also detect failed housekeeping Spearman in nested dicts
                spec = val.get("specificity_calibration") or val.get("housekeeping_specificity") or {}
                if isinstance(spec, dict):
                    med_r = spec.get("median_abs_spearman_r") or spec.get("median_abs_r")
                    if isinstance(med_r, (int, float)) and float(med_r) >= 0.30:
                        spearman_failed = True
                    if str(spec.get("status", "")).upper() == "FAIL":
                        spearman_failed = True

    if combined_total is None and len(cohort_totals) >= 2:
        combined_total = sum(cohort_totals.values())

    # Deep scan fallback for Spearman failure key if not already flagged
    if not spearman_failed:
        raw_blob = json.dumps(data)
        if re.search(r'"(?:median_abs_spearman_r|median_abs_r|hk_median_abs_r)"\s*:\s*0\.[3-9]\d*', raw_blob, re.IGNORECASE):
            spearman_failed = True

    return cohort_totals, combined_total, spearman_failed


def _check_json_cell_counts(text: str, json_path: Path, issues: list[Issue], code_prefix: str = "A4") -> None:
    cohort_totals, combined_total, _ = _extract_json_qc_totals(json_path)
    if not cohort_totals and combined_total is None:
        return

    plain = re.sub(r"[`*]", "", text)
    for cid, expected in cohort_totals.items():
        # Match cohort ID followed within 110 chars on same line by an integer + (optional adjectives) + cells
        for m in re.finditer(rf"\b{re.escape(cid)}\b[^\n]{{0,110}}?\b([\d,]{{4,9}})\s+(?:(?:QC[- ]?(?:passing|passed)?|post[- ]?QC)\s+)?(?:human\s+scalp\s+)?cells\b", plain, re.IGNORECASE):
            claimed = int(m.group(1).replace(",", ""))
            if claimed != expected and abs(claimed - expected) <= max(5000, int(expected * 0.25)):
                issues.append(
                    Issue(
                        code=f"{code_prefix}_JSON_CELL_COUNT_MISMATCH",
                        message=f"{cid} QC cell count mismatch: prose states `{claimed:,}` but `{json_path.name}` exact sum is `{expected:,}`.",
                        remediation=f"Replace `{claimed:,}` with the exact programmatic total `{expected:,}` from `{json_path.name}`.",
                    )
                )

    if combined_total is not None:
        for m in re.finditer(r"\b([\d,]{5,9})\s+(?:QC[- ]?(?:passing|passed)?|post[- ]?QC)\s+(?:[a-z]+\s+){0,3}cells\b", plain, re.IGNORECASE):
            claimed = int(m.group(1).replace(",", ""))
            if claimed not in cohort_totals.values() and claimed != combined_total and abs(claimed - combined_total) <= max(5000, int(combined_total * 0.25)):
                issues.append(
                    Issue(
                        code=f"{code_prefix}_JSON_CELL_COUNT_MISMATCH",
                        message=f"Combined QC cell count mismatch: prose states `{claimed:,}` but `{json_path.name}` exact combined sum is `{combined_total:,}`.",
                        remediation=f"Replace `{claimed:,}` with the exact combined programmatic total `{combined_total:,}` from `{json_path.name}`.",
                    )
                )


def _normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def validate_external_proposal(
    text: str,
    round_dir: Path | None,
    issues: list[Issue],
    skip_local_file_check: bool = False,
) -> None:
    """Deterministic Stage 4.5 pre-SDVAS gate for external-facing proposals, pitches, and briefs."""
    # 1. References section presence & Zero Orphan Citations
    ref_heading = re.search(r"^(#{2,4})\s+(?:\d+\.?\s*)?(?:Verified\s+)?Reference(?:s|\s+List)\b.*$", text, re.IGNORECASE | re.MULTILINE)
    if not ref_heading:
        issues.append(
            Issue(
                code="EXT_NO_REFERENCES",
                message="External proposal is missing a dedicated `## References` (or `## 5. Verified References`) section.",
                remediation="Add a numbered References section listing every cited PMID, PMCID, NCT, and GEO dataset.",
            )
        )
        body_text = text
        ref_text = ""
    else:
        body_text = text[: ref_heading.start()]
        ref_text = text[ref_heading.start() :]

    # Strip fenced code blocks and file:/// links before scanning body for citation IDs
    clean_body = re.sub(r"```.*?```", "", body_text, flags=re.DOTALL)
    clean_body = re.sub(r"file:///[^\s)\]]+", "", clean_body)

    id_patterns = [
        ("PMID", re.compile(r"\bPMID\s*:?\s*(\d{6,9})\b", re.IGNORECASE)),
        ("PMCID", re.compile(r"\b(PMC\d{5,9})\b", re.IGNORECASE)),
        ("NCT", re.compile(r"\b(NCT\d{8})\b", re.IGNORECASE)),
        ("GEO", re.compile(r"\b(GSE\d{4,8})\b", re.IGNORECASE)),
    ]
    missing_refs: list[str] = []
    if ref_text:
        for label, pat in id_patterns:
            seen: set[str] = set()
            for m in pat.finditer(clean_body):
                token = m.group(1).upper()
                norm = f"PMID {token}" if label == "PMID" else token
                if norm in seen:
                    continue
                seen.add(norm)
                search_pat = rf"\bPMID\s*:?\s*{re.escape(token)}\b" if label == "PMID" else rf"\b{re.escape(token)}\b"
                if not re.search(search_pat, ref_text, re.IGNORECASE):
                    missing_refs.append(norm)
        if missing_refs:
            issues.append(
                Issue(
                    code="EXT_ORPHAN_CITATION",
                    message=f"In-text identifier(s) missing from References section: {', '.join(missing_refs)}.",
                    remediation="Add every cited PMID, PMCID, NCT, and GEO accession to the References section (zero orphan citations).",
                )
            )

        # 2. No truncated titles ('...' or '…') in References
        for line in ref_text.splitlines()[1:]:
            if re.search(r"(?:\.\.\.|…)", line):
                issues.append(
                    Issue(
                        code="EXT_TRUNCATED_TITLE",
                        message=f"Truncated reference entry (`...` or `…`) detected: `{line.strip()[:100]}`.",
                        remediation="Copy full verbatim titles from `citations.json` / PubMed without ellipsis truncation.",
                    )
                )
                break

    # 3. Canonical citations.json verbatim title & local-file existence check
    if round_dir and (round_dir / "citations.json").exists() and ref_text:
        try:
            cit_data = json.loads((round_dir / "citations.json").read_text(encoding="utf-8", errors="replace"))
        except Exception as exc:
            issues.append(
                Issue(
                    code="EXT_INVALID_CITATIONS_JSON",
                    message=f"Could not parse citations.json: {exc}",
                    remediation="Ensure `<round_dir>/citations.json` is valid UTF-8 JSON.",
                )
            )
            cit_data = {}

        norm_ref_blob = _normalize_title(ref_text)
        resolved_rd = round_dir.resolve()
        workspace_root = resolved_rd.parent.parent if resolved_rd.parent.name == "artifacts" else resolved_rd
        entries = cit_data.get("citations", []) if isinstance(cit_data, dict) else []
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            cid = str(entry.get("id", "")).strip()
            exact_title = str(entry.get("exact_title", "")).strip()
            local_path = entry.get("local_path")
            access_state = str(entry.get("access_state", "")).strip()
            if not cid:
                continue
            # Check only entries referenced in the References section
            id_pat = rf"\b{re.escape(cid)}\b"
            if not re.search(id_pat, ref_text, re.IGNORECASE):
                continue
            if len(exact_title) >= 12:
                if _normalize_title(exact_title) not in norm_ref_blob:
                    issues.append(
                        Issue(
                            code="EXT_TITLE_MISMATCH",
                            message=f"Reference `{cid}` title does not match verbatim `exact_title` in `citations.json` (`{exact_title[:80]}`).",
                            remediation=f"Copy the exact verbatim title for `{cid}` from `citations.json` into the References section.",
                        )
                    )
            if local_path and not skip_local_file_check:
                lp = Path(str(local_path))
                if lp.is_absolute():
                    candidate = lp
                else:
                    candidate = workspace_root / lp
                    if not candidate.exists() and workspace_root.parent.name == "studies":
                        repo_candidate = workspace_root.parent.parent / lp
                        if repo_candidate.exists():
                            candidate = repo_candidate
                if not candidate.exists():
                    issues.append(
                        Issue(
                            code="EXT_MISSING_LOCAL_FILE",
                            message=f"`citations.json` lists local_path `{local_path}` for `{cid}`, but the file does not exist on disk.",
                            remediation="Archive the OA full text into `<study_root>/data/papers/` or update `access_state` to `Retrieved Live OA (not archived locally)` and `local_path` to `null`.",
                        )
                    )
            # Flag prose claiming local archival in the same clause when citations.json says local_path is null
            if not local_path:
                flagged_unarchived = False
                for line in text.splitlines():
                    for clause in re.split(r"[;]\s+|\.\s+", line):
                        if re.search(id_pat, clause, re.IGNORECASE) and re.search(r"archived\s+locally|local\s+OA\s+full\s+text|retrieved\s+into\s+(?:studies/[A-Za-z0-9_-]+/)?data/papers", clause, re.IGNORECASE):
                            if re.search(r"\b(?:not|un)archived\s+locally\b|\bnot\s+archived\s+locally\b|\bnot\s+local\b", clause, re.IGNORECASE):
                                continue
                            issues.append(
                                Issue(
                                    code="EXT_UNARCHIVED_LOCAL_CLAIM",
                                    message=f"Proposal claims `{cid}` is archived locally, but `citations.json` has `local_path: null` (`{access_state}`).",
                                    remediation=f"Archive `{cid}` in `<study_root>/data/papers/` or label it accurately as `{access_state}`.",
                                )
                            )
                            flagged_unarchived = True
                            break
                    if flagged_unarchived:
                        break

    # 4. Exact JSON Metric Sync & Balanced-Exploratory Disclosure
    if round_dir and (round_dir / "grade_test1_results.json").exists():
        json_path = round_dir / "grade_test1_results.json"
        _check_json_cell_counts(text, json_path, issues, code_prefix="EXT")
        _, _, spearman_failed = _extract_json_qc_totals(json_path)
        if spearman_failed and re.search(r"\bexploratory\b|INVALID\s*/\s*QC\s+FAILED", text, re.IGNORECASE):
            if not re.search(r"Spearman|housekeeping", text, re.IGNORECASE):
                issues.append(
                    Issue(
                        code="EXT_OMITTED_QC_CAVEAT",
                        message="Proposal cites exploratory results from a QC-failed run without disclosing the failed housekeeping Spearman specificity check.",
                        remediation="Disclose the failed housekeeping Spearman |r| >= 0.30 check alongside exploratory scRNA-seq metrics (Balanced-Exploratory Disclosure Rule).",
                    )
                )

    # 5. Pre-Draft Wet-Lab Feasibility Check (only triggered when wet-lab experimental design is proposed)
    is_wetlab_proposal = bool(re.search(r"\b(?:FFPE|RNAscope|organ\s+culture|wet[- ]lab|Stage\s+1\b.*biops|immunohistochemistry|IHC|immunofluorescence)\b", text, re.IGNORECASE | re.DOTALL))
    if is_wetlab_proposal:
        if round_dir is not None:
            feas_path = round_dir / "pilot_feasibility.json"
            if not feas_path.exists():
                issues.append(
                    Issue(
                        code="EXT_MISSING_FEASIBILITY_MANIFEST",
                        message="Wet-lab proposal is missing `pilot_feasibility.json` in the round directory (Stage 4.5 Pre-Draft Feasibility Check).",
                        remediation="Run `pilot_feasibility.py` to compute Power/MDE, single-donor tissue yield budget, and 3-state Go/Indeterminate/Kill partition into `pilot_feasibility.json`.",
                    )
                )
            else:
                try:
                    feas = json.loads(feas_path.read_text(encoding="utf-8", errors="replace"))
                except Exception as exc:
                    issues.append(
                        Issue(
                            code="EXT_INVALID_FEASIBILITY_JSON",
                            message=f"Could not parse `pilot_feasibility.json`: {exc}",
                            remediation="Regenerate valid JSON from `pilot_feasibility.py`.",
                        )
                    )
                    feas = {}
                for req_key in ("power_mde", "tissue_budget", "decision_partition"):
                    if req_key not in feas:
                        issues.append(
                            Issue(
                                code="EXT_FEASIBILITY_MISSING_KEY",
                                message=f"`pilot_feasibility.json` is missing required key `{req_key}`.",
                                remediation="Include `power_mde`, `tissue_budget`, and `decision_partition` in `pilot_feasibility.json`.",
                            )
                        )
                tb = feas.get("tissue_budget", {})
                if isinstance(tb, dict) and tb.get("feasible") is False:
                    issues.append(
                        Issue(
                            code="EXT_INFEASIBLE_TISSUE_BUDGET",
                            message="`pilot_feasibility.json` reports `tissue_budget.feasible = false` (required samples/follicles exceed single-donor yield).",
                            remediation="Restructure arms/staging (e.g., split cohorts or sequential arms) until `tissue_budget.feasible` is `true`.",
                        )
                    )

        if not re.search(r"\b(?:power|MDE|minimum\s+detectable\s+effect)\b", text, re.IGNORECASE):
            issues.append(
                Issue(
                    code="EXT_NO_POWER_MDE",
                    message="Wet-lab proposal lacks statistical power or Minimum Detectable Effect (MDE) justification.",
                    remediation="Report the calibrated power/MDE from `pilot_feasibility.py` so small-n rules avoid false KILL calls.",
                )
            )

        has_go = bool(re.search(r"\bGO\b", text))
        has_indet = bool(re.search(r"\b(?:INDETERMINATE|EXPAND|BORDERLINE|EQUIVOCAL)\b", text, re.IGNORECASE))
        has_kill = bool(re.search(r"\b(?:KILL|NO-GO|STOP)\b", text))
        if not (has_go and has_indet and has_kill):
            issues.append(
                Issue(
                    code="EXT_INCOMPLETE_DECISION_PARTITION",
                    message="Wet-lab decision gate must define all 3 mutually exclusive states: `GO`, `INDETERMINATE / EXPAND`, and `KILL / NO-GO`.",
                    remediation="Add an explicit `INDETERMINATE / EXPAND` middle zone so underpowered or intermediate outcomes are never trapped in a dead zone or falsely killed.",
                )
            )

        if not (re.search(r"\bwashout\b", text, re.IGNORECASE) and re.search(r"\b(?:IRB|ethics|Helsinki)\b", text, re.IGNORECASE)):
            issues.append(
                Issue(
                    code="EXT_MISSING_CLINICAL_GOVERNANCE",
                    message="Wet-lab human-tissue proposal is missing explicit clinical washout criteria and/or IRB/ethics governance.",
                    remediation="Document medication washout windows (e.g., topical/systemic JAKi and intralesional steroids) alongside IRB/ethics and biosafety (BSL-2/MTA) requirements.",
                )
            )

    # 6. Zero False-Certification Language
    for line in text.splitlines():
        if re.search(r"\b(?:never|zero|no\s+false|do\s+not|prohibit|forbid)\b", line, re.IGNORECASE):
            continue
        m_cert = re.search(r"\b(guaranteed\s+accurate|scientifically\s+certified|fully\s+proven)\b", line, re.IGNORECASE)
        if m_cert:
            issues.append(
                Issue(
                    code="EXT_FALSE_CERTIFICATION",
                    message=f"Prohibited false-certification wording detected: `{m_cert.group(1)}`.",
                    remediation="Remove false-certification phrases; frame pilot rationale honestly within its evidence scope.",
                )
            )
            break


def validate_sdvas_audit(text: str, issues: list[Issue]) -> None:
    """Deterministic validator for SDVAS v2.2.1 external document & pre-submission audit reports."""
    required_sections = [
        ("SDVAS_NO_SEC1", r"#{2,4}\s+1\.\s*Executive\s+Verdict", "Missing Section 1 (`## 1. Executive Verdict`).", "Include all 15 numbered SDVAS v2.2.1 report sections."),
        ("SDVAS_NO_SEC2", r"#{2,4}\s+2\.\s*Document\s+Classification", "Missing Section 2 (`## 2. Document Classification and Audit Plan`).", "Add Section 2 with document class, modes, and module rationales."),
        ("SDVAS_NO_SEC3", r"#{2,4}\s+3\.\s*Instruction\s+Compliance", "Missing Section 3 (`## 3. Instruction Compliance`).", "Add Section 3 with M10 compliance outcome and INS register."),
        ("SDVAS_NO_SEC4", r"#{2,4}\s+4\.\s*Coverage", "Missing Section 4 (`## 4. Coverage and Inspection Inventory`).", "Add Section 4 listing inspected files, ranges, and uninspected items."),
        ("SDVAS_NO_SEC5", r"#{2,4}\s+5\.\s*Claim", "Missing Section 5 (`## 5. Claim-Level Evidence Ledger`).", "Add Section 5 with CLM and SRC tables."),
        ("SDVAS_NO_SEC6", r"#{2,4}\s+6\.\s*Numerical", "Missing Section 6 (`## 6. Numerical and Statistical Findings`).", "Add Section 6 with CALC log (or explicit N/A rationale)."),
        ("SDVAS_NO_SEC7", r"#{2,4}\s+7\.\s*Methods", "Missing Section 7 (`## 7. Methods and Specialist Modules`).", "Add Section 7 covering applicable M1-M9 modules and human referrals."),
        ("SDVAS_NO_SEC8", r"#{2,4}\s+8\.\s*Data", "Missing Section 8 (`## 8. Data and Code Reproducibility`).", "Add Section 8 with A3 applicability and lineage."),
        ("SDVAS_NO_SEC9", r"#{2,4}\s+9\.\s*Independent\s+Reconstruction", "Missing Section 9 (`## 9. Independent Reconstruction and Adversarial Review`).", "Add Section 9 documenting distinct-route challenge and non-A4 boundary."),
        ("SDVAS_NO_SEC10", r"#{2,4}\s+10\.\s*Issue", "Missing Section 10 (`## 10. Issue and Discrepancy Register`).", "Add Section 10 with ISS register table."),
        ("SDVAS_NO_SEC11", r"#{2,4}\s+11\.\s*Required\s+Corrections", "Missing Section 11 (`## 11. Required Corrections`).", "Add Section 11 listing acceptance-blocking corrections only."),
        ("SDVAS_NO_SEC12", r"#{2,4}\s+12\.\s*Future\s+Development", "Missing Section 12 (`## 12. Future Development Register`).", "Add Section 12 separating optional enhancements from defects."),
        ("SDVAS_NO_SEC13", r"#{2,4}\s+13\.\s*Limitations", "Missing Section 13 (`## 13. Limitations, Deviations and Human-Review Gates`).", "Add Section 13 with DEV log and human-review gates."),
        ("SDVAS_NO_SEC14", r"#{2,4}\s+14\.\s*Final\s+Decision", "Missing Section 14 (`## 14. Final Decision and Stopping Declaration`).", "Add Section 14 with verdict criteria and Stopping Declaration."),
        ("SDVAS_NO_SEC15", r"#{2,4}\s+15\.\s*Audit\s+Manifest", "Missing Section 15 (`## 15. Audit Manifest and Framework Qualification`).", "Add Section 15 with manifest metadata and Q0-Q3 status."),
    ]
    check_required_patterns(text, required_sections, issues)

    # Exact verdict, M10 compliance, and Q-status separation
    verdict_match = re.search(
        r"FINAL\s+DOCUMENT\s+VERDICT\s*=\s*(PASS\s+at\s+declared\s+level|CONDITIONAL\s+PASS|MAJOR\s+REVISION\s+REQUIRED|VALIDATION\s+BLOCKED|CRITICAL\s+INTEGRITY\s+FAILURE)",
        text,
        re.IGNORECASE,
    )
    if not verdict_match:
        issues.append(
            Issue(
                code="SDVAS_NO_VERDICT",
                message="Missing explicit `FINAL DOCUMENT VERDICT = [...]` using one of the 5 canonical SDVAS v2.2.1 verdicts.",
                remediation="State `FINAL DOCUMENT VERDICT = PASS at declared level | CONDITIONAL PASS | MAJOR REVISION REQUIRED | VALIDATION BLOCKED | CRITICAL INTEGRITY FAILURE`.",
            )
        )
    verdict_val = re.sub(r"\s+", " ", verdict_match.group(1)).upper() if verdict_match else ""

    m10_match = re.search(
        r"M10\s+INSTRUCTION\s+COMPLIANCE\s*=\s*(FULL\s+COMPLIANCE|QUALIFIED\s+COMPLIANCE|NON-COMPLIANCE|INCOMPLETE)",
        text,
        re.IGNORECASE,
    )
    if not m10_match:
        issues.append(
            Issue(
                code="SDVAS_NO_M10_OUTCOME",
                message="Missing explicit `M10 INSTRUCTION COMPLIANCE = [...]` line.",
                remediation="Report `M10 INSTRUCTION COMPLIANCE = FULL COMPLIANCE | QUALIFIED COMPLIANCE | NON-COMPLIANCE | INCOMPLETE` separately from the scientific verdict.",
            )
        )
    m10_val = re.sub(r"\s+", " ", m10_match.group(1)).upper() if m10_match else ""

    if not re.search(r"FRAMEWORK\s+QUALIFICATION\s*=\s*Q[0-3]\b", text, re.IGNORECASE):
        issues.append(
            Issue(
                code="SDVAS_NO_Q_STATUS",
                message="Missing explicit separate `FRAMEWORK QUALIFICATION = Q0|Q1|Q2|Q3` declaration.",
                remediation="Report SDVAS framework qualification (`FRAMEWORK QUALIFICATION = Q0 — Designed / unbenchmarked` unless controlled benchmarks ran) separately from document A0-A4 assurance.",
            )
        )

    if not re.search(r"\bA[0-4]\b", text):
        issues.append(
            Issue(
                code="SDVAS_NO_ASSURANCE_LEVEL",
                message="Missing component assurance levels (`A0`–`A4`).",
                remediation="Assign `A0`–`A4` applicability and completion states by component.",
            )
        )

    if not re.search(r"\bINS-\d+\b", text) or not re.search(r"\bCLM-\d+\b", text):
        issues.append(
            Issue(
                code="SDVAS_MISSING_STABLE_IDS",
                message="Missing persistent register IDs (`INS-###` and `CLM-###`).",
                remediation="Assign stable IDs (`INS-001`, `CLM-001`, `SRC-001`, `CALC-001`, `ISS-001`, `DEV-001`) across registers.",
            )
        )

    # No False Certification rule
    for line in text.splitlines():
        if re.search(r"\b(?:never|zero|no\s+false|do\s+not|prohibit|forbid)\b", line, re.IGNORECASE):
            continue
        m_cert = re.search(r"\b(guaranteed\s+accurate|scientifically\s+certified|fully\s+proven)\b", line, re.IGNORECASE)
        if m_cert:
            issues.append(
                Issue(
                    code="SDVAS_FALSE_CERTIFICATION",
                    message=f"Prohibited false-certification wording detected: `{m_cert.group(1)}`.",
                    remediation="Remove false-certification phrases (`guaranteed accurate`, `scientifically certified`, `fully proven`); bound verdicts strictly to inspected scope.",
                )
            )
            break

    # Fail-closed gate: PASS cannot pair with NON-COMPLIANCE or INCOMPLETE
    if verdict_val == "PASS AT DECLARED LEVEL" and m10_val in ("NON-COMPLIANCE", "INCOMPLETE"):
        issues.append(
            Issue(
                code="SDVAS_PASS_WITH_NONCOMPLIANCE",
                message=f"Fail-closed violation: cannot award `PASS at declared level` when `M10 INSTRUCTION COMPLIANCE = {m10_val}`.",
                remediation="Downgrade verdict or resolve mandatory M10 omissions before issuing PASS.",
            )
        )

    # Fail-closed gate: check Section 10 Issue Register for unresolved Critical/Major defects
    sec10 = extract_section(text, r"10\.\s*Issue")
    if sec10:
        for tbl in parse_markdown_tables(sec10):
            for row in tbl["rows"]:
                row_text = " ".join(row.values())
                sev_cell = " ".join(v for k, v in row.items() if "sev" in k.lower()) or row_text
                stat_cell = " ".join(v for k, v in row.items() if "stat" in k.lower() or "action" in k.lower()) or row_text
                is_closed = bool(re.search(r"\b(?:closed|resolved|fixed|none|n/a)\b", stat_cell, re.IGNORECASE))
                is_open = bool(re.search(r"\b(?:open|unresolved|pending|blocked)\b", stat_cell, re.IGNORECASE)) and not is_closed
                if not is_open:
                    continue
                if re.search(r"\bCritical\b", sev_cell, re.IGNORECASE) and verdict_val in ("PASS AT DECLARED LEVEL", "CONDITIONAL PASS"):
                    issues.append(
                        Issue(
                            code="SDVAS_PASS_WITH_CRITICAL_ISSUE",
                            message=f"Fail-closed violation: `{verdict_val}` awarded despite an unresolved Critical issue in Section 10.",
                            remediation="Resolve every Critical issue or downgrade verdict to MAJOR REVISION REQUIRED / VALIDATION BLOCKED / CRITICAL INTEGRITY FAILURE.",
                        )
                    )
                elif re.search(r"\bMajor\b", sev_cell, re.IGNORECASE) and verdict_val == "PASS AT DECLARED LEVEL":
                    issues.append(
                        Issue(
                            code="SDVAS_PASS_WITH_MAJOR_ISSUE",
                            message="Fail-closed violation: `PASS at declared level` awarded despite an unresolved Major issue in Section 10.",
                            remediation="Resolve every Major issue or downgrade verdict to MAJOR REVISION REQUIRED / CONDITIONAL PASS (only if defensibly bounded).",
                        )
                    )

    if verdict_val in ("PASS AT DECLARED LEVEL", "CONDITIONAL PASS"):
        sec14 = extract_section(text, r"14\.\s*Final\s+Decision")
        sec14_body = "\n".join(sec14.splitlines()[1:]) if sec14 else ""
        if not re.search(r"frozen|acceptance\s+criteria.*met|reopening\s+trigger", sec14_body, re.IGNORECASE):
            issues.append(
                Issue(
                    code="SDVAS_MISSING_STOPPING_DECLARATION",
                    message="Positive release verdict missing explicit Stopping Declaration / version freeze in Section 14.",
                    remediation="Include the SDVAS v2.2.1 Stopping Declaration and version-freeze trigger in Section 14.",
                )
            )

    check_footer_complete(text, issues, r"SDVAS Audit Self-Check Footer")


def validate_external_manuscript(text: str, round_dir: Path | None, issues: list[Issue]) -> None:
    """Deterministic Stage 4.5 / 5.5 pre-submission gate for external manuscripts and preprints."""
    required_sections = [
        ("MS_NO_ABSTRACT", r"#{2,3}\s+Abstract\b", "Missing `## Abstract` section.", "Include a structured Abstract."),
        ("MS_NO_INTRO", r"#{2,3}\s+(?:\d+\.\s*)?Introduction\b", "Missing `## Introduction` section.", "Include an Introduction section."),
        ("MS_NO_METHODS", r"#{2,3}\s+(?:\d+\.\s*)?Methods\b", "Missing `## Methods` section.", "Include a Methods section."),
        ("MS_NO_RESULTS", r"#{2,3}\s+(?:\d+\.\s*)?Results\b", "Missing `## Results` section.", "Include a Results section."),
        ("MS_NO_DISCUSSION", r"#{2,3}\s+(?:\d+\.\s*)?Discussion\b", "Missing `## Discussion` section.", "Include a Discussion section."),
        ("MS_NO_AVAIL", r"#{2,3}\s+(?:\d+\.\s*)?Data\s+and\s+Code\s+Availability\b", "Missing `## Data and Code Availability` section.", "Include Data and Code Availability."),
        ("MS_NO_REFS", r"#{2,3}\s+(?:\d+\.\s*)?References\b", "Missing `## References` section.", "Include a complete References section."),
    ]
    check_required_patterns(text, required_sections, issues)

    # 1. Zero placeholders, leaked internal pipeline tags, or hardcoded developer paths
    if re.search(r"\[ZENODO_DOI_PLACEHOLDER", text, re.IGNORECASE):
        issues.append(
            Issue(
                code="MS_DOI_PLACEHOLDER",
                message="Unfilled `[ZENODO_DOI_PLACEHOLDER ...]` remains in manuscript.",
                remediation="Inject the reserved/minted Zenodo DOI via `--zenodo-doi` before freeze.",
            )
        )
    if re.search(r"(?:[A-Za-z]:\\Users\\|/Users/[A-Za-z0-9_.-]+/)", text):
        issues.append(
            Issue(
                code="MS_HARDCODED_LOCAL_PATH",
                message="Hardcoded local user filesystem path detected in manuscript.",
                remediation="Remove personal OS paths and use portable relative archive paths.",
            )
        )
    if re.search(r"\[(?:S|P|C)\d+[a-z]?\]", text):
        issues.append(
            Issue(
                code="MS_INTERNAL_TAG_LEAK",
                message="Internal discovery pipeline anchor tag (`[S#]`/`[P#]`/`[C#]`) leaked into external manuscript.",
                remediation="Replace all internal pipeline anchor tags with clean numbered bibliography citations `[N]`.",
            )
        )

    # 2. Inferential overclaiming & false-certification guard (context-aware)
    overclaim_patterns = (
        (
            "MS_OVERCLAIM_REFUTES",
            r"\b(?:definitively\s+refut(?:es?|ed)|refuted\s+bulk|bulk\s+re-analysis\s+refutes|fully\s+clears|completely\s+normalized|fully\s+restored)\b",
            "Unhedged refutation/equivalence claim detected (`refutes`/`fully clears`/`completely normalized`/`fully restored`).",
            "Replace with calibrated non-detection language (e.g., 'did not detect a group-level persistence signal' or 'returned close to non-lesional baseline') paired with 95% CIs.",
        ),
        (
            "MS_OVERCLAIM_PROTOCOL_PROOF",
            r"\b(?:proved?\s+physically\s+blind|proves?\s+that\s+.*crawl-out.*blind|proving\s+whole-skin\s+bulk)\b",
            "Across-study observational comparison overstated as causal protocol proof.",
            "Frame as 'consistent with under-recovery across studies' or 'indicates limited sensitivity', noting paired split-biopsy validation is required for causal isolation.",
        ),
        (
            "MS_FALSE_CERTIFICATION",
            r"\b(?:guaranteed\s+accurate|scientifically\s+certified|fully\s+proven)\b",
            "Prohibited false-certification wording detected.",
            "Remove false-certification language and bound claims to inspected evidence.",
        ),
        (
            "MS_INVALID_NULL_PVAL_FALSIFICATION",
            r"(?:falsification\s+boundary|close\s+model|kill\s*(?:rule|criterion|gate))[^\n]{0,120}\bp\s*(?:>|>=|≥)\s*0\.(?:05|10?)\b",
            "Invalid statistical falsification rule detected: non-significant p-value (`p > 0.05` / `p > 0.10`) treated as falsification/absence.",
            "Replace p-value non-significance with a confidence-interval equivalence bound (e.g., upper 95% CI <= threshold).",
        ),
    )
    for line in text.splitlines():
        if re.search(r"\b(?:never|do\s+not|cannot|does\s+not\s+prove|did\s+not\s+prove|avoid|prohibit)\b", line, re.IGNORECASE):
            continue
        for code, pat, msg, rem in overclaim_patterns:
            if re.search(pat, line, re.IGNORECASE):
                issues.append(Issue(code=code, message=f"{msg} Line snippet: `{line.strip()[:120]}`", remediation=rem))

    # 3. Pre-registration scope guard for unregistered future Tier-2 wet-lab proposals
    for line in text.splitlines():
        if re.search(
            r"\b(?:we\s+pre-register\s+(?:two|these)|pre-registered\s+(?:archived\s+FFPE|Tier-2|wet-lab\s+falsif)|Pre-registered\s+falsification\s+boundary)\b",
            line,
            re.IGNORECASE,
        ):
            if not re.search(r"\b(?:OSF|PROSPERO|NCT\d{8}|ISRCTN|AsPredicted|osf\.io)\b", line, re.IGNORECASE):
                issues.append(
                    Issue(
                        code="MS_UNREGISTERED_PREREG_CLAIM",
                        message=f"Future Tier-2 wet-lab protocol is labeled 'pre-registered' without an independent timestamped registry identifier: `{line.strip()[:120]}`",
                        remediation="Label future experimental designs as 'proposed prospective falsification protocols' unless backed by an independent public registration ID.",
                    )
                )

    # 4. Eponymous methodology citation check (e.g., Lipsitch negative-control framework)
    refs_split = re.split(r"^#{2,3}\s+(?:\d+\.\s*)?References\b", text, maxsplit=1, flags=re.MULTILINE | re.IGNORECASE)
    body_text = refs_split[0]
    refs_text = refs_split[1] if len(refs_split) > 1 else ""
    if re.search(r"\bLipsitch\b", body_text) and not re.search(r"\bLipsitch\b", refs_text):
        issues.append(
            Issue(
                code="MS_UNCITED_LIPSITCH",
                message="Manuscript invokes 'Lipsitch' negative-control methodology without citing Lipsitch et al. (2010) in References.",
                remediation="Cite Lipsitch, Tchetgen Tchetgen, & Cohen (2010, Epidemiology, PMID:20335814) and distinguish negative-control checks from permutation null distributions.",
            )
        )

    # 5. Balanced-Exploratory Disclosure check for INVALID / QC FAILED runs
    if re.search(r"INVALID\s*/\s*QC\s+FAILED", body_text, re.IGNORECASE):
        if not re.search(r"\bexploratory\b", body_text, re.IGNORECASE):
            issues.append(
                Issue(
                    code="MS_OMITTED_EXPLORATORY_DISCLOSURE",
                    message="Manuscript mentions `INVALID / QC FAILED` without explicitly labeling secondary findings as exploratory.",
                    remediation="Include explicit Balanced-Exploratory Disclosure for all outputs from QC-failed stages.",
                )
            )

    # 6. Numeric inline-citation range integrity ([N] <= number of References)
    ref_lines = [ln for ln in refs_text.splitlines() if re.match(r"^\s*\d+\.\s+", ln)]
    n_refs = len(ref_lines)
    if n_refs > 0:
        max_cited = 0
        # Strip Markdown links `[label](url)` and inline code spans before scanning numeric citations `[N]`
        clean_body = re.sub(r"\[[^\]]+\]\([^)]+\)", "", body_text)
        clean_body = re.sub(r"`[^`]+`", "", clean_body)
        for m in re.finditer(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\](?!\()", clean_body):
            for num_s in re.findall(r"\d+", m.group(1)):
                num = int(num_s)
                if num > max_cited:
                    max_cited = num
        if max_cited > n_refs:
            issues.append(
                Issue(
                    code="MS_CITATION_INDEX_OUT_OF_RANGE",
                    message=f"Inline numeric citation `[{max_cited}]` exceeds bibliography count (`{n_refs}`).",
                    remediation="Re-synchronize inline citation indices with the References list.",
                )
            )

    # 7. Bundled standalone archive integrity checks (when zenodo_bundle exists alongside manuscript)
    if round_dir is not None:
        bundle_dir = round_dir / "zenodo_bundle"
        bundle_code_dir = bundle_dir / "code"
        if bundle_code_dir.is_dir():
            for pyf in sorted(bundle_code_dir.glob("*.py")):
                py_txt = pyf.read_text(encoding="utf-8", errors="replace")
                if re.search(r"[A-Za-z]:\\Users\\", py_txt):
                    issues.append(
                        Issue(
                            code="MS_BUNDLE_CODE_HARDCODED_PATH",
                            message=f"Bundled reproducibility script `{pyf.name}` contains a hardcoded personal Windows path (`C:\\Users\\...`).",
                            remediation=f"Replace hardcoded absolute paths in `{pyf.name}` with portable bundle-relative / CLI path resolution.",
                        )
                    )
        bundle_ms_dir = bundle_dir / "manuscript"
        if bundle_ms_dir.is_dir():
            for bmd in sorted(bundle_ms_dir.glob("*.md")):
                bmd_txt = bmd.read_text(encoding="utf-8", errors="replace")
                if "](figures/" in bmd_txt:
                    issues.append(
                        Issue(
                            code="MS_BUNDLE_BROKEN_FIGURE_LINK",
                            message=f"Bundled manuscript `{bmd.name}` inside `zenodo_bundle/manuscript/` contains broken `](figures/` links instead of `](../figures/`.",
                            remediation="Rewrite bundled manuscript Markdown figure links to `](../figures/`.",
                        )
                    )
        sums_path = bundle_dir / "SHA256SUMS.txt"
        if sums_path.is_file():
            listed_rel: set[str] = set()
            for raw_ln in sums_path.read_text(encoding="utf-8", errors="replace").splitlines():
                ln = raw_ln.strip()
                if not ln:
                    continue
                parts = ln.split("  ", 1)
                if len(parts) != 2:
                    continue
                exp_hex, rel = parts[0].strip(), parts[1].strip()
                listed_rel.add(rel)
                target_f = bundle_dir / rel
                if not target_f.is_file():
                    issues.append(
                        Issue(
                            code="MS_BUNDLE_SHA256_MISSING_FILE",
                            message=f"`SHA256SUMS.txt` references missing file `{rel}`.",
                            remediation="Regenerate `zenodo_bundle/` and `SHA256SUMS.txt` cleanly.",
                        )
                    )
                else:
                    act_hex = hashlib.sha256(target_f.read_bytes()).hexdigest()
                    if act_hex != exp_hex:
                        issues.append(
                            Issue(
                                code="MS_BUNDLE_SHA256_MISMATCH",
                                message=f"`SHA256SUMS.txt` hash mismatch for `{rel}`.",
                                remediation="Recompute `SHA256SUMS.txt` after all bundle files are written.",
                            )
                        )
            actual_rel = {
                p.relative_to(bundle_dir).as_posix()
                for p in bundle_dir.rglob("*")
                if p.is_file() and p.name != "SHA256SUMS.txt"
            }
            unlisted = sorted(actual_rel - listed_rel)
            if unlisted:
                issues.append(
                    Issue(
                        code="MS_BUNDLE_SHA256_UNLISTED",
                        message=f"`zenodo_bundle/` contains files missing from `SHA256SUMS.txt`: {', '.join(unlisted[:5])}.",
                        remediation="Hash 100% of bundle files (excluding `SHA256SUMS.txt` itself).",
                    )
                )


def validate_peer_review(text: str, issues: list[Issue]) -> None:
    """Deterministic Stage 5.5 validator for independent adversarial peer-review reports."""
    required_sections = [
        ("PR_NO_SEC1", r"#{2,4}\s+1\.\s*Executive\s+Assessment", "Missing `## 1. Executive Assessment & Decision`.", "Include Section 1 with PEER REVIEW DECISION."),
        ("PR_NO_SEC2", r"#{2,4}\s+2\.\s*Seven-Axis\s+Review\s+Matrix", "Missing `## 2. Seven-Axis Review Matrix`.", "Include Section 2 scoring Axes 1-7."),
        ("PR_NO_SEC3", r"#{2,4}\s+3\.\s*Major\s+Concerns", "Missing `## 3. Major Concerns`.", "Include Section 3 with `REV-MAJ-###` entries or explicit `None`."),
        ("PR_NO_SEC4", r"#{2,4}\s+4\.\s*Minor\s+Concerns", "Missing `## 4. Minor Concerns`.", "Include Section 4 with `REV-MIN-###` entries or explicit `None`."),
        ("PR_NO_SEC5", r"#{2,4}\s+5\.\s*Standalone\s+Archive", "Missing `## 5. Standalone Archive & Reproducibility Spot-Check`.", "Include Section 5 archive verification."),
    ]
    check_required_patterns(text, required_sections, issues)

    dec_match = re.search(
        r"PEER\s+REVIEW\s+DECISION\s*=\s*(ACCEPT|MINOR\s+REVISION|MAJOR\s+REVISION|REJECT)\b",
        text,
        re.IGNORECASE,
    )
    if not dec_match:
        issues.append(
            Issue(
                code="PR_NO_DECISION",
                message="Missing explicit `PEER REVIEW DECISION = ACCEPT | MINOR REVISION | MAJOR REVISION | REJECT`.",
                remediation="State one canonical peer-review decision in Section 1.",
            )
        )
    decision = re.sub(r"\s+", " ", dec_match.group(1)).upper() if dec_match else ""

    sec3 = extract_section(text, r"3\.\s*Major\s+Concerns")
    has_open_major = False
    if sec3:
        for line in sec3.splitlines()[1:]:
            if re.search(r"\bREV-MAJ-\d+\b", line) and not re.search(r"\b(?:closed|resolved|fixed)\b", line, re.IGNORECASE):
                has_open_major = True
                break
    if decision == "ACCEPT" and has_open_major:
        issues.append(
            Issue(
                code="PR_ACCEPT_WITH_MAJOR_CONCERN",
                message="Fail-closed violation: `PEER REVIEW DECISION = ACCEPT` cannot coexist with an unresolved `REV-MAJ-###` concern.",
                remediation="Downgrade decision to `MAJOR REVISION` / `MINOR REVISION` or verify all `REV-MAJ-###` items are closed.",
            )
        )

    check_footer_complete(text, issues, r"Peer Review Self-Check Footer")


def _validate_stage_manifest(
    stage: str,
    text: str,
    file_path: Path,
    round_dir: Path | None,
    cutoff_date: str | None,
    require_manifest: bool,
    issues: list[Issue],
) -> None:
    if round_dir is None:
        return
    if stage == "artifact_2b":
        mpath = round_dir / f"{file_path.stem}.manifest.json"
    else:
        stage_to_manifest = {
            "artifact_1": "artifact_1.manifest.json",
            "critique_2a": "critique_2a.manifest.json",
            "critique_part2": "critique_verdict.manifest.json",
            "validation_part2": "validation_scorecard.manifest.json",
        }
        if stage not in stage_to_manifest:
            return
        mpath = round_dir / stage_to_manifest[stage]

    if not mpath.exists():
        if require_manifest:
            issues.append(
                Issue(
                    code="MANIFEST_MISSING",
                    message=f"Required JSON sidecar `{mpath.name}` is missing in `{round_dir}`.",
                    remediation=f"Emit `{mpath.name}` alongside `{file_path.name}` conforming to `schema_models.py`.",
                )
            )
        return

    if stage == "artifact_1":
        m_issues = schema_models.validate_artifact1_manifest(mpath, md_text=text, cutoff_date=cutoff_date)
    elif stage == "artifact_2b":
        m_issues = schema_models.validate_artifact2b_manifest(mpath, md_text=text)
    elif stage == "critique_2a":
        m_issues = schema_models.validate_critique2a_manifest(mpath, md_text=text, cutoff_date=cutoff_date)
    elif stage == "critique_part2":
        m_issues = schema_models.validate_critique_manifest(
            mpath, md_text=text, require_db_provenance=require_manifest
        )
    else:
        has_ft = artifact1_has_fulltext(round_dir)
        unv: set[str] = set()
        if (round_dir / "audit_turn1.md").exists():
            unv = extract_unverified_ids((round_dir / "audit_turn1.md").read_text(encoding="utf-8", errors="replace"))
        m_issues = schema_models.validate_scorecard_manifest(
            mpath, md_text=text, has_fulltext=has_ft, unverified_ids=unv
        )

    for mi in m_issues:
        issues.append(Issue(code=mi.code, message=mi.message, remediation=mi.remediation, severity=mi.severity))


def validate_artifact(
    stage: str,
    file_path: Path,
    round_dir: Path | None = None,
    cutoff_date: str | None = None,
    skip_local_file_check: bool = False,
    require_manifest: bool = False,
) -> dict:
    if round_dir is not None:
        round_dir = round_dir.resolve()
    issues: list[Issue] = []
    if stage not in STAGES:
        issues.append(Issue(code="INVALID_STAGE", message=f"Unknown stage `{stage}`. Valid stages: {', '.join(STAGES)}"))
        return {"stage": stage, "file": str(file_path), "passed": False, "error_count": len(issues), "warning_count": 0, "errors": [asdict(i) for i in issues], "warnings": []}

    if not file_path.exists():
        issues.append(Issue(code="FILE_NOT_FOUND", message=f"Artifact file does not exist: {file_path}"))
        return {"stage": stage, "file": str(file_path), "passed": False, "error_count": len(issues), "warning_count": 0, "errors": [asdict(i) for i in issues], "warnings": []}

    text = file_path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        issues.append(Issue(code="FILE_EMPTY", message=f"Artifact file is empty: {file_path}"))
        return {"stage": stage, "file": str(file_path), "passed": False, "error_count": len(issues), "warning_count": 0, "errors": [asdict(i) for i in issues], "warnings": []}

    # Check global Retrospective Benchmark T0 cutoff if requested
    check_cutoff_date(text, cutoff_date, issues)

    dispatch = {
        "target_problem": lambda: validate_target_problem(text, issues),
        "artifact_1": lambda: validate_artifact_1(text, issues),
        "artifact_2a": lambda: validate_artifact_2a(text, issues),
        "artifact_2b": lambda: validate_artifact_2b(
            text, issues, round_dir=round_dir, file_path=file_path, require_manifest=require_manifest
        ),
        "critique_2a": lambda: validate_critique_2a(text, issues),
        "critique_part1": lambda: validate_critique_part1(text, issues),
        "critique_2b2a_reality_audit": lambda: [
            issues.append(Issue(code=mi.code, message=mi.message, remediation=mi.remediation, severity=mi.severity))
            for mi in schema_models.validate_reality_audit_manifest(file_path)
        ],
        "critique_part2": lambda: validate_critique_part2(text, issues),
        "audit_turn1": lambda: validate_audit_turn1(text, issues),
        "validation_part1": lambda: validate_validation_part1(text, round_dir, issues),
        "validation_part2": lambda: validate_validation_part2(
            text, round_dir, issues, require_manifest=require_manifest
        ),
        "artifact_4_grade": lambda: validate_artifact_4_grade(text, round_dir, issues),
        "external_proposal": lambda: validate_external_proposal(
            text, round_dir, issues, skip_local_file_check=skip_local_file_check
        ),
        "external_manuscript": lambda: validate_external_manuscript(text, round_dir, issues),
        "sdvas_audit": lambda: validate_sdvas_audit(text, issues),
        "peer_review": lambda: validate_peer_review(text, issues),
    }
    dispatch[stage]()
    _validate_stage_manifest(
        stage=stage,
        text=text,
        file_path=file_path,
        round_dir=round_dir,
        cutoff_date=cutoff_date,
        require_manifest=require_manifest,
        issues=issues,
    )

    errors = [asdict(i) for i in issues if i.severity == "ERROR"]
    warnings = [asdict(i) for i in issues if i.severity == "WARNING"]
    return {
        "stage": stage,
        "file": str(file_path),
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Gate Validator for Abductive Discovery Critic v1.7 artifacts."
    )
    parser.add_argument("--stage", required=True, choices=STAGES, help="Pipeline stage key to validate.")
    parser.add_argument("--file", required=True, type=Path, help="Path to the artifact Markdown file.")
    parser.add_argument("--round-dir", type=Path, default=None, help="Round directory for cross-file checks (e.g., studies/<study>/artifacts/round_1 or legacy artifacts/round_1).")
    parser.add_argument("--cutoff-date", type=str, default=None, help="Optional YYYY-MM-DD retrospective benchmark cutoff (T0).")
    parser.add_argument("--skip-local-file-check", action="store_true", help="Skip data/papers/ existence checks (for CI where gitignored PDFs are absent).")
    parser.add_argument("--require-manifest", action="store_true", help="Require JSON sidecar manifests (*.manifest.json) for supported stages.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    parsed = parser.parse_args(argv)

    round_dir = parsed.round_dir or parsed.file.parent
    result = validate_artifact(
        parsed.stage,
        parsed.file,
        round_dir=round_dir,
        cutoff_date=parsed.cutoff_date,
        skip_local_file_check=parsed.skip_local_file_check,
        require_manifest=parsed.require_manifest,
    )

    if parsed.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] stage={result['stage']} file={result['file']} errors={result['error_count']}")
        for err in result["errors"]:
            print(f"  - [{err['code']}] {err['message']}")
            if err.get("remediation"):
                print(f"      Fix: {err['remediation']}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
