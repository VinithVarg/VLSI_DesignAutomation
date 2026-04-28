# General-Purpose Verilog Agent for CVDP

This repository is the benchmark base for your project. The actual assignment goal is not a FIFO-only generator, but a general-purpose Verilog agent that can handle multiple RTL tasks in the CVDP track:

- Verilog code completion
- RTL generation from specs
- Testbench generation
- RTL fixing or patching
- Verification-oriented tasks

The benchmark harness already provides the dataset, work directories, and scoring flow. Your main contribution goes in `my-agent/`.

## Project framing

Use this repo as:

- the official benchmark and harness
- the place where your Dockerized agent runs
- the source of your evaluation results

Use `vlsi-agent-main` only as a background reference for ideas from your teammate's FIFO baseline. It is not the right repo root for the final general-purpose agent.

## Repo layout

- `dataset/`: benchmark tasks in JSONL form
- `my-agent/`: your real custom agent implementation
- `work/`: per-problem working environments and harness examples
- `run_benchmark.py`: batch runner
- `run_reporter.py`: results summary

## What `my-agent/` does

The provided `my-agent/agent.py` is an iterative scaffold:

1. Read `/code/prompt.json`
2. Inspect `/code/rtl`, `/code/verif`, and `/code/docs`
3. Run local checks with `iverilog` and `vvp` when available
4. Call Codex CLI to propose RTL edits
5. Apply edits, retry, and save logs
6. Write a final patch under `/code/rundir/final.patch`

This gives you a real agent workflow:

`prompt -> inspect -> edit -> verify -> retry`

The agent now also supports local execution outside Docker by honoring `CODE_ROOT_OVERRIDE`.

## Authentication approach

This setup is prepared for Codex CLI auth instead of direct paid API usage.

The intended flow is:

1. Sign in locally with `codex login`
2. Export your local `~/.codex/auth.json` as base64
3. Pass it into the agent container using `OPENAI_USER_KEY`

Treat `auth.json` like a password. Never commit it.

Important:

- `OPENAI_USER_KEY` in this repo is used for Codex CLI authentication inside the Dockerized agent.
- It is not the same thing as an OpenAI SDK API key.
- If you want benchmark-side subjective scoring, provide a real `OPENAI_API_KEY` and set `ENABLE_SUBJECTIVE_SCORING=true`.

## Local setup

### 1. Install Python dependencies

Windows PowerShell:

```powershell
python -m venv agent_env
agent_env\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Install Docker Desktop

Docker is still useful for the original NVIDIA benchmark flow, but this repo also includes a local runner so you can develop and verify without waiting on Docker setup.

### 3. Build your agent

PowerShell:

```powershell
Set-Location my-agent
.\build_agent.ps1
Set-Location ..
```

If you prefer Git Bash or WSL, `build_agent.sh` is also included.

### 4. Run the benchmark

```powershell
python .\run_benchmark.py -f .\dataset\hackathon-agentic-obfuscated_final_corrected.jsonl -l -g example-agent
python .\run_reporter.py .\work\report.json
```

## Local sample verification

This repo includes a local no-Docker verification path for the provided NVIDIA sample datapoint.

It will:

1. restore the clean sample RTL and testbench from `before/`
2. run `my-agent/agent.py` against the harness directory
3. run the sample pytest plus cocotb harness locally

Command:

```powershell
python .\scripts\run_local_harness.py
```

The run summary is written to:

`work/cvdp_agentic_programmable_fsm_dynamic_state_encoding/harness/1/rundir/local_run_summary.json`

The local runner uses `iverilog` and `vvp`. On this machine they were installed to:

`C:\Users\samar\tools\iverilog\bin`

If you use the Microsoft Store Python build, the cocotb part of the harness may fail to load `python311.dll`. The script treats that as an environment issue and still verifies the sample with the plain Verilog testbench.

## Running your own prompt

You can also ask the agent for a custom design task such as a 4-bit adder:

```powershell
python .\scripts\run_custom_task.py --name adder4 --module adder4 --prompt "Write a synthesizable Verilog module named adder4 for a 4-bit adder with inputs a[3:0], b[3:0], cin and outputs sum[3:0], cout."
```

Generated RTL will be written under:

`work/custom_runs/adder4/rtl/`

The run summary will be written under:

`work/custom_runs/adder4/rundir/custom_run_summary.json`

## Running the full NVIDIA benchmark

The full benchmark dataset in this repo contains 30 cases:

`dataset/hackathon-agentic-obfuscated_final_corrected.jsonl`

Use this helper script from PowerShell:

```powershell
.\scripts\run_full_benchmark.ps1
```

Main outputs:

- `work/report.json`
- `work/raw_result.json`
- `work/report.txt`

## Presentation guidance

The honest and strong way to present this project is:

- `vlsi-agent-main` was the early FIFO baseline
- this NVIDIA repo is the actual benchmark harness
- your contribution is extending it into an OpenAI or Codex-driven iterative Verilog agent
- success is measured by harness pass rate, not by code style alone

## Current machine constraints

On the machine where this repo was prepared, `docker`, `python`, and `iverilog` were not yet on PATH, so the code scaffolding is ready but local execution still depends on tool installation.
