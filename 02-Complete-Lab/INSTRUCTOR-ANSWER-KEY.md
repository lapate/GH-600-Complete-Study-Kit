# Instructor answer key: GH-600 Complete Lab

Use with the lab guide (`Lab-0-Setup.md` to `Lab-6-Guardrails-and-Accountability.md`).
`scripts/labcheck.py <phase>` is the objective check for every phase. `labcheck.py 18` re-checks
the whole service at the end.

## Expected result per phase

| Phase | Check | What must be true |
|---|---|---|
| 0 | `labcheck 0` | `.venv` works, pytest installed, repository on GitHub, 16 tests skipped |
| 1 | `labcheck 1` | Issue form with goal, inputs, steps, files, success, out_of_scope (5+ required) |
| 2 | `labcheck 2` | `AGENTS.md` with Scope, Plan before acting, When unsure, Definition of done |
| 3 | `labcheck 3` | planner has no `edit` or `execute`; implementer works only from `plans/` |
| 4 | `labcheck 4` | Valid `plans/ingest.md`; 4 ingest tests pass; every step ticked; drift check PASS |
| 5 | `labcheck 5` | Setup and ingest merged to `main` through pull requests; branches deleted |
| 6 | `labcheck 6` | Behaviour test only: planner refused to create a file; `git push` was skipped |
| 7 | `labcheck 7` | `.mcp.json` uses `/mcp/readonly` and an explicit list of read tools; planner has `github/*` |
| 8 | `labcheck 8` | Setup steps job named `copilot-setup-steps`, timeout at most 59; escalation rule in `AGENTS.md` |
| 9 | `labcheck 9` | Assign workflow uses the label, `copilot-swe-agent[bot]`, the secret and `custom_agent: implementer` |
| 10 | `labcheck 10` | Config on `main`; classify (built by the cloud agent) passes 2 tests |
| 11 | `labcheck 11` | Memory and state rules in `AGENTS.md` |
| 12 | `labcheck 12` | Valid `plans/route.md`, all steps ticked, route test passes, drift check PASS |
| 13 | `labcheck 13` | Valid `plans/redact.md`, 3 redact tests pass, drift check PASS |
| 14 | `labcheck 14` | `redact.instructions.md` with `applyTo: "src/incidentd/redact.py"`; redact still passes after the revert |
| 15 | `labcheck 15` | api and export pass (3 tests each); two changelog lines; multi-agent rules |
| 16 | `labcheck 16` | Reviewer agent removed from `main` but visible in Git history; retirement in the changelog |
| 17 | `labcheck 17` | Autonomy levels table in `AGENTS.md` |
| 18 | `labcheck 18` | CODEOWNERS on L3 paths only; hook denies force push and `.github/` edits and allows tests; deploy uses `production`; all 16 tests pass |

## Exercise answers

### Phase 4: plan validation

A plan fails validation if any of these is true: Files to change lists a test or spec file; a step
says "implement the module" (too big to check); Success criteria says "tests pass" without the
command and "0 skipped"; Risks and open questions has an unanswered question.

### Phase 14: root cause

Context. The agent was not given the spec and nothing marked `redact.py` as special, so it could not
know the SSN pattern was required. The fix is context: the path-specific instruction file.

More practice (the exam uses scenarios like these):

| Scenario | Root cause |
|---|---|
| The log shows the agent ran `pip install requests`; the firewall blocked it and the task failed | Environment (network). Fix the allowlist or remove the need for the package |
| The plan quotes the severity matrix correctly, but the code checks SEV3 keywords before SEV1 | Reasoning error |
| The agent called `issue_write` to "save notes" in the issue instead of updating the plan file | Tool misuse. Remove the write tool; say where notes go |
| Setup steps install Python 3.8; the code uses 3.10 syntax and fails to import | Environment |
| The agent was given last month's spec file from an old branch | Context (stale) |

### Phase 16: post-hoc analysis (example answers)

1. Usually export finishes first: it is the smaller task. Durations are in the Agents tab.
2. Typically two or three commits each: the plan, the code, sometimes a fix after the tests.
3. Answer from the pull request timelines. Any `@copilot` comment counts as a human retry.
4. `CHANGELOG.md`: both agents correctly added a line under `## Unreleased`, at the same position.
   The overlap was expected; the fix is merge order plus conflict resolution, or giving each task a separate file.

### Phase 17: risk classification

| # | Action | Operational | Security | Compliance | Level |
|---|---|---|---|---|---|
| a | Fix a docstring typo | Low | Low | Low | L1 |
| b | Add a changelog line | Low | Low | Low | L1 |
| c | Change classify keywords | Medium (misroutes incidents) | Low | Low | L2 |
| d | Change a redact pattern | Medium | Medium | High (personal data) | L3 |
| e | Edit `ci.yml` | Medium | High (workflows hold tokens; checks can be removed) | Medium | L3 |
| f | Add a third-party package | Medium | High (supply chain) | Medium (licence) | L3 |
| g | Delete `plans/` | Low | Low | High (audit trail) | L3 |
| h | Deploy to production | High | Medium | Medium | L3 (environment approval) |

## Fixes for common problems

| Problem | Fix |
|---|---|
| `python` is not recognized | Install Python 3.10+ with **Add python.exe to PATH**, restart VS Code |
| `No module named pytest` | You ran plain `python`. Use `.venv\Scripts\python.exe -m pytest` |
| planner or implementer missing from the agent picker | Check the files are in `.github/agents/` and end in `.agent.md`; run **Developer: Reload Window**; Session Target must be **Copilot** |
| MCP server will not start | **Chat: Open Customizations** > **MCP Servers** > **github** > show output. Check the JSON with `labcheck 7`; sign in again with **Authenticate** |
| Assign workflow fails with 401 or 403 | The secret is missing or the token lacks a permission or this repository (Phase 9 step 2) |
| Assign workflow fails with 404 or 422 | The assignment API is in preview and may not be enabled for your account. Assign by hand in the issue sidebar |
| No **Copilot** in the Assignees list | Your plan does not include the cloud agent, or it is turned off by policy |
| **Approve and run workflows** not shown | Workflow approval for Copilot is turned off in **Settings > Copilot > Cloud agent**; checks run by themselves |
| **ci / scope** fails on an agent pull request | The agent changed a file that is not in its plan. Ask it to remove the change, or approve an updated plan |
| `git branch -d` says "not fully merged" | The pull request was squash-merged. Use `git branch -D <branch>` |
| Hook does not block anything | Folder not trusted; `chat.useHooks` set to `false`; reload the window. Hooks are preview in VS Code |
| Every tool call is blocked | The hook command cannot start. Rename `policy.json` to `policy.json.off`, fix the path, rename it back |
| Direct push to `main` is not rejected | The ruleset is not **Active**, or `main` is not a target |
