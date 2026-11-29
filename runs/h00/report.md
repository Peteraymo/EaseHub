# H00｜Trace 解剖：一条 Agent 任务到底留下了什么

- **前置单元 / 日期：** U01 完成（U10 进行中）；2026-11-17
- **问题：** 上游 CLI 的一条 trace 到底记了任务级什么、步骤级什么；EaseBot 要补哪些字段，缺了会导致哪种问题定位不了。
- **固定输入：** `countbot\data\cli_traces\20261110-180138-cli-9959\`（`meta.json`、`messages.json`）；对照 `20261109-160649-cli-bce0\`
- **操作：** 读 `countbot\scripts\cli_chat.py:52-77`（Tracer 类）、`:181-193`（事件转发）、`:196-221`（一轮时间线）、`:224-256`（dry_run / one_shot 分支）；用 PowerShell 统计 messages 尺寸与技能条目数；结构与字段逐项对表。
- **观测字段：** trace 目录结构、meta 键、事件种类、messages 条数与字符数、时间线可得性。

## 1. 这次 trace 实际留下了什么

| 项 | 实际值 |
|---|---|
| 目录内容 | 只有 `meta.json`(382B) + `messages.json`(8165B)；**没有 `events.jsonl`** |
| `meta.json` 键 | `session_id`、`started_at`、`provider=zhipu`、`model=glm-5`、`mode=dry_run`、`tools`（11 个名字） |
| `messages.json` | 2 条：`system` 4252 字符 + `user` 73 字符；**只有开局快照，不是逐轮** |
| 技能注入 | system 里有「可用技能（Skills）」段，13 条 `- name: description`（只给目录，不给全文） |
| 动态信息位置 | 「当前时间 / 用户称呼 / 输出语言」放在 **user** 消息尾部，不在 system |
| 时间线 | **画不出来**：没有 `turn_start → first_token → turn_end` 任何事件 |
| 两条 trace 对比 | 两条都是 `mode=dry_run`，工具清单同样 11 项 → 本仓库没有一条"真跑"的 trace 可解剖 |

没有 `events.jsonl` 不是意外，是代码路径决定的：`cli_chat.py:232-243` 的 dry_run 分支只做 `dump_messages()` + `finish()` 就 `return`，全程不产生任何 `tracer.event()`；只有 `run_turn()`（`:196-221`）才会写 `turn_start/first_token/turn_end`，工具事件由 `make_event_handler`（`:181-193`）转发。**所以 dry_run 的 trace 只能证明"上下文长什么样"，不能证明"任务怎么跑"。**

## 2. 字段对表（任务级 / 步骤级 × 有 / 无 / 该补）

### 任务级（meta.json）

| 字段 | 现状 | 缺了会怎样 |
|---|---|---|
| `trace_id` | 无，只有 `session_id` | 一个会话里跑了多个任务时，分不清"哪一次"；子 Agent 无从挂靠 |
| `ended_at` | 只有 `started_at` | 算不出总耗时；进程被杀 vs 正常结束无法区分 |
| `final_status` | 无（`mode` 是运行模式，不是结果） | 正常结束 / 报错 / 取消 / 预算耗尽，四者混为一谈 |
| `total_tokens`、`total_cost` | 无 | 成本拆解（手册 §6.4）没有起点，域 11 整块无数据 |
| `prompt_version` / `policy_version` | 无，只有 `model` 名字 | 改了提示词/人格后无法解释"为什么这次变差" |
| `tools` | dry_run 有；**真实路径为 `null`**（见缺陷 1） | 工具集/权限变化无法回溯，事故复盘对不上工具面 |
| `final_eval` | 无 | 两次运行只能靠人眼看，无法做回归比较（域 10） |

### 步骤级（`events.jsonl`，本次为空）

| 字段 | 现状 | 缺了会怎样 |
|---|---|---|
| `step_id` / `parent_step_id` | 无 | 无法回答"第几步开始偏"；子 Agent 与主线无法归因 |
| `step_type`（plan/tool/observe/summarize/eval） | 无（只有 turn 粒度） | 分不清是"想错了"还是"工具返回看不懂" |
| `tool_args` / `tool_result_summary` | 事件里有 `tool_call` 的 payload（完整参数），无结果摘要、无 outcome | 工具失败做不了五段归因（手册 §6.6） |
| 单步 `tokens` / `latency` | 只有整轮 `total_ms`、`first_token_ms` | 成本只能到"这一轮贵"，到不了"哪一步贵" |
| `state_before` / `state_after` | 无 | 断点续跑、重复副作用都无从判断（域 3） |
| `context_refs` | 无；`messages.json` 只有开局快照 | 无法回答"这一轮模型到底看见了什么"，压缩/裁剪不可复盘（域 2） |
| `edge_reason` | 无 | 分支/路由选择不可解释（域 6） |
| `risk_level` / `retry` | 无 | 越权调用、重试率统计不出来（域 5） |
| `finish_reason` | 无 | "正常停"与"被 max_tokens 截断"分不清 |

**合计 16 个字段缺失**，远超 H00 判据要求的 5 个；其中 `context_refs`、`state_before/after`、`tool_result_summary` 是"缺了就真的查不下去"的三项。

## 3. 顺带发现的三个缺陷（不是缺字段，是记错了/没记全）

1. **真实运行的 `meta.tools` 恒为 `null`。** `:254` 写 `finish(mode="one_shot", tools=tracer.meta.get("tools"))`，但非 dry_run 路径从未给 `meta["tools"]` 赋值（`:229` 只 update 了 provider/model），`:282` 的 repl 分支连这个参数都没传。→ 工具清单只在 dry_run 存在，恰好在最需要它的真实运行里丢失。
2. **`messages.json` 只存开局。** `:248` 在进入 REPL 前 dump 一次，之后每轮不再落盘。多轮对话里，能看到的永远是第一轮的上下文。
3. **提示词与工具清单不同步，且失败是静默的。** system 里写着「复杂或耗时任务优先用 `spawn` 创建子代理」，但 `meta.tools` 的 11 项里没有 `spawn`。上游 `tools/setup.py:130-136` 注册 `SpawnTool` 是包在 `try/except` 里的，失败只 `logger.error` 不致命。→ 模型被指示去用一个没挂上的工具，而系统不会为此报错；这属于工具契约（域 4）+ 静默降级（域 12）的组合问题。

## 4. 做对了的两处（值得 EaseBot 照抄）

- **动态内容不进 system。** 时间、称呼、语言都放在 user 尾部 → system 前缀稳定，prompt cache 才有意义（手册 C4）。
- **技能只注入目录。** system 里是 13 条 `name: description`，不是 13 篇全文；要正文再 `read_file`（手册 X7 的"三级加载"）。13 个技能只花了 system 4252 字符里的一段。

## 5. 结论（能口述的三句）

1. 上游 trace 是"**上下文快照 + 少量整轮事件**"，不是步骤级 trace：它回答得了"模型看见了什么"，回答不了"模型一步步做了什么"。
2. 缺的三类字段各有明确代价：没有 `context_refs` 无法复盘裁剪，没有 `state_before/after` 无法复盘恢复，没有 `tool_result_summary` 无法复盘工具失败。
3. EaseBot 的 trace v0 必须在**任务级加 4 个字段**（trace_id / ended_at / final_status / usage）、**步骤级立 9 个字段**，且不新开产品文件——落在 U12 的日志与 U113 的 `scripts/cli_chat.py`，`runs/` 里只做观测。

## 6. 反例 / 边界

- 两条 trace 都是 dry_run，**不能**用来算 TTFT、token、成本；H00 只解剖结构，性能留给 H01。
- 字符数不是 token 数：`system=4252 字符` 只能说"约 1.5—2.5k token"（中文约 1 字≈1—2 token），未测就不写死。
- 本次解剖对象是上游 `d5cb8cb` 的 `scripts/cli_chat.py`；EaseBot 写到 U113 时若上游该文件变动，行号要重新对表。

## 7. 面试题（40 秒）

> 「一个 Agent Trace 里到底要记录什么？」
>
> 我会分两层答。任务级记六样：trace_id、目标、模型与提示词版本、开始结束时间、最终状态、总 token/成本——它回答"这次任务成没成、贵不贵"。步骤级按七类对象展开：目标、计划、上下文引用、工具参数与结果摘要、状态前后、成本、评估——它回答"哪一步开始偏"。两层之外还要一条纪律：trace 只记摘要不记原文，密钥一律脱敏。我解剖过一条上游 CLI trace，它只有上下文快照和整轮三个事件，缺 step_id 和 tool_result_summary，所以能解释"模型看见了什么"，不能解释"工具为什么失败"——这就是 EaseBot 要补的地方。