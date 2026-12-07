$ErrorActionPreference = "Stop"

$dist = "C:\Users\chana\msime-custom\dist"
$targetDir = "C:\Program Files\metasequoiaime\server"
$backupDir = Join-Path $targetDir "backup_v0.15.0"
$resultFile = Join-Path $dist "deploy_result.txt"

if (Test-Path $resultFile) { Remove-Item $resultFile -Force }

if (-not (Test-Path (Join-Path $dist "MetasequoiaImeServer.exe"))) {
    throw "Built MetasequoiaImeServer.exe not found in $dist"
}

foreach ($procName in @("MetasequoiaImeWatchdog", "MetasequoiaImeServer", "MetasequoiaImeSettings")) {
    Get-Process -Name $procName -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
}
Start-Sleep -Seconds 2

if (-not (Test-Path $backupDir)) {
    New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
    Copy-Item (Join-Path $targetDir "MetasequoiaImeServer.exe") $backupDir -Force
    Get-ChildItem $targetDir -Filter "*.dll" | ForEach-Object {
        Copy-Item $_.FullName $backupDir -Force
    }
}

Copy-Item (Join-Path $dist "MetasequoiaImeServer.exe") $targetDir -Force
Get-ChildItem $dist -Filter "*.dll" | ForEach-Object {
    Copy-Item $_.FullName $targetDir -Force
}

$deployed = Get-Item (Join-Path $targetDir "MetasequoiaImeServer.exe")
@(
    "OK"
    "Path=$($deployed.FullName)"
    "Length=$($deployed.Length)"
    "LastWriteTime=$($deployed.LastWriteTime.ToString('o'))"
) | Set-Content -Path $resultFile -Encoding UTF8
