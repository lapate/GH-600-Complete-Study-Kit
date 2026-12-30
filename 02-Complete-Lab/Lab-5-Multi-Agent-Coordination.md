# Lab 5: Multi-agent coordination (about 75 minutes)

Exam domain: **Orchestrate multi-agent coordination (15–20%)**

| File or setting | Who reads it | Phase |
|---|---|---|
| `AGENTS.md`, section Multi-agent work | Every agent, on every task | 15 |
| `CHANGELOG.md` | Agents write to it; reviewers and auditors read it | 15, 16 |
| `scripts/check_overlap.py` | You, while several agent branches are open | 15 |
| `.github/agents/reviewer.agent.md` (added, then retired) | Copilot, when you pick that agent | 16 |

---

## Phase 15: Run two agents in parallel, isolated, and resolve a conflict (45 min)

**Exam skills:** Apply an orchestration pattern to coordinate multiple agents. Configure agent isolation
for parallel execution. Detect and resolve agent conflicts, including overlapping code changes,
duplicated effort, and contradictory outputs. Document key decisions, handoffs, and outcomes across agents.

| Pattern | How it works | In this lab |
|---|---|---|
| Sequential (pipeline) | Each agent's output is the next one's input | Lab 1: planner, then implementer |
| Parallel fan-out / fan-in | Independent tasks run at once; results are merged | This phase |
| Coordinator and workers | One coordinator splits work and integrates results | You are the coordinator |
| Handoff | Work moves to another agent with a summary | The plan file is the handoff |

### Do it

1. Add the coordination rules:
   ```powershell
   git switch main
   git pull
   git switch -c feature/multi-agent-rules
   ```
   Paste this at the end of `AGENTS.md`:
   ```markdown
   ## Multi-agent work
   - One task = one branch = one plan file. Do not edit another task's plan or files.
   - Add one line to `CHANGELOG.md` under `## Unreleased`: `- <task>: <one-line outcome> (#<issue>)`.
   ```
   Create `CHANGELOG.md` at the repository root with exactly:
   ```markdown
   # Changelog

   ## Unreleased
   ```
   Ship the branch with the message `Multi-agent rules and changelog`.
2. Create two issues with the **Agent task** form:

   | Field | Issue A | Issue B |
   |---|---|---|
   | Title | `[agent] Build api` | `[agent] Build export` |
   | Goal | `Store.create_incident` runs the full pipeline; get and list work. | Incidents can be exported as CSV. |
   | Inputs | `specs/product/api.spec.md`, `specs/product/incident-service.spec.md` | `specs/product/export.spec.md` |
   | Steps for the agent | 1. Write `plans/api.md` and commit it. 2. Implement `Store`. 3. Add a line to `CHANGELOG.md`. 4. Run the api tests and the drift check. | 1. Write `plans/export.md` and commit it. 2. Implement `to_csv`. 3. Add a line to `CHANGELOG.md`. 4. Run the export tests and the drift check. |
   | Outputs (files to change) | `src/incidentd/api.py`, `CHANGELOG.md` | `src/incidentd/export.py`, `CHANGELOG.md` |
   | Success criteria | `python -m pytest -q tests/test_api.py`: 3 passed, 0 skipped. `python scripts/check_scope.py` prints PASS. | `python -m pytest -q tests/test_export.py`: 3 passed, 0 skipped. `python scripts/check_scope.py` prints PASS. |
   | Out of scope | Other modules, tests, specs, new dependencies | Other modules, tests, specs, new dependencies |
3. Add the label `agent-ready` to both issues, one right after the other. Expected: two workflow runs,
   two draft pull requests, and two sessions in the repository's **Agents** tab running at the same time.
   Isolation: each agent has its own `copilot/...` branch, its own machine and its own plan file, and the
   two tasks change different source files.
4. When each session finishes, click **Approve and run workflows** on its pull request.
5. Detect the overlap. In VS Code:
   ```powershell
   .venv\Scripts\python.exe scripts\check_overlap.py
   ```
   Expected: `OVERLAP` with `CHANGELOG.md` changed by both `copilot/...` branches. Both agents followed the
   rule and added a line in the same place.
6. Resolve it. Review and merge the **export** pull request first (Ready for review > Merge > Confirm).
   The **api** pull request now says **This branch has conflicts that must be resolved**:
   1. Click **Resolve conflicts**.
   2. In `CHANGELOG.md`, keep both lines and delete the `<<<<<<<`, `=======` and `>>>>>>>` lines.
   3. **Mark as resolved** > **Commit merge**. Wait for green checks, then merge.

   Another way: comment `@copilot Merge main into this branch and resolve the CHANGELOG.md conflict by keeping both lines.`
7. In VS Code:
   ```powershell
   git switch main
   git pull
   git fetch --prune
   ```

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 15
```

### Know for the exam

| Conflict | How to detect it | How to resolve it |
|---|---|---|
| Overlapping code changes | Two branches change the same file (`check_overlap.py`, merge conflicts) | Merge one first, update the other from main, re-test; better, give tasks disjoint files |
| Duplicated effort | Two agents assigned the same task | One issue per task, assigned once; check open pull requests before dispatching |
| Contradictory outputs | Two agents disagree (for example on a rule) | The spec and tests decide; a human makes the call and records it as a decision |

- Isolation options: the cloud agent gives each task its own branch and machine. In VS Code, Copilot sessions
  run in the background, and **New Worktree** gives a session its own Git worktree (uncommitted files are not
  copied into it).
- Document decisions and handoffs where reviewers already look: plan files, pull request descriptions, `CHANGELOG.md`.

---

## Phase 16: Observe, recover, and manage the agents' lifecycle (30 min)

**Exam skills:** Configure observability for multi-agent behavior by using logs, artifacts, and operational
signals. Configure multi-agent workflows to produce artifacts suitable for review and audit. Perform
post-hoc analysis of multi-agent behavior. Identify failed, partial, or stalled agent executions. Respond to
degraded behavior or coordination across agents. Implement multi-agent recovery patterns, including rollback
and human-in-the-loop. Add agents to existing multi-agent workflows. Update, reconfigure, or replace agents
without disrupting active workflows. Retire agents while preserving auditability and workflow continuity.

### Do it

1. Observe. Open the repository's **Agents** tab (or github.com/copilot/agents). For each of the two sessions,
   note its status and duration, then open the session log and find: the setup step, the commit of the plan,
   and the test run. In **Actions**, open each pull request's **ci** run and its `test-report` artifact.
2. Post-hoc analysis. Answer these and post the answers as a comment on the **api** issue (the audit record):
   1. Which agent finished first, and how long did each take?
   2. How many commits did each push?
   3. Did either need a retry or a human comment?
   4. What conflicted, and why?
3. Know how you would respond to each kind of failure:

   | Situation | How you notice | Response |
   |---|---|---|
   | Failed | Session ends with an error; CI red | Read the session log; comment `@copilot` with guidance, or close the pull request, delete the branch and re-label the issue |
   | Partial | Plan has unticked steps or a `BLOCKED:` line | Answer the question in a comment; the agent continues |
   | Stalled | No new commits for a long time; Actions sessions stop at 59 minutes | Stop the session in the **Agents** tab; split the task and dispatch again |
   | Degraded across agents | Several agents fail the same way | Shared cause (instructions, setup steps, firewall); fix it once, then re-dispatch |
   | Needs a human | Judgment or access the agent does not have | Human in the loop: `git fetch`, `git switch copilot/<branch>`, finish it yourself |
   | Bad merge | `main` turns red after a merge | Roll back with **Revert** (Lab 4) |
4. Add an agent. Branch `feature/reviewer-agent`. Create `.github/agents/reviewer.agent.md`. Paste and save:
   ```markdown
   ---
   name: reviewer
   description: Reviews a pull request against the plan and the spec. Read-only.
   tools: ['read', 'search', 'github/*']
   ---
   You review. You never edit files or run commands.

   1. Read the pull request, its linked issue and its plan in `plans/`.
   2. Check each changed file against the plan's `## Files to change` and the spec in `specs/product/`.
   3. Reply with a table: file, finding, severity (blocker / should fix / nit). Say "No blockers" if there are none.
   ```
   Ship the branch with the message `Add reviewer agent`.
5. Use it. New Chat, agent **reviewer**. Send (use the api pull request number):
   ```text
   Review pull request #<number>.
   ```
   Expected: a table of findings. It cannot change anything: no edit or terminal tools.
6. Update or replace an agent the same way: change its file in a pull request. Work already running is not
   interrupted; new sessions use the version on `main` after the merge.
7. Retire it. Copilot code review (Lab 6) now covers this job.
   ```powershell
   git switch main
   git pull
   git switch -c feature/retire-reviewer
   git rm .github/agents/reviewer.agent.md
   ```
   Add this line under `## Unreleased` in `CHANGELOG.md`:
   ```markdown
   - reviewer agent: retired; replaced by Copilot code review on every pull request
   ```
   Ship the branch with the message `Retire reviewer agent`. The file is gone from `main`, but its history is kept:
   ```powershell
   git log --oneline -- .github/agents/reviewer.agent.md
   ```
   Expected: two commits, the one that added it and the one that removed it.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 16
```

### Know for the exam

- Observability signals: session logs, the Agents tab, pull request timelines, CI runs and artifacts, and
  the plan's Progress section.
- Audit-ready output: every agent action leads to a commit, a pull request and a log that link to each other.
- Lifecycle: add, change and retire agents through pull requests to their files, so every change is reviewed
  and recorded. Retire by removing the file and recording why, never by deleting history.
