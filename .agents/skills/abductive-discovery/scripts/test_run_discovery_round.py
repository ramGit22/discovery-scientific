#!/usr/bin/env python3
"""Unit tests for pure orchestration helpers inside `run_discovery_round.py`."""

from __future__ import annotations

import ast
import json
import re
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "run_discovery_round.py"
REFERENCES_DIR = SCRIPT_PATH.parent.parent / "references"


def _load_workflow_helpers() -> dict:
    """Safely extract pure top-level constants & helper functions from `run_discovery_round.py` without running `await main()`."""
    tree = ast.parse(SCRIPT_PATH.read_text(encoding="utf-8"))
    wanted_fns = {
        "is_legacy_markdown_round",
        "resolve_routing_profile",
        "load_remediation_guide",
        "lookup_remediation_hints",
        "should_escalate_reality_audit",
    }
    selected = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in ("DEFAULT_FAST_MODEL", "DEFAULT_DEEP_MODEL"):
                    selected.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name in wanted_fns:
            selected.append(node)
    ns: dict = {"Path": Path, "json": json, "re": re}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(SCRIPT_PATH), "exec"), ns)
    return ns


class TestRunDiscoveryRoundHelpers(unittest.TestCase):
    def setUp(self) -> None:
        self.helpers = _load_workflow_helpers()

    def test_routing_profiles_inherit_neon_first_and_hybrid(self) -> None:
        resolve = self.helpers["resolve_routing_profile"]

        # Default inherit preserves user-selected model everywhere
        r_inh = resolve({})
        self.assertEqual(r_inh["profile"], "inherit")
        self.assertEqual(r_inh["generator_model"], "inherit")
        self.assertEqual(r_inh["critic_2b2b_model"], "inherit")
        self.assertFalse(r_inh["heterogeneous_generator_vs_critic"])

        # neon_first routes all initial stages to Neon with Carbon escalation target
        r_nf = resolve({"profile": "neon_first"})
        self.assertEqual(r_nf["generator_model"], "Gemini Neon (High)")
        self.assertEqual(r_nf["critic_2b2b_model"], "Gemini Neon (High)")
        self.assertEqual(r_nf["escalation_model"], "Gemini Carbon (High)")

        # hybrid routes mechanical stages to Neon and high-judgment stages to Carbon
        r_hyb = resolve({"profile": "hybrid"})
        self.assertEqual(r_hyb["evidence_model"], "Gemini Neon (High)")
        self.assertEqual(r_hyb["critic_2b2a_model"], "Gemini Neon (High)")
        self.assertEqual(r_hyb["critic_2b1_model"], "Gemini Carbon (High)")
        self.assertEqual(r_hyb["critic_2b2b_model"], "Gemini Carbon (High)")
        self.assertEqual(r_hyb["validator_score_model"], "Gemini Carbon (High)")
        self.assertTrue(r_hyb["heterogeneous_generator_vs_critic"])

        # Custom parameterized fast/deep/escalation strings respected
        r_custom = resolve({"profile": "hybrid", "fast_model": "flash", "deep_model": "pro"})
        self.assertEqual(r_custom["evidence_model"], "flash")
        self.assertEqual(r_custom["critic_2b2b_model"], "pro")
        self.assertEqual(r_custom["escalation_model"], "pro")

    def test_curated_remediation_lookup_and_reality_audit_escalation(self) -> None:
        load_guide = self.helpers["load_remediation_guide"]
        lookup = self.helpers["lookup_remediation_hints"]
        should_esc = self.helpers["should_escalate_reality_audit"]

        pairs = load_guide(REFERENCES_DIR / "quick_fix_remediations.md")
        self.assertGreater(len(pairs), 20)
        hints = lookup(["A2B_DUAL_SEED_COLLAPSE", "C2A_MANIFEST_CUTOFF_LEAK", "LOCKFILE_INFEASIBLE_DATASET"], pairs)
        self.assertEqual(len(hints), 3)

        with tempfile.TemporaryDirectory() as td:
            ra_p = Path(td) / "critique_2b2a_reality_audit.json"
            ra_p.write_text(
                json.dumps(
                    {
                        "biophysics_check_ran": True,
                        "biophysics_check_exit_code": 0,
                        "reality_audit_evidence": {
                            "subcellular_topology": {"verdict": "Unresolved"},
                            "tissue_expression": {"verdict": "Unresolved"},
                            "concentration_affinity": {"verdict": "Unresolved"},
                            "timescale_match": {"verdict": "Demonstrated"},
                        },
                    }
                ),
                encoding="utf-8",
            )
            esc, reason = should_esc(ra_p, min_unresolved=3)
            self.assertTrue(esc)
            self.assertIn("high_ambiguity_3", reason)

            ra_p.write_text(
                json.dumps(
                    {
                        "biophysics_check_ran": True,
                        "biophysics_check_exit_code": 0,
                        "reality_audit_evidence": {
                            "subcellular_topology": {"verdict": "Demonstrated"},
                            "tissue_expression": {"verdict": "Unresolved"},
                        },
                    }
                ),
                encoding="utf-8",
            )
            esc2, _ = should_esc(ra_p, min_unresolved=3)
            self.assertFalse(esc2)


if __name__ == "__main__":
    unittest.main()
