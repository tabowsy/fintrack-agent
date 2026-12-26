# install.ps1 — 安裝套件 + 建立 Windows 工作排程「BillSync」
# 用 install.bat 執行即可（會自動處理執行原則）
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
    throw "找不到 Python。請先安裝 Python 3（python.org 或 Anaconda）再執行一次。"
}

$Py = Find-Python
if ((Split-Path -Leaf $Py) -eq "py.exe") {
    $Py = (& $Py -c "import sys; print(sys.executable)").Trim()
}
Write-Host "使用 Python：$Py"

Write-Host "安裝套件（keyring、pikepdf、pdfplumber）…"
& $Py -m pip install --upgrade --quiet -r "$Here\requirements.txt"

# 記下 Python 路徑，給 .bat 用
Set-Content -Path "$Here\data\python_path.txt" -Value $Py -Encoding ASCII -Force

# 沒有黑色視窗的 pythonw.exe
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
    -Description "每 15 分鐘解密 inbox 裡的帳單 PDF，輸出 CSV（fintrack-agent\bill_decrypt）" -Force | Out-Null

Write-Host ""
Write-Host "完成！已建立工作排程「BillSync」：每 15 分鐘和每次登入時檢查 inbox，有新帳單就解密。"
Write-Host "下一步：執行 setup_passwords.bat 輸入各家帳單密碼。"
