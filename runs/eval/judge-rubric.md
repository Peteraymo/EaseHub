# 评估契约（judge v0）

> 用途：把"审稿"从随口一句"看着没问题"变成一次**可重复、可对比、可追责**的判定。
> 对应手册：E2（固定 judge）、E3（门禁 + 正确失败率）、E4（失败样本 → 回归集）；横切 M1/M2（隔离与任务包）。
> 状态：v0，2026-11-17 建。judge 可以是另一个 AI Agent、也可以是未来的 `pytest` 规则；两者用同一份契约。

## 1. 为什么需要独立 judge

自己写、自己判，等于自评。harness 里这条叫 **E2 固定 judge**：判定者必须和生产者分开，而且**跨 run 不换**——换了 judge，前后两次分数不可比。

三个具体收益：
1. **抓"我没看的行"**：作者只看自己改的段，judge 通读整文件。
2. **抓"例外被滥用"**：`docs/UPSTREAM.md` §3.1 允许多少例外，作者容易越界，judge 只认清单。
3. **把失败变成资产**：每次 FAIL 的条目直接进回归集（H11），下次自动重考。

## 2. 五条纪律（缺一条，judge 就不可信）

| # | 纪律 | 反例 |
|---|---|---|
| 1 | **独立**：judge 不看作者的解释、不看上一轮 AI 的评语，只给文件 + 判据 + 例外清单 | 把"我已经改好了，帮我确认下"写进任务包 → 变成背书 |
| 2 | **固定**：rubric、例外清单、judge 模型跨 run 不换；换了必须在报告头标注 | 这次用 A 模型、下次用 B 模型，然后比分数 |
| 3 | **单变量**：一次只判一个单元/一个分段 | 一次让它"顺便看看整个项目" → 结论全是泛泛而谈 |
| 4 | **只判不改**：只给位置 + 依据 + 动作方向，不代写代码、不直接改产品文件 | judge 顺手 `edit` 了 `schema.py`，作者不再自己判断 |
| 5 | **可复核**：每条 finding 必须有 `文件:行号` + 上游对照行 + 判据条款；给不出就不是 finding，最多算 opinion | "建议优化可读性" |

## 3. 任务包（M2 handoff：给 judge 的东西）

```
role:        independent-reviewer
scope:       单个文件（或单个分段的行段）
inputs:      EaseBot 文件路径、上游只读副本同路径、例外清单（docs/UPSTREAM.md §3.1）、单元判据
forbidden:   改写文件、建议"重构"、评价作者水平、猜测未给出的信息
output:      见 §4，必须原样给出 VERDICT 行
```

## 4. 输出格式（judge 必须原样返回，便于 grep 与门禁）

```
VERDICT: PASS | PASS_WITH_NOTES | FAIL
SCOPE: <文件>:<起-止行> vs <上游文件>:<起-止行>
CHECKS: <逐条判据，PASS/FAIL + 一行证据>
FINDINGS:
- [P0|P1|P2] <文件:行号> | 现象 | 依据（判据条款 / 上游行号） | 动作方向
EXCEPTIONS_APPLIED: <引用的 §3.1 例外，无则写 none>
UNVERIFIABLE: <静态读文件确认不了的项，如"需要运行才能验">
OUT_OF_SCOPE: <计划内未实现/不在本次活动范围的内容，只登记，不扣分>
PROCESS_FINDINGS: <文档、记录、HANDOFF 与磁盘不符；P1 起>
```

**分桶口径（v0.1 新增，重要）：**
- `FINDINGS` 只收**已落盘内容的偏差**。“上游 167-389 还没写”是进度，不是缺陷 → `OUT_OF_SCOPE`。
- `PROCESS_FINDINGS` 收**文档与磁盘不一致**。这类**晋级为 P1**，因为 HANDOFF 是下一轮 judge 的输入：文档错了，任务包前提就错了，judge 只能判 UNVERIFIABLE（2026-11-17 实例见 `u10-seg2-verdict.md` §4）。
- `VERDICT` 只在 SCOPE 写明的范围内有效；范围收窄必须显式写，不得隐含扩展到相邻分段。

**分级口径：**
- **P0 契约破坏**：模块边界、公开接口、默认值、行为语义被改，且不在例外清单内 → 必须修。
- **P1 结构漂移**：多余空行/顺序/行号偏移、注释与上游不一致，影响后续逐行对照 → 建议修。
- **P2 风格**：不影响对照的措辞、注释语气 → 记录即可。

**PASS 的条件：** 无 P0、无 P1；P2 可留。**PASS_WITH_NOTES：** 无 P0、有 P1 但作者已知。**其余为 FAIL。**

## 5. 运行与记录

```
runs/eval/
  judge-rubric.md                     # 本文件（固定，跨 run 不换）
  u10-seg2-verdict.md                 # 每次判定一份：任务包摘要 + 原始返回
  u10-seg2-followup.md                # 修完后的复判（同 judge、同 rubric）
```

**门禁化（E3）：** 单元收口前跑一次 judge；`VERDICT: FAIL` 不进下一单元。允许"停在某一级"，但必须写清停在哪、为什么——这叫正确失败率，不是失败。

## 6. 什么时候值得请第二个 Agent

| 场景 | 值得？ | 理由 |
|---|---|---|
| 单元收口、与上游逐行对照 | **值得** | 正好是"我没看的行"和"例外越界"高发区 |
| 一次性小改（改个默认值） | 不值得 | 判据自己跑一条命令就够，请 judge 反而慢 |
| 判断"这段设计好不好" | 不值得 | 没有 rubric 的主观判定，judge 只会给漂亮话 |
| 跨单元一致性（命名、品牌、异常风格） | **值得** | 单文件作者看不见全局 |

**成本提醒：** 每次 judge 约等于一次全文件通读 + 一次上游对照，属于"每单元一次的固定开销"，不是每步都跑。手册 §1.3 的时间账里，它从观察卡的 10—20 分钟里出。

## 7. 前提校验（v0.1 新增，judge 开工第一步）

任务包里会带"当前 N 行 / 上游 M 行 / 下一步是哪段"这类前提。**这些前提本身是输入，也可能是错的。** judge 必须先核，再判：

1. 实测行数（`(Get-Content f).Count`）与任务包不符 → 返回 `PREMISE_MISMATCH`，附实测值，**不要先判后补**。
2. 任务包把范围写成"59-134"但磁盘已到 165 → 按实测重定范围并明写，或退回让人确认。
3. 严禁在 SCOPE 里留两种口径（如"59-134（实为 1-165）"）——那不是严谨，是把矛盾写进证据。

判断依据：E2 要求"固定输入"。输入前提错了，这一次的分数就不能和下一次比，宁可作废重跑。

## 8. 每天怎么跑（Codex 版，2026-11-17 建）

**一键命令**（在你自己开的 PowerShell 窗口里跑，不要在本会话的沙箱里跑，原因见 §8.3）：

```powershell
cd D:\AI\Agent\EaseBot
powershell -NoProfile -ExecutionPolicy Bypass -File runs\eval\daily-judge.ps1 -DryRun   # 先看任务包，0 成本
powershell -NoProfile -ExecutionPolicy Bypass -File runs\eval\daily-judge.ps1 -ServiceTier flex
```

- **换范围不改脚本**：只改 `runs/eval/current-scope.txt` 的 `Unit / File / Upstream / Range / Focus / ExpectLines`。
- **脚本替你做的事**：① 本地前提校验（行数不符直接 abort，不烧 token）② 组任务包 ③ `codex exec` 只读跑一次 ④ 落 `runs/eval/<日期>-<单元>-judge.md` ⑤ 解析 VERDICT。
- **退出码即门禁**：`0` = PASS / PASS_WITH_NOTES；`1` = FAIL（不进下一单元）；`2` = 出问题或没解析到 VERDICT。
- **judge 硬约束**：`-s read-only`。指令层面的“别改代码”是软约束，沙箱是硬约束——这才叫“只判不改”。

### 8.1 为什么用 `codex exec` 而不是 Codex Automations 编辑器

Automations 编辑器需要在 Agents Window 里操作（本会话没有该面板入口）。`codex exec` 是等价的非交互路径：一条命令、一个提示词、一份产物，还能被计划任务调用、被 grep、被 git 忽略。**能审计的自动化，优于点出来的自动化。**

### 8.2 计划任务（每天 21:30 自动跑）

```powershell
schtasks /Create /TN "EaseBot daily judge" /SC DAILY /ST 21:30 /F /TR "powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"D:\AI\Agent\EaseBot\runs\eval\daily-judge.ps1\" -ServiceTier flex"
```

先手动跑通三次再加计划任务。计划任务失败最常见的原因是：codex 未登录、`current-scope.txt` 过期、范围文件里的路径换了。

### 8.3 三个已知环境坑（2026-11-17 实测）

1. **`service_tier = "default"` 已不被 codex-cli 0.130 接受**（报 `unknown variant`，任何调用都起不来）。两种修法：删掉 `~/.codex/config.toml` 第 5 行；或加 `-ServiceTier flex` 用命令行覆盖（脚本已支持，推荐后者，不动全局配置）。
2. **不能在本会话的沙箱里跑 codex**：`codex exec` 要起 in-process app-server，靠本地管道通信，沙箱禁止开命名管道 → `failed to initialize in-process app-server client: 拒绝访问 (os error 5)`。这是环境边界，不是配置错误，换到你自己的终端即可。
3. **无 git 仓库**：本项目不建 git，所以 `codex exec` 必须带 `--skip-git-repo-check`（脚本已带）；`codex exec review` 子命令依赖 git diff，**用不了**，别试。

### 8.4 一次 judge 的成本与时长

一次 = 读 2 份契约 + 通读 1 个文件 + 对照上游 + 跑几条只读校验。按 U10 的规模，约 2—5 分钟、一次中等长度会话。**每单元一次**，不是每步一次；小改（只改一个默认值）不请 judge，自己跑一条命令就够。

## 9. 修订记录

| 版本 | 日期 | 改动 | 触发 |
|---|---|---|---|
| v0.2 | 2026-11-17 | 新增 §8 日常运行（`daily-judge.ps1` + `current-scope.txt` + 退出码门禁 + 三个环境坑）；**判定规则未变** | 用户要求"每天一次、用 Codex 做测试与验收" |
| v0.1 | 2026-11-17 | 新增 `OUT_OF_SCOPE` / `PROCESS_FINDINGS` 两桶；文档漂移定为 P1 起；新增 §7 前提校验；限定 VERDICT 仅在本范围有效 | judge 第 1 次运行把"进度"当 finding、把"文档漂移"当 P2（见 `u10-seg2-verdict.md` §4） |