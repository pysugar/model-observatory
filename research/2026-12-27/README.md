# 2026-12-27 模型观测站复核记录

[离线观测站](../../model-capability-cost.html)收录 41 款目录模型、41 份档案、8 张榜单共 357 行。跨榜对照覆盖 42 款型号，来源索引共 221 条。榜单、目录和档案的收录范围各自独立。

本期按北京时间核验公开结果，未付费调用模型。[96 份原始响应的清单](sources.json)逐项记录 URL、UTC 读取时间和 SHA-256。各榜保留来源日期，未提供日期的字段留空。价格、可用性、厂商自测和社区记录保留各自原有的核查日期。

## 选档时值得看的变化

- [AA 编程代理指数 v2.1](https://artificialanalysis.ai/agents/coding-agents)中，Claude Code 搭配 Opus 5.6 从 xhigh 升至 max，平均分从 59.75 升至 59.80，每任务费用从 $3.11 升至 $10.92，运行时间从 24.3 增至 65.2 分钟。两档均含默认回退。时间或预算有限时，优先验证 xhigh 能否通过验收。
- [Terminal-Bench 4.1 原榜](https://www.tbench.ai/leaderboard/terminal-bench/4.1)中，Claude Code 搭配 Opus 5.6、Sonnet 5.6 的 max 档通过率分别为 70.30% ±2.34、69.39% ±2.66，Codex 搭配 Astra 6.3 max 为 68.18% ±2.10。每组跑 330 次，± 表示 95% 区间的半宽，单位为百分点。三组区间重叠。原榜、AA 智能指数中的终端分项、AA 编程代理指数中的终端分项分别保存。
- [Epoch 能力指数](https://epoch.ai/eci?tab=leaderboard)中，Opus 5.6 与 Astra 6.3 的 ECI 分别为 174.70、174.66，90% 可信区间重叠。对具体任务可在[旗舰对比](flagship-compare.json)分项查看。[辅助数据](supplemental.json)还保留了 [Vending-Bench 3](https://andonlabs.com/evals/vending-bench-3) 六次双代理模拟的平均期末企业价值、标准误及单次费用。模拟经营结果不参与 API 预算计算。

## 榜单与选录规则

| 评测 | 行数 | 来源日期与范围 |
| --- | ---: | --- |
| [AA 智能指数 v5.1.1](https://artificialanalysis.ai/leaderboards/models) | 99 | 总榜配置与模型页按 UUID 核对。原有 98 个配置的分数、分项和费用与 12-24 相同，94 个配置的输出速度更新。 |
| [AA v4.3.2](../2026-12-03/market-snapshot.json) | 23 | 历史视图，沿用原始数据。 |
| [Arena Text](https://arena.ai/leaderboard/chat/text) | 51 | 12-24 风格控制榜。Astra 6.3 max 第一，Opus 和 Sonnet 5.6 medium 分列第 19、20。 |
| [Arena WebDev](https://arena.ai/leaderboard/code/webdev) | 50 | 12-23 总榜。Astra 6.3 max 第一，Opus 5.6 high 第二。 |
| [Agent Arena](https://arena.ai/leaderboard/agent) | 51 | 12-23 能力指数。Opus 5.6 high 第四，Sonnet 5.6 max 第五。费用中位数和 IPS 取同日 agent 表，保留各自会话数。 |
| [LiveBench 2.0](https://livebench.ai/data/20261216/table.csv) | 37 | 12-16 题集。七项分数、权重和费用表未变。每成功任务费用以未舍入的加权成功率复算。 |
| [Scale HLE Diamond](https://labs.scale.com/leaderboard/hle-diamond) | 36 | 原表 37 项，Meta 仅选闭源系列。六张专项表逐张核对，未找到 Astra 6.3。 |
| [OpenRouter](https://openrouter.ai/rankings) | 10 | 截至 12-25 的滚动七日 token 用量。DeepSeek Flash 1214 与 1017、腾讯 Hy4.1 flash 与 Hy4 flash 分列。 |

Arena 三榜均取[官方数据集固定版本 05c3ac2](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/05c3ac2c66f3a2cfba56b99dcec7895f549cbca7)各表的 overall 前 40 名与关注型号。网页分值可先于数据集变化，表内分值、区间与票数取自同一次数据发布。[Ling 3.3 Flash](https://artificialanalysis.ai/models/ling-3-3-flash) 得 41.10 分，来源未给出可比费用和输出速度，先收录在 AA 榜和跨榜对照。缺失值保持为空。

## 档案与评测方法

[AA v5 逐档数据](aa-v5-series.json)覆盖 21 个发布版本、81 个配置。Astra 的 persistent 模式与推理档位分列。两款 Claude 5.5 的档位取自对应的模型页。另有四组[独立的逐档评测](effort-series.json)。

| 来源 | 日期 | 型号 | 配置 | 费用单位 |
| --- | --- | ---: | ---: | --- |
| [AA 编程代理指数 v2.1](https://artificialanalysis.ai/methodology/coding-agents-benchmarking) | 12-27 核验 | 25 | 57 | 每个编程任务 |
| [ToneBench](https://benchmark.towardsai.com/data/leaderboard.json) | 12-26 00:46 UTC | 36 | 96 | 每篇英文脚本 |
| [Vals Index v2.3](https://www.vals.ai/benchmarks/vals_index) | 12-22 | 3 | 12 | 每次测试，仅完整题集 |
| [ARC-AGI-2 Semi-Private](https://arcprize.org/results/anthropic-claude-opus-5-6) | 12-21 | 21 | 94 | 每道题 |

编程代理主榜共有 79 条。按 AA 发布版本匹配现有档案，排除路由、不可用配置及无法唯一关联的记录。每款只保留同一运行工具下的完整三项成绩，12 款有多个档位，另外 13 款只展示单点。分数为 FrontierCode-AA 2.0（132 题）、Terminal-Bench 4.1（66 题）和 SWE-Atlas-QnA-AA（124 题）的等权平均，每题尝试 3 次。来源字段 `Terminal-Bench v4` 按 v2.1 方法页标为 4.1。API 费用为估计值，代理运行时间以秒保存。档案 CSV 含工具、分项、回退标记和方法链接。带有费用的档位少于两档时，CSV 的三列甜蜜点留空。

同一编程任务下分列 AA 子项组合、Vulcan 和编程代理指数。沿用[上期的边际收益算法](../2026-12-24/README.md#甜蜜点与替代的算法)，每条曲线独立选择。编程代理门槛按本期 57 个配置的分差计算。比较对象包含运行工具，无法单独归因于模型。英文脚本成绩不能推导中文写作表现，Sonnet 5.6 的 ARC 检查点也与上线版有差别。

## 复算与验证

从仓库根目录使用项目配置的解释器运行 `python3 build_report.py` 和 `python3 -m unittest discover -s tests`。构建读取已整理的 JSON，无需外部服务。浏览器验收见[本地验证](../../DEPLOYMENT.md#本地验证)。

如持有本期原始响应，将文件按 [sources.json](sources.json) 的键名存放在同一个目录，使用含 Beautiful Soup 和 PyArrow 的环境运行 `python3 research/2026-12-27/extract.py <原始响应目录>`。脚本核对全部摘要，读取[编辑说明](notes.json)，生成榜单、档位、辅助数据和旗舰对比。[更新与来源索引](addendum.json)和[档案增量](model-profiles-addendum.json)单独维护。原始响应不随仓库或站点分发。
