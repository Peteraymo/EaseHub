# EaseBot trace schema v0

> 产出：H00（2026-11-17）｜状态：**v0 草案，只在 `runs/` 生效**
> 约束：不新开产品文件、不改上游结构。v0 先当"记什么"的合同，落地位置见 §5。
> 依据：上游 `scripts/cli_chat.py:52-77,181-243` 的实际字段 + 手册 §6.1/§6.3。

## 1. 文件布局

```
data/traces/<YYYYMMDD-HHMMSS>-<trace_id 前 8 位>/
  meta.json        # 任务级，一次任务一份，结束时重写
  events.jsonl     # 步骤级，追加写，一行一个事件
  messages.json    # 上下文快照；v0 起每次进入新一轮前覆盖写
```

与上游的差异只有两条：**目录名带 `trace_id`**（上游是 `session_id[:8]`，一个会话多任务会混）、**`messages.json` 每轮覆盖**（上游只存开局）。

## 2. 任务级字段（`meta.json`）

| 字段 | 类型 | 谁写 | 说明 |
|---|---|---|---|
| `trace_id` | str(uuid4) | 建 trace 时 | 一次任务一个；子 Agent 复用父 trace_id，另带 `agent_id` |
| `session_id` | str | 建 trace 时 | 会话维度，可跨多个 trace |
| `user_goal` | str | 首条 user 消息 | 原始目标，**不压缩、不改写** |
| `normalized_goal` | str | 规划后 | 归一化目标，用于漂移比对（域 12） |
| `provider` / `model` / `model_version` | str | 启动时 | 模型版本缺失写 `unknown`，不猜 |
| `prompt_version` | str | 启动时 | 提示词/人格文件的版本号或 mtime |
| `policy_version` | str | 启动时 | 权限/预算策略版本 |
| `started_at` / `ended_at` | ISO8601 | 建 trace / 结束时 | `ended_at` 缺失即视为异常退出 |
| `final_status` | enum | 结束时 | `success` / `failed` / `cancelled` / `budget_exhausted` / `crash` |
| `total_tokens` / `total_cost` | int / float | 结束时 | 由步骤级累加，不另算 |
| `tools` | list[str] | 启动时 | **真实运行必须写**（上游此处恒为 null，见 H00 缺陷 1） |
| `final_eval` | obj? | 结束时 | 有评测才写，没有就缺省，不填假值 |

## 3. 步骤级字段（`events.jsonl`）

每行固定骨架：

```json
{"ts": 1763412070.412,
  "trace_id": "9f2c...", "step_id": 7, "parent_step_id": 3,
  "kind": "tool_call", "agent_id": "main",
  "step_type": "tool",
  "fields": { ... }}
```

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `ts` | float | 是 | 事件时刻；同一 turn 内按它排时间线 |
| `trace_id` | str | 是 | 与 meta 对齐 |
| `step_id` | int | 是 | 单调递增；工具调用与观察共用一个计数 |
| `parent_step_id` | int? | 否 | 子 Agent / 子节点挂靠 |
| `kind` | str | 是 | 见 §4 |
| `agent_id` | str | 是 | `main` 或子 Agent id |
| `step_type` | enum | 是 | `plan` / `tool` / `observe` / `summarize` / `eval` |
| `current_goal` | str? | 否 | 该步服务的目标；漂移检测靠它 |
| `context_refs` | list[str]? | 否 | 该轮注入的上下文来源（文件名/检索 chunk id/技能名） |
| `tool_name` | str? | 否 | 仅 tool 事件 |
| `tool_args` | obj? | 否 | **摘要化**，长值截断到 200 字符并标 `"…truncated"` |
| `tool_result_summary` | obj? | 否 | 只存 `state/error_category/retryable/side_effect_state/duration_ms`，不存原文 |
| `state_before` / `state_after` | obj? | 否 | 只存变更字段的 JSON Patch，不存整份 state |
| `latency_ms` | int? | 否 | 该步耗时 |
| `tokens` | obj? | 否 | `{prompt, completion, cached}` |
| `risk_level` | enum? | 否 | `low` / `medium` / `high` |
| `eval_result` | obj? | 否 | 该步或该轮的判定 |
| `edge_reason` | str? | 否 | 图/分支为什么走这条边 |

**脱敏铁律：** `tool_args`、`tool_result_summary`、`context_refs` 里出现 `api_key|password|token|secret|authorization` 的键，值一律写 `***`；判断在写入前做，不靠事后清日志。

## 4. 事件种类（`kind`）

| kind | 何时 | 关键字段 |
|---|---|---|
| `turn_start` | 一轮开始 | `message`（原文，仅此处允许） |
| `first_token` | 首个 chunk | `latency_ms` |
| `reasoning` | 思考片段（若开） | `chars` |
| `tool_call` | 模型要调工具 | `tool_name`、`tool_args`、`step_id` |
| `tool_progress` | 长任务中途 | `tool_name`、`progress` |
| `tool_result` | 工具返回 | `tool_result_summary`、`latency_ms`、`side_effect_state` |
| `context_trim` | 裁剪/压缩发生 | `dropped_turns`、`kept_pairs`、`tokens_before/after` |
| `budget` | 触发 60/80/95% 闸门 | `gate`、`used`、`limit` |
| `eval` | 判定 | `eval_result` |
| `turn_end` | 一轮结束 | `chunks`、`total_ms`、`first_token_ms`、`finish_reason` |
| `error` | 异常 | `error_category`（八类之一）、`retryable` |

上游已有 3 个（`turn_start` / `first_token` / `turn_end`）+ 工具转发事件；**新增 8 个**。`finish_reason` 是新增里的关键项——上游分不清"正常停"和"被截断"。

## 5. 落地位置与时机（不新增产品文件）

| 内容 | 落在哪 | 哪个单元 |
|---|---|---|
| trace 目录/字段骨架、脱敏函数 | `backend/modules/utils/`（日志/路径单元同批） | U12 |
| `context_trim` / `budget` / `eval` 事件 | `agent/loop.py`、`agent/context.py` | U43 / U44 |
| `tool_result_summary`、`error_category` | `tools/execution.py` 的 outcome 投影 | U30 |
| CLI 侧 Tracer 补 `trace_id`/`tools`/`messages` 每轮覆盖 | `scripts/cli_chat.py` | U113 |
| schema v0 本身 | 就放在 `runs/h00/`，**不进产品树** | — |

## 6. 已知不做（v0 明确划掉，防止越写越大）

- 不做可视化面板；需要时 `runs/` 里写临时脚本读 jsonl。
- 不做 trace 采样/上报（没有远端）。
- 不做 `state_before/after` 的全量快照，只做 patch。
- 不把 `messages.json` 当 trace 主管道，它只是旁证。

## 7. 验收（v0 何时算立住）

1. 任一真实运行后，`meta.json` 的 `trace_id/ended_at/final_status/total_tokens/tools` 五项**非空**。
2. `events.jsonl` 里一条 turn 至少有 `turn_start → (tool_call → tool_result)* → turn_end`，`step_id` 连续。
3. 人为触发一次裁剪，能看到 `context_trim`；触发一次预算，能看到 `budget`。
4. 全文搜 `sk-`、`api_key=`，0 命中。