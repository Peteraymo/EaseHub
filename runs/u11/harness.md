# U11 harness 观察

- **场景（固定输入）**
  ```powershell
  .\.venv\Scripts\python.exe -c "import asyncio; from backend.database import init_db; asyncio.run(init_db())"
  ```
  然后 CRUD 冒烟：建 `sessions('smoke-1')` → 插 1 条 `messages` → 删会话 → 查剩余消息。

- **观测（数字）**
  | 项 | 值 |
  |---|---|
  | 建表数 | 8（`agent_teams, cron_jobs, messages, personalities, sessions, settings, tasks, tool_conversations`） |
  | 列数 vs 上游 `countbot.db` | 8/8 完全一致（16/6/3/10/13/22/12/12） |
  | `data/easebot.db` 大小 | 110592 B |
  | CRUD | `messages: 1 你好` → 删会话后 `after cascade: 0` ✅ |
  | `settings` 行数 | **0** |
  | `personalities` 行数 | **0** |

- **对照（做了什么 / 坏在哪）**
  - 不删库重复 `init_db()` → 不报错、表不重建（`create_all` 幂等）。
  - `settings=0` 的原因：`ConfigLoader.load()` 还没跑（它要 `AppConfig()`，而 `AppConfig()` 要 S6 的 `providers.registry`）→ 首次 `save()` 才会写入几百行 `config.*`。
  - `personalities=0` 的原因：`init_personalities()` 里 `from backend.modules.agent.personalities import PERSONALITY_PRESETS`（U4x 才有）抛 ImportError，被整段 `try/except → rollback → pass` 吞掉 → **静默跳过，符合预期**。

- **结论（机制 → 证据）**
  1. 表结构由 `Base.metadata` 在 `init_db()` 一次生成，8 张表就是 8 个模型类的映射，没有隐藏表。
  2. 只有 `sessions ↔ messages` 是真外键 + `cascade="all, delete-orphan"`；证据是 `after cascade: 0`。
  3. 上游把"播种失败"设计成静默：没有 personalities 表数据时，UI 只是少几个预设，不会启动失败 —— 代价是**出问题时不报警**（这条要记住，U4x 收口时必须复验 personalities 变成 12 行）。

- **没看懂 / 下次**
  - `settings` 表在 `save()` 之后到底写多少行、`api_key` 是 `""` 还是 `null` → 留到 S6 跑通 `AppConfig()` 后补测。
  - 兼容迁移 `_apply_schema_compatibility_migrations` 在新库上是空操作，没验到"旧库补列"那条路 → 想验就手工建一张缺列的 sessions 表再跑 `init_db()`。