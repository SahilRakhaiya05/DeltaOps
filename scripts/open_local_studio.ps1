# Open DeltaOps artifacts in local UiPath Studio (desktop) + print Maestro Case guidance
$ErrorActionPreference = "Continue"
$Root = Split-Path $PSScriptRoot -Parent

$studioCandidates = @(
    "C:\Program Files\UiPathPlatform\Studio\*\UiPath.Studio.exe",
    "${env:ProgramFiles}\UiPath\Studio\UiPath.Studio.exe",
    "${env:ProgramFiles(x86)}\UiPath\Studio\UiPath.Studio.exe"
)

$studioExe = $null
foreach ($pattern in $studioCandidates) {
    $hit = Get-Item $pattern -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
    if ($hit) { $studioExe = $hit.FullName; break }
}

$caseProject = Join-Path $Root "uipath\solution\DeltaOps\DeltaOpsMaestroCase"
$caseplan = Join-Path $caseProject "caseplan.json"
$solutionDir = Join-Path $Root "uipath\solution\DeltaOps"

Write-Host ""
Write-Host "DeltaOps — local UiPath Studio helper" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

if ($studioExe) {
    Write-Host "Found desktop Studio: $studioExe" -ForegroundColor Green
} else {
    Write-Host "Desktop UiPath Studio not found in default paths." -ForegroundColor Yellow
    Write-Host "Install from: https://download.uipath.com/StudioCloud.msi" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "IMPORTANT — Maestro Case vs desktop Studio" -ForegroundColor Yellow
Write-Host "  Maestro Case visual designer = Studio Web (browser, cloud)." -ForegroundColor White
Write-Host "  Desktop Studio opens RPA/API projects; Case canvas is usually Web-only." -ForegroundColor White
Write-Host "  You can still edit caseplan.json locally and sync with: npm run studio:sync" -ForegroundColor White
Write-Host ""

Write-Host "Local project files:" -ForegroundColor Cyan
Write-Host "  Case project:  $caseProject"
Write-Host "  Caseplan JSON: $caseplan"
Write-Host "  Solution:      $solutionDir"
Write-Host ""

if ($studioExe -and (Test-Path (Join-Path $caseProject "project.uiproj"))) {
    Write-Host "Launching desktop Studio with Maestro Case project..." -ForegroundColor Green
    Start-Process -FilePath $studioExe -ArgumentList "`"$(Join-Path $caseProject 'project.uiproj')`""
} elseif ($studioExe) {
    Write-Host "Launching desktop Studio (no case project file found)..." -ForegroundColor Green
    Start-Process -FilePath $studioExe
}

explorer.exe $caseProject | Out-Null

Write-Host ""
Write-Host "If Studio Web fails in browser, try:" -ForegroundColor Cyan
Write-Host "  1. Login at https://cloud.uipath.com (same account as uip login)"
Write-Host "  2. npm run studio:sync"
Write-Host "  3. npm run studio:open"
Write-Host "  4. Use Edge/Chrome, disable ad-blockers for cloud.uipath.com"
Write-Host "  5. Full demo works without Studio Web: npm run start -> http://localhost:8000"
Write-Host ""