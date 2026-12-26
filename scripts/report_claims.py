"""Resolve numerical prose references from the same data used by the charts."""

import math
import re
from decimal import Decimal, ROUND_HALF_UP
from html import escape


def _money(value):
    return "—" if value is None else f"${value:g}"


def _summary_row(m):
    context = f"{m['context']:,}" if m.get("context") else "—"
    return (f'<tr><th scope="row">{escape(m["name"])}</th><td>{escape(m["vendor"])}</td>'
            f"<td>{_money(m.get('input'))}</td><td>{_money(m.get('output'))}</td>"
            f"<td>{context}</td><td>{escape(m.get('price_checked') or '—')}</td></tr>")


def _summary_change(c):
    date = f'<time datetime="{escape(c["date"])}">{escape(c["date"])}</time> ' if c.get("date") else ""
    return f"<li>{date}{escape(c['title'])}</li>"


def static_summary(data):
    """Plain-HTML digest for readers and crawlers that do not run JavaScript; values come from the same data."""
    market = data["market_snapshot"]
    updated = market.get("updates_reviewed_at", market["reviewed_at"])
    models = [m for m in data["models"] if m.get("current") and m.get("lifecycle") != "Retired"]
    return (
        '<noscript><section class="static-summary" aria-labelledby="static-summary-heading">'
        '<h2 id="static-summary-heading">本页要点（无需 JavaScript）</h2>'
        f'<p>评测核查至 {escape(updated)}。各榜单独标注来源日期，价格以各型号核验日为准。'
        '交互图表、档位曲线与预算工具需要启用 JavaScript；完整数据见 '
        '<a href="report-data.json">JSON</a> 与 <a href="report-data.csv">CSV</a>。</p>'
        f'<h3>本期更新</h3><ul>{"".join(_summary_change(c) for c in market["changes"][:8])}</ul>'
        f'<h3>当前型号 API 标准单价（{len(models)} 款，USD / 百万 token）</h3>'
        '<table><thead><tr><th scope="col">型号</th><th scope="col">厂商</th><th scope="col">输入</th>'
        '<th scope="col">输出</th><th scope="col">上下文</th><th scope="col">价格核验</th></tr></thead>'
        f'<tbody>{"".join(_summary_row(m) for m in models)}</tbody></table>'
        '<p>阶梯价、缓存、优惠与退役日期以页面内各型号说明为准；“—”表示无公开 API 单价或未核实。</p>'
        '</section></noscript>')


def render_claims(text, data):
    if "{{static:summary}}" in text:
        text = text.replace("{{static:summary}}", static_summary(data))
    if "{{edition:" in text:
        market = data["market_snapshot"]
        boards = {b["id"]: b for b in market["boards"]}
        reviewed = market["reviewed_at"]
        updated = market.get("updates_reviewed_at", reviewed)
        releases = data["aa_v5"]["aa_release_series"]["releases"]
        edition = {"releases": len(releases), "variants": sum(len(r["variants"]) for r in releases),
                   "livebench": boards["livebench"]["release"][5:], "date": reviewed, "updates": updated, "issue": updated[5:].replace("-", " / "), "headline": market["changes"][0]["title"],
                   "aa_count": len(boards["aa5"]["rows"]), "hle_count": len(boards["scale"]["rows"])}
        for key in ("arena", "arena_webdev", "arena_agent", "openrouter"):
            edition[key] = boards[key]["source_updated_at"][5:]
        series = data["model_effort_profiles"]["effortSeries"]
        tone = next(s for s in series if s["task"] == "writing")["generatedAt"]
        agents = next(s for s in series if s["key"] == "coding-agent-v2.1")["models"]
        edition.update(tone=tone[5:10], tone_stamp=tone, agent_models=len(agents),
                       agent_points=sum(len(points) for points in agents.values()))
        text = re.sub(r"\{\{edition:(\w+)\}\}", lambda m: escape(str(edition[m[1]])), text)

    def replace(match):
        kind, reference = match.groups()
        parts = reference.split(":")
        if kind in {"aa", "aa5"}:
            release, effort, metric, digits = parts
            series = data["aa_release_series"] if kind == "aa" else data["aa_v5"]["aa_release_series"]
            candidates = [v for r in series["releases"] if r["releaseSlug"] == release
                          for v in r["variants"] if v["effort"] == effort]
        elif kind == "series":
            key, model, effort, metric, digits = parts
            candidates = [p for s in data["model_effort_profiles"]["effortSeries"] if s["key"] == key
                          for p in s["models"].get(model, []) if p["effort"] == effort]
        else:
            benchmark, model, effort, metric, digits = parts
            candidates = [r for r in data["rows"] if
                          (r["benchmark"], r["model"], r["effort"]) == (benchmark, model, effort)]
        if len(candidates) != 1 or digits not in {"0", "1", "2", "3", "4"}:
            raise ValueError(f"Ambiguous or invalid narrative reference: {reference}")
        record = candidates[0]
        if metric.startswith("eval/"):
            value = record["evalMetrics"][metric[5:]]
        elif kind == "series" and metric == "minutes":
            value = record["time"] / 60 if record.get("time") is not None else None
        elif metric in {"complex", "coding", "planning", "agentic", "automation", "knowledge"}:
            value = record["taskScores"][metric]
        else:
            value = record[metric]
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"Missing or invalid narrative value: {reference}")
        # Match Intl.NumberFormat's default half-expand rounding in the charts.
        rounded = Decimal(str(value)).quantize(Decimal(1).scaleb(-int(digits)), rounding=ROUND_HALF_UP)
        return f"{rounded:.{digits}f}"

    return re.sub(r"\{\{(aa5|aa|row|series):([^{}]+)\}\}", replace, text)
