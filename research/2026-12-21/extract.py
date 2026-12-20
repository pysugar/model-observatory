"""Replay the 2026-12-21 research from hash-checked responses. Never run during the site build."""
import csv
import hashlib
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from bs4 import BeautifulSoup
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
DAY = HERE.name
BASE = HERE.with_name("2026-12-03")
sys.path.insert(0, str(BASE))
from refresh_aa import load, read, write, reader
from build_snapshot import cross_source, scale_rows

SOURCES = read(HERE / "sources.json")
board = load(HERE.with_name("2026-10-28") / "fetch_aa_v5.py")
series = load(HERE.with_name("2026-10-28") / "fetch_aa_v5_releases.py")
arena = load(HERE.with_name("2026-10-29") / "fetch_arena.py")
OLD = read(BASE / "market-snapshot.json")
PRIOR = read(HERE.with_name("2026-12-15") / "boards.json")
SLUG = "gpt-6-3-astra"
FLASH = "deepseek-v4-1-flash"


def raw(key):
    body = (RAW / key).read_bytes()
    if hashlib.sha256(body).hexdigest() != SOURCES[key]["sha256"]:
        raise ValueError(f"Changed response: {key}")
    return body


def url(key):
    return SOURCES[key]["url"]


def aa_snapshot():
    assert "Intelligence Index v5.1" in raw("method").decode()
    assert "FrontierPhysics" in raw("domains").decode()
    old = read(BASE / "aa-v5-series.json")
    metadata = old["aa_release_series"]["releases"]
    metadata.append(read(HERE.with_name("2026-12-15") / "aa-v5-release-addendum.json")["releases"][0])
    for slug, name, short, vendor, color, context in [
        ("gemini-helium", "Gemini Helium", "Helium", "Google", "#2867c9", 1048576),
        ("muse-ember-1-1", "Muse Ember 1.1", "Ember 1.1", "Meta", "#0284c7", 1048576),
        (FLASH, "DeepSeek V4.1 Flash 1214", "Flash 1214", "DeepSeek", "#435eb6", 1000000),
    ]:
        metadata.append(dict(releaseSlug=slug, name=name, aaReleaseName=name, shortName=short, vendor=vendor,
                             color=color, isFourFamily=vendor=="Google", isTrackedFamily=vendor!="DeepSeek",
                             isCurrent=True, releaseDate=None, contextWindowTokens=context, variants=[]))
    by_release = {r["releaseSlug"]: r for r in metadata}
    by_release["gemini-4-carbon"]["availabilityNote"] = "已开放付费 API。按 12-01 常规价，每百万 token 输入 $4，输出 $20。"
    by_release[SLUG]["availabilityNote"] = "五个固定档位有 v5.1 成绩。persistent 没有本版综合分。"
    observed = {}
    for key in SOURCES:
        if not key.startswith("aa-"):
            continue
        slug = key[3:]
        for r in reader.records(series.flight_data(raw(key).decode())):
            if r["release"]["slug"] != slug:
                continue
            if slug == FLASH:
                assert "1214" in r["name"] and r["releaseDate"] == "2026-12-14"
            if slug in by_release and by_release[slug]["releaseDate"] is None:
                by_release[slug]["releaseDate"] = r["releaseDate"]
            observed[r["id"]] = r
    leaders = [m for m in board.models(raw("aab").decode()) if m.get("intelligenceIndex") is not None
               and not (m["modelCreatorName"] == "Meta" and m["isOpenWeights"])]
    prior = read(BASE / "aa-index-v5.json")
    previous = {r["slug"]: r for r in prior["board"]["rows"]}
    labels = {**board.EVALS, "frontierphysics": "FrontierPhysics", "terminalbench-4-1": "Terminal-Bench 4.1"}
    del labels["critpt-v2-hard"], labels["terminalbench-4-0"]
    rows = []
    for m in leaders:
        r = observed[m["id"]]
        assert r["name"] == m["name"] and r["intelligenceIndex"] == m["intelligenceIndex"]
        assert r["release"]["slug"] == m["release"]["slug"]
        cost = (r.get("intelligenceIndexCostPerTask") or {}).get("cost", {}).get("total")
        assert cost == m.get("intelligenceIndexCostPerTask")
        name, effort = board.split_name(m["name"])
        if r.get("effort", {}).get("slug") == "minimal":
            name, effort = r["release"]["name"], "minimal"
        if m["isOpenWeights"]:
            effort += " · 开放权重"
        score = int(Decimal(str(m["intelligenceIndex"])).quantize(Decimal("1"), ROUND_HALF_UP))
        old_row = previous.get(r["slug"], {})
        prev = old_row.get("prev_score") if old_row.get("model") == name and old_row.get("configuration") == effort else None
        row = dict(slug=r["slug"], model=name, vendor=board.VENDORS.get(m["modelCreatorName"], m["modelCreatorName"]),
                   configuration=effort, score=score, score_exact=round(m["intelligenceIndex"], 2),
                   score_raw=m["intelligenceIndex"], prev_score=prev, change=board.change_label(score, prev),
                   cost_usd=series.r(cost, 4), output_tps=series.r(m.get("outputSpeed"), 1),
                   open_weights=m["isOpenWeights"], checked_at=DAY, source_url=url("aa-"+r["release"]["slug"]),
                   evals_source_url=url("aab"), aa_id=r["id"],
                   evals={label: series.r(m["scores"].get(k), 4) for k, label in labels.items()})
        if prev is not None and old_row.get("prev_source"):
            row["prev_source"] = old_row["prev_source"]
        rows.append(row)
    rows.sort(key=lambda r: (-r["score_raw"], r["slug"]))
    prior["board"].update(rows=[dict(id=f"r{i}", **r) for i,r in enumerate(rows, 1)], checked_at=DAY,
        version="AA 智能指数 v5.1", name="Artificial Analysis v5.1", metric="AA 智能指数 v5.1",
        short="AA 智能指数 v5.1", selection=f"总榜中有 v5.1 综合分的 {len(rows)} 个配置，Meta 仅选闭源系列。按未舍入分数排序。",
        note="含回退配置单独标明。综合分和加权任务成本均来自 v5.1。Command A+ 与 North Mini Code 的来源成本为 $0，不代表所有渠道免费。旧版分差不能解释为能力变化。")
    prior["board"]["source_url"] = url("aab")
    method = prior["methodology"]
    method.update(version="v5.1", released="2026-12-18", announcement_url=url("aachange"),
                  private_share="部分评测使用私有题，其中 FrontierPhysics 使用 54 道私有科研任务。",
                  reading=["12-18 发布 v5.1。科学项用 FrontierPhysics 替换 CritPt v2 hard，权重仍为 10%。",
                           "AutomationBench-AA v1.5 改为 100 个工作流，每题运行三次。GDP.pdf v1.1 改用代理阅读原始文件。",
                           "换题、评分和任务用量变化都会影响结果。不可把跨版本分差解读为模型进退。"])
    method["categories"][0]["evals"][1:] = [["AutomationBench-AA v1.5", 5], ["GDP.pdf v1.1", 5]]
    method["categories"][2]["evals"][1] = ["FrontierPhysics（54 道私有科研任务）", 10]
    for k in ("dropped_from_v5", "pages"):
        prior.pop(k, None)
    prior.update(checked_at=DAY, fetched_at=SOURCES["aab"]["checked_at"],
                 method="按模型配置 UUID 与发布页匹配，来源和 SHA-256 见 sources.json。",
                 pending=["GPT-6.2 Astra、GPT-6.1 Sol、Argon、Fable 5.1 和 Astra 6.3 persistent 等未见本版综合分。旧版数据保留在历史快照。"],
                 change_note=read(HERE / "notes.json")["aa"])
    write(HERE / "aa-index-v5.json", prior)

    # Reuse the historic release schema with the exact v5.1 field names in this response.
    series.EFFORT_ORDER["minimal"] = 1
    series.EVALS.update({"AutomationBench-AA": ("automationbenchPartialScore", 100),
                         "FrontierCode 2.0": ("frontiercode20", 100),
                         "FrontierPhysics": ("frontierphysics", 100), "Terminal-Bench 4.1": ("terminalBench41", 100)})
    del series.EVALS["CritPt v2 hard"], series.EVALS["Terminal-Bench 4.0"]
    series.BASE = "https://artificialanalysis.ai/models/"
    series.fetch = lambda address: raw("aa-" + address.removeprefix(series.BASE))
    series.records = reader.records
    series.EVAL_RELEASES = list(by_release)
    series.OUT = HERE / "aa-v5-series.json"
    series.main(release_metadata=metadata, request_delay=0)
    bundle = read(series.OUT)
    stamp = max(v["checked_at"] for k,v in SOURCES.items() if k.startswith("aa-"))
    bundle.update(version="v5.1", fetched_at=stamp, source="Artificial Analysis · v5.1")
    bundle["aa_effort_evals"].update(fetched_at=stamp, source=bundle["source"])
    for k in ("aa_release_series", "aa_capability_indexes"):
        bundle[k].update(version="v5.1", snapshot=DAY)
    bundle["aa_release_series"]["source_url"] = url("aab")
    bundle["aa_capability_indexes"]["source_url"] = url("domains")
    domains = old["aa_capability_indexes"]["domains"]
    for d in domains:
        d["coreEvals"] = [s.replace("CritPt v2 hard", "FrontierPhysics").replace("AutomationBench-AA", "AutomationBench-AA v1.5")
                          .replace("GDP.pdf", "GDP.pdf v1.1") for s in d["coreEvals"]]
    bundle["aa_capability_indexes"]["domains"] = domains
    lookup = {r["slug"]: r for r in rows}
    assert len(lookup) == len(rows)
    for rel in bundle["aa_release_series"]["releases"]:
        meta = by_release[rel["releaseSlug"]]
        rel.update(isTrackedFamily=meta["isTrackedFamily"], indexPrecision="decimal")
        if rel["releaseSlug"] == FLASH:
            rel["includeTaskScores"] = True
        if meta.get("availabilityNote"):
            rel["availabilityNote"] = meta["availabilityNote"]
        for v in rel["variants"]:
            row = lookup[v["slug"]]
            assert v["intelligenceIndex"] == row["score_exact"] and v["costPerTask"] == row["cost_usd"]
            v.update(intelligenceIndexRaw=row["score_raw"], intelligenceIndexRounded=row["score"], aaId=row["aa_id"])
            ev = bundle["aa_effort_evals"]["variants"][v["slug"]]
            ev.update(checked_at=DAY)
            for metric, value in row["evals"].items():
                if not metric.startswith(("AA-Omniscience", "AA-Briefcase")):
                    assert ev["metrics"][metric] == (round(value * 100, 2) if value is not None else None), (v["slug"], metric)
    for entry in bundle["aa_capability_indexes"]["entries"]:
        entry["isTrackedFamily"] = by_release[entry["releaseSlug"]]["isTrackedFamily"]
    bundle["unmeasured"].extend(u for u in old["unmeasured"] if u["releaseSlug"] not in by_release)
    write(series.OUT, bundle)
    return prior["board"]


def livebench():
    js = raw("livejs").decode()
    assert max(re.findall(r"2026\d{4}", js)) == "20261216" and "16 December 2026" in js
    categories = json.loads(raw("categories.json"))
    weights = categories.pop("_overall_weights")
    factors = {cols[0]: weights.get(key, 1) for key, cols in categories.items()}
    costs = {r["model"]: r for r in csv.DictReader(raw("cost.csv").decode().splitlines())}
    rows = []
    for r in csv.DictReader(raw("table.csv").decode().splitlines()):
        slug = r["model"]
        meta = re.search(r'"' + re.escape(slug) + r'":\{([^}]+)', js)[1]
        name, vendor = re.search(r'displayName:"([^"]+)",organization:"([^"]+)"', meta).groups()
        name = {"claude-fable-5.2": "Claude Fable 5.2", "ergo-1.0": "Amazon Ergo 1.0"}.get(slug, name)
        effort = re.search(r'effort:"([^"]+)"', meta)
        version = re.search(r'version:"([^"]+)"', meta)
        suites = {k: float(r[k]) for k in factors}
        overall = sum(suites[k] * w for k, w in factors.items()) / sum(factors.values())
        cost = None
        c = costs.get(slug)
        if c and all(c[k] and float(c["nq_" + k]) > 0 for k in factors):
            cost = round(sum(float(c[k]) for k in factors) / sum(int(c["nq_" + k]) for k in factors) / overall * 100, 3)
        rows.append(dict(model=name, vendor=vendor, slug=slug, configuration=effort[1] if effort else "原榜未注明档位",
                         model_version=version[1] if version else None, score=round(overall, 1),
                         score_exact=round(overall, 3), score_raw=overall, cost_usd=cost, coding=suites["coding"], suites=suites))
    rows.sort(key=lambda r: -r["score_raw"])
    return dict(rows=[dict(r, source_order=i) for i, r in enumerate(rows, 1)], weights=factors,
                release="2026-12-16", page_date="2026-12-16", source_updated_at=None,
                version="LiveBench 2.0 · 2026-12-16 题集（长程代理×2、编程与设计×1.5）",
                cost_basis="由 LiveBench 各项费用、题数与加权成功率复算每成功任务成本（USD），与 AA 加权成本分列。",
                selection=f"收录原表全部 {len(rows)} 项，按七项加权总分复算顺序，档位来自网页配置。",
                note="题集和页头日期均为 12-16。原表未披露各行加入日期。使用本期题集，未补入 11-06 的旧成绩。"
                     "每成功任务费用用七项总费用除以总题数和未舍入成功率。", data_url=url("table.csv"))


def arena_boards(aliases):
    revision = json.loads(raw("hf"))["sha"]
    tables, overall = {}, {}
    for key in SOURCES:
        if key.endswith(".parquet"):
            assert revision in url(key)
            cfg = key.split(".")[0]
            tables[cfg] = pq.read_table(RAW / key).to_pylist()
            overall[cfg] = {r["model_name"]: r for r in tables[cfg] if r["category"] == "overall"}
            assert {r["leaderboard_publish_date"] for r in tables[cfg] if r["category"] != "image_to_webdev"} == {"2026-12-18"}
    updated = {}
    for bid, cfg in (("arena", "text_style_control"), ("arena_webdev", "webdev"), ("arena_agent", "agent_capability")):
        table = overall[cfg]
        rows = []
        for name, r in sorted(table.items(), key=lambda item: item[1]["rank"]):
            model, effort = arena.split_name(name)
            if r["rank"] > 40 and model not in aliases:
                continue
            vendor = arena.VENDORS.get(r["organization"].lower(), r["organization"])
            row = dict(model=model, vendor=vendor, configuration=effort if effort != "default" else "未注明档位",
                       source_rank=r["rank"], cost_usd=None)
            if bid != "arena_agent":
                row.update(score=round(r["rating"], 2), score_raw=r["rating"],
                           interval=round((r["rating_upper"]-r["rating_lower"])/2, 2), votes=int(r["vote_count"]))
                if bid == "arena_webdev" and model == "GPT-6.3 Astra":
                    row["subsets"] = {s["category"]: dict(score=round(s["rating"], 2), rank=s["rank"], votes=s["vote_count"])
                                      for s in tables[cfg] if s["model_name"] == name and s["category"].startswith("webdev-")}
            else:
                ips = overall["agent"][name]
                row.update(score=round(r["index_score"], 2), score_raw=r["index_score"],
                           interval=round(r["index_score_ci_upper"]-r["index_score"], 2),
                           sessions=r["session_count"], cost_usd=series.r(ips.get("cost_per_task_p50"), 4),
                           ips=round(ips["score"], 5), ips_rank=ips["rank"], ips_sessions=int(ips["session_count"]),
                           praise=round(overall["agent_praise_complaint"][name]["score"], 5))
                if model == "GPT-6.3 Astra":
                    row["subsets"] = {s["category"]: dict(score=round(s["index_score"], 2), rank=s["rank"], sessions=s["session_count"])
                                      for s in tables[cfg] if s["model_name"] == name and s["category"] != "overall"}
                    row["signals"] = {}
                    for part, source in overall.items():
                        if part.startswith("agent_") and part != cfg and name in source:
                            s = source[name]
                            metric = "index_score" if "index_score" in s else "score"
                            row["signals"][part] = {"rank": s["rank"], metric: round(s[metric], 5)}
            rows.append(row)
        prior = {k:v for k,v in PRIOR[bid].items() if k != "rows"}
        updated[bid] = dict(prior, rows=rows, source_updated_at="2026-12-18", data_url=url(cfg + ".parquet"),
                            selection=f"数据集 {revision[:7]} · {cfg}，全表 {len(table)} 项，选录前 40 名及关注型号。")
    updated["arena"]["note"] = "风格控制榜衡量回答偏好。区间重叠时，名次高低不足以说明显著差异。"
    updated["arena_webdev"]["version"] = "WebDev · Overall"
    updated["arena_agent"]["note"] = "按 agent_capability 指数排序。IPS 与费用中位数取自同日 agent 表，会话数各自列示。"
    return updated


def scale():
    checks, manual = [], {}
    for i, key in enumerate(("scale", "hss", "multichallenge", "rli", "swe_full", "swe_hard")):
        source = f"scale{i}"
        page = raw(source).decode()
        visible = [n.get_text(strip=True) for n in BeautifulSoup(page, "html.parser").select("[data-model-name]")]
        data = board.flight_data(page)
        for m in re.finditer(r'"entries":(?=\[\{"model":)', data):
            entries = json.JSONDecoder().raw_decode(data[m.end():])[0]
            if visible and [r["model"] for r in entries] == visible:
                break
        else:
            raise ValueError(f"Scale tab mismatch: {key}")
        hits = sum(bool(re.search(r"(?i)gpt.?6[._-]3", r["model"])) for r in entries)
        checks.append(dict(url=url(source), total=len(entries), matches=hits))
        columns = ("model", "version", "rank", "score", "confidenceInterval_upper", "calibrationError", "company")
        manual[key] = dict(source_url=url(source), checked_at=DAY, source_updated_at=None, sha256=SOURCES[source]["sha256"],
                           page_total=len(entries), rows=[{c:r.get(c) for c in columns} for r in entries])
    for i,key in enumerate(("hss", "scale", "swe_full", "swe_hard", "rli", "multichallenge")):
        top = manual[key]["rows"][:4]
        hl = dict(source_url=manual[key]["source_url"], checked_at=DAY, source_ranks=[r["rank"] for r in top])
        for j,r in enumerate(top,1):
            ci = r["confidenceInterval_upper"]
            score = f"{r['score']:.2f} ±{ci:.2f}" if ci else f"{r['score']:.2f}%"
            hl[f"top{j}"] = r["model"].replace(" (one-pass-agent)", "") + f" ({score})"
        OLD["scale_highlight_updates"][str(i)] = hl
    write(HERE / "manual-boards.json", manual)
    return dict(checked_tabs=checks, rows=scale_rows(manual["scale"]))


def usage():
    prior = load(HERE.with_name("2026-11-21") / "refresh_boards.py")
    prior.VENDORS.update({"tencent": "Tencent", "typesafe": "TypeSafe", "z-ai": "Z.AI"})
    prior.reader.fetch = lambda address: raw("or")
    result = prior.openrouter()
    day = result["usage_through"]
    for row in result["rows"]:
        row.update(cost_usd=None, byok_capped=row["model"].endswith(" *"),
                   configuration="免费路由" if "(free)" in row["model"] else "平台全部已统计档位")
    return dict(rows=result["rows"], source_updated_at=day, version=f"Text · 截至 {day} 的滚动 7 天")


def market(aa):
    cols = OLD["cross_source"]["columns"]
    next(c for c in cols if c["id"] == "arena_agent").update(label="Agent Arena", unit="Index")
    next(c for c in cols if c["id"] == "aa5").update(label="AA v5.1")
    aliases = {"MiMo V2.6 Pro": ["MiMo-V2.6-Pro"], "Tencent Hy4": ["Hy4"], "Qwen4-Max": ["Qwen4 Max"],
               "Amazon Ergo 1.0": ["Amazon Ergo", "Ergo"], "Muse Wonder": ["Muse Wonder 1.0"],
               "Muse Ember": ["Muse Ember 1.0"], "Hy4 flash": ["Hy4 Flash", "Tencent Hy4 Flash"],
               "DeepSeek V4.1 Flash 1017": ["DeepSeek-V4.1-Flash-20261017"],
               "DeepSeek V4.1 Flash 1214": ["DeepSeek-V4.1-Flash-20261214"], "MiniMax-M4": ["MiniMax M4"]}
    names = [m["model"] for m in OLD["cross_source"]["models"]] + [
        "GPT-6.3 Astra", "DeepSeek V4.1 Flash 1214", "Gemini Helium", "Muse Ember 1.1", "MiniMax-M4"]
    focus = [(n, [n, *aliases.get(n, [])]) for n in names]
    opened = {m["model"] for m in OLD["cross_source"]["models"] if m["open_weights"]} | {"DeepSeek V4.1 Flash 1214"}
    updates = arena_boards({a for _, group in focus for a in group})
    updates.update(livebench=livebench(), scale=scale(), openrouter=usage())
    boards = {b["id"]: b for b in OLD["boards"]}
    for key, patch in updates.items():
        patch["checked_at"] = DAY
        for i,r in enumerate(patch["rows"], 1):
            r["id"] = f"r{i}"
        boards[key].update(patch)
    OLD["cross_source"] = cross_source(cols, focus, opened, {**boards, "aa5":aa})
    OLD["reviewed_at"] = OLD["boards_checked_at"] = DAY
    OLD["changes"] = []
    next(h for h in OLD["highlights"] if h["board_id"] == "arena")["caption"] = "Text Arena · max · 12-18"
    notes = read(HERE / "notes.json")
    for vendor in OLD["vendor_updates"]:
        vendor.update(notes["vendors"][vendor["vendor"]])
        assert set(vendor["slugs"]) <= {r["slug"] for r in aa["rows"]}
    write(HERE / "market-snapshot.json", OLD)


if __name__ == "__main__":
    RAW = Path(sys.argv[1])
    for key in SOURCES:
        raw(key)
    market(aa_snapshot())
