# U11—U14 完整执行流程（依赖重排版）

> 生成：2026-11-17｜适用：EaseBot 阶段 1（配置/DB/基础设施）
> 上游对照：`D:\AI\Agent\countbot`（提交 `d5cb8cb`）
> 用法：从上往下做，每段做完勾掉；证据一律落 `runs/uXX/`；产品树只放源码，不放笔记。
> 预计：U10 剩余 ≈1 天，U11 2 天，U12 1 天，U14 1 天，U13 2 天，收口 0.5 天 → **约 7 天**。

---

## 0. 先纠偏（3 条，必须先看）

### 0.1 U10 没做完（差 1 条判据 + 4 段代码）

你说"U10 应该做完了"，实测是 **代码 42% + 判据 1/2**：

```
backend/modules/config/schema.py   165 行 / 上游 389 行   ← ③ 代码已落盘，但语义判据没跑；缺 166-389（渠道家族 + MCP + AppConfig）
backend/modules/config/loader.py   不存在 / 上游 145 行
backend/modules/config/__init__.py 不存在 / 上游 1 行
```

- **代码层：** 1-165 与上游逐行一致，差异恰好是 `docs/UPSTREAM.md` §3.1 的例外 b（qwen）与 c（小E）→ 已有独立 judge 记录 `runs/eval/u10-seg2-verdict.md`，判 **PASS**。
- **判据层：** judge 只做了"文本对照"（抄得对不对），**没验"跑得对不对"**——`SecurityConfig`/`AgentConfig` 的默认值与坏值没人跑过。这是 S1-0。
- 所以不是重做，是**跑 1 条判据 + 补 4 段**（S1）。

**为什么必须先补完 U10：** U13 的 `app.py` 生命周期里第一件事就是 `config_loader.load()`，没有 loader 就起不来；`AppConfig()` 又依赖 provider 注册表（S6 处理）。

### 0.2 不能按 U11→U12→U13→U14 的顺序写

主计划 §6 是按"篇幅/主题"排的，实际依赖是反的：

| 文件 | 它 import 谁 | 结论 |
|---|---|---|
| `backend/database.py`:13 | `backend.utils.paths`（U12 的文件） | **U12 的 `paths.py` 必须先写** |
| `config/loader.py`:9-11 | `database` + `models.setting`（U11）+ `workspace`（U14） | loader 只能写完放着，真跑要等 U11/U14 |
| `config/schema.py`:373 | `providers.registry`（**U20**） | 要**借 U20 的 registry 提前写** |
| `backend/app.py`:176-180 | DB + config + 所有模块 | 最后写 |

所以正确顺序是 **S1→S8**（下文），而不是 U11→U14 的编号顺序。

### 0.3 主计划里有三处判据写错了，别照着验

| 计划原文 | 实际 |
|---|---|
| U11"9 张表" | **8 张**。实测上游 `data/countbot.db`：`agent_teams, cron_jobs, messages, personalities, sessions, settings, tasks, tool_conversations` |
| U13"`/api/system/health` 200" | 该路由属 `api/system.py`（U6x）。U13 能验的是 `backend/app.py:611` 的 **`/api/health`** |
| U14"workspace 生成 skills/ 与 AI_QUICK_REFERENCE.md" | 源目录 `workspace/skills/` 现在是空的、`AI_QUICK_REFERENCE.md` 还不存在（U122 才播种）。U14 只能验**幂等 + marker**，真播种延后到 U122 复验 |

---

## 1. 总表（打印出来贴在显示器旁）

| 阶段 | 文件 | 行数 | 上游参考 | 判据（一句话） | 时间 |
|---|---|---|---|---|---|
| S1-0 | 无（只跑命令） | — | `schema.py` | ③ 默认值 + 2 个坏值抛 `ValidationError` | 10min |
| S1a | `config/schema.py` ④ | 168-307 | 同名 | 19 个渠道类可实例化 | 3h |
| S1b | `config/schema.py` ⑤ | 310-389 | 同名 | 行数 389 + py_compile | 2h |
| S1c | `config/loader.py` | 145 | 同名 | 仅 py_compile | 2h |
| S1d | `config/__init__.py` | 1 | 同名 | 28 字节 | 5min |
| S2 | `utils/paths.py` | 92 | 同名 | 打印 5 个路径 | 1h |
| S3a | `models/*.py`（8 个 + `__init__`） | 20-72 | 同名 | `from backend.models import *` | 4h |
| S3b | `database.py` | 280 | 同名 | init_db→8 表 + CRUD | 3h |
| S4 | `utils/datetime_utils.py` `network.py` `runtime_env.py` `logger.py` | 15/47/62/126 | 同名 | 日志落 `data/logs/EaseBot_*.log`；`EASEBOT_PORT` 生效 | 3h |
| S5 | `modules/workspace/{__init__,manager,seeding}.py` | 10/351/76 | 同名 | marker 幂等、第二次复制 0 | 4h |
| S6 | `modules/providers/{__init__,registry}.py`（借 U20） | 1/263 | 同名 | `AppConfig()` 出 22 个 provider | 2h |
| S7 | `backend/app.py`（最小版）、`utils/file_dialog.py`、`utils/process_manager.py`、`start_dev.py`、`start_app.py` | 642/175/242/120/137 | 同名 | `python start_dev.py` + `/api/health` | 6h |
| S8 | 证据 + 观察卡 + HANDOFF | — | — | 5 个 `runs/uXX/` 齐 | 2h |

---

## 2. 全程通用规矩（每段都适用）

1. **一个文件写完立刻 `py_compile`**，不要攒着：
   ```powershell
   cd D:\AI\Agent\EaseBot
   .\.venv\Scripts\python.exe -m py_compile backend\modules\config\schema.py
   ```
2. **行数对齐**：`(Get-Content 文件 -Encoding utf8).Count` 要等于上游同文件行数。行数不对 = 空行/括号/缩进有问题，先修再加下一段。
   ⚠️ **本机是 PowerShell 5.1，`Get-Content` 默认按 GBK(ANSI) 解码**。中文注释的 UTF-8 文件会被解成乱码，甚至把换行字节吃掉导致行数偏小（本文档 577 行，不带 `-Encoding utf8` 数出来是 448）。**所有数行数/查字符串的命令都必须带 `-Encoding utf8`**。
3. **只改品牌**，逐条对照 §3.1 例外清单：`CountBot→EaseBot`、`countbot→easebot`、`COUNTBOT→EASEBOT`、`小C→小E`、qwen 默认值、version 1.00。
4. **不抄整文件**：以上游为"参考行号"，自己敲；卡住就看上游对应行。
5. **编码 UTF-8 无 BOM**。PowerShell 5.1 的 `-Encoding utf8` 会带 BOM，用编辑器或 `Set-Content -Encoding utf8NoBOM`（PS7）。
6. **`import` 失败先判断是不是"依赖还没写"**，别急着改代码——本阶段大量"正常失败"（见各段⚠️）。
7. **证据**：每段的命令输出重定向到 `runs/uXX/xxx.txt`，不要只截图。

---

## 3. S1｜补完 U10（约 1 天）

### S1-0｜先跑分段③语义判据（3 分钟，**今天就能做**）

> 2026-11-17 20:36 已代跑过一次，输出在 `runs/u10/segment3-check.txt`（4/4 PASS）。要自己复跑就照下面三条命令；跑完按 `runs/eval/` 的规矩复判。

judge 只验了"抄对"，没验"跑对"。三条命令，结果贴 `runs/u10/segment3-check.txt`：

```powershell
.\.venv\Scripts\python.exe -c "from backend.modules.config.schema import SecurityConfig,AgentConfig; print(SecurityConfig().model_dump()); print(AgentConfig().model_dump())"
# 期望：command_timeout=180 / subagent_timeout=1200 / max_output_length=10000 / restrict_to_workspace=False
#       / dangerous_commands_blocked=True / command_whitelist_enabled=False / audit_log_enabled=True
#       AgentConfig: tool_timeout_seconds=60

.\.venv\Scripts\python.exe -c "from backend.modules.config.schema import SecurityConfig; SecurityConfig(command_timeout=5)"
# 期望：ValidationError，loc 含 ('security' 不用管) 'command_timeout'，提示 greater_than_equal

.\.venv\Scripts\python.exe -c "from backend.modules.config.schema import AgentConfig; AgentConfig(tool_timeout_seconds=1)"
# 期望：ValidationError，loc 含 'tool_timeout_seconds'
```

跑完按 `runs/eval/` 的规矩**复判一次**（同一 judge、同一 rubric，只判 `schema.py:134-165` + 即将写的 ④）：

```powershell
# 先改 runs\eval\current-scope.txt：Unit=U10 / Range=134-165 / ExpectLines=165
pwsh -NoProfile -File runs\eval\daily-judge.ps1 -DryRun    # 看任务包，不花钱
pwsh -NoProfile -File runs\eval\daily-judge.ps1            # 真跑；FAIL 不进下一段
```

> ⚠️ `daily-judge.ps1:62-63` 数行数用的是 `Get-Content`（无 `-Encoding utf8`），PS 5.1 下遇中文可能少算行数 → 误报 `PREMISE_MISMATCH`。跑之前先用带 `-Encoding utf8` 的命令核一遍 `ExpectLines`。

### S1a｜`schema.py` 分段④：渠道家族 `168-307`（19 个类）

**为什么这一段最长却最快：** 9 个渠道是同一个模式复制 9 次——每个渠道两个类：

```python
class XxxAccountConfig(ChannelAccountConfig):
    """<渠道>机器人配置"""
    <本渠道独有字段>

class XxxConfig(XxxAccountConfig):
    """<渠道>渠道配置"""
    accounts: Dict[str, XxxAccountConfig] = Field(default_factory=dict)
```

先写 `168-183` 的公共基类 `ChannelAccountConfig`（6 个字段：`enabled/display_name/account_id/allow_from/routing_mode/external_coding_profile`），再按表逐个套模板。

| 渠道 | 行段 | 独有字段 |
|---|---|---|
| Telegram | 185-195 | `token`、`proxy: Optional[str]` |
| Discord | 198-207 | `token` |
| QQ | 210-222 | `app_id`、`secret`、`markdown_enabled=True`、`group_markdown_enabled=True` |
| DingTalk | 225-235 | `client_id`、`client_secret` |
| Feishu | 238-248 | `app_id`、`app_secret` |
| Weibo | 251-264 | `app_id`、`app_secret`、**重复声明 `account_id`**、`token_endpoint`、`ws_endpoint` |
| WeCom | 267-278 | `bot_id`、`secret`、`websocket_url` |
| WeChat | 281-294 | `base_url`、`cdn_base_url`、`token`、`login_bot_id`、`login_user_id` |
| Xiaozhi | 297-307 | `endpoint`、`enable_conversation=False` |

**三个坑：**
- 第 177 行 `routing_mode` 的描述里有 `通过 CountBot 主 AI` → 改 `EaseBot`（这是本段唯一的品牌点）。
- 微博在子类里**又写了一遍 `account_id`**（覆盖父类默认值），上游如此，保留，别"优化"掉。
- 类之间空 **2 行**、字段之间空 **1 行**，照上游；行数 307 是硬指标。

**判据：**
```powershell
(Get-Content backend\modules\config\schema.py -Encoding utf8).Count          # 应为 307
.\.venv\Scripts\python.exe -c "from backend.modules.config.schema import ChannelsConfig; c=ChannelsConfig(); print(c.weibo.token_endpoint, c.wechat.login_bot_id=='', c.xiaozhi.enable_conversation, len(c.telegram.accounts))"
# 期望：http://open-im.api.weibo.com/open/auth/ws_token True False 0
```
证据 → `runs/u10/segment4-check.txt`。

### S1b｜`schema.py` 分段⑤：MCP + 汇总 `310-389`

顺序：`McpServerConfig`(310-327) → `McpRegistryConfig`(330-333) → `McpConfig`(336-339) → `ChannelsConfig`(342-352) → `AppConfig`(355-389)。

**要点：**
- `transport: Optional[Literal["stdio","streamable_http","sse"]] = None`；`include_tools: List[str] = Field(default_factory=lambda: ["*"])`（**lambda**，不能直接写 `["*"]`）。
- `ChannelsConfig` 是 9 个渠道字段的汇总，顺序照上游（telegram→discord→qq→wechat→dingtalk→feishu→weibo→wecom→xiaozhi），**注意 wechat 在 qq 后面**，不是字母序。
- `AppConfig.__init__`（369-389）是唯一有逻辑的地方：
  ```python
  super().__init__(**data)
  from backend.modules.providers.registry import get_provider_ids, get_provider_metadata   # TEMP(U10)：S6 才有
  for provider_id in get_provider_ids():
      if provider_id not in self.providers:
          metadata = get_provider_metadata(provider_id)
          if provider_id == "zhipu":
              self.providers[provider_id] = ProviderConfig(api_key="", api_base="https://open.bigmodel.cn/api/paas/v4", enabled=True)
          else:
              self.providers[provider_id] = ProviderConfig(api_base=metadata.default_api_base if metadata else None, enabled=True)
  ```
  那段 `zhipu` 特判是上游写死的，保留（哪怕我们默认 provider 是 qwen）。

**判据：**
```powershell
(Get-Content backend\modules\config\schema.py -Encoding utf8).Count            # 389
.\.venv\Scripts\python.exe -m py_compile backend\modules\config\schema.py
.\.venv\Scripts\python.exe -c "from backend.modules.config.schema import McpConfig; c=McpConfig(); print(c.enabled, c.registry.servers, c.registry.version)"
# 期望：False [] 1
```
⚠️ **不要现在跑 `AppConfig()`** —— registry 还没有，报 `ModuleNotFoundError: backend.modules.providers.registry` 是**预期**的，S6 才补这条判据。

证据 → `runs/u10/segment5-check.txt`。

### S1c｜`loader.py`（145 行）

**它干什么（大白话）：** 数据库里 `settings` 表是"扁平 key-value"（`config.model.provider` = `"qwen"`），而内存里要的是嵌套对象 `config.model.provider`。loader 就是这两者之间的翻译官：读出来拼成 `AppConfig`，写回去拆成一行行 key。

顺序（照抄上游结构，别自创分层）：

| 段 | 行 | 内容 |
|---|---|---|
| imports | 3-11 | `json`、`loguru`、`sqlalchemy.select`、`AsyncSessionLocal`、`Setting`、`AppConfig` |
| `ConfigLoader.__init__` | 17-18 | 先建一个默认 `AppConfig()` |
| `load` | 20-67 | 查 `config.%` → 没有就 `save()` 并返回默认 → 有就拼 dict → 补 None 兜底 → `AppConfig(**dict)` → 工作空间回退 |
| `save` | 69-75 | `model_dump()` 递归写 settings |
| `save_config` | 77-101 | 规范化工作空间路径；保存失败回滚 `previous_config` |
| `_save_nested_dict` | 103-113 | 递归 + `session.merge`（不是 add，保证 upsert） |
| `_set_nested_value` | 115-123 | 按 `.` 拆 key 建嵌套 dict |
| `get` / `set` | 125-142 | 点号取/设值；`set` 后立刻 `save()` |
| 单例 | 145 | `config_loader = ConfigLoader()` |

**四个坑：**
- `load()` 里 `value is None and "api_key" in key_path` 才转 `""`；`api_keys`→`[]`、`model`→`None` 是在 `43-51` 行对 providers 单独补的，两处都要写。
- `load()` 的 workspace 回退块（55-64）在**没有 settings 时不会执行**（直接 return 了）——上游如此，保留。
- `get()`/`set()` 是 `async def` 但内部没有 `await`（上游历史遗留），1:1 保留，别改成同步。
- 文件顶部 3 个 import 现在都会让 import 失败（`database`/`Setting` 还没写），**只验 py_compile**。

**判据：**
```powershell
(Get-Content backend\modules\config\loader.py -Encoding utf8).Count            # 145
.\.venv\Scripts\python.exe -m py_compile backend\modules\config\loader.py
```
证据 → `runs/u10/loader-compile.txt`。

### S1d｜`config/__init__.py`

一行：`"""Configuration module"""`，文件 28 字节（含结尾换行）。
```powershell
(Get-Item backend\modules\config\__init__.py).Length           # 28
```

**S1 收口：** `schema.py` 389 行 + `loader.py` 145 行 + `__init__.py` 28 字节，`py_compile` 三个全过；S1-0 的③判据已过。此时 U10 只剩"`AppConfig()` 真跑"一条（S6 补），**先跑一次 judge 再开 S2**（`current-scope.txt` 改 `Range=168-389`、`ExpectLines=389`），FAIL 不进下一段。

---

## 4. S2｜`utils/paths.py`（92 行）——第一个能真跑的文件

**为什么它插在 U11 前面：** 它是全项目的"路标"。`data/` 在哪、`workspace/` 在哪、日志写哪，全靠它算；`database.py`、`logger.py`、`seeding.py` 都 `from backend.utils.paths import ...`。它不 import 任何项目内文件，所以能第一个独立跑通。

**结构：**
- `get_runtime_root()`：开发态 = `Path(__file__).parent.parent.parent`（`backend/utils/paths.py` 往上三级 = 项目根）；冻结态 = exe 所在目录，macOS 特殊处理。
- `get_application_root()`：资源根（`frontend/dist`、`resources`、内置 `workspace`）；冻结态优先 `sys._MEIPASS`。
- `get_data_dir()` / `get_workspace_dir()` / `get_config_dir()`：各自 `mkdir(parents=True, exist_ok=True)`。
- 5 个模块级常量：`APPLICATION_ROOT / RUNTIME_ROOT / DATA_DIR / WORKSPACE_DIR / CONFIG_DIR`（**import 即建目录**，这是副作用，别奇怪为什么一 import 就多了文件夹）。
- `__main__` 自测块：打印 5 个路径。品牌点：`print("CountBot 路径配置")` → `EaseBot`。

**判据：**
```powershell
(Get-Content backend\utils\paths.py -Encoding utf8).Count                      # 92
.\.venv\Scripts\python.exe -m backend.utils.paths
# 期望 RUNTIME_ROOT = D:\AI\Agent\EaseBot
#      DATA_DIR     = D:\AI\Agent\EaseBot\data
#      WORKSPACE_DIR= D:\AI\Agent\EaseBot\workspace
#      CONFIG_DIR   = D:\AI\Agent\EaseBot\config
```
证据 → `runs/u12/paths-check.txt`。

---

## 5. S3｜U11 ORM 模型与数据库（2 天）

### S3a｜8 个模型 + `__init__.py`

**先写谁：** `setting` → `session` → `message` → `task` → `cron_job` → `personality` → `agent_team` → `tool_conversation` → `__init__.py`。
`message` 有外键指向 `sessions` 且和 `session` 是双向 relationship，所以 `session` 必须在前（Python 里用 `TYPE_CHECKING` + 字符串前向引用，运行时不会真的循环 import）。

| 文件 | 行 | 表名 | 关键点 |
|---|---|---|---|
| `setting.py` | 20 | settings | `key` 是主键（不是自增 id）；`datetime.utcnow` 是**裸时间**（其它表用带时区的 `utc_now()`），上游混用，保留 |
| `session.py` | 65 | sessions | 模块内定义 `utc_now()`；`messages` relationship `cascade="all, delete-orphan"`；`Index("idx_sessions_updated","updated_at")`；一堆 `Mapped[Optional[int]] = mapped_column(nullable=True)` **不写类型**（SQLAlchemy 2.0 会从注解推断成 Integer，可以） |
| `message.py` | 36 | messages | `ForeignKey("sessions.id")`；复合索引 `(session_id, created_at)`；`from __future__ import annotations` |
| `task.py` | 31 | tasks | `outcome_projection`（可空，v1 投影） |
| `cron_job.py` | 55 | cron_jobs | `Index(..., sqlite_where=enabled.is_(True))` 是 SQLite **局部索引**，类体内能直接引用 `enabled`；`__table_args__` 是两个 Index 的元组 |
| `personality.py` | 43 | personalities | `traits` 用 `JSON` 列（存 list）；`to_dict()` |
| `agent_team.py` | 72 | agent_teams | `agents` JSON 列 `default=list`；`to_dict()` |
| `tool_conversation.py` | 45 | tool_conversations | **老式 `Column(...)` 写法**（不是 `Mapped[]`），上游风格不统一，保留；`to_dict()` 里 `from backend.modules.tools.outcome_projection import ...` 属 U3x，**现在调用必失败**，属预期 |
| `__init__.py` | 12 | — | 8 个 re-export + `__all__`（注意 `__all__` 的排列和 import 顺序不同，照抄） |

**判据：**
```powershell
Get-ChildItem backend\models\*.py | ForEach-Object { "{0} {1}" -f (Get-Content $_ -Encoding utf8).Count, $_.Name }
# 期望：20 setting.py / 65 session.py / 36 message.py / 31 task.py / 55 cron_job.py / 43 personality.py / 72 agent_team.py / 45 tool_conversation.py / 12 __init__.py
```
（`database.py` 没写完前 `from backend.models import *` 会失败，因为 `Base` 还没定义——正常。）

### S3b｜`database.py`（280 行）

**它干什么：** 建引擎、建会话工厂、建表、给旧库补列。

结构 8 块，按顺序写：

| 块 | 行 | 内容 |
|---|---|---|
| imports | 3-13 | `dataclass`、`Path`、`Tuple`、`loguru`、`create_engine/inspect`、async 三件套、`DeclarativeBase`、**`from backend.utils.paths import DATA_DIR`** |
| 路径常量 | 16-18 | `DATABASE_PATH = DATA_DIR / "countbot.db"` → **改 `easebot.db`**；`DATABASE_URL`（aiosqlite）/`SYNC_DATABASE_URL` |
| `Base` | 21-24 | `class Base(DeclarativeBase)` |
| 迁移 dataclass ×2 | 27-41 | `CompatibilityColumnMigration(name, ddl)`、`CompatibilityTableMigration(table_name, columns)`，`frozen=True` |
| 迁移清单 | 43-126 | 5 张表的 12 条 ALTER 定义（sessions 9 条、agent_teams 2、messages 1、cron_jobs 1、tool_conversations 1、tasks 1）。**这是"旧库升级"契约，新库上是空操作，但不能省** |
| 引擎/工厂 | 129-167 | async engine + sync engine + `AsyncSessionLocal` + `SessionLocal`。⚠️ **上游把会话工厂写了两遍**（144-154 与 157-167 完全重复），1:1 保留，别去重 |
| 取会话 | 170-181 | `get_db()` 生成器 + `get_db_session_factory()`（Cron 等要多会话的地方用） |
| 迁移执行 | 184-212 | `inspect` 拿现有列 → 缺的 `ALTER TABLE` → `logger.warning` |
| `init_db` | 215-225 | **函数内** import 8 个模型（避免循环依赖）→ `run_sync(Base.metadata.create_all)` → `run_sync(_apply_schema_compatibility_migrations)` → `await init_personalities()` |
| `init_personalities` | 228-280 | 表空才插 12 个内置性格；`icon_map`；整段 `try/except → rollback → pass`（依赖 `modules/agent/personalities.py`，U4x 才有，**现在静默跳过是正常的**） |

**三个坑：**
- `conn.run_sync(func)` 不能带括号，`_apply_schema_compatibility_migrations` 的第二个参数有默认值，所以直接传函数即可。
- `init_db` 里的 `from backend.models import ...` 是**故意**放函数内的；如果你提到文件顶部会循环 import（models → database.Base）。
- **表是 8 张**，不是 9 张。

**判据 A（建表）：**
```powershell
$code = @'
import asyncio, sqlite3
from backend.database import init_db
asyncio.run(init_db())
c = sqlite3.connect(r"D:\AI\Agent\EaseBot\data\easebot.db")
print(sorted(r[0] for r in c.execute("select name from sqlite_master where type='table'")))
'@
$code | .\.venv\Scripts\python.exe -
# 期望 8 个：agent_teams, cron_jobs, messages, personalities, sessions, settings, tasks, tool_conversations
```

**判据 B（CRUD）：**
```powershell
$code = @'
import asyncio
from sqlalchemy import select
from backend.database import init_db, AsyncSessionLocal
from backend.models import Session as ChatSession, Message

async def main():
    await init_db()
    async with AsyncSessionLocal() as s:
        s.add(ChatSession(id="smoke-1", name="冒烟"))
        await s.flush()
        s.add(Message(session_id="smoke-1", role="user", content="你好"))
        await s.commit()
        rows = (await s.execute(select(Message).where(Message.session_id == "smoke-1"))).scalars().all()
        print("messages:", len(rows), rows[0].content)
        await s.delete(await s.get(ChatSession, "smoke-1"))
        await s.commit()

asyncio.run(main())
'@
$code | .\.venv\Scripts\python.exe -
# 期望：messages: 1 你好   （删会话时 message 被 cascade 删掉，顺带验了 relationship）
```

**判据 C（列对齐）：** 抽 3 张表核列名
```powershell
$code = @'
import sqlite3
c = sqlite3.connect(r"D:\AI\Agent\EaseBot\data\easebot.db")
for t in ("sessions", "messages", "cron_jobs"):
    print(t, [r[1] for r in c.execute(f"PRAGMA table_info({t})")])
'@
$code | .\.venv\Scripts\python.exe -
```
证据 → `runs/u11/init-db.txt`、`runs/u11/crud.txt`、`runs/u11/schema-columns.txt`。

---

## 6. S4｜U12 剩余 4 个 utils（1 天）

### S4a｜`datetime_utils.py`（15 行）
`to_utc_iso(dt)`：None → None；naive 当 UTC 补 `tzinfo`，aware 转 UTC；`isoformat().replace("+00:00","Z")`。
判据：`to_utc_iso(None) is None`；`to_utc_iso(datetime(2026,1,1))` → `"2026-01-01T00:00:00Z"`。

### S4b｜`network.py`（47 行）
`get_local_ips()`：主路径 UDP `connect(("8.8.8.8",80))` 取 `getsockname()[0]`（**不真发包**），失败退 `getaddrinfo(hostname)` 并过滤 `127.0.0.1` 与 `169.254.*`。
判据：返回你本机局域网 IP 或空列表；不抛异常。

### S4c｜`runtime_env.py`（62 行）——**品牌重灾区**
- `COUNTBOT_HOST_ENV = "COUNTBOT_HOST"` → `"EASEBOT_HOST"`；`COUNTBOT_PORT_ENV` 同理（共 **8 处**，行 11、12、19、24、31、34、50、51）。
- 5 个函数：`resolve_bind_host` / `resolve_bind_port`（两种 ValueError：非整数、越界）/ `resolve_bind_address` / `apply_bind_env`（**写回 os.environ**，供子进程继承）/ `is_public_bind_host` / `get_local_client_host`（`0.0.0.0` 之类换成 `localhost`）。
- 常量：`DEFAULT_BIND_HOST="127.0.0.1"`、`DEFAULT_BIND_PORT=8000`、`PUBLIC_BIND_HOSTS`、`LOCAL_CLIENT_HOSTS`。

判据：
```powershell
.\.venv\Scripts\python.exe -c "from backend.utils.runtime_env import resolve_bind_address; print(resolve_bind_address())"   # ('127.0.0.1', 8000)
$env:EASEBOT_PORT='8123'; .\.venv\Scripts\python.exe -c "from backend.utils.runtime_env import resolve_bind_address; print(resolve_bind_address())"   # ('127.0.0.1', 8123)
$env:EASEBOT_PORT='99999'; .\.venv\Scripts\python.exe -c "from backend.utils.runtime_env import resolve_bind_address; resolve_bind_address()"   # ValueError: EASEBOT_PORT must be between 1 and 65535
Remove-Item Env:\EASEBOT_PORT
```

### S4d｜`logger.py`（126 行）
三块：
1. `SuppressNoisyAccessFilter`（39-66）：专门过滤 uvicorn access log 的**扫描噪音**——非本机的 401 全丢；404 只保留"已知应用路径"（`/`、`/favicon.ico`、`/login`、`/robots.txt` 与 `/api/ /assets/ /setup/ /ws/` 前缀）。uvicorn 的 access record `args` 是 5 元组，顺序 `(client_addr, method, full_path, http_version, status_code)`。
2. `build_uvicorn_log_config`（69-77）：`deepcopy` uvicorn 默认 `LOGGING_CONFIG`，往 `filters` 塞 `"()"` 指向本类，再挂到 `handlers.access.filters`。
3. `setup_logger`（80-126）：Windows 下把 `sys.stderr` 重新包成 UTF-8（`io.TextIOWrapper`，`errors="replace"`，`line_buffering=True`）→ `logger.remove()` → 3 个 sink：stderr（INFO+，带色）、`data/logs/CountBot_{time}.log`（DEBUG，0 点轮转，留 7 天，zip）、`data/logs/error_{time}.log`（ERROR，留 30 天）。

**品牌点（2 处）：** 日志文件名 `CountBot_` → `EaseBot_`（108 行）。

判据：
```powershell
.\.venv\Scripts\python.exe -c "from backend.utils.logger import setup_logger; setup_logger(); from loguru import logger; logger.info('smoke')"
Get-ChildItem data\logs                                     # 应出现 EaseBot_2026-11-17.log 与（若有 error）error_2026-11-17.log
Select-String data\logs\EaseBot_*.log -Pattern "日志系统初始化完成|smoke"
```
证据 → `runs/u12/env.txt`（三个 env 用例）、`runs/u12/logger.txt`。

---

## 7. S5｜U14 工作空间（1 天）

### S5a｜`manager.py`（351 行）
一个类 `WorkspaceManager` + 全局单例 `workspace_manager`（351 行）。

| 方法 | 行 | 作用 |
|---|---|---|
| `__init__` | 16-21 | `_workspace_path/_temp_dir/_info_cache/_cache_timestamp/_cache_ttl=30` |
| `workspace_path` / `temp_dir`（property） | 23-36 | **懒初始化**：第一次访问才建目录 |
| `check_skills_migration_needed` | 42-84 | 旧/新工作空间各数一遍含 `SKILL.md` 的目录，旧的比新的多就要迁移 |
| `prepare_workspace_path` | 86-93 | 校验+建目录，**不改运行态** |
| `activate_workspace_path` | 95-109 | 改运行态 + 清缓存 + 打日志 |
| `resolve_workspace_path_or_default` | 111-120 | 传了路径就试，失败回退默认；返回 `(Path, used_fallback)` |
| `set_workspace_path` | 122-125 | prepare + activate |
| `_get_default_workspace_path` | 132-165 | 开发态 `parent.parent.parent.parent`（**四级**，manager.py 比 paths.py 深一层）；`workspace/temp` |
| `get_temp_file` | 167-171 | 前缀 `countbot_` → **`easebot_`**（唯一品牌点） |
| `clean_temp_files` | 173-225 | 按 mtime 清，`clean_all` 无视时间；返回 `{success, cleaned_count, message}` |
| `get_workspace_info` | 227-347 | 30 s 缓存；`os.walk` 限深 10 层、跳过隐藏目录/`node_modules`/`__pycache__`/`dist` 等；>100 MB 文件不计；`format_size` |

**两个坑：**
- `get_workspace_path()` 在 **38-40 和 127-129 各定义一次**（上游重复），第二个覆盖第一个。保留，别删。
- `format_size` 里 `math.log(0, 1024)` 会炸，所以 `size_bytes == 0` 必须先返回 `"0 B"`。

### S5b｜`seeding.py`（76 行）
- `_copy_directory_contents(source, target)`：**只补目标缺的条目**，已存在就跳过。
- `seed_bundled_workspace_resources(workspace)`：源是 `APPLICATION_ROOT / "workspace"`；两件事——`skills/`（marker `.builtin_skills_seeded`）、`AI_QUICK_REFERENCE.md`（marker `.ai_quick_reference_seeded`）；返回 `{workspace, seeded_items, copied_entries}`。
- ⚠️ **上游行为：即使复制了 0 个条目，marker 也会写**（`43-48`/`61-66` 的 marker 写在 `if` 内、`copied` 之外）。所以 **S5 这次跑完会留下一个"已播种"的假标记**，等你 U122 真放了 skills，反而不会再复制 → 到时候删掉这两个 marker 再跑。

### S5c｜`__init__.py`（10 行）
re-export 3 个名字 + `__all__`。

**判据：**
```powershell
$code = @'
from pathlib import Path
from backend.modules.workspace import workspace_manager, seed_bundled_workspace_resources
p, fallback = workspace_manager.resolve_workspace_path_or_default("")
workspace_manager.activate_workspace_path(p)
print("path:", p, "fallback:", fallback)
print("seed1:", seed_bundled_workspace_resources(p))
print("seed2:", seed_bundled_workspace_resources(p))   # 第二次应 copied_entries=0 且 seeded_items=[]
print("info:", workspace_manager.get_workspace_info()["workspace"]["files"])
print("bad:", workspace_manager.resolve_workspace_path_or_default(r"Z:\不存在的盘\x"))
'@
$code | .\.venv\Scripts\python.exe -
```
期望：`path` = `D:\AI\Agent\EaseBot\workspace`；`seed1` 的 `seeded_items` 含 `skills`、`copied_entries` 为 0（源是空目录）；`seed2` 两项都空/0；`bad` 回退默认且 `fallback=True`。
**`AI_QUICK_REFERENCE.md` 这次不会生成**，属预期——记到 HANDOFF 当"U122 复验项"。
证据 → `runs/u14/seed.txt`、`runs/u14/manager.txt`。

---

## 8. S6｜借 U20 的 provider 注册表（2 小时）

**为什么必须提前：** `AppConfig.__init__` 一实例化就要 `get_provider_ids()`，而 `import backend.modules.providers.registry` 会先执行 `backend/modules/providers/__init__.py` —— 上游那个 `__init__` 又 import 了 `base/anthropic_provider/openai_provider/factory`（全是 U20 的大文件）。所以只需两个文件：

1. `backend/modules/providers/__init__.py`（**临时空壳**）
   ```python
   """LLM providers module - 流式优先设计"""

   # TEMP(U13): re-export 待 U20 写 base/factory/providers 后补全
   ```
   > U20 时把上游那 15 行替换回来。
2. `backend/modules/providers/registry.py`（263 行）：`ProviderMetadata` dataclass + `PROVIDER_REGISTRY`（22 条）+ 5 个函数（`get_provider_metadata`/`get_all_providers`/`get_provider_ids`/`find_provider_by_api_base`）。纯数据，无依赖。

**唯一例外（`docs/UPSTREAM.md` §3.1 第二条）：**
```python
"qwen": ProviderMetadata(
    id="qwen",
    name="Alibaba Cloud Bailian (阿里云百炼)",
    default_api_base="https://ws-f8qezn3uyeh67igg.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",  # 改
    default_model="qwen-plus",                                                                        # 改
    env_key="DASHSCOPE_API_KEY",
    provider_group="recommended",
    thinking_control_tier="native",
),
```
（上游是 `https://dashscope.aliyuncs.com/compatible-mode/v1` + `qwen3.5-plus`。不改这条，首启就会拿工作空间 key 去打公共域名 → 401。）

**判据（= 补跑 U10 的 `AppConfig()` 判据）：**
```powershell
$code = @'
from backend.modules.config.schema import AppConfig
c = AppConfig()
print("providers:", len(c.providers))
print("qwen:", c.providers["qwen"].api_base, "|", c.providers["qwen"].api_key == "")
print("model:", c.model.provider, c.model.model)
print("persona:", c.persona.ai_name)
'@
$code | .\.venv\Scripts\python.exe -
# 期望：providers: 22；qwen: https://ws-...compatible-mode/v1 | True；model: qwen qwen-plus；persona: 小E
```
证据 → `runs/u10/appconfig-check.txt`（这条同时把 U10 的最后一条判据补齐）。

---

## 9. S7｜U13 应用装配与启动脚本（2 天）

### S7a｜`backend/app.py` 最小版（先 200 行左右，终态 642）

**规则：只写"能起来 + 能查健康"的骨架，其余全部用 `# TEMP(U13): U62 补` 占位。** 文件头加 `# TEMP(U13)`。

**保留（照上游原行号写）：**

| 上游行 | 内容 | 改动 |
|---|---|---|
| 1-17 | docstring、`asyncio/contextlib/Path`、`FastAPI/HTTPException`、`CORSMiddleware`、`StaticFiles`、`logger`、`setup_logger`、`resolve_bind_host`、`get_db_session_factory`、`APP_VERSION`、模块级 `setup_logger()` | 无 |
| 151-155 | `@asynccontextmanager` + `async def lifespan(app)` + `from backend.database import init_db` + `from backend.modules.config.loader import config_loader` | 无 |
| 174-180 | `logger.info(...)` / `app.state.background_tasks = []` / `await init_db()` / `logger.info("Database initialized")` / `await config_loader.load()` / `config = config_loader.config` | 174 行 `Starting CountBot backend...` → `EaseBot` |
| 405 | `yield` | 无 |
| 411 | `logger.info("Backend shutdown complete")` | 无 |
| 414-422 | `app = FastAPI(...)` | 415/416 `CountBot` → `EaseBot` |
| 425 | `app.state.bind_host = resolve_bind_host()` | 无 |
| 446-452 | CORS 中间件 | 无 |
| 611-613 | `@app.get("/api/health")` → `{"status":"ok","version":APP_VERSION}` | 无 |
| 617-620 | `from backend.utils.paths import APPLICATION_ROOT` + `frontend_dist` + `if frontend_dist.exists():` | 无 |
| 642 | `app.mount("/", StaticFiles(...), name="static")` | 无 |

**最小 lifespan 里额外加一行**（U62 会被 `_create_shared_components` 的结果覆盖）：
```python
    app.state.shared = {}   # TEMP(U13): U62 由 _create_shared_components 填充
```

**延后（写成注释块，别写代码）：** `_create_shared_components`(20-148)、lifespan 156-172 的 imports 与 182-410 的渠道/队列/Cron/心跳/OSS/atexit、`get_tool_registry`/`get_shared_provider`(428-444)、`RemoteAuthMiddleware`(455-461)、15 个 router(464-494)、`/ws/chat`(497-608)、`/login` 与 `/setup/{secret}` 两条 SPA 回退(630-640，依赖 auth)。

**三个坑：**
- `frontend_dist` 不存在时**整段跳过**（连 `/login` 也没有），所以现在 `http://127.0.0.1:8000/` 是 404 —— 正常。
- 静态挂载 `app.mount("/")` 必须最后写，否则会吃掉 `/api/health`。
- `setup_logger()` 在模块级执行：一 import 就建 `data/logs/`，这是预期副作用。

### S7b｜`utils/file_dialog.py`（175 行）
两个函数：`select_directory(title="选择工作空间目录")` 五级降级——tkinter → Windows `win32com.shell.SHBrowseForFolder` → macOS `osascript` → Linux `zenity/kdialog` → 放弃返回 None；`is_desktop_environment()` 判断有无 GUI（win/mac 直接 True，Linux 看 `DISPLAY`/`WAYLAND_DISPLAY`）。
整段被一个大 `try/except` 包住，任何异常都降级成 `None` + 日志。
判据：`python -c "from backend.utils.file_dialog import select_directory, is_desktop_environment; print(is_desktop_environment())"` → `True`。
⚠️ 真弹窗别在自动化里跑（会卡住等用户点）。

### S7c｜`utils/process_manager.py`（242 行）
`ProcessManager`：PID 文件 `data/.CountBot.pid` → **`.EaseBot.pid`**（16 行）；`cleanup_orphaned_processes`（清主进程 + 飞书 worker 子进程）；`_is_process_running` / `_terminate_process(timeout=2)`（先 terminate 再 kill）；`write_pid_file` / `remove_pid_file`。`SignalHandler`：SIGINT/SIGTERM → 清理 → `sys.exit`。模块级 `cleanup_all_processes()` / `setup_graceful_shutdown()`。
品牌点 2 处：16 行 PID 文件名、53 行日志 `Found existing CountBot process`。
判据：`python -c "from backend.utils.process_manager import setup_graceful_shutdown; print(setup_graceful_shutdown())"` 不报错（注意它可能注册信号处理器，别在长驻进程里随便调）。

### S7d｜`start_dev.py`（120）与 `start_app.py`（137）
两个都是"读环境变量定 host/port → 打印 Local/Network 地址 → uvicorn.run"。差异：

| | `start_dev.py` | `start_app.py` |
|---|---|---|
| 模式 | `reload=True`，`reload_dirs=["backend"]`，`log_level="debug"` | `reload=False`，`log_level="info"` |
| Windows | `run_kwargs["loop"] = "none"`（否则 reload 用 SelectorEventLoop，`create_subprocess_shell` 不可用） | 无 |
| 浏览器 | 不打开 | `open_browser_delayed(url, 15.0)` 守护线程 |
| 优雅关闭 | 无 | `setup_graceful_shutdown()` + `process_manager.remove_pid_file()` |
| 品牌 | 文件头 docstring、60 行启动语、83/87 行 `COUNTBOT_HOST` 提示 | 3、87、109 行同理 |

判据（**这是 U13 的主判据**）：
```powershell
# 终端 1
.\.venv\Scripts\python.exe start_dev.py
# 期望日志：Local: http://localhost:8000 / 数据库/配置初始化完成 / Application startup complete

# 终端 2
Invoke-RestMethod http://127.0.0.1:8000/api/health
# 期望：status ok / version 1.00

# 再验端口覆盖
$env:EASEBOT_PORT='8123'; .\.venv\Scripts\python.exe start_dev.py   # Local: http://localhost:8123
```
证据 → `runs/u13/health.json`、`runs/u13/startup.log`。

### S7e｜启动 trace 观察卡（计划要求）
记三样到 `runs/u13/harness.md`：
1. 启动耗时（从执行到 `Application startup complete` 的秒数）；
2. `data/` 下新生成了什么（`easebot.db` 大小、`logs/` 文件数、`settings` 表行数）；
3. `/api/health` 返回体，和 `data/logs/EaseBot_*.log` 前 10 行。

---

## 10. S8｜收口（半天）

### 10.1 每单元观察卡 `runs/uXX/harness.md`（四段式：场景/观测/对照/结论）

| 单元 | 建议观测（10-20 分钟就能做） |
|---|---|
| U11 | `settings` 表首次 `save()` 后有多少行？`providers.*.api_key` 存的是 `""` 还是 `null`？删库重启 vs 不删重启，行为差在哪 |
| U12 | `EASEBOT_PORT` 覆盖链（默认 8000 ← 环境变量）；日志 0 点轮转的文件名格式；`data/logs` 与 `data/` 的关系 |
| U13 | 启动 trace（§S7e）；没有 `frontend/dist` 时 `/` 的 404 与 `/api/health` 的 200 并存 |
| U14 | marker 幂等：连跑两次 `seed_*` 的 `copied_entries`；把 workspace 指到只读盘会怎样（回退 + warning） |

### 10.2 证据清单（缺一条都不算收口）
```
runs/u10/segment4-check.txt  segment5-check.txt  loader-compile.txt  appconfig-check.txt  harness.md
runs/u11/init-db.txt  crud.txt  schema-columns.txt  harness.md
runs/u12/paths-check.txt  env.txt  logger.txt  harness.md
runs/u13/health.json  startup.log  harness.md
runs/u14/seed.txt  manager.txt  harness.md
```

### 10.3 收尾动作
0. **每个单元收口跑一次 judge**（`runs/eval/` 的规矩：FAIL 不进下一单元）：改 `current-scope.txt` 的 `Unit/File/Upstream/Range/ExpectLines` → `daily-judge.ps1 -DryRun` → 真跑 → 判定记进 `runs/eval/`。U11、U12、U13、U14 各一次，最后一次范围可合并成"文件清单"。
1. `HANDOFF.md` §1：U10 改"已完成（`AppConfig()` 判据于 S6 补跑）"；U11/U12/U13/U14 逐条写状态。
2. `NOTES.md` 追加 4 行（一行/单元，格式照旧）。
3. 记两条遗留：`/api/system/health` 属 U6x（U13 不验）；U14 的 `AI_QUICK_REFERENCE.md` 播种在 U122 复验（记得先删两个 marker）。
4. **阶段 1 不做 H 实验**：H01 在 U23 收口（计划 §5.2）。阶段 1 只交 5 张观察卡；别为了"凑 H"硬做。

---

## 11. 一句话复盘（做完回头看）

- 顺序被依赖逼着改了：**paths → 模型/DB → utils → workspace → registry → app**。
- 本阶段真正"能跑起来"的时刻是 **S7 的 `python start_dev.py`**，前面全是给它铺路。
- 三处"计划与代码不一致"（8 张表、`/api/health`、U14 播种）已经在本文件 §0.3 定案，按代码为准。
- 品牌点集中在 9 个文件（共 24 处）：`paths.py`(1)、`logger.py`(1)、`runtime_env.py`(8)、`database.py`(1)、`app.py`(3)、`manager.py`(1)、`process_manager.py`(2)、`start_dev.py`(4)、`start_app.py`(3)。