$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot | Split-Path -Parent)

python .\scripts\run_custom_task.py --name adder4 --module adder4 --prompt "Write a synthesizable Verilog module named adder4 for a 4-bit adder with inputs a[3:0], b[3:0], cin and outputs sum[3:0], cout."

Write-Host ""
Write-Host "Generated file:" -ForegroundColor Green
Write-Host "  work\custom_runs\adder4\rtl\adder4.sv"
Write-Host "Summary:" -ForegroundColor Green
Write-Host "  work\custom_runs\adder4\rundir\custom_run_summary.json"
