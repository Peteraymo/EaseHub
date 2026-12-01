# EaseHub 项目日志

> 一行/单元：`UXX | 做了什么 | 证据路径 | 卡点`
> 开发计划：`../EaseBot全量开发计划.md`；当前进度以 `HANDOFF.md` 为准。

U00 | 15 文件骨架 + 品牌基线；6 个包 `__init__.py` 照参考副本落盘（一行 docstring，非手写） | `runs/u00/import-ok.txt`、`runs/u00/dir-diff.txt` | `.github/` 与 `resources/easehub.*` 属后续单元，不计入 U00 缺口；早期 5 个 CSV/MD 清单已失效
U01 | venv 环境就绪：pip 26.3 + `requirements.txt` 全量装通（24 个直接依赖，23 组共 100+ 包）；`pip check` 干净；`pnpm` 缺 | `runs/u01/env.txt`、`runs/u01/pip-freeze.txt` | ①`AppData\Local\pip\cache` 不可写（完整性级别/杀软锁）→ 缓存改向 `data\pip-cache`；②Clash 系统代理留死端口 7897 → 用 `NO_PROXY` 绕镜像；③`pnpm` 未装，前端依赖延后；④依赖版本超前（anthropic 2.8 / openai 3.49 / fastapi 0.162），U20 若 SDK 不兼容优先降版本

H00 | Trace 解剖：两份 CLI trace 均为 dry_run、无 events.jsonl；任务级缺 7 字段 / 步骤级缺 9 字段；另揪出 3 个 trace 层缺陷（真实运行 meta.tools 恒 null、messages 只存开局、spawn 未注册却写在提示词里且失败静默） | `runs/h00/report.md`、`runs/h00/trace-schema-v0.md`、`runs/u10/harness.md` | U00/U01 两张观察卡仍缺；schema v0 只放 runs/，落地在 U12/U113

EVAL | 第 1 次独立 judge（全新 subagent，不 fork）审 U10 分段②③：代码 PASS（1-165 仅 3 处差异且全属既定例外；6/6 坏值、默认值、py_compile、品牌 0 命中）；过程 P1（HANDOFF:16/:23 与磁盘不符，已修）；③ 语义判据仍未跑 | `runs/eval/judge-rubric.md`、`runs/eval/u10-seg2-verdict.md` | judge 把“进度”当 finding、把文档漂移降成 P2 → rubric 升 v0.1（out-of-scope / process 两桶 + 前提校验）

U70—U73 | 阶段 7 共 23 文件按参考副本整体落盘（品牌 4 项替换；`port-stage7.ps1` 可 `-Check` 复验）；行数 23/23 相同、py_compile 23/23、品牌 0、离线冒烟 17 PASS + 1 EXPECTED（`messaging.enterprise_queue` 等 `channels`）+ 0 FAIL | `runs/u70-73/`（status.md / verify.txt / line-eases.txt / compile.txt / brand-scan.txt / import-check.txt / smoke.txt / smoke.py / port-stage7.ps1） | 真连接/到点执行/托盘/API 回填都要等阶段 6（`backend.modules.auth` 缺，`import backend.app` 仍失败）

U60—U66（必要闭包） | 为让 `backend.app` 能起，按 import 闭包落盘 48 文件（api 16 · auth 4 · session 5 · websocket 2 · ws 6 · channels 14 · providers/`__init__` 恢复完整 re-export）；**服务实测启动成功**：`/api/health` 200 `version 1.00`、`/api/settings` 200（22 provider / qwen-plus / 小E）、DB 8 表 230 行、12 个工具注册、cron+heartbeat 起、`Application startup complete` | `runs/u60-69/`（status.md / port-stage6.ps1 / verify.txt / line-eases.txt / compile.txt / brand-scan.txt / health.json / healthcheck.py / startup.log） | ①`start_dev.py` 的 `reload=True` 在 DSH 沙箱内走 multiprocessing → 命名管道被拒（WinError 5），须用户自终端跑；验证用 `uvicorn.run(...)` 无 reload 方式；②8000 被别的 python 进程占（PID 24428），验证走 8123；③`frontend/dist` 缺 → `/` 404；`tests/` 仍空、pytest 未装

## 决策（2026-11-17，默认 AI 名）

- **默认 AI 名定 `小E`：** `PersonaConfig.ai_name` 默认值 `小C → 小E`。理由：`小C` 是参考副本沿用的旧产品名，EaseHub 不应自称小C；`小E` 与之同构。代价：必须同步 5 处 `or "小C"` 兜底（`app.py:333`、`heartbeat.py:53`、`context.py:301/307`、`channels/handler.py:1461`，对应行号），已列为第三条例外。漏一处就会出现“平时叫小E、配置清空后变回小C”的不一致。

## 决策（2026-11-10）

- **版本号独立：** `backend/version.py` 的 `VERSION = "1.00"` 是 EaseHub 自有版本线，**不跟随历史上的 `"9.01"`**。`9.01` 反映的是另一条迭代线，与本项目进度无关。
- **对照口径：** 做结构/内容对照时，`backend/version.py` 的唯一差异（`1.00` vs `9.01`）为**预期例外，不算缺陷**；由此派生的 `/health`、`/api/system`、`/api/settings`、FastAPI `version=` 四处版本字段**不参与直接比对**，比对时跳过。

## 决策（2026-11-12，U01 环境）

- **pip 缓存改向：** `%LOCALAPPDATA%\pip\cache` 权限正常但写入被拒（`PermissionError`，疑似完整性级别/杀软锁定），不修系统、不升管理员；改设 `PIP_CACHE_DIR=D:\AI\Agent\EaseBot\data\pip-cache`。**该变量只在当前终端有效**，新开窗口需重设。
- **pip 走网：** 镜像 `https://pypi.tuna.tsinghua.edu.cn/simple` + `NO_PROXY` 让镜像域名直连，其余流量仍由 Clash 系统代理（`127.0.0.1:7897`）处理。理由：国内镜像直连 1—2 MB/s，比经代理稳。
- **依赖版本策略：** 按 `requirements.txt` 的 `>=` 下限安装，实际拿到的是当前最新版（pip-freeze 为准）。若 U20 及之后的 SDK 调用与既有写法不兼容，**优先降 SDK 版本**（如 `pip install "openai<2"`）并更新 freeze，**不改业务逻辑**——结构/行数对照优先。

## 决策（2026-12-01，品牌迁移）

- **两轮迁移完成：** ①品牌 token 116 文件 / 894 处 + 9 个路径（旧品牌三态 → `EaseHub` / `easehub` / `EASEHUB`）；②字面 token 283 文件 / 7423 处 + 13 个路径（`c-o-u-n-t`→`ease`、`b-o-t`→`hub`，含 `data/` 与 `frontend/dist/`），并同步迁移 sqlite（`cron_jobs` 4 列 + `settings` 12 键）。判据：逐文件行数一致（无截断）、`compileall` PASS、`TestClient` 起服务 `/api/health` 200、56 个 dist bundle `node --check` 全过、27 个 JSON 仅 2 个既有问题。
- **掩码保留 1118 处（均非项目名）：** CSS `bottom:` 660、根目录真实路径 320、DOM `.bottom` 40、钉钉 `robot` 31、方法调用 `.count(` 30、pip/import 名 `botpy`/`python-telegram-bot` 29、QQ `bots.qq.com` 6、第三方 `countUp` 2。改这些=改语言/浏览器/第三方 API 的名字，应用会直接起不来。
- **仍未做：** 根目录 `D:\AI\Agent\EaseBot` 本身未改名（需重开会话才能生效）；面试稿 PDF 是渲染产物，本机无 LibreOffice 需本地重导；`.venv` 未动。备份：`.rename-work/backup`、`backup2`、`easehub.db.bak`。