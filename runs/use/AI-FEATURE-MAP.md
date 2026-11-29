# AI 能力地图（使用线总册）

> 2026-11-18 建立。起因：`runs/use/README.md` 只写了"委派/评审/托管"三样，而且把 MCP、技能、RAG、子代理都推到"产品能跑起来之后"；可你问的这些能力（MCP / skill / AGENTS.md / 子代理 / harness·context·prompt / ReAct / RAG / 自己写工具调用）**大半今天就能练**，不用等 U50。
>
> 这本册子只干一件事：**把"用 AI 干活"拆成 9 个能验收的模块，每个模块挂到一个本来就要做的单元上，不额外占时间。**
>
> 配套：机制原理看 [`Harness工程实践手册.md`](../../Harness工程实践手册.md)；单元拆解看 [`EaseBot全量开发计划.md`](../../EaseBot全量开发计划.md) §6；流水记 [`log.md`](log.md)。

---

## 0. 先看全局：一次对话里到底有谁在干活

```
你打一行字
   │
   ▼
harness（本会话 = 桌面 Agent；EaseBot 里 = backend/modules/agent/*）
   │
   ├─ 规则        AGENTS.md（常驻，每轮都在）              ← 模块 G
   ├─ 技能目录    skills 摘要（常驻）；正文按需 read_file  ← 模块 F
   ├─ 上下文      system（稳定前缀）+ 动态 user + 历史 + 工具结果 ← 模块 D
   ├─ 工具        JSON Schema 声明 → 模型吐 tool_calls → 应用校验执行 → 回填 ← 模块 B
   ├─ 循环        ReAct：想 → 做 → 看 → 再想                ← 模块 C
   ├─ 分活        subagent（独立上下文）/ workflow（多节点） ← 模块 E
   ├─ 外部        MCP（外部工具）/ RAG（外部知识）           ← 模块 H / I
   └─ 证据        trace / 日志 / outcome（没有它，前面全不可信）← Harness 域 9
```

**一句话分工：** 模型只负责"下一步说什么"；上面 9 格全是 harness 在管。你学会"用 AI"，本质是学会**调这 9 格**，而不是学会打字。

### 0.1 这本册子的三条纪律

1. **不额外占时间。** 每个模块的练习都挂在某个单元的收尾上（§3 排课表），做完顺手写 3 行进 `log.md`。
2. **没有证据 = 没学会。** 每个练习都有"判据 + 证据路径"，证据放 `runs/use/evidence/`，一行命令输出也算。
3. **讲不清 = 没学会。** 每章末尾的"闭卷三问"答不出，就回去重做，别往下翻。
4. **AI 不静默使用你还没学过的东西。** 子代理、workflow、MCP 这些能力，必须先在对应模块讲过、你点头，AI 才能用；能用你能自己复核的方式（读文件、跑命令）替代时，优先替代。**2026-11-18 违规一次：** 冷启动实测时我直接用子代理验证触发，事前没讲 —— 记在 `log.md`。

### 0.2 你的起点（按 `DailyRecord/` 校准，不按我以为）

| 你已经能讲清的 | 出处 | 本册怎么处理 |
|---|---|---|
| RAG 全链路、embedding/BM25/rerank/评估 | 2026-11-14、2026-11-15 | 模块 I 只补"在 EaseBot 里怎么验"，不重复原理 |
| prompt / system prompt / token / 上下文窗口 | 2026-10-24 | 模块 D 直接进"测量与预算" |
| function calling 往返、多步循环 | 2026-11-14 | 模块 B 直接进"手搓一次往返" |
| harness engineering = 围绕模型的控制机制 | 2026-10-24、2026-11-05 | 模块 A 只做 10 分钟对齐 |
| **还没上手过的** | MCP（记录里仅 3 次提及）、子代理（3 次）、skill 编写（6 次但没写过第 3 个）、AGENTS.md 的生效机制 | 模块 E/F/G/H 从"最小可运行"开始 |

### 0.3 怎么"指挥"我（四件套，所有模块通用）

每次派活，把下面四行写全；缺一行，产出就会漂。

```
目标：一句话，动词开头（审 X / 写 Y / 拆 Z / 量 W）
材料：只读这些路径或行号（不允许自己扩大范围）
产出：格式 + 长度 + 写到哪个文件
验收：我拿什么复核（命令/数字/行号）
禁止：不要改产品代码 / 不要先给我结论只要证据 / 不要读我的旧判断
```

**三种最值钱的说法**（比"帮我看看"强一个数量级）：

- "**先问我三个问题再动手**" —— 逼它暴露假设，省一轮返工。
- "**只给证据，不给结论**" —— 用在评审/判分，防止它顺着你说话。
- "**给我两种做法和各自代价，我来选**" —— 用在取舍，符合本项目"AI 不做决定"的铁律。

---

## 1. 总表：9 个模块 × 什么时候能练

| # | 模块 | 一句话 | 最早可练 | 主要产品落点 | 练习产物 |
|---|---|---|---|---|---|
| A | 模型与 harness | 模型不记事，全靠外面这圈 | **现在** | `agent/loop.py`、`agent/context.py` | `evidence/A-harness-map.md` |
| B | 工具调用（自己写） | 声明 schema → 模型点菜 → 应用做菜 | **现在**（离线）；U31 起接真 | `tools/base.py:9`、`registry.py:171/296/545` | `drills/tool_contract.py` |
| C | ReAct 循环 | 一圈：想→做→看→再想，直到停 | 现在可读；U44 写 | `agent/loop.py:202/279-430/881` | `drills/mini_react.py` |
| D | prompt / context 工程 | 这一轮到底喂什么、占多少预算 | **现在**（测量）；U43 | `agent/prompts.py`、`context.py:93/499`、`scripts/prompt_breakdown.py` | `evidence/D-budget.md` |
| E | 子代理 | 分活给隔离上下文的自己 | **先 10 分钟入门**，再 U11 练 | `agent/subagent.py:127`、`tools/spawn.py:20` | `log.md` 一条 |
| F | 技能（skill） | 可复用的"做法文档"，按需读 | **现在**（写第 3 个） | `agent/skills.py:318/630`、`workspace/skills/*` | `skills/unit-coach/SKILL.md` |
| G | AGENTS.md | 常驻规则，每轮都在 | **现在** | 本仓库 `AGENTS.md`；产品侧 `workspace/*` | 改版 + 冷启动验证 |
| H | MCP | 外部工具的通用插座 | 现在可写最小 server；U70 接产品 | `mcp/client.py:411/175`、`config/schema.py:310` | `drills/mini_mcp_*.py` |
| I | RAG | 外部知识的取用与验收 | 现在（离线评测）；U50—U54 | `rag/*`、`wiki/tool.py:392-681`、`rag-bench/` | `evidence/I-rag-gate.md` |

---

## 2. 九个模块

### 模块 A｜模型与 harness：先分清谁是谁

**① 它解决什么**
模型是一个**无状态函数**：给一串 token，续写下一段 token。它不记事、不执行、不知道时间。让人产生"AI 在帮我干活"的错觉的，是外面那圈 harness：拼上下文、发请求、解析工具调用、执行、回填、判断停不停、记录。

**没有它会怎样：** 你会把"模型答错了"当成模型笨，于是反复改 prompt；实际上 80% 的错在 harness：没给它要用的资料、工具描述写得含糊、工具结果没回填、历史被裁坏、终止条件写错。

**② 产品落点（EaseBot 要 1:1 写出来的那套）**
- 循环：`backend/modules/agent/loop.py:202`（`process_message`）
- 上下文：`agent/context.py:93`（`build_system_prompt`）、`:499`（`build_messages`）、`:613`（动态 user 段）
- 工具：`tools/registry.py:296`（`get_definitions`，每轮都发给模型）、`:545`（`execute`）
- 观测：`ws/events.py`、`ws/streaming.py`、`scripts/cli_chat.py`

**③ 你手上怎么用（本会话就是一套 harness）**
你能看到的四个旋钮：**给什么材料**（@文件、只读范围）、**允许什么动作**（工具：读/写/搜/跑命令/起子代理）、**什么时候停**（我判断完成，或你说停）、**留什么证据**（写到哪个文件）。

**④ 练习 A1（10 分钟，现在）**
列出这次对话里"不是你打进去的字"的五项来源，各写一句"谁维护、什么时候变"：`AGENTS.md`、技能目录、`HANDOFF.md`、工具 schema、历史消息。然后回答：`AGENTS.md:12` 那条"把用户当 AI 小白"为什么每次会话都生效？
- 判据：能指出它是**文件**（每次会话被读进上下文），不是模型记忆。
- 证据：`runs/use/evidence/A-harness-map.md`（5 行）。
- 闭卷三问：模型为什么记不住昨天？谁决定"这次要不要调工具"？trace 里没记的东西，事后还能查吗？

---

### 模块 B｜自己写工具调用：这是"动手"的唯一出口

**① 它解决什么**
模型不能碰你的磁盘和网络，它只会输出一段结构化文本：`调谁、传什么`。真正执行的是应用。所以一次工具调用是**两次交接**：应用把 schema 交给模型（声明能干什么），模型把参数交回应用（点菜），应用校验后执行，再把结果塞回消息列表（上菜），模型才继续。

**没有它会怎样：** 你以为模型"会查数据库"，其实它只会编。所有真实动作都必须有人先把工具注册进去。

**② 产品落点**
- `tools/base.py:9`（`Tool` 抽象基类：`name/description/parameters/execute`）、`:89`（`validate_params`，三层校验之一）
- `tools/registry.py:171`（`register`）、`:296`（`get_definitions`）、`:378`（`execute_outcome`）、`:545`（`execute`）
- `tools/setup.py:10`（`register_all_tools`，逐个 `tools.register(...)`，`:64` 起）
- 远端工具同一套壳：`mcp/client.py:175`（`MCPToolWrapper(Tool)`）——**MCP 工具在你这儿就是普通工具**，这点想通，模块 H 就通了。

**③ 协议长什么样（背下来）**
```text
assistant.tool_calls = [{ id: "call_1", type: "function",
                          function: { name: "echo", arguments: "{\"text\":\"hi\"}" } }]
   ↓ 应用执行
tool = [{ role: "tool", tool_call_id: "call_1", content: "hi" }]
```
三个硬约束：`arguments` 是**字符串**（JSON 序列化过的，不是对象）；`tool_call_id` 必须**一一对应**；一轮多个调用要全部回填，缺一个模型会重试或卡住。

**④ 练习 B1（40 分钟，现在，完全离线）**
不调模型，手写 `runs/use/drills/tool_contract.py`：
1. 给 `echo` 写 JSON Schema：`required: ["text"]`、`additionalProperties: false`、`text: string`。
2. 写 `validate(params) -> list[str]`，覆盖三条拒绝：缺必填、类型错、多传字段。
3. 手工构造上面那段 `tool_calls` 消息，再构造回填的 `tool` 消息，打印最终 `messages`（用 `json.dumps(ensure_ascii=False, indent=2)`）。
- 判据：三条拒绝各打一行且带字段名；`tool_call_id` 对齐；`arguments` 是字符串。
- 证据：`runs/use/evidence/B-tool-contract.txt`（运行输出）。
- 卡住看：`tools/base.py:89-201`（实际项目的校验递归），只读 30 行。

**⑤ 练习 B2（U31/U32 收口时，接真）**
把 B1 的 `echo` 变成 EaseBot 的一个 `Tool` 子类，在 `setup.py` 加一行 `tools.register(...)`，跑 `get_definitions()` 看到它，再让模型真调一次。
- 判据：`definitions` 里出现该工具；模型调用后 `outcome` 有 `error_category` 字段；未知工具/坏参数两条路径各一条输出。

**⑥ 三个坑 + 一句面试话**
- 坑 1：`additionalProperties` 漏写 → 模型塞进来的脏字段一路进业务。
- 坑 2：把工具写成"万能函数"（一个 `do` 工具带 `action` 参数）→ 模型选不对，且 schema 无法校验。
- 坑 3：重试不安全——有副作用的工具（发消息、写库）失败后自动重试会重复执行；`tools/execution.py` 的 `RetrySafety` 就是为这个存在的。
- 面试一句话：**"模型只输出调谁传什么，控制和执行都在应用侧；所以工具契约的重点不是描述清楚，而是拒绝得清楚。"**

---

### 模块 C｜ReAct：循环到底在循环什么

**① 它解决什么**
多步任务一次调用做不完。ReAct = Reason（想下一步）→ Act（调工具）→ Observe（看结果）→ 再想。它不是模型的新能力，是 harness 的**编排方式**：每一圈都是一次全新的模型请求，只不过把前面的消息和刚拿到的工具结果一起塞进去。

**没有它会怎样：** 你会在一个 prompt 里写"请先查 A 再查 B"，然后指望模型一次输出全部——它对世界的观察只能来自你给的文字。ReAct 把"看"变成了真实的工具返回。

**② 产品落点（`agent/loop.py`，940 行）**
| 行 | 在干什么 | 你要看懂的 |
|---|---|---|
| `202` | `process_message` 入口 | 一次用户消息如何变成多圈 |
| `288-306` | 每圈重新取 `get_definitions()`、开 buffer、调 `chat_stream` | 工具 schema **每圈都发**，这就是成本来源 |
| `279-430` | 循环体 + 工具批次 | `tool_calls_buffer` 如何攒、如何执行 |
| `759-780` | 终止判定 | 四类终止：正常、预算、取消、异常 |
| `881` | `execute_tool` | 单次执行与结果回填 |

**③ 练习 C1（20 分钟，现在，只读）**
读 `loop.py:279-430`，回答三问：谁决定继续还是停？工具结果以什么角色回填？同一个 `tool_call` 被重复给出时怎么处理？
- 判据：三问各一句，带行号。
- 证据：`evidence/C-react-read.md`（3 行）。

**④ 练习 C2（40 分钟，现在，离线）**
写 `runs/use/drills/mini_react.py`：假 provider（按脚本返回，不连网），第 1 圈返回一个 `echo` 的 tool_call，第 2 圈返回最终文本。自己写循环、自己回填 `tool` 消息、自己判停。
- 判据：打印 `iteration=1 tool=echo` / `iteration=2 finish=stop`，且第 2 圈的 messages 里能看到第 1 圈的工具结果。
- 证据：`evidence/C-mini-react.txt`。
- 这一份就是 U44 的骨架；U44 时把它扩成真 provider + 预算 + 去重。

**⑤ 三个坑 + 一句面试话**
- 坑 1：忘了回填 tool 消息 → 模型看不见结果，重复调同一个工具直到预算烧完。
- 坑 2：终止只有 `max_iterations` → 死循环烧钱；要三层（迭代上限 / 预算 / 无进展检测）。
- 坑 3：取消只在开头检查 → 长工具执行中取消无效；每个 `await` 前都要查 token。
- 面试一句话：**"ReAct 的价值不在'想'，在'看'——它把模型对世界的假设换成工具的真实返回，代价是每圈一次完整请求。"**

---

### 模块 D｜prompt 工程 vs 上下文工程

**① 它解决什么**
- **prompt 工程**：把"要它做什么"写清楚（任务、边界、输出格式、资料不足怎么办）。
- **上下文工程**：决定**这一轮**往窗口里放什么、放多少、什么顺序、什么不变。窗口有限、按 token 计费、模型对中间内容注意力衰减。

**没有它会怎样：** prompt 写得再漂亮，窗口塞满无关内容照样答错；而且你分不清是"没说清"还是"没给对"。

**② 产品落点（先纠正一个直觉）**
`agent/prompts.py`（154 行）**不是** system prompt——它是三个总结/压缩器的提示词常量（`:5` 对话转记忆、`:29` 递归总结、`:47` 短期上下文压缩、`:71` 增量刷新）。真 system prompt 在 `agent/context.py:93`，拼装顺序是：身份 → 渠道规则 → 已激活技能全文 → 技能摘要 → 激活团队 → `join("---")`。
**教训：文件名会骗人，读函数不读名字。**

**③ 已经量过的数字（2026-11-09，别再重测）**
- system prompt **4252 字符**，其中"可用技能（Skills）"**2722 字符 = 64%**，且只有元信息、不含 `SKILL.md` 正文；
- 11 个工具的 schema 合计 **9586 字符**，而 `loop.py:288` 每圈都重取、每圈都发；
- 动态上下文（时间/称呼/语言）只有 **78 字符**，故意放在首条 user 消息，理由写在 `context.py:613` 附近：**保护 prompt cache 的稳定前缀**。

**④ 练习 D1（20 分钟，现在）**
读 `scripts/prompt_breakdown.py`（94 行），回答：它测了哪三样？为什么"技能只放摘要、正文用 `read_file` 读"（提示：`context.py:126` 明写"技能是文档，不是工具"）？如果 14 个技能都放正文，system 会涨到多少量级？
- 判据：能说出"64% 的预算是摘要，不是正文"，并给出一个数量级估算。
- 证据：`evidence/D-budget.md`（数字 + 一句结论）。

**⑤ 练习 D2（U42/U43 收口时）**
在你的 EaseBot 上跑一遍 `python scripts/prompt_breakdown.py`，拿自己的数字对照上面的基线；再做 H02：连发两次请求，`system` 字节 diff 必须为 0，变化只出现在 user 段。
- 判据：diff=0；能指出裁剪发生在哪一段、有没有拆散 tool 对。

**⑥ 三个坑 + 一句面试话**
- 坑 1：把时间/随机数写进 system → 前缀缓存全失效，每轮按全价计费。
- 坑 2：历史裁剪按条数砍 → 把 `tool_calls` 和对应 `tool` 结果拆开，模型直接报错或幻觉。
- 坑 3：把"回答准确一点"当需求 → 不可验收；要写成"资料不足时输出『资料不足』并列出缺什么"。
- 面试一句话：**"prompt 决定它做什么，context 决定它凭什么做；前者靠改文字，后者靠预算和取舍。"**

---

### 模块 E｜子代理：隔离上下文 + 并行 + 结构化回传

**① 它解决什么**
主上下文是稀缺资源。让子代理去读 20 个文件，只回传 5 行结论，主窗口就不会被撑爆。另外它能并行、能独立复审（不给它你的结论，避免同源偏差）。

**为什么不是"多挂几个工具"：** 工具调用共享同一个上下文——子代理跑完的中间过程全留在主窗口里，越跑越贵、越跑越乱；子代理是**独立窗口**。

**② 产品落点**
- `agent/subagent.py:127`（`SubagentManager`）、`:187`（`create_task`）、`:254`（`_run_task`）、`:808`（`_build_subagent_prompt`）
- `tools/spawn.py:20`（`SpawnTool`）、`:125`（`execute`）——模型是通过一个**工具**去创建子代理的
- 回传：任务状态 + `outcome_projection`（结构化结果，而不是一段散文）
- `agent/workflow.py:64/370/433/594`：pipeline / graph / council 三种多 Agent 编排（U47）

**③ 你手上怎么用（本会话）**
两种：`subagent`（干净上下文，只给它任务包）和 `subagent_fork`（继承本次对话）。**评审/判分必须用前者**，否则它会继承你的结论，变成自我确认。
任务包四要素（§0.3）在这里最关键的是**禁止项**：不要改文件、不要给结论只要证据、不要读旧判断。

**③.5 入门（10 分钟，先看这个再谈用）**

- **它是什么：** 一个独立上下文里的"另一个你"，只看到你给它的一段话，看不到当前对话。
- **它不是什么：** 不是更强的模型，不是共享记忆的助手；不会因为你在这儿说过什么就知道什么。
- **它返回什么：** 最终那段文字（以及你要求它写的文件），不返回中间过程。
- **什么时候值得用：** ① 要它读很多文件、你只想要结论；② 要一个不带你偏见的第二意见；③ 几件互不依赖的活可以并行。
- **什么时候不该用：** 材料藏在当前对话里（它看不见）；任务需要来回澄清；你自己 10 分钟能做完。
- **你能怎么验收它：** 看回传里有没有具体数字/文件名/行号；有没有"盲点"一栏；有没有偷偷改产品代码。

**④ 练习 E1（30 分钟，先入门再做）**
挑一个已收口件（如 U11 的 8 张表对齐），用 `subagent` 派一次复核，任务包写全四件套 + 禁止项。
- 判据：回传里至少有 1 个具体数字/行号、1 条盲点；你据此**改了一次任务包**（写进 `log.md`）。
- 证据：`runs/use/log.md` 一行 + 回传摘要。
- 现成范本：`runs/eval/judge-rubric.md` 与 `u10-seg2-verdict.md`——那是第一次独立 judge 的完整记录，照着改任务包。

**⑤ 三个坑 + 一句面试话**
- 坑 1：任务包没写"不要什么" → 它顺手改了产品文件，或把你的结论抄回来。
- 坑 2：以为子代理看得到对话 → 看不到；该给的材料必须显式给（或改用 fork）。
- 坑 3：并发/深度不设上限 → 子代理再起子代理，成本和延迟一起失控（`SubagentManager` 的 `get_running_count` 就是闸）。
- 面试一句话：**"子代理不是更强的工具，是一个更干净的上下文；它的产出质量取决于任务包，而不是模型。"**

---

### 模块 F｜技能（skill）：按需加载的"做法文档"

**① 它解决什么**
有些知识不是"能力"（工具），也不是"规则"（AGENTS.md），而是**一套做法**：怎么做一次评审、怎么写一张观察卡。它体积大、用得少，全塞进 system 会挤爆预算。技能就是"目录常驻 + 正文按需读"。

**没有它会怎样：** 同样的流程每次重讲一遍；或者把所有流程塞进 system，挤掉真正重要的上下文。

**② 产品落点**
- `agent/skills.py:110`（`Skill`，解析 YAML frontmatter）、`:130`（`_parse_metadata`）、`:286`（`check_requirements`）、`:318`（`SkillsLoader`）、`:630`（`build_skills_summary`，只输出 `名称 | 标题: description`）、`:598`（`get_always_skills`，`always=true` 的进 system 全文）
- system 里的用法说明在 `context.py:120-132`：**"技能是文档，不是工具。需要时先用 `read_file` 读取对应 `SKILL.md`"**
- 内容资产：`workspace/skills/` 14 个（U122 复现），本机已有两个自用技能：`.agents/skills/easebot-study`、`dailyrecord-qa`

**③ 技能 vs 工具 vs AGENTS.md（一张表分清）**

| | 是什么 | 什么时候进上下文 | 谁来执行 |
|---|---|---|---|
| 工具 | 可调用的动作（有 schema） | 每轮（schema 常驻） | 应用 |
| 技能 | 做法文档（Markdown） | 目录常驻，正文按需读 | 模型照着做 |
| AGENTS.md | 常驻规则 | 每次会话开头 | 模型遵守 |

**④ 练习 F1（40 分钟，现在）**
写第三个技能 `runs/use/skills/unit-coach/SKILL.md`（先放草稿区，验收后再装到 `.agents/skills/`）：
- frontmatter：`name`、`description`（必须含触发词：单元 / 拆步 / 判据 / 坑）；
- 正文 ≤ 60 行，固定输出：**输入单元卡 → 拆成 3—5 步 → 每步判据 → 3 个坑 → 证据路径**；
- 加一节"什么时候不要用我"。
- 判据：新会话说"U12 怎么拆"，它先读 `HANDOFF.md`，再按该技能的格式输出；`description` 缺触发词即判失败。
- 证据：`evidence/F-skill-trigger.md`（触发截图/日志 + 一次失败对照）。

**⑤ 三个坑 + 一句面试话**
- 坑 0（本机实测，2026-11-18）：技能放在**会话根之外**的 `.agents/skills` 不会加载——本会话根是 `EaseBot` 时，`D:\AI\Agent\.agents\skills` 里的技能不可见；放进 `EaseBot\.agents\skills\` 后技能目录实时刷新。规则：**技能装在工作区根的 `.agents/skills/` 下**。
- 坑 1：写成散文 → 模型只能"参考"，不能"执行"；要写成步骤 + 判据。
- 坑 2：description 写成长段落 → 直接吃掉 system 预算（当前 64% 已经是技能摘要了）。
- 坑 3：没有"何时不用" → 技能被滥用在不匹配的任务上，输出看起来很对、其实跑偏。
- 面试一句话：**"技能解决的是'流程复用'：目录常驻保证它知道有这个能力，正文按需读保证不挤爆上下文。"**

---

### 模块 G｜AGENTS.md：常驻规则，而不是记忆

**① 它解决什么**
每个会话都要重新交代的规矩（先读哪个文件、讲解到什么深度、记录写哪、什么不许做），写一次，常驻生效。它和"记忆"的区别：**记忆是事实（做过什么、结论是什么），AGENTS.md 是规则（怎么做、不许怎么做）**。

**没有它会怎样：** 每次新会话都要重新教一遍；或者它按自己的默认习惯干活（写长代码、跳过判据、忘记录）。

**② 两种形态**
- 你手上：`D:\AI\Agent\AGENTS.md`（23 行）——规定先读四个文件、观察卡、讲解方式（把用户当 AI 小白）、DailyRecord 格式。
- 产品里没有同名文件，但有等价物：`memory/MEMORY.md`（长期事实）、`workspace/AI_QUICK_REFERENCE.md`（速查）、system prompt 的"身份/规则"段（`context.py:_get_identity:295`）。三者职责别混。

**③ 练习 G1（20 分钟，现在）**
把 `AGENTS.md` 改成两段式：**规则**（每条后面跟"怎么看它生效"）+ **验收**（一次冷启动检查清单）。删掉或改写一条无法验证的规则。
判据（冷启动测试）：清会话后问"今天做什么"，它是否先读 `HANDOFF.md` 并给三行复述（上次到哪 / 今天哪个单元 / 第一步）。
- 证据：`evidence/G-agents-coldstart.md`（改前/改后各一次对照）。
- 铁律：**规则要能被一次观察验证**；"要认真""要仔细"这类句子删掉。

**④ 三个坑 + 一句面试话**
- 已验证（2026-11-18）：工作区 `AGENTS.md` 每轮自动注入；清会话后只打「继续开发 EaseBot」，第一轮即按规则给出四行复述且未写代码（干净 subagent 实测，记录见 `HANDOFF.md` §5）。这也说明：**触发靠常驻文件，不靠模型想起某个技能**。
- 坑 1：规则越写越多 → 相互冲突、且挤占预算；超过 ~30 条就要拆到技能里。
- 坑 2：把项目事实（进度、决策）写进 AGENTS.md → 事实会过期，规则不会；事实放 `HANDOFF.md`。
- 坑 3：以为它一定遵守 → 规则是"提示"，不是"强制"；真要强制就写成脚本闸门（`runs/eval/daily-judge.ps1` 退出码 0/1/2 就是这个思路）。
- 面试一句话：**"AGENTS.md 是给模型的常驻契约；能用退出码验证的，就别只写在文档里。"**

---

### 模块 H｜MCP：外部工具的通用插座

**① 它解决什么**
每接一个外部系统（数据库、浏览器、公司 API）就写一个工具适配器，重复且不可复用。MCP 把"外部能力"标准化：一个 server 声明自己的 tools/resources/prompts，任何支持 MCP 的客户端都能发现并调用。传输三种：`stdio`（本地子进程，最常见）、`SSE`、`streamable_http`（远端）。

**没有它会怎样：** 每个集成都是一次性代码；也没法把别人写好的工具直接接进来。

**② 产品落点**
- `mcp/client.py:411`（`connect_mcp_server`）、`:652`（`McpClientManager`）、`:75`（`_infer_transport`）、`:85`（`_normalize_schema_for_openai`，**外部 schema 必须清洗成 OpenAI 能接受的形状**）
- `:175`（`MCPToolWrapper(Tool)`）、`:261`（资源包装）、`:329`（提示模板包装）——**发现即注册**：远端的工具在本地就是普通 `Tool`
- `config/schema.py:310`（`McpServerConfig`：`transport: stdio|streamable_http|sse`、`command`、`url`、`headers`、`include_tools`）、`:336`（`McpConfig` 全局开关）
- 运维手册：`docs/mcp-remote.md`（工具范围、超时、凭据边界）

**③ 练习 H1（40 分钟，现在，在你自己的终端跑）**
写 `runs/use/drills/mini_mcp_server.py`（约 20 行）+ `mini_mcp_client.py`：
- server：`MCPServer("mini")`，一个 `echo(text: str) -> str` 工具，`run_stdio_async()`；
- client：`StdioServerParameters(command=sys.executable, args=["...mini_mcp_server.py"])` → `stdio_client` → `ClientSession.initialize()` → `list_tools()` → `call_tool("echo", {"text": "hi"})`。
- 判据：打印工具名与返回；把 server 脚本改坏（抛异常）后，client 的报错**可读**（能归因到启动失败还是调用失败）。
- 证据：`evidence/H-mcp-stdio.txt`。
- **已知环境坑（必读）：** 在 DSH 沙箱里跑这个 client 会 `PermissionError: [WinError 5]`（子进程/命名管道被拒）——这和 `HANDOFF.md` 里"codex 不能进 DSH 沙箱"是同一个原因。**必须在你自己的 PowerShell 里跑**，不要让我替跑。已验证的 API：`mcp.server.mcpserver.MCPServer` + `@server.tool()`、`mcp.ClientSession` + `mcp.stdio_client` + `mcp.StdioServerParameters`（SDK 2.3.0）。

**④ 练习 H2（U70 收口时）**
把 H1 的 server 配进 EaseBot：`test_mcp_server` 通过 → 工具以 `mcp_<server>_<tool>` 出现 → 关掉 MCP 后工具从 registry 消失。
- 判据：断线重连成功；server down 时错误分类正确（`mcp/exceptions.py` + `error_handlers.py`）；工具范围 `include_tools` 生效。

**⑤ 三个坑 + 一句面试话**
- 坑 1：以为 header 支持环境变量替换 → 不支持，值是字面量（`docs/mcp-remote.md:54`）。
- 坑 2：`include_tools` 填空列表想"禁用全部" → 空列表=允许全部（`:63`）；想禁用就停掉 server。
- 坑 3：超时≠操作没发生（`:50`）；有副作用的调用重试前先查服务端状态。
- 面试一句话：**"MCP 是工具层的标准化协议，不是新能力；接进来之后仍然是 schema + 校验 + outcome 那一套。"**

---

### 模块 I｜RAG：把"查得准"变成可验收的数字

**① 它解决什么**
模型的知识截止、看不见私有数据、会编。RAG 在生成前先检索，把证据塞进上下文。你已经能讲清原理（2026-11-14/15 两个记录），这里只补**工程验收**：改动到底改善了哪一环。

**② 产品落点（一眼看懂分层）**
| 层 | 文件 | 你要能回答 |
|---|---|---|
| 切分 | `rag/chunker.py:52-227` | 标题栈怎么变 `heading_path`？代码围栏怎么不切坏？ |
| 关键词 | `rag/stores/bm25_store.py:57-66/134-160` | 标题加权（title×3/tags×2）为什么？ |
| 向量 | `rag/embeddings.py:58-70`、`stores/vector_store.py:55-129` | 换模型为什么要重建？dim 怎么锁？ |
| 融合 | `rag/retriever.py:23-43/57-82` | RRF `k=60` 解决什么？Dense 挂了怎么降级？ |
| 重排 | `rag/reranker.py:71-121` | bi-encoder 粗筛 + cross-encoder 精排的分工 |
| 编排 | `rag/service.py:171-248`、`wiki/tool.py:392/552/598/681` | search → retrieve+rerank → grader → generate 四段各管什么 |
| 评测 | `rag-bench/`（`l1_eval.py`、`questions.jsonl`、`report_layer_gates.py`） | Hit@k / MRR / 拒答率怎么算 |

**③ 练习 I1（30 分钟，现在，离线）**
用你已有的 all-in-rag 库，固定 10 个问题，只改 `top_k`（3 → 10），记录：命中数、无关块数、平均耗时。**只改一个变量。**
- 判据：能说出"多召回带来的是信息还是噪音"，用数字说话。
- 证据：`evidence/I-topk.md`（一张 2 列小表）。

**④ 练习 I2（U54 收口，H07）**
固定 20 题，跑三组：BM25 only / +vector / +rerank。记 Hit@5、MRR、拒答率；把失败样本按 **召回 / 排序 / 生成 / 该拒不拒** 四类归档。
- 判据：每组只改一个变量；每个失败样本有归类；能指出"这次改动通过的是哪一环"。
- 证据：`evidence/I-rag-gate.md` + `runs/h07/`。

**⑤ 三个坑 + 一句面试话**
- 坑 1：换了 embedding 模型却不重建索引 → 坐标系统不一致，召回全错（U52 判据里就有这条）。
- 坑 2：top_k 越大越好 → 稀释注意力 + 烧预算，还容易让模型抓错重点。
- 坑 3：没有引用就上线 → 用户无法核验，模型编造也看不出来。
- 面试一句话：**"RAG 的验收不是'感觉答得好'，是固定题集上 Hit/MRR/拒答率至少一项可解释地变化。"**

---

## 3. 排课：挂到现有单元上（不额外占时间）

| 阶段 | 单元 | 挂哪个模块 | 具体动作（收尾时做） | 证据 |
|---|---|---|---|---|
| 1 配置/DB | U10 | D1 | 读完 `prompt_breakdown.py`，写下 64% 那条结论 | `evidence/D-budget.md` |
| | U11 | E1 | 先做 10 分钟入门，再派 subagent 复核 8 张表（已做过一次，这次写任务包模板） | `log.md` |
| | U12 | B1 | 手搓 `tool_contract.py`（离线） | `evidence/B-tool-contract.txt` |
| | U13 | — | 后台 job 起服务（README 已有） | job 输出 |
| | U14 | — | workflow 跑 3 组幂等对照（README 已有） | 对照表 |
| 2 Provider | U20—U23 | D2 / H01 | 跑一次真调用，量 TTFT/字符数 | `runs/h01/` |
| 3 Tools | U31—U35 | B2 + C1 | 注册真工具；读循环终止 | `evidence/` |
| 4 Agent | U43 | D2 / H02 | system diff=0、动态段在 user | `runs/h02/` |
| | U44 | C2 | 把 mini_react 扩成真 provider + 预算 + 去重 | `drills/mini_react.py` |
| | U46/U47 | E（真跑） | 子代理并发上限、三种编排各一次 | `runs/h06/` |
| 5 RAG | U50—U54 | I | 固定题集，三组对照 | `runs/h07/` |
| 7 扩展 | U70—U73 | H2 | 接一个真 server；断线/超时/范围 | `runs/h09/` |
| 11 评测 | U112 | I2 | rag-bench 加深 | `runs/h11/` |
| 12 收口 | U122 | F1 / H10 | 技能触发与路由 | `runs/h10/` |
| 全程 | 每单元 | G | 规则是否被遵守（冷启动抽查） | `evidence/G-*` |

**每单元讲解的前 3 行，我会固定加一句：** "本单元对应模块 X，今天顺手做的那一步是 ……"——如果我没加，直接说"补上用法层"。

---

## 4. 进度清单（做完打勾，证据必须有）

- [ ] A 能不看资料画出"一次对话里谁在干活"（5 格以上）
- [ ] B1 三条拒绝路径各一行输出，`tool_call_id` 对齐
- [ ] B2 EaseBot 注册自定义工具，模型真调一次
- [ ] C1 能指出 `loop.py` 的四类终止
- [ ] C2 mini_react 跑通两圈，工具结果可见
- [ ] D1 能说出 4252/2722/9586 三个数字的含义
- [ ] D2 system 前缀 diff=0，动态段在 user
- [ ] E 子代理任务包四要素写全，并因盲点改过一次
- [ ] F 第三个技能能被触发词命中
- [ ] G AGENTS.md 改版后通过冷启动测试
- [ ] H1 最小 MCP server 通，错误可归因
- [ ] H2 产品里接 MCP，断线重连
- [ ] I1 只改 top_k 的对照表
- [ ] I2 固定题集三组对照 + 失败样本归类

---

## 5. 什么叫"学会了"（可验收，不靠感觉）

1. **同一样事第二次明显更快**，且质量不降（README §2 的原始标准）。
2. **能说清"这是哪一层的问题"**：上下文不够 / 工具描述不行 / 循环没停 / 检索不对 / 规则没生效。
3. **能给出一个别人能复核的判据**，而不是"看起来对了"。
4. **能把它写进技能或规则**，让下一次不用重讲。

四条里缺任何一条，回到对应模块补练习；缺两条以上，停下新单元，先补使用线。

---

## 6. 维护规则

- 新增一个能力（比如以后加"评测台账""成本路由"）：**只加一节**，保持六段格式（它解决什么 / 产品落点 / 你手上怎么用 / 练习 / 坑与面试话 / 证据）。
- 每完成一次练习：`log.md` 加一行（单元 | 干了什么 | 结论或盲点 + 下次怎么改），§4 打勾。
- 产品侧落点行号变了（上游换提交或重构）：只改本文行号，**不改 EaseBot 代码**。
- 与 `Harness工程实践手册.md` 冲突时：机制以手册为准，练习安排以本文为准。