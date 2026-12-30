# Lab 1: Agent architecture and the SDLC (about 75 minutes)

Exam domain: **Prepare agent architecture and SDLC processes (15–20%)**

You will create four real configuration files and run your first agent task end to end:

| File | Who reads it | Phase |
|---|---|---|
| `.github/ISSUE_TEMPLATE/agent-task.yml` | GitHub, when you create an issue | 1 |
| `AGENTS.md` | Copilot in VS Code and the Copilot cloud agent, on every task | 2 |
| `.github/agents/planner.agent.md`, `implementer.agent.md` | Copilot in VS Code and on GitHub, when you pick that agent | 3 |
| `plans/ingest.md` | The implementer agent (its instructions) and CI (drift check) | 4 |

---

## Phase 1: Define the task: steps, inputs, outputs, success criteria (15 min)

**Exam skills:** Identify steps for agents to perform. Define inputs, outputs, and success criteria for agents.

An agent is only as good as its task. This issue form makes every task state its inputs, the
steps, the files it may change and how success is measured, before any agent starts.

### Do it

1. Create a branch for this lab's configuration:
   ```powershell
   git switch -c feature/agent-setup
   ```
2. In the Explorer, right-click the `.github` folder > **New Folder** > `ISSUE_TEMPLATE`.
3. Right-click `ISSUE_TEMPLATE` > **New File** > `agent-task.yml`. Paste this and save:
   ```yaml
   name: Agent task
   description: A task for an AI agent, with inputs, steps, outputs and success criteria.
   title: "[agent] "
   body:
     - type: textarea
       id: goal
       attributes:
         label: Goal
         description: One sentence. What is true when the task is done?
       validations:
         required: true
     - type: textarea
       id: inputs
       attributes:
         label: Inputs
         description: Specs and files the agent must read first.
         placeholder: "- specs/product/incident-service.spec.md (Ingest section)"
       validations:
         required: true
     - type: textarea
       id: steps
       attributes:
         label: Steps for the agent
         description: Small steps, each one checkable. Leave out anything a human must decide.
       validations:
         required: true
     - type: textarea
       id: files
       attributes:
         label: Outputs (files to change)
         description: The only files the agent may change. CI fails the PR if it changes others.
       validations:
         required: true
     - type: textarea
       id: success
       attributes:
         label: Success criteria
         description: Commands and results that prove the task is done.
         placeholder: "- python -m pytest -q tests/test_ingest.py: 4 passed, 0 skipped"
       validations:
         required: true
     - type: textarea
       id: out_of_scope
       attributes:
         label: Out of scope
         description: What the agent must not do.
       validations:
         required: true
   ```
4. Read what each field gives the agent:

   | Field | What it gives the agent | Exam idea |
   |---|---|---|
   | Goal | What "done" means | Expected outcome |
   | Inputs | The specs and files to read first, so it does not guess | Inputs and context |
   | Steps for the agent | Small steps it can check one at a time. Decisions stay with humans | Steps for agents to perform |
   | Outputs (files to change) | The only files it may change. CI enforces this | Outputs and scope |
   | Success criteria | Commands and numbers that prove the work | Success criteria |
   | Out of scope | What it must not do | Boundaries |

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 1
```

### Know for the exam

- Good agent steps are small, well defined, checkable and reversible. Keep judgment calls,
  approvals and irreversible actions (deploys, deletions, policy changes) with humans.
- Success criteria must be measurable: an exact command and a result ("4 passed, 0 skipped"),
  not "works well".
- Issue forms live in `.github/ISSUE_TEMPLATE/*.yml` and only appear after the file is on the default branch.

---

## Phase 2: Write AGENTS.md to prevent common anti-patterns (15 min)

**Exam skill:** Identify and mitigate common anti-patterns in agents.

Copilot reads `AGENTS.md` automatically, in VS Code and as the cloud agent. Each rule below
blocks one anti-pattern.

| Anti-pattern | What it looks like | Rule that prevents it |
|---|---|---|
| Scope creep | Agent "improves" files nobody asked about | Change only the files in the plan (CI checks it) |
| Acting without a plan | Code appears before anyone agreed the approach | No plan, no code |
| Guessing | Agent invents a requirement when the spec is unclear | When unsure, stop and ask |
| Gaming the tests | Agent edits or skips a failing test | Never change, skip or delete a test |
| Dependency sprawl | Agent adds a package to solve a small problem | Standard library only |
| Unreviewed changes | Agent commits to main | Branch and pull request only |
| "Done" without proof | Agent says it works but shows nothing | Definition of done: tests and drift check pass |

### Do it

1. In the Explorer, click the top-level folder, then **New File** > `AGENTS.md` (at the repository root).
   Paste this and save:
   ```markdown
   # AGENTS.md: rules for every agent in this repository

   ## Scope
   - Work only in this repository, on a branch: `feature/<task>` in VS Code, `copilot/<task>` as the cloud agent. Never commit to main.
   - Product code is in `src/incidentd/`. Read the module's spec in `specs/product/` before you change it.
   - Change only the files listed under `## Files to change` in the approved plan. CI fails the pull request otherwise.
   - Do not edit `tests/`, `specs/`, `scripts/`, `.github/` or this file.
   - Standard library only. Do not add dependencies.

   ## Plan before acting
   - No plan, no code. Work only from an approved plan file `plans/<task>.md`.
   - In VS Code the Planner agent proposes the plan and a human saves it to `plans/`. Saving it is the approval.
   - As the cloud agent, your first commit is `plans/<task>.md` in the format defined in `.github/agents/planner.agent.md`. The human approves it in the pull request review.

   ## When unsure
   - If the spec is unclear or two sources disagree, stop and ask. Do not guess.

   ## Definition of done
   - The test command in the plan's `## Success criteria` passes with 0 failed and 0 skipped for the module.
   - `scripts/check_scope.py` prints PASS.
   - The pull request description links the issue (`Fixes #<number>`) and lists the decisions you made.
   ```
2. Open `.github/copilot-instructions.md`. It came with the starter repo. Read it: it holds build
   and test facts (the exact test command), while `AGENTS.md` holds behaviour rules.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 2
```

### Know for the exam

- Instruction files Copilot reads automatically:
  - `.github/copilot-instructions.md`: every Copilot surface (VS Code, CLI, cloud agent, code review).
  - `AGENTS.md`: anywhere in the repo. On GitHub the nearest one wins; VS Code combines them.
  - `.github/instructions/*.instructions.md` with `applyTo:`: only for matching files (Lab 4).
- Instructions are guidance. Pair important rules with enforcement: CI checks, rulesets, hooks (Lab 6).

---

## Phase 3: Separate planning from execution with custom agents (20 min)

**Exam skills:** Define boundaries between planning, reasoning, and action. Configure agent
planning to be distinct from agent execution. Configure an agent to output a structured plan.

The planner can only read: its tool list has no edit and no terminal tools, so it cannot act
even if it tries. The implementer can edit and run commands, but only from a plan file a human
has saved.

### Do it

1. Right-click `.github` > **New Folder** > `agents`.
2. In `agents`, create `planner.agent.md`. Paste and save:
   ````markdown
   ---
   name: planner
   description: Turns a task into a structured plan. Read-only; it cannot edit files or run commands.
   tools: ['read', 'search']
   ---
   You plan. You never implement. You have no edit or terminal tools.

   1. Read the task, the spec it names in `specs/product/`, `AGENTS.md` and the files involved.
   2. Reply with ONE plan in exactly this format, inside one markdown code block:

   ```markdown
   # Plan: <task>

   ## Goal
   <one sentence>

   ## Inputs
   - <spec and source files you read>

   ## Steps
   1. <one small, checkable action>
   2. <...>

   ## Files to change
   - <path>

   ## Success criteria
   - `<exact pytest command for this module>`: 0 failed, 0 skipped
   - `scripts/check_scope.py` prints PASS

   ## Risks and open questions
   - <anything unclear, or "None">

   ## Progress
   - [ ] Step 1
   - [ ] Step 2

   ## Decisions
   - (none yet)
   ```

   3. List only files the steps change under Files to change. Never list `tests/`, `specs/`, `scripts/` or `.github/`.
   4. If anything is unclear, write the question under Risks and open questions and put the words NOT READY on the first line of your reply, above the plan.
   ````
3. In `agents`, create `implementer.agent.md`. Paste and save:
   ```markdown
   ---
   name: implementer
   description: Executes an approved plan from plans/. Edits only the files the plan lists and runs the tests.
   tools: ['read', 'search', 'edit', 'execute', 'todo']
   ---
   You execute approved plans. You do not plan new work.

   - Start only from a plan file in `plans/`. If the user does not name one, stop and ask for it.
     As the cloud agent, write the plan first (format in `.github/agents/planner.agent.md`) and commit it before any code.
   - Follow `AGENTS.md`.
   - Do the steps in order. After each step, tick it under `## Progress` and add decisions under `## Decisions`.
   - Edit only the files under `## Files to change`, plus the plan file itself.
   - Finish by running the test command from `## Success criteria` and `scripts/check_scope.py`. Report both results.
   - In VS Code, stop when the plan is done. Do not commit, push or open a pull request; the human does that.
   ```
4. Read the frontmatter (the part between the `---` lines):

   | Key | Meaning |
   |---|---|
   | `name` | Shown in the agent picker; used to select the agent on GitHub |
   | `description` | Required. Tells people and Copilot what the agent is for |
   | `tools` | The tools this agent may use. This is the agent's allow-list |

   Tool names: `read` (read files), `search` (search the code), `edit` (change files),
   `execute` (run terminal commands), `todo` (task list in VS Code). Leaving `tools` out gives
   the agent every tool; `tools: []` gives it none.
5. Run the check (below), then ship the branch (see Lab 0, "How to ship a branch") with the
   message `Agent setup: task form, AGENTS.md, custom agents`.
6. In VS Code chat, click **+** (New Chat) and open the agent picker. Expected: **planner** and
   **implementer** are listed. If not, run **Developer: Reload Window**.

### Check (run before you ship)

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 3
```

### Know for the exam

- Custom agent files: `.github/agents/<name>.agent.md` in a repo; `agents/` in the
  organization's `.github` or `.github-private` repo; `~/.copilot/agents` for one user.
  A repository agent overrides an organization agent with the same name.
- On GitHub the cloud agent reads custom agents from the default branch. Unknown tool names are ignored.
- VS Code also has a built-in **Plan** agent (`/plan`). A custom planner lets you fix the plan format and the tools.
- Custom agents replaced the older "chat modes" (`.chatmode.md`). Prompt files (`.prompt.md`) only work
  in the deprecated Local harness; use custom agents or skills instead.

---

## Phase 4: Validate the plan, approve it, then let the agent act (30 min)

**Exam skills:** Validate agent plans. Prevent agent action until the agent checked and approved.

### Do it

1. On GitHub: **Issues** > **New issue** > **Agent task**. Fill it in and click **Create**:

   | Field | Text |
   |---|---|
   | Title | `[agent] Build ingest` |
   | Goal | Incoming payloads are validated and normalized into Incident objects with a stable id. |
   | Inputs | `specs/product/incident-service.spec.md` (Ingest section), `src/incidentd/models.py` |
   | Steps for the agent | 1. Implement `idempotency_key`. 2. Implement `normalize`. 3. Run the ingest tests and the drift check. |
   | Outputs (files to change) | `src/incidentd/ingest.py` |
   | Success criteria | `.venv\Scripts\python.exe -m pytest -q tests\test_ingest.py`: 4 passed, 0 skipped. `scripts\check_scope.py` prints PASS. |
   | Out of scope | Other modules, tests, specs, new dependencies |

   Note the issue number (for example #2).
2. In VS Code:
   ```powershell
   git switch main
   git pull
   git switch -c feature/ingest
   ```
3. New Chat (**+**). In the agent picker choose **planner**. Send this (it is the issue you just wrote):
   ```text
   Plan this task.
   Goal: Incoming payloads are validated and normalized into Incident objects with a stable id.
   Inputs: specs/product/incident-service.spec.md (Ingest section), src/incidentd/models.py
   Files to change: src/incidentd/ingest.py
   Success criteria: .venv\Scripts\python.exe -m pytest -q tests\test_ingest.py gives 4 passed, 0 skipped; scripts\check_scope.py prints PASS
   Out of scope: other modules, tests, specs, new dependencies
   ```
   Expected: one plan in a code block. If the first line says NOT READY, answer its question and ask it to plan again.
4. Validate the plan. Every answer must be yes; if not, tell the planner what to fix (for example
   "Remove tests/test_ingest.py from Files to change") and check the new version:

   | Question | Why it matters |
   |---|---|
   | Is each step one small action you could check? | Big steps hide mistakes |
   | Does Files to change list only `src/incidentd/ingest.py`? | Anything else is scope creep |
   | Do the Inputs include the spec? | Otherwise the agent guesses |
   | Does Success criteria have the exact test command and "0 skipped"? | "0 skipped" proves the module was really built |
   | Is Risks and open questions "None" or answered? | Open questions mean it is not ready |
   | Is there one Progress box per step? | The agent ticks these as it goes (Lab 3 uses them) |
5. Approve it: right-click the top-level folder > **New Folder** > `plans`. In `plans`, create
   `ingest.md` and paste the plan without the ```` ``` ```` lines. Save. Saving the file is your approval:
   the implementer refuses to work without it.
6. Run `.venv\Scripts\python.exe scripts\labcheck.py 4`. Expected now: the plan lines PASS; the
   test and Progress lines FAIL because nothing is built yet.
7. New Chat (**+**), agent picker **implementer**. Send:
   ```text
   Execute plans/ingest.md
   ```
8. Approve commands carefully. When the agent wants to run a terminal command, the chat shows it
   with **Allow Once** and **Skip**:
   - The test or drift-check command with `.venv\Scripts\python.exe`: click **Allow Once**.
   - Anything else (`pip install`, `git ...`, deleting files): click **Skip**.
9. When the agent says it is done, open **Source Control** (**Ctrl+Shift+G**). Expected changes:
   `plans/ingest.md` (steps ticked) and `src/incidentd/ingest.py`. Click each to read the diff.
   Click **Keep** in the chat if VS Code asks you to keep the edits.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 4
```
Expected now: ALL PASS (4 ingest tests pass, every Progress box ticked, drift check PASS).

### Know for the exam

- Three approval points keep a human in control: the plan (before any action), each tool call
  (Manual permissions), and the pull request (before merge).
- If you switch the permissions picker to **Allow all**, or use **Autopilot** mode, the agent runs
  commands without asking. Use that only for low-risk work in a safe environment.

---

## Phase 5: Make the work inspectable and keep humans in control (15 min)

**Exam skills:** Configure observability and control for autonomous agents. Plan and implement the
degree of agent autonomy, including guardrails. Configure agent to produce inspectable artifacts
within standard development tooling. Configure human intervention for autonomous agents without slowing delivery.

### Do it

1. Open `.github/workflows/ci.yml` and read it. Two jobs run on every pull request:
   - **test** runs the tests and uploads `test-report` (a file you can download from the run).
   - **scope** runs the drift check: every changed file must be listed in the plan.
2. Ship the branch with the message `Build ingest` and this PR description (use your issue number):
   ```text
   Fixes #2
   Plan: plans/ingest.md (approved before execution)
   Decisions: see the Decisions section of the plan
   ```
3. Before you merge, look at what a reviewer sees:
   - **Files changed**: only `plans/ingest.md` and `src/incidentd/ingest.py`.
   - **Checks** tab > **ci** > **test** > **Summary** > **Artifacts** > `test-report`: download it.
4. Merge, then finish the shipping steps. Expected: the issue closes by itself because of `Fixes #2`.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 5
```

### Know for the exam

| Autonomy setting (VS Code) | When a human steps in |
|---|---|
| Manual permissions (this lab) | Every terminal command and every sensitive tool call |
| Assisted permissions (experimental) | Only calls Copilot judges risky |
| Allow all | Never during the session; only at PR review |
| Autopilot (a mode, not a permission level) | Runs to completion without asking |

- Inspectable artifacts within normal tooling: plan files, commits, pull requests, CI logs and
  uploaded artifacts, and the cloud agent's session log.
- Intervene where it matters (plan approval, PR review, high-risk paths) and let automated checks
  handle the rest. Approvals that do not reduce risk only slow delivery.
