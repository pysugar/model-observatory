"""Build a self-contained engineering workbench from the public report snapshot."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "workbench"
SERIES = "coding-agent-v2.1"


def snapshot(report):
    """Keep the exact coding-agent evidence separate from other coding scores."""
    series, = [s for s in report["model_effort_profiles"]["effortSeries"] if s["key"] == SERIES]
    names = {m["id"]: m["name"] for m in report["models"] if m.get("lifecycle") not in ("Retired", "Deprecated")}
    rows = []
    for model, points in series["models"].items():
        for p in points:
            if model not in names or p["harness"] not in {"Claude Code", "Codex", "Antigravity CLI"}:
                continue
            rows.append(dict(model=model, name=names[model], **{k: p[k] for k in
                             ("harness", "effort", "score", "cost", "time", "components", "fallback")}))
    if not rows or len({(p["model"], p["harness"], p["effort"]) for p in rows}) != len(rows):
        raise ValueError("Expected distinct measured workbench configurations")
    return {**{k: series[k] for k in ("key", "bench", "checkedAt", "url", "methodologyUrl")}, "rows": rows}


def render(report):
    evidence = snapshot(report)
    defaults = json.loads((SRC / "defaults.json").read_text(encoding="utf-8"))
    if not all(any(r["model"] == mid and r["harness"] == tool for r in evidence["rows"])
               for mid, tool in defaults["pool"].items()):
        raise ValueError("Update the workbench pool for the current coding-agent snapshot")
    payload = json.dumps({"evidence": evidence, "defaults": defaults}, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False).replace("</", "<\\/")
    page = (SRC / "page.html").read_text(encoding="utf-8")
    for marker, name in (("/* STYLE */", "style.css"), ("/* POLICY */", "policy.js"), ("/* APP */", "app.js")):
        if page.count(marker) != 1:
            raise ValueError(f"Missing or repeated workbench template slot {marker}")
        page = page.replace(marker, (SRC / name).read_text(encoding="utf-8"))
    if page.count("WORKBENCH_DATA") != 1:
        raise ValueError("Missing or repeated workbench data slot")
    return page.replace("WORKBENCH_DATA", payload)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=ROOT / "workbench.html")
    args = cli.parse_args()
    page = render(json.loads((ROOT / "report-data.json").read_text(encoding="utf-8")))
    args.output.write_text(page, encoding="utf-8")
