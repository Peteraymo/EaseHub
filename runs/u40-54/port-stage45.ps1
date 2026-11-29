# 阶段 4 + 阶段 5 批量移植：上游 countbot → EaseBot，只改品牌
# 用法：pwsh -File runs\u40-54\port-stage45.ps1 [-Check]
param([switch]$Check)

$ErrorActionPreference = 'Stop'
$src = 'D:\AI\Agent\countbot'
$dst = 'D:\AI\Agent\EaseBot'
$utf8 = New-Object System.Text.UTF8Encoding($false)

$files = @(
  'backend/modules/agent/__init__.py',
  'backend/modules/agent/analyzer.py',
  'backend/modules/agent/compactor.py',
  'backend/modules/agent/context.py',
  'backend/modules/agent/heartbeat.py',
  'backend/modules/agent/loop.py',
  'backend/modules/agent/memory.py',
  'backend/modules/agent/personalities.py',
  'backend/modules/agent/prompts.py',
  'backend/modules/agent/skills.py',
  'backend/modules/agent/skills_config.py',
  'backend/modules/agent/skills_schema.py',
  'backend/modules/agent/subagent.py',
  'backend/modules/agent/task_manager.py',
  'backend/modules/agent/team_commands.py',
  'backend/modules/agent/workflow.py',
  'backend/modules/rag/__init__.py',
  'backend/modules/rag/chunker.py',
  'backend/modules/rag/embeddings.py',
  'backend/modules/rag/reranker.py',
  'backend/modules/rag/retriever.py',
  'backend/modules/rag/service.py',
  'backend/modules/rag/stores/__init__.py',
  'backend/modules/rag/stores/bm25_store.py',
  'backend/modules/rag/stores/vector_store.py',
  'backend/modules/wiki/__init__.py',
  'backend/modules/wiki/index.py',
  'backend/modules/wiki/service.py',
  'backend/modules/wiki/tool.py'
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

  $lines = ($text -split "`n").Count
  if ($Check) {
    if (-not (Test-Path $t)) { $report += [pscustomobject]@{ file = $rel; status = 'MISSING' }; continue }
    $cur = [System.IO.File]::ReadAllText($t, [System.Text.Encoding]::UTF8)
    $status = if ($cur -eq $text) { 'OK' } else { 'DIFF' }
    $report += [pscustomobject]@{ file = $rel; status = $status }
  }
  else {
    [System.IO.File]::WriteAllText($t, $text, $utf8)
    $report += [pscustomobject]@{ file = $rel; written = $lines }
  }
}
$report | Format-Table -AutoSize