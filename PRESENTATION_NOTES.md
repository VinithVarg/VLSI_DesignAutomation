# Presentation Notes

## 30-second summary

We are building a general-purpose Verilog agent for the CVDP track. Instead of solving a single RTL problem manually, the system reads a task, edits or generates Verilog, runs verification tools, analyzes failures, and iterates until it improves or reaches a retry limit.

## Problem statement

The project asks whether one AI agent architecture can solve multiple Verilog-related tasks:

- code completion
- RTL generation
- testbench generation
- patching incorrect RTL
- verification through simulation

## Baseline vs final direction

- `vlsi-agent-main` is an earlier FIFO-focused automation baseline
- the NVIDIA benchmark repo is the real project base
- `my-agent/` is where the general-purpose agent is implemented

## Architecture

The agent workflow is:

1. Read the benchmark prompt
2. Inspect RTL, verification, and documentation files
3. Generate or patch Verilog
4. Run compile and simulation checks
5. Feed failures back into the model
6. Retry for several iterations

## Verification story

Success means:

- the design still compiles
- the expected interfaces are preserved
- simulation or harness checks pass

This is important because correctness is based on the benchmark harness, not on whether the code merely looks reasonable.

## What to say your contribution is

Our contribution is designing the agent workflow and integrating model-driven reasoning with the provided benchmark harness. We are turning a static example agent into an iterative Verilog debugging and generation system.

## Honest status line

The benchmark harness and custom agent scaffold are in place. Final evaluation depends on having Docker, Python, and Verilog tools installed locally so the full benchmark can be run.
