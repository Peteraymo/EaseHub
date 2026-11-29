# 阶段 6 必要闭包（让 `backend.app` 能起）落盘与运行验证

> 日期：2026-11-20｜执行：AI 代做（用户指令「为保证我目前的代码可以运行，加入阶段 6 的必要部分」）
> 上游：`D:\AI\Agent\countbot` @ `d5cb8cb`｜方式：`runs/u60-69/port-stage6.ps1`（同阶段 4/5/7 的批量移植，只改品牌）

## 1. 为什么是这 48 个文件（闭包推导）

`backend/app.py`（642 行，已是上游全量版）在**模块级**就 import 了这些，缺一个就 `ImportError`：

```
auth.middleware + auth.router            → modules/auth/ 4 个
15 个 API router                          → api/ 16 个
ws.connection（/ws/chat）                 → ws/ 6 个
```

lifespan 里还 import：`channels.manager`（渠道管理器）、`messaging.*`、`cron.*`、`mcp.client`、`session.*`、`websocket.broadcast`。
`cron/executor.py:14` 的 `channels.manager` 在 `TYPE_CHECKING` 里、`:197` 在函数内；`mcp/client.py:864/1130` 的 `websocket.broadcast` 在函数内。
只有 `messaging/enterprise_queue.py:25` 是顶层 `from channels.base import InboundMessage` —— 所以 **channels 必须先于 messaging 导入**（app.py 的顺序正是如此）。

最终纳入：

| 目录 | 文件数 | 行数合计 |
|---|---|---|
| `backend/api/` | 16 | 10,072 |
| `backend/modules/auth/` | 4 | 792 |
| `backend/modules/session/` | 5 | 1,430 |
| `backend/modules/websocket/` | 2 | 59 |
| `backend/ws/` | 6 | 2,568 |
| `backend/modules/channels/` | 14 | 11,264 |
| `backend/modules/providers/__init__.py`（U20 临时空壳恢复成上游 re-export） | 1 | 15 |

## 2. 判据（全部已跑）

| 判据 | 结果 | 证据 |
|---|---|---|
| 行数与上游逐文件相同 | 48/48 OK，0 DIFF | `line-counts.txt`、`verify.txt`（`port-stage6.ps1 -Check`） |
| `py_compile` | 48/48 OK | `compile.txt` |
| 品牌清零（`backend/` 全量） | **0 命中** | `brand-scan.txt` |
| `import backend.app` | **OK** | 见下方启动日志 |
| `GET /api/health` | **200** `{"status":"ok","version":"1.00"}` | `health.json` |
| `GET /api/system/health` | **200** `{"service":"EaseBot"}` | `health.json` |
| `GET /api/settings` | **200**，22 个 provider、`qwen/qwen-plus`、`ai_name=小E` | `health.json` |
| 启动链路 | DB 初始化 → 配置保存 → 工作空间 → 12 个工具注册 → 消息队列 → 渠道 0 个 → cron 调度器 → heartbeat → `Application startup complete` | `startup.log`（45 行） |
| DB 落盘 | 8 张表；`settings` 230 行；`cron_jobs` 1 行（内置 heartbeat） | `health.json` |

回归：`runs/u40-54/smoke.py` **25/25 PASS**；`runs/u70-73/smoke.py` **18/18 PASS**（阶段 7 的 `enterprise_queue` 现在也能 import 了）。

## 3. 两个环境坑（不是代码问题）

1. **`start_dev.py` 在 DSH 沙箱内起不来**：`reload=True` 走 multiprocessing，创建命名管道被拒 → `PermissionError: [WinError 5]`，无限重试刷屏。改用无 reload 方式验证：
   ```powershell
   .\.venv\Scripts\python.exe -c "import uvicorn; uvicorn.run('backend.app:app', host='127.0.0.1', port=8123, log_level='info')"
   ```
   你在**自己的终端**里跑 `python start_dev.py` 不受这个限制。
2. **8000 端口被别的进程占了**（本机 PID 24428，系统 Python，非本 venv，19:07 启动），所以验证走 8123；`start_dev.py` 支持 `EASEBOT_PORT` 覆盖。

## 4. 还没验的

| 项 | 原因 |
|---|---|
| 真聊天（`/ws/chat`、`/api/chat`） | `qwen` 无 API Key → 启动日志已提示回退 `vllm`；要真跑需在设置里 seed 百炼 key |
| 前端页面 `/` | `frontend/dist` 不存在（阶段 8），现在只有 API |
| `tests/` | 仍为空；上游 19 个契约测试没仿写，`pytest` 也没装进 venv |
| 渠道真连通 | 微信/飞书/钉钉/QQ 等需要真实凭证（阶段 9 收口） |

## 5. 复现命令

```powershell
cd D:\AI\Agent\EaseBot
powershell -NoProfile -ExecutionPolicy Bypass -File runs\u60-69\port-stage6.ps1 -Check   # 48 个文件逐字节比对
.\.venv\Scripts\python.exe -c "import backend.app; print('ok')"
.\.venv\Scripts\python.exe -c "import uvicorn; uvicorn.run('backend.app:app', host='127.0.0.1', port=8123)"
.\.venv\Scripts\python.exe runs\u60-69\healthcheck.py                                    # 服务起着时抓证据
```