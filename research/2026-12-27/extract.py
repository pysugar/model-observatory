"""Replay the December 27 snapshot from local, SHA-256 checked responses."""
import csv
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name("2026-12-24")
DAY = HERE.name
sys.path.insert(0, str(HERE.with_name("2026-12-03")))
from refresh_aa import load, read, write

# The AA v5.1.1, LiveBench 12-16, Vals 2.3 and ARC protocols have not changed.
snapshot = load(PREVIOUS / "extract.py")
snapshot.HERE, snapshot.DAY = HERE, DAY
snapshot.SOURCES = read(HERE / "sources.json")
raw, url = snapshot.raw, snapshot.url
ARENA_DATES = dict(text="2026-12-24", webdev="2026-12-23", agent="2026-12-23")
ORDER = ["none", "minimal", "low", "medium", "high", "xhigh", "max"]
AGENT_KEY = "coding-agent-v2.1"


def profiles():
    """Use only profile identities known by this snapshot."""
    base = read(snapshot.BASE / "model-effort-profiles.json")
    ids = {m["id"]: m["aaRelease"] for m in base["models"]}
    for path in sorted(HERE.parent.glob("2026-12-*/model-profiles-addendum.json")):
        if path.parent > HERE:
            continue
        doc = read(path)
        ids.update({m["id"]: m["aaRelease"] for m in doc["models"]})
        ids.update({k: v["aaRelease"] for k, v in doc.get("graduations", {}).items()})
        ids.update(doc.get("aa_links", {}))
    return ids


def coding_agents(ids):
    """Use only complete, single-model rows from the primary index, not the harness experiments."""
    page = snapshot.board.flight_data(raw("aaagents").decode())
    assert "Coding Agent Index v2.1" in raw("coding_method").decode()
    # Some rows are shared with the summary chart via React Flight references.
    decoder = json.JSONDecoder()
    section, body = next(line.split(":", 1) for line in page.splitlines() if '"best":["$"' in line)
    best = decoder.raw_decode(body.split('"best":["$"', 1)[1].split('"rows":', 1)[1])[0]
    rows = decoder.raw_decode(page.split('"benchmarkRows":', 1)[1])[0]
    refs = {f"${section}:props:children:props:best:props:rows:{i}": row for i, row in enumerate(best)}
    rows = [refs[r] if isinstance(r, str) else r for r in rows]
    assert len(rows) == len({r["id"] for r in rows}) == 79
    by_slug = {slug: mid for mid, slug in ids.items() if slug}
    assert len(by_slug) == sum(bool(slug) for slug in ids.values())
    models = {}
    for row in rows:
        if row["isRouter"] or not row["agentRelease"] or row["isUnavailable"]:
            continue
        harness, slug = row["agentRelease"]["key"].split(":")
        if slug not in by_slug:
            continue
        if slug == snapshot.FLASH:
            assert "1214" in row["model"]["name"]
        assert harness == row["agentName"] and row["indexComponentCount"] == row["evalCount"] == 3
        components = {e["evaluationDatasetSlug"]: e["mean"]["reward"] for e in row["evals"]}
        # The API still calls the terminal field v4. The v2.1 methodology specifies 4.1.
        assert set(components) == {"FrontierCode 2.0", "SWE-Atlas-QnA", "Terminal-Bench v4"}
        assert abs(sum(components.values()) / 3 - row["indexScore"]) < 1e-10
        effort = row["model"]["effort"]["slug"]
        points = models.setdefault(by_slug[slug], [])
        assert all(p["harness"] == harness and p["effort"] != effort for p in points)
        points.append(dict(effort=effort, harness=harness, score=round(row["indexScore"] * 100, 4),
                           cost=snapshot.series.r(row["mean"]["costUsd"], 6),
                           time=snapshot.series.r(row["mean"]["agentWallTimeSec"], 2),
                           fallback="默认回退" if "Default Fallback" in row["model"]["name"] else None,
                           components={k: round(v * 100, 4) for k, v in components.items()}))
    for points in models.values():
        points.sort(key=lambda p: ORDER.index(p["effort"]))
    scores = [p["score"] for points in models.values() for p in points]
    return dict(key=AGENT_KEY, task="coding", bench="AA 编程代理指数 v2.1", unit="分", digits=2, tol=0.5,
                url=url("aaagents"), methodologyUrl=url("coding_method"), checkedAt=DAY, generatedAt=None,
                costLabel="编程代理平均每任务费用", spread=round(max(scores) - min(scores), 4),
                basis="FrontierCode-AA 2.0、Terminal-Bench 4.1、SWE-Atlas-QnA-AA 三项等权。每题尝试三次。"
                      "费用按 API 用量估计，耗时为代理运行时间。分差按本期收录的模型与工具组合计算。",
                models=models)


def supplemental():
    """Keep independent protocols separate from the AA Intelligence Index and from vendor claims."""
    page = raw("tbench").decode().replace('\\"', '"')
    assert "TERMINAL-BENCH 4.1" in BeautifulSoup(page, "html.parser").get_text(" ")
    table = json.JSONDecoder().raw_decode(page[page.index('"rows":[{"id":') + len('"rows":'):])[0]
    terminal = {}
    for row in table[:12]:
        meta, result = row["metadata"], row["metrics"]
        name = meta["model_display"]["label"]
        assert name not in terminal and row["status"] == "display"
        assert result["accuracy"] == round(100 * result["successes"] / result["n_trials"], 2)
        terminal[name] = dict(rank=row["rank"], harness=meta["agent_display"]["label"],
                              effort=meta["reasoning_effort"], date=meta["date"],
                              score=result["accuracy"], ci95=result["accuracy_ci95_half_width"],
                              successes=result["successes"], trials=result["n_trials"])
    # Epoch's release date is a model attribute, not the date of its ECI estimate.
    epoch = {r["Model"]: {k: float(r[k]) for k in ("eci", "eci_ci_low", "eci_ci_high")}
             for r in csv.DictReader(raw("epoch.csv").decode().splitlines())
             if r["Model"] in {"GPT-6.3 Astra", "Claude Opus 5.6", "Claude Fable 5.2", "Gemini 4 Neon", "Claude Sonnet 5.6"}}
    text = " ".join(BeautifulSoup(raw("vending"), "html.parser").get_text(" ").split())
    assert "Average of six runs ± standard error" in text
    vending = {name: dict(effort=effort, business_usd=float(value.replace(",", "")),
                          se_usd=int(se.replace(",", "")), cost_per_run_usd=float(cost))
               for name, effort, value, se, cost in re.findall(
                   r"\d+ ([\w.\- ]+?) (max|high|xhigh) \$([\d,.]+) ± \$([\d,]+) \$([\d.]+)", text)}
    assert len(epoch) == 5 and len(vending) == 10
    write(HERE / "supplemental.json", dict(checked_at=DAY, terminal=terminal, epoch=epoch, vending=vending))
    return terminal, epoch, vending


def flagship(boards, agents, terminal, epoch, vending):
    doc = read(PREVIOUS / "flagship-compare.json")
    doc["checked_at"] = DAY
    independent = doc["views"][0]
    independent["note"] = (
        "AA 智能指数 v5.1.1 与编程代理指数 v2.1 各取本型号在该指数上得分最高的档位。"
        "编程代理比较模型与运行工具的组合。Terminal-Bench 4.1 原榜和 AA 复测分列，原榜的 ± 为 95% 区间半宽。"
        "Vals v2.3 使用代表档位。费用仅在同一行内比较。")
    vals = next(m for m in independent["metrics"] if m["id"] == "vals_index")
    vals_text = " ".join(BeautifulSoup(raw("valsidx"), "html.parser").get_text(" ").split())
    for item in vals["values"].values():
        assert f"{item['score']:.2f}% ${item['cost']:.2f}" in vals_text
        item["checked_at"] = DAY
    agent_values, terminal_values = {}, {}
    for m in doc["models"]:
        mid = m["id"]
        p = max(agents["models"][mid], key=lambda v: v["score"])
        config = f"{p['harness']} · {p['effort']}" + (" · 含回退" if p["fallback"] else "")
        agent_values[mid] = dict(score=p["score"], cost=p["cost"], config=config, url=url("aaagents"), checked_at=DAY)
        t = terminal[{"gpt-6.3-astra": "GPT-6.3 Astra", "claude-opus-5-6": "Opus 5.6",
                      "claude-fable-5-2": "Fable 5.2", "gemini-4-neon": "Gemini 4 Neon"}[mid]]
        config = f"±{t['ci95']:.2f} pp · {t['harness']} · {t['effort']}"
        terminal_values[mid] = dict(score=t["score"], config=config, url=url("tbench"), checked_at=DAY)
    independent["metrics"][2:2] = [
        dict(id=AGENT_KEY, label=agents["bench"], group="代理编程", unit="分", cost_label="编程任务", values=agent_values),
        dict(id="tb41-original", label="Terminal-Bench 4.1（原榜）", group="代理编程", unit="%", values=terminal_values)]

    tracker = doc["tracker"]["rows"]
    tree = "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/" + json.loads(raw("hf"))["sha"]
    def update(source, detail, address):
        row = next((r for r in tracker if r["source"] == source), None)
        if row is None:
            row = dict(source=source, status="已测")
            tracker.append(row)
        row.update(detail=detail, url=address, checked_at=DAY)

    def astra(key, effort="max"):
        return next(r for r in boards[key]["rows"] if r["model"] == "GPT-6.3 Astra" and r["configuration"] == effort)

    for key, label in (("arena", "Arena Text"), ("arena_webdev", "Arena WebDev"), ("arena_agent", "Arena Agent")):
        row = astra(key)
        detail = f"{boards[key]['source_updated_at'][5:]} max 第 {row['source_rank']}，{row['score']:.2f} ±{row['interval']:.2f}。"
        if key == "arena_agent":
            medium = astra(key, "medium")
            detail += f"共 {row['sessions']:,} 场。medium 第 {medium['source_rank']}。另表任务费用中位数分别为 ${row['cost_usd']:.2f} 和 ${medium['cost_usd']:.2f}。"
        else:
            detail += f"{row['votes']:,} 票。"
            if key == "arena_webdev":
                labels = {"webdev-html": "HTML", "webdev-react": "React"}
                detail += "".join(f"{labels[k]} 第 {v['rank']}。" for k, v in row["subsets"].items())
        update(label, detail, tree)
    checks = {r["source"]: r for r in tracker}
    for key in ("Artificial Analysis", "LiveBench", "Scale SEAL", "Vals AI"):
        checks[key]["checked_at"] = DAY
    checks["Epoch AI"]["status"] = "已测"
    e, v, t = epoch["GPT-6.3 Astra"], vending["GPT-6.3 Astra"], terminal["GPT-6.3 Astra"]
    update("Epoch AI", f"ECI 为 {e['eci']:.2f}，90% 可信区间为 {e['eci_ci_low']:.2f} 至 {e['eci_ci_high']:.2f}，与 Opus 5.6 重叠。", url("epoch"))
    update("Vending-Bench 3", f"两名代理经营一年，max 六次模拟的平均期末企业价值为 ${v['business_usd']:,.2f}，标准误 ${v['se_usd']:,}。单次运行费用 ${v['cost_per_run_usd']:.2f}。", url("vending"))
    update("Terminal-Bench", f"4.1 原榜 Codex + max 第 {t['rank']}，{t['successes']}/{t['trials']} 次通过，{t['score']}% ±{t['ci95']} 个百分点。", url("tbench"))
    update("ToneBench", "12-26 版 medium 和 max 的英文脚本得分分别为 85.26 和 85.62。", url("tonejson"))
    update("OpenRouter", f"截至 {boards['openrouter']['source_updated_at'][5:]} 的周用量前十未见该型号。", url("or"))
    update("AA 编程代理指数", "Codex 五档均有实测。high 和 xhigh 得分接近，平均每任务费用分别为 $2.15 和 $3.35。", url("aaagents"))
    write(HERE / "flagship-compare.json", doc)


def main(directory):
    snapshot.RAW = directory
    for key in snapshot.SOURCES:
        raw(key)
    aa = snapshot.aa_snapshot()
    snapshot.market(aa, arena_dates=ARENA_DATES, extra_models=["Ling 3.3 Flash"])
    boards = {b["id"]: b for b in snapshot.OLD["boards"]}
    scale = boards["scale"]
    total = scale["checked_tabs"][0]["total"]
    scale["selection"] = f"来源 {total} 项，选录 {len(scale['rows'])} 项。保留来源并列名次、95% 区间及逐行标注的档位和框架。"
    boards["arena_webdev"]["cost_basis"] = "本期 WebDev 数据文件没有费用列，未借用其他榜单的任务费用。"
    write(HERE / "market-snapshot.json", snapshot.OLD)
    ids = profiles()
    snapshot.effort_series(ids)
    curves = read(HERE / "effort-series.json")
    agents = coding_agents(ids)
    curves["series"].append(agents)
    write(HERE / "effort-series.json", curves)
    flagship(boards, agents, *supplemental())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
