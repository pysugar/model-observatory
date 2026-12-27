"""Browser checks for the independent static task workbench."""

import json

from playwright.sync_api import expect
from publish import require


def check_workbench(browser, origin, output, cloudflare):
    url = origin + ("/workbench" if cloudflare else "/workbench.html")
    for width in (1440, 390, 320):
        page = browser.new_page(viewport={"width": width, "height": 1000}, has_touch=width < 500)
        errors, unexpected = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def route(handler):
            if handler.request.url == url and handler.request.is_navigation_request():
                handler.continue_()
            else:
                unexpected.append(handler.request.url)
                handler.abort()

        def fits():
            require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                    f"Workbench overflow at {width}px")

        try:
            page.route("**/*", route)
            page.goto(url)
            pick = page.locator("#recommendation")
            expect(pick).to_contain_text("GPT 6.3 Astra")
            expect(pick).to_contain_text("未标注")
            expect(page.locator(".barline")).to_have_count(3)
            fits()
            page.screenshot(path=str(output / f"workbench-{width}.png"), full_page=True)
            for task, model in (("implementation", "Claude Sonnet 5.6"), ("reading", "Gemini 4 Neon"),
                                ("review", "Gemini 4 Neon"), ("long", "GPT 6.3 Astra"),
                                ("architecture", "Claude Opus 5.6")):
                button = page.locator(f'[data-task="{task}"]')
                button.tap() if width < 500 else button.click()
                expect(pick).to_contain_text(model)
            page.locator('[data-priority="quality"]').click()
            expect(pick).to_contain_text("默认回退")
            expect(pick.locator(".compare")).to_contain_text("+0.05 分")
            expect(pick.locator(".compare")).to_contain_text("+7.81 美元")
            page.locator('#tools input[value="Claude Code"]').uncheck()
            expect(pick).to_contain_text("Gemini 4 Neon")
            page.select_option("#override", "Codex|gpt-6.3-astra|medium")
            page.locator("#pin").click()
            page.reload()
            expect(pick).to_contain_text("个人首选")
            expect(pick.locator(".effort")).to_have_text("medium")
            page.locator("#local").check()
            expect(page.locator("#log")).to_be_disabled()
            expect(pick).to_contain_text("请先添加本地模型")
            page.locator('nav [data-view="settings"]').click()
            page.select_option("#kind", "local")
            page.fill("#custom-tool", "Local CLI")
            page.fill("#custom-name", "Local <b>test</b>")
            page.locator("#add").click()
            page.select_option("#theme", "dark")
            fits()
            page.locator('nav [data-view="pick"]').click()
            expect(pick).to_contain_text("Local <b>test</b>")
            expect(pick.locator(".scores")).to_have_count(0)
            fits()
            page.locator("#local").uncheck()
            page.locator("#log").click()
            page.locator("#save").click()
            expect(page.locator("#invalid")).to_be_visible()
            page.select_option("#result", "first")
            page.fill("#quota", "4")
            page.locator("#save").click()
            expect(page.locator("#invalid")).to_contain_text("额度窗口")
            page.fill("#window", "weekly")
            page.fill("#project", "sample")
            page.fill("#elapsed", "12.5")
            page.locator("#save").click()
            expect(page.locator("#record")).to_be_hidden()
            expect(page.locator("#count")).to_have_text("1")
            page.reload()
            page.locator('nav [data-view="history"]').click()
            expect(page.locator("#entries")).to_contain_text("sample")
            expect(page.locator("#entries")).to_contain_text("4 个百分点")
            expect(page.locator("#stats")).to_contain_text("1 / 1")
            expect(page.locator("#warning")).to_be_hidden()
            fits()
            if width == 1440:
                with page.expect_download() as result:
                    page.locator("#export-logs").click()
                backup = json.loads(result.value.path().read_text())
                require(backup["payload"][0]["api"] is None, "Subscription quota became an API bill")
                page.on("dialog", lambda dialog: dialog.accept())
                page.locator("#entries button").click()
                expect(page.locator("#count")).to_have_text("0")
                page.locator('nav [data-view="settings"]').click()
                for _ in range(2):
                    page.locator("#infile").set_input_files({
                        "name": "log.json", "mimeType": "application/json", "buffer": json.dumps(backup).encode()})
                    expect(page.locator("#toast")).to_contain_text("已导入")
                    expect(page.locator("#count")).to_have_text("1")
                page.locator("#infile").set_input_files({
                    "name": "invalid.json", "mimeType": "application/json", "buffer": b"{"})
                expect(page.locator("#toast")).to_contain_text("格式错误")
                expect(page.locator("#count")).to_have_text("1")
            require(page.evaluate("Object.keys(localStorage)") == ["model-workbench.prefs.v1"],
                    "Workbench touched unrelated storage")
            require(not unexpected, f"Unexpected workbench requests: {unexpected}")
            require(not errors, f"Workbench JS errors: {errors}")
        finally:
            page.close()
