"""Pin the December source revisions independently of the generated tables."""
import json
from pathlib import Path
import unittest

from scripts.sweet_spot import PRESETS, profile_series


ROOT = Path(__file__).resolve().parents[1]
ASTRA = "gpt-6.3-astra"
FLASH = "deepseek-v4.1-flash-1214"
DATE = "2026-12-15"


class DecemberEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "report-data.json").read_text())
        cls.v5 = cls.data["aa_v5"]
        cls.view = {**cls.data, **cls.v5}
        cls.boards = {b["id"]: b for b in cls.data["market_snapshot"]["boards"]}
        cls.profiles = cls.data["model_effort_profiles"]
        cls.sources = json.loads((ROOT / "research" / DATE / "sources.json").read_text())

    def test_source_dates_and_frozen_snapshot(self):
        old = json.loads((ROOT / "research/2026-12-03/market-snapshot.json").read_text())
        for b in old["boards"]:
            if b["id"] in {"livebench", "arena_agent"}:
                self.assertNotRegex(json.dumps(b["rows"]), r"GPT-6\.3 Astra|Flash 1214")
        self.assertEqual((self.boards["aa5"]["checked_at"], self.boards["aa5"]["refreshed_at"]),
                         ("2026-12-03", DATE))
        for b in ("arena", "arena_agent", "arena_webdev", "livebench", "scale"):
            self.assertEqual(self.boards[b]["checked_at"], DATE)
        for key in ("model", "aab", "table.csv", "categories.json", "cost.csv", "tonejson", "deepseek",
                    "agent_capability.parquet", "agent.parquet", "webdev.parquet"):
            self.assertRegex(self.sources[key]["sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(self.sources[key]["url"].startswith("https://"))
        self.assertEqual(self.sources["deepseek"]["url"], "https://api-docs.deepseek.com/news/news261214/")

    def test_aa_effort_metrics_and_leaderboard_units(self):
        self.assertEqual(self.v5["version"], "v5.0.2")
        release, = [r for r in self.v5["aa_release_series"]["releases"] if r["releaseSlug"] == "gpt-6-3-astra"]
        self.assertEqual((release["releaseDate"], release["addedIn"]), ("2026-12-11", DATE))
        rows = {r["slug"]: r for r in self.boards["aa5"]["rows"] if r["model"] == "GPT-6.3 Astra"}
        self.assertEqual(len(rows), 6)
        self.assertEqual([(v["effort"], v["intelligenceIndex"]) for v in release["variants"]],
                         [("low", 43.24), ("medium", 57.24), ("high", 61.05), ("xhigh", 62.17), ("max", 64.03)])
        excluded, = release["excludedVariants"]
        self.assertEqual((excluded["effort"], rows[excluded["slug"]]["score_exact"]), ("persistent", 62.96))
        for v in release["variants"]:
            row = rows[v["slug"]]
            result = self.v5["aa_effort_evals"]["variants"][v["slug"]]
            metrics = result["metrics"]
            self.assertEqual((row["checked_at"], result["checked_at"]), (DATE, DATE))
            self.assertEqual((v["intelligenceIndex"], v["costPerTask"]), (row["score_exact"], row["cost_usd"]))
            self.assertEqual(v["evalMetrics"], metrics)
            self.assertEqual(len(metrics), 10)
            self.assertEqual(metrics["Intelligence Index"], row["score_exact"])
            self.assertEqual(metrics["AA-Briefcase v1.1"], row["evals"]["AA-Briefcase (Elo)"])
            for key in ("AutomationBench-AA", "GDP.pdf", "FrontierCode 2.0", "Terminal-Bench-Science",
                        "CritPt v2 hard", "HLE-Diamond", "Terminal-Bench 4.1"):
                self.assertAlmostEqual(metrics[key], 100 * row["evals"][key])
            self.assertEqual(v["capabilities"].get("healthcareAndMedical"), 57.66 if v["effort"] == "max" else None)
        top = release["variants"][-1]
        self.assertEqual(top["evalMetrics"]["AA-Omniscience v1.1"], 43.2)
        self.assertEqual(rows[top["slug"]]["evals"]["AA-Omniscience 准确率"], 0.6537)
        self.assertEqual(top["taskScores"]["knowledge"], 38.56)

    def test_profile_coverage_and_writing_picks(self):
        writing = self.profiles["writingUpdate"]
        self.assertEqual((writing["modelId"], writing["generatedAt"]), (ASTRA, "2026-12-14 23:14 UTC"))
        self.assertEqual({p["effort"]: (p["score"], p["elo"], p["cost"]) for p in writing["points"]},
                         {"medium": (85.26, 2230.5, 0.231433), "max": (85.62, 2216.8, 0.704862)})
        self.assertEqual(len(self.profiles["taskAxis"]), 9)
        for share in PRESETS.values():
            picks = profile_series(self.view, ASTRA, share)
            self.assertEqual(set(picks), {"aa-ii", "aa-coding", "aa-complex", "aa-automation", "aa-agentic",
                                         "aa-planning", "aa-knowledge", "tonebench-2026-12-14"})
            self.assertEqual(picks["tonebench-2026-12-14"], "medium")
            self.assertEqual(profile_series(self.view, FLASH, share), {})

    def test_livebench_original_order_and_seven_scores(self):
        lb = self.boards["livebench"]
        self.assertEqual((lb["release"], lb["page_date"], lb["source_updated_at"]), ("2026-11-06", "2026-11-11", None))
        self.assertEqual(lb["data_url"], "https://livebench.ai/data/20261106/table.csv")
        keys = ["long_agentic", "design", "coding", "browser", "data_analysis", "research", "reasoning"]
        weights = [2, 1.5, 1.5, 1, 1, 1, 1]
        self.assertEqual(lb["weights"], dict(zip(keys, weights)))
        for slug, version, rank, cost, total, scores in (
            (ASTRA, None, 2, 2.757, 85.0, [74.4, 84.3, 89.1, 96.6, 82.9, 86.8, 90.1]),
            (FLASH, "1214", 17, 0.151, 72.6, [45.8, 77.4, 81.1, 70.8, 79.4, 82.4, 91.1]),
            ("deepseek-v4.1-flash-1017", "1017", 19, 0.195, 70.3, [38.8, 79.8, 80.4, 67.2, 79.5, 78.6, 89.1]),
        ):
            row, = [r for r in lb["rows"] if r["slug"] == slug]
            self.assertEqual((row["model_version"], row["configuration"], row["source_order"]), (version, "max", rank))
            self.assertEqual(row["suites"], dict(zip(keys, scores)))
            self.assertEqual((row["cost_usd"], row["score"]), (cost, total))
            self.assertEqual(row["score_exact"], round(sum(x*w for x, w in zip(scores, weights)) / sum(weights), 3))

    def test_vendor_results_do_not_inherit_an_effort_or_an_aa_identity(self):
        m, = [m for m in self.profiles["models"] if m["id"] == FLASH]
        self.assertEqual((m["aaRelease"], m["guidanceId"], m["livebenchSlug"]), (None, None, FLASH))
        aa_models = {r["model"] for r in self.boards["aa5"]["rows"]}
        self.assertIn("DeepSeek V4.1 Flash 1017", aa_models)
        self.assertNotIn("DeepSeek V4.1 Flash 1214", aa_models)
        report = m["vendorReport"]
        self.assertEqual((report["version"], report["date"], report["checkedAt"]), ("1214", "2026-12-14", DATE))
        rows = report["results"]
        self.assertEqual([(r["benchmark"], r["score"]) for r in rows], [
            ("Terminal-Bench 4.1", 61.1), ("Terminal-Bench Science 0.1", 46.5), ("SWE-sweep", 13.1),
            ("OSWorld V2.1", 83.3), ("THU-ResearchMath", 65.7)])
        self.assertEqual([r["effort"] for r in rows], [None] * 5)
        self.assertEqual([r["harness"] for r in rows], ["Claude Code"] * 3 + [None, None])
        self.assertEqual([(r["subset"], r["n"]) for r in rows[3:]], [("官方离线子集", 82), ("清华大学私有题集", 65)])

    def test_arena_protocols_and_scale_gaps(self):
        agent, web, text = (self.boards[k] for k in ("arena_agent", "arena_webdev", "arena"))
        self.assertEqual([b["source_updated_at"] for b in (agent, web, text)], ["2026-12-12", "2026-12-13", "2026-11-22"])
        def astra_rows(b):
            return [r for r in b["rows"] if r["model"] == "GPT-6.3 Astra"]
        self.assertEqual(astra_rows(text), [])
        a, = astra_rows(agent)
        w, = astra_rows(web)
        self.assertEqual((a["configuration"], a["source_rank"], a["score"], a["sessions"]), ("max", 2, 1385.47, 3449))
        self.assertEqual((a["ips"], a["ips_sessions"], a["cost_usd"]), (0.28394, 4631, 4.0037))
        self.assertEqual({k: v["rank"] for k, v in a["subsets"].items()}, {"code": 2, "work": 2, "chat": 5})
        self.assertEqual((w["configuration"], w["source_rank"], w["score"], w["votes"]), ("max", 1, 1951.28, 1576))
        self.assertEqual({k: v["rank"] for k, v in w["subsets"].items()}, {"webdev-html": 1, "webdev-react": 1})
        checks = self.boards["scale"]["checked_tabs"]
        self.assertEqual([c["total"] for c in checks], [36, 38, 41, 26, 18, 18])
        self.assertEqual([c["matches"] for c in checks], [0] * 6)
        self.assertEqual(astra_rows(self.boards["scale"]), [])
