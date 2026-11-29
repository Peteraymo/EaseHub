#requires -Version 5.1
<#
.SYNOPSIS
  每天一次的独立评审：把「今天的单元」交给 Codex 这个第二 Agent 做测试与验收。

.DESCRIPTION
  - 读 runs/eval/current-scope.txt 决定范围（改范围不用改脚本）
  - 本地先做前提校验（行数、文件存在），前提不符直接退出，不烧 token
  - 用 codex exec 非交互跑一次，沙箱 read-only（硬性禁止改产品代码）
  - 产出 runs/eval/<日期>-<单元>-judge.md，并解析 VERDICT
  - 退出码：0=PASS/PASS_WITH_NOTES，1=FAIL，2=没拿到 VERDICT/出错

.EXAMPLE
  pwsh -NoProfile -File runs\eval\daily-judge.ps1 -DryRun
  # 先看一眼今天会发什么任务包，不花钱

.EXAMPLE
  pwsh -NoProfile -File runs\eval\daily-judge.ps1
  # 真跑一次

.NOTES
  为什么不放 scripts\：scripts\ 是产品目录，1:1 复现要求与上游一致，
  多一个文件就破坏 §7.2 的目录对照。runs\ 才在允许差异里。
#>
[CmdletBinding()]
param(
    [string]$ScopeFile = '',
    [switch]$DryRun,
    [switch]$AllowWrites,
    [string]$Model = '',
    [ValidateSet('', 'flex', 'fast')]
    [string]$ServiceTier = ''
)

$ErrorActionPreference = 'Stop'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
if (-not $ScopeFile) { $ScopeFile = Join-Path $PSScriptRoot 'current-scope.txt' }

# ---------- 0. 定位仓库根 ----------
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $Root

function Write-Step([string]$m) { Write-Host "[judge] $m" -ForegroundColor Cyan }
function Fail([string]$m) { Write-Host "[judge] ABORT: $m" -ForegroundColor Red; exit 2 }

# ---------- 1. 读范围 ----------
if (-not (Test-Path $ScopeFile)) { Fail "找不到范围文件 $ScopeFile" }
$scope = @{}
foreach ($line in Get-Content $ScopeFile -Encoding UTF8) {
    if ($line -match '^\s*#' -or $line -notmatch '=') { continue }
    $kv = $line -split '=', 2
    $scope[$kv[0].Trim()] = $kv[1].Trim()
}
foreach ($k in 'Unit', 'File', 'Upstream', 'Range') {
    if (-not $scope.ContainsKey($k)) { Fail "范围文件缺 $k=" }
}

# ---------- 2. 本地前提校验（rubric §7：前提错了就别浪费一次 judge） ----------
$filePath = Join-Path $Root $scope.File
if (-not (Test-Path $filePath)) { Fail "找不到待审文件 $filePath" }
if (-not (Test-Path $scope.Upstream)) { Fail "找不到上游对照 $($scope.Upstream)" }

$lines = (Get-Content $filePath).Count
$upLines = (Get-Content $scope.Upstream).Count
if ($scope.ContainsKey('ExpectLines') -and [int]$scope.ExpectLines -ne $lines) {
    Fail "PREMISE_MISMATCH：范围文件写 ExpectLines=$($scope.ExpectLines)，磁盘实为 $lines 行。先修 current-scope.txt 再跑。"
}
Write-Step "范围 $($scope.Unit) | $($scope.File):$($scope.Range)（文件 $lines 行）| 上游 $upLines 行"

# ---------- 3. 组任务包 ----------
$packet = @"
你是独立评审 Agent（judge），只做判定，不改任何文件。

## 必读（先读这两份，再开工）
1. runs/eval/judge-rubric.md —— 评审契约 v0.1。你的输出格式、分桶口径、前提校验规则全在里面，必须照它 §4 输出。
2. docs/UPSTREAM.md §3.1 —— 唯一允许的差异清单（例外 a 版本号 / b 默认模型 qwen / c 默认 AI 名 小E）。除这三条，任何非品牌差异都是缺陷。

## 今天的范围
- 单元：$($scope.Unit)
- 待审：$($scope.File) 第 $($scope.Range) 行（磁盘共 $lines 行）
- 上游只读对照：$($scope.Upstream)（共 $upLines 行）
- 重点：$($scope.Focus)

## 约束
- 禁止修改任何文件（不要用任何写文件/打补丁的指令）。你在这个沙箱里是只读的。
- 只判定，不重构、不评价作者、不猜测未给出的信息。
- 每条 finding 必须给「文件:行号」+ 依据（判据条款或上游行号）。给不出位置的不算 finding，写进 UNVERIFIABLE。
- 允许运行只读校验命令。若需要 python，用 python -B（避免写 __pycache__ 被沙箱拒绝）；若命令因沙箱被拒，记入 UNVERIFIABLE，不要请求提权、不要绕过。

## 必须跑的判据（能跑就跑，跑不了记 UNVERIFIABLE）
1. python -B -m py_compile $($scope.File)
2. 本段涉及的模型类：用默认值实例化，打印 model_dump()，核对默认值是否与上游同名类的默认值一致
3. 本段的数值字段：各构造一个越界值，确认抛 ValidationError 且 loc 含字段名
4. 逐行对照第 $($scope.Range) 行：列出全部内容差异，逐条判定属于哪条例外或缺陷
5. 品牌残留：本文件里搜 countbot（不区分大小写），应为 0

## 输出
严格按 judge-rubric.md §4 的格式，总长 ≤ 80 行。
若实测行数与上面写的不符，先输出 PREMISE_MISMATCH: 并停止，不要先判后补。
"@

if ($DryRun) {
    Write-Step "DryRun：以下是任务包，不会调用 codex。"
    Write-Host '----------------------------------------'
    Write-Host $packet
    Write-Host '----------------------------------------'
    exit 0
}

# ---------- 4. 调 codex（非交互、只读、单次） ----------
$codex = Get-Command codex -ErrorAction SilentlyContinue
if (-not $codex) { Fail "未找到 codex CLI。装法：npm i -g @openai/codex，或确认 PATH。" }

$stamp = Get-Date -Format 'yyyy-MM-dd'
$unitTag = $scope.Unit
$reportPath = Join-Path $PSScriptRoot "$stamp-$unitTag-judge.md"
$logPath = Join-Path $PSScriptRoot "$stamp-$unitTag-judge.log"
$lastMsg = Join-Path $env:TEMP "easebot-judge-$stamp-$unitTag.txt"

$sandbox = if ($AllowWrites) { 'workspace-write' } else { 'read-only' }
$codexArgs = @(
    'exec',
    '-C', $Root,
    '-s', $sandbox,
    '--skip-git-repo-check',   # 本项目不建 git，必须加这条
    '--ephemeral',             # 不复用旧会话，保证 judge 独立
    '--color', 'never',
    '-o', $lastMsg
)
if ($Model) { $codexArgs += @('-m', $Model) }
# 本机 ~/.codex/config.toml 里的 service_tier = "default" 已不被 codex-cli 0.130 认可
# （报 unknown variant），要么删掉那一行，要么用 -c 覆盖。这里走覆盖，避免去改全局配置。
if ($ServiceTier) { $codexArgs += @('-c', ('service_tier="' + $ServiceTier + '"')) }

$env:PYTHONDONTWRITEBYTECODE = '1'   # 只读沙箱下 python 不写 .pyc
Write-Step "调用 codex（sandbox=$sandbox）…可能耗时几分钟"

$packet | & codex @codexArgs 2>&1 | Tee-Object -FilePath $logPath | Out-Null
$code = $LASTEXITCODE
Write-Step "codex 退出码 $code，日志 $logPath"

# ---------- 5. 落盘 + 判定 ----------
$verdictText = ''
if (Test-Path $lastMsg) { $verdictText = Get-Content $lastMsg -Raw -Encoding UTF8 }
if (-not $verdictText) {
    $hit = Select-String -Path $logPath -Pattern '^VERDICT:' -Encoding UTF8 | Select-Object -Last 1
    if ($hit) { $verdictText = $hit.Line }
}

$header = @"
# $($scope.Unit) 每日评审（Codex 作为第二 Agent）

- 日期：$stamp
- 范围：`$($scope.File)` 第 $($scope.Range) 行（文件 $lines 行）
- 上游：`$($scope.Upstream)`（$upLines 行）
- 重点：$($scope.Focus)
- judge 沙箱：$sandbox（read-only = 硬性禁止改产品代码）
- codex 退出码：$code
- 契约：`runs/eval/judge-rubric.md`

---

## 原始返回

$verdictText

---

## 人裁定（跑完自己填两行）

- 我同意 / 改判：
- 下一步（PASS 才进下一单元；FAIL 先修）：
"@
[System.IO.File]::WriteAllText($reportPath, $header, [System.Text.UTF8Encoding]::new($false))
Write-Step "报告 $reportPath"

if ($verdictText -match '(?m)^\s*VERDICT:\s*(\S+)') {
    $v = $Matches[1].ToUpper()
    Write-Host "[judge] VERDICT = $v" -ForegroundColor $(if ($v -eq 'FAIL') { 'Red' } else { 'Green' })
    if ($v -eq 'FAIL') { exit 1 } else { exit 0 }
}
Write-Host '[judge] 没解析到 VERDICT 行——判为失败，去看报告。' -ForegroundColor Yellow
exit 2