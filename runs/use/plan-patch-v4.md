# 主计划 v4 补丁（使用线并入）

> **状态：已于 2026-11-18 应用（1335 → 1389 行）。** 实际执行用 `runs/use/apply-plan-v4.py --apply`（先备份到 `runs/use/plan-v3-backup.md`）；本文件保留作"手工补丁"备查与回滚说明，不再是待办。
> 与本文不同的一点：实际应用时**每张单元卡都插了一行「AI 用法层」**（26 张），比本文只覆盖 4 处全局补丁更完整。

> 目标文件：`D:\AI\Agent\EaseBot全量复现计划.md`（**工作区外**，写入需审批）。
> 用户已确认补这 4 处；因审批被拒，改为"精确锚点 + 现成文本"，复制粘贴即可，约 2 分钟。
> 全部是**新增**，不改任何已有单元卡正文、不改判据。

---

## 补丁 1：文件头，在 v3 那段之后加一行

锚点（找这一行的结尾）：

```
> **2026-11-16 Harness 实践版（v3）：** ……观察产物只进 `runs/`，不改产品树。
```

在其后插入（空一行）：

```markdown
> **2026-11-18 使用线并入（v4）：** 每个单元除“观察”外，再带一项 **AI 能力练习**（9 模块 A—I：harness 分工 / 自己写工具调用 / ReAct / prompt·context / 子代理 / skill / AGENTS.md / MCP / RAG），15—40 分钟，挂在单元收尾，不额外占时间。阶段级排布见 §5.4，模块、练习、判据、证据见 [EaseBot/runs/use/AI-FEATURE-MAP.md](EaseBot/runs/use/AI-FEATURE-MAP.md)。产物只进 `runs/use/`，不改产品树；**AI 不得静默使用用户还没学过的能力**（规则见 `EaseBot/AGENTS.md` §2）。
```

---

## 补丁 2：§5 末尾新增 §5.4（锚点：`## 6. 单元清单` 之前）

```markdown
### 5.4 使用线：9 个能力模块 × 阶段（v4 新增）

> 每个单元除了写代码、做 Harness 观察，还要顺带练一项“用 AI 干活”的能力。**不额外占时间**：练习挂在单元收尾，15—40 分钟，做的是本单元本来就要做的事。
> 模块、练习、判据、证据要求见 [`runs/use/AI-FEATURE-MAP.md`](EaseBot/runs/use/AI-FEATURE-MAP.md)；**单元级**映射见该文件 §3，本节只定阶段级排布，避免两份表漂移。

| 阶段 | 主练模块 | 收尾动作 |
|---|---|---|
| 1 配置/DB U10—U14 | D（prompt/context 测量）、E（子代理评审）、B（工具契约，U12） | 10 分钟读 `prompt_breakdown.py`；一次独立评审 |
| 2 Provider U20—U23 | D / H01 | 量 TTFT、字符数、工具 schema 体积 |
| 3 Tools U30—U35 | B（自己写工具调用）、C（循环） | 注册一个自定义工具；读 `loop.py` 终止路径 |
| 4 Agent U40—U47 | C（ReAct）、E（子代理）、workflow | mini_react 扩成真 provider + 预算 + 去重 |
| 5 RAG U50—U54 | I（RAG） | 固定题集三组对照 + 失败样本归类 |
| 7 扩展 U70—U73 | H（MCP） | 接一个真 server；断线/超时/工具范围 |
| 11 评测 U110—U113 | I2 + 评测账 | rag-bench 加深；回归集 |
| 12 收口 U120—U123 | F（skill）、H10 | 复现流程写成技能并被触发 |
| 全程 | G（AGENTS.md） | 冷启动抽查规则是否生效 |

三条规则：
1. 每单元讲解末必须给一句「本单元对应模块 X（A—I），今天顺手做的那一步是……」；**没给即讲解不合格**，用户可直接说“补上用法层”。
2. 每次练习留证据到 `runs/use/evidence/`（脚本草稿 `runs/use/drills/`、技能草稿 `runs/use/skills/`），并在 `runs/use/log.md` 记一行。
3. 映射变了只改 `AI-FEATURE-MAP.md` §3 与本表，**不改单元卡正文**。
```

---

## 补丁 3：§6 开头，在“第六行是 Harness”那段之后加一段

锚点：

```
> **第六行是 Harness（v3 新增）：** 关键单元末尾有一条“**Harness 观察**”；没写这条的单元，按 §5.1 的阶段观察项执行。它只要求“跑一次、看一眼、记一行”，不是新任务。
```

其后插入：

```markdown
> **第七行是使用线（v4 新增）：** 每个单元讲解末必须给一句“本单元对应能力模块 X（A—I），今天顺手做的那一步是……”；单元收尾做一个 15—40 分钟练习，证据落 `runs/use/`、一行进 `runs/use/log.md`。模块与练习见 [AI-FEATURE-MAP](EaseBot/runs/use/AI-FEATURE-MAP.md)，阶段级排布见 §5.4。**没给这句 = 讲解不合格**，用户可直接说“补上用法层”。
```

---

## 补丁 4：§7.6 Harness 验收，在现有 7 条之后加 2 条

锚点（最后一条）：

```
- [ ] `runs/` 之外没有新增观测代码；产品树仍满足 §7.2。
```

其后插入：

```markdown
- [ ] 使用线：每个阶段至少 1 条 `runs/use/log.md` 的 `USE` 记录，且对应证据在 `runs/use/evidence/`（或 `drills/`）。
- [ ] 任选一个能力模块（A—I）能现场演示一次并给出判据，例如：手搓一次工具调用往返（含三条拒绝）、让子代理复审一次并说明任务包四要素、把一次复现流程写成技能并被触发词命中。
```

---

## 补丁 5：§9.1 本地资料，追加一行

```markdown
- AI 能力用法：`EaseBot/runs/use/AI-FEATURE-MAP.md`（9 模块 + 练习 + 判据）、`EaseBot/runs/use/log.md`（流水）；技能入口 `EaseBot/.agents/skills/easebot-study/SKILL.md`，规范在 `D:\AI\Agent\.agents\skills\easebot-study\SKILL.md`。
```

---

## 可选：`10天Agent实习冲刺计划.md` §6 陪跑协议

在“你写代码，我只做四件事”之后加一条：

```markdown
5. **用法层**：每单元讲解末补一句“本单元对应模块 X + 顺手那一步”，并给一个 15—40 分钟练习；细节见 `EaseBot/runs/use/AI-FEATURE-MAP.md`。
```

---

## 自检（贴完跑一遍）

```powershell
Select-String -Path 'D:\AI\Agent\EaseBot全量复现计划.md' -Pattern 'v4|5\.4 使用线|第七行是使用线|USE 记录|AI 能力用法'
```

应命中 5 处左右；`-Pattern '5\.4'` 同时出现在 §5.4 标题与 §6 引用里，属正常。