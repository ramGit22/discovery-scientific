#!/usr/bin/env python3
"""
Compact Inter-Phase Context Digest Generator for Abductive Discovery Critic v1.8.

Compresses 140-230 KB of raw Markdown round artifacts into clean, structured
`<8 KB` state briefings for stateless downstream turns (`researcher-b` Stage 2B-1,
Stage 2B-2a, Stage 2B-2b; `researcher-c` Turn 2A/2B), while dynamically injecting
ONLY the relevant tissue/assay pitfalls from `references/assay_gotchas.json`.

Pure Python 3.12 standard library (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import check_artifact as ca  # noqa: E402
import schema_models as sm  # noqa: E402

REFERENCES_DIR = SCRIPT_DIR.parent / "references"
DEFAULT_GOTCHAS_PATH = REFERENCES_DIR / "assay_gotchas.json"


def load_gotchas(gotchas_path: Path | None = None) -> list[dict[str, Any]]:
    path = gotchas_path or DEFAULT_GOTCHAS_PATH
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return [g for g in data.get("gotchas", []) if isinstance(g, dict)]
    except Exception:
        return []


def match_relevant_gotchas(
    context_text: str,
    gotchas_path: Path | None = None,
    max_items: int = 5,
) -> list[dict[str, Any]]:
    """
    Dynamically match domain/assay pitfalls against active round text so unrelated
    studies (e.g., brain/oncology) never suffer skin-specific prompt bloat.
    """
    if not context_text.strip():
        return []
    scored: list[tuple[int, dict[str, Any]]] = []
    low = context_text.lower()
    for g in load_gotchas(gotchas_path):
        score = 0
        matched_kws: list[str] = []
        for kw in g.get("trigger_keywords", []):
            k = str(kw).strip()
            if not k:
                continue
            if re.search(rf"(?<![a-z0-9]){re.escape(k.lower())}(?![a-z0-9])", low):
                score += 2
                matched_kws.append(k)
        for tissue in g.get("tissues", []):
            t = str(tissue).strip().replace("_", " ").lower()
            if t and re.search(rf"\b{re.escape(t)}\b", low):
                score += 1
        if score >= 2:
            entry = dict(g)
            entry["matched_keywords"] = matched_kws[:6]
            entry["relevance_score"] = score
            scored.append((score, entry))
    scored.sort(key=lambda pair: (-pair[0], pair[1].get("id", "")))
    return [item for _, item in scored[:max_items]]


def _read_json_safe(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else None
    except Exception:
        return None


def _extract_target_question(round_dir: Path) -> str:
    for fname in ("target_problem.md", "artifact_3_mutation.md"):
        p = round_dir / fname
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"Selected Specific Discovery Question[^\n:]*:\s*(.+)", txt, re.IGNORECASE)
            if m:
                return m.group(1).strip()
            return " ".join(txt.splitlines()[:6]).strip()[:400]
    return "(Target problem brief not found)"


def _format_gotchas_md(gotchas: list[dict[str, Any]]) -> list[str]:
    if not gotchas:
        return ["## Matched Assay & Domain Gotchas", "- None matched for current tissue/modality.", ""]
    lines = ["## Matched Assay & Domain Gotchas (Auto-Retrieved)"]
    for g in gotchas:
        sev = g.get("severity", "WARNING")
        lines.append(
            f"- **[{sev}] `{g.get('id')}` — {g.get('title')}:** {g.get('warning')} "
            f"*Mitigation:* {g.get('mitigation')}"
        )
    lines.append("")
    return lines


def build_phase3_critic_digest(
    round_dir: Path,
    out_path: Path | None = None,
    gotchas_path: Path | None = None,
) -> dict[str, Any]:
    """Build compact structured state briefing for stateless `researcher-b` Stage 2B-1 / 2B-2a / 2B-2b turns."""
    round_dir = round_dir.resolve()
    question = _extract_target_question(round_dir)
    a1_man = _read_json_safe(round_dir / "artifact_1.manifest.json")
    c2a_man = _read_json_safe(round_dir / "critique_2a.manifest.json")
    a2b_manifests = sorted(round_dir.glob("artifact_2b*.manifest.json"))

    corpus_parts = [question]
    lines: list[str] = [
        "# COMPACT PHASE 3 CONTEXT DIGEST (ENGINE 2 STATELESS HANDOFF)",
        "",
        f"- **Round Directory:** `{round_dir}`",
        f"- **Discovery Question:** {question}",
        "",
        "## 1. Blinded Evidence Inventory (`artifact_1`)",
    ]

    if a1_man and isinstance(a1_man.get("sources"), list):
        lines.append("| ID | Identifier | Year | Category | State | Key Quote |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for s in a1_man["sources"]:
            if not isinstance(s, dict):
                continue
            q = str(s.get("verbatim_quote", "")).replace("|", "/")[:140]
            corpus_parts.append(f"{s.get('identifier', '')} {q}")
            lines.append(
                f"| {s.get('id', '')} | {s.get('identifier', '')} | {s.get('year', '')} | "
                f"{s.get('category', '')} | {s.get('evidence_state', '')} | {q} |"
            )
    elif (round_dir / "artifact_1.md").exists():
        a1_txt = (round_dir / "artifact_1.md").read_text(encoding="utf-8", errors="replace")
        corpus_parts.append(a1_txt[:4000])
        lines.append("- *(Legacy Markdown-only `artifact_1.md` — inspect directly for full `[S#]` table.)*")
    lines.append("")

    lines.append("## 2. Blind Stage 2A Disconfirmations & Null Baseline (`critique_2a`)")
    if c2a_man:
        null_exp = str(c2a_man.get("simplest_non_novel_explanation", "")).strip()
        corpus_parts.append(null_exp)
        lines.append(f"- **Simplest Non-Novel Explanation:** {null_exp}")
        for d in c2a_man.get("disconfirmations", []):
            if isinstance(d, dict):
                summ = str(d.get("summary", "")).strip()
                corpus_parts.append(summ)
                lines.append(
                    f"- **{d.get('id')}** ({d.get('identifier')}, {d.get('year')}, `{d.get('evidence_state')}`): {summ}"
                )
    elif (round_dir / "critique_2a.md").exists():
        c2a_txt = (round_dir / "critique_2a.md").read_text(encoding="utf-8", errors="replace")
        corpus_parts.append(c2a_txt[:3000])
        lines.append(f"- *(Summary excerpt from `critique_2a.md`; read full file if needed.)*")
    lines.append("")

    lines.append("## 3. Candidate Hypothesis Dossiers (`artifact_2b`)")
    for mp in a2b_manifests:
        mdata = _read_json_safe(mp)
        if not mdata:
            continue
        lh = mdata.get("leading_hypothesis", {})
        bb = mdata.get("bridge_b", {})
        wc = mdata.get("wildcard_proposal", {})
        corpus_parts.extend(
            [
                str(lh.get("name", "")),
                str(lh.get("mediator_M", "")),
                " ".join(str(n) for n in (lh.get("target_genes_or_nodes") or [])),
                str(bb.get("equation", "")),
                str(wc.get("name", "")),
                str(wc.get("mediator_M", "")),
            ]
        )
        lines.append(f"### `{mp.name}` ({mdata.get('active_lens', 'Unknown Lens')})")
        lines.append(f"- **Leading Hypothesis:** {lh.get('name', '')}")
        lines.append(f"- **Causal Path:** `{lh.get('exposure_X', '')}` -> **`{lh.get('mediator_M', '')}`** -> `{lh.get('outcome_Y', '')}`")
        lines.append(f"- **Target Nodes:** {', '.join(str(n) for n in (lh.get('target_genes_or_nodes') or []))}")
        lines.append(f"- **Bridge B Equation:** `{bb.get('equation', '')}` | Units: `{bb.get('variables_with_units', [])}` | Biophysics Script: `{bb.get('biophysics_script')}`")
        lines.append(f"- **Quarantined Wildcard Seat:** {wc.get('name', '')} (`M = {wc.get('mediator_M', '')}`) — Prediction: {wc.get('falsifiable_prediction', '')}")
        lines.append("")

    seed_a_m = round_dir / "artifact_2b_seed_a.manifest.json"
    seed_b_m = round_dir / "artifact_2b_seed_b.manifest.json"
    if seed_a_m.exists() and seed_b_m.exists():
        try:
            div = sm.compute_dual_seed_diversity(seed_a_m, seed_b_m)
            lines.append(
                f"- **Dual-Seed Diversity Telemetry:** `diversity_score={div['diversity_score']}`, "
                f"`node_jaccard={div['target_node_jaccard']}`, `shared_nodes={div['shared_target_nodes']}`"
            )
            lines.append("")
        except Exception:
            pass

    if not a2b_manifests:
        for mdp in sorted(round_dir.glob("artifact_2b*.md")):
            txt = mdp.read_text(encoding="utf-8", errors="replace")
            corpus_parts.append(txt[:2500])
            lines.append(f"- `{mdp.name}` (Markdown-only; read directly for Step 7/8 details)")
        lines.append("")

    gotchas = match_relevant_gotchas("\n".join(corpus_parts), gotchas_path=gotchas_path)
    lines.extend(_format_gotchas_md(gotchas))

    lines.append("## 4. Targeted Drill-Down File Paths")
    for name in ("artifact_1.md", "critique_2a.md", "critique_part1.md", "critique_2b2a_reality_audit.json"):
        p = round_dir / name
        if p.exists():
            lines.append(f"- `{p}`")
    for p in sorted(round_dir.glob("artifact_2b*.md")):
        lines.append(f"- `{p}`")
    lines.append("")

    digest_md = "\n".join(lines)
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(digest_md, encoding="utf-8")

    return {
        "phase": "phase3_critic",
        "digest_bytes": len(digest_md.encode("utf-8")),
        "matched_gotcha_ids": [g["id"] for g in gotchas],
        "out_path": str(out_path) if out_path else None,
        "markdown": digest_md,
    }


def build_phase5_validator_digest(
    round_dir: Path,
    out_path: Path | None = None,
    gotchas_path: Path | None = None,
) -> dict[str, Any]:
    """
    Build compact structured state briefing for Engine 3 Turn 2A / 2B (`researcher-c`).
    Physically separates Turn 1 `Verified Match` claims from barred `UNVERIFIED` IDs.
    """
    round_dir = round_dir.resolve()
    question = _extract_target_question(round_dir)
    cp2_man = _read_json_safe(round_dir / "critique_verdict.manifest.json")
    probe = _read_json_safe(round_dir / "test1_feasibility_probe.json")
    audit_path = round_dir / "audit_turn1.md"

    verified_rows: list[str] = []
    unverified_ids: set[str] = set()
    corpus_parts = [question]

    if audit_path.exists():
        audit_txt = audit_path.read_text(encoding="utf-8", errors="replace")
        unverified_ids = ca.extract_unverified_ids(audit_txt)
        for tbl in ca.parse_markdown_tables(audit_txt):
            hdr = " ".join(tbl["headers"]).lower()
            if "verdict" not in hdr and "retrieved url" not in hdr:
                continue
            for row in tbl["rows"]:
                row_id = next(iter(row.values()), "").strip()
                verdict_val = ""
                url_val = ""
                claim_val = ""
                for k, v in row.items():
                    kl = k.lower()
                    if "verdict" in kl:
                        verdict_val = v.strip()
                    elif "url" in kl:
                        url_val = v.strip()
                    elif "claim" in kl or "result" in kl:
                        if not claim_val:
                            claim_val = v.strip()
                if re.search(r"Verified\s+Match", verdict_val, re.IGNORECASE):
                    verified_rows.append(f"| {row_id} | {claim_val[:120]} | {url_val} |")
                    corpus_parts.append(claim_val)

    lines: list[str] = [
        "# COMPACT PHASE 5 CONTEXT DIGEST (ENGINE 3 VALIDATOR HANDOFF)",
        "",
        f"- **Round Directory:** `{round_dir}`",
        f"- **Discovery Question:** {question}",
        f"- **BARRED Turn 1 `UNVERIFIED` IDs (DO NOT CITE AS PRIMARY SUPPORT):** `{sorted(unverified_ids) if unverified_ids else ['None']}`",
        "",
        "## 1. Surviving Models & Reality Audit Summary (`critique_verdict.manifest.json`)",
    ]
    if cp2_man:
        dag = cp2_man.get("dag", {})
        if isinstance(dag, dict):
            lines.append(
                f"- **Primary DAG:** `{dag.get('exposure_X', '')}` -> **`{dag.get('mediator_M', '')}`** -> `{dag.get('outcome_Y', '')}` "
                f"| Confounders: `{dag.get('confounders_C', [])}` | Colliders: `{dag.get('colliders_S', [])}`"
            )
            corpus_parts.append(json.dumps(dag))
        models = cp2_man.get("models", {})
        if isinstance(models, dict):
            for mk, mv in models.items():
                if isinstance(mv, dict):
                    lines.append(
                        f"- **{mk}:** `{mv.get('name', '')}` | survives=`{mv.get('survives')}` | "
                        f"hard_violation=`{mv.get('has_hard_violation')}` | white_space=`{mv.get('is_white_space')}`"
                    )
                    corpus_parts.append(str(mv.get("name", "")))
        ra = cp2_man.get("reality_audit", {})
        if isinstance(ra, dict):
            lines.append(f"- **Step 13 Split Verdicts:** `{json.dumps(ra)}`")
    else:
        lines.append("- *(No `critique_verdict.manifest.json` found; read `critique_part2.md` directly.)*")
    lines.append("")

    lines.append("## 2. Turn 1 Verified-Only Citation Table")
    if verified_rows:
        lines.append("| ID | Verified Claim Summary | Retrieved URL |")
        lines.append("| :--- | :--- | :--- |")
        lines.extend(verified_rows[:25])
    else:
        lines.append("- *(No Verified Match rows parsed; inspect `audit_turn1.md` directly.)*")
    lines.append("")

    if probe:
        lines.append("## 3. Blinded Pre-Lock Dataset Feasibility Probe (`test1_feasibility_probe.json`)")
        lines.append(
            f"- **Overall Status:** `{probe.get('overall_status')}` | "
            f"Feasible: `{probe.get('feasible_accessions', [])}` | "
            f"Infeasible: `{probe.get('infeasible_accessions', [])}`"
        )
        for c in probe.get("candidates", []):
            if isinstance(c, dict):
                lines.append(f"- `{c.get('accession')}` (`{c.get('modality')}`): `{c.get('verdict')}` — {c.get('reasons', [])}")
                corpus_parts.append(f"{c.get('accession', '')} {c.get('reasons', '')}")
        lines.append("")

    gotchas = match_relevant_gotchas("\n".join(corpus_parts), gotchas_path=gotchas_path)
    lines.extend(_format_gotchas_md(gotchas))

    digest_md = "\n".join(lines)
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(digest_md, encoding="utf-8")

    return {
        "phase": "phase5_validator",
        "digest_bytes": len(digest_md.encode("utf-8")),
        "verified_count": len(verified_rows),
        "barred_unverified_ids": sorted(unverified_ids),
        "matched_gotcha_ids": [g["id"] for g in gotchas],
        "out_path": str(out_path) if out_path else None,
        "markdown": digest_md,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate compact inter-phase context digests.")
    parser.add_argument("--phase", required=True, choices=("phase3_critic", "phase5_validator"))
    parser.add_argument("--round-dir", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    if args.phase == "phase3_critic":
        rep = build_phase3_critic_digest(args.round_dir, out_path=args.out)
    else:
        rep = build_phase5_validator_digest(args.round_dir, out_path=args.out)

    summary = {k: v for k, v in rep.items() if k != "markdown"}
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
