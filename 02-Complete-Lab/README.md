# GH-600 Complete Lab

Do the labs in order. Each lab covers one exam domain and builds on the previous one.

| Lab | Exam domain (weight) | Phases | Time |
|---|---|---|---|
| [Lab 0: Setup](Lab-0-Setup.md) | | 0 | 30 min |
| [Lab 1: Agent architecture and the SDLC](Lab-1-Agent-Architecture-and-SDLC.md) | Prepare agent architecture and SDLC processes (15–20%) | 1–5 | 75 min |
| [Lab 2: Tools, MCP and the agent's environment](Lab-2-Tools-MCP-and-Environment.md) | Implement tool use and environment interaction (20–25%) | 6–10 | 2 h |
| [Lab 3: Memory, state and drift](Lab-3-Memory-and-State.md) | Manage memory, state, and execution (10–15%) | 11–12 | 45 min |
| [Lab 4: Evaluation, failure analysis and tuning](Lab-4-Evaluation-and-Tuning.md) | Perform evaluation, error analysis, and tuning (15–20%) | 13–14 | 1 h |
| [Lab 5: Multi-agent coordination](Lab-5-Multi-Agent-Coordination.md) | Orchestrate multi-agent coordination (15–20%) | 15–16 | 75 min |
| [Lab 6: Guardrails and accountability](Lab-6-Guardrails-and-Accountability.md) | Implement guardrails and accountability (10–15%) | 17–18 | 1 h |

## What is in this folder

| Path | What it is |
|---|---|
| `Lab-*.md` | The lab guide |
| `agentic-ops-lab/` | The starter repository. Copy it to `C:\labs\agentic-ops-lab` in Lab 0 |
| `solutions/` | Every file the lab asks you to create, finished, at the same path as in the repository (index: `INDEX.md`) |
| `INSTRUCTOR-ANSWER-KEY.md` | Answers to the exercises, expected results per phase, and fixes for common problems |

## Every configuration file in the lab, and who reads it

| File | Read by | Created in |
|---|---|---|
| `.github/ISSUE_TEMPLATE/agent-task.yml` | GitHub (issue form) | Phase 1 |
| `AGENTS.md` | Copilot in VS Code, Copilot CLI, Copilot cloud agent | Phases 2, 8, 11, 15, 17 |
| `.github/copilot-instructions.md` | Every Copilot surface | Starter repo |
| `.github/agents/*.agent.md` | Copilot in VS Code and on GitHub, when that agent is selected | Phases 3, 7, 16 |
| `plans/<task>.md` | The implementer and cloud agent; CI drift check | Phases 4, 10, 12, 13, 15 |
| `.github/workflows/ci.yml` | GitHub Actions | Starter repo |
| `.mcp.json` | Copilot in VS Code | Phase 7 |
| `.github/workflows/copilot-setup-steps.yml` | Copilot cloud agent (sessions on Actions) | Phase 8 |
| `.github/workflows/assign-to-copilot.yml` | GitHub Actions | Phase 9 |
| `.github/instructions/redact.instructions.md` | Copilot in VS Code, cloud agent, code review | Phase 14 |
| `CHANGELOG.md` | Agents write it; reviewers read it | Phase 15 |
| `.github/CODEOWNERS` | GitHub, on pull requests | Phase 18 |
| `.github/hooks/policy.json`, `policy.py` | Copilot in VS Code (preview), Copilot CLI, cloud agent | Phase 18 |
| `.github/workflows/deploy.yml` | GitHub Actions, with the `production` environment | Phase 18 |
