$ErrorActionPreference = 'SilentlyContinue'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$stop = Join-Path $dir 'stop.flag'
$pidFile = Join-Path $dir 'cursor.pid'

New-Item -ItemType File -Path $stop -Force | Out-Null
if (Test-Path -LiteralPath $pidFile) {
    $id = Get-Content -LiteralPath $pidFile | Select-Object -First 1
    if ($id -match '^\d+$') {
        Wait-Process -Id ([int]$id) -Timeout 5
    }
}
Remove-Item -LiteralPath $stop -Force
Remove-Item -LiteralPath $pidFile -Force
"AGENT_CURSOR_STOPPED"
