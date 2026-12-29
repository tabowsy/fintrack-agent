# install.ps1 — installs packages and creates the Windows scheduled task "BillSync"
# Run it through install.bat (handles the execution policy)
$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Here

function Find-Python {
    $cands = @()
    foreach ($c in @("python", "py")) {
        $cmd = Get-Command $c -ErrorAction SilentlyContinue
        if ($cmd) { $cands += $cmd.Source }
    }
    $cands += @(
        "$env:USERPROFILE\anaconda3\python.exe",
        "$env:USERPROFILE\miniconda3\python.exe",
        "$env:LOCALAPPDATA\anaconda3\python.exe",
        "$env:LOCALAPPDATA\miniconda3\python.exe",
        "C:\ProgramData\anaconda3\python.exe",
        "C:\ProgramData\miniconda3\python.exe"
    )
    foreach ($p in $cands) {
        if ($p -and (Test-Path $p) -and ($p -notlike "*WindowsApps*")) {
            try { & $p -c "import sys; print(sys.version)" | Out-Null; return $p } catch {}
        }
    }
    throw "Python not found. Install Python 3 (python.org or Anaconda) and run this again."
}

$Py = Find-Python
if ((Split-Path -Leaf $Py) -eq "py.exe") {
    $Py = (& $Py -c "import sys; print(sys.executable)").Trim()
}
Write-Host "Using Python: $Py"

Write-Host "Installing packages (keyring, pikepdf, pdfplumber, pymupdf)…"
& $Py -m pip install --upgrade --quiet -r "$Here\requirements.txt"

# Remember the Python path for the .bat files
Set-Content -Path "$Here\data\python_path.txt" -Value $Py -Encoding ASCII -Force

# pythonw.exe runs without a console window
$Pyw = Join-Path (Split-Path -Parent $Py) "pythonw.exe"
if (-not (Test-Path $Pyw)) { $Pyw = $Py }

$Action   = New-ScheduledTaskAction -Execute $Pyw -Argument "-X utf8 `"$Here\bill_sync.py`"" -WorkingDirectory $Here
$Repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 15)
$Triggers = @(
    $Repeat,
    (New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME)
)
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable `
            -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName "BillSync" -Action $Action -Trigger $Triggers -Settings $Settings `
    -Description "Every 15 minutes, decrypts statement PDFs in the inbox and writes CSV (fintrack-agent\bill_decrypt)" -Force | Out-Null

Write-Host ""
Write-Host "Done! Created the scheduled task BillSync: checks the inbox every 15 minutes and at sign-in, and decrypts new statements."
Write-Host "Next: run setup_passwords.bat and enter your statement passwords."
