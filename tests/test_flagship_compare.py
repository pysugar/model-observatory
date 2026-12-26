"""Three-lab flagship comparison: resolved values keep their own source, date and configuration."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_report import FLAGSHIP_COMPARE  # noqa: E402
from scripts.market_snapshot import apply_aa_v5_patch  # noqa: E402


class FlagshipCompareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "report-data.json").read_text())
        cls.fc = cls.data["flagship_compare"]
        cls.source = json.loads(FLAGSHIP_COMPARE.read_text())

    def test_one_flagship_per_lab_plus_reference(self):
        flagships = [m for m in self.fc["models"] if m["role"] == "旗舰"]
        self.assertEqual([m["lab"] for m in flagships], ["OpenAI", "Anthropic", "Google"])
        catalog = {m["id"] for m in self.data["models"]}
        self.assertTrue({m["id"] for m in self.fc["models"]} <= catalog)

    def test_views_stay_separate_and_every_value_is_sourced(self):
        self.assertEqual([v["id"] for v in self.fc["views"]], ["independent", "vendor"])
        ids = {m["id"] for m in self.fc["models"]}
        for view in self.fc["views"]:
            for metric in view["metrics"]:
                self.assertEqual(set(metric["values"]), ids, metric["id"])
                for value in filter(None, metric["values"].values()):
                    self.assertIsInstance(value["score"], (int, float))
                    self.assertTrue(value["url"].startswith("https://"))
                    self.assertTrue(value["checked_at"])
        vendor = next(v for v in self.fc["views"] if v["id"] == "vendor")
        self.assertTrue(all(v["url"] == "https://openai.com/index/introducing-gpt-6-3-astra/"
                            for m in vendor["metrics"] for v in m["values"].values() if v))

    def test_board_references_resolve_to_the_aa_board(self):
        board = next(b for b in self.data["market_snapshot"]["boards"] if b["id"] == "aa5")
        rows = {r["slug"]: r for r in board["rows"]}
        independent = next(v for v in self.fc["views"] if v["id"] == "independent")
        aa = next(m for m in independent["metrics"] if m["id"] == "aa_ii")
        self.assertEqual(aa["values"]["claude-fable-5-2"]["score"], rows["claude-fable-5-2"]["score_exact"])
        self.assertIsNone(aa["values"]["gpt-6.3-astra"]["flag"])
        hle = next(m for m in independent["metrics"] if m["id"] == "hle")
        self.assertEqual(hle["values"]["gemini-4-neon"]["score"], round(rows["gemini-4-neon"]["evals"]["HLE-Diamond"] * 100, 2))
        # The verified max value replaces the provisional persistent comparison.
        tb = next(m for m in independent["metrics"] if m["id"] == "tb41")
        self.assertEqual(tb["values"]["gpt-6.3-astra"]["config"], "max")
        self.assertEqual(tb["values"]["gpt-6.3-astra"]["score"], 66.16)

    def test_agent_best_effort_and_terminal_leaderboard_are_separate(self):
        metrics = {m["id"]: m["values"] for m in self.fc["views"][0]["metrics"]}
        series, = [s for s in self.data["model_effort_profiles"]["effortSeries"] if s["key"] == "coding-agent-v2.1"]
        for mid, row in metrics[series["key"]].items():
            best = max(series["models"][mid], key=lambda p: p["score"])
            self.assertEqual((row["score"], row["cost"]), (best["score"], best["cost"]))
            self.assertIn(best["harness"] + " · " + best["effort"], row["config"])
        self.assertIn("xhigh", metrics[series["key"]]["claude-fable-5-2"]["config"])
        opus = "claude-opus-5-6"
        original = metrics["tb41-original"][opus]
        self.assertEqual((original["score"], original["cost"], original["config"]), (70.30, None, "±2.34 pp · Claude Code · max"))
        self.assertEqual(metrics["tb41"][opus]["score"], 73.74)
        self.assertEqual(series["models"][opus][-1]["components"]["Terminal-Bench v4"], 68.6869)

    def test_patch_changes_only_allowed_fields(self):
        board = next(b for b in self.data["market_snapshot"]["boards"] if b["id"] == "aa5")
        snapshot = {"boards": [board]}
        for day in ("2026-12-13", "2026-12-14"):
            path = ROOT / "research" / day / "aa-v5-patch.json"
            patch = json.loads(path.read_text())
            bad = {**patch, "rows": {"gpt-6-3-astra": {"score": 99}}}
            with self.assertRaises(ValueError):
                apply_aa_v5_patch(snapshot, bad)
        row = next(r for r in board["rows"] if r["slug"] == "gpt-6-3-astra")
        self.assertEqual((row["score"], row["output_tps"], row["checked_at"]), (61, 47.3, "2026-12-27"))
        # The dated release now supplies both of these values.
        self.assertEqual(row["evals"]["HLE-Diamond"], 0.739)
        self.assertEqual(row["evals"]["Terminal-Bench 4.1"], 0.6616)

    def test_page_has_the_section(self):
        html = (ROOT / "model-capability-cost.html").read_text()
        self.assertIn('id="flagshipCompare"', html)


if __name__ == "__main__":
    unittest.main()
