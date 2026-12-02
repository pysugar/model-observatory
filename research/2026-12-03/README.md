# 2026-12-03 模型观测站研究记录

本期从 `4135c91` 版更新，核查日期按台北时间记录。目录维持五家厂商的 **35 款型号**，跨榜对照扩至 **33 款**，来源索引 **110 条**。八张榜单共选录 **317 行**，其中 AA v4.3.2 的 23 行保留原日期。原有 169 条实验记录未改写。[离线报告](../../model-capability-cost.html)

## 发布、价格与可用性

| 变化 | 本次核实 | 对选型的影响 |
| --- | --- | --- |
| Gemini 4 Carbon / Argon | 12-01 起 Standard 输入 / 缓存 / 输出为每百万 token $4 / $0.20 / $20。[Google 发布记录](https://aistudio.google.com/docs/changelog#12-01-2026) | 预算默认采用常规价，11 月优惠价只作历史对照。AA 已使用常规价，其任务费用保持来源原值。 |
| Gemini 4 Argon 生命周期 | 发布前复核的 Google 页面新增 Argon 弃用说明；12-15 起 AI Studio 不再可选，API 自动转向 Carbon。[Google 发布记录](https://aistudio.google.com/docs/changelog#12-01-2026) | 当前仍可调用，目录标为 Deprecated，日历列出自动转向日期。单价一致不代表同任务用量与延迟相同；迁移前核对推理档位、输出预算和超时。旧 Argon 分数不能当作转向后 Carbon 的成绩。 |
| GPT-5.6 Sol | 11-30 优惠结束；12-03 官网显示 $5 / $0.50 / $30。输入严格 >272k 时，整次请求输入与缓存价格 ×2、输出 ×1.5；最大输入 922k。[官方模型页](https://developers.openai.com/api/docs/models/gpt-5.6-sol.md) | 当前预算与缓存、长上下文边界同步更新。价格日历以“现价已核实”标注 12-03，不将观察日冒充官方生效日。 |
| Gemini 3.8 Flash | $0.75 / $0.075 / $3.75 优惠仍至 12-31，2027-01-01 起翻倍。[Google 定价](https://aistudio.google.com/docs/pricing#gemini-3.8-flash) | 保留尚有效优惠的结束后情景，与历史对照分开。 |
| Claude 生命周期 | Sonnet 4.5 已于 11-30 在 Claude API 退役。Opus 4.5 已弃用，计划于 2027-01-22 退役。Opus 4.8 移除 fast mode，Standard 仍可用。[生命周期](https://platform.claude.com/docs/en/about-claude/model-deprecations) · [发布记录](https://platform.claude.com/docs/en/release-notes/overview) | Sonnet 4.5 保留历史成绩，排除当前候选、替代推荐与可调用预算。其他平台按各自时间表。 |
| Amazon Ergo 1.0 | 12-01 发布，开放权重，文本输入，1M 窗口与 128K 输出。Global Standard 输入 / 输出为 $1 / $3；US Geo 为 $1.10 / $3.30。[官方模型卡](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html) | 纳入跨厂参照，AA 与 LiveBench 费用分别保留。五厂逐档目录范围不变。 |
| Step 5 正式版 | 官方同时列出 `step-5` 与 `step-5-preview`，输入 / 缓存 / 输出均为 $1 / $0.10 / $2.70。[型号目录](https://platform.stepfun.ai/docs/en/guides/models/overview) · [价格](https://platform.stepfun.ai/docs/en/guides/pricing/details) | 正式版与 Preview 分开辨识；AA 复用 `step-5` slug 不代表配置未变，不生成跨版本分数增幅。 |
| GLM-5.4 | 官方现已列出公开 API `glm-5.4`，1M 上下文、128K 输出；输入 / 缓存 / 输出为 $1.40 / $0.26 / $4.40。[规格](https://docs.z.ai/guides/llm/glm-5.4) · [价格](https://docs.z.ai/guides/overview/pricing) | 本期 AA、LiveBench 均缺综合分，跨榜留空。官方发布页与新文档可用性有时间差，以当前 API 文档与价格表为准；未把未来开放权重计划标成已开放。 |
| Gemini 4 Live / Live Translate | 12-02 发布。Live 支持默认 minimal 与 low / medium / high 后台推理，Translate 覆盖 70 多种语言。[发布记录](https://aistudio.google.com/docs/changelog#12-02-2026) | 作为实时语音产品进展，不借用 Neon / Carbon 的通用成绩。首段语音延迟提升是发布方结论，未独立复测。 |

## 榜单与测量边界

| 来源 | 本期范围 | 日期与结论 |
| --- | --- | --- |
| Artificial Analysis | v5.0.2 选录 80 档；逐档资料仍为 26 个版本、87 个配置，其中五厂系列 83 档。 | 既有 87 档总分、六域指数与任务费用未变；30 档 AA-Briefcase Elo 小幅调整，最大绝对变化为 Astra 6.2 medium 的 −1.77 Elo，其余底层评测不变。Fable 5.2 max / Astra 6.2 max / Neon xhigh 为 64.77 / 62.19 / 61.55。新增 Step 5 正式版 40.40、每任务 $2.5331；Amazon Ergo 38.02、$1.6746。[榜单](https://artificialanalysis.ai/leaderboards/models) |
| Arena | 固定数据集 `57ee062ff482e3c3ab14c3edad4e39e506e886da`；Text / WebDev / Agent 选录 47 / 46 / 44 条。 | 数据集提交时间为 12-01，但三榜测量日期仍为 11-22 / 11-23 / 11-22，结果与上期一致。[固定版本](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/57ee062ff482e3c3ab14c3edad4e39e506e886da) |
| LiveBench 2.0 | 仍为 11-06 题集，共 42 项、选录 32 项。 | Ergo 1.0 为 63.1 分，每成功任务 $0.676。其浏览器套件是实测 0 分，参与加权均值；缺测仍留空。Neon 87.4 分继续居首。[分数](https://livebench.ai/data/20261106/table.csv) · [权重](https://livebench.ai/data/20261106/categories.json) · [费用](https://livebench.ai/data/20261106/cost.csv) |
| Scale SEAL | 重新读取 HLE Diamond、HSS、MultiChallenge、RLI、SWE-Bench Pro V2 Full / HARD。 | HLE Diamond 共 36 项，排除非监测范围的 Muse Spark Open 后选录 35 项；Inkling 2 Small high 为 23.0%。本期前三张榜不再逐行标注 one-pass-agent，保留“未注明代理框架”，不从旧快照继承。来源未披露全榜更新日。[HLE Diamond](https://labs.scale.com/leaderboard/hle-diamond) |
| Vals | 重新读取 Index v2.2 与 Terminal-Bench 4.0。 | 指数前三与上期一致：Fable 5.2 70.06%、Sonnet 5.5 69.45%、Neon 69.23%，每测试 $17.94 / $16.18 / $7.40。其 Terminal-Bench 4.0 与 AA 4.1 分开。[Vals Index](https://www.vals.ai/benchmarks/vals_index) |
| OpenRouter | 截至 12-01 的滚动七日文本用量前十。 | DeepSeek V4.1 Flash 1017 为 111.0 万亿 token；Hy4 flash 为 20.7 万亿，BYOK 统计上限标记保留。平台用量不作为能力分。[用量榜](https://openrouter.ai/rankings) |

ARC、Epoch、METR 的既有模型证据与 11-19 社区条目保留各自原核验日期。读取机构主页不等于重新核实全部历史文章。新模型缺少可比成绩、指定档位或公开框架时保持缺值，不推算成“综合能力”排名。

发布前独立预览复核修正了 Claude 速查介绍中 Sonnet 4.5 仍在服务的旧文案，并补入 Argon 弃用与自动转向。Google 发布记录的这次响应与初次冻结内容不同；来源清单已更新指纹，旧响应保存在忽略目录供追溯。

## 数据与复算

- [AA 采集](refresh_aa.py)按公开模型 UUID 对齐榜单和发布页，保留原始分数精度。[榜单快照](aa-index-v5.json)与[逐档资料](aa-v5-series.json)分别用于各自视图。
- [其他榜单采集](refresh_boards.py)保留 Arena 固定版本、LiveBench 官方权重和费用、Scale 原始行、OpenRouter 用量日期与 BYOK 标记。[快照构建](build_snapshot.py)只读取冻结输入。
- [来源采集](refresh_sources.py)与[内容指纹清单](source-manifest.json)记录官方文档及补充来源；原始响应只留在忽略目录 `test-results/refresh-2026-12-03/`。
- [本期说明](notes.json)、[目录补充](catalog-supplement.json)和[模型档案](model-effort-profiles.json)是人工核对后的展示输入。模型价格与生命周期的主编辑入口仍为根目录 `report-content.json`。

在仓库根目录设置 `OBS_PYTHON` 为本机配置的 Python 解释器后：

```sh
uv run --no-project "$OBS_PYTHON" research/2026-12-03/build_snapshot.py
uv run --no-project "$OBS_PYTHON" build_report.py
uv run --no-project "$OBS_PYTHON" -m unittest discover -s tests
uv run --no-project "$OBS_PYTHON" scripts/publish.py build --site-dir test-results/refresh-2026-12-03/site
uv run --no-project "$OBS_PYTHON" scripts/publish.py check --site-dir test-results/refresh-2026-12-03/site
```

本地验证已通过 83 项单元测试、JavaScript 语法检查、离线构建与静态产物检查，以及 Chrome 全量验收（1440 / 390 / 320）。浏览器覆盖当前 / 历史 / 优惠结束后价格、缓存与长上下文边界、退役预算限制、档案替代推荐、榜单筛选与 CSV、键盘与触屏操作；无页面横向溢出、JavaScript 错误或外部请求。桌面与 320px 截图已复核。日志和截图位于忽略目录 `test-results/refresh-2026-12-03/`。

本节记录研究阶段的本地验证。源码提交、PR 预览与正式部署分别验收；当前线上状态以[正式版本清单](https://models.localgpt.net/version.json)与[发布工作流](https://github.com/pysugar/model-observatory/actions/workflows/deploy.yml)为准，发布事实维护在[版本记录](../../RELEASES.md)。
