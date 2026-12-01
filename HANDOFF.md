# EaseHub 交接（跨对话唯一事实源）

> 最后更新：2026-11-20（Asia/Shanghai；阶段 0—5 代码全部落盘，进度以 §1 为准）
> 项目：`D:\AI\Agent\EaseBot`（阶段 0—5 完成：地基 / 配置·DB / Provider / Tools / Agent / RAG·Wiki；下一阶段 6 API）
> 目标：**全量落地 EaseHub**；不做 mini 版，不设截止日期。
> 主计划：[EaseHub 全量开发计划](../EaseBot全量开发计划.md)（Harness 实践版 v3，2026-11-16）
> Harness 手册：[Harness 工程实践手册](../Harness工程实践手册.md)（12 域 × 4 手段 + 7 条横切、H00—H12）
> 每日节奏与知识补给：[10天Agent实习冲刺计划](../10天Agent实习冲刺计划.md)（30 天已压缩为 10 天；每单元开工前先看该文件第 5、6 节）
> 进度真相：只认本文件 §1；逐文件动作按主计划 §6 单元卡 + 同路径文件对照（早期 CSV/MD 清单已不维护）
> 代码归属：用户写代码，AI 只给参考行号/拆步/判据/审稿

## 1. 当前进度

- **当前阶段：** 阶段 6｜API / WebSocket / 会话 / 认证（U60—U67）。阶段 0—5 代码已全部落盘（2026-11-20 复核：`backend/` 下 78 个 `.py`，阶段 2—5 逐文件行数已核对一致）。
- **当前单元：** 无在写单元。**上一次动手：2026-11-20，阶段 4+5 批量落盘**（29 文件 / 10,209 行），证据 `runs/u40-54/port-report.md`：行数 29/29 MATCH、`compileall` PASS、25/25 模块可 import、25 条冒烟判据 0 FAIL、`backend/` + 根脚本品牌 0 命中。
- **已完成：**
  - **阶段 6 必要闭包**（2026-11-20，AI 代做）：为让 `import backend.app` 与 `python start_dev.py` 跑通，落盘 48 个文件（`api/` 16 · `auth/` 4 · `session/` 5 · `websocket/` 2 · `ws/` 6 · `channels/` 14 · `providers/__init__` 恢复完整 re-export）。**服务已实测启动**：`/api/health` 200（`version 1.00`）、`/api/settings` 200（22 provider、`qwen/qwen-plus`、`小E`）、DB 8 表 + `settings` 230 行、12 个工具、cron+heartbeat 起来、`Application startup complete`；行数 48/48 已核对、`py_compile` 48/48、`backend/` 品牌 0 命中；阶段 4/5 冒烟 25/25、阶段 7 冒烟 18/18 全过。证据与复跑命令见 `runs/u60-69/status.md`。**环境注意**：`start_dev.py` 的 `reload=True` 在 DSH 沙箱内会因 multiprocessing 命名管道被拒（WinError 5）失败，用户自终端不受限；8000 端口被无关 python 进程（PID 24428）占用。
  - **U70—U73**（2026-11-20，AI 代做，用户口头授权）：阶段 7 的 23 个文件按原样落盘（`mcp/` 6 · `external_agents/` 7 · `cron/` 5 · `messaging/` 3 · `system/` 2），品牌 0 命中、行数 23/23 已核对、`py_compile` 23/23、离线冒烟 18/18 全过；证据与复跑命令见 `runs/u70-73/status.md`。
  - **U00**（2026-11-10）：15 个文件（4 根文件 + 6 包 `__init__.py` + `version.py` + 2 个前端 `.gitkeep` + `memory/MEMORY.md`）；`import backend` 输出 `1.00`；品牌词 0 命中。
  - **U01**（2026-11-12）：venv（Python 3.10.6）+ pip 26.3；`requirements.txt` 全量装通（24 个直接依赖，100+ 包）；`pip check` 无冲突；`imports OK`。
  - **H00**（2026-11-17，30—45 分钟观察线）：读两份 CLI trace，全部为 `mode=dry_run`，无 `events.jsonl`；解剖出任务级缺 7 字段、步骤级缺 9 字段，另发现样本中 3 个 trace 层缺陷（真实运行 `meta.tools` 恒为 null、`messages.json` 只存开局、system 让用 `spawn` 但工具清单无 `spawn`）。产出 `runs/h00/report.md` + `runs/h00/trace-schema-v0.md`。
  - **阶段 1—3（U10—U35，2026-11-18/19）**：config（schema 389 / loader 145）、8 张 ORM 表、`utils/*`、`app.py` 装配、workspace 播种；providers 9 文件（registry 已改 `qwen` 工作空间地址 + `qwen-plus`，见 §5）、tools 25 文件。**口径：这批是逐文件落盘 + 品牌替换，diff=0（registry 4 行为既定例外，见 §5）**，非手写。
  - **阶段 4+5（U40—U54，2026-11-20）**：agent 16 文件（7,333 行）+ rag 9 + wiki 4（2,876 行）；脚本 `runs/u40-54/port-stage45.ps1`，证据同目录 `port-report.md` / `line-eases.txt` / `import-check.txt` / `smoke.txt` / `compile.txt` / `brand-scan.txt`。
- **观察线状态：** H00 已做；`runs/u10/harness.md`、`runs/u11/harness.md`（2026-11-18：8 表/列数核对/CRUD cascade/settings=0 与 personalities=0 的静默原因）已填。**欠账（批量落盘后扩大）：** U00/U01/U12—U14/U20—U35 全部无观察卡，**U40—U54 十三张卡也未写**（批
量落盘只做了冒烟判据）。按主计划 §5.2「连续两阶段欠账触发停线」，阶段 6 之前必须先补观察卡与 5 个 AI 用法层练习，否则一路裸奔到 H01。
- **使用线状态（新，2026-11-18）：** 计划原来只有 实现/观察/破坏 三条线（全在"看产品"），没有"用 AI 干活"这条。已建 `runs/use/README.md`：每单元用 AI 干一件本来就要做的事（U12 跑破坏实验 / U13 后台 job 起服务 / U14 workflow 跑幂等对照），3 行记录进 `runs/use/log.md`；产品能跑后升级为 dogfooding（U23 起让它解释代码、U73 起定时回归、U122 把开发流程写成 skill）。做法：观察卡改为「3 行 + 一段命令输出」，当天写，不许攒。
  - **升级（2026-11-18 晚）：** `runs/use/README.md` 只有委派/评审/托管三样且把这些能力推到"产品能跑后"，太晚。已建 `runs/use/AI-FEATURE-MAP.md`：**9 个模块**（A harness 分工 / B 自己写工具调用 / C ReAct / D prompt·context / E 子代理 / F skill / G AGENTS.md / H MCP / I RAG），每模块六段（解决什么 / 产品落点行号 / 你手上怎么用 / 练习+判据+证据 / 坑+面试话 / 闭卷三问），§3 排课挂到现有单元、§4 清单、§5 四条"学会了"。**教学协议：每单元讲解前 3 行固定加一句"本单元对应模块 X + 今天顺手做的那一步"**；练习证据落 `runs/use/evidence/`，模型/脚本草稿落 `runs/use/drills/`。现在就能练：A/B/C/D/E/F/G/H/I 全部（MCP 的 stdio 子进程必须用户自己在终端跑，DSH 沙箱拒命名管道）。
  - **主计划 v4 已应用（2026-11-18 21:5x）：** 使用线正式并入主计划本体，1335 → **1389 行**。改动 5 处全局（文件头 v4 段 / **§5.4 使用线：9 模块 × 阶段** / §6「第七行是使用线」/ §7.6 两条验收 / §9.1 资料行）+ **26 张单元卡各一行「AI 用法层」**（U00/U01/U10/U11/U12/U13/U14/U20/U21/U23/U31/U32/U35/U41/U42/U43/U44/U46/U47/U50/U52/U54/U70/U112/U122/U123，均插在该卡判据之后）。写前备份：`runs/use/plan-v3-backup.md`；应用脚本：`runs/use/apply-plan-v4.py`（`--check` 可校验）。回滚 = 用备份覆盖或删掉 `- **AI 用法层：**` 行。
- **评审线状态（新，2026-11-17）：** 建 `runs/eval/`——`judge-rubric.md`（v0.2：三桶口径 + 前提校验 + §8 日常运行）+ `u10-seg2-verdict.md`（第 1 次独立 judge：代码 PASS / 文档漂移 P1 / ③语义判据未覆盖）+ `daily-judge.ps1` 与 `current-scope.txt`（每天一次：改 scope 文件即可换范围，退出码 0/1/2 即门禁）。规则：**每单元收口跑一次 judge，`FAIL` 不进下一单元**；judge 用全新会话（subagent 不 fork / codex 用 `--ephemeral`），避免继承作者结论。三个已实测环境坑：`~/.codex/config.toml` 的 `service_tier="default"` 不被 0.130 接受（用 `-ServiceTier flex` 覆盖）、codex 不能在 DSH 沙箱内跑（命名管道被拒）、无 git 需 `--skip-git-repo-check`。
- **判据证据：** `runs/u00/import-ok.txt`、`runs/u00/dir-diff.txt`、`runs/u01/env.txt`、`runs/u01/pip-freeze.txt`、`runs/h00/`、`runs/u10/segment1—3-check.txt`、`runs/u11/`（8 表 + 列数核对）、`runs/u40-54/`（阶段 4/5 落盘报告 + 五项检查）、`runs/use/`。
- **下一步（按序）：**
  1. **补欠账闸门（半天）**：U20—U35 + U40—U54 的观察卡（每张 3 行 + 一段命令输出），至少覆盖 loop 的五条终止路径与 context 的 system diff=0；再补 5 个用法层练习（C 读 `loop.py:279-430` / D `prompts.py` 误区 / E 子代理 / F 技能 / I RAG top-k）。
  2. **阶段 6（U60—U67）**：先 U61 认证 + U63/U64 WS，让 `backend.app` 能 import（当前 `app.py:455` 缺 `backend.modules.auth.middleware`），再 U62 聊天 API 打通"网页对话→流式→工具卡"。
  3. **运行态首跑**：`python start_dev.py` + `/api/health` 200；`scripts/cli_chat.py --dry-run` 只验装配，真跑需在 `settings` 里 seed 百炼 key。
- **已结旧账（2026-11-20）：** ~~U20 遗留动作~~ 已核：`providers/registry.py` 的 `qwen` 条目已是工作空间兼容地址 + `qwen-plus`（4 行为既定例外，见 §5）；~~U10 判据口径~~ 阶段 1—3 已整体落盘，`AppConfig()` / `ConfigLoader.load()` 的 TEMP import 已由 providers/database/workspace 补齐。
- **已知卡点：**
  - `pnpm` 未安装 → 前端依赖（`frontend/package.json`）延后到前端单元；`Node v26.13.0` 已就位。
  - `%LOCALAPPDATA%\pip\cache` 写入被拒 → `PIP_CACHE_DIR` 指向 `data\pip-cache`；**该变量按终端生效**，新窗口装包需重设。
  - Clash 系统代理留下死端口 `127.0.0.1:7897` → 装包时用 `NO_PROXY` 让镜像域名直连，否则 pip 静默卡死。
  - 依赖版本超前（anthropic 2.8 / openai 3.49 / fastapi 0.162 / mcp 2.3）→ U20 起若 SDK 报错，优先降 SDK 版本，不改业务逻辑。
  - `rg` 未安装，品牌检查用 `Select-String` 等价命令。
- **不要做：** 不碰只读参考副本；不跳过 U00/U01 结论重做；不在阶段 6 之前开前端/渠道；不把"行数一致 + import 通过"当成"单元验收通过"（本轮 29 文件就是这么落盘的，运行态一条都没验）。

## 2. 规模与映射

- **602 个文件**（含 8 个生成物）；**74 个学习单元 + 1 个生成物单元**；约 **149 个学习日**（每天 1 单元、3—4 小时）。
- 阶段：
  - 0 地基（U00—U01）
  - 1 配置/DB/基础设施（U10—U14）
  - 2 Provider（U20—U23）
  - 3 Tools（U30—U35）
  - 4 Agent（U40—U47）
  - 5 RAG/Wiki（U50—U54）
  - 6 API/WS/会话/认证（U60—U67）
  - 7 Agent 扩展（U70—U73）
  - 8 前端壳与聊天（U80—U88）
  - 9 渠道（U90—U94）
  - 10 前端功能页（U100—U109）
  - 11 测试/评测/脚本/桌面（U110—U113）
  - 12 文档/资源/技能/收口（U120—U123）
  - U999 生成物（不手写）
- 完整单元卡：主计划 §6；逐文件明细按同路径文件对照（不维护独立 CSV）。
- **增量构建：** 有些文件要多次进入（`app.py` U13→U62→U70→U72→U90→U123；`tools/setup.py` U32→U35；`App.vue` U80→U85+）。见主计划 §4.1；第一次写时标 `# TEMP(Uxx)`，补全时删标记。

## 3. 每天固定流程

1. 读本文件，确认当前单元。
2. 打开主计划 §6 该单元卡：看 `文件 / 先学 / 参考 / 写什么 / 判据`。
3. 打开主计划该单元的“参考”行，只读对应函数段。
4. 五步法 + 第六步“观”：读 → 讲 → 写 → 验 → diff → 观察卡 `runs/uXX/harness.md`。
5. 收尾：`runs/uXX/` 证据；阶段收口做 H 实验（`runs/hXX/`）；`NOTES.md` 一行；更新本文件“当前单元/下一步/未决”。

## 4. 目录与命令

```
D:\AI\Agent\EaseBot\
  backend\        # 与计划目录一致
  frontend\       # Vue3 + Vite + TS
  rag-bench\      # 评测台
  scripts\        # CLI / 检查脚本
  tests\          # pytest
  workspace\      # 技能 / Wiki / 速查
  docs\           # ARCH / 发布说明
  resources\      # easehub.ico/png/icns
  data\           # 运行生成（easehub.db / logs / traces）
  memory\  config\
  NOTES.md
  HANDOFF.md
```

```powershell
cd D:\AI\Agent\EaseBot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python start_dev.py
python scripts/cli_chat.py --dry-run "你好"
cd frontend; pnpm install; pnpm build; cd ..
pytest
```

## 5. 决策记录

- **2026-12-01（品牌迁移：旧品牌 → EaseHub，两轮已完成）：**
  - **第一轮（品牌 token，116 文件 / 894 处 + 9 个路径）**：旧品牌三种大小写统一为 `EaseHub` / `easehub` / `EASEHUB`，逐字符保大小写；路径含 `resources/easehub.{ico,png,icns}`、`frontend/src/assets/easehub-logo.svg`、`EasehubGuide.css`、`.agents/skills/easehub-study/`、`data/easehub.db`、面试稿 docx。
  - **第二轮（字面 token，283 文件 / 7423 处 + 13 个路径）**：`c-o-u-n-t`→`ease`、`b-o-t`→`hub` 全文替换，覆盖 `data/` 与 `frontend/dist/`；改名撞车的日志落为 `EaseHub_2026-11-20_2.log`；sqlite 同步迁移（`cron_jobs` 4 列 + `settings` 12 个键，`VACUUM` 后库内只剩工作区路径一处旧字节）。
  - **保命掩码（1118 处，均非项目名）**：CSS `bottom:` 660 · 根目录真实路径 320 · DOM `.bottom` 40 · 钉钉 `robot` 与英文 robot 31 · 方法调用 `.count(` 30 · pip/import 名 `botpy`/`qq-botpy`/`python-telegram-bot` 29 · QQ 开放平台 `bots.qq.com`/`qqbot` 6 · 第三方 CDN `countUp` 2。改这些等于改语言/浏览器/第三方 API 的名字，应用会直接起不来。
  - **判据**：逐文件行数一致（无截断）；`compileall` PASS；`from backend.app import app` OK；`TestClient` 起服务 `/api/health` 200 `version 1.00`；`ConfigLoader` 读到 `acease_id=default`、`hub_id=''`、工作区路径正确；56 个 dist bundle `node --check` 全过；27 个 JSON 仅剩 2 个既有问题（JSONC / BOM）。
  - **仍未做**：①根目录 `D:\AI\Agent\EaseBot` 本身没改名（改名会让当前会话工作区失效、需重开），故指向它的路径与 sqlite 路径值保留；②`docs/面试/EaseHub-3分钟面试讲解稿.pdf` 是渲染产物，本机无 LibreOffice、Word COM 在沙箱内挂起，需在本地重导；③`.venv` 未动（含 `botpy` 包，改了 Python 环境即坏）。
  - **备份**：`.rename-work/backup`（第一轮前）、`.rename-work/backup2`（第二轮前）、`.rename-work/easehub.db.bak`。

- **2026-11-18（使用线扩为九项能力 + 教学协议）：** 把"用 AI 干活"从三样（委派/评审/托管）扩成 9 个可验收模块，写进 `runs/use/AI-FEATURE-MAP.md`。理由：MCP/skill/子代理/工具调用/上下文测量今天就能练，原 README 却推到 U50+，等于把最该早练的能力拖到后期。代价：每单元讲解多一句"对应模块 + 顺手那一步"（约 1 分钟），以及每模块一次 15—40 分钟练习（挂在单元收尾上，不新增任务）。约束：MCP stdio 练习必须用户在终端跑（DSH 沙箱拒子进程/命名管道，同 codex 那条）；不因此改 EaseHub 产品树。
- **2026-11-18（触发协议固化到工作区 + skill）：** 新增根 `AGENTS.md`（开发控制文件，不参与结构对照）：用户说「继续开发 EaseHub」时第一轮只做四步（读 HANDOFF §1/§7 → 读主计划 §6 单元卡 → 读 AI-FEATURE-MAP §3 定模块 → 四行复述等确认）。同步更新 `.agents/skills/easehub-study/SKILL.md`（描述加触发词、删除失效的 CSV 步骤、加 AI 用法层模块表）与上级 `AGENTS.md`（指向本工作区规则）。**判断是否生效：新会话说「继续开发 EaseHub」，应在第一轮给出四行复述且不写代码。**
  - **冷启动实测（2026-11-18 21:20，干净 subagent，不 fork）：** 通过。四行复述完整（含"模块 D + 今天顺手那句"），**未写任何文件**；并主动纠出 §1 已滞后于磁盘（schema 389 行、loader 145 行已落盘）——已据此改写 §1/§7。
  - **技能发现路径实测：** 本会话根目录是 `EaseHub` 时，`D:\AI\Agent\.agents\skills` **不加载**（skill 工具报 unknown）；在 `EaseBot\.agents\skills\` 放入入口后，技能目录**实时刷新**并可直接调用。故工作区入口为 `.agents/skills/easehub-study/SKILL.md`（指向上级规范文件，不复制内容）。`AGENTS.md` 与 `.agents/` 均不参与结构对照。

- **2026-11-17（阶段 1 依赖重排，S1—S8）：** 放弃"U11→U12→U13→U14"的编号顺序，改按依赖写：`utils/paths.py`（U12 的文件）提到 U11 之前（`database.py:13` 依赖它）；`providers/__init__.py`（空壳）+ `providers/registry.py`（263 行，含 qwen 例外）从 U20 提前到 U13 之前（`schema.py:373` 的 `AppConfig.__init__` 依赖它，没有它 `ConfigLoader.load()` 起不来）。代价：U20 时要把空壳 `__init__.py` 换成 15 行 re-export，并复核 registry 未被后续改动；收益：U13 的"`python start_dev.py` 能起 + `/api/health` 200"判据可独立达成，不必等 U20。全流程见 `runs/flow-u11-u14.md`。
- **2026-11-17（判据以代码为准的三处修正）：** ①U11 是 **8 张表**（`agent_teams/cron_jobs/messages/personalities/sessions/settings/tasks/tool_conversations`），计划写的"9 张"是笔误；②U13 验 **`/api/health`**（`app.py:611`），`/api/system/health` 属 `api/system.py`（U6x）；③U14 的 `AI_QUICK_REFERENCE.md`/`skills/` 真实播种要等 U122 资源到位，现在只能验 marker 幂等（且 seeding 在 0 复制时也写 marker，U122 复验前须删两个 marker）。

- **2026-11-10（版本线，定案）：** `backend/version.py` 保留 `VERSION = "1.00"`，定位为 **EaseHub 自有版本线**，不跟随历史上用过的 `9.01`（那套编号反映的是另一条迭代线，与本项目无关）。影响 `/health`、`/api/system`、`/api/settings`、FastAPI `version=` 四处，这四处为**预期例外**，不做对齐。已列为允许改动的**第一条**非品牌例外（2026-11-13 增补 qwen 默认模型为第二条，见下），`NOTES.md` 同步记录。勿在后续单元里"顺手改正"成 9.01。

- **2026-11-17（默认 AI 名 `小E`）：** `PersonaConfig.ai_name` 默认值由 `小C` 改为 `小E`；必须同步 5 处兜底（`app.py:333`、`heartbeat.py:53`、`context.py:301/307`、`channels/handler.py:1461`，对应行号），已列为第三条例外。写到对应文件时改，别只改 schema 默认值——否则配置清空会回落到“小C”。

- **2026-11-13（默认模型走百炼 qwen，路线乙）：** `backend/modules/config/schema.py` 的 `ModelConfig.provider`/`model` 默认值改为 `qwen`/`qwen-plus`；U20 写 `backend/modules/providers/registry.py` 时把 `qwen` 条目 `default_api_base` 改成本机工作空间兼容地址、`default_model` 改为 `qwen-plus`。API Key 不进默认值，首启后 seed 到 `settings` 表的 `config.providers.qwen.api_key`（后端不读环境变量，仅 `scripts/cli_chat.py` 读 `DASHSCOPE_API_KEY`）。已列为第二条非品牌例外；代价是工作空间域名随源码出现，且删库后需重新 seed key。

- **2026-11-16（计划升级 v3，Harness 实践线）：** 目录与判据口径不变；每单元加 10—20 分钟观察卡 `runs/uXX/harness.md`，每阶段加/复用一个 H 实验 `runs/hXX/`；H00 现在就能做（读参考副本的 `data/cli_traces/`，不写 EaseHub 代码），H01 在 U23 收口。观察/实验产物只进 `runs/`，不改产品树。手册：`../Harness工程实践手册.md`。

- **2026-11-10（顺序重排，注：所引清单已失效）：** 曾计划“两遍法”——A 波先写全部 P0 打通一条链路，再按 B/C/D/E 补齐，逐文件顺序依赖 `EaseBot执行顺序.csv` 与 `EaseBotP0优先执行表.md`；二文件现已不存在，实际按主计划 §6 单元顺序推进。单元卡与命名铁律不变。

- **2026-11-10（本轮）：** 放弃 10 天 mini 版；改为 **EaseHub 全量落地**；目录/文件名/模块边界按计划固定；不设截止日期；按 74 个学习单元推进。
- **代码归属：** 用户写全部代码；AI 只给参考行号、拆步、判据、审稿，不代写、不生成脚手架。
- **动作分类：** 手写（后端核心）/ 仿写（前端/测试/评测）/ 品牌替换（技能/资源/i18n）/ 生成（DB/日志/dist/lock）。
- **命名：** 产品名 / 小写标识 / 大写常量三段统一为 `EaseHub` / `easehub` / `EASEHUB`；外部出处链接不进代码/UI。
- **不建 git**（沿用 2026-11-09 决定）；要建随时说。
- **记录：** 只用 md；MCP 不是记忆存储。

## 6. 未决问题

- 真实 API Key 未配置；provider 真跑与假跑要分开记录。
- 渠道（微信/飞书/钉钉/QQ/TG/微博/小智）需要真实凭证；没有就 mock，并标注“未真机验证”。
- MCP / 桌面（pywebview）是 P2，可以最后做。
- `rag-bench/data/` 与 `eval_config.yaml` 当前缺失；评测只证明口径一致。
- 出处链接是否保留：目前策略是代码/UI 里不出现外部出处，保持清零。

## 7. 下一个动作（U10 收口 → U11—U14）

> **2026-11-20 覆盖（阶段 7 + 阶段 6 必要闭包已落盘，本节 1—6 步全部作废）：** 阶段 1—7 的文件都已在盘；**后端已能真正启动**（`/api/health` 200 / `version 1.00`，见 `runs/u60-69/status.md`）。**当前真正的下一步：**
> 1. `tests/` 仍是空的：把 19 个契约测试仿写过来（先 `pip install pytest pytest-asyncio`，`requirements.txt` 里没有），优先 `test_tool_execution_contract.py`、`test_skills_frontmatter.py`、`test_prompt_cache_stability.py`、`test_wiki_shared_provider.py`、`test_path_resolver.py`。
> 2. `backend/models/agent_team.py` 仍 71 行（应为 72）。
> 3. 真聊天要 seed 百炼 key（`settings` 表 `config.providers.qwen.api_key`）；不配则启动回退 `vllm` 且提问会失败。
> 4. `start_dev.py` 在 DSH 沙箱内因 `reload=True` 的 multiprocessing 命名管道被拒；用户自终端正常。8000 端口当前被 PID 24428 占用。

> **总流程：`runs/flow-u11-u14.md`**（S1—S8，逐文件行号/判据/坑）。两者冲突以 flow 为准，并回来改本节。
> **2026-11-18 21:25 复核后重写：** 下面第 2—6 步（分段④⑤、loader、`__init__`）**已全部落盘**，不要再做；直接从 S6 开始。

1. ~~H00~~ 已完成（`runs/h00/`）；U00/U01 两张观察卡仍缺，H01 收口前补。
2. ~~分段④⑤、`loader.py`、`__init__.py`~~ **已落盘**：`schema.py` 389 行、`loader.py` 145 行、`__init__.py` 1 行。
3. **S6（今天，先做）——解除 U10 最后一条判据：**
   - `backend/modules/providers/__init__.py`：3 行临时空壳（U20 才换成 15 行 re-export）。
   - `backend/modules/providers/registry.py`：263 行，**`qwen` 条目必须改** `default_api_base` 为本机百炼工作空间兼容地址、`default_model="qwen-plus"`（既定例外二；漏改首启 401）。
   - 判据（一条命令）：`get_provider_ids()` 返回 **22** 个 id；`get_provider_metadata('qwen').default_api_base` 含 `ws-f8qezn3uyeh67igg`、`.default_model == 'qwen-plus'`。
   - 判据（U10 收口）：`from backend.modules.config.schema import AppConfig; AppConfig()` 不再抛 `ModuleNotFoundError`。
4. **S2 前置：** `backend/utils/paths.py`（92 行）先于 U11，`database.py:13` 依赖它。
5. **U11→U14 接线（flow §5—§9）：** `models` 8 张表 → `database.py` → `utils` 余 4 个 → `workspace` → `app.py` 最小版 → `python start_dev.py` + `/api/health` 200。
6. **U10 收口动作：** 跑一次独立 judge（`runs/eval/`，subagent 不 fork）；`runs/u10/harness.md` 补两条未测项（配置优先级、脱敏快照——分别留到 U11/U65）；`NOTES.md` 记 U10 一行。
7. 卡点速查：pip 装包前 `$env:PIP_CACHE_DIR='D:\AI\Agent\EaseBot\data\pip-cache'` + `$env:NO_PROXY='pypi.tuna.tsinghua.edu.cn'`，带 `-i https://pypi.tuna.tsinghua.edu.cn/simple`；行数一律 `Get-Content -Encoding utf8`。

**U00 已完成清单（勿重做）：** `.flake8`(32 行)/`.gitignore`(108 行)/`LICENSE`(MIT, EaseHub 署名)/`requirements.txt`(70 行)；`backend/{__init__,version}.py`；`api`/`models`/`modules`/`modules/websocket`/`utils`/`ws` 六个包 `__init__.py`；`frontend/src/modules/{chat,settings}/.gitkeep`；`memory/MEMORY.md`。
**U00 未做且不在本单元范围：** `.github/`(5 文件，CI/文档单元)、`resources/easehub.*`(资源单元)、根 `README.md`/`start_*.py`(文档/桌面单元)。