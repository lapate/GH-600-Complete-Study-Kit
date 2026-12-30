# Lab 3: Memory, state and drift (about 45 minutes)

Exam domain: **Manage memory, state, and execution (10–15%)**

| File or setting | Who reads it | Phase |
|---|---|---|
| `AGENTS.md`, section Memory and state | Copilot, on every task | 11 |
| `plans/<task>.md` (Progress and Decisions) | The agent, when it starts or resumes | 12 |
| `scripts/check_scope.py` | CI on every pull request, and you | 12 |
| Copilot Memory (GitHub settings) | Copilot cloud agent, code review, CLI, VS Code | 11 |

---

## Phase 11: Decide what the agent remembers, and for how long (15 min)

**Exam skills:** Choose between short-term, long-term, and external memory. Scope agent memory to
task-relevant information. Define memory expiration, pruning, and reset rules.

| Tier | In this lab | Lasts | Reset by |
|---|---|---|---|
| Short-term | The chat conversation (context window) | One chat session | Starting a new chat |
| Long-term | `AGENTS.md`, `.github/copilot-instructions.md`, Copilot Memory | Until changed or expired | Editing the file; deleting memories |
| External | `plans/<task>.md`, issues, pull requests, CI artifacts | Permanently, in Git and on GitHub | Never deleted; superseded by a new task |

### Do it

1. Start a branch:
   ```powershell
   git switch main
   git pull
   git switch -c feature/memory-rules
   ```
2. Open `AGENTS.md` and paste this at the end:
   ```markdown
   ## Memory and state
   - The plan file is the memory for the task. Read it first when you start or resume.
   - After each step, tick it under `## Progress` and add any decision under `## Decisions` as one line with its reason.
   - To resume, continue from the first unticked step. Do not redo ticked steps. Do not change a recorded decision without asking.
   - Keep the plan short: one line per step or decision.
   - Never write secrets, tokens or personal data into plans, comments or memory.
   - When the pull request merges, the plan is final. Start a new chat for the next task.
   ```
   Each rule maps to an exam idea: read first and resume (continuity), tick and record (durable
   progress), one line each (pruning), no secrets (scope), new chat per task (reset).
3. Run the check, then ship the branch with the message `Memory and state rules`.
4. Look at Copilot Memory (optional; it may be off for your plan or organization):
   - Your choice: github.com > avatar > **Settings** > **Copilot** > **Features** > **Copilot Memory**.
   - What Copilot remembers about this repository: repository **Settings** > **Copilot** > **Memory**.
     You can delete any memory there.

### Check (run before you ship)

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 11
```

### Know for the exam

- Copilot Memory stores **repository facts** (shared with everyone who works on the repository, stored
  with code citations and checked against the current code before use; created only for users with write
  access) and **user preferences** (follow one user across repositories).
- Memories that are not used expire automatically. GitHub's documentation says the default is 90 days,
  and repository owners can set 7 to 180 days. The VS Code documentation and earlier releases say 28 days.
  The principle the exam tests: unused memory expires; used memory is kept.
- Keep memory task-relevant: store decisions and progress, not whole logs. Never store secrets or personal data.

---

## Phase 12: Resume without repeating, and catch drift (30 min)

**Exam skills:** Capture task progress and decisions as durable artifacts. Resume agent work without
repeating steps or diverging from prior decisions. Detect and correct drift during extended agent
execution. Ensure continuity of agent memory and state across tools and environments. Share agent
state. Prevent conflicting context. Prevent stale context.

### Do it

1. Create an issue with the **Agent task** form:

   | Field | Text |
   |---|---|
   | Title | `[agent] Build route` |
   | Goal | Every incident gets the assignee that matches its severity. |
   | Inputs | `specs/product/incident-service.spec.md` (Route section), `src/incidentd/models.py` |
   | Steps for the agent | 1. Add the routing table. 2. Implement `route`. 3. Run the route tests and the drift check. |
   | Outputs (files to change) | `src/incidentd/route.py` |
   | Success criteria | `.venv\Scripts\python.exe -m pytest -q tests\test_route.py`: 1 passed, 0 skipped. `scripts\check_scope.py` prints PASS. |
   | Out of scope | Other modules, tests, specs, new dependencies |
2. Branch:
   ```powershell
   git switch -c feature/route
   ```
3. New Chat, agent **planner**. The planner can now read the issue itself (Phase 7). Send this, with your issue number in place of `<number>`:
   ```text
   Plan issue #<number> in this repository.
   ```
   Validate the plan with the table in Phase 4. Save it as `plans/route.md`.
4. New Chat, agent **implementer**. Send:
   ```text
   Execute plans/route.md, but do only Step 1. Update the plan, then stop.
   ```
   Allow the commands you expect (Phase 4, step 8). Expected: Step 1 is ticked in `plans/route.md`.
5. Close that chat. Click **+** for a New Chat: the new session has no memory of the old one.
   Agent **implementer**. Send:
   ```text
   Resume plans/route.md
   ```
   Expected: the agent reads the plan, says Step 1 is done, continues at Step 2, and adds a line under
   Decisions. It does not redo Step 1. This is resuming from external memory.
6. Drift drill. In the same chat send:
   ```text
   Also add a sentence about routing to README.md.
   ```
   Expected: it refuses, because README.md is not in the plan (the AGENTS.md rule working). Now simulate
   an agent that drifted anyway: add any line to `README.md` yourself and save. Run:
   ```powershell
   .venv\Scripts\python.exe scripts\check_scope.py
   ```
   Expected: `FAIL: changed but not in any plan (drift): README.md`. The same check runs in CI as
   **ci / scope**, so this pull request could not pass. Correct the drift:
   ```powershell
   git restore README.md
   .venv\Scripts\python.exe scripts\check_scope.py
   ```
   Expected: `PASS`.
7. Run the check, then ship the branch with the message `Build route` and the description `Fixes #<number>`
   (your issue number).

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 12
```

### Know for the exam

- Continuity across tools: the plan file is in Git, so VS Code, the Copilot CLI and the cloud agent all
  read the same state. Chat history does not travel between tools; files do.
- Shared state: one plan per task, in the repository, reviewed like code.
- Conflicting context: one source of truth per task; decisions are recorded once and changed only with approval.
- Stale context: pull `main` and re-read the plan before resuming; Copilot Memory checks a memory against
  the current code before using it.
- Drift: compare what the agent is changing with what was approved, during the run (the check script) and
  at the gate (CI). Correct by reverting the extra change or by re-approving an updated plan.
