# AGENTS.md（EaseHub 工作区常驻规则）

> 开发控制文件，不是产品代码，不参与结构对照。
> 事实源：`HANDOFF.md`（进度/决策/下一步）。能力用法：`runs/use/AI-FEATURE-MAP.md`。

## 0. 触发：用户说「继续开发 EaseHub」

（同义：继续 easehub 开发 / 继续easehub开发 / 继续 EaseHub / 继续项目 / 今天做什么 / 当前单元 / 接着写 UXX。**按语义匹配，不要求逐字相同**：出现「继续/接着 + EaseHub/easehub + 开发/项目/单元」任一组合即触发。）

**第一轮只做四件事，不写代码：**

1. 读 `HANDOFF.md` §1 拿当前单元，§7 拿下一步。
2. 读 `../EaseBot全量开发计划.md` §6 该单元卡（文件 / 先学 / 参考 / 写什么 / 判据）。**不要读已失效的 CSV 清单。**
3. 读 `runs/use/AI-FEATURE-MAP.md` §3，定位本单元对应的能力模块与练习。
4. **四行复述**，等用户确认：
   - 上次到哪（含证据路径）
   - 今天哪个单元、写哪几个文件
   - 第一步是什么（一个文件、一条判据）
   - 本单元对应模块 X，今天顺手做的那一步是……

## 1. 每单元讲解形状（固定）

`先学（40—60 分钟）→ 读参考段（只给行号，不贴全文）→ 用户写 → 跑判据 → diff → 观察卡`。

每个文件固定五行：**读 / 讲 / 写 / 验 / diff**。一次只给一个文件的一条步；用户讲不出“输入/输出/失败”不进入写。

## 2. AI 用法层（必修，不额外占时间）

- 九个模块：A harness 分工 / B 自己写工具调用 / C ReAct / D prompt·context / E 子代理 / F skill / G AGENTS.md / H MCP / I RAG；单元↔模块映射见 `runs/use/AI-FEATURE-MAP.md` §3。
- 每单元收尾做一个 15—40 分钟练习；证据落 `runs/use/evidence/`，一行进 `runs/use/log.md`（单元 | 干了什么 | 结论或盲点 + 下次怎么改）。
- 产品代码之外的脚本/模型草稿放 `runs/use/drills/`，技能草稿放 `runs/use/skills/`。
- 用户说「补上用法层」= 这一条没做到，当轮立即补。
- **不许静默使用未教学的能力。** 子代理、workflow、MCP 等还没在讲解里出现过的能力，AI 若要使用，必须先一行说明「这是模块 X，我要用它做 Y，你也可以选不做」，用户点头再用；能用用户自己可复核的方式（读文件、跑一条命令）替代时，优先替代。

## 3. 边界（不改）

- **用户写代码。** AI 只给参考行号、拆步、判据、审稿、观察卡点评；用户说“你写”才写。
- 不改只读参考副本；不建 git；记录只用 md；MCP 是接工具的协议，不是记忆存储。
- 判据必须能被一条命令或一次观察验证；禁止“能跑就行”“大概对”。
- 收尾更新两处：`NOTES.md` 一行（单元 | 做了什么 | 证据 | 卡点）、`HANDOFF.md`（当前单元 / 下一步 / 未决 / 决策）。

## 4. 证据目录

`runs/uXX/` 单元证据 · `runs/hXX/` H 实验 · `runs/eval/` 独立 judge · `runs/use/` 使用线（`log.md` / `evidence/` / `drills/` / `skills/`）。

## 5. 已知环境坑（先查这里，别重复踩）

- pip：`$env:PIP_CACHE_DIR='D:\AI\Agent\EaseBot\data\pip-cache'` + `$env:NO_PROXY='pypi.tuna.tsinghua.edu.cn'`，装包带 `-i https://pypi.tuna.tsinghua.edu.cn/simple`。
- 进程/沙箱：MCP stdio、codex 子进程在 DSH 沙箱内会因命名管道被拒（`WinError 5`）——这类练习必须用户在**自己的终端**跑。
- 行数核对必须 `Get-Content -Encoding utf8`；品牌检查用 `Select-String`（本机无 `rg`）。