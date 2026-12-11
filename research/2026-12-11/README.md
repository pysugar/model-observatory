# 2026-12-11 增量核查记录

本期在 12-03 快照（`bb59cce`）之上做**增量核查**，只覆盖 12-03 之后的官方发布、价格与可用性，核查日期按台北时间记录。八张榜单、逐档资料与 169 条实验记录**沿用 12-03 快照，未重新采集**；页面因此分开显示“报告更新 12-11”与“榜单数据核验 12-03”。目录由 35 款增至 **36 款**（新增 Muse Ember 1.1）。

数据文件：[`addendum.json`](addendum.json)，由 `build_report.py` 在 12-03 目录与市场快照之后合并；其 `checked_at` 必须晚于当前研究目录，新增型号 id 不得与既有目录重复。

## 发布、价格与可用性

| 变化 | 本次核实 | 对选型的影响 |
| --- | --- | --- |
| Muse Ember 1.1（12-08） | 每百万输入 / 缓存 / 输出 $0.07 / $0.002 / $0.35，任意上下文同价；上下文与输出上限、minimal–max 档位同 1.0。Model API 免费试用至 12-15 23:59（太平洋时间）。[Meta 定价](https://dev.meta.ai/docs/pricing-rate-limits) · [型号文档](https://dev.meta.ai/docs/muse-ember) | 纳入目录，标为当前推荐版本；1.0 无弃用日期，保留。逐档 AA 资料未入库，模型档案页暂不列 1.1。 |
| Ember 1.1 第三方成绩 | AA 总榜 max 档 41 分、每任务 $0.0773（1.0 max 为 36.09）；AA 同时报告幻觉率 17.4% → 24.2%。[AA 分析](https://artificialanalysis.ai/articles/muse-ember-1-1) | 只作为发布说明引用，未写入 AA 榜单数据；下次全量刷新再入库。 |
| Codex 移除 GPT-5.6 Sol / Terra（12-02） | Codex 中不再可选，旧线程 12-23 起自动切换。[Codex 更新记录](https://learn.chatgpt.com/docs/changelog) | 仅影响 Codex 产品；API 侧弃用安排**未核查**。 |
| Scale AI4Sci-Bench（12-07） | Astra 6.2 high 与 max 同为 24.3%；Fable 5.2 high / max 20.3% / 16.7%；Neon 14.3%（来源未注明档位）。31 题无模型解出。[榜单](https://labs.scale.com/ai4science) · [说明](https://labs.scale.com/blog/ai4sci) | 作为新榜单动态列出，未并入八张榜单。 |
| Qwen4-35B-A3B（12-04）、GLM-5.4 登陆 Bedrock（12-04） | Qwen4-35B-A3B 以 Apache-2.0 开放权重；GLM-5.4 在 Bedrock 向符合条件的企业客户开放。[Qwen](https://huggingface.co/blog/qwen4) · [AWS](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-glm-5-4/) | 不在五厂逐档目录范围；Bedrock 价格**未核实**。 |
| Nano Banana 3（12-08）、Gemini Transcribe 1 / Live 1（12-10） | Google 官方博客发布。[Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/) · [Transcribe 1](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/) | 图像与语音产品，不借用文本模型成绩；价格**未核实**（AI Studio 更新记录读取到旧缓存）。 |

未发现新发布：Anthropic 发布记录 12-01 至 12-10 无新模型；xAI 发布记录最新为 11-19；AA 总榜前 15 名次序未变。

## 未核实与边界

- LiveBench、Arena 本期未重读，日期保持 12-03 快照所记。
- Nano Banana 3、Gemini Transcribe 1、GLM-5.4 on Bedrock 的价格未核实。
- GPT-5.6 Sol / Terra 的 API 弃用时间未核查，只记录 Codex 侧变化。
- 无法从本环境访问线上站点（代理拦截），线上响应头与压缩情况未验证。

## 构建与检查

```
python3 build_report.py
python3 -m unittest discover -s tests      # 84 项通过
node --check report.js
python3 scripts/publish.py build --site-dir /tmp/mo-site
python3 scripts/publish.py check --site-dir /tmp/mo-site
```

Playwright 冒烟脚本（`scripts/smoke.py`、`scripts/v5_smoke.py`）本环境未安装 playwright，未运行；`v5_smoke.py` 已同步页脚日期的新期望值。
