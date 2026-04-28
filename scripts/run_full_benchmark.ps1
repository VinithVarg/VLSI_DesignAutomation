$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

$env:OPENAI_USER_KEY = [Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\.codex\auth.json"))
$env:OPENAI_MODEL = "gpt-5.4"
$env:PYTHONIOENCODING = "utf-8"
$env:DOCKER_TIMEOUT_AGENT = "1200"

# Avoid broken permissions in the default user Docker config by using a repo-local config folder.
$env:DOCKER_CONFIG = Join-Path $repoRoot ".docker_local"
New-Item -ItemType Directory -Force -Path $env:DOCKER_CONFIG | Out-Null

Remove-Item -LiteralPath .\work\report.json, .\work\raw_result.json, .\work\report.txt -ErrorAction SilentlyContinue -Force

Write-Host "Building Docker agent image..." -ForegroundColor Cyan
docker --config $env:DOCKER_CONFIG build -f .\my-agent\Dockerfile-base -t example-agent-base .\my-agent
docker --config $env:DOCKER_CONFIG build -f .\my-agent\Dockerfile-agent -t example-agent --no-cache .\my-agent

Write-Host "Running full NVIDIA benchmark (30 cases)..." -ForegroundColor Cyan
python .\run_benchmark.py -f .\dataset\hackathon-agentic-obfuscated_final_corrected.jsonl -l -g example-agent --force-agentic-include-harness

Write-Host "Generating report..." -ForegroundColor Cyan
python .\run_reporter.py .\work\report.json -o .\work\report.txt
Get-Content .\work\report.txt

Write-Host ""
Write-Host "Done. Main outputs:" -ForegroundColor Green
Write-Host "  work\report.json"
Write-Host "  work\raw_result.json"
Write-Host "  work\report.txt"
