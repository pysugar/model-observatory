"""Build AA v5 board rows for still-selectable older models (12-12 backfill).

Series rows come from the frozen 12-03 release series, so board and release pages agree.
Page-only rows (GPT-6.3 Astra, Opus 5, Haiku 4.5) keep AA's whole-number index.
"""

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE.parent / "2026-12-03"
EVAL_KEYS = {  # board label -> series metric (percent units)
    "AA-Briefcase (Elo)": "AA-Briefcase v1.1", "AutomationBench-AA": "AutomationBench-AA", "GDP.pdf": "GDP.pdf",
    "FrontierCode 2.0": "FrontierCode 2.0", "Terminal-Bench-Science": "Terminal-Bench-Science",
    "CritPt v2 hard": "CritPt v2 hard", "AA-Omniscience 准确率": None, "AA-Omniscience 不幻觉率": None,
    "HLE-Diamond": "HLE-Diamond", "Terminal-Bench 4.1": "Terminal-Bench 4.1",
}


def half_up(x):
    return int(Decimal(str(x)).quantize(Decimal("1"), ROUND_HALF_UP))


def change_label(score, prev):
    if prev is None:
        return "旧选录无此档"
    delta = score - prev
    label = "持平" if delta == 0 else f"{'+' if delta > 0 else '−'}{abs(delta)}"
    return f"{label} · 原 {prev}"


def series_evals(metrics, split, top):
    """top: the release's headline variant, whose Omniscience split the AA page lists."""
    evals = {}
    for label, key in EVAL_KEYS.items():
        if key is None:
            field = "accuracy" if label.endswith("准确率") else "non_hallucination"
            evals[label] = split[field] if top and split else None
        elif key == "AA-Briefcase v1.1":
            evals[label] = metrics[key]
        else:
            evals[label] = round(metrics[key] / 100, 4)
    if top and split:  # The page split must reproduce the stored combined index.
        acc, nonhal = split["accuracy"], split["non_hallucination"]
        assert abs((acc - (1 - acc) * (1 - nonhal)) * 100 - metrics["AA-Omniscience v1.1"]) < 0.05
    return evals


def main():
    pages = json.loads((HERE / "aa-v5-pages.json").read_text())
    series = json.loads((SNAPSHOT / "aa-v5-series.json").read_text())
    market = json.loads((SNAPSHOT / "market-snapshot.json").read_text())
    v4 = {(r["model"], r["configuration"]): r["score"] for r in next(b for b in market["boards"] if b["id"] == "aa")["rows"]}
    metrics = series["aa_effort_evals"]["variants"]
    releases = {r["releaseSlug"]: r for r in series["aa_release_series"]["releases"]}
    rows = []
    for slug in pages["series_backfill"]["releases"]:
        rel = releases[slug]
        split = pages["series_backfill"]["omniscience_split"].get(slug)
        for var in rel["variants"]:
            config = var["effort"] + (" · 含回退" if var["hasFallback"] else "")
            score = half_up(var["intelligenceIndexRaw"])
            prev = v4.get((rel["name"].replace("GPT 6", "GPT-6"), config))
            rows.append(dict(slug=var["slug"], model=rel["name"].replace("GPT 6", "GPT-6"), vendor=rel["vendor"],
                             configuration=config, score=score, score_exact=var["intelligenceIndex"], prev_score=prev,
                             change=change_label(score, prev), cost_usd=var["costPerTask"],
                             output_tps=half_up(var["outputSpeed"]), open_weights=False,
                             evals=series_evals(metrics[var["slug"]]["metrics"], split, var["slug"] == slug),
                             score_raw=var["intelligenceIndexRaw"], checked_at=pages["checked_at"]))
    blank = {label: None for label in EVAL_KEYS}
    for m in pages["manual_rows"]:
        rows.append(dict(slug=m["slug"], model=m["model"], vendor=m["vendor"], configuration=m["configuration"],
                         score=m["score"], score_exact=m["score"], prev_score=None, change=change_label(m["score"], None),
                         cost_usd=m["cost_usd"], output_tps=m["output_tps"], open_weights=False,
                         evals=m["evals"] or blank, score_raw=m["score"], checked_at=pages["checked_at"],
                         source_url=m["url"]))
    out = dict(checked_at=pages["checked_at"], version=pages["version"], rows=rows,
               cross_aliases=pages["cross_aliases"], cross_models=pages["cross_models"],
               no_v5_score=pages["no_v5_score"], vendor_updates=pages["vendor_updates"],
               selection="12-12 补入仍可在 Codex、Claude Code 或 Antigravity 选择的旧型号，以及 GPT-6.3 Astra；“整数分”档位只有 AA 页面公布的整数。",
               pending="GPT-6.3 Astra、Claude Opus 5、Claude Haiku 4.5 只有整数分，待下次全量刷新补小数与逐档成本。")
    (HERE / "aa-v5-backfill.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
