"""Rebuild the dated selections from verified public responses, outside the site build."""

import csv
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

from bs4 import BeautifulSoup
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
BASE = HERE.with_name("2026-12-03")
SOURCES = json.loads((HERE / "sources.json").read_text())
MODEL = "GPT-6.3 Astra"
SLUG = "gpt-6-3-astra"
snapshot = json.loads((BASE / "market-snapshot.json").read_text())
boards = {b["id"]: b for b in snapshot["boards"]}
aa = runpy.run_path(str(HERE.with_name("2026-10-28") / "fetch_aa_v5.py"))


def raw(key):
    blob = (RAW / key).read_bytes()
    if hashlib.sha256(blob).hexdigest() != SOURCES[key]["sha256"]:
        raise ValueError(f"Response changed since this check: {key}")
    return blob


def write(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def astra():
    series = runpy.run_path(str(HERE.with_name("2026-10-28") / "fetch_aa_v5_releases.py"))
    records = runpy.run_path(str(HERE.with_name("2026-11-19") / "refresh_aa.py"))["records"]
    series["EVALS"]["Terminal-Bench 4.1"] = ("terminalBench41", 100)
    del series["EVALS"]["Terminal-Bench 4.0"]
    assert "v5.0.2" in raw("method").decode()
    leaderboard = {r["id"]: r for r in aa["models"](raw("aab").decode()) if r["release"]["slug"] == SLUG}
    labels = {**aa["EVALS"], "terminalbench-4-1": "Terminal-Bench 4.1"}
    del labels["terminalbench-4-0"]
    current = [r for r in records(aa["flight_data"](raw("model").decode())) if r["release"]["slug"] == SLUG]
    assert len(current) == len(leaderboard) == 6
    variants = []
    for r in sorted(current, key=lambda x: x["effort"]["level"]):
        board = leaderboard[r["id"]]
        effort = r["effort"]["slug"]
        assert r["name"] == board["name"] and board["intelligenceIndex"] == r["intelligenceIndex"]
        assert r["intelligenceIndexCostPerTask"]["cost"]["total"] == board["intelligenceIndexCostPerTask"]
        v = series["variant"](r, {})
        assert v["effort"] == effort or effort == "persistent"
        if effort == "persistent":
            v.pop("effortOrder")
        v.update(effort=effort, intelligenceIndexRaw=r["intelligenceIndex"], evals=series["eval_metrics"](r),
                 boardEvals={label: round(board["scores"][key], 4) for key, label in labels.items()})
        variants.append(v)
    rel = json.loads((HERE.with_name("2026-12-14") / "aa-v5-release-addendum.json").read_text())["releases"][0]
    assert variants[-1]["effort"] == "persistent"
    rel.update(availabilityNote="12-15 核对 AA 原始小数及九项评测。医疗行业指数仅 max 有值。persistent 单列。",
               variants=variants[:-1], excluded=variants[-1:])
    write("aa-v5-release-addendum.json", dict(checked_at=HERE.name, source_url=SOURCES["model"]["url"],
                                             leaderboard_url=SOURCES["aab"]["url"], releases=[rel]))


def livebench():
    js = raw("livejs").decode()
    assert max(re.findall(r"2026\d{4}", js)) == "20261106" and "11 November 2026" in js
    categories = json.loads(raw("categories.json"))
    weights = categories.pop("_overall_weights")
    factors = {cols[0]: weights.get(key, 1) for key, cols in categories.items()}
    costs = {r["model"]: r for r in csv.DictReader(raw("cost.csv").decode().splitlines())}
    names = {r["slug"]: (r["model"], r["vendor"]) for r in json.loads((BASE / "livebench.json").read_text())["rows"]}
    rows = []
    for r in csv.DictReader(raw("table.csv").decode().splitlines()):
        slug = r["model"]
        suites = {k: float(r[k]) for k in factors}
        overall = sum(suites[k] * w for k, w in factors.items()) / sum(factors.values())
        meta = re.search(r'"' + re.escape(slug) + r'":\{([^}]+)', js)
        if slug in names:
            name, vendor = names[slug]
        else:
            name, vendor = re.search(r'displayName:"([^"]+)",organization:"([^"]+)"', meta[1]).groups()
        effort = re.search(r'effort:"([^"]+)"', meta[1]) if meta else None
        cost = None
        if slug in costs:
            c = costs[slug]
            measured = [k for k in factors if c[k] and float(c["nq_" + k]) > 0]
            if measured:
                cost = round(sum(float(c[k]) for k in measured) / sum(int(c["nq_" + k]) for k in measured) / overall * 100, 3)
        version = re.search(r'version:"([^"]+)"', meta[1]) if meta else None
        rows.append(dict(model=name, vendor=vendor, slug=slug, configuration=effort[1] if effort else "原榜未注明档位",
                         model_version=version[1] if version else None,
                         score=round(overall, 1), score_exact=round(overall, 3), cost_usd=cost,
                         coding=suites["coding"], suites=suites))
    rows.sort(key=lambda r: -r["score_exact"])
    selected = [dict(r, source_order=i) for i, r in enumerate(rows, 1) if r["vendor"]]
    assert selected[1]["model"] == MODEL and selected[1]["configuration"] == "max"
    for stamp in ("1017", "1214"):
        flash = next(r for r in selected if r["slug"] == "deepseek-v4.1-flash-" + stamp)
        assert flash["model_version"] == stamp and flash["configuration"] == "max"
    return dict(rows=selected, weights=factors, release="2026-11-06", page_date="2026-11-11",
                new_open_models=["DeepSeek V4.1 Flash 1214"],
                source_updated_at=None, source_url="https://livebench.ai/",
                selection=f"原表 {len(rows)} 项，选录 {len(selected)} 款。按七项加权总分复算原表顺序，档位来自官方网页配置。",
                note="11-06 为题集日期，页头仍写 11-11。12-15 读取的 CSV 已含新型号，逐行上榜日期未披露。"
                     "费用为七项总费用除以题数与未取整的综合成功率。",
                data_url=SOURCES["table.csv"]["url"])


def arena():
    helpers = runpy.run_path(str(HERE.with_name("2026-10-29") / "fetch_arena.py"))
    tables = {}
    for file in SOURCES:
        if file.endswith(".parquet"):
            raw(file)
            tables[file.split(".")[0]] = pq.read_table(RAW / file).to_pylist()

    def overall(cfg):
        return {r["model_name"]: r for r in tables[cfg] if r["category"] == "overall"}

    for cfg in ("text", "text_style_control", "text_factuality"):
        assert not any("6.3 Astra" in r["model_name"] for r in tables[cfg])
    revision = json.loads(raw("hf"))["sha"]
    changes = {}
    for key, cfg in (("arena", "text_style_control"), ("arena_webdev", "webdev"), ("arena_agent", "agent_capability")):
        table = overall(cfg)
        dates = {r["leaderboard_publish_date"] for r in table.values()}
        assert len(dates) == 1 and revision in SOURCES[cfg + ".parquet"]["url"]
        date = dates.pop()
        old = {r["model"] for r in boards[key]["rows"]}
        if key == "arena":
            for row in boards[key]["rows"]:
                src = next(r for r in table.values() if r["rank"] == row["source_rank"])
                assert (round(src["rating"], 1), src["vote_count"]) == (row["score"], row["votes"])
            changes[key] = dict(version="Text Arena · Overall · Style Control")
        else:
            rows = []
            for name, r in sorted(table.items(), key=lambda item: item[1]["rank"]):
                model, effort = helpers["split_name"](name)
                if r["rank"] > 40 and model not in old:
                    continue
                vendor = helpers["VENDORS"].get(r["organization"].lower(), r["organization"])
                row = dict(model=model, vendor=vendor, configuration=effort if effort != "default" else "未注明档位",
                           source_rank=r["rank"], cost_usd=None)
                if key == "arena_webdev":
                    row.update(score=round(r["rating"], 2), interval=round((r["rating_upper"]-r["rating_lower"])/2, 2),
                               votes=r["vote_count"])
                    if model == MODEL:
                        row["subsets"] = {s["category"]: dict(score=round(s["rating"], 2), rank=s["rank"], votes=s["vote_count"])
                                          for s in tables[cfg] if s["model_name"] == name and s["category"].startswith("webdev-")}
                else:
                    ips = overall("agent")[name]
                    assert ips["leaderboard_publish_date"] == date
                    cost = ips.get("cost_per_task_p50")
                    row.update(score=round(r["index_score"], 2), interval=round(r["index_score_ci_upper"]-r["index_score"], 2),
                               sessions=r["session_count"], cost_usd=round(cost, 4) if cost is not None else None,
                               ips=round(ips["score"], 5), ips_rank=ips["rank"], ips_sessions=int(ips["session_count"]),
                               praise=round(overall("agent_praise_complaint")[name]["score"], 5))
                    if model == MODEL:
                        row["subsets"] = {s["category"]: dict(score=round(s["index_score"], 2), rank=s["rank"], sessions=s["session_count"])
                                          for s in tables[cfg] if s["model_name"] == name and s["category"] != "overall"}
                        row["signals"] = {}
                        for part in tables:
                            if part.startswith("agent_") and part != cfg and name in overall(part):
                                s = overall(part)[name]
                                assert s["leaderboard_publish_date"] == date
                                metric = "index_score" if "index_score" in s else "score"
                                row["signals"][part] = {"rank": s["rank"], metric: round(s[metric], 5)}
                rows.append(row)
            changes[key] = dict(rows=rows)
        changes[key].update(source_updated_at=date, data_url=SOURCES[cfg + ".parquet"]["url"],
                            selection=f"数据集 {revision[:7]} · {cfg}，全表 {len(table)} 项，选录前 40 名及关注型号。")
    changes["arena_webdev"].update(source_url="https://arena.ai/leaderboard/code/webdev")
    changes["arena_agent"].update(metric="Agent Arena Index", unit="分", fixed_precision=False, precision=0,
        version="Agent Arena · Overall · Capability", extra_key="sessions", extra_label="会话", extra_unit="场",
        cost_label="任务费用中位数", cost_basis="同日 agent 数据表的 Cost/Task P50。未公布的费用留空。",
        note="按网页对应的 agent_capability 指数排序。12-12 的网页共 77 个模型，公开数据集 76 项。"
             "旧版 IPS 信号另列，样本范围与单位不同，不能用两期分差衡量进步。")
    return changes


def scale():
    checks = []
    for i in range(6):
        page = raw(f"scale{i}").decode()
        visible = [n.get_text(strip=True) for n in BeautifulSoup(page, "html.parser").select("[data-model-name]")]
        data = aa["flight_data"](page)
        for match in re.finditer(r'"entries":(?=\[\{"model":)', data):
            entries = json.JSONDecoder().raw_decode(data[match.end():])[0]
            if visible and [r["model"] for r in entries] == visible:
                break
        else:
            raise ValueError("Scale tab does not match its displayed entries")
        assert not re.search(r"(?i)gpt.?6[._-]3", json.dumps(entries))
        if not i:
            old = json.loads((BASE / "manual-boards.json").read_text())["scale"]["rows"]
            assert len(old) == len(entries) and all(all(r.get(k) == v for k, v in s.items()) for r, s in zip(entries, old))
        checks.append(dict(url=SOURCES[f"scale{i}"]["url"], total=len(entries), matches=0))
    return dict(checked_tabs=checks)


def writing():
    doc = json.loads(raw("tonejson"))
    current = [r for r in doc["models"] if r["ranking_status"] == "current_10_task_rank" and r["current_complete"]]
    scores = [r["overall"] for r in current]
    points = []
    for row in current:
        if row["display"].startswith(MODEL + " ("):
            assert row["n_runs"] == 5 and len(doc["tasks"]) == 10
            points.append(dict(effort=row["slug"].removeprefix(SLUG + "-"), score=row["overall"],
                               cost=row["cost_usd"], time=row["avg_latency_s"], elo=row["elo"],
                               eloCI=row["elo_ci"], rank=row["rank"], metrics=row["metric_averages"]))
    assert {p["effort"] for p in points} == {"medium", "max"}
    return dict(modelId="gpt-6.3-astra", generatedAt=doc["generated_at"], checkedAt=HERE.name,
                url=SOURCES["tonejson"]["url"], spread=round(max(scores) - min(scores), 2), points=points)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: extract.py DIRECTORY_OF_ARCHIVED_RESPONSES")
    RAW = Path(sys.argv[1])
    for key in SOURCES:
        raw(key)
    astra()
    write("writing.json", writing())
    updates = dict(**arena(), livebench=livebench(), scale=scale())
    for b in updates.values():
        b.update(checked_at=HERE.name)
        for i, row in enumerate(b.get("rows", []), 1):
            row.update(id=f"r{i}")
    write("boards.json", updates)
