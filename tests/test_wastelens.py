import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wastelens  # noqa: E402


class TestWasteLens(unittest.TestCase):
    def test_clean_repo_has_zero_waste(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("print('hello world')\n" * 40, encoding="utf-8")
            rep = wastelens.scan_waste(root, project_name="Clean")
            self.assertEqual(rep["efficiency_score"], 100)
            self.assertEqual(rep["metrics"]["wasted_bytes"], 0)
            self.assertEqual(rep["metrics"]["duplicate_groups"], 0)

    def test_detects_duplicates_and_temp_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = b"x" * (64 * 1024)
            (root / "asset_a.bin").write_bytes(payload)
            (root / "asset_b.bin").write_bytes(payload)
            (root / "debug.log").write_bytes(b"l" * (32 * 1024))

            rep = wastelens.scan_waste(root, project_name="Messy", runs_per_month=500)
            self.assertEqual(rep["metrics"]["duplicate_groups"], 1)
            self.assertEqual(rep["metrics"]["duplicate_bytes"], 64 * 1024)
            self.assertGreaterEqual(rep["metrics"]["wasted_bytes"], 96 * 1024)
            self.assertGreater(rep["annual_impact_if_fixed"]["kwh_per_year"], 0)
            self.assertGreater(rep["annual_impact_if_fixed"]["kg_co2e_per_year"], 0)

    def test_renders_html_md_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "big.zip").write_bytes(b"z" * (1200 * 1024))
            rep = wastelens.scan_waste(root, project_name="BigRepo")
            md = wastelens.render_markdown(rep)
            html_out = wastelens.render_html(rep)
            self.assertIn("WasteLens Report", md)
            self.assertIn("<!DOCTYPE html>", html_out)
            self.assertIn("BigRepo", html_out)
            self.assertTrue(json.dumps(rep))


if __name__ == "__main__":
    unittest.main()
