"""Build the offline report from immutable evidence and readable UI sources."""

from pathlib import Path
import csv
import hashlib
import json
import math
import re
import argparse
from scripts.report_claims import render_claims
from scripts.market_snapshot import merge_aa_v5, refresh_panorama

ROOT = Path(__file__).resolve().parent
RESEARCH = ROOT / "research" / "2026-10-15"
CURRENT_RESEARCH = ROOT / "research" / "2026-12-03"
# Catalog and profiles build on the December baseline. Scores come from one complete board revision.
BOARD_REFRESH = ROOT / "research" / "2026-12-27"
ADDENDA = [ROOT / "research" / day / "addendum.json" for day in
           ("2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15", "2026-12-21", "2026-12-24", BOARD_REFRESH.name)]
ADDENDUM = ADDENDA[-1]
PROFILE_ADDENDA = [ROOT / "research" / day / "model-profiles-addendum.json" for day in
                   ("2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15", "2026-12-21", "2026-12-24", BOARD_REFRESH.name)]
FLAGSHIP_COMPARE = BOARD_REFRESH / "flagship-compare.json"
COMMUNITY_RESEARCH = ROOT / "research" / "2026-11-19"
COMMUNITY_ADDENDA = [ROOT / "research" / day / "community-addendum.json" for day in ("2026-12-14", "2026-12-21", "2026-12-24")]
ORIGINAL = ROOT / "archive" / "model-capability-cost-2026-10-14.html"
NUMERIC_METRICS = {
    "Intelligence Index", "AA-Briefcase v1.1", "GDPval-AA v2.1", "AutomationBench-AA",
    "Terminal-Bench 4.0", "SciCode", "Humanity's Last Exam", "GDP.pdf", "CritPt",
    "AA-Omniscience", "AA-LCR v1.1", "Cost per Task", "Cost to Run Intelligence Index",
    "Output Speed", "Time to First Token", "Time to First Answer Token",
    "End-to-End Response Time", "Time per Task",
}


def read_json(path):
    return json.loads(path.read_text())


def number(value):
    match = re.search(r"-?\d[\d,]*(?:\.\d+)?", value)
    return float(match[0].replace(",", "")) if match else None



def bind_panorama_capabilities(multi):
    """Derive panorama prose/CSV from the same official representative as the chart."""
    cap = multi["aa_capability_indexes"]
    for row in multi["external_leaderboards"]["four_family_matrix"]:
        variants = [e for e in cap["entries"] if e["releaseSlug"] == row["aa_cap_release_slug"]]
        representatives = [e for e in variants if e["isTopVariant"]]
        if len(representatives) != 1:
            raise ValueError("Panorama requires one official II representative per release")
        entry = representatives[0]
        if entry["intelligenceIndex"] != max(v["intelligenceIndex"] for v in variants):
            raise ValueError("Panorama representative must have the highest overall II")
        scores = []
        for domain in cap["domains"]:
            value = entry["capabilities"].get(domain["key"])
            observed = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            scores.append(domain["shortLabel"] + " " + (f"{value:.2f}" if observed else "无数据（不参排）"))
        configuration = entry["effort"] + (" · " + entry["fallbackLabel"] if entry.get("fallbackLabel") else "")
        row["aa_cap_highlights"] = configuration + " · " + " · ".join(scores)
        row["aa_cap_variant_slug"] = entry["slug"]
        row["aa_cap_source_url"] = entry["sourceUrl"]


def v5_task_scores(m):
    """Task views on v5 evaluations only; v5 dropped SciCode, GDPval-AA and AA-LCR."""
    terminal = "Terminal-Bench 4.1" if "Terminal-Bench 4.1" in m else "Terminal-Bench 4.0"
    physics = "FrontierPhysics" if "FrontierPhysics" in m else "CritPt v2 hard"
    def weighted(*components):
        return (None if any(m.get(key) is None for key, _ in components) else
                round(sum(m[key] * weight for key, weight in components) / sum(w for _, w in components), 2))
    return {
        "complex": weighted(("HLE-Diamond", 1), (physics, 1)),
        "coding": weighted((terminal, 1), ("FrontierCode 2.0", 1)),
        "planning": m["AA-Briefcase v1.1"],
        "agentic": m["Terminal-Bench-Science"],
        "automation": m["AutomationBench-AA"],
        "knowledge": weighted(("GDP.pdf", 2), ("AA-Omniscience v1.1", 3)),
    }


V5_EFFORT_ORDER = {"non-reasoning": 0, "low": 2, "medium": 3, "high": 4, "xhigh": 5, "max": 6}


def add_aa_v5_releases(doc, addendum):
    """Add releases published after the frozen v5 snapshot from AA release pages.

    AA may publish only integer scores for a new release; those stay integers, are marked
    indexPrecision="integer" and never borrow decimals, capabilities or evals from older releases."""
    if addendum["checked_at"] < CURRENT_RESEARCH.name:
        raise ValueError("v5 release addendum must not predate the current research snapshot")
    series = doc["aa_release_series"]
    known = {r["releaseSlug"] for r in series["releases"]}
    evals = doc["aa_effort_evals"]
    for rel in addendum["releases"]:
        slug = rel["releaseSlug"]
        if slug in known:
            raise ValueError(f"v5 release addendum duplicates {slug}")
        raw = sorted(rel["variants"], key=lambda v: V5_EFFORT_ORDER[v["effort"]])
        precise = "leaderboard_url" in addendum
        precision = "decimal" if precise else "integer"
        top = max(raw, key=lambda v: (v["intelligenceIndex"], V5_EFFORT_ORDER[v["effort"]]))
        variants = []
        for v in raw:
            effort = v["effort"]
            vslug = slug if v is top else f"{slug}-{effort}"
            score = v["intelligenceIndex"]
            if precise:
                if (v["slug"] != vslug or v["effortOrder"] != V5_EFFORT_ORDER[effort]
                        or score != round(v["intelligenceIndexRaw"], 2) or v["evals"]["Intelligence Index"] != score):
                    raise ValueError(f"Inconsistent AA release variant: {vslug}")
                variants.append({**{k: x for k, x in v.items() if k not in ("evals", "boardEvals")},
                                 "isTopVariant": v is top, "indexPrecision": precision})
            elif not isinstance(score, int):
                raise ValueError("Release addendum scores are AA's published integers")
            else:
                variants.append({
                    "slug": vslug, "name": f"{rel['aaReleaseName']} ({effort.capitalize()})",
                    "shortName": f"{rel['aaReleaseName']} ({effort})", "effort": effort,
                    "effortOrder": V5_EFFORT_ORDER[effort], "intelligenceIndex": score,
                    "intelligenceIndexRounded": score, "indexPrecision": "integer",
                    "costPerTask": v["costPerTask"], "costBreakdown": None, "costTotalRun": None,
                    "timePerTaskSeconds": round(v["timePerTaskMinutes"] * 60, 1),
                    "timePerTaskMinutes": v["timePerTaskMinutes"], "outputTokensPerTask": v["outputTokensPerTask"],
                    "outputTokensBreakdown": None, "outputSpeed": v["outputSpeed"], "ttfaSeconds": v["ttfaSeconds"],
                    "capabilities": None, "hasFallback": False, "fallbackLabel": None,
                    "isTopVariant": v is top, "intelligenceIndexRaw": score,
                })
            if v.get("evals"):
                if set(v["evals"]) != set(evals["evals"]):
                    raise ValueError(f"{vslug} evals must list every v5 evaluation")
                evals["variants"][vslug] = {"slug": vslug, "releaseSlug": slug, "model": rel["name"],
                                            "vendor": rel["vendor"], "effort": effort,
                                            "effortOrder": V5_EFFORT_ORDER[effort],
                                            "source_url": v.get("evals_source_url", addendum["source_url"]),
                                            "metrics": v["evals"], "precision": precision,
                                            "checked_at": addendum["checked_at"]}
        costs = [v["costPerTask"] for v in variants if v["costPerTask"] is not None]
        release = {k: rel[k] for k in ("releaseSlug", "name", "aaReleaseName", "shortName", "vendor", "color",
                                        "isFourFamily", "isCurrent", "releaseDate", "contextWindowTokens",
                                        "modelCount", "strengthsGlobalRank", "isTrackedFamily", "availabilityNote")}
        release.update({"maxIntelligenceIndex": top["intelligenceIndex"], "minCostPerTask": min(costs, default=None),
                        "maxCostPerTask": max(costs, default=None), "sourceUrl": addendum["source_url"],
                        "variants": variants, "indexPrecision": precision, "addedIn": addendum["checked_at"],
                        "excludedVariants": rel.get("excluded", [])})
        series["releases"].append(release)
        for v in variants:
            doc["aa_capability_indexes"]["entries"].append({
                "slug": v["slug"], "releaseSlug": slug, "releaseName": rel["name"], "releaseShort": rel["shortName"],
                "name": f"{rel['name']} ({v['effort']})", "shortLabel": rel["shortName"] if v["isTopVariant"] else f"{rel['shortName']} ({v['effort']})",
                "variantLabel": f"{rel['shortName']} · {v['effort']}", "vendor": rel["vendor"], "color": rel["color"],
                "effort": v["effort"], "isTopVariant": v["isTopVariant"], "isFourFamily": rel["isFourFamily"],
                "isCurrent": rel["isCurrent"], "hasFallback": False, "fallbackLabel": None,
                "intelligenceIndex": v["intelligenceIndex"], "indexPrecision": precision, "costPerTask": v["costPerTask"],
                "timePerTaskMinutes": v["timePerTaskMinutes"], "outputTokensPerTask": v["outputTokensPerTask"],
                "capabilities": v["capabilities"], "strengthsGlobalRank": {}, "sourceUrl": addendum["source_url"],
                "isTrackedFamily": rel["isTrackedFamily"]})
    return doc


def build_aa_v5(doc):
    """Intelligence Index v5 data in the same shape as the v4.3.2 series; nothing is filled from v4.3.2."""
    evals = doc["aa_effort_evals"]["variants"]
    for rel in doc["aa_release_series"]["releases"]:
        for var in rel["variants"]:
            ev = evals.get(var["slug"])
            if ev:
                var["evalMetrics"] = ev["metrics"]
                var["evalSourceUrl"] = ev["source_url"]
                if rel.get("isTrackedFamily", rel["isFourFamily"]) or rel.get("includeTaskScores"):
                    var["taskScores"] = v5_task_scores(ev["metrics"])
    variants = {v["slug"] for r in doc["aa_release_series"]["releases"] for v in r["variants"]}
    if any(e["slug"] not in variants for e in doc["aa_capability_indexes"]["entries"]):
        raise ValueError("Every v5 capability entry must match a v5 release variant")
    return {
        "version": doc["version"], "fetched_at": doc["fetched_at"], "unmeasured": doc["unmeasured"],
        "aa_release_series": doc["aa_release_series"],
        "aa_capability_indexes": doc["aa_capability_indexes"],
        "aa_effort_evals": {k: doc["aa_effort_evals"][k] for k in ("fetched_at", "source", "evals", "variants")},
    }


def apply_addendum_catalog(catalog, addendum):
    """Patch and extend the catalog from a dated incremental check without rewriting older snapshots."""
    if addendum["checked_at"] < CURRENT_RESEARCH.name:
        raise ValueError("Addendum must not predate the current research snapshot")
    by_id = {m["id"]: m for m in catalog["models"]}
    for model_id, fields in addendum.get("catalog_patches", {}).items():
        if model_id not in by_id:
            raise ValueError(f"Addendum patches unknown model {model_id}")
        by_id[model_id].update(fields)
    for model in addendum["catalog_models"]:
        if model["id"] in by_id:
            raise ValueError(f"Addendum adds duplicate model {model['id']}")
        model.setdefault("added_in", addendum["checked_at"])
    catalog["models"].extend(addendum["catalog_models"])
    # Coding start and escalation notes for the Claude catalog table; newest generation first.
    catalog["claude_advice"] = addendum.get("claude_advice", []) + catalog["claude_advice"]
    catalog["sources"].extend(addendum["sources"])
    for change in addendum["changes"]:
        if not change.get("date") or not change["sources"] or not all(s["url"].startswith("https://") for s in change["sources"]):
            raise ValueError(f"Addendum change needs a date and https sources: {change['title']}")


def apply_profile_addendum(doc, addendum):
    """Add provisional profiles and dated evidence for models released after the frozen profile research."""
    known = {m["id"] for m in doc["models"]}
    tiers = list(doc["tiers"])
    for tier in addendum.get("tiers", []):
        at = next(i for i, t in enumerate(tiers) if t["id"] == tier["after"]) + 1
        tiers.insert(at, {"id": tier["id"], "label": tier["label"]})
    tier_ids = {t["id"] for t in tiers}
    for m in addendum["models"]:
        independent = m.get("livebenchSlug") and m.get("dataNote", {}).get("note") and m.get("vendorReport")
        measured = m.get("aaRelease") and m.get("dataNote", {}).get("measuredAt") == addendum["checked_at"]
        if m["id"] in known or m["tier"] not in tier_ids or not (measured or independent or m.get("provisional", {}).get("note")):
            raise ValueError(f"Profile addendum model {m['id']} needs a new id, a known tier and dated evidence")
    models = [dict(m) for m in doc["models"]]
    by_id = {m["id"]: m for m in models}
    # A later addendum may only refresh the provisional note of a model that is still provisional.
    for model_id, patch in addendum.get("model_patches", {}).items():
        if model_id not in by_id or not by_id[model_id].get("provisional") or set(patch) != {"provisional"} \
                or not patch["provisional"].get("note"):
            raise ValueError(f"Profile patch for {model_id} may only replace an existing provisional note")
        by_id[model_id].update(patch)
    models = [*models, *addendum["models"]]
    by_id = {m["id"]: m for m in models}
    # A provisional profile graduates once its AA release joins the v5 series; the placeholder note goes.
    for model_id, grad in addendum.get("graduations", {}).items():
        m = by_id.get(model_id)
        if not m or not m.get("provisional") or set(grad) != {"tier", "aaRelease", "note"} \
                or grad["tier"] not in tier_ids or not grad["aaRelease"] or not grad["note"]:
            raise ValueError(f"Graduation of {model_id} needs a provisional model, a known tier, an AA release and a note")
        since = m.pop("provisional")["since"]
        m.update({"tier": grad["tier"], "aaRelease": grad["aaRelease"],
                  "dataNote": {"since": since, "measuredAt": addendum["checked_at"], "note": grad["note"]}})
    for model_id, tier in addendum.get("tier_moves", {}).items():
        if model_id not in by_id or tier not in tier_ids or by_id[model_id].get("provisional"):
            raise ValueError(f"Tier move for {model_id} needs a known, measured model and tier")
        by_id[model_id]["tier"] = tier
    for model_id, slug in addendum.get("aa_links", {}).items():
        if model_id not in by_id or not slug or by_id[model_id].get("aaRelease") or not by_id[model_id].get("livebenchSlug"):
            raise ValueError(f"Invalid new AA identity for {model_id}")
        by_id[model_id]["aaRelease"] = slug
    for model_id, note in addendum.get("data_notes", {}).items():
        m = by_id[model_id]
        m["dataNote"] = {**m["dataNote"], "updatedAt": addendum["checked_at"], "note": note}
    retired = set(addendum.get("supersedes", []))
    if not retired <= {e["id"] for e in doc["evidence"]}:
        raise ValueError("Cannot supersede unknown profile evidence")
    return {**doc, "tiers": tiers, "models": models, "method": addendum.get("method", doc["method"]),
            "evidence": [e for e in doc["evidence"] if e["id"] not in retired] + addendum["evidence"],
            "addenda": [*doc.get("addenda", []), {"checkedAt": addendum["checked_at"], "scope": addendum["scope"]}]}


def check_model_profiles(doc, catalog, multi, extra_releases=()):
    """The profile tab joins catalog, AA releases and guidance by id; every link must resolve."""
    catalog_ids = {m["id"] for m in catalog["models"]}
    releases = {r["releaseSlug"] for r in multi["aa_release_series"]["releases"]} | set(extra_releases)
    guidance = {m["modelId"] for m in read_json(ROOT / "research/2026-10-20/task-effort-guidance.json")["models"]}
    profile_ids = [m["id"] for m in doc["models"]]
    if len(set(profile_ids)) != len(profile_ids) or not set(profile_ids) <= catalog_ids:
        raise ValueError("Profile models must be unique catalog ids")
    tasks = {t["id"] for t in doc["taskAxis"]}
    for m in doc["models"]:
        if m["aaRelease"] and m["aaRelease"] not in releases:
            raise ValueError(f"Unknown AA release {m['aaRelease']}")
        if not m.get("line"):
            raise ValueError(f"Profile model {m['id']} needs a product line")
        if m["guidanceId"] and m["guidanceId"] not in guidance:
            raise ValueError(f"Unknown guidance id {m['guidanceId']}")
    if len({s["key"] for s in doc["effortSeries"]}) != len(doc["effortSeries"]):
        raise ValueError("Effort series keys must be unique")
    for s in doc["effortSeries"]:
        if s["task"] not in tasks or not set(s["models"]) <= set(profile_ids) or not s["url"].startswith("https://") \
                or not (s["spread"] > 0 and s["tol"] > 0):
            raise ValueError(f"Effort series {s['key']} needs known models, a known task, a source and a positive spread")
        for mid, points in s["models"].items():
            if not points or len({p["effort"] for p in points}) != len(points):
                raise ValueError(f"Expected distinct measured efforts in {s['key']} for {mid}")
            if s["key"] == "coding-agent-v2.1":
                if not points[0].get("harness") or len({p.get("harness") for p in points}) != 1:
                    raise ValueError(f"Coding agent curve for {mid} must use a single harness")
                for p in points:
                    scores = p["components"]
                    if set(scores) != {"FrontierCode 2.0", "Terminal-Bench v4", "SWE-Atlas-QnA"} or not math.isclose(
                            sum(scores.values()) / 3, p["score"], abs_tol=0.0001):
                        raise ValueError(f"Invalid coding agent components for {mid} {p['effort']}")
    for ev in doc["evidence"]:
        if not set(ev["modelIds"]) <= set(profile_ids) or not set(ev["tasks"]) <= tasks | {"all"}:
            raise ValueError(f"Evidence {ev['id']} points at unknown model or task")
        if not ev.get("url", "").startswith("https://") or not ev.get("checkedAt"):
            raise ValueError(f"Evidence {ev['id']} needs a source URL and check date")


def check_community(doc, profiles_doc):
    """Community voices are text-only; each needs known models/tasks and at least one https source."""
    ids = {m["id"] for m in profiles_doc["models"]}
    tasks = {t["id"] for t in profiles_doc["taskAxis"]} | {"all"}
    for item in doc["items"]:
        if not set(item["modelIds"]) <= ids or not set(item["tasks"]) <= tasks:
            raise ValueError(f"Community item {item['id']} points at unknown model or task")
        if not item["sources"] or not all(s["url"].startswith("https://") for s in item["sources"]):
            raise ValueError(f"Community item {item['id']} needs https sources")
    for sc in doc.get("maxEffortScenarios", []):
        if not sc["sources"] or not all(s["url"].startswith("https://") for s in sc["sources"]):
            raise ValueError(f"Scenario {sc['id']} needs https sources")
        if sc.get("measure") not in (None, "overthink", "regress", "ttfa"):
            raise ValueError(f"Scenario {sc['id']} has an unknown measure")
    tiers = ["low", "medium", "high", "xhigh", "max"]
    for ph in doc.get("workPhases", []):
        if ph["tier"] not in tiers or not all(t in tiers for t in ph["range"]) or not ph["sources"]:
            raise ValueError(f"Work phase {ph['id']} needs a valid tier, range and sources")


def build_flagship(doc, market, catalog, profiles_doc):
    """Resolve the three-lab comparison: board references become dated values with their own source."""
    board = next(b for b in market["boards"] if b["id"] == "aa5")
    rows = {r["slug"]: r for r in board["rows"]}
    names = {m["id"]: m for m in catalog["models"]}
    model_ids = [m["id"] for m in doc["models"]]
    if not set(model_ids) <= set(names):
        raise ValueError("Flagship models must be catalog ids")
    views = []
    for view in doc["views"]:
        metrics = []
        for metric in view["metrics"]:
            if set(metric["values"]) != set(model_ids):
                raise ValueError(f"Flagship metric {metric['id']} must list every model (null when not shown)")
            values = {}
            for model_id, ref in metric["values"].items():
                if ref is None:
                    values[model_id] = None
                    continue
                if "aa5" in ref:
                    row = rows[ref["aa5"]]
                    raw = row["score_exact"] if "eval" not in ref else row["evals"].get(ref["eval"])
                    url = (row.get("evals_source_url") if "eval" in ref else None) or row.get("source_url") or board["source_url"]
                    value = {"score": None if raw is None else (raw if "eval" not in ref else round(raw * 100, 2)),
                             "cost": row["cost_usd"] if "eval" not in ref else None, "config": row["configuration"],
                             "url": url, "checked_at": row.get("checked_at", board["checked_at"]),
                             "flag": "整数" if "整数分" in row["configuration"] else None}
                else:
                    value = {"score": ref["score"], "cost": ref.get("cost"), "config": ref.get("config"),
                             "url": ref.get("url", view.get("url")), "checked_at": ref.get("checked_at", view.get("checked_at")),
                             "flag": ref.get("flag")}
                if value["score"] is None or not str(value["url"]).startswith("https://") or not value["checked_at"]:
                    raise ValueError(f"Flagship value {metric['id']}/{model_id} needs a score, https source and date")
                values[model_id] = value
            metrics.append({**metric, "values": values})
        views.append({**view, "metrics": metrics})
    for row in doc["tracker"]["rows"]:
        if not row["url"].startswith("https://") or not row["checked_at"]:
            raise ValueError(f"Tracker row {row['source']} needs an https source and date")
    models = [{**m, "name": names[m["id"]]["name"], "color": names[m["id"]]["color"],
               "input": names[m["id"]]["input"], "output": names[m["id"]]["output"]} for m in doc["models"]]
    return {**doc, "models": models, "views": views}


def build(output_dir=ROOT):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    original = ORIGINAL.read_text()
    base = json.loads(re.search(r'<script id="dataset" type="application/json">(.*?)</script>', original, re.S)[1])
    methods = json.loads(re.search(r'<script id="method-data" type="application/json">(.*?)</script>', original, re.S)[1])
    if isinstance(methods.get("general"), str):
        methods["general"] = methods["general"].replace(" or GEO outcomes", "")
    rows = base["rows"]
    catalog = read_json(ROOT / "report-content.json")
    supplement = read_json(CURRENT_RESEARCH / "catalog-supplement.json")
    catalog["models"].extend(supplement["models"])
    catalog["sources"].extend(supplement["sources"])
    addenda = [read_json(path) for path in ADDENDA]
    if [a["checked_at"] for a in addenda] != sorted({a["checked_at"] for a in addenda}):
        raise ValueError("Addenda must be listed oldest first with distinct dates")
    for addendum in addenda:
        apply_addendum_catalog(catalog, addendum)
    model_names = [m["name"] for m in catalog["models"]]
    profiles = []
    for path in sorted(RESEARCH.glob("aa-pair-*.json")):
        evidence = read_json(path)
        table = evidence["tables"][0]
        for column in (1, 2):
            header = table[0][column]
            canonical_header = header.replace("GPT-", "GPT ")
            name = next(m for m in model_names if m in canonical_header)
            effort = "max" if "(Max" in header else "high" if "(High" in header else "unspecified"
            metrics = {row[0]: row[column] for row in table[1:] if len(row) > column}
            profile = {
                "model": name, "effort": effort, "source_label": header,
                "snapshot": "2026-10-15", "version": "4.3.2", "source_url": evidence["url"],
                "metrics": {key: number(value) for key, value in metrics.items() if key in NUMERIC_METRICS},
                "raw_metrics": metrics,
                "fallback": "Default Fallback" in header,
            }
            profiles.append(profile)
            existing = next((r for r in rows if r["benchmark"] == "general" and r["model"] == name and r["effort"] == effort), None)
            if existing:
                assert existing["score"] == profile["metrics"]["Intelligence Index"]
                assert existing["cost_usd"] == profile["metrics"]["Cost to Run Intelligence Index"]
            else:
                explicit = effort != "unspecified"
                rows.append({
                    "benchmark": "general", "model": name, "effort": effort,
                    "version": "4.3.2", "snapshot": "2026-10-15",
                    "score": profile["metrics"]["Intelligence Index"],
                    "cost_usd": profile["metrics"]["Cost to Run Intelligence Index"],
                    "weighted_cost_per_task_usd": profile["metrics"]["Cost per Task"],
                    "score_name": "AA Intelligence Index", "n": None,
                    "source_url": evidence["url"],
                    "cost_basis": "AA 整套指数估算 USD，不含重复测试；加权单任务费用为独立字段。",
                    "fallback": "Default Fallback（比例未披露）" if profile["fallback"] else "页面未标回退",
                    "notes": "同版 v4.3.2，10 月 15 日补充。公开取整值，不证明统计显著优胜。" + ("来源没有明确 effort，按未注明配置保留。" if not explicit else ""),
                    "variant": "standard_effort" if explicit else "unspecified",
                    "frontier_eligible": explicit, "connect": explicit, "plot": True,
                })

    tone_path = RESEARCH / "tonebench-leaderboard.json"
    tone = read_json(tone_path)
    tone_hash = hashlib.sha256(tone_path.read_bytes()).hexdigest()
    original_tone = read_json(ROOT / "九模型图表数据与来源" / "tonebench.json")
    assert tone_hash == original_tone["source_sha256"]
    additions = {
        "claude-fable-5-1": "Claude Fable 5.1",
        "gemini-4-argon": "Gemini 4 Argon",
        "gemini-3.8-flash": "Gemini 3.8 Flash",
        "gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite",
    }
    for source in tone["models"]:
        provenance = source["provenance"]
        if provenance["model_id"] not in additions:
            continue
        explicit = bool(provenance["reasoning_effort"])
        reported = provenance["reasoning_effort"] or provenance["thinking"]
        mismatch = reported == "no thinking"
        effort = reported.replace(" thinking", "") if not mismatch else "unverified"
        row = {
            "benchmark": "writing", "model": additions[provenance["model_id"]],
            "model_id": provenance["model_id"], "display": source["display"],
            "effort": effort, "source_effort_label": reported, "effort_explicit": explicit,
            "variant": "unverified" if mismatch else "standard_effort" if explicit else "provider_default",
            "score": source["overall"], "cost_usd": source["cost_usd"],
            "time_s": source["avg_latency_s"], "overall_std": source["overall_std"],
            "n": len(source["tasks"]) * source["n_runs"], "tasks_n": len(source["tasks"]),
            "drafts_per_task": source["n_runs"], "snapshot": tone["generated_at"],
            "version": tone["provenance"]["judge_rev"] + " / " + tone["provenance"]["generation_rev"],
            "score_name": "Writing Score (0–100)",
            "source_url": "https://benchmark.towardsai.com/data/leaderboard.json",
            "scorecard_url": "https://benchmark.towardsai.com/models/" + source["slug"] + ".html",
            "provider_route": provenance["provider"], "generation_first_run": provenance["first_run"],
            "generation_last_run": provenance["last_run"], "time_includes_retries": True,
            "cost_includes_all_retries": None,
            "cost_basis": "含思考输出与固定 prompt 的每篇 API 等价费用；完整失败重试费用覆盖未确认。",
            "notes": "10 个英文 AI 教育脚本 brief × 5 稿，不能外推为中文写作排名。" +
                     ("来源标为 no thinking，但官方仅支持 low/medium/high；实际请求设置待核验。" if mismatch else ""),
            "connect": explicit, "frontier_eligible": explicit, "plot": True,
        }
        assert row["n"] == 50
        rows.append(row)

    arena = read_json(RESEARCH / "arena-web-extract.json")
    for source_line in arena["rows"]:
        cells = [cell.strip() for cell in source_line.split("|")]
        name = next(m for m in model_names if m in cells[1])
        effort = re.search(r"\((Max|High|xHigh)\)", cells[1])[1].lower()
        score, interval = (number(v) for v in cells[2].split("±"))
        rows.append({
            "benchmark": "arena", "model": name, "effort": effort,
            "score": score, "ci95_halfwidth": interval, "cost_usd": number(cells[9]),
            "n": int(cells[8].replace(",", "")), "snapshot": "2026-10-14",
            "version": "Agent Arena Code / signals 2026-10-12", "source_url": arena["source"],
            "score_name": "Net Improvement（相对随机基线，百分点）",
            "cost_basis": "Arena 平台报告 Cost/Task P50；部分标价与官方 Standard 不一致，不代表同价重跑。",
            "notes": "随机路由的真实用户会话，95% CI；相对基线变化不是绝对通过率。任务、人群和工具链与其他基准不同。",
            "variant": "platform_harness", "frontier_eligible": True, "connect": False, "plot": True,
            "signals_source_display": dict(zip(["confirmed_success", "praise_complaint", "steerability", "bash_reliability", "tool_hallucination"], cells[3:8])),
        })

    claude = read_json(RESEARCH.parent / "2026-10-16" / "claude-catalog" / "claude-supplement.json")
    assert claude["tonebench_sha256"] == tone_hash
    rows.extend(claude["rows"])
    profiles.extend(claude["aa_profiles"])

    multi = read_json(RESEARCH.parent / "2026-10-19" / "multi-benchmark-supplement.json")
    assert multi["tonebench_sha256"] == tone_hash
    bind_panorama_capabilities(multi)
    rows.extend(multi["grok_rows"])
    profiles.append(multi["grok_aa_profile"])

    effort_evals = read_json(RESEARCH.parent / "2026-10-20" / "aa-effort-evals.json")
    eval_variants = effort_evals["variants"]
    for rel in multi["aa_release_series"]["releases"]:
        for var in rel["variants"]:
            ev = eval_variants.get(var["slug"])
            if ev:
                m = ev["metrics"]
                var["evalMetrics"] = m
                var["evalSourceUrl"] = ev["source_url"]
                var["taskScores"] = {
                    "complex": round(0.5 * m["Humanity's Last Exam"] + 0.5 * m["CritPt"], 2),
                    "coding": round(0.5 * m["Terminal-Bench 4.0"] + 0.5 * m["SciCode"], 2),
                    "planning": m["AA-Briefcase v1.1"],
                    "agentic": m["GDPval-AA v2.1"],
                    "automation": m["AutomationBench-AA"],
                    "knowledge": round((m["AA-LCR v1.1"] + 2.0 * m["GDP.pdf"] + 3.0 * m["AA-Omniscience"]) / 6.0, 2),
                }

    # v5.1 replaces the complete score set. Earlier addenda belong only to v5.0.2.
    aa_v5 = build_aa_v5(read_json(BOARD_REFRESH / "aa-v5-series.json"))

    profiles_doc = read_json(CURRENT_RESEARCH / "model-effort-profiles.json")
    for path in PROFILE_ADDENDA:
        profiles_doc = apply_profile_addendum(profiles_doc, read_json(path))
    profiles_doc["effortSeries"] = read_json(BOARD_REFRESH / "effort-series.json")["series"]
    check_model_profiles(profiles_doc, catalog, multi,
                         (r["releaseSlug"] for r in aa_v5["aa_release_series"]["releases"] + aa_v5["unmeasured"]))
    community_doc = read_json(COMMUNITY_RESEARCH / "community-consensus.json")
    for path in COMMUNITY_ADDENDA:
        extra = read_json(path)
        if extra["checked_at"] < CURRENT_RESEARCH.name or {i["id"] for i in extra["items"]} & {i["id"] for i in community_doc["items"]}:
            raise ValueError(f"Community addendum {path} must be dated after the snapshot and add new ids")
        community_doc = {**community_doc, "items": [*community_doc["items"], *extra["items"]]}
    check_community(community_doc, profiles_doc)
    market = merge_aa_v5(read_json(BOARD_REFRESH / "market-snapshot.json"),
                         read_json(BOARD_REFRESH / "aa-index-v5.json"))
    releases = {r["releaseSlug"]: r for r in aa_v5["aa_release_series"]["releases"]}
    live_rows = next(b for b in market["boards"] if b["id"] == "livebench")["rows"]
    for entry in profiles_doc["models"]:
        if entry.get("livebenchSlug"):
            model = next(m for m in catalog["models"] if m["id"] == entry["id"])
            matches = [r for r in live_rows if r["slug"] == entry["livebenchSlug"] and r["model"] == model["name"]]
            release = releases.get(entry["aaRelease"])
            if entry["aaRelease"] and (not release or release["name"] != model["name"]
                                       or release["releaseDate"] != model["release_date"]
                                       or any(model["name"] not in v["name"] for v in release["variants"])):
                raise ValueError("AA release must match the exact catalog version")
            if len(matches) != 1 or matches[0]["model_version"] != model["version"] or model["version"] != entry["vendorReport"]["version"]:
                raise ValueError("Independent observations require an exact version match and no AA substitution")
    refresh_panorama(multi["external_leaderboards"], market, read_json(BOARD_REFRESH / "manual-boards.json"))
    changes = [*addenda[-1]["changes"], *market["changes"]]
    market = {**market, "updates_reviewed_at": addenda[-1]["checked_at"],
              "changes": sorted(changes, key=lambda c: c["date"], reverse=True)}
    for index, row in enumerate(rows):
        row["id"] = index
    data = {
        **catalog, "rows": rows, "aa_profiles": profiles, "raw_methods": methods,
        "opus_coding_evidence": read_json(RESEARCH.parent / "2026-10-16" / "opus55-coding-supplement.json"),
        "computer_use_evidence": read_json(ROOT / "research/2026-10-20/computer-use-evidence.json"),
        "task_effort_guidance": read_json(ROOT / "research/2026-10-20/task-effort-guidance.json"),
        "practical_evidence": read_json(ROOT / "research/2026-10-20/practical-evidence.json"),
        "model_effort_profiles": profiles_doc,
        "community_consensus": community_doc,
        "aa_capability_indexes": multi["aa_capability_indexes"],
        "aa_release_series": multi["aa_release_series"],
        "aa_effort_evals": {
            "fetched_at": effort_evals["fetched_at"],
            "source": effort_evals["source"],
            "evals": effort_evals["evals"],
            "variants": eval_variants,
        },
        "aa_v5": aa_v5,
        "external_leaderboards": multi["external_leaderboards"],
        "market_snapshot": market,
        "flagship_compare": build_flagship(read_json(FLAGSHIP_COMPARE), market, catalog, profiles_doc),
        "meta": {"reviewed_at": market["reviewed_at"], "updates_reviewed_at": market["updates_reviewed_at"], "original_rows": 121,
                 "tonebench_sha256": tone_hash, "tonebench_fingerprint": tone["provenance"],
                 "not_run": "未做新的模型调用或中文任务实验；使用公开基准与官方证据。"},
    }
    (output_dir / "report-data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with (output_dir / "report-data.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value for key, value in row.items()})
    html = (ROOT / "report.template.html").read_text()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("/* REPORT_CSS */", (ROOT / "report.css").read_text())
    html = html.replace("/* REPORT_JS */", (ROOT / "report.js").read_text())
    html = render_claims(html, data)
    html = html.replace("REPORT_DATA_JSON", payload)
    (output_dir / "model-capability-cost.html").write_text(html, encoding="utf-8")
    print(json.dumps({"rows": len(rows), "original_rows": 121, "aa_profiles": len(profiles),
                      "models": len(model_names), "groups": {g: sum(r["benchmark"] == g for r in rows) for g in ["general", "coding", "writing", "arena"]},
                      "html_bytes": len(html.encode())}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    build(parser.parse_args().output_dir)
