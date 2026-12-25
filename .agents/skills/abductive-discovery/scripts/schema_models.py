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

FORBIDDEN_PROBE_CONTRAST_KEYS = frozenset(
    {
        "log2fc",
        "logfc",
        "fold_change",
        "p_value",
        "pval",
        "padj",
        "fdr",
        "t_stat",
        "z_score",
        "responder_vs_nonresponder",
        "case_vs_control",
        "treatment_vs_control",
        "effect_size",
        "delta_mean",
    }
)

INFEASIBLE_PROBE_VERDICTS = frozenset(
    {
        "UNDERPOWERED_OR_SPARSE",
        "METADATA_MISSING",
        "COMPARTMENT_BLIND",
        "INFEASIBLE",
    }
)

RECOGNIZED_DB_TOOL_RE = re.compile(
    r"\b(?:HPA|Human\s+Protein\s+Atlas|GTEx|Open\s*Targets?|gnomAD|ClinVar|AlphaGenome|"
    r"ChEMBL|PubChem|UniProt|Ensembl|AlphaFold|PDB|ClinicalTrials|NCT\d{8}|openFDA|"
    r"Reactome|STRING|biophysics_check|Python|PubMed|Europe\s*PMC|OpenAlex|RDKit|"
    r"N/A\s*[—\-]+\s*(?:Biophysical|Non-Genetic|Not\s+Applicable)|Literature\s*/\s*Kinetic)\b",
    re.IGNORECASE,
)

DIMENSIONAL_UNIT_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:μm|um|mm|cm|nm|pM|nM|μM|uM|mM|M|ms|sec|s|min|hr|h|days?|wk|weeks?|"
    r"Pa|kPa|MPa|pN|nN|kT|kcal|kJ|J|mol|mmol|μmol|umol|Da|kDa|mV|Hz|mL|μL|uL|L|ng|mg|μg|ug|kg|"
    r"TPM|FPKM|CPM|bp|kb|Mb|°C|K|cells?)\b)"
    r"|(?:(?:μm|um|mm|nm|nM|μM|uM|mM|pM|kPa|Pa|kT|kDa|mV|TPM|CPM|mg/mL|ng/mL|μm\^?2/s|um\^?2/s|s\^-1|min\^-1|h\^-1))",
)

RELATIONAL_EQ_RE = re.compile(r"(?:<=|>=|==|[=<>≤≥∝≈~])")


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
    require_db_provenance: bool = False,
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

    # v1.8 database provenance check (enforced when explicitly requested, schema_version >= 1.8, or field present)
    schema_ver = str(data.get("schema_version", "")).strip()
    check_prov = require_db_provenance or ("reality_audit_evidence" in data) or (schema_ver >= "1.8")
    if check_prov:
        _validate_reality_audit_evidence_block(data.get("reality_audit_evidence"), issues, prefix="CP2")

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


def _validate_reality_audit_evidence_block(
    ev_block: Any,
    issues: list[ManifestIssue],
    prefix: str = "CP2",
) -> None:
    if not isinstance(ev_block, dict):
        issues.append(
            ManifestIssue(
                code=f"{prefix}_REALITY_NO_DB_PROVENANCE",
                message="Missing `reality_audit_evidence` mapping each of the 7 Step 13 reality dimensions to live database/tool provenance.",
                remediation="Populate `reality_audit_evidence` with `verdict`, `database_or_tool` (e.g., HPA, GTEx, Open Targets, gnomAD, ChEMBL, UniProt, AlphaFold), and `record_id_or_metric` for every row.",
            )
        )
        return
    missing_prov: list[str] = []
    for rk in MANDATORY_REALITY_KEYS:
        entry = ev_block.get(rk)
        if not isinstance(entry, dict):
            missing_prov.append(rk)
            continue
        db_tool = str(entry.get("database_or_tool", "")).strip()
        metric = str(entry.get("record_id_or_metric", "")).strip()
        verdict = entry.get("verdict")
        if verdict is not None and verdict not in VALID_SPLIT_VERDICTS:
            issues.append(
                ManifestIssue(
                    code=f"{prefix}_MANIFEST_BAD_REALITY_VERDICT",
                    message=f"`reality_audit_evidence.{rk}.verdict` (`{verdict}`) is not a valid Split Verdict.",
                )
            )
        if not db_tool or not RECOGNIZED_DB_TOOL_RE.search(db_tool) or not metric:
            missing_prov.append(rk)
    if missing_prov:
        issues.append(
            ManifestIssue(
                code=f"{prefix}_REALITY_NO_DB_PROVENANCE",
                message=f"Step 13 reality audit dimension(s) missing verified database/tool provenance: {', '.join(missing_prov)}.",
                remediation="Log concrete database/tool provenance (HPA, GTEx, Open Targets, gnomAD, ClinVar, ChEMBL, UniProt, Ensembl, AlphaFold, PDB, openFDA, or explicit `N/A — Biophysical`) and retrieved record/metric for every row.",
            )
        )


def validate_reality_audit_manifest(manifest_path: Path) -> list[ManifestIssue]:
    """Validate Stage 2B-2a intermediate `critique_2b2a_reality_audit.json`."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(manifest_path, issues, "CP2A")
    if data is None:
        return issues
    _validate_reality_audit_evidence_block(data.get("reality_audit_evidence"), issues, prefix="CP2")
    if data.get("biophysics_check_ran") is True:
        rc = data.get("biophysics_check_exit_code")
        if not isinstance(rc, int) or isinstance(rc, bool) or rc != 0:
            issues.append(
                ManifestIssue(
                    code="CP2_BIOPHYSICS_SCRIPT_FAILED",
                    message=f"Stage 2B-2a reported `biophysics_check_ran=true` with non-zero exit code `{rc}`.",
                    remediation="Fix `biophysics_check.py` so it executes cleanly with exit code 0.",
                )
            )
    return issues


def validate_artifact2b_manifest(
    manifest_path: Path,
    md_text: str | None = None,
) -> list[ManifestIssue]:
    """Validate `artifact_2b*.manifest.json` typed intermediate schema."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(manifest_path, issues, "A2B")
    if data is None:
        return issues

    if not str(data.get("active_lens", "")).strip():
        issues.append(
            ManifestIssue(
                code="A2B_MANIFEST_NO_LENS",
                message="Missing `active_lens` in `artifact_2b*.manifest.json`.",
                remediation="Set `active_lens` to `Standard`, `Seed A`, or `Seed B`.",
            )
        )

    lh = data.get("leading_hypothesis")
    if not isinstance(lh, dict):
        issues.append(
            ManifestIssue(
                code="A2B_MANIFEST_NO_LEADING",
                message="Missing `leading_hypothesis` object in `artifact_2b*.manifest.json`.",
            )
        )
    else:
        for req_k in ("name", "exposure_X", "mediator_M", "outcome_Y"):
            if not str(lh.get(req_k, "")).strip():
                issues.append(
                    ManifestIssue(
                        code="A2B_MANIFEST_LEADING_INCOMPLETE",
                        message=f"`leading_hypothesis.{req_k}` must be a non-empty string.",
                    )
                )
        nodes = lh.get("target_genes_or_nodes")
        if not isinstance(nodes, list) or not [str(n).strip() for n in nodes if str(n).strip()]:
            issues.append(
                ManifestIssue(
                    code="A2B_MANIFEST_NO_TARGET_NODES",
                    message="`leading_hypothesis.target_genes_or_nodes` must be a non-empty list of mediator genes/nodes.",
                )
            )

    bb = data.get("bridge_b")
    if not isinstance(bb, dict):
        issues.append(
            ManifestIssue(
                code="A2B_MANIFEST_NO_BRIDGE_B",
                message="Missing `bridge_b` object in `artifact_2b*.manifest.json`.",
            )
        )
    else:
        eq = str(bb.get("equation", "")).strip()
        vars_u = bb.get("variables_with_units")
        blob = eq + " " + (" ".join(str(v) for v in vars_u) if isinstance(vars_u, list) else "")
        if not eq or not RELATIONAL_EQ_RE.search(eq) or not DIMENSIONAL_UNIT_RE.search(blob):
            issues.append(
                ManifestIssue(
                    code="A2B_BRIDGE_NO_MATH",
                    message="`bridge_b` must contain an explicit relational equation (`=`, `>=`, `<=`, etc.) AND physical/biological dimensional units (not bare `%` ratios).",
                    remediation="Provide an explicit scaling equation and named variables with physical units (e.g., μm, nM, kPa, s, kDa).",
                )
            )

    wc = data.get("wildcard_proposal")
    if not isinstance(wc, dict) or not str(wc.get("name", "")).strip() or not str(wc.get("mediator_M", "")).strip():
        issues.append(
            ManifestIssue(
                code="A2B_MANIFEST_NO_WILDCARD",
                message="`wildcard_proposal` must include non-empty `name` and `mediator_M`.",
            )
        )
    elif wc.get("is_quarantined") is not True:
        issues.append(
            ManifestIssue(
                code="A2B_MANIFEST_WILDCARD_NOT_QUARANTINED",
                message="`wildcard_proposal.is_quarantined` must be `true`.",
            )
        )

    cites = data.get("cited_source_ids")
    if not isinstance(cites, list) or not cites or not all(re.match(r"^\[S\d+\]$", str(c).strip()) for c in cites):
        issues.append(
            ManifestIssue(
                code="A2B_MANIFEST_BAD_CITATIONS",
                message="`cited_source_ids` must be a non-empty list of `[S#]` anchors.",
            )
        )

    return issues


def _tokenize_mediator(text: str) -> set[str]:
    stop = {"the", "and", "for", "with", "via", "into", "from", "that", "this", "cell", "cells", "mediated", "driven", "pathway", "axis", "signaling"}
    toks = {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) >= 2 and t not in stop}
    return toks


def compute_dual_seed_diversity(seed_a_manifest: Path, seed_b_manifest: Path) -> dict[str, Any]:
    """Compute normalized mediator & target-node overlap across Seed A and Seed B manifests."""
    da = json.loads(seed_a_manifest.read_text(encoding="utf-8"))
    db = json.loads(seed_b_manifest.read_text(encoding="utf-8"))
    la = da.get("leading_hypothesis", {}) if isinstance(da, dict) else {}
    lb = db.get("leading_hypothesis", {}) if isinstance(db, dict) else {}
    med_a = str(la.get("mediator_M", "")).strip()
    med_b = str(lb.get("mediator_M", "")).strip()
    nodes_a = {str(n).strip().upper() for n in (la.get("target_genes_or_nodes") or []) if str(n).strip()}
    nodes_b = {str(n).strip().upper() for n in (lb.get("target_genes_or_nodes") or []) if str(n).strip()}

    node_union = nodes_a | nodes_b
    node_jaccard = (len(nodes_a & nodes_b) / len(node_union)) if node_union else 0.0

    toks_a = _tokenize_mediator(med_a)
    toks_b = _tokenize_mediator(med_b)
    tok_union = toks_a | toks_b
    med_jaccard = (len(toks_a & toks_b) / len(tok_union)) if tok_union else 0.0

    exact_med_match = bool(med_a and med_b and re.sub(r"\W+", "", med_a.lower()) == re.sub(r"\W+", "", med_b.lower()))
    return {
        "seed_a_mediator_M": med_a,
        "seed_b_mediator_M": med_b,
        "shared_target_nodes": sorted(nodes_a & nodes_b),
        "target_node_jaccard": round(node_jaccard, 4),
        "mediator_token_jaccard": round(med_jaccard, 4),
        "exact_mediator_match": exact_med_match,
        "diversity_score": round(1.0 - max(node_jaccard, med_jaccard), 4),
    }


def validate_dual_seed_non_collapse(
    seed_a_manifest: Path,
    seed_b_manifest: Path,
    max_node_jaccard: float = 0.60,
    max_mediator_jaccard: float = 0.70,
) -> list[ManifestIssue]:
    """Enforce Dual-Seed Non-Collapse Rule across Seed A and Seed B `artifact_2b` manifests."""
    issues: list[ManifestIssue] = []
    try:
        div = compute_dual_seed_diversity(seed_a_manifest, seed_b_manifest)
    except Exception as exc:
        issues.append(
            ManifestIssue(
                code="A2B_DUAL_SEED_MANIFEST_ERROR",
                message=f"Could not compare Seed A and Seed B manifests: {exc}",
            )
        )
        return issues

    if (
        div["exact_mediator_match"]
        or div["target_node_jaccard"] >= max_node_jaccard
        or div["mediator_token_jaccard"] >= max_mediator_jaccard
    ):
        issues.append(
            ManifestIssue(
                code="A2B_DUAL_SEED_COLLAPSE",
                message=(
                    f"Dual-Seed Non-Collapse violated: Seed A (`{div['seed_a_mediator_M']}`) and Seed B "
                    f"(`{div['seed_b_mediator_M']}`) converged on overlapping causal target nodes "
                    f"(node_jaccard={div['target_node_jaccard']}, mediator_jaccard={div['mediator_token_jaccard']}, "
                    f"shared={div['shared_target_nodes']})."
                ),
                remediation="Regenerate Seed B strictly targeting a distinct compartmental/evolutionary/dynamical mediator node (M) disjoint from Seed A's primary target nodes.",
            )
        )
    return issues


def validate_critique2a_manifest(
    manifest_path: Path,
    md_text: str | None = None,
    cutoff_date: str | None = None,
) -> list[ManifestIssue]:
    """Validate `critique_2a.manifest.json` blinded Stage 2A sidecar."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(manifest_path, issues, "C2A")
    if data is None:
        return issues

    if data.get("blind_to_hypotheses") is not True:
        issues.append(
            ManifestIssue(
                code="C2A_MANIFEST_BLINDING_FLAG",
                message="`critique_2a.manifest.json` must explicitly declare `\"blind_to_hypotheses\": true`.",
            )
        )

    if not str(data.get("simplest_non_novel_explanation", "")).strip():
        issues.append(
            ManifestIssue(
                code="C2A_MANIFEST_NO_NULL",
                message="Missing non-empty `simplest_non_novel_explanation` in `critique_2a.manifest.json`.",
            )
        )

    discs = data.get("disconfirmations")
    if not isinstance(discs, list) or len(discs) < 2:
        cnt = len(discs) if isinstance(discs, list) else "non-list"
        issues.append(
            ManifestIssue(
                code="C2A_MANIFEST_DISCONFIRM_COUNT",
                message=f"`critique_2a.manifest.json` requires >=2 `[C#]` disconfirmations; found {cnt}.",
                remediation="Record >=2 fresh disconfirmation searches labeled `[C1]`, `[C2]`, ... in `disconfirmations`.",
            )
        )
        return issues

    cutoff_year: int | None = None
    if cutoff_date:
        m_cut = re.match(r"^(\d{4})", cutoff_date.strip())
        if m_cut:
            cutoff_year = int(m_cut.group(1))

    seen: set[str] = set()
    for idx, item in enumerate(discs):
        if not isinstance(item, dict):
            issues.append(ManifestIssue(code="C2A_MANIFEST_ENTRY_TYPE", message=f"`disconfirmations[{idx}]` must be an object."))
            continue
        cid = str(item.get("id", "")).strip()
        if not re.match(r"^\[C\d+\]$", cid) or cid in seen:
            issues.append(
                ManifestIssue(
                    code="C2A_MANIFEST_BAD_ID",
                    message=f"Invalid or duplicate disconfirmation ID `{cid}` in `critique_2a.manifest.json`.",
                )
            )
        seen.add(cid)
        if not str(item.get("identifier", "")).strip():
            issues.append(ManifestIssue(code="C2A_MANIFEST_MISSING_IDENTIFIER", message=f"`{cid}` missing verifiable identifier."))
        yr = item.get("year")
        if not isinstance(yr, int) or isinstance(yr, bool) or not (1900 <= yr <= 2035):
            issues.append(ManifestIssue(code="C2A_MANIFEST_BAD_YEAR", message=f"`{cid}` has invalid integer `year`: `{yr}`."))
        elif cutoff_year is not None and yr > cutoff_year:
            issues.append(
                ManifestIssue(
                    code="C2A_MANIFEST_CUTOFF_LEAK",
                    message=f"Stage 2A `{cid}` year `{yr}` exceeds Retrospective Benchmark T0 (`{cutoff_date}`).",
                    remediation=f"Exclude all `[C#]` sources published after `{cutoff_date}`.",
                )
            )
        ev = str(item.get("evidence_state", "")).strip()
        if ev not in VALID_EVIDENCE_STATES:
            issues.append(
                ManifestIssue(
                    code="C2A_MANIFEST_BAD_STATE",
                    message=f"`{cid}` has invalid `evidence_state` `{ev}`.",
                )
            )
        if not str(item.get("summary", "")).strip():
            issues.append(ManifestIssue(code="C2A_MANIFEST_MISSING_SUMMARY", message=f"`{cid}` missing `summary`."))

    return issues


def _find_forbidden_keys(obj: Any, path: str = "") -> list[str]:
    hits: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).strip().lower()
            cur = f"{path}.{k}" if path else str(k)
            if kl in FORBIDDEN_PROBE_CONTRAST_KEYS:
                hits.append(cur)
            hits.extend(_find_forbidden_keys(v, cur))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            hits.extend(_find_forbidden_keys(item, f"{path}[{idx}]"))
    return hits


def validate_feasibility_probe_manifest(
    probe_path: Path,
    lock_data: dict[str, Any] | None = None,
) -> list[ManifestIssue]:
    """Validate `test1_feasibility_probe.json` blinding integrity and lockfile feasibility compliance."""
    issues: list[ManifestIssue] = []
    data = _load_manifest(probe_path, issues, "PROBE")
    if data is None:
        return issues

    if data.get("blinded_no_contrast_computed") is not True:
        issues.append(
            ManifestIssue(
                code="PROBE_CONTRAST_LEAK",
                message="`test1_feasibility_probe.json` must explicitly declare `\"blinded_no_contrast_computed\": true`.",
                remediation="Run `probe_dataset_feasibility.py` strictly on metadata and pooled marginals without computing group contrasts.",
            )
        )

    leaked_keys = _find_forbidden_keys(data)
    if leaked_keys:
        issues.append(
            ManifestIssue(
                code="PROBE_CONTRAST_LEAK",
                message=f"Unblinded outcome/contrast key(s) detected in `test1_feasibility_probe.json`: {', '.join(leaked_keys[:5])}.",
                remediation="Remove all fold-change, contrast, or p-value fields from the pre-lock feasibility probe.",
            )
        )

    candidates = data.get("candidates")
    if not isinstance(candidates, list) or len(candidates) == 0:
        issues.append(
            ManifestIssue(
                code="PROBE_NO_CANDIDATES",
                message="`test1_feasibility_probe.json` must list >=1 probed candidate dataset/source in `candidates`.",
            )
        )
        return issues

    by_acc: dict[str, dict[str, Any]] = {}
    for c in candidates:
        if isinstance(c, dict) and str(c.get("accession", "")).strip():
            by_acc[str(c["accession"]).strip().upper()] = c

    if lock_data is not None:
        src_blob = f"{lock_data.get('test_1a_source', '')} {lock_data.get('test_1b_triangulation', '')}"
        locked_geo = sorted(set(m.upper() for m in re.findall(r"\b(?:GSE\d+|E-MTAB-\d+)\b", src_blob, re.IGNORECASE)))
        if locked_geo:
            unprobed = [acc for acc in locked_geo if acc not in by_acc]
            if unprobed:
                issues.append(
                    ManifestIssue(
                        code="LOCKFILE_UNPROBED_ACCESSION",
                        message=f"Locked GEO/ArrayExpress accession(s) missing from `test1_feasibility_probe.json`: {', '.join(unprobed)}.",
                        remediation="Run `probe_dataset_feasibility.py` on every locked Test #1A/#1B accession before emitting ADVANCE.",
                    )
                )
            infeasible = [
                f"{acc} ({by_acc[acc].get('verdict')})"
                for acc in locked_geo
                if acc in by_acc
                and (
                    by_acc[acc].get("feasible_for_lock") is not True
                    or str(by_acc[acc].get("verdict", "")).upper() in INFEASIBLE_PROBE_VERDICTS
                )
            ]
            if infeasible:
                issues.append(
                    ManifestIssue(
                        code="LOCKFILE_INFEASIBLE_DATASET",
                        message=f"ADVANCE lockfile commits to dataset(s) that FAILED blinded feasibility probe: {', '.join(infeasible)}.",
                        remediation="Select a feasible cohort or rule `PARK` (`NOT FALSIFIED — Untested with Available Data`) routed to wet-lab Test #2.",
                    )
                )
        else:
            feasible_db = [
                c for c in candidates
                if isinstance(c, dict)
                and c.get("feasible_for_lock") is True
                and str(c.get("verdict", "")).upper() not in INFEASIBLE_PROBE_VERDICTS
            ]
            if not feasible_db:
                issues.append(
                    ManifestIssue(
                        code="LOCKFILE_INFEASIBLE_DATASET",
                        message="Non-GEO ADVANCE lockfile has zero feasible candidates in `test1_feasibility_probe.json`.",
                        remediation="Verify target/database record coverage via `probe_dataset_feasibility.py --modality database_or_structural` or rule `PARK`.",
                    )
                )

    return issues
