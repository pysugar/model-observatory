# 模型观测站 · Model Observatory

打开 [model-capability-cost.html](model-capability-cost.html)。这是包含数据、样式和脚本的单文件报告，可直接离线打开，无需安装依赖或联网加载。

在线报告：<https://models.localgpt.net>。静态发布、跨 macOS/Linux 验证、GitHub Actions、公开产物边界与回滚步骤见 [DEPLOYMENT.md](DEPLOYMENT.md)。发布使用独立 `dist/` 白名单，研究结论保持不变。

页面底部显示环境、分支与可点击的短 commit；存在实际 tag 时一并显示。版本来源和实测记录见 [发布与验收记录](RELEASES.md)。

原生 PR 预览及 `preview` Environment 配置见 [PREVIEWS.md](PREVIEWS.md)；按需研究与独立轻量复核见 [RESEARCH_WORKFLOW.md](RESEARCH_WORKFLOW.md)；已验证版本与回滚见 [RELEASES.md](RELEASES.md)。原生 PR 预览已启用，创建/更新/清理权限 smoke 已通过；定时 LLM 调用和自动合并仍未开启。正式环境已切换为 `release`；旧 `cloudflare-preview` 保留备用，记录见 [环境迁移](RELEASE_ENVIRONMENT.md)。

## 独立模型工作台

直接访问 [模型工作台](https://models.localgpt.net/workbench)。首页和工作台不互相加载或注入导航。两页仅在构建时使用同一份公开数据，脚本、样式、交互状态和脚本执行白名单各自独立。

- 选择架构、实现、调试、审查、长时执行或阅读仓库，再指定优先级和可用工具。均衡、质量策略见 [任务预设](workbench/defaults.json)。速度和 API 成本按候选配置的已知实测值排序。预设是试用建议，不能从总分直接推导任务成功率。
- 可临时改选，或按任务、优先级与本地范围固定首选。停用某一工具后保留其首选设置。自定义网关和本地模型只填显示信息，无法套用其他运行工具的分数。仅限本地时没有符合条件的配置就停止推荐。
- 评测来源为 AA 编程代理指数 v2.1。回退标记与实际触发分开记录。人工记录 API 实付费用或指定订阅窗口的已用额度增量，未知值留空。工作台不读取账户、不连接模型、不自动上传。
- 偏好使用独立的 localStorage 键，工程记录使用单独的 IndexedDB 数据库。存储仅在当前浏览器的同一来源下可见。站点页面公开，浏览器同源存储不能当作私密隔离。请勿录入凭据或敏感信息。清理浏览器数据或更换设备前，分别导出偏好与记录 JSON。

独立构建运行 `python3 scripts/workbench.py`，从仓库的离线 `report-data.json` 生成 `workbench.html`。正式构建运行 `python3 scripts/publish.py build`，从本次构建生成的数据提取快照。源文件见 [workbench/](workbench/)。测试使用 Node 24 和 Python，浏览器验收路径见 [DEPLOYMENT.md](DEPLOYMENT.md)。

## 项目毕业与维护入口（2026-10-26）

本项目已从孵化阶段毕业，以 **Model Observatory / 模型观测站** 独立维护。仓库为 [pysugar/model-observatory](https://github.com/pysugar/model-observatory)，标准 SSH 地址为 `git@github.com:pysugar/model-observatory.git`。

各机器可以把仓库放在任意目录。本文命令从仓库根目录执行，文件引用使用相对路径；需要定位根目录时使用 `git rev-parse --show-toplevel`。离线报告入口仍为 `model-capability-cost.html`。

本机 checkout 路径、Python 解释器和 SSH 账号别名记录在各机器自己的 `LOCAL_CONTEXT.md` 中，该文件由 `.gitignore` 排除。开始任务时读取 [AGENTS.md](AGENTS.md)，并在存在时读取本地上下文。每台机器维护自己的环境信息，无需统一绝对路径或 SSH 别名；保留该 checkout 已配置的 `origin`，变更前核实用户要求与账号路由。

工程入口和功能决策维护在本页，跨机器协作规则见 [研究与协作边界](RESEARCH_WORKFLOW.md#当前维护入口与执行边界2026-10-26)，发布事实维护在 `RELEASES.md`。

## 当前研究版（2026-12-27）

[离线报告](model-capability-cost.html)收录 **41 款模型、41 份档案、8 张榜单共 357 行**。跨榜对照覆盖 42 款型号，来源索引有 221 条。测量日期、费用口径和复算见 [12-27 研究记录](research/2026-12-27/README.md)。

- 模型档案新增 AA 编程代理指数 v2.1 的 25 款模型、57 个配置。档案 CSV 可查运行工具、回退、三项成绩、费用和代理耗时。编程任务的升档提醒按评测分组。
- 旗舰对比并列展示编程代理指数、Terminal-Bench 4.1 原榜与 AA 终端复测，分别标注配置。Astra 6.3 的跟踪表补入 Epoch ECI 和 Vending-Bench 3。
- AA 智能指数 v5.1.1 新增 Ling 3.3 Flash，选录 99 个配置。Arena Text 更新至 12-24，WebDev 和 Agent 更新至 12-23。Opus 5.6 high 在后两榜分别位列第二、第四。
- ToneBench 更新至 12-26，OpenRouter 七日用量截至 12-25。LiveBench 仍用 12-16 题集，Scale 六张专项表成绩未变。价格和社区记录沿用各自核验日期。

## 上一期研究版（2026-12-24）

[离线报告](model-capability-cost.html)收录 **41 款模型、41 份档案、8 张榜单共 354 行**，来源索引有 201 条。数据口径、算法与限制见 [12-24 研究记录](research/2026-12-24/README.md)。

- 新增 Claude Opus 5.6 与 Sonnet 5.6 的规格、五档成绩和档案，两款 5.5 转为上一代。
- 分任务选档卡移到档位表之前。每张卡列出甜蜜点的分数和费用、升到该档与停在该档的依据，以及全厂商范围内的更优替代。
- ToneBench、Vals Index 和 ARC-AGI-2 的逐档曲线统一读取 `effort-series.json`，与 AA 用同一套甜蜜点算法。
- AA 更新到 v5.1.1，选录 98 个配置，逐档视图覆盖 21 个版本的 81 档。Arena、LiveBench、Scale 与 OpenRouter 同步复核。

## 更早一期研究版（2026-12-21）

[离线报告](model-capability-cost.html)收录 **39 款模型、39 份档案、8 张榜单共 343 行**，其中 38 款进入跨榜对照，来源索引有 183 条。各榜的测量日期、配置、选录范围和复算方法见 [12-21 研究记录](research/2026-12-21/README.md)。

- AA 切换到 v5.1。选录 93 个配置，逐档视图覆盖 19 个发布版本的 69 档。物理项换成 FrontierPhysics，自动化和 PDF 项同步换版。未公布新版成绩的型号留空，旧版分数保留在历史快照。
- 新增 Gemini Helium 的五档成绩、规格和标准价，补入 Muse Ember 1.1 的 max 档，以及 DeepSeek V4.1 Flash 1214 的 high、max 两档。1214 与 1017 各自列示。
- Arena 三榜更新到 12-18，LiveBench 采用 12-16 题集，OpenRouter 周用量截至 12-19。复核 Scale 六张专项表、Vals Index 和 ToneBench。各站独立计算费用，厂商自测另列。
- 默认视图与历史视图都能查看 OSWorld 原始 15 个测量点。Helium 的 minimal 单列，Luna 和 Terra 的 non-reasoning 与 low 仍按相邻档位比较。

构建时 `CURRENT_RESEARCH` 指向 12-03 目录与档案基线，`ADDENDA` 和 `PROFILE_ADDENDA` 按日期合并增量。`BOARD_REFRESH` 指向完整评测快照，12-12 至 12-15 的旧版 AA 补丁只在历史回归测试中使用。发布记录独立维护在 [RELEASES.md](RELEASES.md)。

## 更早一期研究版（2026-12-15）

本期目录 38 款，模型档案 37 款，八张榜单选录 356 行，来源索引 164 条。保留 12-03 基线及此前各日增量。详见 [12-15 研究记录、原始来源和复算方法](research/2026-12-15/README.md)。

- GPT-6.3 Astra 更新 AA v5.0.2 五档的原始精度与分项，persistent 单列。结合 ToneBench 两档写作，档案覆盖 8/9 类，同协议电脑操作仍缺。更新 Arena WebDev、Agent Arena 与 LiveBench 表，Text 与 Scale 说明未收录范围。
- DeepSeek V4.1 Flash 1214 单列官方自测与 LiveBench max 的七项结果。1017 保留旧版身份。预算计算默认峰时，可切换非峰时。
- 查询空结果显示日期、覆盖范围和来源。主要对比图默认三款，可多选高亮、展开全部或恢复默认。长距离跳转聚焦目标，版本级建议缺失时在选择器旁提示。

## 基线及增量（2026-12-03 至 12-14）

12-14 的 AA 整数与当时档案状态详见 [12-14 记录](research/2026-12-14/README.md)。12-15 的独立增量记录了 v5.0.2 最后一次复核。

本期覆盖 **35 款目录模型、33 款跨榜对照型号与 110 条索引来源**，八张榜单共选录 **317 行**。数据口径、原始来源、复算与验证见 [12-03 研究记录](research/2026-12-03/README.md)，可直接打开[离线观测站](model-capability-cost.html)。本节记录本期研究内容，线上版本以[正式版本清单](https://models.localgpt.net/version.json)为准。

**12-11 增量核查**：在 12-03 快照上补入 12-03 之后的发布、价格与可用性（新增 Muse Ember 1.1，目录 36 款），八张榜单沿用 12-03 数据；见 [12-11 记录](research/2026-12-11/README.md)，数据由 [addendum.json](research/2026-12-11/addendum.json) 经 `build_report.py:apply_addendum_catalog` 合并。

**12-12 增量核查**：补入 GPT-6.3 Astra（目录 37 款），并把仍可在 Codex / Claude Code / Antigravity 选择的旧型号补回 AA v5 总榜（共 26 档，总榜 106 档）；见 [12-12 记录](research/2026-12-12/README.md)。`build_report.py` 按 `ADDENDA` 依次合并各期 addendum，v5 回填行由 `scripts/market_snapshot.py:add_aa_v5_backfill` 并入总榜并重算跨榜对照的 AA v5 列。同日为 GPT-6.3 Astra 加了模型档案占位（`research/2026-12-12/model-profiles-addendum.json`，经 `PROFILE_ADDENDA` 合并）：只汇总已核对的厂商说明、第三方首测与社区早期反馈，档案页标“暂定”，不造逐档曲线。

- **价格与可用性**：Carbon / Argon 已恢复 $4 / $20，GPT-5.6 Sol 当前为 $5 / $30，缓存与长上下文费率同步更新。预算默认采用当前价，保留历史优惠对照与 Flash 3.8 的 12-31 优惠结束后情景。Argon 已弃用，12-15 起 AI Studio 不再可选、API 自动转向 Carbon；保留当前可调用状态及旧成绩，提示迁移后的用量与延迟差异。Sonnet 4.5 已退役，不再进入当前候选、替代推荐或可调用预算；Opus 4.5 标注 2027-01-22 计划退役。
- **发布与跨厂参照**：补入 Amazon Ergo 1.0、Step 5 正式版和 GLM-5.4 的 API 可用性；Step 5 与 Preview 分开，GLM-5.4 综合成绩缺测留空。Gemini 4 Live / Translate 作为实时语音更新列出，不混入通用基准。
- **多源评测**：AA v5.0.2 综合分与任务费用未变，30 档 Briefcase Elo 小幅调整。Arena 保留 11-22 / 11-23 测量日期，LiveBench 保留 11-06 题集并补入 Ergo，Scale HLE Diamond 选录 35 项，OpenRouter 更新至 12-01。未披露的代理框架不继承旧标注。

## 上一期研究版（2026-11-28）

本期覆盖 **35 款目录模型、30 款跨榜对照型号和 103 条索引来源**。八张榜单共选录 312 行，含保留原日期的 AA v4.3.2 历史榜。可直接打开[离线观测站](model-capability-cost.html)，或查看[本期来源、日期和复算方法](research/2026-11-28/README.md)。

- AA 更新至 v5.0.2。终端任务采用 Terminal-Bench 4.1，FrontierCode-AA 2.0 也重新评分。编程任务图、逐档比较、选型文字和 CSV 已按新成绩重新计算。
- 新增 GLM-5.4 的发布与访问范围、GPT-6.2 聊天与医疗配置，以及 Inkling 2 Small / Mini 的独立成绩。腾讯 Hy4 的能力分和 Hy4 flash 的平台用量分别列在对应型号下。
- Arena、LiveBench、Scale SEAL、Vals、ARC Prize 和 OpenRouter 各自保留评测日期、范围与单位。跨榜对照按原始精度排名，同分并列，缺测留空。
- 价格日历与预算工具区分 Google 已公布的 12 月价格和 GPT-5.6 Sol 尚待公布的费率。跨榜对照与证据页分别链接到 Model Factbook 的型号辨识与模型卡阅读指南。

## 上一期研究版（2026-11-21）

从[离线观察站](model-capability-cost.html)查看本轮变化。报告覆盖 **35 款目录模型、26 款跨榜对照型号、94 条索引来源**。本期新增的模型档案证据包括 LiveBench、Scale、Vals、Epoch、METR 和 OpenAI 的 MedChemBench。榜单日期、协议、费用单位、采集脚本及复算入口见 [11-21 研究记录](research/2026-11-21/README.md)。

11 月 21 日上线评测与价格更新，11 月 22 日上线科学与编程图表。两次发布的提交、正式产物和双入口验收见 [PR #50 与 #51 发布记录](RELEASES.md#2026-11-22-pr50-与-pr51-模型评测与能力图表)。

- LiveBench 的 11-06 题集补入 Gemini 4 Neon。它以 87.4 分居首，每成功任务 $2.654。Fable 5.2 和 GPT-6.2 Astra 均显示 84.9 分，分别为 $9.850 和 $1.941。
- Arena 的 Text、WebDev、Agent 榜分别更新至 11-19、11-20、11-18。Scale 六张专项榜已重新读取，保留测试档位、运行环境及来源并列名次。
- AA v5 本期选录 76 个配置。Argon high 仍为 50.41 分，但 AA 改用常规价后，每任务费用升至 $9.9466。价格预算按 Google 11-30 前的优惠价与 12-01 起的常规价分期显示。
- Qwen4-Max 已补入跨厂对照。GPT-Live-1.1 实时语音与 Genie 4 世界模拟的进展和计价列在“本期更新”。社区实践沿用 [11-19 原页核对记录](research/2026-11-19/community-consensus.json)。
- 「分项能力 → 能力指数对比」可切换六个行业指数和「基础测试 · 科学与编程」。AA v5 总分来自九项基础测试，六个行业指数各有自己的权重。科研终端任务（15%）、物理难题（10%）、代码库编程（15%）和终端执行（10%）合占总分的 50%。每个版本的代表档按综合分选定，各列再按当前范围独立排名。模型明细和 CSV 可查看原始百分比、权重和加权贡献估算。

## 上一期项目状态（2026-11-19 Gemini 4 Neon、多机构评测刷新与社区最佳实践补全）

[PR #48](https://github.com/pysugar/model-observatory/pull/48) 已合并并正式发布，main 合并提交为 `0620a22891d7eefba18ff7f4e97a3d1b20150e35`；CI 与预览验证通过后按用户要求直接合并，未做预览页面人工复核，正式双入口核验通过，详见 [PR48 发布收束](RELEASES.md#2026-11-19-pr48-gemini-4-neon-与多机构评测刷新正式发布收束)。

本轮基于 `1de7609`（PR #47 合并后）完成 2026-11-19 全量数据重读与报告更新，活动输入切换至 `research/2026-11-19/`（`build_report.py:CURRENT_RESEARCH`），详见 [11-19 研究记录](research/2026-11-19/README.md)。

- **新模型与价格复核**：新增 **Google Gemini 4 Neon**（`gemini-4-neon`，2026-11-18 发布，1M 统一上下文、$3 / $0.15 / $15 全上下文统一价、`low / medium / high（默认）/ xhigh`）。目录与档案扩为 **35 款模型**，来源索引扩为 **78 条**。核实 **GPT-5.6 Sol** 优惠价（$4 / $20）官方延长至 **2026-11-30**；Carbon / Argon 优惠仍至 11-30；补充 GPT-6.2 Responses API `developer` 首条消息保缓存与 Background mode（2h −30% / 8h −40%）规则。
- **多机构评测刷新**：AA v5 刷新为 **26 个发布版本 / 87 个配置**（五家主力 22 版 / 83 档，榜单 75 行），Neon xhigh 61.40（并列第三 / $6.44 / ~110 tok/s）、high 59.62（$3.74，GDP.pdf 33.4%）。Arena 官方数据集（`b9863c6`）**Text / WebDev / Agent 三榜全部刷新至 2026-11-18**：Text 榜 Google 包揽前三（Carbon / Argon / Neon），WebDev 榜 GPT-6.2 Astra #3 / Neon #6 / Sol 6.2 #8，Agent 榜 Fable 5.2 #1（0.2742）/ Opus 5.5 #2 / Neon #3（0.1841）；跨榜对照扩为 **25 款重点型号**。Scale HLE Diamond 扩为 21 项并固化 SEAL **HSS / MultiChallenge / Remote Labor Index（RLI）** 专项前十；LiveBench 重读 11-06 题集确认至 11-19；OpenRouter 周用量刷新至 11-18。AA Coding Agent Index（Neon 59 / Ember 46）、Vals Index v2.2（Fable 5.2 71.31% / Neon 70.87%）与 Terminal-Bench 4.0（11-18）作为档案文字证据入库（共 28 条）。
- **社区最佳实践与界面升级**：社区声音新增 8 条原页核对条目至 **34 条 `source-checked`**，实现五厂全部当前主力型号（`tier: "main"`）**100% 覆盖**；`maxEffortScenarios` 增至 10 条（纳入 Kernel.dev 实证的 Carbon 轨迹过审与 GPT-6.2 前缀变更缓存失效），`workPhases` 补充只读 Orchestrator 规划、静态前缀缓存、跨家族异构复核与 5 轮收敛检查点。概览页新增 `data-aa-version="v5"` 版任务选型、四层多 Agent 分工与研究写作表（同时保留 `data-aa-version="v4"` 历史表格原样），`buildPageToc` 过滤非活动版本标题避免目录重复。

本地验证：79 项单元测试、离线构建与 `publish.py check`、Chrome 全量 smoke（1440 / 390 / 320 / 305）均已通过；日志与截图在忽略目录 `test-results/refresh-2026-11-19/`。

## 上一期项目状态（2026-11-18 晚间 GPT-6.2 首日评测与风评，已正式发布）

[PR #44](https://github.com/pysugar/model-observatory/pull/44) 已合并并正式发布，main 合并提交为 `41663a8a28e46f9e16fc4acebca26ea111e185b0`；CI 与预览验证通过后按用户要求直接合并，未做预览页面人工复核，正式双入口核验通过，详见 [PR44 发布收束](RELEASES.md#2026-11-18-pr44-gpt-62-首日评测与风评正式发布收束)。

在上午版（PR41 / PR43）之上，按同日晚间的公开信息补充，活动输入为 `research/2026-11-18-pm/`，详见 [11-18 晚间研究记录](research/2026-11-18-pm/README.md)。

- **第三方评测**：AA 分数不变，补齐 Sol 6.2 五档任务费用；AA 改按 12-01 常规价计算 Carbon，任务费用升约四成（官方优惠仍至 11-30，Argon 仍按优惠价）。LiveBench 11-06 题集追加 GPT-6.2（Astra 84.9 与 Fable 5.2 并列第一，Sol 6.2 80.3 低于 6.1 Sol）；Arena WebDev / Agent 更新到 11-15，Scale 新增 Muse Ember，OpenRouter 更新到 11-17，三者都还没有 GPT-6.2。AA Coding Agent Index、Vals Terminal-Bench 与 ARC Prize 结果作为档案里的文字证据，不进计算。
- **风评**：社区声音新增 3 条（早期测试者反馈、系统卡 Blocker Deception、HN 讨论），均对照原页；X 原帖与 Every 原文无法直接读取，按 VentureBeat 转述并注明。
- **页面修正**：本期更新栏不再重复 AA 变更说明与快照第一条；“更优替代”没有带费用档位时（如 v4 视图下的 GPT-6.2）仍显示社区声音；证据表规格行更正为 34 型号。

本地验证：79 项单元测试、离线构建与产物检查、Chrome 全量 smoke 通过；日志在忽略目录 `test-results/refresh-2026-11-18-pm/`。

发布后维护（2026-11-19）：[PR #46](https://github.com/pysugar/model-observatory/pull/46) 给预览清理的删除确认加上约 30 秒回查重试，修复 PR45 清理时因 Cloudflare 列表滞后的偶发失败；报告内容不变，详见 [PR46 发布收束](RELEASES.md#2026-11-19-pr46-预览清理删除确认重试正式发布收束)。

## 上一期项目状态（2026-11-18 GPT-6.2 与界面优化，已正式发布）

[PR #41](https://github.com/pysugar/model-observatory/pull/41) 已合并并正式发布，main 合并提交为 `ba65af7370240d772a69cc9bf1801dd7b524651b`；CI 通过后按用户要求直接合并，未做独立预览复核，正式双入口核验通过，详见 [PR41 发布收束](RELEASES.md#2026-11-18-pr41-gpt-62-与概览界面正式发布收束)。页脚“报告更新”日期当时仍为 11-15，已由 [PR #43](https://github.com/pysugar/model-observatory/pull/43) 修正。

本轮基于 `3cc37bd` 补入 11-17 发布的 **GPT-6.2 Astra / Sol**，并做一轮界面优化。活动输入改为 `research/2026-11-18/`，来源与边界见 [11-18 研究记录](research/2026-11-18/README.md)。

- **数据**：AA v5 重读为 71 个榜单配置、25 个发布版本 / 83 个配置，既有配置的分数与费用与 11-15 一致。Astra 6.2 Standard $8 / $40（较 GPT-6 Astra 降 20%），Sol 6.2 沿用 $2 / $10；API 默认档位未公布，档案起步档取官方迁移指南的 medium。Sol 6.2 只有 max 有 AA 任务费用，其余档保持缺值。GPT-6 Astra / 6.1 Sol 改为“上一代 · 仍可用”。Arena、LiveBench、Scale、OpenRouter 尚未收录 GPT-6.2，沿用 11-15 快照与核验日期。目录与档案 34 款，跨榜对照 24 款。
- **界面**：页首新增“本期更新”入口；五厂速览改为按模型分组，档位、分数条与单任务费用列对齐，7 天内发布的型号标“新”，回退等标记改为脚注；手机端五厂卡片横向滑动，最新榜单每行压缩为一行三列。只有一个带费用档位的模型不再显示“甜蜜点”，改标“仅 max 有费用”；`.badge` 不再逐字换行。

本地验证：79 项单元测试、离线构建与产物检查、Chrome 全量 smoke 通过；日志在忽略目录 `test-results/refresh-2026-11-18/`。

## 上一期项目状态（2026-11-15 模型与榜单刷新，已正式发布）

[PR #39](https://github.com/pysugar/model-observatory/pull/39) 已合并并正式发布，main 合并提交为 `85ede18dbc344bd2c8f442e1a39b4db1fa808a7d`。79 项单元测试、完整 Chrome smoke、独立预览复核与正式双入口核验均通过；临时预览已清理，详见 [PR39 发布收束](RELEASES.md#2026-11-15-pr39-模型榜单与五厂顺序正式发布收束)。

新增 **Claude Fable 5.2、Gemini 4 Hydrogen、Muse Ember**，Carbon 从受限观察改为公开 API 候选；Mythos 5.2 继续独立列为受限观察。规格与模型档案共 32 款，跨榜对照 22 款。同步复核主力价格、默认档位、Google 11-30 优惠期限和 Ember 严格 `>200k` 的长上下文计价，来源和限制见 [11-15 研究记录](research/2026-11-15/README.md)。

AA v5 更新为 75 个榜单配置、23 个发布版本 / 73 个配置；Arena 更新到 11-11，LiveBench 切换到 11-06 新题集，Scale HLE Diamond 选录 19 项，OpenRouter 周用量截至 11-13。LiveBench 不跨题集计算涨跌；AA v4.3.2、旧专项实验和 10-29 社区声音保留各自日期。任务图按实测范围扩展纵轴，修复新成绩超出原坐标上限的问题。

五厂速览按 OpenAI / Anthropic / Google / xAI / Meta 排列，卡片与说明文字保持一致。

监测仍限五家主流系列，Meta 仅闭源 Wonder / Wonder Full / Spark 1.3 / Ember。活动输入为 `research/2026-11-15/`（`build_report.py:CURRENT_RESEARCH`）；旧目录保留为历史证据。本轮研究基线为 `bd80181`；下文记录本地验证，云端发布事实见 `RELEASES.md`，当前线上版本以[正式版本清单](https://models.localgpt.net/version.json)为准。

本地验证：79 项单元测试、离线构建与产物检查、Chrome 全量 smoke 通过；覆盖 1440 / 390 / 320、版本切换、CSV、32 款档案参考计算、Carbon 优惠情景和 Ember 200k 阈值。截图复核后的 Meta 图例与缺失耗时修正也通过 v5 定向复验；历史 AA / 专项原始记录与社区声音逐项比对未变。日志与截图位于忽略目录 `test-results/refresh-2026-11-15/`。

## 上一期项目状态（2026-10-31 五厂评测刷新，已正式发布）

[PR #37](https://github.com/pysugar/model-observatory/pull/37) 已合并并正式发布，本次发布的 main 合并提交为 `7a24b9527650728829e0780257542a920b64775f`；PR CI、独立预览、正式发布与双入口核验均通过，临时预览已清理，详见 [PR37 发布收束](RELEASES.md#2026-10-31-pr37-五厂评测与-aa-v5-成本视图正式发布收束)。研究与来源边界见 [10-31 研究记录](research/2026-10-31/README.md)。新增五厂速览；AA v5 更新为 62 个榜单配置、20 个发布版本的 58 个配置，补入 Carbon、Terra 全档位、Opus xhigh 与 Meta 主流闭源系列；Arena 三榜更新到 10-28，LiveBench 保留 10-25 题集并刷新任务费用，Scale HLE Diamond 更新为 18 项选录。跨榜对照扩为 19 款，目录和档案扩为 29 款。OpenRouter 周用量仍为 10-27，社区声音仍为 10-29，分别保留日期。

**监测范围**：Google、Meta、xAI、OpenAI、Anthropic；Meta 仅保留主流闭源 Muse Wonder、Wonder Full、Spark 1.3，不纳入开放权重系列。Carbon 仅限部分合作方，Wonder Full 仅 Muse Code 指定订阅；受限访问、缺少费用与未测档位分别显示，单点不标为计算出的甜蜜点。

本期活动输入位于 `research/2026-10-31/`（`build_report.py:CURRENT_RESEARCH`）：`aa-index-v5.json`、`aa-v5-series.json`、`market-snapshot.json`、`catalog-supplement.json`、`model-effort-profiles.json`。更早的日期目录继续保留为历史证据；下方较早维护表的旧路径描述当时版本。

本地验证：77 项单元测试、静态构建与发布目录检查、Chrome 全量 smoke 均 PASS，覆盖 1440 / 390 / 320 视口、版本切换、CSV、档案与预算缺值；独立只读 GUI 复核确认 Meta 范围、Spark 补充来源和 Wonder Full 单点标记。日志与截图在忽略目录 `test-results/refresh-2026-10-31/`。合并后的云端 CI 与正式发布同样通过 77 项单元测试及完整 Chrome smoke；部署后另行核验两个正式入口的版本、HTML / JSON / CSV 哈希、安全与缓存响应头，并完成主站页面及 320px 只读 GUI 复核，记录在 `test-results/pr37-release/`。

最后一轮复核已完成：成本页显式区分当前 AA 与历史 v4.3.2，标题跟随成本 / 耗时 / Token 横轴，范围与规格数量由数据生成；纵轴包含低于 14 分的配置，缺横轴型号在图旁列出；Carbon / Wonder Full 详情直接展示访问限制。发布版本 CSV 新增指数版本、快照、来源和可用性说明。77 项单元测试、静态构建、全量 Chrome smoke 与 390 / 320 只读 GUI 复核再次 PASS，记录在 `test-results/refresh-2026-10-31/final-review/`。

## 上一期项目状态（2026-10-29 多源榜单与社区声音）

**多源刷新**（[PR #34](https://github.com/pysugar/model-observatory/pull/34) 已合并并正式发布，main merge `9493c5a98d3b4b579cbefbbdcd2cead437f0648d`，双入口 probe 通过，见 [PR34 发布收束](RELEASES.md#2026-10-29-pr34-多源榜单跨榜对照与社区声音核对正式发布收束)）：在 AA v5 之外补齐其他主流来源，见 [2026-10-29 研究记录](research/2026-10-29/README.md)。“最新榜单”新增 **Arena WebDev** 与 **Agent Arena**（真实代理会话 IPS，含用户表扬 / 抱怨分项），三个 Arena 榜单取自 Arena 官方 Hugging Face 数据集（arena.ai 拦截自动读取）；LiveBench 更新到 10-25 版（改为加权 Overall），Scale HLE Diamond 17 项，OpenRouter 截至 10-27。新增 **跨榜对照**：14 款模型在每个来源内部排名、并列展示，标出名次跨度。AA 重读后分数不变，Gemini 4 Argon 费用已按 12-01 后价格计。社区声音逐条对照原页（10 条成立、5 条修正），新增 Hacker News 发布讨论与 Agent Arena 信号整理的 8 条。


**整站迁移到 v5**（[PR #31](https://github.com/pysugar/model-observatory/pull/31) 已合并并正式发布，main merge `dbf234c49ac1521986bcb86e227e697f1fe3b209`，双入口 probe 通过，见 [PR31 发布收束](RELEASES.md#2026-10-28-pr31-整站迁移到-aa-智能指数-v5-正式发布收束)）：页首新增“AA 指数版本”切换，默认 v5，可切回 v4.3.2（选择写入地址栏 `?aa=v4` 与浏览器本地偏好，切换后整页重新加载，一次只装入一套数据，不混算）。v5 数据由 [fetch_aa_v5_releases.py](research/2026-10-28/fetch_aa_v5_releases.py) 从 AA 发布版本页读取：16 个发布版本、49 个档位，四大家族 11 款活跃模型 44 个档位的 9 项 v5 评测，6 大领域指数按 v5 构成。AA 没有用 v5 重测旧型号（Opus 5、Sonnet 5、GPT-6 Sol、GPT-5.6 Sol/Luna、Grok 4.6、Fable 5、Opus 4.8、Sonnet 4.6 等），它们在 v5 视图中显示为未测，只在 v4.3.2 视图中有数据。v5 任务视图：复杂推理 = HLE-Diamond + CritPt v2 hard，编程 = Terminal-Bench 4.0 + FrontierCode 2.0，长程代理改为 Terminal-Bench-Science，文档与抗幻觉 = (2 × GDP.pdf + 3 × AA-Omniscience v1.1) / 5，方案规划与工具自动化不变。“均衡”门槛下 77 格甜蜜点有 21 格变化（含评测已更换的长程代理列）。

[PR #30](https://github.com/pysugar/model-observatory/pull/30) 已合并并正式发布（main merge `c6ab1d6b6463aa49073b8aba1cc99a87633272db`，双入口 probe 通过，见 [PR30 发布收束](RELEASES.md#2026-10-28-pr30-aa-v5-榜单原页数据与默认页签正式发布收束)）。

[PR #28](https://github.com/pysugar/model-observatory/pull/28) 已合并并正式发布（main merge `9ac686c2ba8057c1fa1d993ebb915b5054f04dd0`，双入口 probe 通过，见 [PR28 发布收束](RELEASES.md#2026-10-28-pr28-aa-智能指数-v5-正式发布收束)）。

Artificial Analysis 于 2026-10-27 发布智能指数 v5：约 60% 权重改用私有或答案不公开的评测，四类（知识工作 / 编程 / 科学 / 通用）各 25%，移除 SciCode、GDPval-AA、AA-LCR。“最新榜单”新增 **AA 智能指数 v5** 页签并设为默认打开：26 个配置由 [fetch_aa_v5.py](research/2026-10-28/fetch_aa_v5.py) 从 AA 公开榜单页读取，含总分、加权单任务成本、输出速度、九项子评测（CSV）、“较 v4.3.2”变化与开放权重标记，页签下可展开新版计算方式。原榜单改名“AA v4.3.2（旧）”排在其后。首页“综合基准”信号指向 v5。PR #31 起能力指数图、逐档曲线、甜蜜点和模型档案也随页首切换使用 v5（见上文）。见 [2026-10-28 研究记录](research/2026-10-28/README.md)。

## 当前项目状态（2026-10-25 模型档案）

[PR #25](https://github.com/pysugar/model-observatory/pull/25) 也已合并并正式发布（main merge `8d5ab9af93773d2d3e3701925b181611ea7f2638`，双入口 probe 通过，见 [PR25 发布收束](RELEASES.md#2026-10-25-pr25-社区主流声音覆盖全部主力型号正式发布收束)）：社区主流声音覆盖四家全部 11 款当前主力型号。

[PR #23](https://github.com/pysugar/model-observatory/pull/23) 与 [PR #24](https://github.com/pysugar/model-observatory/pull/24) 已合并并正式发布（main merge `288defa3ffc7029e20c2a98a52e1ccf95a2a7e22`，双入口 probe 通过，见 [PR23 / PR24 发布收束](RELEASES.md#2026-10-25-pr23--pr24-模型档案文案不限预算推荐与主流档位正式发布收束)）：更优替代改为“同分最省 / 同预算最强 / 不限预算推荐”，新增过度思考避坑、“不差钱时什么情况不该用最高档”、按工作阶段的主流档位，以及 GPT-6 Astra / GPT-6.1 Sol 的社区主流声音（只作参考，不参与计算）。

[PR #21](https://github.com/pysugar/model-observatory/pull/21) 也已合并并正式发布（main merge `8040c1f58e2ba09e33d23703a7b0b296eb081241`，双入口 probe 通过，见 [PR21 发布收束](RELEASES.md#2026-10-24-pr21-模型档案甜蜜点更优替代与避坑指南正式发布收束)）：模型档案统一称“甜蜜点”并演示三档门槛，新增“更优替代”与可选的避坑指南，评测行对所有模型固定。

[PR #19](https://github.com/pysugar/model-observatory/pull/19) 已合并并完成正式发布：main merge 为 `f8e36ec7e18c97a5f799afe167355ea3a7c699ae`，两个正式入口的部署后 probe 均通过，记录见 [PR19 发布收束](RELEASES.md#2026-10-24-pr19-模型档案正式发布收束)。本轮基于 `main` 的 `d8ae6c3`（PR18 合并后）新增第 6 个页签**模型档案**（`#profiles`）：选一个模型，系统看它在 9 类任务 × 各原生档位下的实测分数、成本、边际收益、实测拐点和起步档，并给出每类任务的选档卡。范围是目录全部 24 款四家活跃型号（含 GPT 5.6 Sol / Luna），按“当前主力 / 上一代仍可用 / 兼容旧版”分组。“推理档位”页保持不变。

逐档数据全部沿用既有冻结输入；新增的 14 条补充证据来自 10-24 网页检索摘要（整理环境只能搜索、无法直接打开原页），逐条标注并只作参考，冲突项不覆盖原值。五站榜单仍为 10-23 快照。研究记录见 [2026-10-24 研究记录](research/2026-10-24/README.md)，验收见 [本地验收记录](verification/model-profile-2026-10-24/README.md)。

## 上一轮项目状态（2026-10-23 研究更新）

本轮改版基于 `main` 的 `f34421104d89d517a44be685a1338ec8845365cb`（PR17）；开始工作时只读核对远端 `main`，与本地一致。工作分支 `feat/observatory-refresh-2026-10-23`；提交后的 CI 与独立预览状态以该分支 PR 的检查及机器人评论为准，合并与正式发布仍由用户另行决定。本次用户明确要求在当前目录更新网站，因此在 Mac 本地完成实现；此前的 Hermes 分工记录不代表本次执行环境。

新增“最新榜单”：Artificial Analysis 23 条、Arena Text 17 条、LiveBench 22 条、Scale HLE Diamond 15 条、OpenRouter 周用量 10 条，共 **87 条选录**。支持来源切换、搜索、厂商筛选、排序、展开与保留来源元数据的 CSV。补入 DeepSeek、Muse、MiMo、MiniMax 等观测型号，未取得同协议逐档数据的型号不补造曲线。24 款规格型号的基础 Standard 价格复核至 10 月 23 日，修正 Grok 4.7 在完整 prompt **≥200,000 tokens** 时的整次阶梯计费。研究来源、变更和未核验项见 [本期研究记录](research/2026-10-23/README.md)。

界面采用深蓝页首、浅色研究工作区与蓝紫强调色；新增本期观察、价格日期提醒及浅色 / 深色 / 跟随系统选项，保留原有六个维度和逐档交互。截图及验证入口见 [本地验收记录](verification/observatory-refresh-2026-10-23/README.md)。

以下是更早记录的发布事实（PR18 的正式发布记录已补入 [RELEASES.md](RELEASES.md)）：

[PR #16](https://github.com/pysugar/model-observatory/pull/16) 已合并并完成正式发布：main merge 为 `1ed2900a756c1833611e5fb89d6f242399827f8d`，两个正式入口的部署后 probe 均通过，记录见 [PR16 发布收束](RELEASES.md#2026-10-20-pr16-界面与选档功能正式发布收束)。本轮把报告定位为个人选型参考：首屏是选档速查矩阵与避坑清单，象限改由数据决定，新增本页目录、系列聚焦和深色模式；研究数据未变。上一轮 [PR #14](https://github.com/pysugar/model-observatory/pull/14) 的记录见 [PR14 发布收束](RELEASES.md#2026-10-20-pr14-功能与正式发布收束)。后续线上状态仍以 `version.json` 与对应发布 run 为准。

报告内容核对日为 **2026-10-23**，各来源保留自己的快照/评测日期，不能把目录复核日当成评测日。当前有 169 条历史基准记录、87 条独立榜单选录、24 款目录模型（21 个选型与兼容候选）、21 个 AA 代表配置、50 条全局来源；组件内另有具名来源链接。AA 六域覆盖 90 个配置，发布系列为 30 版 / 94 个配置，其中 11 款模型的 44 个配置沿用 10 月 19–20 日的冻结子评测。范围仍是 API 规格、公开评测及明确标注的任务建议；专用生成模型、订阅配额换算、新付费评测和中文实测均未纳入。

## 阅读顺序

1. **选型概览**（`#overview`）：顶部是五站最新榜单、更新说明与价格日期提醒，其后是个人选档速查矩阵（每个模型 × 七类任务的甜蜜点档位，按“成本每翻倍的边际收益”找拐点，可切换省钱 / 均衡 / 性能优先门槛；每格附官方 / 经验起点与社区实测对照，点格子看逐档边际收益）和各档位避坑清单；再往下为四大家族五站全景、任务与主控/辅助分工建议、Claude 15 款速查、来源配置及 CSV。任务视图保留既有自定义公式与原始单位，不能重命名成官方通用任务指数。
2. **分项能力**（`#capabilities`）：AA 智能指数与六域排名、固定选中配置的完整七项面板；各模型已测档位曲线支持固定高亮、临时 hover/focus、重置及原始分数/差分表。另列分协议 Computer Use 证据和“避坑指南”的实测参考、多源经验、待验证提醒。
3. **成本与耗时**（`#explorer`）：AA、Vulcan、ToneBench、Agent Arena 各守分数与成本口径；可切换发布版本轨迹、来源、缺测、样本和点估计前沿。
4. **规格与预算**（`#specs`）：官方 Standard 单价、输入能力、上下文、原生档位、缓存、推理用量、阶梯价及来源已公布的价格情景；假设同 token 用量不等于同任务成本。
5. **推理档位**（`#reasoning`）：七模型×四任务的建议起点/甜点候选，与实测曲线分开。实测可选 AA 智能指数、HLE、CritPt、Terminal-Bench 4.0、SciCode 和六域；只有 AA 智能指数显示其综合加权成本，子评测无同口径费用时隐藏成本图。另有四张第三方能力证据卡、同模型差分和 Opus/Vulcan 四种独立证据视图。
6. **模型档案**（`#profiles`）：选一个模型（深链 `#profiles?m=<目录 id>`），看它在 9 类任务 × 原生档位下的实测分数、成本和“成本每翻倍得分”，标出当前门槛的甜蜜点、起步档和最高分，并附甜蜜点与三档门槛的计算演示；“更优替代”查任意一档的同分最省 / 同预算最强 / 不限预算推荐替代（同厂商或四家全部），并附社区主流声音；可选的避坑指南列出费用刺客、档位倒退、新一代更省和被同家全面超越的档位；下方每类任务一张选档卡（起步档 / 甜蜜点 / 降档候选 / 升档上限 + 相关证据）。只有单点或无实测的型号如实显示，不补造曲线。
7. **证据与方法**（`#evidence`）：“如何参考评测”区分回答是否合意、任务是否省心、结果是否正确、成本是否值得；列方法、限制、核验时间与原始来源。英文原名仅在术语/原文来源语境保留。

## 更新线上报告

修改下面的源文件后提交 PR，通过验证并合入 `main`，既有流水线会自动构建并发布。`model-capability-cost.html` 与根目录 `report-data.json` / `report-data.csv` 是生成的离线产物；仅手改它们不会改变重建后的线上内容。

| 要修改的内容 | 编辑入口 |
| --- | --- |
| 页面文字、章节和静态表格 | [`report.template.html`](report.template.html) |
| 样式、布局 | [`report.css`](report.css) |
| 筛选、计算、图表与导出交互 | [`report.js`](report.js) |
| 模型目录、官方规格、价格、补充指标与来源 | [`report-content.json`](report-content.json) |
| 基准记录与证据汇总逻辑 | [`build_report.py`](build_report.py) 及下列证据输入 |

构建输入与实际实现入口如下；根目录生成产物不是编辑源。原 121 条记录来自 [原报告](archive/model-capability-cost-2026-10-14.html)，ToneBench 指纹与 [原附件](九模型图表数据与来源/tonebench.json) 对照；保真基线不改写。

| 功能 / 数据结构 | 冻结输入与渲染入口 | 回归入口 |
| --- | --- | --- |
| 最新榜单、跨榜对照、官方价格日期提醒、主题选择 | [market-snapshot.json](research/2026-12-27/market-snapshot.json)（`research/2026-12-27/extract.py` 由各来源输入生成，含 `cross_source`）+ [aa-index-v5.json](research/2026-12-27/aa-index-v5.json)（`scripts/market_snapshot.py:merge_aa_v5` 插入 AA v5 页签）→ `market_snapshot`；`scripts/market_snapshot.py:refresh_panorama` 同步全景；`report.js:renderMarket` / `marketRows` / `marketExportRows` / `renderMarketIntro` / `renderCrossSource`；价格与可用性日历来自目录 `price_effective` / `previous_price` / `promo_end` / `future_*` / `retirement_date` | [test_market_snapshot.py](tests/test_market_snapshot.py)、`scripts/smoke.py:check_market_ui` |
| 三家旗舰对比与跟踪 | [旗舰对比](research/2026-12-27/flagship-compare.json) + [补充评测](research/2026-12-27/supplemental.json) → `flagship_compare`，独立评测与厂商自报分列 | [test_flagship_compare.py](tests/test_flagship_compare.py)、[v5_smoke.py](scripts/v5_smoke.py) |
| 既有记录、AA 代表配置、Opus 独立证据 | `research/2026-10-15/aa-pair-*.json`、[tonebench-leaderboard.json](research/2026-10-15/tonebench-leaderboard.json)、[arena-web-extract.json](research/2026-10-15/arena-web-extract.json)；`research/2026-10-16/claude-catalog/claude-supplement.json`、`research/2026-10-16/opus55-coding-supplement.json`；后者进入 `opus_coding_evidence` | `tests/test_publish.py`、`scripts/smoke.py`；历史复算入口见下文 |
| AA v5 发布系列、六域与逐档评测（默认视图 v5.1） | [aa-v5-series.json](research/2026-12-27/aa-v5-series.json) → `aa_v5`（`build_report.py:build_aa_v5` / `v5_task_scores`）；`report.js` 顶部按版本装入，`TASK_DEFINITIONS_V5`、`sweetTasks`、档案任务轴随版本切换 | [test_aa_v5.py](tests/test_aa_v5.py)、[v5_smoke.py](scripts/v5_smoke.py) |
| AA 六域、发布系列与五站全景 | [multi-benchmark-supplement.json](research/2026-10-19/multi-benchmark-supplement.json) → `aa_capability_indexes`、`aa_release_series`、`external_leaderboards`；`build_report.py:bind_panorama_capabilities`，`report.js:renderCapIndexChart` / `renderCapDetail`，计算/CSV 共用 `capScore` / `capRanking` / `capExportRows` | [test_capability_integrity.py](tests/test_capability_integrity.py)、[capability_smoke.py](scripts/capability_smoke.py) |
| 44 配置底层子评测 | [aa-effort-evals.json](research/2026-10-20/aa-effort-evals.json) → `aa_effort_evals` 及精确 variant 的 `evalMetrics` / `evalSourceUrl`；构建中另保留并标注派生 `taskScores`；`effortRows` / `renderReasoningCharts`、`renderEffortScalingChart` | `tests/test_report_claims.py`、`tests/test_capability_integrity.py`、`scripts/capability_smoke.py`、`scripts/scaling_smoke.py` |
| 原生档位建议 | [task-effort-guidance.json](research/2026-10-20/task-effort-guidance.json) → `task_effort_guidance`；`renderTaskAdvice`（`#taskEffortAdvice`） | [test_selection_guidance.py](tests/test_selection_guidance.py)、[selection_smoke.py](scripts/selection_smoke.py) |
| 第三方方法导航、实战证据卡 | [practical-evidence.json](research/2026-10-20/practical-evidence.json) → `practical_evidence`；`report.js` 中 `#practicalEvidence`，静态说明 `report.template.html:#benchmarkGuide` | `scripts/capability_smoke.py`、`scripts/selection_smoke.py` |
| 选档速查矩阵、官方/社区参考、避坑清单、象限分界 | `aa_release_series` 逐档数据 + `task_effort_guidance` + 编码行（Vulcan）；`report.js:renderSweetSpot` / `sweetPick` / `kneeOf` / `sweetRefs`，`taskQuadrant`；避坑数字用 `{{aa:…}}` 构建时解析；Python 参考实现 [sweet_spot.py](scripts/sweet_spot.py) | [test_sweet_spot.py](tests/test_sweet_spot.py)、`scripts/smoke.py:check_overview_ui` |
| 模型档案（单模型 × 任务 × 档位、选档卡、避坑指南、深链） | [model-effort-profiles.json](research/2026-12-03/model-effort-profiles.json) + `PROFILE_ADDENDA` + [独立逐档评测](research/2026-12-27/effort-series.json) → `model_effort_profiles`（构建校验 `build_report.py:check_model_profiles`）；`report.js:renderModelProfile` / `mpSeries` / `mpPick` / `mpStart` / `mpExplain` / `mpPitfalls` / `mpAlternatives`，AA 行复用 `upperHull` / `kneeOf` / `sweetThreshold`；Python 参考 `scripts/sweet_spot.py:profile_series` / `profile_pitfalls` | [test_model_profiles.py](tests/test_model_profiles.py)、`scripts/smoke.py:check_profile_ui` |
| Computer Use、限定协议替代组合、三张经验卡 | [computer-use-evidence.json](research/2026-10-20/computer-use-evidence.json) → `computer_use_evidence`；`renderComputerUseEvidence`、`renderPitfallGuide` / `renderObservedConfig`；同一 `renderEffortScalingChart` 切换 OpenAI 曲线；`scalingRows` / `scalingPath`、`osworldSweepPoints` / `observedAlternatives` 负责差分、缺档和限定范围计算 | [test_computer_use.py](tests/test_computer_use.py)、[scaling_smoke.py](scripts/scaling_smoke.py) |

建议记录含 `modelId`、`nativeEffort`、`taskType`、`evidenceType`、`sourceUrl`、`checkedAt`、`caveats` 和已知时的 `sampleSize` / `harness`；`support` 将官方支持与任务经验映射分开。Computer Use 使用 `openaiSweep`、`anthropicMax`、`geminiReference`、`grokReference`、`pitfallExperience`、`pitfallReminders` 独立分组。来源 URL、版本、统计量、原生档位与未知协议字段应随记录保存；未知保持 null，不借用相邻来源补齐。

新增研究应保留带日期的快照、来源和核验记录，按需更新构建逻辑及验收预期。Claude / Opus 补充数据的复算命令见下文；CI 只读已有补充 JSON，不会自动运行复算脚本或联网调研。需要同步仓库里的离线报告时运行 `python3 build_report.py`，将生成变化随源码一起提交。

提交 PR 后，等待 CI 与原生预览两阶段成功，到 PR Conversation 中找 `github-actions[bot]` 的“最新预览 / 本次固定部署”评论；查找方式、Head 核对和 Draft 限制见 [PR 预览入口](PREVIEWS.md#提交-pr-后在哪里找预览)。合并 `main` 后自动正式发布，完整条件见 [发布触发条件](DEPLOYMENT.md#修改内容与自动上线条件)。

## 数据与维护

- `九模型图表数据与来源/`：原附件，保持不变。
- `archive/model-capability-cost-2026-10-14.html`：修改前的原报告。
- `report-data.json` / `report-data.csv`：当前 169 条基准记录；原 121 条原有字段和值保持不变，另加行 ID。166 条及 144 条是先前补充阶段的历史基线，不再代表当前总数。Computer Use 与经验卡是 JSON 独立结构，不混入这 169 条记录。
- `report-content.json`：官方规格、价格、补充指标和来源目录。报告中的“当前候选”是本报告的筛选范围，不表示官方停止供应其他型号。
- `research/2026-10-29/market-snapshot.json`：119 条独立榜单选录（7 个来源视图，另由构建合并 AA v5）、来源日期、本期核验日期与跨榜对照；输入为同目录的 `arena.json`、`livebench.json`、`manual-boards.json` 与 `notes.json`。10-23 版保留为历史快照。它不进入原 169 条记录、旧 AA 逐档曲线或跨源前沿；JSON 和单独的榜单 CSV 都保留缺失值。
- `research/2026-10-15/`：公开来源提取与复核说明；AA 比较页按实际表头映射；ToneBench 原始榜单与附件的 SHA256 一致。
- `research/2026-10-16/`：Opus 编码补充证据、来源快照与 SHA256；`recompute_opus55.py` 从 115 条公开运行记录、Routine 聚合 CSV 和官方档位表离线复算。共同无回退子集为事后选择，仅供探索，不能替代完整重跑；Routine 未披露 solver 回退明细。补充数据嵌入 JSON 的 `opus_coding_evidence`，不混入原 144 条记录与前沿。
- `research/2026-10-16/claude-catalog/`：官方生命周期、旧型号规格、effort / thinking、定价快照，以及 5 个 AA 比较页的同版提取。`recompute_claude.py` 离线追加 10 个 AA 配置与 12 个同快照 ToneBench 配置，输出 `claude-supplement.json`；3 个旧 Opus 的 AA 智能指数标为估计、缺费保留空值；Fable 5 max 的 AA / Tone 数据保留 4.8 回退标记。完整 14 款均纳入筛选、规格和预算，不以旧版 Vulcan 代填缺测。
- `research/2026-10-16/task-routing/`：该阶段任务与主控选型的官方文档快照、URL / SHA256 清单、冻结报告记录子集及费用变化复算。`routing-evidence.json` 的主控配置属于推断建议；没有 OpenClaw / Hermes 同工作流实测。原 166 条记录、20 个 AA 代表配置和 Opus 四种证据保持不变。
- `research/2026-10-16/agent-division/`：固定 Sol 6.1 high 主控下的子 agent / 辅助任务分工，12 份官方文档与上游实现快照。报告新增 6 类子任务、6 类辅助调用、升级规则与框架配置对照；明确 Hermes 统一 delegation、独立 `/review`、同模型 background review 继承限制，以及原生 Codex compaction 的控制边界。并发 2、深度 1 属于待验收策略，不是框架默认或实测最优值。
- `report.template.html` / `report.css` / `report.js`：可维护的报告内容与交互源码。
- `build_report.py`：从原报告和本次证据构建，不访问网络。
- `validate_report.py`：数据保真与浏览器检查；`verification/validation.json` 保存检查结果和截图文件名。
- `verification/task-routing-validation-2026-10-16.json`：任务表、主控表、证据标记、快照保真、快捷跳转以及桌面 / 手机布局的本轮定向验收结果。
- `verification/agent-division-validation-2026-10-16.json`：新增分工表、配置字段、中文未实测提示、既有内容保真与桌面 / 手机布局的定向验收结果。该阶段只编辑报告，未写入 OpenClaw / Hermes 实际配置。

重建：

```sh
# 在仓库根目录运行（仅 Python 标准库）：
python3 build_report.py
# 发布目录构建，不改写根目录报告：
python3 scripts/publish.py build
```

修改 Opus 原始补充证据后，先运行 `research/2026-10-16/recompute_opus55.py`，再重建报告。复算过程不访问网络或调用模型。

修改 Claude 扩展快照后，先运行 `research/2026-10-16/claude-catalog/recompute_claude.py`，再重建报告。两份补充脚本相互独立；原附件保持不变。

如需复跑浏览器验证，在一个终端启动本地服务，在另一个终端运行验证脚本。脚本使用已安装的 Google Chrome 和临时空白配置，不读取个人浏览器资料；Codex 在 macOS 上执行启动 Chrome 的命令时，必须从第一次尝试就使用 `sandbox_permissions="require_escalated"` 并获准后执行，不在默认沙箱中启动，不用 `--no-sandbox` 绕过主机限制。

```sh
# 在仓库根目录运行：
python3 -m http.server 8766 --bind 127.0.0.1
```

```sh
python3 validate_report.py
```

## 当前功能决策与不可回归边界

- **最新榜单**：序号仅表示当前筛选的排列位置，来源排名另列；AA 保留公开榜单舍入精度，含回退配置显式标记。LiveBench 的每成功任务成本与 AA 的加权单任务成本不同；Agent Arena 展示同日 agent 表的每任务费用中位数。Arena 文本、WebDev、Scale 与 OpenRouter 本视图不提供费用。跨榜对照的名次只在当期选定的型号之间、每个来源内部排列，不能相加或平均。来源更新日期未知保留 null。OpenRouter 是周 token 用量热度，free 版本独立，不是能力或用户数；保留 CC BY 4.0 归属。
- **AA v5 与 v4.3.2**：全站由页首“AA 指数版本”切换，默认 v5；页面加载时只装入一套 AA 数据（`report.js` 顶部按 `?aa=` / 本地偏好选择 `DATA.aa_v5` 或 v4.3.2），切换即整页重载，任何图表都不混用两版分数或费用。按数字写的文案分版本维护：模板里用 `data-aa-version="v4|v5"` 成对书写，v5 数字用 `{{aa5:…}}` 占位符在构建时解析；JS 里 `TASK_DEFINITIONS_V5`、`sweetTasks`、档案任务轴按版本切换。AA 没有用 v5 重测的旧型号在 v5 视图中显示未测，不用 v4.3.2 填补。最新榜单的 v5 页签（`fetch_aa_v5.py`）与发布版本数据（`fetch_aa_v5_releases.py`）分别重建，单元测试核对两者分数一致。“较 v4.3.2”只看排序变化；开放权重下滑只作为与刷榜担忧相符的观察，不下定论。
- **价格边界**：`tier_inclusive=true` 用于 Grok 4.7 的 ≥200k 整次计费；其余已有 `tier_threshold` 默认严格大于，不能统一改成含边界。本轮价格复核不自动改变未复核的模型生命周期、原生档位或评测协议。
- **术语与排名**：用户可见文字和 CSV 表头统一“AA 智能指数”，不用裸缩写 II。内部字段和原始引用不盲目重命名。代表配置按该版整体最高分选取，不等于每个子领域最佳；按来源精度并列（1、1、3），分母为有效样本，当前筛选排名与来源全球排名分开。
- **缺失与来源**：缺失领域/子评测不借总体分填充、不填零、不参排，不跨缺测档连线；已测档位图的相邻档位差分遇缺档留空，显式跨档比较须标明两端实测配置。没有该指标成绩来源就显示普通空状态，不能生成空 href 或伪造评测来源。不同版本、harness、单位和成本定义不混算。
- **图表交互**：点击模型图例/选择器固定高亮，hover/focus 只临时强调并保留固定选择；再次点击或重置回到总览。原始分数与差分明细同步固定模型，逐点键盘和真实触屏可用，不能重新引入嵌套按钮。少于两点仅显示单点与解释；保留真实下降，不强制单调。标题为“各模型在已测推理档位下的成绩”；原生 effort 是离散类别，各厂商的 high 不等预算，也不假定各模型都有 non-reasoning 起点。
- **建议与测量**：七模型×四任务是建议起点/甜点候选，不是通用最优；官方建议、社区小样本和经验先验分别标记。未知版本显示“暂无版本级建议”，不继承厂商或旧版先验；Grok 的原生支持不包含 max。实际模型/框架配置不会因网页选型建议而自动改变。
- **Arena**：Text 是匿名成对回答偏好；Agent 是真实会话因果追踪的净改善，不是配对投票或绝对成功率；事实性调整后的 Text/Search 与纯偏好排名分开。原始百分比、净改善、事实核验和成本互补参考，不相加成总能力分。Agent 信号采用 2026-10-12 定义：Steerability 是用户纠偏负担，Bash Reliability 替代旧 Recovery；未回应完成确认不等于客观失败。
- **Computer Use**：OpenAI `OSWorld 2.0 / offline / v2026.08.08 / partial reward` 是 3 模型×5 档的 15 点同评测费用曲线，协议未知字段保留 null；Sol high→xhigh 的实际下降保留。Anthropic 是 `2026-09-10` 全套、max 单点，partial reward 与 strict success rate 分列，保留 Opus 文档称 2.0、Sonnet 文档称 v2.1 的原始命名。Gemini 是独立的最高 thinking、原生 effort 未核验、3 次取最大单点，不叠加到均值/其他曲线。Grok 为“未发现公开可核实成绩”，不填零、不推断不支持；旧 OSWorld-Verified 和 WebArena/浏览器任务也不混入。
- **避坑指南**：实测参考仅在上述 OpenAI 15 个完整分数/费用点中，按同协议、单位与成本定义的原始精度计算观测支配：替代分数不低、费用不高，且至少一项严格改善。每项最多两个去重替代：达到当前分数的最低费用配置、当前预算内最高分配置；同分同价用稳定键排序，显示时才舍入。区分同模型较低档替代与跨模型“切换配置”，不推断品牌档次。无置信区间不声称显著优势或退化，无延迟不声称更快；非支配点不认证为最优。
- **选档速查（个人偏好）**：报告定位是个人选型参考。甜蜜点是“边际收益拐点”：在（log₂ 单任务成本，分数）上取上凸包，从最便宜的已测档往上走，只要成本每翻一倍仍提升本列全部配置分差的 20% / 12% / 6%（省钱 / 均衡 / 性能优先）就继续升档。不要退回“离最高分 N 分内取最便宜”，它对一路上升的曲线会选到 max。门槛是可切换的个人偏好预设，不是通用最优；成本统一用 AA 综合单任务成本，只比较档位间的相对费用。官方 / 经验起点与社区实测（任务档位建议、Vulcan 同规则拐点）并排展示，不加权合成一个“综合档位”。规则改动须同步 `scripts/sweet_spot.py`，smoke 会逐格比对。一款模型只有一个带费用的档位时（如 Sol 6.2），拐点无从比较：选中的仍是该档（与参考实现一致），但矩阵与档案只标“仅 X 有费用”，不称甜蜜点。
- **模型档案**：每类任务的评测行对所有模型固定（编程依次是 AA · Terminal-Bench + SciCode〔v5 视图为 Terminal-Bench + FrontierCode〕、Vulcan 和 AA 编程代理指数 v2.1，行标题写明单位），没测的行显示“未测”，避免切换模型时把不同评测的数字放在同一位置比较。每行只在同一评测内比较，甜蜜点（边际收益拐点）规则与选档速查完全相同（AA 行逐格一致，smoke 覆盖全部档案 × 三档门槛）；页面统一称“甜蜜点”，并附按所选模型演示的计算步骤；页面只写面向读者的规则，不写改版过程等内部决策。避坑指南的规则固定、不随门槛切换：费用刺客 = 相邻两档成本 ≥2 倍且分数提升 < 该评测分差 12%；档位倒退 = 更高档低于同模型某更低档且超过各评测容差（通常为 0.5 分或 10 Elo，Vals 为 1.3 分，ARC 为 2.5 分）；新一代更省 / 被同家全面超越 = 同厂商活跃型号的某一档在双方共同测过的所有评测上分数不低、费用不高（至少一项更好），同产品线（`line`）且 AA 发布日期更晚记为新一代。规则改动须同步 `scripts/sweet_spot.py:profile_pitfalls`，smoke 会逐项比对。“更优替代”回答特定模型 × 特定档位有没有更好的选择：逐个评测给出“同分最省”（分数不低、费用最低）与“同预算最强”（费用不超过当前、分数最高）两种替代，以及“不限预算推荐”（不看费用，与最高分相差不到该评测分差 3% 的算打平，取其中最快的；无耗时数据时取最便宜的，回答不差钱时选谁，避免一律选 max），范围可选同厂商或五家全部活跃型号，本模型其它档位也算候选并标“降档/换档”；默认档位取官方默认，参考实现 `profile_alternatives`。“不差钱时什么情况不该用最高档”列出九类场景（过度思考、交互首字等待、输出预算耗尽、越界修改、高档反而更差、多轮 agent 放大、简单任务、订阅额度、官方建议），能用本页数据计算的显示当前模型的实测信号；避坑新增“过度思考”（相邻两档耗时 ≥1.5 倍且分数提升 < 分差 3%）。“按工作阶段的主流档位”记录头脑风暴、方案设计、具体执行、日常小改、复杂 BUG、环境 / 依赖问题、代码审查、调研、写作、数学推导、长时 agent 十一类阶段的主流选择与升降条件（通用层级 low–max，按 `mpMapTier` 换算成当前模型支持的最高不超过它的原生档），明确标为综合整理、不是实测结论。表下写明覆盖不到的维度（长时 agent 稳定性、最难题上限、需求模糊时的判断等），并列出“社区主流声音”（[community-consensus.json](research/2026-11-19/community-consensus.json)，10-29 条目与 11-18 新增的 GPT-6.2 条目均已逐条对照原页，修正项显示“本期修正”）：只是文字参考，标出来源一致性与核对状态，不进入任何计算；覆盖 10-29 时四家 11 款主力型号（Opus 5.5、Fable 5.1、Sonnet 5.5、Haiku 5.5、GPT-6 Astra、GPT-6.1 Sol、GPT-6 Luna、Gemini 4 Argon、Gemini 3.8 Flash、Gemini 3.5 Flash-Lite、Grok 4.7），测试要求每款主力至少一条。起步档的优先级：档位建议记录 > 任务范围补充证据 > 全任务补充证据 > 官方默认。检索摘要类证据只出现在文字里，不进入拐点、前沿或任何计算。目录未列但有实测的档位标“目录未列”，补充证据提到但目录未列的档位标“待核验”（目前仅 Grok 4.7 medium），不回写目录。
- **象限与聚焦**：Most attractive quadrant 的分界取当前任务全部已测档位的分数中位数 × 成本中位数（发布版本图同理），也可选个人预算；不再用手填常量（旧的 $1.10 恰好框住 Sol 6.1 整条曲线）。点击胶囊 / 圆点聚焦一个系列，其他系列与标签淡化，再点或“显示全部模型”恢复；悬停只临时预览。
- **五厂速览**：数据来自市场快照的 `vendor_updates`（每家列若干 AA v5 变体 slug），按模型分组显示；分数条以当前 AA 榜单最高分为满格，“新”只看发布日期是否在本期核验日前 7 天内。厂商强调色走 `.vendor-card[data-vendor]` 变量，深色模式单独定义。
- **视觉与导航**：颜色走 `report.css` 顶部的语义变量，深色模式只重定义变量；`report.js` 里 SVG 的硬编码颜色靠 CSS 属性选择器映射到变量，新增图表颜色要么用变量，要么加进这组映射。本页目录用按钮而非 `#锚点`，因为 hash 表示页签。长口径说明默认折叠为两行（悬停 / 聚焦展开、打印全文）；概览大表不用 `<details>` 折叠，smoke 会直接操作其中的控件。
- **多源经验也可参考**：不是每条提醒都要求完整测量；必须保留任务/版本、条件、行动与独立原始来源，转载不计第二来源。当前三张“多源经验参考”默认只显示坑点和动作，来源/边界折叠；不视为所有当前模型的既定缺陷，不套用用户节省比例。`pitfallReminders.cards` 为空是有意的有效状态，不能造填充内容。

## 已知限制与后续优化入口

- 档位建议与社区证据不建立任务最优结论，中文任务、真实业务成功交付成本与订阅消耗仍需独立验证；现有资料不授权新付费调用。
- Computer Use 尚缺跨厂商统一 harness、预算、重复次数和置信区间；OpenAI 协议未知项不能从 Anthropic/Gemini 继承。Anthropic 只有 max，Gemini 统计量不同，不能拼曲线或自动扩展 Pareto 范围。
- 方案/架构设计仍“暂无直接可比公开成绩”；第三方导航不表示已抓取完整新榜单，不用通用指数代替架构质量。新增来源/分数需另有范围授权及可比协议证据。
- 先沿既有组件改善可读性、筛选/空状态和可访问性，再补证据；不用重复图表、任意价值阈值或负面传闻替代现有数据路径。选档门槛是用户可切换、在页面写明的偏好预设，属于展示规则，不是证据结论。
- 选档矩阵的社区参考目前只覆盖编程列（Vulcan 23 题、一条修 bug 社区甜点）；七个任务的官方起点多为不分任务的默认档位。补社区实践需按研究流程带来源与日期并入 `task-effort-guidance.json`，矩阵会自动显示。
- 模型档案的 10-24 补充证据全部是检索摘要，原页待有网络权限时逐条复核；Grok 4.7 medium 是否受支持、Gemini 3.8 Flash 逐档费用口径、GPT 6 Astra 默认档仍待核验。
- 概览图在右上角模型密集时，聚焦系列的个别档位标签仍可能被模型名标签遮挡，明细以图下表格为准。
- 自动调研、定时付费模型执行、自动合并及云端迁移均未启用。持久权限、执行器和网络变更须另行明确授权，见 [协作与环境边界](RESEARCH_WORKFLOW.md#当前维护入口与执行边界2026-10-26)。

## 后续 agent 交接

1. 先读本页、[RELEASES.md](RELEASES.md) 和与任务相应的发布/研究文档，检查实际 HEAD、分支、状态及仓库指引；PR14、PR16、PR18、PR19、PR21、PR23、PR24、PR25、PR28 已合并关闭，后续从当前 main 新建分支，不复用它们或重置他人工作。
2. 对照上表查原始输入、JSON 字段、现有渲染与测试，区分已实现、冻结观测、经验建议和待验证。旧验收记录的 pending/dirty 属于当时 head，不能覆盖当前已完成状态。
3. 改产品时只编辑真实源文件/冻结补充输入，再用 `python3 build_report.py` 同步必要生成文件；不要只手改生成 HTML/JSON。文档任务只改文档，不顺手重建报告。
4. 验证按改动影响选择：数学/数据不变量用相应单元测试；交互沿 `scripts/smoke.py` 调用既有三个浏览器模块。真实产品改动在提交后做干净构建、准确 SHA 校验和 1440/390/320 键盘/真实触屏检查；纯文档做链接、路径、命令与差异校验即可。命令和 sandbox 要求见 [本地验证](DEPLOYMENT.md#本地验证)。
5. 先读取当前机器的 `LOCAL_CONTEXT.md`（如存在），使用其中约定的环境；2026-10-20 的 Hermes / Mac 分工是历史记录。保留当前 checkout 的 `origin` 与账号路由，GitHub API 身份在写入前核实。身份和权限边界见 RESEARCH_WORKFLOW。
6. 提交/普通 SSH 推送后区分源码 head、CI build、预览部署与生产版本。新 Draft PR 可触发 CI，但原生预览不接收 Draft；查 [PREVIEWS.md](PREVIEWS.md)，不把旧预览当生产或用旧合并授权发布下一次变更。合并、正式发布和新持久授权都按当次任务范围处理。

## 已保留的解释边界

不同基准的费用、分数、样本和时间不可直接混算。AA 的任务时间是估算值；Vulcan 和 ToneBench 的耗时来自各自运行口径。缺失费用保持为空，失败不会被剔除。默认配置、混合回退、Ultra 与未确认档位单独标记；前沿仅是当前筛选内的点估计，不证明统计显著性。

用户截图只证明选择器可见，不证明 API 授权或实际调用成功。Sonnet 4.5 已于 2026-11-30 在 Claude API 退役；Opus 4.5 已弃用，计划于 2027-01-22 退役；Haiku 4.5 当前仍 Active。Haiku 4.5 / Sonnet 4.5 没有 effort 档位，Opus 4.5 的 thinking 预算独立于 effort；Opus / Sonnet 4.6 没有 xhigh。中文任务甜蜜点全部未实测。AA 中 Sonnet 4.5 的 1M 标注与当前官方 200k 不一致，规格和预算采用官方 200k / 64k，保留原始评测而不据此声称在当前窗口下复测过。

官方 API 单价不能换算产品订阅额度。预算计算器固定各模型使用相同 token 数，未保证同任务同用量；推理输出计费，工具、缓存写入/存储、税费和重试另算。尚有效优惠的结束后情景只使用已公布费率；历史对照仅还原明确留档的旧价。已退役型号不计算可调用预算，也不作替代推荐，历史成绩仍可查看。最初研究整理阶段未执行部署；PR14 的正式上线已另行完成，见 RELEASES.md，后续发布入口仍见 DEPLOYMENT.md。
