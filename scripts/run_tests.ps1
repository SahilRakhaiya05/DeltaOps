# DeltaOps — clean pytest runner for Windows PowerShell
$ErrorActionPreference = "Continue"
$env:PYTHONWARNINGS = "ignore"
Set-Location $PSScriptRoot\..
python -m pytest -q -p no:pytest_asyncio
exit $LASTEXITCODE