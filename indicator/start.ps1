$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$script = Join-Path $dir 'agent-cursor.py'
$stop = Join-Path $dir 'stop.flag'
$pidFile = Join-Path $dir 'cursor.pid'

Remove-Item -LiteralPath $stop -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue

$pyw = $null
$pythonw = Get-Command pythonw.exe -ErrorAction SilentlyContinue
if ($pythonw) {
    $pyw = $pythonw.Source
}
if (-not $pyw) {
    $python = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($python) {
        $candidate = Join-Path (Split-Path $python.Source) 'pythonw.exe'
        if (Test-Path -LiteralPath $candidate) {
            $pyw = $candidate
        }
    }
}
if (-not $pyw) {
    throw 'pythonw.exe not found. Install Python 3.10+ and PySide6, or set PYTHONW to pythonw.exe.'
}

$p = Start-Process -FilePath $pyw -ArgumentList "`"$script`"" -WindowStyle Hidden -PassThru
Set-Content -LiteralPath $pidFile -Value $p.Id -Encoding ascii
"AGENT_CURSOR_STARTED pid=$($p.Id)"
