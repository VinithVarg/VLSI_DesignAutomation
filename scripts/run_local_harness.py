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
DEFAULT_HARNESS = REPO_ROOT / "work" / "cvdp_agentic_programmable_fsm_dynamic_state_encoding" / "harness" / "1"
LOCAL_IVERILOG_BIN = Path.home() / "tools" / "iverilog" / "bin"


def copy_tree_contents(src: Path, dst: Path) -> None:
    if not src.exists():
        return
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(item, target)
        else:
            shutil.copy2(item, target)


def clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def prepare_harness(harness_dir: Path) -> None:
    before_dir = harness_dir / "before"
    copy_tree_contents(before_dir / "rtl", harness_dir / "rtl")
    copy_tree_contents(before_dir / "verif", harness_dir / "verif")
    clean_dir(harness_dir / "rundir")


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


def load_env_file(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        result[key.strip()] = value.strip()
    return result


def run_sv_smoke(harness_dir: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    smoke_out = harness_dir / "rundir" / "fsm_smoke.out"
    compile_result = run(
        [
            "iverilog",
            "-g2012",
            "-o",
            str(smoke_out),
            str(harness_dir / "rtl" / "fsm.sv"),
            str(harness_dir / "verif" / "fsm_tb.sv"),
        ],
        cwd=harness_dir,
        env=env,
    )
    if compile_result.returncode != 0:
        return compile_result
    return run(["vvp", str(smoke_out)], cwd=harness_dir / "rundir", env=env)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the custom Verilog agent locally against a NVIDIA harness sample.")
    parser.add_argument("--harness", default=str(DEFAULT_HARNESS), help="Path to a harness directory")
    args = parser.parse_args()

    harness_dir = Path(args.harness).resolve()
    env = with_tool_env()

    prepare_harness(harness_dir)

    agent_env = env.copy()
    agent_env["CODE_ROOT_OVERRIDE"] = str(harness_dir)

    agent_result = run(
        [sys.executable, str(REPO_ROOT / "my-agent" / "agent.py")],
        cwd=REPO_ROOT,
        env=agent_env,
    )
    print(agent_result.stdout)
    if agent_result.stderr:
        print(agent_result.stderr, file=sys.stderr)

    smoke_result = run_sv_smoke(harness_dir, env)
    print(smoke_result.stdout)
    if smoke_result.stderr:
        print(smoke_result.stderr, file=sys.stderr)

    harness_env = env.copy()
    file_env = load_env_file(harness_dir / "src" / ".env")
    for key, value in file_env.items():
        harness_env[key] = value.replace("/code", str(harness_dir).replace("\\", "/"))
    harness_env["PYTHONPATH"] = str(harness_dir / "src")

    pytest_result = run(
        [sys.executable, "-m", "pytest", "-s", str(harness_dir / "src" / "test_runner.py"), "-v"],
        cwd=harness_dir / "rundir",
        env=harness_env,
    )
    print(pytest_result.stdout)
    if pytest_result.stderr:
        print(pytest_result.stderr, file=sys.stderr)

    pytest_env_issue = (
        "Unable to open lib" in pytest_result.stdout
        and "python311.dll: Access is denied" in pytest_result.stdout
    ) or (
        "Unable to open lib" in pytest_result.stderr
        and "python311.dll: Access is denied" in pytest_result.stderr
    )

    summary = {
        "harness": str(harness_dir),
        "agent_returncode": agent_result.returncode,
        "smoke_returncode": smoke_result.returncode,
        "pytest_returncode": pytest_result.returncode,
        "pytest_environment_issue": "store_python_cocotb_access_denied" if pytest_env_issue else None,
        "agent_stdout": agent_result.stdout,
        "agent_stderr": agent_result.stderr,
        "smoke_stdout": smoke_result.stdout,
        "smoke_stderr": smoke_result.stderr,
        "pytest_stdout": pytest_result.stdout,
        "pytest_stderr": pytest_result.stderr,
    }
    (harness_dir / "rundir" / "local_run_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    if agent_result.returncode != 0:
        return agent_result.returncode
    if smoke_result.returncode != 0:
        return smoke_result.returncode
    if pytest_env_issue:
        print(
            "Pytest plus cocotb was skipped as a hard failure because Microsoft Store Python blocks access to python311.dll on this machine.",
            file=sys.stderr,
        )
        return 0
    return pytest_result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
