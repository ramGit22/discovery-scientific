#!/usr/bin/env python3
"""
Deterministic External Deliverable Renderer for Abductive Discovery Critic v1.7.

Pure Python 3.12 standard library (zero external dependencies).
Injects verified facts, verbatim citations, [abstract] tags, exact QC cell totals,
and pilot feasibility metrics directly from canonical round JSONs into Markdown or
HTML templates so LLMs do not manually re-type verified data across documents.

Supported placeholders:
  {{CITE_INLINE:<ID>}}            e.g. {{CITE_INLINE:PMID 42311104}} -> Kim M et al. 2026, PMID 42311104 [abstract]
  {{CIT:<ID>.<field>}}            e.g. {{CIT:PMID 42311104.exact_title}}
  {{REF:<ID>}}                    Single verbatim Markdown reference line
  {{REF_LIST:ALL}}                Numbered verbatim Markdown reference list for all entries
  {{REF_LIST:<ID1>,<ID2>,...}}    Numbered verbatim Markdown reference list for selected IDs
  {{REF_LIST_HTML:<IDs|ALL>}}     HTML <li>...</li> items (HTML-escaped)
  {{QC:<GSE>.total_qc_cells}}     Exact comma-formatted integer cell total from grade_test1_results.json
  {{QC:COMBINED.total_qc_cells}}  Exact combined QC cell total across cohorts
  {{FEAS:<dotted.path>}}          Exact value from pilot_feasibility.json (formatted if numeric)
  {{FEAS_DECISION_TABLE}}         Markdown 3-state GO / INDETERMINATE / KILL table from pilot_feasibility.json

Usage:
  python render_external_doc.py --template <in.md|in.html> --output <out.md|out.html> --round-dir studies/<study>/artifacts/round_2 [--strict]
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any


TOKEN_PATTERN = re.compile(r"\{\{\s*([A-Z0-9_]+)\s*:\s*([^}]+?)\s*\}\}|\{\{\s*(FEAS_DECISION_TABLE)\s*\}\}")


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8", errors="replace"))


def _index_citations(cit_data: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    entries = cit_data.get("citations", []) if isinstance(cit_data, dict) else []
    ordered: list[dict[str, Any]] = []
    index: dict[str, dict[str, Any]] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        ordered.append(entry)
        for key in ("id", "pmcid", "geo", "nct"):
            val = entry.get(key)
            if val:
                index[str(val).strip().upper()] = entry
    return ordered, index


def _extract_qc_totals(grade_data: dict[str, Any]) -> tuple[dict[str, int], int | None]:
    cohort_totals: dict[str, int] = {}
    combined_total: int | None = None

    manifest = grade_data.get("summary_manifest")
    if isinstance(manifest, dict):
        cohorts = manifest.get("cohorts", {})
        if isinstance(cohorts, dict):
            for cid, info in cohorts.items():
                if isinstance(info, dict) and isinstance(info.get("total_qc_cells"), int):
                    cohort_totals[str(cid).upper()] = int(info["total_qc_cells"])
        if isinstance(manifest.get("combined_qc_cells"), int):
            combined_total = int(manifest["combined_qc_cells"])

    if not cohort_totals:
        for top_key, val in grade_data.items():
            m = re.match(r"^(?:qc_)?(GSE\d+)$", str(top_key), re.IGNORECASE)
            if m and isinstance(val, list):
                tot = 0
                found = False
                for s in val:
                    if isinstance(s, dict):
                        for k in ("n_cells_qc", "qc_cells", "cells_post_qc", "n_qc_cells"):
                            if isinstance(s.get(k), (int, float)):
                                tot += int(s[k])
                                found = True
                                break
                if found:
                    cohort_totals[m.group(1).upper()] = tot

    if combined_total is None and len(cohort_totals) >= 2:
        combined_total = sum(cohort_totals.values())
    return cohort_totals, combined_total


def _format_ref_md(entry: dict[str, Any]) -> str:
    authors = str(entry.get("authors_short", "")).strip()
    year = str(entry.get("year", "")).strip()
    title = str(entry.get("exact_title", "")).strip()
    journal = str(entry.get("journal", "")).strip()
    url = str(entry.get("url", "")).strip()
    access = str(entry.get("access_state", "")).strip()

    ids: list[str] = []
    if entry.get("id"):
        ids.append(f"`{entry['id']}`")
    if entry.get("pmcid") and str(entry["pmcid"]) != str(entry.get("id")):
        ids.append(f"`{entry['pmcid']}`")
    if entry.get("nct"):
        ids.append(f"`{entry['nct']}`")
    if entry.get("geo"):
        ids.append(f"GEO `{entry['geo']}`")

    parts = [f"{authors} ({year})." if authors and year else "", f"*{title}*" if title else "", f"{journal}." if journal else ""]
    head = " ".join(p for p in parts if p)
    tail_items = ids + ([url] if url else [])
    tail = " | ".join(tail_items)
    access_suffix = f" (`{access}`)" if access else ""
    return f"{head} {tail}{access_suffix}".strip()


def _format_ref_html(entry: dict[str, Any]) -> str:
    authors = html.escape(str(entry.get("authors_short", "")).strip())
    year = html.escape(str(entry.get("year", "")).strip())
    title = html.escape(str(entry.get("exact_title", "")).strip())
    journal = html.escape(str(entry.get("journal", "")).strip())
    access = str(entry.get("access_state", "")).strip()

    ids: list[str] = []
    if entry.get("id"):
        ids.append(f"<code>{html.escape(str(entry['id']))}</code>")
    if entry.get("pmcid") and str(entry["pmcid"]) != str(entry.get("id")):
        ids.append(f"<code>{html.escape(str(entry['pmcid']))}</code>")
    if entry.get("nct"):
        ids.append(f"<code>{html.escape(str(entry['nct']))}</code>")
    if entry.get("geo"):
        ids.append(f"<code>{html.escape(str(entry['geo']))}</code>")

    access_tag = f" [{html.escape(access)}]" if access == "Abstract Only" else ""
    return f"<li>{authors} ({year}). <em>{title}</em> {journal}. {' | '.join(ids)}{access_tag}</li>"


def _format_inline_cite(entry: dict[str, Any], is_html: bool) -> str:
    authors = str(entry.get("authors_short", "")).strip()
    year = str(entry.get("year", "")).strip()
    pref_id = str(entry.get("pmcid") or entry.get("id") or "").strip()
    is_abs = str(entry.get("access_state", "")).strip().lower() == "abstract only"
    suffix = " [abstract]" if is_abs else ""
    if is_html:
        return f"{html.escape(authors)} {html.escape(year)}, <code>{html.escape(pref_id)}</code>{suffix}"
    return f"{authors} {year}, `{pref_id}`{suffix}"


def _lookup_nested(data: dict[str, Any], dotted: str) -> Any:
    cur: Any = data
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise KeyError(dotted)
    return cur


def _render_decision_table_md(feas_data: dict[str, Any]) -> str:
    dp = feas_data.get("decision_partition", {})
    branches = dp.get("branches", {})
    if not isinstance(branches, dict) or not branches:
        raise KeyError("decision_partition.branches")
    lines = [
        "| Branch | `GO` | `INDETERMINATE / EXPAND` | `KILL / NO-GO` |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for bname, binfo in branches.items():
        if not isinstance(binfo, dict):
            continue
        if "aa_vs_hc_or_paired_loss" in binfo:
            loc = binfo.get("healthy_bulb_localization_pct", {})
            loss = binfo.get("aa_vs_hc_or_paired_loss", {})
            go_txt = f"{loc.get('GO_prerequisite', '')}; {loss.get('GO', '')}".strip("; ")
            ind_txt = f"{loc.get('INDETERMINATE_range', '')}; {loss.get('INDETERMINATE', '')}".strip("; ")
            kill_txt = f"{loc.get('KILL_range', '')}; {loss.get('KILL', '')}".strip("; ")
        else:
            go_txt = str(binfo.get("GO", ""))
            ind_txt = str(binfo.get("INDETERMINATE", ""))
            kill_txt = str(binfo.get("KILL", ""))
        lines.append(f"| **{bname}** | {go_txt} | {ind_txt} | {kill_txt} |")
    return "\n".join(lines)


def render_template(
    template_text: str,
    round_dir: Path,
    is_html: bool = False,
    strict: bool = True,
) -> tuple[str, list[str]]:
    cit_ordered, cit_idx = _index_citations(_load_json(round_dir / "citations.json"))
    qc_totals, qc_combined = _extract_qc_totals(_load_json(round_dir / "grade_test1_results.json"))
    feas_data = _load_json(round_dir / "pilot_feasibility.json")
    errors: list[str] = []

    def _resolve(match: re.Match[str]) -> str:
        if match.group(3) == "FEAS_DECISION_TABLE":
            try:
                return _render_decision_table_md(feas_data)
            except KeyError as exc:
                errors.append(f"Missing feasibility key: {exc}")
                return match.group(0)

        kind = match.group(1).upper()
        arg = match.group(2).strip()

        if kind == "CITE_INLINE":
            entry = cit_idx.get(arg.upper())
            if not entry:
                errors.append(f"Unknown citation ID in CITE_INLINE: `{arg}`")
                return match.group(0)
            return _format_inline_cite(entry, is_html=is_html)

        if kind == "CIT":
            if "." not in arg:
                errors.append(f"CIT placeholder requires <ID>.<field>, got `{arg}`")
                return match.group(0)
            cid, field = arg.rsplit(".", 1)
            entry = cit_idx.get(cid.strip().upper())
            if not entry or field.strip() not in entry:
                errors.append(f"Missing citation field: `{arg}`")
                return match.group(0)
            val = str(entry[field.strip()])
            return html.escape(val) if is_html else val

        if kind == "REF":
            entry = cit_idx.get(arg.upper())
            if not entry:
                errors.append(f"Unknown citation ID in REF: `{arg}`")
                return match.group(0)
            return _format_ref_html(entry) if is_html else _format_ref_md(entry)

        if kind in ("REF_LIST", "REF_LIST_HTML"):
            want_html = (kind == "REF_LIST_HTML") or is_html
            if arg.upper() == "ALL":
                chosen = cit_ordered
            else:
                chosen = []
                for token in [t.strip() for t in arg.split(",") if t.strip()]:
                    entry = cit_idx.get(token.upper())
                    if not entry:
                        errors.append(f"Unknown citation ID in {kind}: `{token}`")
                    else:
                        chosen.append(entry)
            if want_html:
                return "\n".join(_format_ref_html(e) for e in chosen)
            return "\n".join(f"{idx}. {_format_ref_md(e)}" for idx, e in enumerate(chosen, start=1))

        if kind == "QC":
            if "." not in arg:
                errors.append(f"QC placeholder requires <GSE|COMBINED>.<metric>, got `{arg}`")
                return match.group(0)
            cohort, metric = arg.split(".", 1)
            if metric.strip() != "total_qc_cells":
                errors.append(f"Unsupported QC metric `{metric}` in `{arg}`")
                return match.group(0)
            c_up = cohort.strip().upper()
            if c_up == "COMBINED":
                if qc_combined is None:
                    errors.append("Combined QC cell total unavailable in grade_test1_results.json")
                    return match.group(0)
                return f"{qc_combined:,}"
            if c_up not in qc_totals:
                errors.append(f"Cohort `{c_up}` QC total unavailable in grade_test1_results.json")
                return match.group(0)
            return f"{qc_totals[c_up]:,}"

        if kind == "FEAS":
            try:
                val = _lookup_nested(feas_data, arg)
            except KeyError:
                errors.append(f"Missing feasibility key: `{arg}`")
                return match.group(0)
            if isinstance(val, float):
                return f"{val:.2f}"
            rendered = str(val)
            return html.escape(rendered) if is_html else rendered

        errors.append(f"Unknown placeholder directive: `{kind}`")
        return match.group(0)

    rendered = TOKEN_PATTERN.sub(_resolve, template_text)
    if strict and errors:
        return rendered, errors
    return rendered, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render external proposals/outreach templates from canonical round JSONs."
    )
    parser.add_argument("--template", required=True, type=Path, help="Input template (.md or .html).")
    parser.add_argument("--output", required=True, type=Path, help="Output file path.")
    parser.add_argument("--round-dir", required=True, type=Path, help="Round directory containing canonical JSONs.")
    parser.add_argument("--non-strict", action="store_true", help="Do not fail on unresolved placeholders.")
    args = parser.parse_args(argv)

    if not args.template.exists():
        print(f"[FAIL] Template not found: {args.template}", file=sys.stderr)
        return 1

    text = args.template.read_text(encoding="utf-8")
    is_html = args.output.suffix.lower() in (".html", ".htm") or args.template.suffix.lower() in (".html", ".htm")
    rendered, errors = render_template(text, args.round_dir, is_html=is_html, strict=not args.non_strict)

    if errors and not args.non_strict:
        print(f"[FAIL] render_external_doc errors={len(errors)}", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    print(f"[PASS] rendered={args.output} unresolved={len(errors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
