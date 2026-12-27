"""Test the independent offline artifact, source data and routing policy."""

import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import publish
import workbench


class WorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT / "report-data.json").read_text())
        cls.html = workbench.render(cls.report)
        cls.payload = re.search(r'id="workbench-data">(.*?)</script>', cls.html, re.S)[1]

    def test_standalone_no_home_runtime_or_resources(self):
        publish.Resources().feed(self.html)
        for forbidden in ("index.html", "report.js", "report.css", 'id="report-data"', "fetch(",
                          "XMLHttpRequest", "sendBeacon(", ".innerHTML", "/* APP */", "/* STYLE */"):
            self.assertNotIn(forbidden, self.html)
        for name in ("report.template.html", "report.js", "report.css", "model-capability-cost.html"):
            self.assertNotIn("workbench", (ROOT / name).read_text().lower())
        self.assertEqual(self.html, workbench.render(self.report))

    def test_measured_configs_are_exact_and_never_cross_harness(self):
        evidence = json.loads(self.payload)["evidence"]
        series, = [s for s in self.report["model_effort_profiles"]["effortSeries"]
                   if s["key"] == "coding-agent-v2.1"]
        self.assertEqual(evidence["checkedAt"], series["checkedAt"])
        for row in evidence["rows"]:
            self.assertIn(row["harness"], ("Claude Code", "Codex", "Antigravity CLI"))
            point, = [p for p in series["models"][row["model"]]
                      if (p["harness"], p["effort"]) == (row["harness"], row["effort"])]
            for field in ("score", "time", "cost", "components", "fallback"):
                self.assertEqual(row[field], point[field])

    def test_home_and_workbench_hashes_are_isolated(self):
        home = (ROOT / "model-capability-cost.html").read_text()
        headers = publish.headers_for(home, self.html).decode()
        home_policy, bench_policy = map(publish.page_policy, (home, self.html))
        for path in ("/", "/index.html"):
            self.assertIn("\n" + path + "\n" + home_policy, headers)
        for path in ("/workbench", "/workbench.html"):
            self.assertIn("\n" + path + "\n" + bench_policy, headers)
        for policy in (home_policy, bench_policy):
            self.assertIn("connect-src 'none'", policy)
            self.assertNotIn("script-src 'unsafe-inline'", policy)
        hashes = lambda policy: set(re.findall(r"sha256-[^']+", policy))
        self.assertTrue(hashes(bench_policy) and hashes(home_policy))
        self.assertFalse(hashes(home_policy) & hashes(bench_policy))

    def test_script_termination_is_escaped(self):
        model = json.loads(self.payload)["evidence"]["rows"][0]["model"]
        report = json.loads((ROOT / "report-data.json").read_text())
        next(m for m in report["models"] if m["id"] == model)["name"] = "</script><img>"
        self.assertNotIn("</script><img>", workbench.render(report))

    def test_app_and_routing(self):
        subprocess.run(["node", "--check", "workbench/app.js"], check=True, cwd=ROOT)
        subprocess.run(["node", "tests/workbench.cjs"], input=self.payload, text=True, cwd=ROOT, check=True)
