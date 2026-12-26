"""Pin the December source revisions independently of the generated tables."""
import json
from pathlib import Path
import unittest

from scripts.sweet_spot import PRESETS, profile_series


ROOT = Path(__file__).resolve().parents[1]
ASTRA = "gpt-6.3-astra"
FLASH = "deepseek-v4.1-flash-1214"
DATE = "2026-12-27"
OPUS, SONNET = "claude-opus-5-6", "claude-sonnet-5-6"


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
        old_aa = json.loads((ROOT / "research/2026-12-15/aa-v5-release-addendum.json").read_text())
        self.assertEqual(old_aa["releases"][0]["excluded"][0]["intelligenceIndex"], 62.96)
        self.assertEqual(self.boards["aa5"]["checked_at"], DATE)
        self.assertEqual(sum(len(b["rows"]) for b in self.boards.values()), 357)
        for b in ("arena", "arena_agent", "arena_webdev", "livebench", "scale"):
            self.assertEqual(self.boards[b]["checked_at"], DATE)
        for key in ("aa-gpt-6-3-astra", "aab", "table.csv", "categories.json", "cost.csv", "tonejson", "aa-deepseek-v4-1-flash",
                    "agent_capability.parquet", "agent.parquet", "webdev.parquet"):
            self.assertRegex(self.sources[key]["sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(self.sources[key]["url"].startswith("https://"))
        self.assertEqual(self.sources["aa-deepseek-v4-1-flash"]["url"], "https://artificialanalysis.ai/models/deepseek-v4-1-flash")

    def test_aa_refresh_keeps_missing_prices_and_identifies_speed_changes(self):
        previous = json.loads((ROOT / "research/2026-12-24/aa-index-v5.json").read_text())
        old = {r["aa_id"]: r for r in previous["board"]["rows"]}
        current = {r["aa_id"]: r for r in self.boards["aa5"]["rows"]}
        self.assertEqual(len(old), 98)
        self.assertEqual(sum(current[k]["output_tps"] != r["output_tps"] for k, r in old.items()), 94)
        for key, row in old.items():
            for field in ("score_raw", "cost_usd", "evals"):
                self.assertEqual(current[key][field], row[field], (row["slug"], field))
        new, = current.keys() - old.keys()
        ling = current[new]
        self.assertEqual((ling["model"], ling["score_exact"], ling["open_weights"]), ("Ling 3.3 Flash", 41.1, True))
        self.assertIsNone(ling["cost_usd"])
        self.assertIsNone(ling["output_tps"])
        self.assertNotIn(ling["slug"], self.v5["aa_effort_evals"]["variants"])

    def test_coding_agent_index_uses_one_harness_per_curve_and_its_own_costs(self):
        series, = [s for s in self.profiles["effortSeries"] if s["key"] == "coding-agent-v2.1"]
        models = series["models"]
        self.assertEqual((len(models), sum(map(len, models.values()))), (25, 57))
        self.assertEqual((series["url"], series["methodologyUrl"]),
                         (self.sources["aaagents"]["url"], self.sources["coding_method"]["url"]))
        for points in models.values():
            self.assertEqual(len({p["harness"] for p in points}), 1)
            self.assertEqual(len({p["effort"] for p in points}), len(points))
            for p in points:
                self.assertEqual(set(p["components"]), {"FrontierCode 2.0", "SWE-Atlas-QnA", "Terminal-Bench v4"})
                self.assertAlmostEqual(sum(p["components"].values()) / 3, p["score"], delta=0.0001)
                self.assertGreater(min(p["cost"], p["time"]), 0)
        self.assertTrue(all(p["harness"] == "Claude Code" and p["fallback"] == "默认回退" for p in models[OPUS]))
        self.assertEqual([(p["effort"], p["score"], p["cost"], p["time"]) for p in models[OPUS][-2:]],
                         [("xhigh", 59.7459, 3.110207, 1457.11), ("max", 59.7973, 10.923574, 3913.42)])
        # New coding data must not displace the Vulcan study or AA's coding task.
        picks = profile_series(self.view, "claude-sonnet-5-5", PRESETS["balanced"])
        self.assertEqual([picks[k] for k in ("aa-coding", "vulcan", series["key"])], ["xhigh", "xhigh", "max"])

    def test_aa_effort_metrics_and_leaderboard_units(self):
        self.assertEqual(self.v5["version"], "v5.1")
        release, = [r for r in self.v5["aa_release_series"]["releases"] if r["releaseSlug"] == "gpt-6-3-astra"]
        self.assertEqual((release["releaseDate"], self.v5["aa_release_series"]["snapshot"]), ("2026-12-11", DATE))
        rows = {r["slug"]: r for r in self.boards["aa5"]["rows"] if r["model"] == "GPT-6.3 Astra"}
        self.assertEqual(len(rows), 6)
        self.assertEqual([(v["effort"], v["intelligenceIndex"]) for v in release["variants"]],
                         [("low", 38.63), ("medium", 53.68), ("high", 57.64), ("xhigh", 58.93), ("max", 61.46)])
        # Persistent is a mode, not an effort level: listed on the board, absent from the effort curve.
        self.assertEqual(rows["gpt-6-3-astra-persistent"]["score_exact"], 60.75)
        self.assertNotIn("gpt-6-3-astra-persistent", {v["slug"] for v in release["variants"]})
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
                        "FrontierPhysics", "HLE-Diamond", "Terminal-Bench 4.1"):
                self.assertAlmostEqual(metrics[key], 100 * row["evals"][key])
            self.assertEqual(v["capabilities"].get("healthcareAndMedical"), 58.08 if v["effort"] == "max" else None)
        top = release["variants"][-1]
        self.assertEqual(top["evalMetrics"]["AA-Omniscience v1.1"], 43.2)
        self.assertEqual(rows[top["slug"]]["evals"]["AA-Omniscience 准确率"], 0.6537)
        self.assertEqual(top["taskScores"]["knowledge"], 44.96)

    def test_profile_coverage_and_writing_picks(self):
        series = {s["key"]: s for s in self.profiles["effortSeries"]}
        self.assertEqual({k: s["task"] for k, s in series.items()},
                         {"tonebench-2026-12-26": "writing", "vals-index": "ii", "arc-agi-2": "complex", "coding-agent-v2.1": "coding"})
        def points(key, model):
            return {p["effort"]: p["score"] for p in series[key]["models"][model]}
        self.assertEqual(points("tonebench-2026-12-26", ASTRA), {"medium": 85.26, "max": 85.62})
        self.assertEqual(points("vals-index", OPUS), {"low": 69.38, "high": 70.03, "max": 68.66})
        self.assertEqual(points("vals-index", SONNET), {"low": 62.56, "high": 68.28, "xhigh": 67.44, "max": 67.54})
        self.assertEqual(points("arc-agi-2", OPUS), {"low": 95.0, "medium": 92.5, "high": 93.33, "xhigh": 93.75, "max": 95.42})
        self.assertEqual({k: s["tol"] for k, s in series.items()},
                         {"tonebench-2026-12-26": 0.5, "vals-index": 1.3, "arc-agi-2": 2.5, "coding-agent-v2.1": 0.5})
        self.assertEqual(len(self.profiles["taskAxis"]), 9)
        for share in PRESETS.values():
            picks = profile_series(self.view, ASTRA, share)
            self.assertEqual(set(picks), {"aa-ii", "aa-coding", "aa-complex", "aa-automation", "aa-agentic",
                                         "aa-planning", "aa-knowledge", *series})
            self.assertEqual(picks["tonebench-2026-12-26"], "medium")
            self.assertEqual(set(profile_series(self.view, FLASH, share)), set(picks) - {"vals-index"})

    def test_livebench_original_order_and_seven_scores(self):
        lb = self.boards["livebench"]
        self.assertEqual((lb["release"], lb["page_date"], lb["source_updated_at"]), ("2026-12-16", "2026-12-16", None))
        self.assertEqual(lb["data_url"], "https://livebench.ai/data/20261216/table.csv")
        keys = ["long_agentic", "design", "coding", "browser", "data_analysis", "research", "reasoning"]
        weights = [2, 1.5, 1.5, 1, 1, 1, 1]
        self.assertEqual(lb["weights"], dict(zip(keys, weights)))
        for slug, version, rank, cost, total, scores in (
            (ASTRA, None, 4, 3.208, 85.0, [74.4, 84.8, 88.6, 96.6, 82.9, 86.8, 90.1]),
            (FLASH, "1214", 13, 0.161, 70.2, [45.8, 77.3, 67.3, 70.8, 79.4, 82.4, 91.1]),
            ("deepseek-v4.1-flash-1017", "1017", 18, 0.211, 67.6, [38.8, 80.2, 64.1, 67.2, 79.5, 78.6, 89.1]),
        ):
            row, = [r for r in lb["rows"] if r["slug"] == slug]
            self.assertEqual((row["model_version"], row["configuration"], row["source_order"]), (version, "max", rank))
            self.assertEqual(row["suites"], dict(zip(keys, scores)))
            self.assertEqual((row["cost_usd"], row["score"]), (cost, total))
            self.assertEqual(row["score_exact"], round(sum(x*w for x, w in zip(scores, weights)) / sum(weights), 3))

    def test_vendor_results_keep_unknown_effort_alongside_matching_aa_release(self):
        m, = [m for m in self.profiles["models"] if m["id"] == FLASH]
        self.assertEqual((m["aaRelease"], m["guidanceId"], m["livebenchSlug"]), ("deepseek-v4-1-flash", None, FLASH))
        aa_models = {r["model"] for r in self.boards["aa5"]["rows"]}
        self.assertNotIn("DeepSeek V4.1 Flash 1017", aa_models)
        self.assertIn("DeepSeek V4.1 Flash 1214", aa_models)
        report = m["vendorReport"]
        self.assertEqual((report["version"], report["date"], report["checkedAt"]), ("1214", "2026-12-14", "2026-12-15"))
        rows = report["results"]
        self.assertEqual([(r["benchmark"], r["score"]) for r in rows], [
            ("Terminal-Bench 4.1", 61.1), ("Terminal-Bench Science 0.1", 46.5), ("SWE-sweep", 13.1),
            ("OSWorld V2.1", 83.3), ("THU-ResearchMath", 65.7)])
        self.assertEqual([r["effort"] for r in rows], [None] * 5)
        self.assertEqual([r["harness"] for r in rows], ["Claude Code"] * 3 + [None, None])
        self.assertEqual([(r["subset"], r["n"]) for r in rows[3:]], [("官方离线子集", 82), ("清华大学私有题集", 65)])

    def test_arena_protocols_and_scale_gaps(self):
        agent, web, text = (self.boards[k] for k in ("arena_agent", "arena_webdev", "arena"))
        self.assertEqual([b["source_updated_at"] for b in (agent, web, text)], ["2026-12-23", "2026-12-23", "2026-12-24"])
        def astra_rows(b):
            return [r for r in b["rows"] if r["model"] == "GPT-6.3 Astra"]
        t, = astra_rows(text)
        self.assertEqual((t["source_rank"], t["score"], t["votes"]), (1, 1551.56, 5330))
        a, medium = astra_rows(agent)
        self.assertEqual((medium["configuration"], medium["source_rank"], medium["sessions"]), ("medium", 8, 5851))
        w, = astra_rows(web)
        self.assertEqual((a["configuration"], a["source_rank"], a["score"], a["sessions"]), ("max", 2, 1395.01, 9099))
        self.assertEqual((a["ips"], a["ips_sessions"], a["cost_usd"]), (0.29530, 9247, 3.9497))
        self.assertEqual({k: v["rank"] for k, v in a["subsets"].items()}, {"code": 3, "work": 2, "chat": 3})
        self.assertEqual((w["configuration"], w["source_rank"], w["score"], w["votes"]), ("max", 1, 1938.40, 2226))
        self.assertEqual({k: v["rank"] for k, v in w["subsets"].items()}, {"webdev-html": 1, "webdev-react": 1})
        for board, expected in [(text, [("medium", 19), ("medium", 20)]), (web, [("high", 2)]),
                                (agent, [("high", 4), ("max", 5)])]:
            self.assertEqual([(r["configuration"], r["source_rank"]) for r in board["rows"]
                              if r["model"] in {"Claude Opus 5.6", "Claude Sonnet 5.6"}], expected)
        checks = self.boards["scale"]["checked_tabs"]
        self.assertEqual([c["total"] for c in checks], [37, 39, 41, 27, 18, 18])
        self.assertEqual([c["matches"] for c in checks], [1, 1, 0, 1, 0, 0])  # Opus 5.6
        self.assertEqual(astra_rows(self.boards["scale"]), [])

    def test_helium_efforts_and_flash_versions(self):
        catalog = {m["id"]:m for m in self.data["models"]}
        helium = catalog["gemini-helium"]
        self.assertEqual([helium[k] for k in ("input", "cached", "output", "default_effort")], [1.5, .075, 7.5, "high"])
        series = {r["releaseSlug"]:r["variants"] for r in self.v5["aa_release_series"]["releases"]}
        self.assertEqual([v["effort"] for v in series["gemini-helium"]], ["minimal", "low", "medium", "high", "xhigh"])
        self.assertEqual([v["intelligenceIndex"] for v in series["gemini-helium"]], [20.88, 25.11, 39.92, 50.08, 55.31])
        self.assertEqual([(v["effort"],v["intelligenceIndex"]) for v in series["deepseek-v4-1-flash"]],
                         [("high", 37.43), ("max", 39.57)])
        self.assertTrue(all("1214" in v["name"] for v in series["deepseek-v4-1-flash"]))
        self.assertEqual([r["model"] for r in self.boards["openrouter"]["rows"][:2]],
                         ["DeepSeek V4.1 Flash 1214", "DeepSeek V4.1 Flash 1017"])
        self.assertEqual(self.boards["openrouter"]["source_updated_at"], "2026-12-25")

    def test_v51_identity_and_science_protocol(self):
        from build_report import v5_task_scores
        rows = {r["aa_id"]:r for r in self.boards["aa5"]["rows"]}
        self.assertEqual(len(rows), 99)
        self.assertEqual({r["model"] for r in rows.values() if r["cost_usd"] == 0}, {"Command A+", "North Mini Code"})
        for rel in self.v5["aa_release_series"]["releases"]:
            for v in rel["variants"]:
                if not v.get("offBoard"):
                    self.assertEqual(rows[v["aaId"]]["slug"], v["slug"])
                self.assertNotIn("CritPt v2 hard", v["evalMetrics"])
                self.assertIn("FrontierPhysics", v["evalMetrics"])
        metrics = self.v5["aa_effort_evals"]["variants"]["gpt-6-3-astra"]["metrics"]
        self.assertEqual(metrics["FrontierPhysics"], 35.18)
        self.assertIsNone(v5_task_scores({**metrics, "FrontierPhysics":None, "CritPt v2 hard":70})["complex"])

    def test_claude_56_specs_efforts_and_sweet_spots(self):
        catalog = {m["id"]: m for m in self.data["models"]}
        self.assertEqual([[catalog[m][k] for k in ("input", "cached", "output", "default_effort")] for m in (OPUS, SONNET)],
                         [[4, .2, 20, "medium"], [2, .1, 10, "medium"]])
        releases = {r["releaseSlug"]: r for r in self.v5["aa_release_series"]["releases"]}
        self.assertEqual([(v["effort"], v["intelligenceIndex"], v["costPerTask"]) for v in releases[OPUS]["variants"]],
                         [("low", 58.71, 1.4432), ("medium", 58.91, 1.6224), ("high", 61.2, 2.1985), ("xhigh", 62.06, 3.4765), ("max", 65.23, 11.5357)])
        self.assertEqual([(v["effort"], v["intelligenceIndex"], v["costPerTask"]) for v in releases[SONNET]["variants"]],
                         [("low", 45.92, 0.5562), ("medium", 49.07, 0.741), ("high", 54.25, 1.4246), ("xhigh", 57.4, 2.8417), ("max", 59.31, 7.9618)])
        tiers = {m["id"]: m["tier"] for m in self.profiles["models"]}
        self.assertEqual([tiers[m] for m in (OPUS, SONNET, "claude-opus-5-5", "claude-sonnet-5-5")], ["main", "main", "previous", "previous"])
        opus = profile_series(self.view, OPUS, PRESETS["balanced"])
        sonnet = profile_series(self.view, SONNET, PRESETS["balanced"])
        self.assertEqual([opus[k] for k in ("aa-ii", "aa-coding", "aa-agentic", "vals-index", "arc-agi-2")], ["low", "low", "high", "low", "low"])
        self.assertEqual([sonnet[k] for k in ("aa-ii", "aa-coding", "aa-agentic", "tonebench-2026-12-26", "arc-agi-2")], ["medium", "medium", "xhigh", "low", "high"])
        # The previous generation left AA's default board; its curve comes from the model pages.
        for slug in ("claude-opus-5-5", "claude-sonnet-5-5"):
            self.assertFalse(releases[slug]["isCurrent"])
            self.assertEqual(len(releases[slug]["variants"]), 5)
            self.assertNotIn(slug, {r["slug"] for r in self.boards["aa5"]["rows"]})
