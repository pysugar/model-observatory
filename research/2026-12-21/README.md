# 2026-12-21 模型观测站复核记录

本期更新公开评测、档案和选型说明。站点按北京时间记录核验日，[84 份原始响应的清单](sources.json)保存原始 URL、UTC 读取时间、SHA-256 和可得的 Last-Modified。各榜沿用自己的测量日期。没有逐行发布日期时保留空值。本期没有调用付费模型重跑评测。

## 榜单范围

| 数据 | 选录行数 | 口径与时间 |
| --- | ---: | --- |
| [AA 智能指数 v5.1](https://artificialanalysis.ai/leaderboards/models) | 93 | 12-18 发布新版。按配置 ID 对照模型页，按原始分数排序。Meta 仅选闭源系列。 |
| [AA v4.3.2](../2026-12-03/market-snapshot.json) | 23 | 历史榜及原始日期保持不变。 |
| [Arena Text](https://arena.ai/leaderboard/chat/text) | 50 | 12-18，Overall，Style Control。 |
| [Arena WebDev](https://arena.ai/leaderboard/code/webdev) | 50 | 12-18，Overall。HTML、React 子项单列。图生网页子榜仍为 11-30，未并入本期子项。 |
| [Agent Arena](https://arena.ai/leaderboard/agent) | 48 | 12-18，按 agent_capability 指数排名。另表 agent 提供 IPS 与任务成本中位数。 |
| [LiveBench 2.0](https://livebench.ai/) | 34 | 12-16 题集，保留全表、档位、七个分项和费用。 |
| [Scale HLE Diamond](https://labs.scale.com/leaderboard/hle-diamond) | 35 | 原表 36 项，延续原选录范围和并列名次。未披露的代理框架留空。 |
| [OpenRouter](https://openrouter.ai/rankings) | 10 | 截至 12-19 的滚动 7 天文本 token 用量。只反映平台流量。 |

[跨榜对照](market-snapshot.json)覆盖 38 款型号。榜单共选录 343 行。与 [12-15 版](../2026-12-15/README.md)相比，AA 换版后部分旧型号没有同口径成绩，选录数量随之变化。历史 169 条实验记录和 v4.3.2 视图保持独立。

## AA 换版与成本

根据 [v5.1 发布说明](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1)和[方法文档](https://artificialanalysis.ai/methodology/intelligence-benchmarking)，四大类权重仍各为 25%。物理项由 CritPt v2 hard 换为 FrontierPhysics，AutomationBench-AA 更新到 v1.5，GDP.pdf 更新到 v1.1。站内复杂推理视图取 HLE-Diamond 与 FrontierPhysics 的等权均值。换题、工具与评分方式均影响成本和分数，跨版本分差不能解释为能力变化。

[总榜](aa-index-v5.json)保存原始分数、配置 ID、来源和费用。[逐档数据](aa-v5-series.json)覆盖 19 个发布版本、69 个配置，其中五家主力 16 版、65 档。逐档分数、费用与总榜配置交叉核对。Fable 5.2 max 含默认回退，61.62 分，每个加权任务 $32.6296。GPT-6.3 Astra max 为 61.46 分、$8.0647。Command A+ 和 North Mini Code 的 AA 原表成本是 $0，不能据此推断所有渠道免费。未披露费用保持空值。

- [Gemini Helium](https://artificialanalysis.ai/models/gemini-helium) 从 minimal 到 xhigh 依次为 20.88、25.11、39.92、49.81、54.76 分。按[官方规格](https://aistudio.google.com/docs/models/gemini-helium)和[付费 Standard 定价](https://aistudio.google.com/docs/pricing#gemini-helium)补齐预算。默认 high，输入、缓存输入和输出每百万 token 分别为 $1.50、$0.075、$7.50。其余型号保留各自的价格核验日。
- [Muse Ember 1.1](https://artificialanalysis.ai/models/muse-ember-1-1) 只有 max 一个测量点，不推断跨档收益。[Flash 1214](https://artificialanalysis.ai/models/deepseek-v4-1-flash) 按名称及发布日期核对 high、max。厂商自报未给出档位，LiveBench 只测 max。1017 和 1214 的成绩、费用与平台用量分开处理。
- GPT-6.2 Astra、GPT-6.1 Sol、Gemini 4 Argon、Fable 5.1 和 GPT-6.3 Astra persistent 等未见 v5.1 综合分。历史补丁不参与本期计算。独立的 OSWorld 厂商实测仍按原始版本、子集和协议展示。

## 多站复算

[Arena 数据集](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/89fca2b172af5547b5a42d9bf00dbd719fc05545)固定在修订 89fca2b，三榜各取前 40 名及关注型号。Astra 6.3 max 的 Text 与 WebDev 均列第一。Agent Arena 中 Fable 5.2 max 第一，Astra 6.3 max 第二。后者的能力指数来自 9,160 场，另表 IPS 和任务费用来自 9,309 场，保留各自的样本数。

LiveBench 用[七项成绩](https://livebench.ai/data/20261216/table.csv)和[权重表](https://livebench.ai/data/20261216/categories.json)计算加权均值。长程代理权重 2，编程、设计各 1.5，其余各 1。每成功任务成本为[七项总费用](https://livebench.ai/data/20261216/cost.csv)除以总题数，再除以未舍入的成功率。Neon xhigh、Fable 5.2 xhigh、Astra 6.3 max 分别为 85.7、85.1、85.0 分，每成功任务 $2.870、$10.377、$3.208。该费用与 AA 加权任务、API token 单价分别展示。

[Scale 六张专项表](manual-boards.json)按页面当前选项卡的可见型号顺序核对结构化记录。[RLI](https://labs.scale.com/leaderboard/rli) 补入 Neon，23.33%，排第二。六张表均未见 Astra 6.3。[旗舰对照](flagship-compare.json)保留 [Vals Index v2.3](https://www.vals.ai/benchmarks/vals_index) 的独立成本和厂商自报原版号。[ToneBench](https://benchmark.towardsai.com/data/leaderboard.json) 核对后仍是 12-14 的结果，[写作记录](writing.json)保留原生成时间。新增[社区个案](community-addendum.json)仅作文字参考。

## 复现

日常离线构建只读取仓库中的结构化文件。从仓库根目录运行 `python3 build_report.py` 与 `python3 -m unittest discover -s tests`。浏览器、提交校验和发布目录检查见[本地验证](../../DEPLOYMENT.md#本地验证)。

仅重放研究提取时需要原始响应归档、`pyarrow` 和 `beautifulsoup4`。归档文件名与 [sources.json](sources.json) 的键名相同。运行 `python3 research/2026-12-21/extract.py <归档目录>`，脚本先校验全部 SHA-256，再结合[编辑说明](notes.json)和历史型号元数据生成本目录的 `aa-index-v5.json`、`aa-v5-series.json`、`market-snapshot.json` 和 `manual-boards.json`。原始页面不随站点发布。后续核查应另建日期目录，避免动态页面覆盖本次快照。

[目录增量](addendum.json)、[档案说明](model-profiles-addendum.json)、旗舰对照、社区与写作记录单独维护。常规构建无需访问外部评测站点。
