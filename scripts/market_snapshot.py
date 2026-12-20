"""Join the dated market snapshot without rewriting historical benchmark runs."""


CATALOG_NAMES = {
    "GPT-6 Astra": "GPT 6 Astra", "GPT-6.1 Sol": "GPT 6.1 Sol",
    "GPT-6 Luna": "GPT 6 Luna", "GPT-6 Sol": "GPT 6 Sol",
    "GPT-5.6 Sol": "GPT 5.6 Sol",
}


def merge_aa_v5(snapshot, v5):
    """Show AA v5 first; the frozen v4.3.2 board follows with only its tab label changed."""
    board = {**v5["board"], "methodology": v5["methodology"], "pending": v5["pending"]}
    boards = [b for b in snapshot["boards"] if b["id"] != board["id"]]
    aa_index = next(i for i, b in enumerate(boards) if b["id"] == "aa")
    boards[aa_index] = {**boards[aa_index], "short": v5["previous_board_short"]}
    boards.insert(aa_index, board)
    top = max(board["rows"], key=lambda row: row.get("score_raw", row["score"]))
    highlights = [dict(h) for h in snapshot["highlights"]]
    for item in highlights:
        if item["board_id"] == "aa":
            item.update(board_id=board["id"], row_id=top["id"],
                        caption=f'{board["version"]} · {top["configuration"]}')
    return {**snapshot, "boards": boards, "highlights": highlights,
            "changes": [v5["change_note"], *snapshot["changes"]]}


def add_aa_v5_backfill(snapshot, backfill):
    """Append dated v5 rows for still-selectable models; re-rank the board and the cross-source aa5 column."""
    boards = [dict(b) for b in snapshot["boards"]]
    board = next(b for b in boards if b["id"] == "aa5")
    known = {r["slug"] for r in board["rows"]}
    if known & {r["slug"] for r in backfill["rows"]}:
        raise ValueError("Backfill rows must not repeat a board slug")
    rows = sorted([*board["rows"], *backfill["rows"]], key=lambda r: (-r["score_raw"], r["slug"]))
    board.update(rows=[{**r, "id": f"r{i}"} for i, r in enumerate(rows, 1)],
                 selection=f'{board["selection"]} {backfill["selection"]}',
                 pending=[*board["pending"], backfill["pending"]])
    top = max(board["rows"], key=lambda row: row["score_raw"])
    highlights = [{**h, "row_id": top["id"]} if h["board_id"] == "aa5" else h for h in snapshot["highlights"]]
    cross = snapshot["cross_source"]
    models = [{**m, "cells": dict(m["cells"])} for m in cross["models"]]
    models += [dict(model=name, open_weights=False, cells={}) for name in backfill["cross_models"]]
    # Board names map to cross-source names through the cells the snapshot already matched.
    aliases = dict(backfill["cross_aliases"])
    for m in models:
        cell = m["cells"].get("aa5")
        if cell:
            row = next(r for r in rows if r["score_exact"] == cell["value"] and r["configuration"] == cell["config"])
            aliases[row["model"]] = m["model"]
    best = {}
    for row in board["rows"]:
        name = aliases.get(row["model"])
        if name and (name not in best or row["score_raw"] > best[name]["score_raw"]):
            best[name] = row
    by = {m["model"]: m for m in models}
    for m in models:
        m["cells"].pop("aa5", None)
    previous = None
    for i, (name, row) in enumerate(sorted(best.items(), key=lambda item: -item[1]["score_raw"]), 1):
        if row["score_raw"] != previous:
            rank = i
        by[name]["cells"]["aa5"] = dict(rank=rank, value=row["score_exact"], config=row["configuration"])
        previous = row["score_raw"]
    order = [c["id"] for c in cross["columns"]]
    for m in models:
        m["cells"] = {k: m["cells"][k] for k in order if k in m["cells"]}
        ranks = [c["rank"] for k, c in m["cells"].items() if k != "openrouter"]
        m["spread"] = max(ranks) - min(ranks) if len(ranks) > 1 else None
    columns = [{**c, "covered": len(best)} if c["id"] == "aa5" else c for c in cross["columns"]]
    note = cross["note"].replace(f"这 {len(cross['models'])} 款", f"这 {len(models)} 款")
    vendor_updates = []
    for item in snapshot.get("vendor_updates", []):
        patch = backfill.get("vendor_updates", {}).get(item["vendor"])
        vendor_updates.append({**item, "slugs": [*patch["slugs"], *item["slugs"]], "note": patch["note"]} if patch else item)
    return {**snapshot, "boards": boards, "highlights": highlights, "vendor_updates": vendor_updates,
            "cross_source": {**cross, "columns": columns, "models": models, "note": note}}


def apply_aa_v5_patch(snapshot, patch):
    """Update fields of existing v5 board rows from a later dated page read; scores and ranks stay as they were."""
    allowed = {"output_tps", "cost_usd", "evals", "evals_note", "evals_source_url"}
    boards = [dict(b) for b in snapshot["boards"]]
    board = next(b for b in boards if b["id"] == "aa5")
    rows = {r["slug"]: r for r in board["rows"]}
    if not set(patch["rows"]) <= set(rows):
        raise ValueError("Patch rows must already be on the v5 board")
    updated = []
    for row in board["rows"]:
        fields = patch["rows"].get(row["slug"])
        if fields:
            if not set(fields) <= allowed or ("evals" in fields and set(fields["evals"]) != set(row["evals"])):
                raise ValueError(f"Patch for {row['slug']} may only change {sorted(allowed)} with the same eval keys")
            row = {**row, **fields, "checked_at": patch["checked_at"]}
        updated.append(row)
    board["rows"] = updated
    return {**snapshot, "boards": boards}


def apply_board_refresh(snapshot, updates, aa_release):
    """Replace complete external selections and refresh only the AA configurations verified by id."""
    boards = {b["id"]: {**b, **updates.get(b["id"], {})} for b in snapshot["boards"]}
    day = aa_release["checked_at"]
    if not set(updates) <= boards.keys() or any(b["checked_at"] != day for b in updates.values()):
        raise ValueError("Unknown or inconsistently dated board update")
    aa = boards["aa5"]
    observed = {v["slug"]: v for rel in aa_release["releases"] for v in rel["variants"] + rel["excluded"]}
    if set(observed) != {r["slug"] for r in aa["rows"] if r["model"] in {m["name"] for m in aa_release["releases"]}}:
        raise ValueError("AA refresh must match every configuration of the release")
    rows = []
    for old in aa["rows"]:
        row = dict(old)
        v = observed.get(row["slug"])
        if v:
            if v["effort"] != row["configuration"].split(" · ")[0] or set(v["boardEvals"]) != set(row["evals"]):
                raise ValueError(f"AA effort or protocol mismatch: {row['slug']}")
            row.pop("evals_note", None)
            row.update(configuration=v["effort"], score=v["intelligenceIndexRounded"],
                       score_raw=v["intelligenceIndexRaw"], score_exact=v["intelligenceIndex"],
                       cost_usd=v["costPerTask"], output_tps=v["outputSpeed"], checked_at=day,
                       evals=v["boardEvals"], evals_source_url=aa_release["leaderboard_url"],
                       source_url=aa_release["source_url"])
        rows.append(row)
    rows.sort(key=lambda r: (-r["score_raw"], r["slug"]))
    aa.update(rows=[dict(r, id=f"r{i}") for i, r in enumerate(rows, 1)], refreshed_at=day,
              selection="12-03 基线，12-12 补入旧型号，12-15 仅更新 GPT-6.3 Astra。选录序号按保留精度重排。"
                        "五个固定档位进入曲线，persistent 独立列示。",
              pending=[*aa["pending"][:-1], "Claude Opus 5 和 Haiku 4.5 的整数记录仍待补充。"])
    vendors = [dict(v) for v in snapshot["vendor_updates"]]
    next(v for v in vendors if v["vendor"] == "OpenAI")["note"] = (
        "12-15 核对 Astra 6.3 五档和独立 persistent 模式。max 为 64.03 分、$6.1309/任务，"
        "xhigh 为 62.17 分、$2.7371/任务。与 6.2 的标准 API 单价相同。")
    cross = snapshot["cross_source"]
    columns = [dict(c) for c in cross["columns"]]
    models = {m["model"]: {**m, "cells": dict(m["cells"])} for m in cross["models"]}
    for name in updates["livebench"].get("new_open_models", []):
        models[name] = dict(model=name, open_weights=True, cells={})
    aliases = {"MiMo-V2.6-Pro": "MiMo V2.6 Pro", "Hy4": "Tencent Hy4", "Qwen4 Max": "Qwen4-Max",
               "Amazon Ergo": "Amazon Ergo 1.0", "Muse Wonder 1.0": "Muse Wonder",
               "DeepSeek-V4.1-Flash-20261017": "DeepSeek V4.1 Flash 1017"}
    for col in columns:
        key = col["id"]
        if key != "aa5" and "rows" not in updates.get(key, {}):
            continue
        if key == "arena_agent":
            col.update(unit="Index", label="Agent Arena")
        for m in models.values():
            m["cells"].pop(key, None)
        best = {}
        for row in boards[key]["rows"]:
            name = aliases.get(row["model"], row["model"])
            raw = row.get("score_raw", row.get("score_exact", row["score"]))
            if name in models and (name not in best or raw > best[name][0]):
                best[name] = (raw, row)
        col["covered"] = len(best)
        previous = None
        for i, (name, (raw, row)) in enumerate(sorted(best.items(), key=lambda item: -item[1][0]), 1):
            if raw != previous:
                rank = i
            models[name]["cells"][key] = dict(rank=rank, value=row["score_exact"] if key == "aa5" else row["score"],
                                               config=row["configuration"])
            previous = raw
    for m in models.values():
        ranks = [c["rank"] for k, c in m["cells"].items() if k != "openrouter"]
        m["spread"] = max(ranks) - min(ranks) if len(ranks) > 1 else None
    note = cross["note"].replace(f"这 {len(cross['models'])} 款", f"这 {len(models)} 款")
    return {**snapshot, "boards": list(boards.values()), "vendor_updates": vendors, "boards_checked_at": day,
            "cross_source": {**cross, "columns": columns, "models": list(models.values()), "note": note}}


def refresh_panorama(external, snapshot, scale_boards):
    """Refresh only observed fields; each source retains its own date and metric."""
    boards = {board["id"]: board for board in snapshot["boards"]}
    lookups = {
        key: {CATALOG_NAMES.get(row["model"], row["model"]): row for row in boards[key]["rows"]}
        for key in ("livebench", "openrouter")
    }
    scale_results = {}
    for key, label in (("scale", "HLE Diamond"), ("hss", "HSS"),
                       ("multichallenge", "MultiChallenge"), ("rli", "RLI"),
                       ("swe_full", "SWE-Bench Full"), ("swe_hard", "SWE-Bench HARD")):
        for result in scale_boards[key]["rows"]:
            model, sep, details = result["model"].partition(" (")
            configuration = (sep + details).replace(" (one-pass-agent)", "").strip()
            if not sep:
                name, _, effort = model.rpartition(" ")
                if effort in {"low", "medium", "high", "xhigh", "max"}:
                    model, configuration = name, effort + " · 未注明代理框架"
            score = f'{result["score"]:.2f}'
            if result["confidenceInterval_upper"]:
                score = f'({score} ±{result["confidenceInterval_upper"]:.2f})'
            entry = " ".join(filter(None, (label, f'#{result["rank"]}', configuration, f"{score}%")))
            scale_results.setdefault(CATALOG_NAMES.get(model, model), []).append(entry)
    for row in external["four_family_matrix"]:
        live = lookups["livebench"].get(row["model"])
        row["livebench_2"] = (
            f'Overall {live["score"]:.1f} · ${live["cost_usd"]:.3f}/成功任务'
            if live else "本次选录未收录；不代表来源未测"
        )
        row["livebench_snapshot"] = boards["livebench"].get("release", boards["livebench"]["source_updated_at"])
        row["arena"] = "Agent Code 历史快照 2026-10-14：" + row["arena"].split(" · Text")[0]
        # Text results are kept separate from historical Agent Code observations.
        text_rows = [r for r in boards["arena"]["rows"]
                     if CATALOG_NAMES.get(r["model"], r["model"]) == row["model"]]
        if text_rows:
            text = text_rows[0]
            row["arena"] = (f'Text {boards["arena"]["source_updated_at"]}：'
                            f'{text["score"]} ±{text["interval"]} Elo · {text["configuration"]}')
        elif "Agent Code" not in row["arena"].split("：", 1)[-1]:
            row["arena"] = "本次 Text 选录未收录；旧版近似 Elo 不再作为当前成绩"
        usage = lookups["openrouter"].get(row["model"])
        row["openrouter"] = (
            f'周用量 #{usage["source_rank"]} · {usage["score"]:g}T tokens · {usage["change"]}'
            if usage else "本次周用量前十选录未收录；不表示不可用或能力较低"
        )
        row["openrouter_snapshot"] = boards["openrouter"]["source_updated_at"]
        row["scale_snapshot"] = f'{scale_boards["scale"]["checked_at"]} 核验'
        row["scale_seal"] = " · ".join(scale_results.get(row["model"], [])) or "本次六张专项榜未列出该型号"
        # Old cross-board recommendations relied on stale or incomparable costs.
        row["sweet_spot"] = "先按任务与原生档位查看上方选档速查，再用同一评测的成绩与费用验证；各站指标独立参考。"
    updates = snapshot["scale_highlight_updates"]
    for index, update in updates.items():
        external["scale_highlights"][int(index)].update(update)
    for platform in external["platforms"]:
        board = boards[platform["id"]]
        platform["url"] = board["source_url"]
        platform["snapshot"] = (f'{board["version"]} · 来源更新 {board["source_updated_at"] or "未披露"}'
                                f' · 核验 {board["checked_at"]}')
        platform["focus"] = board["metric"] + "。" + board["note"]
        platform["cost_metric"] = board["cost_basis"]
    external["reviewed_at"] = snapshot["reviewed_at"]
