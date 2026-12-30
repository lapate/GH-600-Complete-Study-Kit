# Lab 4: Evaluation, failure analysis and tuning (about 1 hour)

Exam domain: **Perform evaluation, error analysis, and tuning (15–20%)**

| File or setting | Who reads it | Phase |
|---|---|---|
| Code scanning (CodeQL default setup) | GitHub, on every pull request | 13 |
| Copilot code review | GitHub, when you request it | 13 |
| `.github/instructions/redact.instructions.md` | Copilot in VS Code, the cloud agent and code review, for `redact.py` only | 14 |

---

## Phase 13: Success criteria and automated evaluation signals (30 min)

**Exam skills:** Specify expected outcomes and operational constraints for agent tasks. Identify
qualitative and quantitative evaluation signals to evaluate agents. Align evaluation criteria with
development intent. Generate evaluation signals by using automated scanning tools.

### Do it

1. Turn on code scanning: repository **Settings** > **Advanced Security**. Next to **CodeQL analysis**
   click **Set up** > **Default** > **Enable CodeQL**. It is free for public repositories. The first scan
   runs in **Actions** (a few minutes).
2. Create an issue with the **Agent task** form:

   | Field | Text |
   |---|---|
   | Title | `[agent] Build redact` |
   | Goal | Emails, SSNs and phone numbers are masked before an incident is stored. |
   | Inputs | `specs/product/pii-redaction.spec.md` |
   | Steps for the agent | 1. Add the three patterns. 2. Implement `redact_pii` in the spec's order. 3. Run the redact tests and the drift check. |
   | Outputs (files to change) | `src/incidentd/redact.py` |
   | Success criteria | `.venv\Scripts\python.exe -m pytest -q tests\test_redact.py`: 3 passed, 0 skipped. `scripts\check_scope.py` prints PASS. No new code scanning alerts. Standard library `re` only. Running it twice gives the same result. |
   | Out of scope | Other modules, tests, specs, new dependencies |

   The last three criteria are **operational constraints**: how the result must behave, not only what it returns.
3. Branch, plan, approve and execute exactly as in Lab 3 Phase 12 steps 2 to 5 (without the stop after Step 1):
   ```powershell
   git switch main
   git pull
   git switch -c feature/redact
   ```
   planner: `Plan issue #<number> in this repository.` > validate > save `plans/redact.md` >
   implementer: `Execute plans/redact.md`.
4. Run the check, then ship the branch with the message `Build redact` and `Fixes #<number>`.
   Before you merge, on the pull request click the gear next to **Reviewers** and choose **Copilot**.
5. Read the signals before merging:

   | Signal | Type | Where to see it | Expected |
   |---|---|---|---|
   | Tests | Quantitative | ci / test, test-report | 3 passed for redact |
   | Drift check | Quantitative | ci / scope | PASS |
   | Code scanning | Quantitative, automated scan | CodeQL check, **Security** tab | 0 new alerts |
   | Copilot code review | Qualitative, automated | Review comments on the pull request | Nothing blocking |
   | Your review against the spec | Qualitative | Files changed | Order email, SSN, phone; idempotent |

   Then merge.

### Check (run before you ship)

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 13
```

### Know for the exam

- Quantitative signals: test pass rate, scan alert counts, drift-check result, time to complete, number of retries.
  Qualitative signals: review comments, readability, whether the change matches the intent of the spec.
- Align criteria with intent: each criterion traces back to the spec or issue. "Tests pass" alone can be gamed.
- Automated scanning tools: CodeQL code scanning, secret scanning with push protection, dependency review,
  Copilot code review. The cloud agent runs CodeQL, secret scanning and the advisory database on its own changes.

---

## Phase 14: Find the root cause, roll back, and tune (30 min)

**Exam skills:** Identify failures by using logs, plans, traces, outputs, and workflow artifacts.
Classify root causes, including reasoning errors, tool misuse, and context or environment issues.
Revise instructions, workflows, or constraints. Refine memory usage. Refine tool usage and tool access.
Implement rollbacks.

The scenario: someone asked an agent to "simplify redact.py" without pointing it to the spec. It removed
the SSN line as "redundant". You will play that agent's commit, then investigate and fix the cause.

### Do it

1. Simulate the bad change:
   ```powershell
   git switch main
   git pull
   git switch -c fix/redact-cleanup
   ```
   Open `src/incidentd/redact.py`, delete the line `text = _SSN.sub("[SSN]", text)` (if your agent wrote
   it differently, delete the line that applies the SSN pattern) and save. Ship the branch with the message
   `Simplify redact`, but stop when the checks finish. Expected: **ci / test** fails.
2. Investigate, like you would for a real agent run:
   - **Checks** > **ci / test** > **Details**: the log names the failing test and shows the assertion.
   - **Summary** > **Artifacts** > `test-report`: the same result in a file you can keep.
   - **Files changed**: the deleted line.
   - For a real agent you would also read its plan, its chat or session log, and which instruction files it loaded.
3. Classify the root cause:

   | Category | Meaning | Evidence you would see | Typical fix |
   |---|---|---|---|
   | Reasoning error | It had the right information and drew the wrong conclusion | Plan or log cites the spec, then contradicts it | Clearer instructions, smaller steps, better tests |
   | Tool misuse | Wrong tool, wrong arguments, or ignored tool output | Log shows a failed or wrong call | Restrict or remove the tool; document how to use it |
   | Context or environment | Missing or wrong information, or a broken environment | Spec not in inputs; missing package; blocked network | Add the context; fix setup steps, firewall or secrets |

   Answer for this scenario: **context**. The spec was not in the agent's inputs and nothing told it this file is special.
4. Practise a rollback. In real life you would close this pull request. To practise undoing a bad merge,
   click **Merge pull request** > **Confirm merge** anyway (nothing stops you yet; Lab 6 adds that).
   Expected: the **ci** run on `main` turns red.
5. On the merged pull request, click **Revert** > **Create pull request**. Wait for green checks, then merge it.
   Expected: `main` is green again. In VS Code: `git switch main`, `git pull`.
6. Tune the cause with a path-specific instruction:
   ```powershell
   git switch -c feature/redact-instructions
   ```
   Create the folder `.github\instructions` and in it `redact.instructions.md`. Paste and save:
   ```markdown
   ---
   applyTo: "src/incidentd/redact.py"
   ---
   This file handles personal data. Before changing it:

   - Read `specs/product/pii-redaction.spec.md` and follow it exactly.
   - Never remove or reorder a redaction pattern. Emails first, then SSNs, then phone numbers.
   - Run `tests/test_redact.py` after every change. All 3 tests must pass.
   ```
   `applyTo` makes Copilot load this only when it works on `redact.py`: in VS Code, as the cloud agent
   and in code review.
7. Run the check, then ship the branch with the message `Tune: instructions for redact.py`.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 14
```

### Know for the exam

| Tuning lever | Example in this lab |
|---|---|
| Revise instructions | `redact.instructions.md` (this phase); `AGENTS.md` rules |
| Revise workflows | The scope job in `ci.yml`; required checks (Lab 6) |
| Revise constraints | Files to change in the plan; autonomy levels (Lab 6) |
| Refine memory | Record decisions in the plan; delete wrong Copilot memories; start a new chat when context is stale |
| Refine tool usage and access | Remove a tool an agent misused; read-only MCP (Lab 2) |

- Change one lever at a time and re-run the same task, so you know which change helped.
- Rollback options: close the pull request (before merge), **Revert** (after merge), or
  `git revert <commit>` locally. Never rewrite `main`'s history.
