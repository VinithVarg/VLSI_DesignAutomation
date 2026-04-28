#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent

TASKS = [
    {
        "name": "cpu_pipeline_skeleton",
        "module": "cpu_top",
        "prompt": (
            "Design a synthesizable SystemVerilog CPU pipeline skeleton with top module cpu_top. "
            "Include a top-level datapath and clear submodules for program counter, instruction decode, "
            "register file, ALU, and control. The design should be modular, compile cleanly, and expose "
            "clock, reset, instruction input, data input, write enable, output result, and valid output. "
            "Generate the full RTL including the top level and any necessary submodules under rtl."
        ),
    },
    {
        "name": "matrix96_argmax_accelerator",
        "module": "matmul_argmax_top",
        "prompt": (
            "Create synthesizable SystemVerilog for a hierarchical accelerator top module named "
            "matmul_argmax_top that performs tiled 96x96 matrix multiplication followed by argmax reduction. "
            "Generate a realistic architecture skeleton with submodules for controller, tile MAC array, "
            "accumulator memory interface, and argmax reducer. Include all required RTL files under rtl "
            "and make the design compile even if the datapath is simplified."
        ),
    },
    {
        "name": "gcn_inference_skeleton",
        "module": "gcn_top",
        "prompt": (
            "Generate a compile-clean hierarchical SystemVerilog design for a graph convolution network "
            "inference accelerator with top module gcn_top. Include submodules for feature loader, "
            "sparse aggregation engine, weight application block, activation block, and output argmax. "
            "Produce the top level and supporting submodules under rtl with consistent interfaces."
        ),
    },
]


def run_task(task: dict[str, str]) -> dict[str, object]:
    command = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "run_custom_task.py"),
        "--name",
        task["name"],
        "--module",
        task["module"],
        "--prompt",
        task["prompt"],
    ]
    result = subprocess.run(
        command,
        cwd=REPO_ROOT,
        env={**os.environ, "ENABLE_ARCHITECTURE_PLANNING": "1"},
        text=True,
        capture_output=True,
        check=False,
    )
    return {
        "task": task["name"],
        "module": task["module"],
        "returncode": result.returncode,
        "stdout_tail": result.stdout[-4000:],
        "stderr_tail": result.stderr[-4000:],
    }


def main() -> int:
    results = [run_task(task) for task in TASKS]
    out_path = REPO_ROOT / "work" / "custom_runs" / "large_suite_summary.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    for result in results:
        print(json.dumps(result, indent=2))

    return 0 if all(result["returncode"] == 0 for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
