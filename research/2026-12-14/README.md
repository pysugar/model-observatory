# 2026-12-14 增量核查记录

GPT-6.3 Astra 发布第三天，复查各评测站，并核实 DeepSeek 12-14 的新版本。12-03 快照与 12-11、12-12、12-13 增量不变。核查日期按台北时间记录。

| 文件 | 内容 |
| --- | --- |
| [`addendum.json`](addendum.json) | 6.3 Astra 可用性说明、5 个来源、5 条更新记录（含 DeepSeek V4.1 Flash 1214 与 6.3 并入各页） |
| [`aa-v5-patch.json`](aa-v5-patch.json) | AA 总榜补丁：6.3 各档单任务费用与 max 档速度；`apply_aa_v5_patch` 现在也允许改 `cost_usd`，分数与名次仍不动 |
| [`flagship-compare.json`](flagship-compare.json) | 三家旗舰图数据：两种视图沿用 12-13，进度表按 12-14 更新 |
| [`model-profiles-addendum.json`](model-profiles-addendum.json) | 6.3 Astra 档案转正（`graduations`）：改为当前主力、接上 AA 发布版本 `gpt-6-3-astra`，6.2 Astra 改为上一代（`tier_moves`）；3 条新证据 |
| [`aa-v5-release-addendum.json`](aa-v5-release-addendum.json) | 把 6.3 Astra 的 low 到 max 五档并入 AA v5 发布版本序列（整数分、逐档费用、耗时、Token、速度、TTFA；只有 max 有分项）。persistent 记在 `excluded`，不进曲线 |
| [`community-addendum.json`](community-addendum.json) | 6.3 Astra 的社区意见一条，来自 12-12 已核对的论坛帖与 CodeRabbit 原页 |

## 各评测站进度（12-14）

| 评测站 | 有无新数据 | 内容 |
| --- | --- | --- |
| Artificial Analysis | 部分 | 新增逐档单任务费用：low $0.39、medium $1.01、high $1.95、xhigh $2.74、max $6.13、persistent $18.53（页面带星号，未说明）。智能指数仍只有整数，max 64 第 2/111 |
| Vals AI | 无变化 | Vals Index 71.74% 第一（max，$19.70） |
| Arena Agent | 有 | 页面标注 12-12 更新：6.3 Max 1385 ±41 第 2/77（Fable 5.2 Max 1431、Opus 5.5 Max 1361），$4.00 / 任务 |
| Arena WebDev | 只有转述 | 仍是新闻转述的 1829 第一；另有新闻转述 Frontend 子榜 1951 第一，未找回原文链接，未入库。Arena 排行页在本环境的浏览器里被拦截 |
| LiveBench | 有 | 11-06 题集：6.3 总分 85.0 第 2（Gemini 4 Neon 87.4 第 1），$2.757 / 成功任务；页面抬头仍写 11-11 更新 |
| OpenRouter | 有 | 截至 12-13 仍未进周榜前十；新上榜与上升榜第 2（229B tokens） |
| Scale | 无 | 未列 6.3，OpenAI 最新仍是 6.2 Astra |
| Epoch AI | 无 | 读到的页面存档未列 6.3 |

**能力—成本象限与档位曲线仍不变**：AA 已有逐档成本，但综合分仍是整数。按现有规则（象限与曲线只收小数分）6.3 Astra 继续不进这两张图；逐档成本已显示在 AA v5 总榜的费用列。

## DeepSeek V4.1 Flash 1214

- 12-14 发布（[DeepSeek 更新日志](https://api-docs.deepseek.com/updates)），API 名 `deepseek-flash` 指向新版，价格不变；新增并行工具调用与长任务电脑操作。
- 只有厂商自报成绩：Terminal Bench 4.1 39.2→61.1、TB Science 11.3→46.5、SWE-sweep 4.9→13.1、OSWorld V2.1 74.9→83.3。
- 截至 12-14，AA、Vals、Terminal-Bench 榜、LiveBench 都没有 1214 的第三方成绩。
- DeepSeek 属开放权重系列，不在本站目录范围（见主 README 监测范围），只在更新记录里说明；第三方榜单收录后随榜单刷新。

## 构建与检查

```
python3 build_report.py
python3 -m unittest discover -s tests      # 94 项通过
node --check report.js
python3 scripts/publish.py build --site-dir /tmp/mo-site
python3 scripts/publish.py check --site-dir /tmp/mo-site
```

x.com 禁止抓取；build.nvidia.com 的模型卡为空。冒烟测试交给 CI。
