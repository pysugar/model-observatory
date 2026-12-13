# 2026-12-13 增量核查记录

GPT-6.3 Astra 发布第二天，各评测站陆续给出结果。本期补入这些第三方数据，并新增“三家旗舰”对比图（OpenAI / Anthropic / Google 当前旗舰，附 Opus 5.5 作对照）。12-03 快照与 12-11、12-12 增量不变。核查日期按台北时间记录。

| 文件 | 内容 |
| --- | --- |
| [`addendum.json`](addendum.json) | 6.3 Astra 可用性说明、7 个来源、4 条更新记录 |
| [`aa-v5-patch.json`](aa-v5-patch.json) | AA 总榜补丁：6.3 max 档分项（取自 AA 12-11 解读文章）与各档速度；由 `scripts/market_snapshot.py:apply_aa_v5_patch` 并入，只允许改速度与分项 |
| [`flagship-compare.json`](flagship-compare.json) | 三家旗舰图的数据：第三方评测视图（AA、Vals）、OpenAI 自报视图、各评测站进度表 |
| [`model-profiles-addendum.json`](model-profiles-addendum.json) | 6.3 Astra 占位档案的说明更新与 4 条新证据 |

## 各评测站进度（12-13）

| 评测站 | 有无新数据 | 内容 |
| --- | --- | --- |
| Artificial Analysis | 部分 | 智能指数仍只有整数（max 64、persistent 63、xhigh 62、high 61、medium 57、low 43）；只有 max 有成本（$6.13 / 任务）。新增 max 档分项与各档速度、耗时 |
| Vals AI | 有 | Vals Index v2.3 第一（71.74%，$19.70 / 任务，max 档）；Terminal-Bench 4.1、TB-Science、Code Migration 均第一；博客给出逐档 Index（low 56.3 → max 71.7），建议从 high 起步 |
| LMArena WebDev | 只有转述 | 新闻转述 Arena 的帖子：6.3 Max 1829 第一，Opus 5.5 1817、Fable 5.2 1815。Arena 页面本环境打不开，未核原页 |
| LMArena 文本 / Agent | 未确认 | 页面打不开 |
| OpenRouter | 有 | 截至 12-11 未进周榜前十；新晋热门第 3（16.3B tokens） |
| Scale | 无 | HLE Diamond 榜未列 6.3；其他榜只拿到旧存档 |
| LiveBench | 无法读取 | 页面需 JavaScript 渲染 |
| CodeRabbit | 无新页 | 12-12 档案已收录首测 |

**能力—成本象限与档位曲线不变**：AA 仍未公布小数分和逐档成本，6.3 Astra 继续不进入这两张图。

## 三家旗舰对比图

用户提供的 X 帖子与配图本环境无法打开（站点禁止抓取），配图很可能是 OpenAI 发布页的四模型对比表。本图按站点风格重做：

- 每个评测一组横条，四个模型各一行，0–100 刻度，组内最高者标“最高”，条后注每任务成本与档位；Opus 5.5 用斜纹表示对照。
- **第三方评测**视图：AA 智能指数、Vals Index、Terminal-Bench 4.1、FrontierCode、TB-Science、HLE-Diamond、CritPt、AutomationBench。AA 数值直接引用总榜行，不另抄。6.3 只有整数的标 §；AA 未公布 6.3 max 档 TB 4.1，用 persistent 档值并标 ◇。
- **OpenAI 自报**视图：逐行转录发布页表格（9 项），与第三方视图分开，不混排。
- 两处出入已记在数据里：OpenAI 表的 Vals 成本 $15.94，Vals 页面为 $19.70；OpenAI 表 Fable 5.2 的 TB 4.1 为 65.8，AA 序列为 61.62。

## 构建与检查

```
python3 build_report.py
python3 -m unittest discover -s tests      # 91 项通过
node --check report.js
python3 scripts/publish.py build --site-dir /tmp/mo-site
python3 scripts/publish.py check --site-dir /tmp/mo-site
```

本环境无法直连 AA、Vals、Arena 等站点（代理拦截），数值来自页面存档副本。Playwright 浏览器无法安装，冒烟测试交给 CI。
