# 阶段 7（U70—U73）落盘状态

> 日期：2026-11-20｜执行：AI 代做（用户口头授权「你把阶段7也做了」）｜上游：`D:\AI\Agent\countbot` @ `d5cb8cb`
> 方式：与阶段 4/5 相同的批量移植，只改品牌；脚本 `runs/u70-73/port-stage7.ps1`（`-Check` 可复验）

## 1. 文件（23 个，行数与上游逐个相同）

| 单元 | 文件（行数） |
|---|---|
| U70 MCP | `mcp/__init__.py` 3 · `client.py` 1150 · `error_handlers.py` 142 · `exceptions.py` 56 · `service.py` 282 · `validators.py` 287 |
| U71 外部代理 | `external_agents/__init__.py` 15 · `adapters/__init__.py` 5 · `adapters/cli.py` 309 · `base.py` 120 · `conversation.py` 78 · `registry.py` 456 · `routing.py` 78 |
| U72 Cron | `cron/__init__.py` 14 · `executor.py` 417 · `scheduler.py` 368 · `service.py` 297 · `types.py` 81 |
| U73 队列/托盘 | `messaging/__init__.py` 6 · `enterprise_queue.py` 319 · `rate_limiter.py` 92 · `system/__init__.py` 5 · `system/tray.py` 283 |

## 2. 判据（已跑，证据在本目录）

| 判据 | 结果 | 证据 |
|---|---|---|
| 行数与上游逐文件相同 | 23/23 OK，0 DIFF | `line-counts.txt`、`verify.txt`（`-Check` 全部 OK） |
| `py_compile` | 23/23 OK，0 FAIL | `compile.txt` |
| 品牌清零 `countbot/CountBot/COUNTBOT` | **0 命中** | `brand-scan.txt` |
| import（22 个模块） | 21 OK，1 EXPECTED（`messaging.enterprise_queue` → 缺 `backend.modules.channels`，阶段 9） | `import-check.txt` |
| 离线冒烟（18 条） | **PASS 17 / EXPECTED 1 / FAIL 0** | `smoke.py`、`smoke.txt` |

冒烟覆盖：
- U70：异常层级 + `to_dict`、stdio/http/工具名三类校验、`McpClientManager` 单例、`MCPToolWrapper ⊂ Tool`
- U71：默认 profile 生成（`claude/codex/opencode/dsh`，全 disabled）、未知 profile 抛 `ValueError`、中文显式路由提取（`用 claude 帮我改一下配置` → `claude`）、`_build_argv` / `_resolve_timeout`
- U72：cron 表达式校验、`*/5` 从 10:02 → 10:05、`CronJobInfo.to_dict`、时区函数
- U73：限流 2/60 第 3 次拒绝且 `reset` 生效、托盘构造（`app_name=EaseBot`）

## 3. 未验 / 阻塞（不是缺陷，是依赖没到）

| 项 | 原因 | 何时能验 |
|---|---|---|
| U70「配置 server 后工具出现 / 断线重连」 | 要起真实 stdio MCP server 并跑 `McpClientManager.connect`；且 app 装配在阶段 6 | 用户自终端（模块 H 练习），或阶段 6 之后 |
| U71「claude/codex dry-run」 | 本机有 `claude.exe`、`codex.ps1`，但真跑会进交互/计费 | 用户自终端：`claude --version`、`codex --version` |
| U72「创建任务到点执行」 | 需要 `app.py` lifespan 装配 `CronScheduler`，而 `import backend.app` 现卡在 `backend.modules.auth`（阶段 6） | 阶段 6 完成后 |
| U73「托盘菜单可用」 | `pystray`/`pywebview` 未装（requirements 也不含，属可选依赖） | 桌面单元 |
| U65/U66/U67 API 回填 external-agents / MCP / cron | `backend/api/` 仍为空（阶段 6 未写） | 阶段 6 |

## 4. 复现命令

```powershell
cd D:\AI\Agent\EaseBot
powershell -NoProfile -ExecutionPolicy Bypass -File runs\u70-73\port-stage7.ps1 -Check   # 23 个文件逐字节比对
.\.venv\Scripts\python.exe runs\u70-73\smoke.py                                        # 18 条冒烟
```

## 5. 下一步（按依赖）

1. 阶段 6 的 `backend/modules/auth/`（U61）——它是 `import backend.app` 的第一道门。
2. 然后 `backend/api/`（U60/U62/U65/U66/U67），再把阶段 7 的 service 接进路由。
3. U72 的到点执行、U70 的真连接，都在 app 能起之后才有意义。