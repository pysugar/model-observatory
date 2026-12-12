# 2026-12-12 增量核查记录

本期在 12-03 快照与 12-11 增量之上做两件事：补入 **GPT-6.3 Astra**（12-11 发布），以及把**仍可在 Codex、Claude Code 或 Antigravity 中选择**的旧型号补回 AA 智能指数 v5 总榜。其余榜单、逐档资料与 169 条实验记录沿用 12-03 快照。核查日期按台北时间记录。目录由 36 款增至 **37 款**；AA v5 总榜由 80 档增至 **106 档**；跨榜对照由 33 款增至 **34 款**。

| 文件 | 内容 |
| --- | --- |
| [`addendum.json`](addendum.json) | 新增 `gpt-6.3-astra` 目录项、6.2 Astra / GPT-6 Astra 角色说明、来源与两条更新记录 |
| [`aa-v5-pages.json`](aa-v5-pages.json) | 12-12 从 AA 页面读取的数值（手工录入）、无 v5 分型号清单及来源 |
| [`build_backfill.py`](build_backfill.py) | 由 12-03 发布序列与上表生成回填行 |
| [`aa-v5-backfill.json`](aa-v5-backfill.json) | 生成结果，由 `scripts/market_snapshot.py:add_aa_v5_backfill` 并入总榜 |

## GPT-6.3 Astra

- **官方规格**（[型号页](https://developers.openai.com/api/docs/models/gpt-6.3-astra) · [指南](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra)）：每百万输入 / 缓存 / 输出 $8 / $0.40 / $40，与 6.2 Astra 相同；>272k 整次 $16 / $0.80 / $60。新增缓存写入费：30 分钟 $10、12 小时 $20（>272k 为 $20 / $40）。1.05M 上下文、最大输入 922k、输出 128k，知识截止 2026-05-18；文本、图像、音频输入。low–max 五档，另有 persistent 模式（单任务最长 24 小时，不设档位）。Batch 半价、Fast ×2；不支持 ultrafast 与 Pro 模式。
- **AA v5.0.2**（[发布页](https://artificialanalysis.ai/models/releases/gpt-6-3-astra)）：max 64、persistent 63、xhigh 62、high 61、medium 57、low 43，**只有整数**；max 每任务 $6.13、64 tok/s。页面的分项评测属于 persistent 档，已只记在该档；其余档无分项与费用。
- **Codex 用量**（[计费页](https://learn.chatgpt.com/docs/pricing)）：Plus / Business 每 5 小时估算 18–150 条，6.2 Astra 为 6–50 条，GPT-6 Astra 5–45 条。这是 6.3 Astra 单独的额度区间，不是对所有型号的加倍。

因为没有小数分和逐档费用，6.3 **未进入**档位曲线、能力—成本象限与模型档案；总榜里的配置标为“整数分”。

## AA v5 回填范围

可选范围按 12-12 读取的官方选择器页确定：[Codex](https://learn.chatgpt.com/docs/models)、[Claude Code](https://code.claude.com/docs/en/model-config)（旧型号按完整 ID 可选，取目录中 API 仍为 Active 的型号）、[Antigravity](https://antigravity.google/docs/models)。claude.ai 网页端的选择器清单没有找到公开页面，未单独核对。

| 型号 | 回填 | 数据来源 |
| --- | --- | --- |
| GPT-6 Astra | 5 档（max 56.85） | 12-03 发布序列；max 档 Omniscience 准确率 / 不幻觉率取 AA 页面，已验证能复算序列中的合成指数 |
| GPT-6.1 Sol | 5 档（max 54.66） | 同上 |
| Claude Fable 5.1 | 5 档（xhigh 50.04 最高，均含回退） | 同上 |
| Gemini 3.8 Flash | 3 档（high 30.70） | 同上；low 档无费用 |
| Claude Opus 5 | max 44（整数） | [AA 发布页](https://artificialanalysis.ai/models/releases/claude-opus-5)；其他档无分 |
| Claude Haiku 4.5 | 推理 7（整数） | [AA 型号页](https://artificialanalysis.ai/models/claude-4-5-haiku-reasoning)；非推理档无分 |

非 max 档的 Omniscience 拆分 AA 页面不提供，记为空值；其余 8 项分项取自发布序列。

**AA v5 没有综合分、因此不补**：Claude Fable 5、Sonnet 5、Opus 4.8 / 4.7 / 4.6、Sonnet 4.6，Gemini 3.7 Flash、3.6 Flash、3.1 Pro Preview（逐一读取的页面见 `aa-v5-pages.json` 的 `no_v5_score`）。GPT-6 Luna 已在 12-03 总榜内。

## 未核实与边界

- 回填行的费用与速度沿用 12-02 序列，以便与档位曲线一致。AA 页面现值已有变化：GPT-6 Astra max $6.24 → $7.09、44 tok/s；GPT-6.1 Sol max $1.27 → $1.46；GPT-6 Luna max $0.15 → $0.20。本次未改，下次全量刷新时统一更新。
- 本环境无法直连 artificialanalysis.ai（代理拦截），AA 数值来自页面存档副本，未能运行 `research/2026-12-03/refresh_aa.py`。
- “本期要点”与“按任务类型选型”的编辑性文字仍基于 12-03 逐档数据，未改写为 6.3 Astra。
- 能力—成本象限的横轴是 AA 每任务加权成本（按 API token 单价 × 实际 token），不反映订阅额度。

## 模型档案占位（12-12 下午）

GPT-6.3 Astra 发布次日，AA 还没有逐档成本，档案页先占位，等评测补齐再换成实测曲线：

- 新档位层级“新发布 · 档案占位”，排在“当前主力”之后；6.2 Astra 仍是“当前主力”，直到 6.3 有逐档数据。
- `aaRelease` 为空，所以选档速查、甜蜜点、避坑和替代表都不含 6.3；档案页顶部显示“暂定”说明。
- 证据 7 条，均于 12-12 打开原页核对：AA 发布页整数分、OpenAI 发布页（厂商自报，表内未注明档位）、迁移指南、persistent 推理指南、Vals 首测（推荐从 high 起步）、CodeRabbit 代码审查首测、OpenAI 开发者论坛早期反馈（个人报告，未复现）。
- 冻结的 `2026-12-03/model-effort-profiles.json` 未改动。

## 构建与检查

```
python3 research/2026-12-12/build_backfill.py
python3 build_report.py
python3 -m unittest discover -s tests      # 86 项通过
node --check report.js
python3 scripts/publish.py build --site-dir /tmp/mo-site
python3 scripts/publish.py check --site-dir /tmp/mo-site
```

Playwright 冒烟脚本本环境未安装 playwright，未运行。
