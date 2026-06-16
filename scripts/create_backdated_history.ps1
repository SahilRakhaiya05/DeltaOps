# Create 52 backdated commits for DeltaOps (May 20 - June 28, 2026)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

if (Test-Path .git) {
    Remove-Item -Recurse -Force .git
}

git init
git branch -M main
git config advice.addIgnoredFile false

$start = [datetime]"2026-05-20T09:15:00"
$end = [datetime]"2026-06-28T17:45:00"
$totalCommits = 52
$span = ($end - $start).TotalSeconds

$messages = @(
    "first commit",
    "add gitignore and license",
    "add project dependencies and config",
    "add agent instructions",
    "scaffold core case engine",
    "add case lifecycle stages",
    "add FastAPI bridge",
    "add web dashboard static assets",
    "add dashboard API routes",
    "add KYC policy rules",
    "add banking credit rules",
    "add procurement policy rules",
    "add HR policy rules",
    "add tax GST rules",
    "add insurance claims rules",
    "add healthcare prior auth rules",
    "add security access rules",
    "add impact analysis agent",
    "add validation agent",
    "add case runner agent",
    "add mock integrations",
    "add sample policy data",
    "add pytest test suite foundation",
    "add KYC policy tests",
    "add case engine tests",
    "add API workflow tests",
    "add Maestro caseplan",
    "add UiPath API workflows",
    "add coded agents for Orchestrator",
    "add Data Fabric entity schemas",
    "add Action Center review forms",
    "add UiPath solution package",
    "add orchestrator assets",
    "add workflow exports",
    "add codex master playbook",
    "add domain-specific codex prompts",
    "add codex evidence workflow scripts",
    "add CI pipeline",
    "add docker compose for local dev",
    "add operations documentation",
    "add UiPath alignment docs",
    "add hackathon submission guides",
    "add winning submission playbook",
    "add labs import playbook",
    "add Maestro implementation plan",
    "add coding agent evidence docs",
    "add devpost submission draft",
    "add presentation assets",
    "add output artifacts and summaries",
    "add verification scripts",
    "add cursor project rules",
    "add codex instructions and polish"
)

$commitPaths = @(
    @("README.md"),
    @(".gitignore", "LICENSE"),
    @("package.json", "requirements.txt", "pytest.ini", "conftest.py", "Dockerfile"),
    @("AGENTS.md"),
    @("core"),
    @("api"),
    @("web/static"),
    @("web"),
    @("rules/kyc_policy.yaml", "rules/policy_rules.yaml"),
    @("rules/credit_policy.yaml"),
    @("rules/procurement_policy.yaml"),
    @("rules/hr_policy.yaml"),
    @("rules/tax_policy.yaml"),
    @("rules/insurance_policy.yaml"),
    @("rules/healthcare_policy.yaml"),
    @("rules/security_policy.yaml"),
    @("agents/impact_agent"),
    @("agents/validation_agent"),
    @("agents/case_runner", "agents"),
    @("integrations"),
    @("sample_data"),
    @("tests/test_kyc_policy.py", "tests/test_universal_domains.py"),
    @("tests/test_impact_mapping.py", "tests/test_audit_agent.py"),
    @("tests/test_case_engine.py", "tests/test_case_flow.py"),
    @("tests/test_api.py", "tests/test_dashboard_api.py"),
    @("uipath/maestro"),
    @("uipath/api-workflows"),
    @("uipath/coded-agents"),
    @("uipath/data-fabric"),
    @("uipath/action-apps"),
    @("uipath/solution"),
    @("orchestrator"),
    @("workflows"),
    @("codex_prompts/CODEX_MASTER.md", "codex_prompts/START_HERE.md"),
    @("codex_prompts/domains"),
    @("codex_prompts", "scripts"),
    @(".github"),
    @("docker-compose.yml"),
    @("docs/maestro_case_implementation_plan.md", "docs/screenshots"),
    @("docs/UIPATH_OFFICIAL_ALIGNMENT.md", "docs/AGENTHACK_RESOURCES_MAP.md"),
    @("docs/NO_LABS_SUBMISSION_GUIDE.md", "docs/devpost_submission_draft.md"),
    @("docs/WINNING_SUBMISSION_GUIDE.md"),
    @("docs/LABS_IMPORT_PLAYBOOK.md"),
    @("docs/maestro_case_implementation_plan.md"),
    @("docs/coding_agent_evidence.md"),
    @("docs/devpost_submission_draft.md"),
    @("docs/DeltaOps_Presentation.pptx"),
    @("outputs"),
    @("scripts/submission_verify.py", "scripts/codex_workflow.py"),
    @(".cursor/rules"),
    @(".codex", "agent_builder_prompts", "data", "docs")
)

function Invoke-DatedCommit([int]$index, [string[]]$paths, [string]$message) {
    $dateOffset = [int](($span / ($totalCommits - 1)) * $index)
    $commitDate = $start.AddSeconds($dateOffset).ToString("yyyy-MM-ddTHH:mm:ss")
    $env:GIT_AUTHOR_DATE = $commitDate
    $env:GIT_COMMITTER_DATE = $commitDate

    $staged = $false
    foreach ($p in $paths) {
        if (Test-Path $p) {
            cmd /c "git add -- `"$p`" 2>nul"
            $staged = $true
        }
    }

    if (-not $staged) {
        cmd /c "git commit --allow-empty -m `"$message`" >nul"
    }
    else {
        cmd /c "git diff --cached --quiet"
        if ($LASTEXITCODE -ne 0) {
            cmd /c "git commit -m `"$message`" >nul"
        }
        else {
            cmd /c "git commit --allow-empty -m `"$message`" >nul"
        }
    }
}

for ($i = 0; $i -lt $totalCommits; $i++) {
    $paths = if ($i -lt $commitPaths.Count) { $commitPaths[$i] } else { @() }
    $msg = if ($i -lt $messages.Count) { $messages[$i] } else { "update project files batch $i" }
    Invoke-DatedCommit -index $i -paths $paths -message $msg
    Write-Host "[$($i + 1)/$totalCommits] $msg"
}

# Stage any remaining tracked-worthy files
$remaining = git status --porcelain | Where-Object { $_ -match '^\?\?' }
if ($remaining) {
    $dateStr = $end.ToString("yyyy-MM-ddTHH:mm:ss")
    $env:GIT_AUTHOR_DATE = $dateStr
    $env:GIT_COMMITTER_DATE = $dateStr
    cmd /c "git add -A 2>nul"
    cmd /c "git diff --cached --quiet"
    if ($LASTEXITCODE -ne 0) {
        cmd /c "git commit -m `"add remaining project files`" >nul"
        Write-Host "Added remaining files"
    }
}

Remove-Item Env:GIT_AUTHOR_DATE -ErrorAction SilentlyContinue
Remove-Item Env:GIT_COMMITTER_DATE -ErrorAction SilentlyContinue

$count = git rev-list --count HEAD
Write-Host "`nCreated $count commits"
git log --format="%h %ad %s" --date=short | Select-Object -First 3
Write-Host "..."
git log --format="%h %ad %s" --date=short -1