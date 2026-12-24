"""AA Intelligence Index v5 bundle: v5-only task views, no v4.3.2 fill-ins, both versions kept apart."""

from decimal import Decimal, ROUND_HALF_UP
import importlib.util
import json
from pathlib import Path
import unittest

from build_report import BOARD_REFRESH, CURRENT_RESEARCH, v5_task_scores
from scripts.report_claims import render_claims

ROOT = Path(__file__).resolve().parents[1]


class AaV5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "report-data.json").read_text())
        cls.v5 = cls.data["aa_v5"]
        cls.raw = json.loads((BOARD_REFRESH / "aa-v5-series.json").read_text())

    def test_november_page_schema_preserves_explicit_identity_and_missing_values(self):
        spec = importlib.util.spec_from_file_location("refresh_aa", ROOT / "research/2026-11-19/refresh_aa.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        model = {"id": "uuid-1", "slug": "explicit-variant", "name": "An unrelated display name",
                 "capabilities": {"coding": 0}, "hleDiamond": 0,
                 "briefcaseBreakdown": {"overall": {"elo": 1800}},
                 "headline": {"outputSpeed": 100, "timeToFirstAnswerToken": 0}}
        no_slug = {"id": "uuid-2", "name": "Do not infer a slug"}
        result = module.records(json.dumps({"initialModels": [model, no_slug]}))
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["slug"], "explicit-variant")
        self.assertEqual(result[0]["capabilityScores"], {"coding": 0})
        self.assertEqual(result[0]["evaluationScores"]["hleDiamond"], 0)
        self.assertEqual(result[0]["evaluationScores"]["briefcaseElo"], 1800)
        self.assertEqual(result[0]["timeToFirstAnswerToken"]["total"], 0)
        missing = module.records(json.dumps({"initialModels": [{"id": "uuid-3", "slug": "missing"}]}))[0]
        self.assertIsNone(missing["evaluationScores"]["briefcaseElo"])
        self.assertIsNone(missing["medianOutputSpeed"])

    def test_versions_stay_separate(self):
        # v4.3.2 stays in the top-level keys; v5 lives in its own bundle and the page loads one of them.
        self.assertEqual(self.data["aa_release_series"]["version"], "v4.3.2")
        self.assertEqual(len(self.data["aa_release_series"]["releases"]), 30)
        self.assertEqual(self.v5["aa_release_series"]["version"], "v5.1")
        # Only releases with a v5.1 score are plotted.
        self.assertEqual(len(self.v5["aa_release_series"]["releases"]), 21)

    def test_unmeasured_models_are_listed_not_filled(self):
        unmeasured = {u["releaseSlug"] for u in self.v5["unmeasured"]}
        self.assertTrue({"claude-opus-5", "gpt-5-6-sol", "claude-sonnet-4-6", "grok-4-6"} <= unmeasured)
        for rel in self.v5["aa_release_series"]["releases"]:
            self.assertTrue(rel["variants"])
            for v in rel["variants"]:
                # AA publishes some new releases as integers only; those stay integers and are marked.
                self.assertIsInstance(v["intelligenceIndex"], int if v.get("indexPrecision") == "integer" else float)
        listed = {s for u in self.v5["unmeasured"] for s in u["variants"]}
        present = {v["slug"] for r in self.v5["aa_release_series"]["releases"] for v in r["variants"]}
        self.assertFalse(listed & present)

    def test_five_families_have_every_v5_evaluation(self):
        current = [r for r in self.v5["aa_release_series"]["releases"]
                   if r["isTrackedFamily"] and r["isCurrent"] and r.get("indexPrecision") != "integer"]
        self.assertEqual(len(current), 16)
        variants = [v for r in current for v in r["variants"]]
        self.assertEqual(len(variants), 67)
        # Gemini 4 Neon (2026-11-18) joined AA v5 with all four effort levels and measured costs.
        neon = next(r for r in current if r["releaseSlug"] == "gemini-4-neon")
        self.assertEqual([v["effort"] for v in neon["variants"]], ["low", "medium", "high", "xhigh"])
        self.assertTrue(all(v["costPerTask"] > 0 for v in neon["variants"]))
        # GPT-6.2 Sol: the morning read only had a max cost; AA filled the other four by the evening.
        sol = next(r for r in current if r["releaseSlug"] == "gpt-6-2-sol")
        self.assertEqual([v["effort"] for v in sol["variants"]], ["low", "medium", "high", "xhigh", "max"])
        self.assertTrue(all(v["costPerTask"] > 0 for v in sol["variants"]))
        morning = json.loads((ROOT / "research/2026-11-18/aa-v5-series.json").read_text())
        old = next(r for r in morning["aa_release_series"]["releases"] if r["releaseSlug"] == "gpt-6-2-sol")
        self.assertEqual([v["costPerTask"] is None for v in old["variants"]], [True, True, True, True, False])
        # Before the November regrade, Carbon's price basis changed with the score held constant.
        carbon = next(r for r in current if r["releaseSlug"] == "gemini-4-carbon")
        before = next(r for r in morning["aa_release_series"]["releases"] if r["releaseSlug"] == "gemini-4-carbon")
        nov21 = json.loads((ROOT / "research/2026-11-21/aa-v5-series.json").read_text())
        earlier_carbon = next(r for r in nov21["aa_release_series"]["releases"] if r["releaseSlug"] == "gemini-4-carbon")
        self.assertEqual(carbon["variants"][-1]["intelligenceIndex"], 55.32)
        self.assertEqual([v["intelligenceIndex"] for v in earlier_carbon["variants"]], [v["intelligenceIndex"] for v in before["variants"]])
        self.assertIn("12-01 常规价", carbon["availabilityNote"])
        for v in variants:
            self.assertEqual(set(v["evalMetrics"]), set(self.raw["aa_effort_evals"]["evals"]))
            self.assertEqual(v["taskScores"], v5_task_scores(v["evalMetrics"]))
            self.assertIn("Terminal-Bench 4.1", v["evalMetrics"])
            self.assertNotIn("Terminal-Bench 4.0", v["evalMetrics"])
            self.assertNotIn("SciCode", v["evalMetrics"])
            self.assertNotIn("GDPval-AA v2.1", v["evalMetrics"])

    def test_task_view_formulas(self):
        m = {"HLE-Diamond": 60, "CritPt v2 hard": 40, "Terminal-Bench 4.0": 50, "FrontierCode 2.0": 30,
             "AA-Briefcase v1.1": 1500, "Terminal-Bench-Science": 45, "AutomationBench-AA": 70,
             "GDP.pdf": 30, "AA-Omniscience v1.1": -10}
        self.assertEqual(v5_task_scores(m), {"complex": 50.0, "coding": 40.0, "planning": 1500,
                                             "agentic": 45, "automation": 70, "knowledge": 6.0})

    def test_partial_measurement_and_closed_meta_scope(self):
        m = {"HLE-Diamond":None,"CritPt v2 hard":40,"Terminal-Bench 4.0":50,"FrontierCode 2.0":30,
             "AA-Briefcase v1.1":1500,"Terminal-Bench-Science":45,"AutomationBench-AA":70,
             "GDP.pdf":30,"AA-Omniscience v1.1":None}
        self.assertIsNone(v5_task_scores(m)["complex"])
        self.assertIsNone(v5_task_scores(m)["knowledge"])
        self.assertEqual(v5_task_scores(m)["coding"],40)
        meta = [r for r in self.v5["aa_release_series"]["releases"] if r["vendor"] == "Meta"]
        self.assertEqual({r["releaseSlug"] for r in meta}, {"muse-wonder","muse-wonder-full","muse-ember-1-1"})
        full = next(r for r in meta if r["releaseSlug"] == "muse-wonder-full")["variants"][0]
        self.assertIsNone(full["costPerTask"])
        self.assertEqual(len(full["capabilities"]), 6)  # newly published; costs remain unknown
        ember = next(r for r in meta if r["releaseSlug"] == "muse-ember-1-1")
        self.assertEqual([v["effort"] for v in ember["variants"]],["high","xhigh","max"])

    def test_terminal_bench_41_uses_its_own_measurements(self):
        metrics = {name: None for name in self.raw["aa_effort_evals"]["evals"]}
        metrics.update({"FrontierCode 2.0": 30, "Terminal-Bench 4.0": 90, "Terminal-Bench 4.1": 50})
        self.assertEqual(v5_task_scores(metrics)["coding"], 40)
        metrics["Terminal-Bench 4.1"] = None
        self.assertIsNone(v5_task_scores(metrics)["coding"])

    def test_rounding_capabilities_and_top_variant(self):
        variants = {v["slug"]: v for r in self.v5["aa_release_series"]["releases"] for v in r["variants"]}
        for v in variants.values():
            expected = int(Decimal(str(v["intelligenceIndexRaw"])).quantize(Decimal("1"), ROUND_HALF_UP))
            self.assertEqual(v["intelligenceIndexRounded"], expected)
        flash = json.loads((CURRENT_RESEARCH / "aa-v5-series.json").read_text())
        flash = next(v for r in flash["aa_release_series"]["releases"] for v in r["variants"] if v["slug"] == "gemini-3-8-flash-low")
        self.assertEqual((flash["intelligenceIndex"], flash["intelligenceIndexRounded"]), (22.50, 22))
        self.assertEqual(variants["claude-opus-5-5-low"]["intelligenceIndexRounded"], 32)
        for rel in self.v5["aa_release_series"]["releases"]:
            top = [v for v in rel["variants"] if v["isTopVariant"]]
            self.assertEqual(len(top), 1)
            self.assertEqual(top[0]["intelligenceIndex"], max(v["intelligenceIndex"] for v in rel["variants"]))
        for entry in self.v5["aa_capability_indexes"]["entries"]:
            self.assertEqual(entry["intelligenceIndex"], variants[entry["slug"]]["intelligenceIndex"])
            self.assertEqual(entry["capabilities"], variants[entry["slug"]]["capabilities"])

    def test_leaderboard_and_release_pages_agree(self):
        variants = {v["slug"]: v for r in self.v5["aa_release_series"]["releases"] for v in r["variants"]}
        board = next(b for b in self.data["market_snapshot"]["boards"] if b["id"] == "aa5")
        for row in board["rows"]:
            if row["slug"] in variants:
                variant = variants[row["slug"]]
                self.assertEqual(row["score_exact"], variant["intelligenceIndex"])
                self.assertEqual(row["score_raw"], variant["intelligenceIndexRaw"])
                terminal = row["evals"]["Terminal-Bench 4.1"]
                self.assertEqual(round(terminal * 100, 2) if terminal is not None else None,
                                 (variant.get("evalMetrics") or {}).get("Terminal-Bench 4.1"))

    def test_v5_narrative_references(self):
        self.assertEqual(render_claims("{{aa5:claude-opus-5-5:max:intelligenceIndex:1}}", self.data), "55.1")
        self.assertEqual(render_claims("{{aa:claude-opus-5-5:max:intelligenceIndex:1}}", self.data), "57.6")
        with self.assertRaises(ValueError):
            render_claims("{{aa5:claude-opus-5:max:intelligenceIndex:1}}", self.data)


    def test_new_decimal_release_has_exact_ids_evals_and_missing_industry_scores(self):
        rel = next(r for r in self.v5["aa_release_series"]["releases"] if r["releaseSlug"] == "gpt-6-3-astra")
        self.assertEqual(rel["indexPrecision"], "decimal")
        self.assertEqual([r["intelligenceIndex"] for r in rel["variants"]], [38.63, 53.68, 57.64, 58.93, 61.46])
        self.assertEqual([len(r["capabilities"]) for r in rel["variants"]], [5, 5, 5, 5, 6])
        self.assertTrue(all("healthcareAndMedical" not in r["capabilities"] for r in rel["variants"][:-1]))
        self.assertEqual(rel["variants"][-1]["taskScores"], dict(complex=54.54, coding=57.26, planning=1747.92,
                         agentic=82.86, automation=82.38, knowledge=44.96))
        # Persistent now has a board score, but it is a mode and stays out of the effort series.
        board = next(b for b in self.data["market_snapshot"]["boards"] if b["id"] == "aa5")
        self.assertIn("gpt-6-3-astra-persistent", {r["slug"] for r in board["rows"]})
        self.assertNotIn("gpt-6-3-astra-persistent", self.v5["aa_effort_evals"]["variants"])

    def test_integer_only_release_is_added_without_borrowed_values(self):
        from build_report import add_aa_v5_releases, build_aa_v5
        old = json.loads((ROOT / "research/2026-12-14/aa-v5-release-addendum.json").read_text())
        frozen = build_aa_v5(add_aa_v5_releases(json.loads((CURRENT_RESEARCH / "aa-v5-series.json").read_text()), old))
        rel = next(r for r in frozen["aa_release_series"]["releases"] if r["releaseSlug"] == "gpt-6-3-astra")
        self.assertEqual(rel["indexPrecision"], "integer")
        self.assertEqual([v["effort"] for v in rel["variants"]], ["low", "medium", "high", "xhigh", "max"])
        self.assertEqual([v["intelligenceIndex"] for v in rel["variants"]], [43, 57, 61, 62, 64])
        self.assertEqual([v["costPerTask"] for v in rel["variants"]], [0.39, 1.01, 1.95, 2.74, 6.13])
        self.assertEqual([v["timePerTaskMinutes"] for v in rel["variants"]], [0.9, 2.2, 3.9, 5.5, 12.0])
        self.assertEqual([v["slug"] for v in rel["variants"] if v["isTopVariant"]], ["gpt-6-3-astra"])
        self.assertTrue(all(v["capabilities"] is None and v["costBreakdown"] is None for v in rel["variants"]))
        # Only max has per-eval scores; evaluations AA did not publish stay empty, so two task views stay empty.
        measured = [v for v in rel["variants"] if v.get("evalMetrics")]
        self.assertEqual([v["slug"] for v in measured], ["gpt-6-3-astra"])
        scores = measured[0]["taskScores"]
        self.assertEqual((scores["complex"], scores["planning"], scores["automation"], scores["agentic"]), (73.0, 1755, 76, 83))
        self.assertIsNone(scores["coding"])
        self.assertIsNone(scores["knowledge"])
        # Persistent is recorded but kept off the curve.
        self.assertEqual([x["effort"] for x in rel["excludedVariants"]], ["persistent"])
        self.assertNotIn("gpt-6-3-astra-persistent", {v["slug"] for v in rel["variants"]})
        entries = [e for e in frozen["aa_capability_indexes"]["entries"] if e["releaseSlug"] == "gpt-6-3-astra"]
        self.assertEqual(len(entries), 5)


if __name__ == "__main__":
    unittest.main()
