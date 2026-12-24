"""Model profile tab: one model, every task x native effort, joined from frozen evidence."""
import json
from copy import deepcopy
from datetime import date
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_report import ADDENDA, CURRENT_RESEARCH, PROFILE_ADDENDA, apply_profile_addendum
from sweet_spot import PRESETS, picks, profile_alternatives, profile_pitfalls, profile_series  # noqa: E402


class ModelProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "report-data.json").read_text())
        cls.doc = cls.data["model_effort_profiles"]
        cls.source = json.loads((CURRENT_RESEARCH / "model-effort-profiles.json").read_text())

    def test_build_embeds_the_frozen_research_file(self):
        expected = self.source
        for path in PROFILE_ADDENDA:
            expected = apply_profile_addendum(expected, json.loads(path.read_text()))
        expected["effortSeries"] = json.loads((PROFILE_ADDENDA[-1].parent / "effort-series.json").read_text())["series"]
        self.assertEqual(self.doc, expected)
        self.assertIn(self.data["aa_v5"]["version"], self.doc["method"])
        self.assertIn("FrontierPhysics", self.doc["method"])
        current = {ev["id"] for ev in self.doc["evidence"]}
        self.assertTrue({"neon-live1216", "scale-rli-dec24", "vals-index-dec22"} <= current)
        self.assertFalse({"neon-livebench", "scale-seal-rli-hss"} & current)
        # The frozen research file itself stays untouched; later models only arrive through dated addenda.
        self.assertNotIn("gpt-6.3-astra", {m["id"] for m in self.source["models"]})

    def test_late_profiles_graduate_to_measured_curves(self):
        # GPT-6.3 Astra started as a placeholder on 12-12 and graduated on 12-14 once AA's per-effort data was complete.
        self.assertEqual([m["id"] for m in self.doc["models"] if m.get("provisional")], [])
        m = next(m for m in self.doc["models"] if m["id"] == "gpt-6.3-astra")
        self.assertEqual((m["tier"], m["aaRelease"]), ("main", "gpt-6-3-astra"))
        self.assertEqual((m["dataNote"]["since"], m["dataNote"]["measuredAt"]), ("2026-12-12", "2026-12-14"))
        self.assertEqual(m["dataNote"]["updatedAt"], "2026-12-24")
        self.assertEqual(next(x for x in self.doc["models"] if x["id"] == "gpt-6.2-astra")["tier"], "previous")
        v5 = {**self.data, "aa_release_series": self.data["aa_v5"]["aa_release_series"]}
        series = profile_series(v5, m["id"], PRESETS["balanced"])
        # The five measured efforts now support all six AA task views.
        self.assertTrue({"aa-ii", "aa-complex", "aa-planning", "aa-automation", "aa-agentic"} <= set(series), series)
        self.assertTrue({"aa-coding", "aa-knowledge"} <= set(series))
        evidence = [e for e in self.doc["evidence"] if m["id"] in e["modelIds"]]
        self.assertGreaterEqual(len(evidence), 5)
        for e in evidence:
            self.assertGreaterEqual(e["checkedAt"], m["dataNote"]["since"])

    def test_every_active_catalog_model_has_a_profile(self):
        catalog = {m["id"]: m for m in self.data["models"]}
        ids = [m["id"] for m in self.doc["models"]]
        self.assertEqual(len(ids), len(set(ids)))
        # Models added by a later addendum have no frozen per-effort AA data yet.
        late = {m["id"] for path in ADDENDA for m in json.loads(path.read_text())["catalog_models"]}
        profiled = {m["id"] for m in self.doc["models"] if m.get("provisional") or m.get("dataNote")}
        self.assertFalse((late - profiled) & set(ids))
        self.assertEqual(set(ids), set(catalog) - (late - profiled))
        for vendor in ("Anthropic", "OpenAI", "Google", "Meta", "xAI"):
            self.assertTrue(any(catalog[m["id"]]["vendor"] == vendor and m["tier"] == "main" for m in self.doc["models"]), vendor)
        # The user asked for the GPT-5.6 generation as well.
        self.assertTrue({"gpt-5.6-sol", "gpt-5.6-luna"} <= set(ids))

    def test_profile_knees_match_the_overview_matrix(self):
        for preset, share in PRESETS.items():
            overview = picks(self.data, share)
            for m in self.doc["models"]:
                series = profile_series(self.data, m["id"], share)
                for (release, task), effort in overview.items():
                    if release == m["aaRelease"]:
                        self.assertEqual(series["aa-" + task], effort, (preset, m["id"], task))

    def test_known_profile_picks(self):
        balanced = {m["id"]: profile_series(self.data, m["id"], PRESETS["balanced"]) for m in self.doc["models"]}
        self.assertEqual(balanced["claude-opus-5-5"]["vulcan"], "medium")
        self.assertEqual(balanced["gpt-6.1-sol"]["cu-openai"], "max")
        self.assertEqual(balanced["claude-opus-5-5"]["cu-anthropic"], "max")
        # GPT 5.6 Sol only has an overall AA curve plus coding/writing rows; no invented task scores.
        self.assertEqual(set(balanced["gpt-5.6-sol"]), {"aa-ii", "vulcan", "tonebench-2026-12-22"})
        # A legacy model keeps only its own measured point; it never borrows a sibling's curve.
        self.assertEqual(balanced["claude-opus-4-7"], {"tonebench-2026-12-22": "xhigh"})

    def test_pitfalls_flag_the_known_traps(self):
        pits = {m["id"]: profile_pitfalls(self.data, m["id"]) for m in self.doc["models"]}
        # Cost trap: Sonnet 5.5 xhigh -> max costs 2.7x for about 4 AA points.
        self.assertIn(("cost", "aa-ii", "max"), pits["claude-sonnet-5-5"])
        self.assertNotIn(("cost", "aa-ii", "xhigh"), pits["claude-sonnet-5-5"])
        # Grok 4.7: low -> high (the default) more than doubles the cost for about 4 points.
        self.assertIn(("cost", "aa-ii", "high"), pits["grok-4-7"])
        # Regression: Opus 5.5 Vulcan max scores below its own medium.
        self.assertIn(("regress", "vulcan", "max"), pits["claude-opus-5-5"])
        # Upgrade and step down: newer same-line models at a lower effort cover the old top effort.
        self.assertIn(("upgrade", "config", "max", "claude-opus-5-5", "medium"), pits["claude-opus-5"])
        self.assertIn(("upgrade", "config", "max", "gpt-6.1-sol", "medium"), pits["gpt-5.6-sol"])
        # Other same-vendor model: every Fable 5.1 effort is covered by an Opus 5.5 effort.
        self.assertTrue(all(x[3] == "claude-opus-5-5" for x in pits["claude-fable-5-1"] if x[0] == "dominated"))
        # A single measured point can be dominated, but never yields a step between efforts.
        self.assertEqual({x[0] for x in pits["claude-opus-4-7"]}, {"dominated"})
        self.assertFalse(any(x[1].startswith("aa-") for x in pits["gemini-4-argon"]))

    def test_better_alternatives_for_a_specific_effort(self):
        grok = profile_alternatives(self.data, "grok-4-7", "high", "all")
        self.assertEqual(grok["aa-ii"][:2], (("gpt-6.1-sol", "medium"), ("claude-opus-5-5", "high")))
        # xAI has no other active model, so the same-vendor scope finds nothing better than Grok's own efforts.
        self.assertEqual(profile_alternatives(self.data, "grok-4-7", "high", "vendor")["aa-ii"][:2], (None, None))
        sonnet = profile_alternatives(self.data, "claude-sonnet-5-5", "max", "vendor")
        self.assertEqual(sonnet["vulcan"][0], ("claude-opus-5-5", "medium"))
        for model in self.doc["models"]:
            for scope in ("vendor", "all"):
                for effort in ("low", "medium", "high", "xhigh", "max"):
                    for key, picks_ in profile_alternatives(self.data, model["id"], effort, scope).items():
                        # The unbounded pick may be the current config ("当前就是"); the other two never are.
                        for alt in picks_[:2]:
                            self.assertNotEqual(alt, (model["id"], effort), key)
                        self.assertIsNotNone(picks_[2], key)

    def test_unbounded_pick_prefers_the_faster_near_tie(self):
        sol = profile_alternatives(self.data, "gpt-6.1-sol", "max", "vendor")
        # Astra max tops the overall index, but Astra xhigh is within a tie and about 1.4x faster.
        self.assertEqual(sol["aa-ii"][2], ("gpt-6-astra", "xhigh"))
        self.assertIsNone(sol["aa-ii"][1])  # nothing stronger within Sol max's budget
        # Without timing data (OSWorld), the tie-break falls back to cost.
        self.assertEqual(sol["cu-openai"][2], ("gpt-6-astra", "max"))

    def test_retired_models_cannot_be_recommended(self):
        data = deepcopy(self.data)
        retired = "gpt-6-astra"
        next(m for m in data["models"] if m["id"] == retired)["lifecycle"] = "Retired"
        choices = profile_alternatives(data, "gpt-6.1-sol", "max", "vendor")
        self.assertTrue(choices)
        for candidates in choices.values():
            self.assertTrue(all(c is None or c[0] != retired for c in candidates))
        for flag in profile_pitfalls(data, "gpt-6.1-sol"):
            if flag[0] in {"dominated", "upgrade"}:
                self.assertNotEqual(flag[3], retired)
        # A retired model remains inspectable, including when no alternative is available.
        for model in data["models"]:
            model["lifecycle"] = "Retired"
        choices = profile_alternatives(data, "gpt-6.1-sol", "max", "all")
        self.assertTrue(choices)
        self.assertTrue(all(c == (None, None, None) for c in choices.values()))

    def test_overthinking_is_flagged(self):
        pits = profile_pitfalls(self.data, "gpt-6.1-sol")
        # xhigh -> max: about 2x the time per task for +0.8 AA points.
        self.assertIn(("overthink", "aa-ii", "max"), pits)
        self.assertNotIn(("overthink", "aa-ii", "max"), profile_pitfalls(self.data, "claude-sonnet-5-5"))

    def test_every_main_model_has_a_community_voice(self):
        covered = {m for item in self.data["community_consensus"]["items"] for m in item["modelIds"]}
        main = {m["id"] for m in self.doc["models"] if m["tier"] == "main"}
        self.assertEqual(main - covered, set())

    def test_max_effort_scenarios_are_sourced(self):
        scenarios = self.data["community_consensus"]["maxEffortScenarios"]
        self.assertGreaterEqual(len(scenarios), 8)
        self.assertEqual({s["measure"] for s in scenarios if s["measure"]}, {"overthink", "regress", "ttfa"})
        for sc in scenarios:
            self.assertTrue(sc["sources"] and all(x["url"].startswith("https://") for x in sc["sources"]), sc["id"])

    def test_community_voices_are_sourced_text_only(self):
        doc = self.data["community_consensus"]
        ids = {m["id"] for m in self.doc["models"]}
        self.assertTrue(doc["uncoveredDimensions"])
        for item in doc["items"]:
            self.assertTrue(set(item["modelIds"]) <= ids, item["id"])
            self.assertTrue(item["sources"] and all(s["url"].startswith("https://") for s in item["sources"]), item["id"])
            self.assertEqual(item["verification"], "source-checked", item["id"])
            # Frozen 11-19 voices, plus a dated addendum for a model that became a main profile later.
            self.assertIn(item["checkedAt"], {"2026-10-29", "2026-11-18", "2026-11-19", "2026-12-12", "2026-12-21", "2026-12-24"})
            self.assertNotIn("efforts", item)  # community voices never feed the calculations
        items = {i["id"]: i for i in doc["items"]}
        # Claims that the 10-29 source check corrected keep a visible note.
        for key in ("astra-hard-science", "sol61-unverified-limits", "fable51-escalation",
                    "argon-token-hungry", "grok47-agentic-cost"):
            self.assertTrue(items[key].get("correction"), key)
        self.assertNotIn("68.1", items["astra-hard-science"]["statement"])
        self.assertIn("$0.25", items["fable51-escalation"]["statement"])
        self.assertIn("1.05M", items["sol61-unverified-limits"]["statement"])

    def test_work_phases_record_mainstream_choices(self):
        phases = {p["id"]: p for p in self.data["community_consensus"]["workPhases"]}
        tiers = ["low", "medium", "high", "xhigh", "max"]
        for key in ("brainstorm", "design", "execute", "hard-bug", "env-issue"):
            self.assertIn(key, phases)
        # Mainstream practice: plan high, execute medium, iterate fast on environment problems, not max by default.
        self.assertGreater(tiers.index(phases["design"]["tier"]), tiers.index(phases["execute"]["tier"]))
        self.assertLess(tiers.index(phases["env-issue"]["tier"]), tiers.index("max"))
        self.assertLess(tiers.index(phases["brainstorm"]["tier"]), tiers.index("max"))
        for ph in phases.values():
            self.assertIn(ph["tier"], tiers)
            self.assertTrue(ph["sources"] and all(s["url"].startswith("https://") for s in ph["sources"]), ph["id"])

    def test_every_profile_model_has_a_product_line(self):
        for m in self.doc["models"]:
            self.assertTrue(m["line"], m["id"])

    def test_evidence_is_sourced_and_flagged(self):
        tasks = {t["id"] for t in self.doc["taskAxis"]} | {"all"}
        ids = {m["id"] for m in self.doc["models"]}
        for ev in self.doc["evidence"]:
            self.assertTrue(ev["url"].startswith("https://"), ev["id"])
            latest = max(json.loads(p.read_text())["checked_at"] for p in PROFILE_ADDENDA)
            self.assertLessEqual(date.fromisoformat(ev["checkedAt"]), date.fromisoformat(latest))
            self.assertIn(ev["verification"], {"search-summary", "official-page", "source-page"})
            if ev["checkedAt"] == "2026-10-24":
                self.assertEqual(ev["verification"], "search-summary")
            self.assertTrue(set(ev["tasks"]) <= tasks and set(ev["modelIds"]) <= ids, ev["id"])
            for effort in (ev.get("efforts") or {}).values():
                self.assertIn(effort, ["none", "minimal", "low", "medium", "high", "xhigh", "max"])

    def test_grok_medium_is_supported_after_official_doc_check(self):
        grok = next(m for m in self.data["models"] if m["id"] == "grok-4-7")
        self.assertEqual(grok["efforts"], "low / medium / high / xhigh")
        entry = next(m for m in self.doc["models"] if m["id"] == "grok-4-7")
        self.assertNotIn("effortDiscrepancy", entry)

    def test_guidance_tasks_map_onto_the_axis(self):
        guide = {t["id"] for t in self.data["task_effort_guidance"]["tasks"]}
        mapped = {g for t in self.doc["taskAxis"] for g in t["guideTasks"]}
        self.assertEqual(mapped, guide)


if __name__ == "__main__":
    unittest.main()
