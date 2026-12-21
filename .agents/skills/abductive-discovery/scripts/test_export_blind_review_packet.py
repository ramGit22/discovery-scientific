#!/usr/bin/env python3
"""Unit tests for `export_blind_review_packet.py` and `clean_scratch.py`."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import clean_scratch
import export_blind_review_packet


class TestCrossModelExportAndScratch(unittest.TestCase):
    def test_export_packets_on_round2_and_blocks_blinding_leak(self) -> None:
        r2_dir = Path(__file__).resolve().parents[4] / "studies" / "alopecia_areata" / "artifacts" / "round_2"
        if r2_dir.exists():
            with tempfile.TemporaryDirectory() as td:
                rep = export_blind_review_packet.export_packets(r2_dir, out_dir=Path(td))
                s1 = Path(rep["step1_blinded_packet"]).read_text(encoding="utf-8")
                self.assertIn("STEP 1 (STAGE 2A: EVIDENCE ONLY)", s1)
                self.assertIsNotNone(rep["step2_tournament_packet"])
                s2_path = Path(rep["step2_tournament_packet"])
                self.assertTrue(s2_path.exists())
                s2 = s2_path.read_text(encoding="utf-8")
                self.assertIn("Wildcard White-Space Protection", s2)
                self.assertIn("Absence of Evidence != Evidence of Absence", s2)
                self.assertIn("Non-Averaged Two-Block Assessment", s2)

        # Verify tainted artifact_1 with hypothesis leak is refused
        with tempfile.TemporaryDirectory() as td_bad:
            bad_round = Path(td_bad) / "round_x"
            bad_round.mkdir()
            (bad_round / "artifact_1.md").write_text(
                "### Step 1\n### Step 2\n### Step 3\nLeading Candidate Hypothesis: leaked!",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                export_blind_review_packet.export_packets(bad_round, out_dir=Path(td_bad) / "out")

    def test_clean_scratch_protects_core_dirs_and_archives_tmp(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            (ws / "artifacts").mkdir()
            (ws / "data").mkdir()
            (ws / "studies").mkdir()
            (ws / "tmp_legacy1").mkdir()
            (ws / "tmp_legacy1" / "note.json").write_text("{}", encoding="utf-8")

            dry = clean_scratch.manage_scratch(ws, mode="archive", apply=False)
            self.assertEqual(dry["matched_count"], 1)
            self.assertTrue((ws / "tmp_legacy1").exists())

            done = clean_scratch.manage_scratch(ws, mode="archive", apply=True)
            self.assertEqual(done["matched_count"], 1)
            self.assertFalse((ws / "tmp_legacy1").exists())
            self.assertTrue((ws / "tmp" / "archive" / "tmp_legacy1" / "note.json").exists())
            self.assertTrue((ws / "artifacts").exists())
            self.assertTrue((ws / "studies").exists())


if __name__ == "__main__":
    unittest.main()
