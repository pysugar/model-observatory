# 2026-12-24 模型观测站复核记录

本期补入 12-21 快照之后的新模型，更新各榜，并在模型档案的分任务卡片里加上甜蜜点依据和更优替代。站点按北京时间记录核验日，[98 份原始响应的清单](sources.json)保存原始 URL、UTC 读取时间和 SHA-256。没有调用付费模型重跑评测。

## 新模型

| 型号 | 处理 |
| --- | --- |
| Claude Opus 5.6、Claude Sonnet 5.6 | 新建目录与档案，设为主力型号。两款 5.5 转为上一代。 |
| Kimi K3.2 Flash、SubQ Savant 1.5 | 只进榜单，没有建档。 |
| GPT-6.2 Cyber、GPT-Ada | 访问受限，只写入更新说明，不作通用候选。 |

## 榜单范围

| 数据 | 选录行数 | 口径与时间 |
| --- | ---: | --- |
| [AA 智能指数 v5.1.1](https://artificialanalysis.ai/leaderboards/models) | 98 | 修订版更换了终端评测框架，界面仍标 v5.1。 |
| [AA v4.3.2](../2026-12-03/market-snapshot.json) | 23 | 历史榜，保持不变。 |
| [Arena Text](https://arena.ai/leaderboard/chat/text) | 50 | 12-20 |
| [Arena WebDev](https://arena.ai/leaderboard/code/webdev) | 50 | 12-21 |
| [Agent Arena](https://arena.ai/leaderboard/agent) | 50 | 12-22 |
| [LiveBench 2.0](https://livebench.ai/) | 37 | 12-16 题集 |
| [Scale HLE Diamond](https://labs.scale.com/leaderboard/hle-diamond) | 36 | 原表 37 项，延续原选录范围。 |
| [OpenRouter](https://openrouter.ai/rankings) | 10 | 截至 12-23 的滚动 7 天用量，不代表能力。 |

榜单共选录 354 行，[跨榜对照](market-snapshot.json)覆盖 41 款型号。[逐档数据](aa-v5-series.json)覆盖 21 个发布版本、81 个配置。Opus 5.5 与 Sonnet 5.5 已不在 AA 默认总榜，两条曲线取自各自的模型页。

## 逐档曲线

AA 之外的三条曲线统一放在 [effort-series.json](effort-series.json)，与 AA 用同一套甜蜜点算法。

| 曲线 | 归入任务 | 覆盖档案 | 倒退容差 |
| --- | --- | ---: | ---: |
| [ToneBench](https://benchmark.towardsai.com/data/leaderboard.json)，12-22 | 写作 | 36 款 | 0.5 |
| [Vals Index v2.3](https://www.vals.ai/benchmarks/vals_index)，12-22 | 综合 | 3 款 | 1.3 |
| [ARC-AGI-2 Semi-Private](https://arcprize.org/results/anthropic-claude-opus-5-6)，12-21 | 复杂推理 | 21 款 | 2.5 |

有新版 ToneBench 的型号不再使用 10 月的旧写作曲线。

## 甜蜜点与替代的算法

1. 在（log2 成本，分数）平面上取各档的上凸包，从最便宜的档往上走。
2. 成本每翻一倍带来的得分增益低于门槛就停。门槛是该评测分差的 20%（省钱）、12%（均衡）或 6%（性能优先）。
3. 卡片写明升到甜蜜点的一步、停下的一步，以及两步的成本倍数和增益。
4. 替代在全部厂商的在役型号中查找：同分更省、同预算更强、不限预算。只在同一评测内比较。

页面实现与 [sweet_spot.py](../../scripts/sweet_spot.py) 由浏览器检查逐型号、逐档核对。

## 使用限制

- AA 与 Vals 把安全回退后的得分计入 5.6 的成绩，不能当作纯模型成绩。
- ARC 测试的 Sonnet 5.6 检查点与上线版不同。
- Opus 5.6 未进入三张 Arena 榜。Sonnet 5.6 只进入 Agent Arena。
- [厂商自报](notes.json)与第三方成绩分开。[社区条目](community-addendum.json)是个案，未复现。Sonnet 5.6 的三条讨论经 HN 的 Algolia 接口读取，没有存入原始响应清单。
- 中文任务没有实测。

## 复现

从仓库根目录运行 `python3 build_report.py` 与 `python3 -m unittest discover -s tests`。[extract.py](extract.py) 从原始响应目录重新生成榜单与曲线。浏览器和发布目录检查见[本地验证](../../DEPLOYMENT.md#本地验证)。
