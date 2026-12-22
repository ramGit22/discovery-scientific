#!/usr/bin/env python3
"""
Deterministic JSON Sidecar Schema Models for Abductive Discovery Critic v1.7.

Pure Python 3.12 standard library (zero external dependencies).
Pairs human-readable Markdown discovery artifacts with machine-strict JSON sidecar manifests
(`artifact_1.manifest.json`, `critique_verdict.manifest.json`, `validation_scorecard.manifest.json`)
to eliminate Markdown-table regex fragility while remaining 100% backward-compatible with
legacy Markdown-only rounds (round_1, round_2).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

VALID_EVIDENCE_STATES = (
    "Discovered",
    "Inspected",
    "Retrieved",
    "Analysed",
    "Independently Replicated",
)

VALID_SOURCE_CATEGORIES = (
    "failed_null",
    "outlier_resilience",
    "orthogonal",
    "standard",
)

VALID_SPLIT_VERDICTS = (
    "Demonstrated",
    "Supported Extrapolation",
    "Unresolved",
    "Unmeasured White Space",
    "Hard Violation",
)

MANDATORY_REALITY_KEYS = (
    "subcellular_topology",
    "tissue_expression",
    "concentration_affinity",
    "timescale_match",
    "human_orthology",
    "prior_art_safety",
    "human_genetics_5r",
)

BLOCK_A_KEYS = (
    "dim1_evidence_quality",
    "dim2_reproducibility",
    "dim5_formal_causal_support",
    "dim8_safety_selectivity_margins",
)

BLOCK_B_KEYS = (
    "dim3_novelty_profile",
    "dim4_explanatory_discriminating_power",
    "dim6_feasibility_of_falsification",
    "dim7_biophysical_translational_viability",
    "dim9_expected_information_gain",
)

DEPRECATED_BLOCK_A_ALIASES = {
    "dim2_causal_identification": "dim2_reproducibility",
    "dim5_feasibility": "dim5_formal_causal_support",
    "dim8_falsifiability": "dim8_safety_selectivity_margins",
}

DEPRECATED_BLOCK_B_ALIASES = {
    "dim3_mechanistic_novelty": "dim3_novelty_profile",
    "dim4_explanatory_breadth": "dim4_explanatory_discriminating_power",
    "dim6_translational_upside": "dim6_feasibility_of_falsification",
    "dim7_cross_domain_synthesis": "dim7_biophysical_translational_viability",
    "dim9_paradigm_leverage": "dim9_expected_information_gain",
}

FORBIDDEN_COMPOSITE_KEYS = frozenset(
    {
        "total_score",
        "average_score",
        "composite_score",
        "overall_score",
        "combined_score",
        "mean_score",
    }
)

DECISION_TO_HANDOFF = {
    "ADVANCE": "advance_brief.md",
    "REVISE": "artifact_3_mutation.md",
    "DEFER": "artifact_3_mutation.md",
    "PARK": "parked_lead.md",
    "REJECT": "closure_postmortem.md",
}


@dataclass
class ManifestIssue:
    code: str
    message: str
    remediation: str = ""
    severity: str = "ERROR"


def _load_manifest(path: Path, issues: list[ManifestIssue], prefix: str) -> dict[str, Any] | None:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        issues.append(
            ManifestIssue(
                code=f"{prefix}_MANIFEST_INVALID_JSON",
                message=f"Failed to parse `{path.name}` as valid JSON: {exc}",
                remediation=f"Fix JSON syntax errors in `{path.name}`.",
            )
        )
        return None
    if not isinstance(raw, dict):
        issues.append(
            ManifestIssue(
                code=f"{prefix}_MANIFEST_NOT_OBJECT",
                message=f"`{path.name}` root must be a JSON object.",
                remediation=f"Format `{path.name}` as a top-level JSON dictionary.",
            )
        )
        return None
    return raw


def validate_artifact1_manifest(
    manifest_path: Path,
    md_text: str | None = None,
    cutoff_date: str | None = None,
) -> list[ManifestIssue]:
    """Validate `artifact_1.manifest.json` schema invariants and cross-check against `artifact_1.md`."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(manifest_path, issues, "A1")
    if data is None:
        return issues

    sources = data.get("sources")
    if not isinstance(sources, list) or not (5 <= len(sources) <= 8):
        cnt = len(sources) if isinstance(sources, list) else "non-list"
        issues.append(
            ManifestIssue(
                code="A1_MANIFEST_SOURCE_COUNT",
                message=f"`artifact_1.manifest.json` must list 5 to 8 `sources`; found {cnt}.",
                remediation="Populate 5 to 8 immutable [S1]..[S8] entries in `sources`.",
            )
        )
        return issues

    cutoff_year: int | None = None
    if cutoff_date:
        m_cut = re.match(r"^(\d{4})", cutoff_date.strip())
        if m_cut:
            cutoff_year = int(m_cut.group(1))

    seen_ids: set[str] = set()
    cat_counts = {c: 0 for c in VALID_SOURCE_CATEGORIES}

    for idx, src in enumerate(sources):
        if not isinstance(src, dict):
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_ENTRY_TYPE",
                    message=f"`sources[{idx}]` must be a JSON object.",
                )
            )
            continue

        sid = str(src.get("id", "")).strip()
        if not re.match(r"^\[S\d+\]$", sid):
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_BAD_ID",
                    message=f"`sources[{idx}].id` (`{sid}`) must match `[S#]` format.",
                    remediation="Use immutable source tags `[S1]`..`[S8]`.",
                )
            )
        elif sid in seen_ids:
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_DUPLICATE_ID",
                    message=f"Duplicate source ID `{sid}` in `artifact_1.manifest.json`.",
                )
            )
        seen_ids.add(sid)

        ident = str(src.get("identifier", "")).strip()
        if not ident:
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_MISSING_IDENTIFIER",
                    message=f"Source `{sid}` is missing a verifiable `identifier` (PMID/PMC/DOI/NCT/GEO).",
                )
            )

        yr = src.get("year")
        if not isinstance(yr, int) or isinstance(yr, bool) or not (1900 <= yr <= 2035):
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_BAD_YEAR",
                    message=f"Source `{sid}` has invalid integer `year`: `{yr}`.",
                )
            )
        elif cutoff_year is not None and yr > cutoff_year:
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_CUTOFF_LEAK",
                    message=f"Source `{sid}` year `{yr}` exceeds Retrospective Benchmark T0 (`{cutoff_date}`).",
                    remediation=f"Exclude all sources published after `{cutoff_date}`.",
                )
            )

        cat = str(src.get("category", "")).strip()
        if cat not in VALID_SOURCE_CATEGORIES:
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_BAD_CATEGORY",
                    message=f"Source `{sid}` has invalid `category` `{cat}`.",
                    remediation=f"Use one of: {', '.join(VALID_SOURCE_CATEGORIES)}.",
                )
            )
        else:
            cat_counts[cat] += 1

        ev = str(src.get("evidence_state", "")).strip()
        if ev not in VALID_EVIDENCE_STATES:
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_BAD_STATE",
                    message=f"Source `{sid}` has invalid `evidence_state` `{ev}`.",
                    remediation=f"Use strictly one of: {', '.join(VALID_EVIDENCE_STATES)}.",
                )
            )

        quote = str(src.get("verbatim_quote", "")).strip()
        q_words = quote.split()
        if len(q_words) > 25:
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_QUOTE_TOO_LONG",
                    message=f"Source `{sid}` `verbatim_quote` has {len(q_words)} words (max 25).",
                    remediation="Trim `verbatim_quote` to <= 25 words.",
                )
            )

    gaps = data.get("quota_gap_notes") if isinstance(data.get("quota_gap_notes"), dict) else {}
    if cat_counts["failed_null"] < 2 and not str(gaps.get("failed_null", "")).strip():
        issues.append(
            ManifestIssue(
                code="A1_MANIFEST_QUOTA_FAILED_NULL",
                message=f"Mandatory Composition Quota requires >=2 `failed_null` sources (found {cat_counts['failed_null']}) or a logged `quota_gap_notes.failed_null`.",
                remediation="Include >=2 failed/null/contradictory sources or document the exact search gap.",
            )
        )
    if cat_counts["outlier_resilience"] < 1 and not str(gaps.get("outlier_resilience", "")).strip():
        issues.append(
            ManifestIssue(
                code="A1_MANIFEST_QUOTA_OUTLIER",
                message="Mandatory Composition Quota requires >=1 `outlier_resilience` source or a logged `quota_gap_notes.outlier_resilience`.",
            )
        )
    if cat_counts["orthogonal"] < 1 and not str(gaps.get("orthogonal", "")).strip():
        issues.append(
            ManifestIssue(
                code="A1_MANIFEST_QUOTA_ORTHOGONAL",
                message="Mandatory Composition Quota requires >=1 `orthogonal` source or a logged `quota_gap_notes.orthogonal`.",
            )
        )

    if data.get("contains_hypotheses") is not False:
        issues.append(
            ManifestIssue(
                code="A1_MANIFEST_HYPOTHESIS_FLAG",
                message="`artifact_1.manifest.json` must explicitly declare `\"contains_hypotheses\": false`.",
                remediation="Set `\"contains_hypotheses\": false` and keep Artifact 1 100% neutral.",
            )
        )

    if md_text:
        md_ids = set(re.findall(r"\[S\d+\]", md_text))
        if seen_ids and md_ids != seen_ids:
            missing_in_md = sorted(seen_ids - md_ids)
            missing_in_json = sorted(md_ids - seen_ids)
            issues.append(
                ManifestIssue(
                    code="A1_MANIFEST_ID_DRIFT",
                    message=f"Source ID mismatch between `artifact_1.md` and `artifact_1.manifest.json` (missing in MD: {missing_in_md}; missing in JSON: {missing_in_json}).",
                    remediation="Synchronize `[S#]` IDs between `artifact_1.md` and `artifact_1.manifest.json`.",
                )
            )

    return issues


def validate_critique_manifest(
    manifest_path: Path,
    md_text: str | None = None,
) -> list[ManifestIssue]:
    """Validate `critique_verdict.manifest.json` schema invariants against Engine 2 rules."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(manifest_path, issues, "CP2")
    if data is None:
        return issues

    dag = data.get("dag")
    if not isinstance(dag, dict):
        issues.append(
            ManifestIssue(
                code="CP2_MANIFEST_NO_DAG",
                message="Missing `dag` object in `critique_verdict.manifest.json`.",
                remediation="Include `dag` with `exposure_X`, `mediator_M`, `outcome_Y`, `confounders_C`, and `colliders_S`.",
            )
        )
    else:
        for req_str in ("exposure_X", "mediator_M", "outcome_Y"):
            if not str(dag.get(req_str, "")).strip():
                issues.append(
                    ManifestIssue(
                        code="CP2_MANIFEST_DAG_INCOMPLETE",
                        message=f"`dag.{req_str}` must be a non-empty string.",
                    )
                )
        for req_list in ("confounders_C", "colliders_S"):
            if not isinstance(dag.get(req_list), list) or len(dag.get(req_list, [])) == 0:
                issues.append(
                    ManifestIssue(
                        code="CP2_MANIFEST_DAG_LIST_EMPTY",
                        message=f"`dag.{req_list}` must be a non-empty list of concrete cohort variables (or `[\"None identified\"]`).",
                    )
                )

    ra = data.get("reality_audit")
    if not isinstance(ra, dict):
        issues.append(
            ManifestIssue(
                code="CP2_MANIFEST_NO_REALITY_AUDIT",
                message="Missing `reality_audit` object in `critique_verdict.manifest.json`.",
            )
        )
    else:
        for rk in MANDATORY_REALITY_KEYS:
            val = ra.get(rk)
            if val not in VALID_SPLIT_VERDICTS:
                issues.append(
                    ManifestIssue(
                        code="CP2_MANIFEST_BAD_REALITY_VERDICT",
                        message=f"`reality_audit.{rk}` (`{val}`) must be one of: {', '.join(VALID_SPLIT_VERDICTS)}.",
                    )
                )

    models = data.get("models")
    if not isinstance(models, dict):
        issues.append(
            ManifestIssue(
                code="CP2_MANIFEST_NO_MODELS",
                message="Missing `models` dictionary (`model_1`, `model_2_null`, `model_3_wildcard`).",
            )
        )
    else:
        for mk in ("model_1", "model_2_null", "model_3_wildcard"):
            mobj = models.get(mk)
            if not isinstance(mobj, dict) or not str(mobj.get("name", "")).strip():
                issues.append(
                    ManifestIssue(
                        code="CP2_MANIFEST_MODEL_MISSING",
                        message=f"`models.{mk}` must be an object with a non-empty `name`.",
                    )
                )
                continue
            if mk in ("model_1", "model_3_wildcard"):
                survives = mobj.get("survives")
                hard_v = mobj.get("has_hard_violation")
                if not isinstance(survives, bool) or not isinstance(hard_v, bool):
                    issues.append(
                        ManifestIssue(
                            code="CP2_MANIFEST_MODEL_FLAGS",
                            message=f"`models.{mk}` requires boolean `survives` and `has_hard_violation`.",
                        )
                    )
                elif survives and hard_v:
                    issues.append(
                        ManifestIssue(
                            code="CP2_MANIFEST_SURVIVES_HARD_VIOLATION",
                            message=f"`models.{mk}` (`{mobj.get('name')}`) cannot survive (`survives=true`) with an unresolved `Hard Violation` (`has_hard_violation=true`).",
                            remediation="Apply Step 13.5 Minimal Viable Repair to resolve the Hard Violation or set `survives: false`.",
                        )
                    )
                if mk == "model_3_wildcard" and mobj.get("is_white_space") is True and hard_v is False and survives is False:
                    issues.append(
                        ManifestIssue(
                            code="CP2_MANIFEST_WILDCARD_PRUNED_WITHOUT_VIOLATION",
                            message="Wildcard White-Space Protection violated: `model_3_wildcard` (`is_white_space=true`, `has_hard_violation=false`) was pruned (`survives=false`).",
                            remediation="Preserve genuine `Unmeasured White Space` wildcards without Hard Violations as surviving discovery targets.",
                        )
                    )

    return issues


def validate_scorecard_manifest(
    manifest_path: Path,
    md_text: str | None = None,
    has_fulltext: bool | None = None,
    unverified_ids: set[str] | None = None,
) -> list[ManifestIssue]:
    """Validate `validation_scorecard.manifest.json` against Engine 3 Turn 2B invariants."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(manifest_path, issues, "VP2")
    if data is None:
        return issues

    bad_comp = FORBIDDEN_COMPOSITE_KEYS.intersection({k.lower() for k in data.keys()})
    if bad_comp:
        issues.append(
            ManifestIssue(
                code="VP2_MANIFEST_AVERAGED_SCORE",
                message=f"Forbidden composite/averaged score field(s) in `validation_scorecard.manifest.json`: {sorted(bad_comp)}.",
                remediation="Keep `block_a` and `block_b` strictly non-averaged with zero composite totals.",
            )
        )

    for block_name, expected_keys, alias_map in (
        ("block_a", BLOCK_A_KEYS, DEPRECATED_BLOCK_A_ALIASES),
        ("block_b", BLOCK_B_KEYS, DEPRECATED_BLOCK_B_ALIASES),
    ):
        blk = data.get(block_name)
        if not isinstance(blk, dict):
            issues.append(
                ManifestIssue(
                    code="VP2_MANIFEST_MISSING_BLOCK",
                    message=f"Missing `{block_name}` dictionary in `validation_scorecard.manifest.json`.",
                )
            )
            continue
        bad_blk_comp = FORBIDDEN_COMPOSITE_KEYS.intersection({k.lower() for k in blk.keys()})
        if bad_blk_comp:
            issues.append(
                ManifestIssue(
                    code="VP2_MANIFEST_AVERAGED_SCORE",
                    message=f"Forbidden composite/averaged field inside `{block_name}`: {sorted(bad_blk_comp)}.",
                )
            )
        canonical_to_alias = {canon: old for old, canon in alias_map.items()}
        for dk in expected_keys:
            old_key = canonical_to_alias.get(dk)
            has_canon = dk in blk
            has_alias = bool(old_key and old_key in blk)
            if has_canon and has_alias:
                issues.append(
                    ManifestIssue(
                        code="VP2_MANIFEST_CONFLICTING_DIM_KEY",
                        message=f"`{block_name}` specifies both canonical `{dk}` and deprecated alias `{old_key}`.",
                        remediation=f"Keep only canonical key `{dk}` in `{block_name}`.",
                    )
                )
                continue
            val = blk.get(dk) if has_canon else (blk.get(old_key) if has_alias else None)
            if not isinstance(val, int) or isinstance(val, bool) or not (0 <= val <= 3):
                issues.append(
                    ManifestIssue(
                        code="VP2_MANIFEST_BAD_DIM_SCORE",
                        message=f"`{block_name}.{dk}` (`{val}`) must be an integer from 0 to 3.",
                    )
                )

    if has_fulltext is False and isinstance(data.get("block_a"), dict):
        dim1 = data["block_a"].get("dim1_evidence_quality")
        if isinstance(dim1, int) and dim1 > 1:
            issues.append(
                ManifestIssue(
                    code="VP2_MANIFEST_DIM1_CAP",
                    message=f"`block_a.dim1_evidence_quality` is `{dim1}`, exceeding the 1/3 cap when zero full texts/raw datasets were inspected.",
                    remediation="Cap `dim1_evidence_quality` at <= 1 or retrieve full-text evidence.",
                )
            )

    supp_ids = data.get("primary_support_ids")
    if not isinstance(supp_ids, list):
        issues.append(
            ManifestIssue(
                code="VP2_MANIFEST_NO_SUPPORT_IDS",
                message="`primary_support_ids` must be a list of verified `[S#]`/`[C#]`/`[P#]` IDs.",
            )
        )
    elif unverified_ids:
        leaked = sorted(set(str(x).strip() for x in supp_ids).intersection(unverified_ids))
        if leaked:
            issues.append(
                ManifestIssue(
                    code="VP2_MANIFEST_UNVERIFIED_LEAK",
                    message=f"Turn 1 `UNVERIFIED` ID(s) listed in `primary_support_ids`: {leaked}.",
                    remediation="Remove `UNVERIFIED` citations from `primary_support_ids`.",
                )
            )

    decision = str(data.get("final_decision", "")).strip().upper()
    if decision not in DECISION_TO_HANDOFF:
        issues.append(
            ManifestIssue(
                code="VP2_MANIFEST_BAD_DECISION",
                message=f"`final_decision` (`{decision}`) must be one of: {', '.join(DECISION_TO_HANDOFF.keys())}.",
            )
        )
    else:
        expected_handoff = DECISION_TO_HANDOFF[decision]
        handoff = str(data.get("handoff_file", "")).strip()
        if Path(handoff).name != expected_handoff:
            issues.append(
                ManifestIssue(
                    code="VP2_MANIFEST_HANDOFF_MISMATCH",
                    message=f"`final_decision` `{decision}` requires `handoff_file` `{expected_handoff}`, got `{handoff}`.",
                    remediation=f"Set `handoff_file` to `{expected_handoff}`.",
                )
            )
        if md_text:
            dec_m = re.search(
                r"Final\s+Scientific\s+Decision[^\n:]*:\s*\*?\*?`?(ADVANCE|REVISE|DEFER|PARK|REJECT)\b",
                md_text,
                re.IGNORECASE,
            )
            if dec_m and dec_m.group(1).upper() != decision:
                issues.append(
                    ManifestIssue(
                        code="VP2_MANIFEST_DECISION_DRIFT",
                        message=f"Decision drift: `validation_part2.md` declares `{dec_m.group(1).upper()}` while `validation_scorecard.manifest.json` declares `{decision}`.",
                        remediation="Synchronize `Final Scientific Decision` between Markdown and JSON sidecar.",
                    )
                )

    return issues
