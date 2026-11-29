# 阶段 6 必要闭包移植：上游 countbot → EaseBot，只改品牌
# 范围 = 让 `import backend.app` 跑通所需的最小模块集（api / auth / session / websocket / ws / channels）
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File runs\u60-69\port-stage6.ps1 [-Check]
param([switch]$Check)

$ErrorActionPreference = 'Stop'
$src = 'D:\AI\Agent\countbot'
$dst = 'D:\AI\Agent\EaseBot'
$utf8 = New-Object System.Text.UTF8Encoding($false)

$roots = @(
  'backend/api',
  'backend/modules/auth',
  'backend/modules/session',
  'backend/modules/websocket',
  'backend/ws',
  'backend/modules/channels'
)

$files = @()
foreach ($r in $roots) {
  $base = Join-Path $src $r
  if (-not (Test-Path $base)) { throw "上游缺失目录: $base" }
  Get-ChildItem $base -Recurse -File -Filter *.py |
    Where-Object { $_.FullName -notmatch '__pycache__' } |
    ForEach-Object { $files += $_.FullName.Substring($src.Length).TrimStart('\') }
}
$files = $files | Sort-Object -Unique

# U20 时的临时空壳（re-export 被注释掉），阶段 6 起必须恢复上游版本
$extra = @(
  'backend/modules/providers/__init__.py'
)
$files = @($files + $extra) | Sort-Object -Unique

$report = @()
foreach ($rel in $files) {
  $s = Join-Path $src $rel
  $t = Join-Path $dst $rel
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
"共 {0} 个文件" -f $report.Count