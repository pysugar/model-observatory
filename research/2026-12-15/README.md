# 2026-12-15 模型观测站复核记录

保留 [12-03 基线](../2026-12-03/README.md)、[12-12 记录](../2026-12-12/README.md)和 [12-14 首批档位数据](../2026-12-14/README.md)。12-12 的名次笔记晚于原表快照。12-15 从原始数据重新提取可验证的行，并保留各来源的独立时间。核验日与模型入榜日分别记录。

[来源清单](sources.json)按响应记录 URL、读取时间、SHA-256 与可得的 Last-Modified。原始响应只用于本地核对。站点离线构建只读结构化文件，前端不会请求评测网站。

## GPT-6.3 Astra

[发布说明](https://openai.com/index/introducing-gpt-6-3-astra/)与 [API 模型卡](https://developers.openai.com/api/docs/models/gpt-6.3-astra)给出 12-11 发布和原生档位。[AA 模型页](https://artificialanalysis.ai/models/gpt-6-3-astra)与[总榜](https://artificialanalysis.ai/leaderboards/models)按同一个模型配置 ID 对照。采用 [v5.0.2 方法](https://artificialanalysis.ai/methodology/intelligence-benchmarking)，其他型号沿用各自读取日。新配置明细在 [AA 增量](aa-v5-release-addendum.json)。

| effort | low | medium | high | xhigh | max |
| --- | ---: | ---: | ---: | ---: | ---: |
| AA 智能指数 | 43.24 | 57.24 | 61.05 | 62.17 | 64.03 |

- 保留原始小数做排序，显示两位；2026-12-14 的整分回归另测。persistent 为独立模式，62.96 单列。五档都有九项底层测试。AA-Briefcase 使用 Elo，其他指标保留来源单位。Omniscience 指标与总榜的准确率、不幻觉率分开。医疗行业指数仅 max 已有值。
- 档案中的九类任务与 AA 九项测试口径不同。七类来自 AA 综合与任务视图，写作来自 [ToneBench 原始 JSON](https://benchmark.towardsai.com/data/leaderboard.json) 的 12-14 23:14 UTC 版本。[写作增量](writing.json)只纳入完整的 10 项 × 5 次记录，medium 和 max 的 Writing Score 为 85.26、85.62，Elo 为 2230.5、2216.8，区间重叠。用本轮 Writing Score 的分差计算边际收益，不与 10 月样本拼接。档案覆盖 8/9。缺同协议 OSWorld 2.0 电脑操作；未补造 [Vulcan](https://vulcanbench.com/) 23 题结果。
- [Vals](https://www.vals.ai/models/openai_gpt-6.3-astra) 的 Index 为 71.74，核对时排第 1/32。Terminal-Bench 4.1 分别记录 AA max 66.16%、[榜单 Codex max](https://www.tbench.ai/leaderboard/terminal-bench/4.1) 68.18%、Vals 71.72% 与 OpenAI 自报 67.3%。[OpenRouter](https://openrouter.ai/rankings) 新上榜与上升榜只记在笔记中，保留原有滚动七日用量榜。
- 标准预算按 272,000 输入 token 边界计算。超过后整次改用长上下文费率。缓存、推理与可见输出分别参与计价。未用 API 单价重算榜单成本，也未把其他版本的档位建议转给 6.3。

## Arena 与 Scale

[Arena 数据集](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/8e9e86d276a5d1c4cce4e28798bf0d486053e2af)固定到修订 8e9e86d，读各自的 leaderboard_publish_date。

| 评测 | 原榜日期 | 6.3 记录和限制 |
| --- | --- | --- |
| [Text](https://arena.ai/leaderboard/chat/text) | 11-22 | Style Control 保留原始行。普通、风格控制与事实性数据都未列 6.3，榜单早于发布。 |
| [WebDev](https://arena.ai/leaderboard/code/webdev) | 12-13 | max 第 1，1951.28 ± 21.81，1,576 票。HTML、React 两个子榜均第 1。替换早期 1829 的转述。 |
| [Agent Arena](https://arena.ai/leaderboard/agent/models/gpt-6.3-astra-max-uaqj) | 12-12 | max 第 2，agent_capability 为 1385.47 ± 41.36，3,449 场。网页共 77 款，公开数据集 76 款。agent 表中的 IPS 为 0.28394，4,631 场，任务费用中位数 $4.0037。不同样本不合并。 |

12-15 对照 Scale 的 [HLE Diamond](https://labs.scale.com/leaderboard/hle-diamond)、[HSS](https://labs.scale.com/leaderboard/hss)、[MultiChallenge Large](https://labs.scale.com/leaderboard/multichallenge?tab=large)、[RLI](https://labs.scale.com/leaderboard/rli)、[SWE Pro Full](https://labs.scale.com/leaderboard/swe_bench_pro_public_v2?tab=full) 和 [Hard](https://labs.scale.com/leaderboard/swe_bench_pro_public_v2?tab=hard)。分别核对 36、38、41、26、18、18 条，六榜均未见 6.3。这一结论仅限已检查页面，榜单没有统一发布日期。旧六榜摘录保留原核验日。

## LiveBench 2.0

[原站](https://livebench.ai/)页头仍为 11-11。[前端配置](https://livebench.ai/static/js/main.e1431949.js)所用题集为 11-06。12-15 核对[分数](https://livebench.ai/data/20261106/table.csv)、[权重](https://livebench.ai/data/20261106/categories.json)及[成本](https://livebench.ai/data/20261106/cost.csv)。逐行入榜日未披露。以原站配置标注版本与 effort，按未取整加权值复算原表顺序。48 条中选录 38 条。跨榜矩阵只对列内覆盖的型号排名。

| 版本及 effort | 加权分 | 长程代理 | 设计 | 编程 | 浏览 | 数据 | 研究 | 推理 | 每成功任务 USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra max | 85.0 | 74.4 | 84.3 | 89.1 | 96.6 | 82.9 | 86.8 | 90.1 | 2.757 |
| DeepSeek V4.1 Flash 1214 max | 72.6 | 45.8 | 77.4 | 81.1 | 70.8 | 79.4 | 82.4 | 91.1 | 0.151 |

长程代理权重 2，设计与编程各 1.5，其余各 1。总分为加权平均，费用为各项费用合计除以对应题数和未取整成功率。原表中 6.3 排第 2。没有用历史 1017 行填充 1214。见 [各榜增量及分项](boards.json)。

## DeepSeek V4.1 Flash 1214

[官方发布](https://api-docs.deepseek.com/news/news261214/)日期为 12-14。对照[更新记录](https://api-docs.deepseek.com/updates)及[官方模型卡](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214)，厂商自测的 effort 保持为空。

| 厂商项目 | 原表分数 | 口径 |
| --- | ---: | --- |
| Terminal-Bench 4.1 | 61.1 | Claude Code |
| Terminal-Bench Science 0.1 | 46.5 | Claude Code |
| SWE-sweep | 13.1 | Claude Code |
| OSWorld V2.1 | 83.3 | 官方离线 82 题 |
| THU-ResearchMath | 65.7 | 清华大学私有 65 题 |

[推理文档](https://api-docs.deepseek.com/guides/thinking_mode)中的 high 为 API 默认值。[价格与规格](https://api-docs.deepseek.com/quick_start/pricing)对应当前 deepseek-flash 别名，1M、384K 按十进制保守估算，未单列最大输入。预算默认峰时，非峰时手动切换为半价，不自动推算节假日。没有可核的 1214 AA 同版测量，未给出该版本的跨档推荐。

## 复核与维护

- [目录、来源与更新](addendum.json)、[档案证据](model-profiles-addendum.json)、[旗舰对照](flagship-compare.json)由构建器按日期合入。历史 169 条实验记录和 v4.3.2 保持独立。
- [提取脚本](extract.py)的唯一参数是本地归档目录。文件名用来源清单的键名。重放时逐份校验 SHA-256，并核对 AA 两处记录的 ID、分数与成本、Arena 修订及日期、LiveBench 版本及 Scale 当前分页。只写本目录的三个派生 JSON。动态网页会变化，其他日期的响应不能覆盖本次快照。常规构建和测试无需归档目录。
- 从仓库根目录运行项目环境中的 `build_report.py`、`-m unittest discover -s tests`、`scripts/publish.py build`、`scripts/publish.py check` 和 `scripts/smoke.py`。新增测试覆盖原始单位、独立样本、空值、日期、档案与导出、价格阈值、三种宽度及多选图表。发布流程见 [部署说明](../../DEPLOYMENT.md)。
