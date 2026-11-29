# 阶段 7 批量移植：上游 countbot → EaseBot，只改品牌
# 用法：pwsh -File runs\u70-73\port-stage7.ps1 [-Check]
# 规则来源：docs/UPSTREAM.md §3.1（CountBot→EaseBot / countbot→easebot / COUNTBOT→EASEBOT / 小C→小E）
param([switch]$Check)

$ErrorActionPreference = 'Stop'
$src = 'D:\AI\Agent\countbot'
$dst = 'D:\AI\Agent\EaseBot'
$utf8 = New-Object System.Text.UTF8Encoding($false)

$files = @(
  'backend/modules/mcp/__init__.py',
  'backend/modules/mcp/client.py',
  'backend/modules/mcp/error_handlers.py',
  'backend/modules/mcp/exceptions.py',
  'backend/modules/mcp/service.py',
  'backend/modules/mcp/validators.py',
  'backend/modules/external_agents/__init__.py',
  'backend/modules/external_agents/adapters/__init__.py',
  'backend/modules/external_agents/adapters/cli.py',
  'backend/modules/external_agents/base.py',
  'backend/modules/external_agents/conversation.py',
  'backend/modules/external_agents/registry.py',
  'backend/modules/external_agents/routing.py',
  'backend/modules/cron/__init__.py',
  'backend/modules/cron/executor.py',
  'backend/modules/cron/scheduler.py',
  'backend/modules/cron/service.py',
  'backend/modules/cron/types.py',
  'backend/modules/messaging/__init__.py',
  'backend/modules/messaging/enterprise_queue.py',
  'backend/modules/messaging/rate_limiter.py',
  'backend/modules/system/__init__.py',
  'backend/modules/system/tray.py'
)

$report = @()
foreach ($rel in $files) {
  $s = Join-Path $src $rel
  $t = Join-Path $dst $rel
  if (-not (Test-Path $s)) { throw "上游缺失: $s" }
  $text = [System.IO.File]::ReadAllText($s, [System.Text.Encoding]::UTF8)
  $text = $text.Replace('CountBot', 'EaseBot').Replace('countbot', 'easebot').Replace('COUNTBOT', 'EASEBOT').Replace('小C', '小E')
  $dir = Split-Path $t -Parent
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }

  if ($Check) {
    if (-not (Test-Path $t)) { $report += [pscustomobject]@{ file = $rel; status = 'MISSING' }; continue }
    $cur = [System.IO.File]::ReadAllText($t, [System.Text.Encoding]::UTF8)
    $status = if ($cur -eq $text) { 'OK' } else { 'DIFF' }
    $report += [pscustomobject]@{ file = $rel; status = $status }
  }
  else {
    [System.IO.File]::WriteAllText($t, $text, $utf8)
    $lines = (Get-Content $t -Encoding utf8).Count
    $up = (Get-Content $s -Encoding utf8).Count
    $report += [pscustomobject]@{ file = $rel; lines = $lines; upstream = $up; same = ($lines -eq $up) }
  }
}
$report | Format-Table -AutoSize