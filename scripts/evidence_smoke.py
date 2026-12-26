"""Exercise the dated public evidence and price boundaries on desktop and touch."""
from math import isclose

from playwright.sync_api import expect

from capability_smoke import csv_download


ASTRA = "gpt-6.3-astra"
FLASH = "deepseek-v4.1-flash-1214"
HIDE_NAV = ".nav-shell{visibility:hidden!important}"


def check_search(page, output, width):
    table = page.locator("#marketTable")
    page.fill("#marketSearch", "Ling 3.3")
    expect(table.locator("tbody tr")).to_have_count(1)
    expect(table).to_contain_text("41.10")
    expect(table.locator(".market-cost")).to_contain_text("未提供")
    ling, = csv_download(page, "#exportMarket")
    assert ling["cost_usd"] == "" and ling["slug"] == "ling-3-3-flash"
    page.locator('[data-board="arena_webdev"]').click()
    page.fill("#marketSearch", "Opus 5.6")
    expect(table).to_contain_text("high · 来源 #2")
    expect(table).to_contain_text("1,853")
    page.locator('[data-board="arena_agent"]').click()
    expect(table).to_contain_text("high · 来源 #4")
    expect(table).to_contain_text("13,773")
    page.locator('[data-board="aa5"]').click()
    page.fill("#marketSearch", "6.3")
    expect(table.locator("tbody tr")).to_have_count(6)
    expect(table.locator("tbody tr").first).to_contain_text("61.46")
    page.locator('[data-board="livebench"]').click()
    expect(table.locator("tbody tr")).to_have_count(1)
    expect(table).to_contain_text("85.0 分")
    expect(table).to_contain_text("$3.208")
    table.locator("summary").click()
    assert table.locator("dd").all_text_contents() == ["74.4", "90.1", "88.6", "96.6", "82.9", "86.8", "84.8"]
    table.screenshot(path=str(output / f"livebench-{width}.png"), style=HIDE_NAV)
    row, = csv_download(page, "#exportMarket")
    assert (row["slug"], row["configuration"], row["checked_at"], row["task_release"]) == (
        ASTRA, "max", "2026-12-27", "2026-12-16")
    page.select_option("#marketVendor", "Anthropic")
    expect(table).to_contain_text("其他厂商")
    page.select_option("#marketVendor", "all")
    page.locator('[data-board="arena"]').click()
    expect(table.locator("tbody tr")).to_have_count(1)
    expect(table).to_contain_text("5,330")
    expect(table).to_contain_text("来源 #1")
    page.locator('[data-board="scale"]').click()
    for text in ("原榜更新日未披露", "2026-12-27", "六张 Scale 专项榜"):
        expect(table).to_contain_text(text)
    expect(table.locator("a")).to_have_attribute("href", "https://labs.scale.com/leaderboard/hle-diamond")
    expect(page.locator("#exportMarket")).to_be_disabled()
    table.screenshot(path=str(output / f"missing-{width}.png"), style=HIDE_NAV)
    table.locator('[data-note="arena-dec24"]').click()
    note = page.locator("#note-arena-dec24")
    expect(note).to_be_focused()
    expect(note).to_be_in_viewport()
    assert note.evaluate("n=>n.classList.contains('jump-target') && n.getBoundingClientRect().top >= document.querySelector('.nav-shell').offsetHeight")
    page.locator('[data-board="scale"]').click()
    expect(table).to_contain_text("六张 Scale 专项榜")
    page.locator('[data-board="aa5"]').click()
    page.fill("#marketSearch", "1214")
    expect(table.locator("tbody tr")).to_have_count(2)
    expect(table).to_contain_text("39.57")
    expect(table).to_contain_text("37.43")
    page.locator('[data-board="livebench"]').click()
    for version, total in (("1214", "70.2"), ("1017", "67.6")):
        page.fill("#marketSearch", version)
        expect(table.locator("tbody tr")).to_have_count(1)
        expect(table).to_contain_text("Flash " + version)
        expect(table).to_contain_text(total + " 分")
    page.locator("#marketReset").click()
    expect(page.locator("#marketSearch")).to_have_value("")


def check_comparison(page):
    def toggle(host, key):
        chosen = page.locator(f'{host} [aria-pressed="true"][{key}]')
        expect(chosen).to_have_count(3)
        before = chosen.evaluate_all("(els, k)=>els.map(e=>e.getAttribute(k))", key)
        extra = page.locator(f'{host} [aria-pressed="false"][{key}]').first.get_attribute(key)
        button = page.locator(f'{host} [{key}="{extra}"]')
        button.click()
        expect(chosen).to_have_count(4)
        assert set(chosen.evaluate_all("(els,k)=>els.map(e=>e.getAttribute(k))", key)) == set(before + [extra])
        button.click()
        expect(chosen).to_have_count(3)
        assert chosen.evaluate_all("(els,k)=>els.map(e=>e.getAttribute(k))", key) == before
    toggle("#taskEffortPills", "data-task-pill")
    page.locator("#tab-capabilities").click()
    toggle("#capModelPills", "data-cap-model")
    toggle("#effortScalingLegend", "data-scale-model")
    labels = page.locator("#effortScalingChart [data-scale-label] text")
    expect(labels).to_have_count(3)
    boxes = sorted(labels.evaluate_all("els=>els.map(e=>[e.getBoundingClientRect().top,e.getBoundingClientRect().bottom])"))
    assert all(a[1] <= b[0] for a, b in zip(boxes, boxes[1:])), boxes


def check_profiles(page, output, width):
    page.locator("#tab-profiles").click()
    page.select_option("#profileModel", ASTRA)
    expect(page.locator("#profileHeader")).to_contain_text("8 / 9 类任务有实测")
    writing = page.locator('[data-mp-series="tonebench-2026-12-26"]')
    expect(writing).to_have_attribute("data-mp-pick", "medium")
    expect(writing.locator("td.has")).to_have_count(2)
    agent = page.locator('#profileGrid [data-mp-series="coding-agent-v2.1"]')
    expect(agent).to_contain_text("Codex")
    expect(agent.locator("td.has")).to_have_count(5)
    expect(agent.locator('[data-mp-effort="max"]')).to_contain_text("55.29")
    expect(page.locator("#profileCard-coding")).to_contain_text("AA 编程代理指数 v2.1 · Codex")
    expect(page.locator("#profileCard-coding .mp-pits")).to_contain_text("编程代理指数 v2.1 · Codex")
    page.locator("#profileCard-coding").screenshot(path=str(output / f"coding-agent-{width}.png"), style=HIDE_NAV)
    rows = csv_download(page, "#exportProfile")
    assert len(rows) == 52
    assert all(r["checked_at"] == "2026-12-27" for r in rows)
    assert len([r for r in rows if r["aa_version"] == "v5.1"]) == 35
    coding = [r for r in rows if r["harness"] == "Codex"]
    assert len(coding) == 5 and all(not r["aa_version"] for r in coding)
    assert (coding[-1]["cost_usd"], coding[-1]["agent_time_s"], coding[-1]["terminal_bench_4_1_pct"]) == (
        "6.19719", "1360.29", "66.1616")
    assert {r["knee_balanced"] for r in coding} == {"medium"}
    assert {r["effort"]: r["score"] for r in rows if r["generated_at"] == "2026-12-26 00:46 UTC"} == {
        "medium": "85.26", "max": "85.62"}
    page.select_option("#profileModel", "gpt-6.1-sol")
    expect(agent).to_contain_text("仅测单点")
    single, = [r for r in csv_download(page, "#exportProfile") if r["harness"] == "Codex"]
    assert single["effort"] == "max" and not any(single[f"knee_{k}"] for k in ("thrifty", "balanced", "performance"))
    page.select_option("#profileModel", "claude-opus-5-6")
    expect(agent).to_contain_text("Claude Code · 含回退")
    expect(agent.locator('[data-mp-effort="xhigh"]')).to_contain_text("59.75")
    expect(agent.locator('[data-mp-effort="max"]')).to_contain_text("59.8")
    claude_rows = [r for r in csv_download(page, "#exportProfile") if r["harness"] == "Claude Code"]
    assert len(claude_rows) == 5 and all(r["fallback"] == "默认回退" for r in claude_rows)
    assert (claude_rows[-1]["score"], claude_rows[-1]["cost_usd"]) == ("59.7973", "10.923574")
    page.select_option("#profileModel", FLASH)
    expect(agent).to_contain_text("DeepSeek Harness")
    expect(agent.locator("td.has")).to_have_count(2)
    report = page.locator("#profileHeader .independent-results")
    expect(report).to_contain_text("70.2 分")
    expect(report).to_contain_text("厂商自测")
    expect(report).to_contain_text("effort 未披露")
    expect(report.locator("tbody tr")).to_have_count(5)
    assert report.locator(".table-scroll").evaluate("el=>el.scrollWidth <= el.clientWidth"), width
    expect(report.locator("dd")).to_have_count(7)
    expect(page.locator("#profilePhaseCard")).to_be_hidden()
    expect(page.locator("#profileGrid td.has")).to_have_count(22)
    page.locator("#profileHeader").screenshot(path=str(output / f"flash-{width}.png"), style=HIDE_NAV)
    live, *others = csv_download(page, "#exportProfile")
    vendor, aa = others[:5], [r for r in others[5:] if r["aa_version"]]
    assert len(others) == 27
    assert len(aa) == 14 and {r["effort"] for r in aa} == {"high", "max"}
    assert all(r["aa_version"] == "v5.1" for r in aa)
    assert (live["model_id"], live["effort"], live["basis"], live["score"]) == (FLASH, "max", "独立评测", "70.2")
    assert [r["score"] for r in vendor] == ["61.1", "46.5", "13.1", "83.3", "65.7"]
    assert all(r["model_id"] == FLASH and r["effort"] == "" and r["basis"] == "厂商自测" for r in vendor)
    page.select_option("#profileModel", ASTRA)
    expect(page.locator("#profilePhaseCard")).to_be_visible()


def check_notices(page):
    page.locator("#tab-reasoning").click()
    for model, notice in (("adviceModel", "adviceNotice"), ("reasoningRelease", "reasoningNotice")):
        selector, message = page.locator("#" + model), page.locator("#" + notice)
        selector.select_option("gpt-6-3-astra")
        expect(selector).to_have_attribute("aria-describedby", notice)
        expect(message).to_be_visible()
        expect(message).to_contain_text("暂无版本级档位建议")
        a, b = selector.bounding_box(), message.bounding_box()
        assert max(b["y"] - a["y"] - a["height"], a["y"] - b["y"] - b["height"]) < 128, (model, a, b)
        selector.select_option("claude-opus-5-5")
        expect(message).to_be_hidden()


def check_prices(page):
    page.locator("#tab-specs").click()
    for field, value in (("cachePercent", 25), ("answerTokens", 800), ("reasonTokens", 1200), ("requestCount", 11)):
        page.fill("#" + field, str(value))

    def price(model, tokens, rates):
        row = page.locator(f'[data-cost-model="{model}"]')
        unit = (tokens * (.75 * rates[0] + .25 * rates[1]) + 2000 * rates[2]) / 1e6
        for field, expected in (("data-per", unit), ("data-total", unit * 11)):
            assert isclose(float(row.get_attribute(field)), expected, rel_tol=1e-12), (model, tokens, rates)

    for tokens, rates in ((272000, (8, .4, 40)), (272001, (16, .8, 60))):
        page.fill("#inputTokens", str(tokens))
        price(ASTRA, tokens, rates)
    expect(page.locator("#deepseekRate")).to_have_value("peak")
    price("gemini-helium", 272001, (1.5, .075, 7.5))
    price(FLASH, 272001, (.30, .006, 1.2))
    page.select_option("#deepseekRate", "offPeak")
    price(FLASH, 272001, (.15, .003, .6))
    price(ASTRA, 272001, (16, .8, 60))
    page.fill("#inputTokens", "922001")
    over = page.locator(f'[data-cost-model="{ASTRA}"]')
    expect(over).to_have_attribute("data-total", "")
    expect(over).to_contain_text("超出最大输入上限")
    page.fill("#inputTokens", "998001")
    expect(page.locator(f'[data-cost-model="{FLASH}"]')).to_contain_text("超出上下文窗口")


def check_dated_evidence(browser, origin, output, route, errors):
    for width in (1440, 390, 320):
        context = browser.new_context(viewport={"width": width, "height": 900}, has_touch=width < 500)
        try:
            page = context.new_page()
            page.route("**/*", route)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(origin + "/?aa=v5", wait_until="networkidle")
            for check, args in ((check_search, (output, width)), (check_comparison, ()), (check_profiles, (output, width)),
                                (check_notices, ()), (check_prices, ())):
                check(page, *args)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (check.__name__, width)
        finally:
            context.close()
