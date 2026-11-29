# EaseBot 全量复现计划（1:1 目录与文件）

> **2026-11-10 文件精简（2026-11-16 增补）：** 根目录保留四份文件——[10天冲刺计划](10天Agent实习冲刺计划.md)、本文件、[学习资料索引](学习计划资料索引.md)、[Harness 工程实践手册](Harness工程实践手册.md)；30 天版已压缩成 10 天并归档（[存档](plan_archive/30天Agent实习学习总计划_2026-11-10_压缩前存档.md)）。旧版 10 天计划、复现手册、P0 执行表，以及配套的逐文件清单/改名清单/命名映射表格与 `_build_*.py`、`_plan_*.md` 等均已删除（在回收站可恢复）；项目文件夹（EaseBot、countbot 等）及其内容未动，相关引用也已一并清掉。

> 2026-11-10 重新定稿。**不再用 10 天版、不再做“mini 版”**：目标是把 CountBot 的全部源码与目录结构复现成 **EaseBot**，目录、文件名、模块边界与上游高度一致，只做品牌改名。
>
> **不设截止日期。** 按“单元”推进，一个单元的判据全过才进入下一个；单元不是自然日，累了就停，不要跳判据。
>
> **2026-11-16 Harness 实践版（v3）：** 复现目标、目录、判据都不变；新增一条贯穿全程的 **Harness 实践线**——每个单元多一次“观察”，每个阶段多一个 H 实验（可复用/跨阶段），阶段末多一次“口述”。12 个能力域、H00—H12、trace 口径、破坏菜单见 [Harness 工程实践手册](Harness工程实践手册.md)。观察产物只进 `runs/`，不改产品树。
>
> 配套文件：
> - [EaseBot/HANDOFF.md](EaseBot/HANDOFF.md)：当前进度、下一步、决策。
> - [EaseBot/NOTES.md](EaseBot/NOTES.md)：每天一行项目日志。
> - [Harness工程实践手册.md](Harness工程实践手册.md)：12 个能力域、H00—H12、证据模板、破坏菜单、面试映射。

## 0. 先把“全量”说清楚

| 项 | 数字 |
|---|---:|
| 源文件（不含 `.git`/`node_modules`/`dist`/`__pycache__`） | **602** |
| 其中手写逻辑 | 168 |
| 仿写（前端/测试/评测/脚本） | 336 |
| 复制改品牌（技能/资源） | 90 |
| 生成物（DB/日志/锁） | 8 |
| 后端 Python | 159 文件 / 约 5.6 万行 |
| 前端 `src` | 276 文件 / 约 8.5 万行 |
| 全仓文本行数 | 约 17.6 万行（含 CSS/i18n/技能） |
| 学习单元 | **74 个 + 1 个生成物单元** |
| 预计学习日 | **约 149 天**（每天 1 单元、3—4 小时；全天投入可并行） |

**“所有文件”的定义：** 最终 `D:\AI\Agent\EaseBot` 的目录树与 CountBot 1:1；每个文件至少满足一条：

1. 你**手写/仿写**并跑过判据；
2. 你**复制后改品牌**，并能解释它的作用；
3. 它由**命令生成**（DB/日志/`dist`/lock），可重建。

不允许：文件缺失、空文件占位、`pass` 占位核心函数、整文件复制后不改品牌。

**不手写、不复制的内容（生成物/第三方）：**

- `.git/`、`node_modules/`、`__pycache__/`、`dist/`、`build/`、`.venv/`：环境/构建产物。
- `frontend/package-lock.json`：`pnpm install` 生成。
- `data/*.db`、`data/logs/*`、`data/cli_traces/*`：运行数据；新仓库只建空目录，首次启动生成。旧日志/轨迹不复制。
- 图标/字体等二进制资源：复制并改名，不算“手写”。

**“高度一致”的验收：** 除品牌文件、生成物、`docs/UPSTREAM.md` 外，`CountBot` 与 `EaseBot` 的相对路径集合应完全相同；同名文件的公开类/函数/路由名保持一致。

### 0.1 这次改了什么（只加实践，不改复现目标）

| 项 | 旧版 | 本版（v3） |
|---|---|---|
| 主线 | 1:1 复现 74 个单元 | **不变**；名字、目录、判据都不动 |
| 每单元 | 读 → 讲 → 写 → 验 → diff | 加“第六步：观”：固定输入跑一次，写 `runs/uXX/harness.md` |
| 每阶段 | 单元判据全过 | 加/复用一个 **H 实验**（45—120 分钟），产出一页结论 |
| 证据 | `runs/uXX/` 功能证据 | **三证**：功能证 + 观测证 + 表达证（40/100 秒口述） |
| 面试 | 阶段末自测 | 每个 H 实验直接对应 1—2 道题，用自己的数字回答 |
| 产品树 | 602 文件 | **不变**；新增产物只进 `runs/` 与手册，不参与 1:1 diff |
| 时间 | 约 149 个学习日 | 不额外加天；观察从项目时间里出，H 实验替换当天部分复现，单元进度顺延 |

**一句话：** 你还是在造 EaseBot，只是每造一块，都要亲手用它、看它、弄坏它一次，并说清楚“没有这块会怎样”。

## 1. 三类动作与优先级

| 动作 | 含义 | 适用 | 验收 |
|---|---|---|---|
| **手写** | 关掉 CountBot，按接口自己写；卡住只看 2—3 行伪代码 | 后端核心：配置/DB/provider/tools/agent/RAG/API/WS | import/单测/命令通过；能讲数据流 |
| **仿写** | 结构照上游，逻辑自己写 | 前端组件、测试、评测、脚本 | `pnpm build`/`pytest`/脚本跑通；交互一致 |
| **复制改品牌** | 复制后只改品牌、路径、示例 | 技能包、图标、i18n、文档 | `rg -i countbot` 为 0；功能不变 |
| **生成** | 由命令产生 | DB/日志/dist/lock | 删除后能重建 |

**优先级：**

- **P0**：不写就跑不起来（配置、DB、provider、tools、agent、RAG、聊天 API/WS、前端壳/聊天）。
- **P1**：主产品能力（会话、认证、设置、MCP、cron、子代理、工作流、前端设置/技能）。
- **P2**：外围集成/功能页（渠道、QQ/TG/微博、团队/工具/MCP/定时/记忆 UI）。
- **P3**：文档、资源、工作空间技能、GitHub 模板。
- **P4**：生成物，不手写。

**顺序原则：** 先底座后上层，先核心后外围；被依赖的文件先写。阶段顺序不完全等于“重要性”，但同一阶段内按 P0→P3 排。

## 2. 命名与目录（只改品牌，不改结构）

**保留：** `backend/ frontend/ rag-bench/ scripts/ tests/ workspace/ docs/ resources/ data/ memory/ config/` 及所有子目录/文件名。

**改名规则：**

| 对象 | CountBot | EaseBot |
|---|---|---|
| 显示名/文案 | `CountBot` | `EaseBot` |
| 路径/包/标识符 | `countbot` | `easebot` |
| 环境变量 | `COUNTBOT_*` | `EASEBOT_*` |
| 图标 | `countbot.ico/png/icns` | `easebot.ico/png/icns` |
| 前端 logo | `countbot-logo.svg` | `easebot-logo.svg` |
| 数据库 | `countbot.db` | `easebot.db` |
| 日志前缀 | `CountBot_` | `EaseBot_` |
| 前端包名 | `countbot-frontend` | `easebot-frontend` |
| localStorage | `CountBot_token` | `EaseBot_token` |
| 技能 frontmatter | `metadata.CountBot` | `metadata.EaseBot` |

**高危点（必须逐项改，不能只改显示文案）：**

1. `backend/utils/runtime_env.py` 的 `COUNTBOT_HOST/PORT` 常量与错误文案。
2. RAG：`COUNTBOT_RAG_CHUNKS/HYBRID/RERANK/EMBEDDING_*/RERANK_*`。
3. `backend/modules/tools/shell.py` 注入给子进程的 `COUNTBOT_CHANNEL/...`。
4. `backend/modules/channels/wechat.py` 的 `COUNTBOT_WECHAT_*`、`client_id`、`channel_version`。
5. `backend/modules/agent/skills.py` 的 frontmatter 键 `CountBot` 与全部 `workspace/skills/*/SKILL.md`。
6. `frontend/src/i18n/locales/*.json` 的 `skills.countbotGuide*` 键，以及 `SkillsLibrary.vue` 的 `countbotGuide` 状态。
7. `frontend/src/modules/system/SystemSidebar.vue`、`LoginView.vue` 的 `CountBot_token`/品牌/外链。
8. `start_desktop.py` 的 `countbot.desktop.app`、窗口标题、`COUNTBOT_PORT` 提示。
9. `backend/database.py` 的 DB 文件名；`utils/logger.py` 的日志前缀。
10. 上游链接 `github.com/countbot-ai/countbot`、`countbot.cn`：**代码/UI 里不保留**；统一放到 `docs/UPSTREAM.md` 作为出处说明，验收 `rg` 时排除该文件。

**执行时点：** U00 先写“品牌基线”（新代码只用 EaseBot），U123 做全仓清零与 `rg` 验收。中间每写一个文件都按 EaseBot 命名，避免最后大返工。

## 3. 环境与依赖

```powershell
cd D:\AI\Agent\EaseBot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

cd frontend
pnpm install
pnpm build
```

- Python 3.10.6（已验证）；Node 18+；pnpm 10。
- 无 API Key 时：H01 在 `runs/h01/probe.py` 写 echo provider 跑控制流（只用于观察，不进产品）；真实 provider 在设置页配 key。
- 端口：`EASEBOT_HOST` / `EASEBOT_PORT`，默认 `127.0.0.1:8000`。
- 依赖体积：`scrapling`/`camoufox` 是可选大依赖，不装会自动回退；MCP 默认关闭。

## 4. 每个文件怎么写（五步法）

1. **读：** 先读 CountBot 同路径文件。≤200 行整读；>200 行按函数分段，只读今天要写的段。
2. **讲：** 合上文件，用 3 句话讲清“输入/输出/失败”；讲不出就再读，不要开始写。
3. **写：** 在 EaseBot 同路径从空白写；先接口/类型，再主流程，最后异常与边界。
4. **验：** 跑该单元判据（import/单测/命令/页面/截图）。
5. **diff：** 与 CountBot 对比，只找“漏了哪条分支/哪个字段/哪个错误码”，不追求逐行一样。

### 4.1 增量构建：同一文件允许多次进入

全量复现不是“从头写到尾一次启动”。有些文件第一次只写最小可用路径，等依赖齐了再补全；最终以 CountBot 同路径文件为准。

| 文件 | 首次（最小可用） | 补全 |
|---|---|---|
| `backend/app.py` | U13：config/DB/日志/health + 静态目录条件挂载 | U62：core 装配；U70/U72/U90：挂 MCP/cron/channels；U123：终检 |
| `backend/modules/tools/setup.py` | U32：注册已完成的工具 | U33—U35：每完成一个工具回来加注册 |
| `backend/modules/agent/loop.py` | U44：无工具→单工具→预算/取消 | U62：接流式 API/WS、工具通知 |
| `backend/api/chat.py` | U62：`/send` 非流式 + 会话 CRUD | U63/U64：流式/WS/通知 |
| `frontend/src/App.vue` | U80：壳 + 路由出口 + 登录 | U85—U109：逐模块挂载 |
| `frontend/src/modules/chat/*` | U85：窗口/列表/发送 | U86/U87：消息项/工具卡/流 reducer |
| `workspace/skills/*` | U122：先复制 3 个核心技能 | U122：其余 11 个补齐并改品牌 |

**规则：** 第一次进入时在文件头写 `# TEMP(U13): 最小装配，U62 补全`；补全时删掉标记。单元按“首次创建”划分，补全部分在卡片里注明。

**每天收尾：**

- `runs/uXX/` 落证据（命令输出、日志、截图、diff 摘要）。
- `NOTES.md` 一行：`UXX | 做了什么 | 证据 | 卡点`。
- `HANDOFF.md` 更新“当前单元/下一步/未决”。

### 4.2 第六步“观”：每个单元多做的三件事

原有五步（读 → 讲 → 写 → 验 → diff）不变；每个单元收尾再加 10—20 分钟：

1. **固定输入跑一次。** 按单元判据跑，把命令、输出、trace 路径记下来；不要只跑“能过”的那条，顺手跑一条“坏输入”。
2. **填一张观察卡。** 写到 `runs/uXX/harness.md`（模板见[手册 §2.1](Harness工程实践手册.md)）：场景、观测、对照、结论。至少写清：看见了什么、哪里不符合预期、这条机制在哪个文件哪一段。
3. **说三句话 + 一句反事实。** 输入/输出/失败；再说“如果没有这个机制，会发生什么”。说不出来，说明这个单元还没懂，回去看那一段。

> 它是“看一眼”，不是新任务。没有数字就写“未测”，不要编。

### 4.3 三证与目录

| 证 | 证明什么 | 放哪 |
|---|---|---|
| 功能证 | 代码能跑、判据能过 | `runs/uXX/`（原有） |
| 观测证 | 机制真的发生 | `runs/uXX/harness.md`、trace、outcome JSON、before/after 表 |
| 表达证 | 你能讲出来 | 阶段末 40/100 秒口述，写进 `DailyRecord/`（按 dailyrecord-qa 格式） |

H 实验单独放 `runs/hXX/`：`report.md` + `data/`。`runs/` 已在 §7.2 的允许差异内，不参与产品树 1:1 验收。

**禁止：** 整文件复制进 EaseBot；把 `countbot` 字符串留在代码里；用 `pass` 占位核心函数；跳过判据进入下一单元；为了观察改产品结构。

## 5. 阶段地图

| 阶段 | 单元 | 文件数 | 行数 | 预计天 | 结束时能做什么 |
|---|---|---:|---:|---:|---|
| 0 地基 | U00—U01 | 15 | 96 | 2 | 空骨架能 import；环境可复现 |
| 1 配置/DB/基础设施 | U10—U14 | 25 | 3,277 | 8 | `python start_dev.py` 起服务；DB 建表；配置可读写 |
| 2 Provider | U20—U23 | 9 | 3,396 | 7 | 统一接口跑通流式与工具调用 |
| 3 Tools | U30—U35 | 23 | 8,227 | 11 | 模型能调工具；坏输入被三层拒绝 |
| 4 Agent | U40—U47 | 16 | 7,333 | 16 | 完整循环、上下文、子代理、工作流 |
| 5 RAG/Wiki | U50—U54 | 13 | 2,876 | 8 | 切分→BM25/向量→融合→重排→引用 |
| 6 API/WS/会话/认证 | U60—U67 | 30 | 14,919 | 18 | HTTP/WS 可用；前端可接 |
| 7 Agent 扩展 | U70—U73 | 23 | 4,863 | 7 | MCP、外部代理、cron、队列 |
| 8 前端壳与聊天 | U80—U88 | 167 | 46,098 | 21 | 浏览器里能聊天、看工具/推理、切会话 |
| 9 渠道 | U90—U94 | 14 | 11,264 | 11 | 微信/企微/飞书/钉钉/QQ/TG/微博/小智 |
| 10 前端功能页 | U100—U109 | 112 | 38,794 | 21 | 设置/技能/工具/团队/MCP/定时/记忆/Wiki |
| 11 测试/评测/脚本/桌面 | U110—U113 | 48 | 10,829 | 8 | pytest、rag-bench、CLI、桌面 |
| 12 文档/资源/技能/收口 | U120—U123 | 99 | 20,878 | 11 | README、图标、技能包、全局改名、E2E |
| 生成物 | U999 | 8 | 3,352 | 0 | DB/日志/dist/lock 可重建 |

> 文件数含二进制/资产；行数只统计文本。总计 602 文件、约 17.6 万行、约 149 个学习日。

### 5.1 Harness 阶段叠加表

> 每个阶段照常写代码；下表只规定“这个阶段要看见什么、至少弄坏一次什么、收口做哪个 H 实验”。观察卡写进 `runs/uXX/harness.md`；H 实验写进 `runs/hXX/`。详细手段见[手册 §4](Harness工程实践手册.md)，实验步骤见[手册 §5](Harness工程实践手册.md)。

| 阶段 | 本阶段要“看见”什么 | 单元观察项（至少记一条） | 破坏实验（至少一个） | H 实验 |
|---|---|---|---|---|
| 0 地基 U00—U01 | 一次任务的最小 trace 结构 | 读 CountBot 一条 CLI trace：任务级字段/步骤级字段/缺什么 | 删一个 `__init__.py`，看 import 报错是否可读 | H00 |
| 1 配置/DB U10—U14 | 配置优先级、DB 状态、日志里的 trace | U10 默认/覆盖/坏值；U11 init 幂等 + CRUD 前后状态；U12 日志字段 | 写坏配置/重复 init，看是否报清晰错误 | H00→H01 准备 |
| 2 Provider U20—U23 | 一次模型调用的时间线 | U20 五类 chunk；U21 TTFT/finish_reason/坏 JSON/悬空 tool_calls；U23 选中/回退 | 坏 key、超时、断网 | H01 |
| 3 Tools U30—U35 | 工具失败的“五段归因” | U30 outcome 字段；U31 schema 拒绝；U33 越界；U34 超时/危险命令 | 未知工具、坏参数、`../` 越界、超时 | H03 |
| 4 Agent U40—U47 | 循环五变量 + 上下文预算 + 子代理/图 | U43 预算/裁剪；U44 迭代/终止/去重；U46 隔离；U47 节点/边/环 | 预算耗尽、取消、重复调用、成环 | H02、H04、H06（H10 可在 U41 起） |
| 5 RAG/Wiki U50—U54 | 召回/排序/生成分层 | U50 chunk 统计；U52 RRF/降级；U54 引用/拒答 | 空检索、无关块、换 embedding | H07 |
| 6 API/WS U60—U67 | 流式事件序列与会话落库 | U62 SSE/TTFT/停止；U64 广播/重连 | 断线、重连、停止 | H08 |
| 7 扩展 U70—U73 | 外部能力的边界 | U70 发现/重连；U72 重复触发；U73 队列/限流 | server down、重复 cron、队列突发 | H09 |
| 8 前端壳 U80—U88 | reducer 回放与错误态 | U87 事件回放；U86 工具卡/推理块 | 乱序事件、缺 done | H08 复用 |
| 9 渠道 U90—U94 | inbound→outbound 的 trace 与重试 | U91 映射/重试；U92—U94 mock 收发 | 重复消息、发送失败 | H09 复用 |
| 10 前端功能页 U100—U109 | 配置脱敏、技能、记忆 | U100 保存/回显；U103 技能开关；U108 记忆统计 | 敏感字段泄露、技能冲突 | H10（U41 起，U122 收口） |
| 11 测试/评测 U110—U113 | 契约测试、评测台、回归 | U110 契约测试；U112 指标/门禁 | 改一处、回滚 | H11 |
| 12 文档/收口 U120—U123 | 全链路、成本、品牌 | U123 干净环境/E2E/成本 | 删生成物重建、品牌残留 | H12 |

### 5.2 H 实验索引（H00—H12）

| 实验 | 名称 | 触发单元 | 时长 | 主要能力域 | 证据 |
|---|---|---|---|---|---|
| H00 | Trace 解剖 | U01（现在就能做） | 30—45 分钟 | 9 可观测 | `runs/h00/report.md` + `trace-schema-v0.md` |
| H01 | 一次模型调用的全链路 | U23 | 60 分钟 | 2 上下文、9 可观测、11 成本 | `runs/h01/report.md` |
| H02 | 上下文预算与 prompt cache | U43 | 60—90 分钟 | 2 上下文 | `runs/h02/report.md` |
| H03 | 工具契约与失败归因 | U35 | 90 分钟 | 4 工具、5 权限、9 可观测 | `runs/h03/` |
| H04 | 循环治理 | U44 | 90 分钟 | 1 循环、3 状态、11 成本 | `runs/h04/` |
| H05 | 状态、压缩与恢复 | U60 | 90 分钟 | 2 上下文、3 状态、8 记忆 | `runs/h05/` |
| H06 | 图编排与多 Agent | U47 | 90 分钟 | 6 图、7 多 Agent | `runs/h06/` |
| H07 | RAG 评测闭环 | U54（U112 加深） | 120 分钟 | 8 RAG、10 评估、12 幻觉 | `runs/h07/` |
| H08 | 流式与 WebSocket 可观测 | U64 | 60 分钟 | 9 可观测 | `runs/h08/` |
| H09 | MCP、Cron、队列边界 | U73 | 90 分钟 | 4 工具、5 权限、9 可观测 | `runs/h09/` |
| H10 | 技能与路由 | U41（U122 加深） | 90 分钟 | 2 上下文、11 成本 | `runs/h10/` |
| H11 | 失败样本 → 回归集 | U112 | 90 分钟 | 10 评估、12 恢复 | `runs/h11/` |
| H12 | 成本、漂移与收官复盘 | U123 | 120 分钟 | 1/9/11/12 综合 | `runs/h12/` |

**规则：** H 实验不通过，不阻塞下一阶段开工，但必须在 `HANDOFF.md` 的“未决”里写清缺哪一项；下一阶段收口前补完。连续两个阶段欠账，停下来先补，不要继续堆功能。

> 跨阶段实验：H07 在 U54 做最小版、U112 用 rag-bench 加深；H10 在 U41 做加载/触发、U122 用 14 个技能收口。表里只标“主收口阶段”。

### 5.3 12 个能力域（速查）

> 12 域 × 4 个核心手段 + 7 条横切 = **55 条**；每条的动作、落点、练法、对应题见[手册 §4](Harness工程实践手册.md)。这张表只用来看“我这一阶段在练哪一格”。
>
> 表中 `agent/...`、`tools/...`、`rag/...` 省略了 `backend/modules/` 前缀；`tests/`、`rag-bench/`、`scripts/` 是仓库根目录。

| 域 | 一句话 | 主要 EaseBot 落点 | 对应 H | 核心手段 |
|---|---|---|---|---|
| 1 循环治理 | 一圈怎么转、什么时候停 | `agent/loop.py` | H04 | 五变量、预算四闸、终止三层、去重/取消 |
| 2 上下文治理 | 这一轮喂什么、怎么压 | `agent/context.py` | H02/H05 | 五段分层、选压截、7 留 4 丢、稳定前缀/Reset |
| 3 状态与检查点 | 做到哪了、断了怎么接 | `agent/task_manager.py`、`session/` | H05 | 状态外置、checkpoint、state diff、记忆分层 |
| 4 工具契约与执行 | 工具怎么描述、校验、归因 | `tools/` | H03 | 契约、三段校验、outcome 投影、重试安全 |
| 5 权限与安全 | 谁能动什么、什么要审批 | `tools/`、`auth/` | H03/H09 | 三级权限、沙箱、注入防护、脱敏审计 |
| 6 图编排 | 节点/边/状态怎么流 | `agent/workflow.py` | H06 | state schema、三类边、checkpoint、fan-in |
| 7 多 Agent 协作 | 子任务怎么分、结果怎么收 | `agent/subagent.py` | H06 | 隔离、handoff、并发/深度、仲裁 |
| 8 记忆与 RAG | 记什么、从哪找证据 | `agent/memory.py`、`rag/` | H07 | 记忆分层、切分、混合/RRF/重排、评测 |
| 9 可观测 | 怎么知道它做了什么 | `scripts/cli_chat.py`、日志 | H00/H01/H08 | 两层 trace、七类对象、指标、归因/回放 |
| 10 评估与回归 | 怎么证明改好了 | `tests/`、`rag-bench/` | H07/H11 | 固定集、单变量、门禁、失败样本 |
| 11 成本与路由 | 钱花在哪、用哪个模型 | `providers/`、配置 | H10/H12 | 预算分层、三层路由、成本组合拳、降级 |
| 12 漂移/幻觉/恢复 | 跑偏/胡说/出错怎么兜 | 全局 | H11/H12 | 五信号、四层防线、拦截降级、事故闭环 |

## 6. 单元清单

> 每个单元固定五段：**文件 / 先学 / 参考 / 写什么 / 判据**；有难点的加“难点提示”。
> 文件超过 10 个的单元只列主要目录，逐文件明细按 CountBot 同路径对照。
> 每个文件的“手写 / 仿写 / 复制 / 生成”按第 1 节的四类动作判断，写完跑该单元卡片的判据。
> **第六行是 Harness（v3 新增）：** 关键单元末尾有一条“**Harness 观察**”；没写这条的单元，按 §5.1 的阶段观察项执行。它只要求“跑一次、看一眼、记一行”，不是新任务。

## 阶段 0｜地基

> 目标：空骨架能 import；不写业务。先学：Python 包、依赖清单、目录约定。

### U00｜仓库骨架与命名基线（1 天）

- 15 个文件；主要目录：`.` ×4；`backend` ×2；`backend/api` ×1；`backend/models` ×1；`backend/modules` ×1；`backend/modules/websocket` ×1；`backend/utils` ×1；`backend/ws` ×1；`frontend/src/modules/chat` ×1；`frontend/src/modules/settings` ×1
- 完整清单见 CountBot 同路径目录
- **先学：** 目录即架构；包声明；依赖清单；忽略文件；品牌基线
- **写什么：** 按 CountBot 建同名目录（骨架对照 CountBot 同名目录）；先写 requirements/.gitignore/.flake8；所有包 __init__.py；建 EaseBot 命名规则（CountBot→EaseBot / countbot→easebot / COUNTBOT→EASEBOT）
- **判据：** 目录树与 CountBot 同构；`python -c "import backend"` 成功；`rg -i countbot` 在新建骨架里为 0（排除 `docs/UPSTREAM.md`）

### U01｜环境与依赖安装（1 天）

- 本单元无源码文件：环境准备/收口检查，按判据执行。
- **先学：** Python 3.10 / Node 18+ / pnpm；venv；依赖分层
- **写什么：** 建 venv；装 requirements.txt；装 frontend 依赖；记录版本；不把 node_modules/.venv 入库
- **判据：** `python -V`、`node -v`、`pnpm -v` 可复现；`pip check` 无冲突

## 阶段 1｜配置 / 数据库 / 基础设施

> 目标：`python start_dev.py` 起服务，DB 建表，配置可读写。先学：FastAPI lifespan、SQLAlchemy 2.0 async、Pydantic v2。

### U10｜配置 schema 与加载器（2 天）

- `backend/modules/config/__init__.py`（1 行，手写）
- `backend/modules/config/loader.py`（145 行，手写）
- `backend/modules/config/schema.py`（389 行，手写）
- **先学：** Pydantic v2 模型/校验/默认值；配置优先级；DB settings 覆盖
- **参考：** `backend/modules/config/schema.py:1-389`；`loader.py:1-145`
- **写什么：** ProviderConfig/ModelConfig/PersonaConfig/SecurityConfig/WorkspaceConfig/HeartbeatConfig；ConfigLoader.load()；坏值报错
- **判据：** `ConfigLoader().load()` 返回完整配置；缺字段有默认；非法值报清晰错误
- **Harness 观察：** 改一个字段，看默认值/文件/DB 三层谁覆盖谁；保存一份脱敏 config 快照到 `runs/u10/harness.md`。这是 H00→H01 的输入侧观察。

### U11｜ORM 模型与数据库（2 天）

- `backend/database.py`（280 行，手写）
- `backend/models/agent_team.py`（72 行，手写）
- `backend/models/cron_job.py`（55 行，手写）
- `backend/models/message.py`（36 行，手写）
- `backend/models/personality.py`（43 行，手写）
- `backend/models/session.py`（65 行，手写）
- `backend/models/setting.py`（20 行，手写）
- `backend/models/task.py`（31 行，手写）
- `backend/models/tool_conversation.py`（45 行，手写）
- **先学：** SQLAlchemy 2.0 async；aiosqlite；Base.metadata；兼容迁移
- **参考：** `backend/database.py:1-280`；`backend/models/session.py:1-65`
- **写什么：** 9 张表（setting/session/message/personality/task/cron_job/agent_team/tool_conversation）；get_db_session_factory；init_db；DB 文件名 easebot.db
- **判据：** `init_db` 后 sqlite 表齐全；Session/Message CRUD 通

### U12｜日志/路径/环境/网络（1 天）

- `backend/utils/datetime_utils.py`（15 行，手写）
- `backend/utils/logger.py`（126 行，手写）
- `backend/utils/network.py`（47 行，手写）
- `backend/utils/paths.py`（92 行，手写）
- `backend/utils/runtime_env.py`（62 行，手写）
- **先学：** loguru；pathlib；环境变量；本机 IP
- **写什么：** setup_logger；APPLICATION_ROOT/RUNTIME_ROOT/DATA_DIR/WORKSPACE_DIR/CONFIG_DIR；EASEBOT_HOST/PORT；get_local_ips
- **判据：** 日志写到 data/logs/EaseBot_*.log；EASEBOT_PORT 覆盖生效

### U13｜应用装配与启动脚本（2 天）

- `backend/app.py`（642 行，手写）
- `backend/utils/file_dialog.py`（175 行，手写）
- `backend/utils/process_manager.py`（242 行，手写）
- `start_app.py`（137 行，手写）
- `start_dev.py`（120 行，手写）
- **先学：** FastAPI lifespan/CORS/StaticFiles；uvicorn；进程管理
- **参考：** `backend/app.py:20-120`；`start_app.py:57-136`
- **写什么：** **先写最小版 app.py**：config/DB/日志/health + 静态目录条件挂载（无 `frontend/dist` 也能起）；start_app.py/start_dev.py；provider/tools/agent/session/RAG/WS/routers 的全量装配留到 **U62 补全**。
- **判据：** `python start_dev.py` 启动；`/api/system/health` 200；没有前端构建产物也能起。
- **Harness 观察：** 记启动耗时、lifespan 里各组件的装配顺序、health 返回字段，写一条“启动 trace”到 `runs/u13/harness.md`；H01 会复用。
- **补全：** U62 把 lifespan 的共享组件与路由全部接上；第一次写时在文件头标 `# TEMP(U13)`。

### U14｜工作空间解析与播种（1 天）

- `backend/modules/workspace/__init__.py`（10 行，手写）
- `backend/modules/workspace/manager.py`（351 行，手写）
- `backend/modules/workspace/seeding.py`（76 行，手写）
- **先学：** workspace 路径回退；资源播种；幂等 marker
- **参考：** `backend/modules/workspace/manager.py:1-351`；`seeding.py:32-76`
- **写什么：** WorkspaceManager.resolve_workspace_path_or_default；seed_bundled_workspace_resources；.builtin_skills_seeded/.ai_quick_reference_seeded
- **判据：** workspace 生成 skills/ 与 AI_QUICK_REFERENCE.md；重启不重复复制

## 阶段 2｜Provider（模型接入）

> 目标：统一 provider 接口跑通流式与工具调用。先学：SSE、async generator、OpenAI/Anthropic SDK。

### U20｜Provider 基类/工具解析/thinking（1 天）

- `backend/modules/providers/__init__.py`（15 行，手写）
- `backend/modules/providers/base.py`（165 行，手写）
- `backend/modules/providers/thinking_profiles.py`（162 行，手写）
- `backend/modules/providers/tool_parser.py`（130 行，手写）
- **先学：** async generator；dataclass；SSE delta；正则解析
- **参考：** `backend/modules/providers/base.py:17-165`；`tool_parser.py:22-43`
- **写什么：** StreamChunk/ToolCall/LLMProvider；ToolCallParser 三段式；thinking_profiles 请求字段
- **判据：** 构造 content/reasoning/tool_call/error/done 五类 chunk；三种文本各解析 1 条

### U21｜OpenAI Provider（3 天）

- `backend/modules/providers/openai_provider.py`（1174 行，手写）
- **先学：** OpenAI SDK；chat/chat_stream；tool_call 分片；错误与重试；key 轮换
- **参考：** `openai_provider.py:42-350`（流式）、`223-328`（分片）、`356-372`（坏 JSON）、`532-645`（悬空 tool_calls）
- **写什么：** chat/chat_stream；delta 按 index 分桶；finish_reason 才成型；_parse_json_arguments 哨兵；sanitize 悬空 tool_calls；timeout 处理
- **判据：** 流式逐字输出；工具参数分片拼回完整 JSON；缺 done 不挂；坏 JSON 变 error_class 而非崩溃
- **Harness 观察：** 记首字延迟、总耗时、`finish_reason`、usage/token、chunk 数；跑一次坏 key/坏 JSON，记错误分类与是否重试。H01 的主数据从这里来。
- **难点提示：** 先写非流式 chat，再写 chat_stream；tool_call 参数一定等 finish_reason 再 json.loads；坏 JSON 用哨兵 key，不抛异常。

### U22｜Anthropic Provider（2 天）

- `backend/modules/providers/anthropic_provider.py`（1108 行，手写）
- **先学：** Anthropic Messages API；tool_use/tool_result；SDK 与 HTTP 双路径
- **参考：** `anthropic_provider.py:1-200`（消息转换与流事件）
- **写什么：** 消息格式转换；流事件映射；thinking 字段；fallback
- **判据：** 同一 LLMProvider 接口可切换；流式与工具调用可用

### U23｜Provider 工厂/注册表/运行态（1 天）

- `backend/modules/providers/factory.py`（95 行，手写）
- `backend/modules/providers/registry.py`（263 行，手写）
- `backend/modules/providers/runtime.py`（284 行，手写）
- **先学：** provider metadata；key 轮换；可用性判定
- **参考：** `factory.py:1-95`；`registry.py:1-263`；`runtime.py:1-284`
- **写什么：** create_provider；get_all_providers/get_provider_metadata；ProviderRuntimeState/KeyRotator；find_first_selectable_provider
- **判据：** 按 config 选中 provider；无 key 时 selectable=False 且能回退

## 阶段 3｜Tools（工具层）

> 目标：模型能调工具，坏输入被三层拒绝。先学：JSON Schema、async subprocess、路径安全、错误分类。

### U30｜工具执行契约/outcome/失败隔离（1 天）

- `backend/modules/tools/_failure.py`（143 行，手写）
- `backend/modules/tools/execution.py`（492 行，手写）
- `backend/modules/tools/execution_context.py`（95 行，手写）
- `backend/modules/tools/outcome_projection.py`（197 行，手写）
- **先学：** 状态机；错误分类；重试安全；副作用状态；投影
- **参考：** `tools/execution.py:135-271`；`outcome_projection.py:1-197`
- **写什么：** ExecutionState/ErrorCategory/RetrySafety/SideEffectState；ToolResult/ToolExecutionOutcome；fingerprint_arguments；project_attempt；format_failure
- **判据：** `pytest tests/test_tool_execution_contract.py` 通过；三类错误映射正确

### U31｜Tool 基类与 Registry（2 天）

- `backend/modules/tools/base.py`（223 行，手写）
- `backend/modules/tools/registry.py`（787 行，手写）
- **先学：** JSON Schema 关键字；async；注册表缓存；三类拒绝
- **参考：** `tools/base.py:89-223`；`registry.py:171`（register）、`241`（解析失败）、`296`（definitions）、`378`（outcome）、`545`（execute）
- **写什么：** Tool(name/description/parameters/execute/validate_params/to_schema)；Registry.register/get_definitions/execute/execute_outcome/render_outcome；additionalProperties
- **判据：** 成功/未知工具/参数类型错/路径越界四条路径各一条输出；definitions 顺序稳定
- **Harness 观察：** 记 definitions 数量、每条拒绝的 `error_category`、未知工具与参数错的路径；H03 会用这四条做五段归因。
- **难点提示：** validate_params 写成纯函数；registry.execute 只做查表→校验→执行→渲染，异常转 outcome。

### U32｜工具装配与内置注册（1 天）

- `backend/modules/tools/__init__.py`（29 行，手写）
- `backend/modules/tools/setup.py`（231 行，手写）
- **先学：** 依赖注入；按配置注册；工作空间/安全参数
- **写什么：** register_all_tools；workspace/command_timeout/restrict 参数；**先注册已完成工具**；U33—U35 每完成一个工具，回来在 setup.py 加一行注册。
- **判据：** 当前已注册工具数量/名称符合配置；关掉的功能不出现。

### U33｜文件系统/路径沙箱/搜索/审计（2 天）

- `backend/modules/tools/_path_resolver.py`（40 行，手写）
- `backend/modules/tools/file_audit_logger.py`（423 行，手写）
- `backend/modules/tools/file_search.py`（321 行，手写）
- `backend/modules/tools/filesystem.py`（868 行，手写）
- **先学：** 路径解析；越界；行号读写；审计日志
- **参考：** `filesystem.py:62-76`（越界）；`_path_resolver.py:16-40`
- **写什么：** _path_resolver.resolve_path；WorkspaceValidator；ReadFile/WriteFile/EditFile/ListDir/FileSearch；FileAuditLogger
- **判据：** 读写/编辑/搜索成功；../ 越界被拒；审计日志落盘
- **Harness 观察：** 用 `../`、绝对路径、符号链接三种越界各试一次；记拒绝点、审计日志字段、写文件是否原子。H03 的权限/安全样本。
- **难点提示：** 路径安全用 resolve + relative_to，不要 startswith；写文件先写临时文件再替换。

### U34｜Shell/Web/截图/媒体（2 天）

- `backend/modules/tools/screenshot.py`（429 行，手写）
- `backend/modules/tools/send_media.py`（593 行，手写）
- `backend/modules/tools/shell.py`（755 行，手写）
- `backend/modules/tools/web.py`（511 行，手写）
- **先学：** subprocess；超时；危险命令；httpx/bs4；截图；媒体
- **参考：** `shell.py:250-264`（环境注入）；`web.py:1-100`；`send_media.py:1-100`
- **写什么：** ExecTool/ExecToolSafe/is_dangerous_command；WebFetchTool；ScreenshotTool；SendMediaTool
- **判据：** 命令超时被杀；危险命令拒绝；网页转文本；截图/媒体路径正确

### U35｜记忆/子代理/工作流/外部工具（3 天）

- `backend/modules/tools/conversation_history.py`（562 行，手写）
- `backend/modules/tools/external_coding_agent.py`（323 行，手写）
- `backend/modules/tools/memory_tool.py`（376 行，手写）
- `backend/modules/tools/monitoring.py`（276 行，手写）
- `backend/modules/tools/spawn.py`（190 行，手写）
- `backend/modules/tools/workflow_tool.py`（289 行，手写）
- `backend/modules/tools/xiaozhi_message.py`（74 行，手写）
- **先学：** 工具包装；依赖注入；子代理/工作流；CLI adapter
- **写什么：** MemoryWrite/Search/Read；SpawnTool；WorkflowTool；ExternalCodingAgentTool；ConversationHistory；monitoring；xiaozhi
- **判据：** 记忆增删查；spawn 一轮；workflow pipeline；外部命令 dry-run

## 阶段 4｜Agent（循环 / 上下文 / 子代理 / 工作流）

> 目标：完整 Agent 循环、上下文、子代理、工作流。先学：ReAct、prompt cache、并发/取消。

### U40｜记忆/分析/任务取消（1 天）

- `backend/modules/agent/__init__.py`（18 行，手写）
- `backend/modules/agent/analyzer.py`（118 行，手写）
- `backend/modules/agent/compactor.py`（0 行，手写）
- `backend/modules/agent/memory.py`（240 行，手写）
- `backend/modules/agent/task_manager.py`（32 行，手写）
- **先学：** markdown 行存储；分析器；取消令牌
- **写什么：** MemoryStore read/append/search/delete/get_recent；MessageAnalyzer；CancellationToken
- **判据：** 记忆文件行操作正确；取消令牌能中断循环

### U41｜技能加载/配置/Schema（3 天）

- `backend/modules/agent/skills.py`（983 行，手写）
- `backend/modules/agent/skills_config.py`（259 行，手写）
- `backend/modules/agent/skills_schema.py`（1063 行，手写）
- **先学：** YAML frontmatter；渐进披露；技能 schema；元信息
- **参考：** `agent/skills.py:85`、`221-229`（metadata 键）；`skills_schema.py:1-100`
- **写什么：** SkillsLoader 解析 SKILL.md；metadata.EaseBot.requires/always；SkillConfigManager；SkillConfigSchema；坏 frontmatter 告警
- **判据：** 加载 14 个技能；开关/依赖生效；坏文件只 warning 不崩

### U42｜提示词与性格（1 天）

- `backend/modules/agent/personalities.py`（212 行，手写）
- `backend/modules/agent/prompts.py`（154 行，手写）
- **先学：** system prompt 分节；人格合并；动态变量
- **写什么：** prompts.py 身份/规则/技能目录；personalities.py 内置人格；persona 覆盖
- **判据：** build_system_prompt 含身份/规则/技能目录；切换人格生效

### U43｜上下文构建（2 天）

- `backend/modules/agent/context.py`（831 行，手写）
- **先学：** 消息拼装；system 稳定；动态 user；历史裁剪；摘要
- **参考：** `agent/context.py:499-567`（build_messages）、`613-666`（动态 user）、`685-706`（assistant 入栈）
- **写什么：** build_messages；add_assistant_message；_build_dynamic_user_context；summary；token/轮数裁剪
- **判据：** 两次请求 system 字节一致；动态段在 user；超长历史被裁剪
- **Harness 观察：** 统计 system/历史/检索/当前 user 四段字节或估算 token；改时间/人格后 diff system；记裁剪条数与是否拆 tool 对。H02 的主数据。
- **难点提示：** system 只放稳定内容；时间/称呼/摘要放 user；裁剪从最旧整轮丢，不拆 tool 对。

### U44｜Agent 循环核心（3 天）

- `backend/modules/agent/loop.py`（940 行，手写）
- **先学：** ReAct；预算；工具批次；重试；取消；key 轮换
- **参考：** `agent/loop.py:202-254`（初始化）、`279-430`（循环/工具批次）、`759-780`（终止）、`881-904`（execute_tool）
- **写什么：** process_message；while max_iterations；tool_calls_buffer；execute_tool；tool_call 对齐；四类终止
- **判据：** 正常/坏参数/工具异常/预算耗尽/取消五条 trace
- **Harness 观察：** 五条 trace 各记迭代数、工具数、终止原因、token、耗时；再注入一次重复 `tool_call` 看是否去重。H04 直接复用。
- **难点提示：** 先跑通无工具→单工具→多工具→预算耗尽；tool_calls 与 tool 结果必须一一对应；取消在每个 await 前检查。

### U45｜心跳与主动问候（2 天）

- `backend/modules/agent/heartbeat.py`（572 行，手写）
- **先学：** 后台任务；cron 触发；幂等；问候策略
- **写什么：** HeartbeatService/Dispatch；ensure_heartbeat_job；配置开关
- **判据：** 开启后生成任务；重复启动不重复；关闭后不触发

### U46｜子代理（2 天）

- `backend/modules/agent/subagent.py`（1101 行，手写）
- **先学：** 上下文隔离；任务状态；结构化回传；并发
- **参考：** `agent/subagent.py:127`（SubagentManager）
- **写什么：** SubagentManager；SubagentTask；spawn 接口；WS 通知
- **判据：** 主/子两条 trace；子任务失败可归因；并发上限生效

### U47｜多 Agent 工作流/团队命令（2 天）

- `backend/modules/agent/team_commands.py`（87 行，手写）
- `backend/modules/agent/workflow.py`（723 行，手写）
- **先学：** pipeline/graph/council；依赖；环检测；条件
- **参考：** `agent/workflow.py:64`（Engine）、`370/433/594`（pipeline/graph/council）
- **写什么：** WorkflowEngine.run_pipeline/run_graph/run_council；AgentSlot；_detect_cycle；team_commands
- **判据：** 三种模式各跑一次；环检测报错；/team 命令解析
- **Harness 观察：** 记每种模式的节点状态、边决策、子任务回传字段；注入一个环看报错；对比子 Agent 隔离前后主窗口 token。H06 主数据。

## 阶段 5｜RAG / Wiki

> 目标：RAG 全链路（切分→BM25/向量→融合→重排→引用）。先学：BM25、embedding、余弦、RRF。
> **依赖顺序：** U50 的 chunker → U53 的 wiki index/service → U50 的 bm25_store → U51 → U52 → U54。`bm25_store`/`rag/service` 依赖 `wiki.index`/`WikiService`，先有 U53 再写它们。

### U50｜标题切分与 BM25（1 天）

- `backend/modules/rag/chunker.py`（227 行，手写）
- `backend/modules/rag/stores/bm25_store.py`（217 行，手写）
- **先学：** Markdown 标题栈；代码围栏；BM25；倒排
- **参考：** `rag/chunker.py:52-227`；`rag/stores/bm25_store.py:57-66`、`134-160`
- **写什么：** HeadingChunker；ChunkedBM25Index；title×3/tags×2；绝对+相对阈值
- **判据：** heading_path 正确；top-k 合理；chunk_id 可回溯

### U51｜Embedding 与向量存储（1 天）

- `backend/modules/rag/embeddings.py`（124 行，手写）
- `backend/modules/rag/stores/vector_store.py`（194 行，手写）
- **先学：** embedding API；余弦；dim 锁定；持久化
- **参考：** `rag/embeddings.py:58-70`；`rag/stores/vector_store.py:55-129`
- **写什么：** EmbeddingClient；VectorStore add/search/save/load；零向量
- **判据：** 同文本向量稳定；dim 冲突报错；top-k 与手算一致

### U52｜混合检索/重排/RAG 服务（1 天）

- `backend/modules/rag/__init__.py`（11 行，手写）
- `backend/modules/rag/reranker.py`（135 行，手写）
- `backend/modules/rag/retriever.py`（99 行，手写）
- `backend/modules/rag/service.py`（255 行，手写）
- `backend/modules/rag/stores/__init__.py`（4 行，手写）
- **先学：** RRF；bi/cross encoder；降级；增量同步
- **参考：** `rag/retriever.py:23-43`、`57-82`；`rag/reranker.py:71-121`；`rag/service.py:171-248`
- **写什么：** rrf_scores(k=60)；HybridRetriever；RerankerClient；RagService.sync/search_chunks；mtime 增量
- **判据：** RRF 与手算一致；Dense 失败回落 BM25；换模型拒绝复用

### U53｜Wiki 索引与服务（2 天）

- `backend/modules/wiki/__init__.py`（10 行，手写）
- `backend/modules/wiki/index.py`（322 行，手写）
- `backend/modules/wiki/service.py`（329 行，手写）
- **先学：** frontmatter；BM25 索引；CRUD；slug
- **写什么：** BM25Index；WikiService list/get/create/update/delete/search；concepts/*.md
- **判据：** wiki CRUD；搜索命中；slug 去重

### U54｜Wiki 工具/RAG 编排（3 天）

- `backend/modules/wiki/tool.py`（949 行，手写）
- **先学：** tool schema；块级检索；grader；引用；开关
- **参考：** `wiki/tool.py:392`（search）、`552`（retrieve+rerank）、`598`（grader）、`681`（generate）
- **写什么：** WikiTool._handle_search/_retrieve_and_rerank/_grade_chunks/_generate_from_chunks；COUNTBOT_RAG_CHUNKS/RERANK
- **判据：** RAG 问答带来源；无关问题拒答/降级；开关回滚
- **Harness 观察：** 记引用是否带文档名+章节、负样本是否拒答、grader 的理由；抽 3 条失败写“召回/排序/生成/该拒不拒”分类。H07 的失败卡。
- **难点提示：** 先做 search，再做 retrieve+rerank，最后 grader/citation；开关默认关，保证回滚。

## 阶段 6｜API / WebSocket / 会话 / 认证

> 目标：HTTP/WS 可用，前端能接。先学：FastAPI router、WebSocket、SSE、认证。
> **依赖顺序：** U60 → U61 → U62（core app 装配）→ U63 → U64。U65 的 external-agents 端点依赖 U71；U66 的 MCP API 依赖 U70；U67 的 cron/channels API 依赖 U72/U90。先写 lazy import/占位，后在对应单元补全；`app.py` 的 MCP/cron/channels 路由分别在 U70/U72/U90 挂。

### U60｜会话管理（2 天）

- `backend/modules/session/__init__.py`（23 行，手写）
- `backend/modules/session/context_service.py`（664 行，手写）
- `backend/modules/session/manager.py`（272 行，手写）
- `backend/modules/session/message_context.py`（243 行，手写）
- `backend/modules/session/runtime_config.py`（228 行，手写）
- **先学：** 会话 CRUD；上下文服务；摘要；附件
- **写什么：** SessionManager；ConversationContextService；message_context；summary
- **判据：** 会话创建/切换/删除；摘要生成；附件解析

### U61｜远程认证（1 天）

- `backend/api/auth.py`（5 行，手写）
- `backend/modules/auth/__init__.py`（1 行，手写）
- `backend/modules/auth/middleware.py`（179 行，手写）
- `backend/modules/auth/router.py`（346 行，手写）
- `backend/modules/auth/utils.py`（266 行，手写）
- **先学：** 密码哈希；token；中间件；首次初始化
- **写什么：** auth/utils；auth/router；RemoteAuthMiddleware；setup secret
- **判据：** 登录/改密/未授权 401；首次设置可用

### U62｜聊天 API（3 天）

- `backend/api/chat.py`（2397 行，手写）
- **先学：** FastAPI router；SSE/流式；会话历史；停止/重生成
- **参考：** `api/chat.py:943`（send）、`1245`（sessions）、`1412`（messages）、`2207`（session config）
- **写什么：** SendMessageRequest；/chat/send；/chat/stop；history；attachments；runtime config；**同时补全 U13 的 app.py core 装配**（provider/tools/agent/session/RAG/WS + 已完成的 routers；channels/cron/MCP 在 U70/U72/U90 再挂）。
- **判据：** 前端发消息收到流；停止生效；历史分页；app.py 的 `# TEMP(U13)` 标记删除。
- **Harness 观察：** 记 SSE 事件序列、TTFT、停止后是否还产生 chunk、DB 是否只写一次。H08 主数据。
- **难点提示：** 先做 /send 非流式，再做流式；session/message 的 DB 写入放在流结束后；停止用 cancel_token。

### U63｜WebSocket 事件/流式（2 天）

- `backend/ws/events.py`（720 行，手写）
- `backend/ws/streaming.py`（295 行，手写）
- **先学：** WS 事件协议；流式推送；缓冲
- **参考：** `ws/events.py:162`（message）、`558`（route）、`640`（loop）；`ws/streaming.py:1-100`
- **写什么：** events.py 分发；StreamingResponseHandler/BufferedStreamingHandler；事件类型
- **判据：** 事件类型齐全；断线重连缓冲不丢

### U64｜WS 连接/工具与任务通知（2 天）

- `backend/ws/connection.py`（703 行，手写）
- `backend/ws/task_notifications.py`（485 行，手写）
- `backend/ws/tool_notifications.py`（364 行，手写）
- **先学：** 连接管理；广播；任务/工具状态
- **参考：** `ws/connection.py:300`（ConnectionManager）、`492`（handle_websocket）、`587-690`（send_*）
- **写什么：** connection.py SessionTask；tool_notifications；task_notifications；cancel_session
- **判据：** 多连接广播；工具开始/进度/完成；任务状态
- **Harness 观察：** 记广播事件 id/顺序、断线重连补发、重复渲染；H08 的断线样本。

### U65｜设置 API（3 天）

- `backend/api/settings.py`（1835 行，手写）
- **先学：** 配置读写；敏感字段脱敏；导入导出
- **写什么：** settings.py providers/models/persona/channels/security/workspace；mask secrets；config merge
- **判据：** 读写设置；key 脱敏；导入导出可回滚

### U66｜工具/技能/知识库/MCP/系统 API（3 天）

- `backend/api/mcp.py`（422 行，手写）
- `backend/api/memory.py`（123 行，手写）
- `backend/api/queue.py`（94 行，手写）
- `backend/api/skills.py`（923 行，手写）
- `backend/api/system.py`（192 行，手写）
- `backend/api/tools.py`（447 行，手写）
- `backend/api/wiki.py`（772 行，手写）
- **先学：** Router 分组；Pydantic 响应；错误码
- **写什么：** tools.py execute/list；skills.py；wiki.py；mcp.py；memory.py；queue.py；system.py
- **判据：** 各 API 200；非法参数 4xx；权限边界

### U67｜定时/任务/团队/性格/渠道/广播 API（2 天）

- `backend/api/agent_teams.py`（398 行，手写）
- `backend/api/channels.py`（829 行，手写）
- `backend/api/cron.py`（1110 行，手写）
- `backend/api/personalities.py`（211 行，手写）
- `backend/api/tasks.py`（313 行，手写）
- `backend/modules/websocket/broadcast.py`（59 行，手写）
- **先学：** CRUD；触发；WS 广播；团队配置
- **写什么：** cron.py；tasks.py；agent_teams.py；personalities.py；channels.py；websocket/broadcast
- **判据：** CRUD + 触发 + 广播各一条

## 阶段 7｜Agent 扩展（MCP / 外部代理 / Cron / 队列）

> 目标：MCP/外部代理/cron/队列。先学：MCP 协议、croniter、CLI adapter。
> **回填顺序：** 先 U70/U71/U72，再回 U65 补 external-agents、U66 补 MCP API、U67 补 cron API；U73 的队列最后。

### U70｜MCP 客户端（2 天）

- `backend/modules/mcp/__init__.py`（3 行，手写）
- `backend/modules/mcp/client.py`（1150 行，手写）
- `backend/modules/mcp/error_handlers.py`（142 行，手写）
- `backend/modules/mcp/exceptions.py`（56 行，手写）
- `backend/modules/mcp/service.py`（282 行，手写）
- `backend/modules/mcp/validators.py`（287 行，手写）
- **先学：** MCP 协议；stdio/SSE；工具发现；重连
- **写什么：** McpClientManager；MCPToolWrapper；service/validators/exceptions
- **判据：** 配置 server 后工具出现；断线重连；错误分类
- **Harness 观察：** 记工具发现列表、server down 的错误分类、重连耗时；H09 主数据。

### U71｜外部编程代理（2 天）

- `backend/modules/external_agents/__init__.py`（15 行，手写）
- `backend/modules/external_agents/adapters/__init__.py`（5 行，手写）
- `backend/modules/external_agents/adapters/cli.py`（309 行，手写）
- `backend/modules/external_agents/base.py`（120 行，手写）
- `backend/modules/external_agents/conversation.py`（78 行，手写）
- `backend/modules/external_agents/registry.py`（456 行，手写）
- `backend/modules/external_agents/routing.py`（78 行，手写）
- **先学：** CLI 适配；profile；路由；会话
- **写什么：** ExternalAgentRegistry；CliExternalAgentAdapter；routing；conversation
- **判据：** claude/codex 命令 dry-run；profile 切换；超时

### U72｜Cron 定时任务（2 天）

- `backend/modules/cron/__init__.py`（14 行，手写）
- `backend/modules/cron/executor.py`（417 行，手写）
- `backend/modules/cron/scheduler.py`（368 行，手写）
- `backend/modules/cron/service.py`（297 行，手写）
- `backend/modules/cron/types.py`（81 行，手写）
- **先学：** croniter；调度器；执行器；持久化
- **写什么：** CronScheduler；CronExecutor；CronService；types
- **判据：** 创建任务到点执行；失败记录；时区正确
- **Harness 观察：** 同一时刻触发两次，记是否只执行一次；失败记录字段；H09 的幂等样本。

### U73｜消息队列/系统托盘（1 天）

- `backend/modules/messaging/__init__.py`（6 行，手写）
- `backend/modules/messaging/enterprise_queue.py`（319 行，手写）
- `backend/modules/messaging/rate_limiter.py`（92 行，手写）
- `backend/modules/system/__init__.py`（5 行，手写）
- `backend/modules/system/tray.py`（283 行，手写）
- **先学：** 优先级队列；去重；限流；托盘
- **写什么：** EnterpriseMessageQueue；RateLimiter；SystemTray/Hotkey/AutoStart
- **判据：** 入队/去重/限流；托盘菜单可用

## 阶段 8｜前端壳与聊天

> 目标：前端能聊天（壳/状态/流/消息）。先学：Vue3 Composition API、Pinia、TS、Vite。

### U80｜前端壳/Vite/路由/登录（1 天）

- 11 个文件；主要目录：`frontend` ×5；`frontend/src` ×3；`frontend/src/components` ×1；`frontend/src/router` ×1；`frontend/src/views` ×1
- 完整清单见 CountBot 同路径目录
- **先学：** Vue3；Vite；TypeScript；Vue Router
- **参考：** `frontend/src/main.ts`、`App.vue`、`router/index.ts`、`views/LoginView.vue`
- **写什么：** package.json/vite/tsconfig/index.html/main.ts/App.vue/router；LoginView
- **判据：** `pnpm dev` 起页面；路由切换；登录页渲染

### U81｜前端 API 客户端/端点/类型（2 天）

- 11 个文件；主要目录：`frontend/src/api` ×7；`frontend/src/types` ×4
- 完整清单见 CountBot 同路径目录
- **先学：** axios 拦截器；SSE；TS 类型
- **写什么：** client.ts；endpoints.ts；agentTeams/personalities；types/*
- **判据：** 登录/会话/设置请求通；`vue-tsc` 无错

### U82｜Pinia stores（2 天）

- 11 个文件；主要目录：`frontend/src/store` ×11
- 完整清单见 CountBot 同路径目录
- **先学：** Pinia；状态持久化；异步 action
- **写什么：** chat/settings/tools/skills/channels/cron/memory/agentTeams stores
- **判据：** 刷新后关键状态保留；action 错误处理

### U83｜i18n/工具函数/预设数据（3 天）

- 17 个文件；主要目录：`frontend/src/data` ×2；`frontend/src/i18n` ×1；`frontend/src/i18n/locales` ×3；`frontend/src/i18n/utils` ×3；`frontend/src/utils` ×8
- 完整清单见 CountBot 同路径目录
- **先学：** vue-i18n；JSON 键；mermaid/time/modelConfig；模板数据
- **写什么：** zh-CN/en-US；detector；utils；agentTeamTemplates/codingPlanPresets
- **判据：** 中英切换；无 missing key；工具函数单测

### U84｜组合式函数（2 天）

- 21 个文件；主要目录：`frontend/src/composables` ×21
- 完整清单见 CountBot 同路径目录
- **先学：** Composition API；WebSocket；流式；上传；Markdown
- **参考：** `composables/useWebSocket.ts`、`useMessageStreaming.ts`、`useChatAttachments.ts`
- **写什么：** useWebSocket；useMessageStreaming；useChatAttachments；useMarkdown；useTheme
- **判据：** 组合式函数在页面中工作；断线重连

### U85｜聊天窗口/会话/消息列表（2 天）

- `frontend/src/modules/chat/ChatWindow.vue`（778 行，仿写）
- `frontend/src/modules/chat/MessageList.vue`（231 行，仿写）
- `frontend/src/modules/chat/SessionPanel.vue`（896 行，仿写）
- `frontend/src/modules/chat/TimelinePanel.vue`（255 行，仿写）
- `frontend/src/modules/chat/composables/useChatRealtime.ts`（121 行，仿写）
- `frontend/src/modules/chat/composables/useQueuedMessages.ts`（120 行，仿写）
- `frontend/src/modules/chat/composables/useSessionHistoryLoader.ts`（135 行，仿写）
- `frontend/src/modules/chat/utils/historyMessages.ts`（153 行，仿写）
- **先学：** 布局；滚动；会话切换；消息发送
- **参考：** `modules/chat/ChatWindow.vue`、`SessionPanel.vue`、`MessageList.vue`
- **写什么：** ChatWindow；SessionPanel；MessageList；TimelinePanel；chat composables
- **判据：** 发消息、流式、切会话、时间线

### U86｜消息项/工具卡/推理块（4 天）

- 37 个文件；主要目录：`frontend/src/components/chat` ×21；`frontend/src/components/chat/styles` ×10；`frontend/src/modules/chat` ×1；`frontend/src/modules/chat/components/message-item/styles` ×5
- 完整清单见 CountBot 同路径目录
- **先学：** Markdown 渲染；工具折叠；推理块；附件
- **参考：** `modules/chat/MessageItem.vue`、`components/chat/ToolCallCard.vue`、`ReasoningBlock.vue`
- **写什么：** MessageItem；ToolCallCard；ReasoningBlock；SessionConfigPanel；TeamConfigPanel；message-item styles
- **判据：** 文本/代码/工具/推理/附件各类消息渲染
- **难点提示：** 先渲染纯文本，再 markdown，再代码高亮/工具卡/推理块；用 props 驱动，不在组件里发请求。

### U87｜聊天流 reducer（1 天）

- `frontend/src/modules/chat/runtime/chatStreamReducer.ts`（762 行，仿写）
- **先学：** 事件归约；文本拼接；工具调用；错误/结束
- **参考：** `modules/chat/runtime/chatStreamReducer.ts`
- **写什么：** chatStreamReducer；事件类型；状态机
- **判据：** 回放事件序列结果正确；异常结束不卡
- **难点提示：** reducer 是纯函数：输入事件序列，输出消息状态；先写单测再写组件。

### U88｜样式/设计系统/通用组件（4 天）

- 50 个文件；主要目录：`frontend/src/assets` ×1；`frontend/src/assets/styles` ×10；`frontend/src/assets/styles/themes` ×2；`frontend/src/components/ui` ×28；`frontend/src/components/ui/styles` ×4；`frontend/src/modules/chat/styles` ×5
- 完整清单见 CountBot 同路径目录
- **先学：** CSS 变量；设计系统；表单/弹窗/反馈组件
- **写什么：** design-system.css/main.css；Button/Input/Modal/Select/Toast/...；assets
- **判据：** 页面无样式错乱；组件交互正常

## 阶段 9｜渠道

> 目标：渠道接入（微信/企微/飞书/钉钉/QQ/TG/微博/小智）。先学：各平台 SDK/webhook/长连接。
> **回填：** 渠道 backend 完成后，回 U67 挂 `channels` router，并在 `app.py` 的 lifespan 里接 `ChannelManager`。

### U90｜渠道基类/管理器/媒体（1 天）

- `backend/modules/channels/__init__.py`（6 行，手写）
- `backend/modules/channels/base.py`（184 行，手写）
- `backend/modules/channels/manager.py`（415 行，手写）
- `backend/modules/channels/media_utils.py`（262 行，手写）
- **先学：** Inbound/Outbound；生命周期；媒体工具
- **写什么：** BaseChannel；ChannelManager；media_utils
- **判据：** 注册/启停渠道；媒体文件落盘

### U91｜渠道消息处理（2 天）

- `backend/modules/channels/handler.py`（2286 行，手写）
- **先学：** 消息管线；会话映射；流式投递；错误友好化
- **写什么：** ChannelMessageHandler.handle；team commands；stream；retry
- **判据：** 模拟 inbound 得到 outbound；错误可读

### U92｜微信/企业微信（3 天）

- `backend/modules/channels/wechat.py`（1799 行，手写）
- `backend/modules/channels/wecom.py`（1570 行，手写）
- **先学：** 微信 API；登录会话；长连接；流式卡片
- **写什么：** WeChatChannel；WeComChannel；stream content；media
- **判据：** 配置后收发或 mock 通过；断线重连

### U93｜飞书/钉钉（3 天）

- `backend/modules/channels/dingtalk.py`（732 行，手写）
- `backend/modules/channels/feishu.py`（1683 行，手写）
- `backend/modules/channels/feishu_websocket_worker.py`（245 行，手写）
- **先学：** 飞书 WS；钉钉 Stream；事件回调
- **写什么：** FeishuChannel/feishu_websocket_worker；DingTalkChannel
- **判据：** 事件回调/流式卡片/mock 通过

### U94｜QQ/Telegram/微博/小智（2 天）

- `backend/modules/channels/qq.py`（828 行，手写）
- `backend/modules/channels/telegram.py`（224 行，手写）
- `backend/modules/channels/weibo.py`（467 行，手写）
- `backend/modules/channels/xiaozhi.py`（563 行，手写）
- **先学：** 各平台 SDK；消息适配
- **写什么：** QQChannel；TelegramChannel；WeiboChannel；XiaozhiChannel
- **判据：** mock 消息收发；配置校验

## 阶段 10｜前端功能页

> 目标：前端功能页齐全（设置/技能/工具/团队/MCP/定时/记忆/Wiki）。先学：表单/组件/i18n。

### U100｜设置核心（Provider/模型/通用/工作区）（2 天）

- `frontend/src/modules/settings/GeneralConfig.vue`（362 行，仿写）
- `frontend/src/modules/settings/ModelConfig.vue`（275 行，仿写）
- `frontend/src/modules/settings/ProviderConfig.vue`（958 行，仿写）
- `frontend/src/modules/settings/ProviderPresetPanel.vue`（941 行，仿写）
- `frontend/src/modules/settings/SettingsPanel.vue`（371 行，仿写）
- `frontend/src/modules/settings/SettingsPanel_styles.css`（38 行，仿写）
- `frontend/src/modules/settings/WorkspaceConfig.vue`（406 行，仿写）
- **先学：** 表单；配置回显；校验；预设
- **写什么：** SettingsPanel；GeneralConfig；ModelConfig；ProviderConfig；ProviderPresetPanel；WorkspaceConfig
- **增量：** 先写 SettingsPanel 壳 + General/Model/Provider/Workspace；Channels/Persona/Security 等子页在 U101/U102 再挂，壳里用占位 tab。
- **判据：** 保存/回显/校验；切换 provider

### U101｜渠道配置 UI（3 天）

- 14 个文件；主要目录：`frontend/src/modules/settings` ×1；`frontend/src/modules/settings/channels` ×11；`frontend/src/modules/settings/channels/styles` ×2
- 完整清单见 CountBot 同路径目录
- **先学：** 多账号表单；渠道子组件；校验
- **写什么：** ChannelsConfig；WeChat/Feishu/DingTalk/QQ/...；MultiBotChannelEditor；styles
- **判据：** 各渠道表单保存；错误提示

### U102｜人格/安全/导入导出/多 Agent UI（4 天）

- 20 个文件；主要目录：`frontend/src/modules/settings` ×7；`frontend/src/modules/settings/styles` ×13
- 完整清单见 CountBot 同路径目录
- **先学：** 编辑器；敏感配置；导入导出；多 Agent
- **写什么：** PersonaConfig；PersonalityEditor；SecurityConfig；ConfigImportExport；MultiAgentConfig；ExternalCodingToolsConfig
- **判据：** 导入导出；安全项保存；人格编辑

### U103｜技能库 UI（2 天）

- 19 个文件；主要目录：`frontend/src/modules/skills` ×7；`frontend/src/modules/skills/components` ×3；`frontend/src/modules/skills/components/skills-library/styles` ×6；`frontend/src/modules/skills/components/styles` ×1；`frontend/src/modules/skills/styles` ×2
- 完整清单见 CountBot 同路径目录
- **先学：** 技能列表/详情/安装/开关
- **写什么：** SkillsLibrary；SkillDetail；install/toggle；guide tabs
- **判据：** 加载/开关/安装；i18n 键同步

### U104｜工具 UI（1 天）

- `frontend/src/modules/tools/.gitkeep`（0 行，仿写）
- `frontend/src/modules/tools/FileOperations.vue`（429 行，仿写）
- `frontend/src/modules/tools/ShellExecutor.vue`（241 行，仿写）
- `frontend/src/modules/tools/ToolHistory.vue`（179 行，仿写）
- `frontend/src/modules/tools/ToolsPanel.vue`（209 行，仿写）
- `frontend/src/modules/tools/styles/FileOperations.css`（212 行，仿写）
- `frontend/src/modules/tools/styles/ShellExecutor.css`（309 行，仿写）
- `frontend/src/modules/tools/styles/ToolHistory.css`（247 行，仿写）
- `frontend/src/modules/tools/styles/ToolsPanel.css`（225 行，仿写）
- **先学：** 工具列表/执行/历史
- **写什么：** ToolsPanel；ToolConversation
- **判据：** 执行工具；查看历史

### U105｜团队 UI（2 天）

- `frontend/src/modules/teams/DependencyGraph.vue`（368 行，仿写）
- `frontend/src/modules/teams/TeamDetail.vue`（1079 行，仿写）
- `frontend/src/modules/teams/components/team-detail/styles/MemberForm.css`（60 行，仿写）
- `frontend/src/modules/teams/components/team-detail/styles/MembersList.css`（82 行，仿写）
- `frontend/src/modules/teams/components/team-detail/styles/TeamForm.css`（60 行，仿写）
- `frontend/src/modules/teams/components/team-detail/styles/TeamHeader.css`（77 行，仿写）
- `frontend/src/modules/teams/styles/DependencyGraph.css`（185 行，仿写）
- `frontend/src/modules/teams/styles/TeamDetail.css`（868 行，仿写）
- **先学：** 团队 CRUD；成员/流程
- **写什么：** TeamDetail；TeamEditor；TeamList
- **判据：** CRUD；成员配置

### U106｜MCP UI（2 天）

- `frontend/src/modules/mcp/McpPanel.vue`（438 行，仿写）
- `frontend/src/modules/mcp/components/McpJsonEditor.vue`（68 行，仿写）
- `frontend/src/modules/mcp/components/McpServerEditor.vue`（315 行，仿写）
- `frontend/src/modules/mcp/composables/useMcp.ts`（216 行，仿写）
- `frontend/src/modules/mcp/index.ts`（3 行，仿写）
- `frontend/src/modules/mcp/services/mcpApi.ts`（59 行，仿写）
- `frontend/src/modules/mcp/styles/mcp.css`（1017 行，仿写）
- `frontend/src/modules/mcp/types.ts`（101 行，仿写）
- **先学：** 服务器配置；状态；工具列表
- **写什么：** McpPanel；McpServerEditor；status
- **判据：** 增删改；连接状态

### U107｜定时 UI（2 天）

- `frontend/src/modules/scheduler/.gitkeep`（0 行，仿写）
- `frontend/src/modules/scheduler/CronBuilder.vue`（393 行，仿写）
- `frontend/src/modules/scheduler/CronManager.vue`（590 行，仿写）
- `frontend/src/modules/scheduler/JobEditor.vue`（374 行，仿写）
- `frontend/src/modules/scheduler/index.ts`（2 行，仿写）
- `frontend/src/modules/scheduler/styles/CronBuilder.css`（415 行，仿写）
- `frontend/src/modules/scheduler/styles/CronManager.css`（664 行，仿写）
- `frontend/src/modules/scheduler/styles/JobEditor.css`（217 行，仿写）
- **先学：** Cron CRUD；启停；下次时间
- **写什么：** CronManager；CronEditor
- **判据：** CRUD/启停/时间显示

### U108｜记忆 UI（1 天）

- `frontend/src/modules/memory/.gitkeep`（0 行，仿写）
- `frontend/src/modules/memory/MemoryEditor.vue`（170 行，仿写）
- `frontend/src/modules/memory/MemoryPanel.vue`（66 行，仿写）
- `frontend/src/modules/memory/MemoryViewer.vue`（140 行，仿写）
- `frontend/src/modules/memory/README.md`（213 行，仿写）
- `frontend/src/modules/memory/index.ts`（7 行，仿写）
- `frontend/src/modules/memory/styles/MemoryEditor.css`（499 行，仿写）
- `frontend/src/modules/memory/styles/MemoryViewer.css`（539 行，仿写）
- **先学：** 长期记忆编辑；统计
- **写什么：** MemoryPanel；stats
- **判据：** 读写/统计

### U109｜Wiki/系统 UI（2 天）

- 11 个文件；主要目录：`frontend/src/modules/system` ×1；`frontend/src/modules/system/styles` ×1；`frontend/src/modules/wiki` ×2；`frontend/src/modules/wiki/components` ×4；`frontend/src/modules/wiki/composables` ×1；`frontend/src/modules/wiki/services` ×1；`frontend/src/modules/wiki/styles` ×1
- 完整清单见 CountBot 同路径目录
- **先学：** Wiki 列表/编辑/搜索；系统侧栏
- **写什么：** WikiPanel；SystemSidebar；system info
- **判据：** CRUD/搜索；侧栏链接

## 阶段 11｜测试 / 评测 / 脚本 / 桌面

> 目标：测试/评测/CLI/桌面。先学：pytest、pywebview、GitHub Actions。

### U110｜核心契约测试（2 天）

- `tests/test_context_service_workflow_metadata.py`（46 行，仿写）
- `tests/test_local_tool_outcomes.py`（569 行，仿写）
- `tests/test_path_resolver.py`（106 行，仿写）
- `tests/test_pr5_consumer_outcomes.py`（578 行，仿写）
- `tests/test_pr6_outcome_projection.py`（447 行，仿写）
- `tests/test_pr6_post_spec_delta.py`（444 行，仿写）
- `tests/test_prompt_cache_stability.py`（218 行，仿写）
- `tests/test_skills_frontmatter.py`（354 行，仿写）
- `tests/test_tool_execution_contract.py`（603 行，仿写）
- `tests/test_tool_session_isolation.py`（257 行，仿写）
- **先学：** pytest；async；fixture；契约测试
- **写什么：** test_tool_execution_contract/path/context/skills/prompt_cache
- **判据：** `pytest` 核心用例通过

### U111｜MCP/RAG/外部工具测试（2 天）

- 16 个文件；主要目录：`tests` ×9；`tests/rag` ×7
- 完整清单见 CountBot 同路径目录
- **先学：** mock；异步；边界
- **写什么：** test_mcp_*；tests/rag/*；external
- **判据：** `pytest` 全绿或 known skip

### U112｜RAG 评测台（2 天）

- 17 个文件；主要目录：`rag-bench` ×3；`rag-bench/results/l1-fuzzy` ×1；`rag-bench/results/l1-fuzzy-bge` ×1；`rag-bench/results/l1-g123` ×1；`rag-bench/results/l1-g123-bge` ×3；`rag-bench/results/l1-p2-rerank` ×1；`rag-bench/scripts` ×7
- 完整清单见 CountBot 同路径目录
- **先学：** qrels；Hit/MRR/Recall；TREC；单变量
- **写什么：** l1_eval.py；questions.jsonl；results；report_layer_gates
- **判据：** 跑出指标；与手算一致
- **Harness 观察：** 记 Hit@k/MRR/Recall@k、qrels 版本、judge 版本；只改一个变量跑 before/after。H07/H11 的主数据。

### U113｜CLI/检查脚本/桌面/CI（2 天）

- `.github/workflows/build-desktop.yml`（584 行，仿写）
- `scripts/cli_chat.py`（287 行，仿写）
- `scripts/inspect_settings.py`（22 行，仿写）
- `scripts/prompt_breakdown.py`（94 行，仿写）
- `start_desktop.py`（375 行，仿写）
- **先学：** argparse；pywebview；GitHub Actions
- **写什么：** cli_chat.py；inspect_settings.py；prompt_breakdown.py；start_desktop.py；build-desktop.yml
- **判据：** CLI dry-run；桌面启动；CI 语法

## 阶段 12｜文档 / 资源 / 技能 / 收口

> 目标：文档/资源/技能/改名收口。先学：打包/发布/品牌一致性。

### U120｜README/文档/GitHub 模板（2 天）

- `.github/COMMIT_CONVENTION.md`（46 行，仿写）
- `.github/ISSUE_TEMPLATE/bug_report.md`（39 行，仿写）
- `.github/ISSUE_TEMPLATE/feature_request.md`（25 行，仿写）
- `.github/PULL_REQUEST_TEMPLATE.md`（35 行，仿写）
- `README.md`（271 行，仿写）
- `README_EN.md`（285 行，仿写）
- `docs/README.md`（106 行，仿写）
- `docs/mcp-remote.md`（98 行，仿写）
- `docs/releases/v0.9.0.md`（128 行，仿写）
- **先学：** 安装/配置/架构说明；模板
- **写什么：** README/README_EN；docs/mcp-remote/releases；.github 模板
- **判据：** 按文档能启动；链接可用

### U121｜图标/静态资源（1 天）

- `frontend/public/.gitkeep`（0 行，复制改品牌）
- `resources/easebot.icns`（0 行，复制改品牌）
- `resources/easebot.ico`（0 行，复制改品牌）
- `resources/easebot.png`（0 行，复制改品牌）
- **先学：** 品牌资源命名；打包路径
- **写什么：** resources/easebot.ico/png/icns；frontend/public
- **判据：** 图标显示；文件名无 countbot

### U122｜工作空间资产（技能/Wiki/速查）（5 天）

- 86 个文件；主要目录：`workspace` ×4；`workspace/skills` ×1；`workspace/skills/agent-browser` ×2；`workspace/skills/agent-browser/references` ×6；`workspace/skills/agent-browser/templates` ×3；`workspace/skills/agent-team-manager` ×1；`workspace/skills/agent-team-manager/scripts` ×1；`workspace/skills/baidu-search` ×1；`workspace/skills/baidu-search/scripts` ×4；`workspace/skills/cron-manager` ×1
- 完整清单见 CountBot 同路径目录
- **先学：** SKILL.md frontmatter；脚本；知识库；速查
- **写什么：** workspace/skills 14 个；workspace/wiki；AI_QUICK_REFERENCE.md；external_coding_tools.json
- **判据：** 技能加载；wiki 搜索；速查可读
- **难点提示：** 技能是内容资产：复制后改 frontmatter 的 CountBot→EaseBot；不要改脚本接口。

### U123｜全局改名/E2E/发布收口（3 天）

- 本单元无源码文件：环境准备/收口检查，按判据执行。
- **先学：** 品牌替换；树 diff；端到端；发布
- **写什么：** rg -i countbot 清零；env/i18n/localStorage/URL 改名；tree diff；全链路演示
- **判据：** `rg -i countbot` 0（UPSTREAM 除外）；tree 只差预期；全链路跑通
- **Harness 观察：** 从干净环境跑一次全链路，记启动/首字/总耗时/成本/失败分支；写一页 harness review。H12 收官。
- **参考：** CountBot 仓库根的 requirements/.gitignore/.flake8 与 README 改名段落。

## 阶段 99｜生成物

> 生成物，不手写；由命令重建。

### U999｜生成物（不手写）（0 天）

- 本单元无源码文件。`data/easebot.db`、`data/logs/*`、`data/cli_traces/*` 由首次运行生成；`frontend/package-lock.json` 由 `pnpm install` 生成；`frontend/dist/` 由 `pnpm build` 生成。
- **先学：** 生成物与源码的边界；可重建；`.gitignore` 该排除什么。
- **写什么：** 不手写；按项目惯例忽略 DB/日志/轨迹/dist/lock。
- **判据：** 删除生成物后，按 `init_db`/启动/安装/构建命令能重建；不纳入源码 diff。

## 7. 全量验收（项目收口）

### 7.1 启动与核心链路

```powershell
cd D:\AI\Agent\EaseBot
.\.venv\Scripts\Activate.ps1

# 1) 后端启动
python start_dev.py
# 浏览器/curl
curl http://127.0.0.1:8000/api/system/health

# 2) headless CLI（不需要前端）
python scripts/cli_chat.py --dry-run "你好，介绍一下你能做什么"
python scripts/cli_chat.py "列出当前目录"

# 3) 前端构建
cd frontend
pnpm build
```

### 7.2 目录树一致性

```powershell
$exclude = @('\.git\','node_modules\','__pycache__\','\dist\','\build\','.venv\','package-lock.json')
function RelFiles($root) {
  Get-ChildItem $root -Recurse -File |
    Where-Object { $p = $_.FullName; -not ($exclude | Where-Object { $p -match $_ }) } |
    ForEach-Object { $_.FullName.Substring($root.Length).TrimStart('\') } |
    Sort-Object
}
$c = RelFiles 'D:\AI\Agent\countbot'
$e = RelFiles 'D:\AI\Agent\EaseBot'
Compare-Object $c $e
```

**允许的差异：**

- 品牌文件：`resources/countbot.*` ↔ `resources/easebot.*`，`countbot-logo.svg` ↔ `easebot-logo.svg`，`countbot.db` ↔ `easebot.db`。
- 新增：`docs/UPSTREAM.md`、`runs/`、`data/` 下的空目录。
- 生成物：`package-lock.json`、`dist/`、日志/轨迹。
- 其他差异 = 漏文件，必须补。

### 7.3 品牌清零

```powershell
cd D:\AI\Agent\EaseBot
rg -i "countbot" --glob '!docs/UPSTREAM.md' --glob '!*.log' --glob '!data/**' --glob '!node_modules/**' .
# 目标：0 命中
```

> 如果某个第三方依赖名/上游出处必须保留，只放进 `docs/UPSTREAM.md`，并在这里排除。

### 7.4 测试与评测

```powershell
pytest
cd frontend
pnpm type-check
pnpm build
cd ..
python rag-bench/scripts/l1_eval.py --help
```

### 7.5 端到端清单（逐项打勾）

- [ ] 首次启动：无配置能起，提示去设置页。
- [ ] 登录/首次设置：密码设置、登录、登出、未授权 401。
- [ ] 聊天：发消息→流式→工具调用→回填→回答；停止；重新生成；附件。
- [ ] 会话：新建/切换/重命名/删除/导出/摘要。
- [ ] 设置：provider/model/temperature/max_tokens/persona/security/workspace；保存后热更新。
- [ ] 技能：加载 14 个技能；开关；frontmatter 错误只告警。
- [ ] Wiki：CRUD、搜索、RAG 问答带来源。
- [ ] 工具：read_file/write_file/edit_file/exec/web/search/memory 等执行与拒绝。
- [ ] MCP：添加 server→发现工具→调用→断线重连。
- [ ] Cron：创建任务→到点执行→失败记录。
- [ ] 团队/工作流：pipeline/graph/council 各一次。
- [ ] 渠道：至少 mock 一条 inbound→outbound（真实平台需凭证）。
- [ ] 桌面：`start_desktop.py` 能起窗口（可选）。

### 7.6 Harness 验收（与 7.5 并列，不替代）

- [ ] H00—H12 全部有 `runs/hXX/report.md`；每份含固定输入、观测字段、至少一个对照或破坏、一句结论。
- [ ] 任选一次任务，能在 3 分钟内从 trace 说出：走了几步、每步用了什么工具、哪一步开始偏、花了多少 token。
- [ ] 能现场演示四种情况都被正确处理并留痕：预算耗尽、坏参数、取消、重复调用。
- [ ] RAG 有一张 before/after 表（同一批题、同一 judge、单变量），并能解释“提升来自召回还是排序”。
- [ ] 失败样本 ≥5 条进入回归集，修前后各跑一次；允许“无提升”，但必须有记录。
- [ ] 能口述 12 个能力域各 1 分钟，并各举一个 EaseBot 文件/行号。
- [ ] `runs/` 之外没有新增观测代码；产品树仍满足 §7.2。

> 时间不够时的最小集：H00、H03、H04、H07、H11（见[手册 §10](Harness工程实践手册.md)）；其余可顺延，但不能全跳过。

## 8. 风险、取舍与“卡住怎么办”

1. **149 天是学习日，不是自然日。** 每天 3—4 小时；全天投入可并行 2 个单元。不要为了赶日期跳过判据。
2. **前端样式/i18n 不要求逐行手写。** 按第 1 节的“复制改品牌”处理；组件逻辑、状态、流式必须手写。否则 1.4 万行 CSS 会吞掉全部时间。
3. **渠道需要真实凭证。** 没有微信/飞书/钉钉账号时，只做 mock/单测，并在 NOTES 写“未真机验证”；不要写成“已接通”。
4. **MCP/桌面是 P2。** 可以最后做；core 链路不依赖它们。
5. **卡住时：** 先回该单元的“参考”行号，只读那一段；再写 5 行伪代码；仍卡住就把问题缩小到“输入/输出/失败”三句话，带着这三句话来问。不要整文件重写。
6. **不要跳过 P0。** U21/U31/U44/U54/U62 是主干；这五个单元没透，后面的 UI/渠道都是空中楼阁。
7. **“高度一致”不等于“逐行抄”。** 同名文件、同类接口、同一条数据流即可；内部实现允许你自己写得更简单，但错误分支不能少。
8. **不要为了 harness 实验改产品结构。** 观察脚本放 `runs/`，trace 解析放临时脚本；`backend/` 只放上游同名文件。否则 U123 的 tree diff 会失败。
9. **不要把日志当 trace。** 日志记“发生了什么”；trace 还要记“为什么这么做”：`context_refs`、`state_before/after`、`edge_reason`。缺了这三样，回放不了。
10. **不要用 LLM judge 当唯一真相。** judge 也会错；固定样例 + 人工抽检 + 规则校验。换 judge 或换数据集后，不要直接和旧分数比。
11. **不要先学完手册再写代码。** 手册是查的；写到哪个单元查哪个域，做完 H 实验再回填理解。
12. **H 实验欠账不超过两个阶段。** 可以带问题进下一阶段，但连续两个阶段没补，就停下来先补；否则后面全是“看起来能跑”的黑盒。

## 9. 资料地图

### 9.1 本地（优先）

- CountBot 全仓：`D:\AI\Agent\countbot`（只读）。
- All-in-RAG：`D:\AI\Agent\all-in-rag\docs\chapter1..7`（RAG 入门、切分、Embedding、向量库、混合检索、评估、Agentic RAG）与 `code\C1..C6`。
- 已有记录：`study\D1-上下文与调用链.md`、`DailyRecord\2026-10-12.md`（RAG 已见问题）。
- 个人面经：`interview-experience\enterprise\...`（M1—M7）。

### 9.2 官方文档（按单元取用）

| 主题 | 入口 |
|---|---|
| FastAPI | https://fastapi.tiangolo.com/ |
| SQLAlchemy 2.0 async | https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html |
| Pydantic v2 | https://docs.pydantic.dev/latest/ |
| OpenAI SDK | https://platform.openai.com/docs |
| Anthropic API | https://docs.anthropic.com/ |
| MCP | https://modelcontextprotocol.io/ |
| Vue 3 | https://vuejs.org/guide/ |
| Pinia | https://pinia.vuejs.org/ |
| Vue Router | https://router.vuejs.org/ |
| Vite | https://vitejs.dev/guide/ |
| TypeScript | https://www.typescriptlang.org/docs/ |
| pytest | https://docs.pytest.org/ |

### 9.3 大模型/RAG/Agent 文章与题库

- 原理：[L-map] [L-json] [L-stream] [L-tool] [L-ragwhy] [L-ragchain] [L-chunk] [L-embed] [L-vector] [L-ragopt] [L-ragfail] [L-agent] [L-workflow] [L-pattern] [L-tooldesign] [L-mcp] [L-failure] [L-memory] [L-eval] [L-qkv] [L-attncode] [L-mha] [L-pos] [L-perf] [L-ft]
- 题库：[Q-A] [Q-R] [Q-T] [Q-F] [Q-Obs] [Q-Loop] [Q-Graph] [Q-Context] [Q-Harness] [Q-MA] [Q-MA2] [Q-Skill] [Q-Route] [Q-Drift] [Q-Hallu] [Q-Prod] [Q-Frame]
- 这些链接与 [10 天冲刺计划](10天Agent实习冲刺计划.md) 相同；需要时从该文件的链接定义跳转。
- **Harness 实践入口：** [Harness 工程实践手册](Harness工程实践手册.md)（12 域 × 4 手段 + 7 条横切、H00—H12、trace 口径、破坏菜单、面试映射）。
- **原始提取稿：** [资料提取/Agent面试七篇-可落地手段.md](资料提取/Agent面试七篇-可落地手段.md)（上下文、Skill、路由、漂移、幻觉、Agent 基础、框架横评七篇的可落地字段）。

## 10. 和算法/八股的关系

**本计划只覆盖项目复现。** 算法题、C++/408 八股、AI 八股不排进这 149 天；它们按你原来的计划另跑。

- 如果你每天只有 3—4 小时：项目 2—3 小时 + 八股 1 小时，项目单元顺延。
- 如果你在准备面试：优先把 U21/U31/U44/U54/U62 讲透（这五个能覆盖大部分 Agent/RAG 面试追问）。
- 如果你想把八股嵌进项目：每完成一个阶段，用该阶段的 Q 题库自测（Stage 2→Q-T，Stage 3→Q-A 工具，Stage 4→Q-A/Q-Loop，Stage 5→Q-R，Stage 6→Q-Obs）。

### 10.1 H 实验 ↔ 面试题

| H | 主题 | 对应题 | 你要能说出的一句话 |
|---|---|---|---|
| H00 | Trace 解剖 | Q-Obs | 任务级/步骤级各记什么；缺 context_refs/state diff/edge_reason 就回放不了 |
| H01 | 一次调用全链路 | Q-Obs、Q-Ctx | TTFT 与总耗时分开；system 稳定前缀保 cache |
| H02 | 上下文预算 | Q-Ctx | 五段占比；裁剪从最旧整轮丢，不拆 tool 对 |
| H03 | 工具失败归因 | Q-A、Q-Hallu、Q-Obs | 五段归因；重试安全与副作用状态 |
| H04 | 循环治理 | Q-Loop | 五变量、四闸、三层终止 |
| H05 | 状态、压缩与恢复 | Q-Ctx、Q-A | 7 留 4 丢；Reset 后从外部 state 恢复 |
| H06 | 图编排与多 Agent | Q-Graph、Q-MA | 先画 state 再写节点；子 Agent 是隔离，不是更聪明 |
| H07 | RAG 评测闭环 | Q-R、Q-Hallu | 召回缺口 vs 排序缺口；负样本必须拒答 |
| H08 | 流式/WS 可观测 | Q-Obs | 事件序列、断线重连、TTFT |
| H09 | MCP/Cron/队列 | Q-A、Q-MA2、Q-Prod | 发现/重连/幂等/限流 |
| H10 | 技能与路由 | Q-Skill、Q-Route | 按需加载；三层路由与白试成本 |
| H11 | 失败 → 回归集 | Q-Obs、Q-Prod | 归因到层，样本进回归，规则进 harness |
| H12 | 成本、漂移与收官 | Q-Loop、Q-Drift、Q-Prod | 成本拆解；漂移五信号；100 秒讲完整链路 |

## 11. 今天从哪开始

1. 读 [HANDOFF.md](EaseBot/HANDOFF.md)，确认当前单元是 **U10**（U00/U01 已完成）。
2. **先做 H00（30—45 分钟，不写 EaseBot 代码）：** 读 CountBot 一条 CLI trace（`data/cli_traces/`），填“任务级/步骤级字段有/无/该补”表，写到 `runs/h00/report.md`（附 `trace-schema-v0.md`）。步骤见[手册 H00](Harness工程实践手册.md)。
3. 回到 U10：照旧写 `schema.py` → `loader.py` → `__init__.py`；收尾多写 `runs/u10/harness.md`（配置优先级、坏值报错、脱敏快照）。
4. U10 过了进 U11；**U23 收口时做 H01**（一次模型调用全链路），之后按 §5.2 的触发单元推进。
5. 每阶段收口做对应 H 实验；欠账写进 `HANDOFF.md` 的“未决”，连续两个阶段欠账就停下来补。

> 约定：**你写代码，我只做参考行号、拆步、判据、审稿、harness 观察卡点评。** 你说“继续”时，我只给当前单元的这一小步，不一次贴完整个单元；H 实验也只给步骤和观察点，不替你跑、不替你写结论。

## 链接定义

[L-map]: https://notes.kamacoder.com/llm/intro/llm_keywords.html
[L-json]: https://notes.kamacoder.com/llm/app/structured_output.html
[L-stream]: https://notes.kamacoder.com/llm/app/streaming_output.html
[L-tool]: https://notes.kamacoder.com/llm/app/function_calling.html
[L-ragwhy]: https://notes.kamacoder.com/llm/app/why_rag.html
[L-ragchain]: https://notes.kamacoder.com/llm/app/chain_of_rag.html
[L-chunk]: https://notes.kamacoder.com/llm/app/how_to_chunking.html
[L-embed]: https://notes.kamacoder.com/llm/app/embedding.html
[L-vector]: https://notes.kamacoder.com/llm/app/vector_database.html
[L-ragopt]: https://notes.kamacoder.com/llm/app/rag_optimization.html
[L-ragfail]: https://notes.kamacoder.com/llm/app/rag_problems.html
[L-agent]: https://notes.kamacoder.com/llm/app/agent_intro.html
[L-workflow]: https://notes.kamacoder.com/llm/app/agent_vs_workflow.html
[L-pattern]: https://notes.kamacoder.com/llm/app/react_reflection_planning.html
[L-tooldesign]: https://notes.kamacoder.com/llm/app/agent_tool_design.html
[L-mcp]: https://notes.kamacoder.com/llm/app/mcp_protocol.html
[L-failure]: https://notes.kamacoder.com/llm/app/agent_failure_modes.html
[L-memory]: https://notes.kamacoder.com/llm/app/agent_memory.html
[L-eval]: https://notes.kamacoder.com/llm/app/agent_evaluation.html
[L-qkv]: https://notes.kamacoder.com/llm/transformer/qkv.html
[L-attncode]: https://notes.kamacoder.com/llm/transformer/attention_code.html
[L-mha]: https://notes.kamacoder.com/llm/transformer/mha.html
[L-pos]: https://notes.kamacoder.com/llm/transformer/pos_encode.html
[L-perf]: https://notes.kamacoder.com/llm/app/stress_testing.html
[L-ft]: https://notes.kamacoder.com/llm/app/finetuning_sft_rlhf_dpo.html
[Q-A]: https://notes.kamacoder.com/interview/llm/agent_interview.html
[Q-R]: https://notes.kamacoder.com/interview/llm/rag_interview.html
[Q-T]: https://notes.kamacoder.com/interview/llm/transformer_interview.html
[Q-F]: https://notes.kamacoder.com/interview/llm/finetuning_sft_rlhf_interview.html
[Q-Obs]: https://notes.kamacoder.com/interview/llm/agent_harness_observability_interview.html
[Q-Loop]: https://notes.kamacoder.com/interview/llm/loop_engineering_interview.html
[Q-Graph]: https://notes.kamacoder.com/interview/llm/graph_engineering_interview.html
[Q-Context]: https://notes.kamacoder.com/interview/llm/claude_code_context_window_interview.html
[Q-Harness]: https://notes.kamacoder.com/interview/llm/harness_interview.html
[Q-MA]: https://notes.kamacoder.com/interview/llm/multi_agent_harness_interview.html
[Q-MA2]: https://notes.kamacoder.com/interview/llm/multi_agent_communication_interview.html
[Q-Skill]: https://notes.kamacoder.com/interview/llm/agent_skill_interview.html
[Q-Route]: https://notes.kamacoder.com/interview/llm/agent_hybrid_routing_interview.html
[Q-Drift]: https://notes.kamacoder.com/interview/llm/agent_drift_hallucination_interview.html
[Q-Hallu]: https://notes.kamacoder.com/interview/llm/agent_hallucination_control_interview.html
[Q-Prod]: https://notes.kamacoder.com/interview/llm/production_agent_architecture_harness_org_talent.html
[Q-Frame]: https://notes.kamacoder.com/interview/llm/agent_framework_comparison.html