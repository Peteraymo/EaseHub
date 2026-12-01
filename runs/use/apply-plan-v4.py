#!/usr/bin/env python3
"""把使用线（AI 能力层）并入 EaseHub 全量复现计划 v3 -> v4。

做两件事，全部是"新增"，不改已有单元卡正文：
1) 5 处全局补丁：文件头 v4 段 / §5.4 新小节 / §6 第七行规则 / §7.6 两条验收 / §9.1 资料。
2) 26 张单元卡各插一行「AI 用法层」（插在该卡 `- **判据：**` 之后）。

安全措施：所有锚点先校验，任一缺失就整体中止；写回前把 v3 备份到
runs/use/plan-v3-backup.md（工作区内）。用法：
    python runs/use/apply-plan-v4.py --check   # 只校验锚点，不写
    python runs/use/apply-plan-v4.py --apply   # 备份 + 写入
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

PLAN = Path(r"D:\AI\Agent\EaseBot全量复现计划.md")
BACKUP = Path(r"D:\AI\Agent\EaseBot\runs\use\plan-v3-backup.md")

HEADER_ANCHOR = "2026-11-16 Harness 实践版（v3）"
HEADER_ADD = (
    "> **2026-11-18 使用线并入（v4）：** 每个单元除“观察”外，再带一项 **AI 能力练习**"
    "（9 模块 A—I：harness 分工 / 自己写工具调用 / ReAct / prompt·context / 子代理 / skill / "
    "AGENTS.md / MCP / RAG），15—40 分钟，挂在单元收尾，不额外占时间。阶段级排布见 §5.4，"
    "模块、练习、判据、证据见 [EaseBot/runs/use/AI-FEATURE-MAP.md](EaseBot/runs/use/AI-FEATURE-MAP.md)。"
    "产物只进 `runs/use/`，不改产品树；**AI 不得静默使用用户还没学过的能力**"
    "（规则见 `EaseBot/AGENTS.md` §2）。"
)

SEC54 = """### 5.4 使用线：9 个能力模块 × 阶段（v4 新增）

> 每个单元除了写代码、做 Harness 观察，还要顺带练一项“用 AI 干活”的能力。**不额外占时间**：练习挂在单元收尾，15—40 分钟，做的是本单元本来就要做的事。
> 模块、练习、判据、证据要求见 [`EaseBot/runs/use/AI-FEATURE-MAP.md`](EaseBot/runs/use/AI-FEATURE-MAP.md)；**单元级**映射见该文件 §3，本节只定阶段级排布，避免两份表漂移。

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

"""

SEC6_ANCHOR = "第六行是 Harness（v3 新增）"
SEC6_ADD = (
    "> **第七行是使用线（v4 新增）：** 每个单元讲解末必须给一句"
    "“本单元对应能力模块 X（A—I），今天顺手做的那一步是……”；单元收尾做一个 15—40 分钟练习，"
    "证据落 `runs/use/`、一行进 `runs/use/log.md`。模块与练习见 "
    "[AI-FEATURE-MAP](EaseBot/runs/use/AI-FEATURE-MAP.md)，阶段级排布见 §5.4。"
    "**没给这句 = 讲解不合格**，用户可直接说“补上用法层”。"
)

SEC76_ANCHOR = "- [ ] `runs/` 之外没有新增观测代码；产品树仍满足 §7.2。"
SEC76_ADD = [
    "- [ ] 使用线：每个阶段至少 1 条 `runs/use/log.md` 的 `USE` 记录，且对应证据在 `runs/use/evidence/`（或 `drills/`）。",
    "- [ ] 任选一个能力模块（A—I）能现场演示一次并给出判据，例如：手搓一次工具调用往返（含三条拒绝）、让子代理复审一次并说明任务包四要素、把一次复现流程写成技能并被触发词命中。",
]

SEC91_ANCHOR = "- 个人面经："
SEC91_ADD = (
    "- AI 能力用法：`EaseBot/runs/use/AI-FEATURE-MAP.md`（9 模块 + 练习 + 判据）、"
    "`EaseBot/runs/use/log.md`（流水）；技能入口 `EaseBot/.agents/skills/easehub-study/SKILL.md`，"
    "规范在 `D:\\AI\\Agent\\.agents\\skills\\easehub-study\\SKILL.md`。"
)

# 单元 -> 一行「AI 用法层」（插在该单元卡的 `- **判据：**` 之后）
UNIT_LINES: dict[str, str] = {
    "U00": "模块 G｜说一句「继续开发 EaseHub」，看是否先读 HANDOFF 并四行复述（冷启动基线，5 分钟）→ `runs/use/evidence/G-coldstart-u00.md`",
    "U01": "模块 A｜列出本次会话里“不是你打的字”的五项来源，各写一句谁维护、何时变（10 分钟）→ `runs/use/evidence/A-harness-map.md`",
    "U10": "模块 D｜读 `scripts/prompt_breakdown.py`，写下“system 4252 字符里 2722=64% 是技能摘要、11 个工具 schema 合 9586 字符且每圈重发”（10 分钟）→ `runs/use/evidence/D-budget.md`",
    "U11": "模块 E｜先 10 分钟入门，再派 subagent 复核 8 张表，任务包四要素 + 禁止项（30 分钟）→ 一行进 `runs/use/log.md`",
    "U12": "模块 B｜手搓 `tool_contract.py`：三条拒绝路径 + `tool_call_id` 对齐 + `arguments` 是字符串（40 分钟，离线）→ `runs/use/evidence/B-tool-contract.txt`",
    "U13": "模块 A（托管）｜用后台 job 起服务抓日志，不手工开两个终端（10 分钟）→ job 输出 + `/api/health` 200",
    "U14": "workflow｜一次跑 3 组 seed 幂等对照，只给结论和对照表（30 分钟）→ 对照表",
    "U20": "模块 D｜量一次调用里五类 chunk 与各部分字符数（20 分钟）→ `runs/h01/`",
    "U21": "模块 D / H01｜记 TTFT、`finish_reason`、坏 JSON 各一条（20 分钟）→ `runs/h01/report.md`",
    "U23": "模块 D｜真跑一次，量 system 与工具 schema 体积，对照 2026-11-09 基线（20 分钟）→ `runs/h01/`",
    "U31": "模块 B｜注册一个自定义 `echo` 工具：`get_definitions()` 出现 + 三条拒绝路径各一条输出（30 分钟）→ `runs/use/evidence/B-tool-registry.txt`",
    "U32": "模块 B｜按配置注册：关掉的功能不出现在 definitions，顺序稳定（10 分钟）→ 同上",
    "U35": "模块 C｜读 `loop.py:279-430`，答三问：谁决定继续/停、工具结果以什么角色回填、重复 `tool_call` 怎么处理（20 分钟）→ `runs/use/evidence/C-react-read.md`",
    "U41": "模块 F｜读完 `skills.py` 的渐进披露，写一个技能的 frontmatter 与触发词（30 分钟）→ `runs/use/skills/unit-coach/SKILL.md`",
    "U42": "模块 D｜纠正“`prompts.py` 是 system prompt”的直觉：指出真身在 `context.py:93`，`prompts.py` 是压缩器提示词（10 分钟）→ `runs/use/evidence/D-prompts-mixup.md`",
    "U43": "模块 D / H02｜两次请求 system diff=0，动态段只在 user，超长历史被裁剪且不拆 tool 对（30 分钟）→ `runs/h02/`",
    "U44": "模块 C｜把 mini_react 扩成真 provider + 预算 + 去重 + 取消（60 分钟）→ `runs/use/drills/mini_react.py` + `runs/h04/`",
    "U46": "模块 E｜子代理并发上限、失败归因、回传字段（30 分钟）→ `runs/h06/`",
    "U47": "workflow｜pipeline / graph / council 各跑一次 + 注入一个环看报错（40 分钟）→ `runs/h06/`",
    "U50": "模块 I｜固定 10 题，只改 top_k 3→10，记命中/无关块/耗时（30 分钟）→ `runs/use/evidence/I-topk.md`",
    "U52": "模块 I｜RRF 手算对照 + Dense 失败回落 BM25（30 分钟）→ `runs/use/evidence/I-rrf.md`",
    "U54": "模块 I / H07｜固定 20 题三组对照（BM25 / +vector / +rerank），失败样本按召回/排序/生成/该拒不拒分类（60 分钟）→ `runs/h07/`",
    "U70": "模块 H｜写最小 stdio server + client 列工具并调用（40 分钟，**必须在你自己的终端跑**）→ `runs/use/evidence/H-mcp-stdio.txt`",
    "U112": "模块 I2｜rag-bench 加深：固定题集 + 回归集 + 门禁（60 分钟）→ `runs/h11/`",
    "U122": "模块 F / H10｜14 个技能 + 触发词命中与路由（40 分钟）→ `runs/h10/`",
    "U123": "模块 G｜从干净环境跑全链路，规则与证据一次过（30 分钟）→ `runs/h12/`",
}


def find(lines: list[str], needle: str, start: int = 0) -> int:
    for i in range(start, len(lines)):
        if needle in lines[i]:
            return i
    return -1


def main() -> int:
    apply = "--apply" in sys.argv
    text = PLAN.read_text(encoding="utf-8")
    lines = text.split("\n")

    # --- 锚点校验（任一失败即中止） ---
    problems: list[str] = []
    if find(lines, HEADER_ANCHOR) < 0:
        problems.append(f"缺少锚点：{HEADER_ANCHOR}")
    if find(lines, "## 6. 单元清单") < 0:
        problems.append("缺少锚点：## 6. 单元清单")
    if find(lines, SEC6_ANCHOR) < 0:
        problems.append(f"缺少锚点：{SEC6_ANCHOR}")
    if find(lines, SEC76_ANCHOR) < 0:
        problems.append(f"缺少锚点：{SEC76_ANCHOR}")
    if find(lines, SEC91_ANCHOR) < 0:
        problems.append(f"缺少锚点：{SEC91_ANCHOR}")
    for unit in UNIT_LINES:
        if find(lines, f"### {unit}｜") < 0:
            problems.append(f"缺少单元卡：{unit}")
    if problems:
        print("中止，未写入：")
        for p in problems:
            print(" -", p)
        return 1

    # --- 全局补丁（从后往前插入，避免行号漂移） ---
    i91 = find(lines, SEC91_ANCHOR)
    lines.insert(i91 + 1, SEC91_ADD)

    i76 = find(lines, SEC76_ANCHOR)
    for item in reversed(SEC76_ADD):
        lines.insert(i76 + 1, item)

    i6 = find(lines, SEC6_ANCHOR)
    lines.insert(i6 + 1, "")
    lines.insert(i6 + 2, SEC6_ADD)

    i54 = find(lines, "## 6. 单元清单")
    for offset, item in enumerate(reversed(SEC54.rstrip("\n").split("\n")), start=0):
        lines.insert(i54, item)

    ih = find(lines, HEADER_ANCHOR)
    lines.insert(ih + 1, "")
    lines.insert(ih + 2, HEADER_ADD)

    # --- 逐单元插「AI 用法层」 ---
    inserted_units: list[str] = []
    for unit, body in UNIT_LINES.items():
        h = find(lines, f"### {unit}｜")
        end = h + 1
        while end < len(lines) and not (lines[end].startswith("### ") or lines[end].startswith("## ")):
            end += 1
        target = -1
        for i in range(h, end):
            if lines[i].startswith("- **判据："):
                target = i
                break
        if target < 0:
            for i in range(h, end):
                if lines[i].startswith("- **写什么："):
                    target = i
                    break
        if target < 0:
            target = end - 1
        lines.insert(target + 1, f"- **AI 用法层：** {body}")
        inserted_units.append(unit)

    new_text = "\n".join(lines)

    # --- 自检 ---
    checks = {
        "单元行数": (new_text.count("- **AI 用法层：**"), len(UNIT_LINES)),
        "v4 头部": (new_text.count("2026-11-18 使用线并入（v4）"), 1),
        "§5.4 标题": (new_text.count("### 5.4 使用线"), 1),
        "§6 第七行": (new_text.count("第七行是使用线"), 1),
        "§7.6 USE 记录": (new_text.count("USE` 记录"), 1),
        "§9.1 资料行": (new_text.count("AI 能力用法："), 1),
    }
    bad = {k: v for k, v in checks.items() if v[0] != v[1]}
    print(f"原 {len(text.splitlines())} 行 -> 新 {len(new_text.splitlines())} 行")
    for k, (got, want) in checks.items():
        print(f"  {'OK ' if got == want else 'BAD'} {k}: {got}/{want}")
    if inserted_units:
        print("已覆盖单元：", " ".join(inserted_units))
    if bad:
        print("自检失败，未写入。")
        return 2
    if not apply:
        print("校验通过（--check）。未写入；加 --apply 执行。")
        return 0

    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PLAN, BACKUP)
    PLAN.write_text(new_text, encoding="utf-8", newline="\n")
    print(f"已备份 v3 -> {BACKUP}")
    print(f"已写入 v4 -> {PLAN}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())