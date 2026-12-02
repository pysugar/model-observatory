"""Cache public source pages and record provenance without publishing raw copies."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

from bs4 import BeautifulSoup

from refresh_aa import CHECKED, HERE, ROOT, fetch, write

SOURCES = {
    "openai-pricing": "https://developers.openai.com/api/docs/pricing?latest-pricing-expanded=true",
    "openai-sol56": "https://developers.openai.com/api/docs/models/gpt-5.6-sol",
    "openai-sol56-markdown": "https://developers.openai.com/api/docs/models/gpt-5.6-sol.md",
    "openai-changelog": "https://developers.openai.com/api/docs/changelog",
    "google-pricing": "https://aistudio.google.com/docs/pricing",
    "google-changelog": "https://aistudio.google.com/docs/changelog",
    "google-live": "https://aistudio.google.com/docs/models/gemini-4-live",
    "google-translate": "https://aistudio.google.com/docs/models/gemini-4-live-translate",
    "claude-pricing": "https://platform.claude.com/docs/en/about-claude/pricing",
    "claude-deprecations": "https://platform.claude.com/docs/en/about-claude/model-deprecations",
    "claude-changelog": "https://platform.claude.com/docs/en/release-notes/overview",
    "meta-models": "https://dev.meta.ai/docs/models",
    "meta-pricing": "https://dev.meta.ai/docs/pricing-rate-limits",
    "grok-models": "https://docs.x.ai/developers/models",
    "grok-pricing": "https://docs.x.ai/developers/pricing",
    "grok-changelog": "https://docs.x.ai/developers/release-notes",
    "glm-model": "https://docs.z.ai/guides/llm/glm-5.4",
    "glm-pricing": "https://docs.z.ai/guides/overview/pricing",
    "glm-release": "https://z.ai/blog/glm-5.4",
    "amazon-ergo": "https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html",
    "step-models": "https://platform.stepfun.ai/docs/en/guides/models/overview",
    "step-pricing": "https://platform.stepfun.ai/docs/en/guides/pricing/details",
    "vals-index": "https://www.vals.ai/benchmarks/vals_index",
    "vals-terminal": "https://www.vals.ai/benchmarks/terminal-bench-4",
    "epoch": "https://epoch.ai/frontiermath",
    "metr": "https://metr.org/blog/",
}


def collect(item):
    key, url = item
    body = fetch(url)
    soup = BeautifulSoup(body, "html.parser")
    for node in soup.select("script,style,nav,header,footer"):
        node.decompose()
    text = (soup.select_one("main") or soup).get_text("\n", strip=True)
    cache = ROOT / "test-results" / f"refresh-{CHECKED}" / "sources"
    cache.mkdir(parents=True, exist_ok=True)
    (cache / f"{key}.txt").write_text(text)
    return dict(id=key, url=url, checked_at=CHECKED, sha256=sha256(body).hexdigest())


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=5) as executor:
        pages = list(executor.map(collect, SOURCES.items()))
    write(HERE / "source-manifest.json", {"checked_at": CHECKED, "pages": pages})
    print(f"Recorded {len(pages)} source pages")
