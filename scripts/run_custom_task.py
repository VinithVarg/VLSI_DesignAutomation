#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
CUSTOM_ROOT = REPO_ROOT / "work" / "custom_runs"
LOCAL_IVERILOG_BIN = Path.home() / "tools" / "iverilog" / "bin"


def with_tool_env() -> dict[str, str]:
    env = os.environ.copy()
    if LOCAL_IVERILOG_BIN.exists():
        env["PATH"] = str(LOCAL_IVERILOG_BIN) + os.pathsep + env.get("PATH", "")
    return env


def run(command: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    resolved = list(command)
    executable = shutil.which(resolved[0], path=env.get("PATH"))
    if executable is not None:
        resolved[0] = executable
    print(f"\n[run] {' '.join(resolved)}")
    return subprocess.run(resolved, cwd=cwd, env=env, text=True, capture_output=True, check=False)


def init_workspace(workspace: Path, module_name: str, prompt: str) -> None:
    if workspace.exists():
        shutil.rmtree(workspace)
    (workspace / "rtl").mkdir(parents=True)
    (workspace / "verif").mkdir()
    (workspace / "docs").mkdir()
    (workspace / "rundir").mkdir()

    prompt_data = {
        "system_message": (
            "You are an RTL engineer. Generate or modify synthesizable Verilog/SystemVerilog "
            "to satisfy the user prompt. Put the design in /code/rtl. "
            "If creating a new module, use the requested module name."
        ),
        "prompt": prompt,
    }
    (workspace / "prompt.json").write_text(json.dumps(prompt_data, indent=2), encoding="utf-8")

    # Give the agent a starting filename to target even for greenfield prompts.
    starter = (
        f"module {module_name} (\n"
        f");\n"
        f"endmodule\n"
    )
    (workspace / "rtl" / f"{module_name}.sv").write_text(starter, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the agent on a custom prompt such as a 4-bit adder.")
    parser.add_argument("--name", required=True, help="Short run folder name, for example adder4")
    parser.add_argument("--module", required=True, help="Module name to generate, for example adder4")
    parser.add_argument("--prompt", required=True, help="Prompt describing the RTL task")
    args = parser.parse_args()

    workspace = CUSTOM_ROOT / args.name
    init_workspace(workspace, args.module, args.prompt)

    env = with_tool_env()
    agent_env = env.copy()
    agent_env["CODE_ROOT_OVERRIDE"] = str(workspace)

    result = run(
        [sys.executable, str(REPO_ROOT / "my-agent" / "agent.py")],
        cwd=REPO_ROOT,
        env=agent_env,
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)

    summary = {
        "workspace": str(workspace),
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "rtl_files": [str(p.relative_to(workspace)) for p in sorted((workspace / "rtl").rglob("*")) if p.is_file()],
    }
    (workspace / "rundir" / "custom_run_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
