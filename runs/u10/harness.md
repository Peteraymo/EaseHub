# U10 harness 观察

> 状态：**部分实测**（默认值/坏值已由 U10 分段②判据实测，见 `runs/u10/segment2-check.txt`）；优先级链与脱敏两项目前**未测**，原因见末行。
> 模板依据：手册 §2.1；本卡只写实际看到的东西。

- **场景（固定输入/命令）：**
  ```
  python -c "from backend.modules.config.schema import PersonaConfig, ModelConfig; print(PersonaConfig().model_dump()); print(ModelConfig().model_dump())"
  python -c "from backend.modules.config.schema import ModelConfig; ModelConfig(temperature=5)"
  python -c "from backend.modules.config.schema import HeartbeatConfig; HeartbeatConfig(idle_threshold_hours=0)"
  ```
- **观测：**
  - `PersonaConfig()` → `provider=qwen`、`model=qwen-plus`、`ai_name=Qwen`、`user_name=主人`、`personality=grumpy`、`max_history_messages=0`（不限）、`heartbeat` 是嵌套对象而非 dict。
  - `ModelConfig()` → `max_iterations=25`、`temperature=0.0`、`max_tokens=0`（0=不发送）、`thinking_enabled=True`；`api_mode` 传任何值都被 `normalize_api_mode` 归一成 `chat_completions`。
  - 坏值：`temperature=5`、`idle_threshold_hours=0`、`quiet_start=24`、`max_greets_per_day=6`、`max_history_messages=-2/501` → 全部 `ValidationError`，且 `loc=('字段名',)`，报错里带字段名。
- **对照（改了什么、坏在哪）：** 反事实——若 `Field(ge=0, le=2)`、`ge=1, le=24` 这些约束不存在，`temperature=5` 会一路通过配置层，直到 provider 发出请求才被服务端 400 拒；`max_iterations=0` 则会让循环一圈都不转、直接返回空。**错误从"启动前、指名到字段"推迟成"运行中、只看到 400"**，这就是配置层存在的理由。
- **结论（机制 → 证据，一句话）：** 配置 schema 是 harness 输入侧的第一道闸——它把"非法配置"变成启动期的 `ValidationError(loc=字段名)`，而不是运行期的 provider 报错；没有它，错误归因要多跳两层（服务端 → provider → 调用方）。
- **口径提醒（易记错）：** ~~`ai_name` 当前实测是 `Qwen`，既不是上游 `小C` 也不是已决的 `小E`；这是分段②的收尾项~~
  **2026-11-18 21:30 复测更正：** `schema.py:115` 与运行时 `PersonaConfig().ai_name` 均为 `小E`（`model_fields['ai_name'].default == '小E'`）。上面"实测 Qwen"作废——复现命令在 §场景第 1 条，重跑即可复核。教训：观察卡里的数字也要带复跑命令，否则过期后无法判断是"当时错"还是"后来改"。
- **没看懂 / 下次：**
  - **未测：优先级链**（默认值 < 配置文件 < DB < 环境变量，谁覆盖谁）。依赖 `loader.py`（U10 后段）+ `database.py`/`settings` 表（U11），U11 收口时补做，命令形如：改 `config/*.json` → 建库写一条 setting → 看 `ConfigLoader.load()` 取到哪个值。
  - **未测：脱敏快照**（`/api/settings` 返回的 api_key 是否掩码）。依赖 U65，届时补一条"trace/日志里搜 `sk-` 应 0 命中"。对应手册 P4（域 5）。
  - 观察卡不是新任务：以上三命令 3 分钟可跑完，别为它改产品结构。