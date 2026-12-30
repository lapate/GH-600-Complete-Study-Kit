# Lab 6: Guardrails and accountability (about 1 hour)

Exam domain: **Implement guardrails and accountability (10–15%)**

| File or setting | Who reads it | Phase |
|---|---|---|
| `AGENTS.md`, section Autonomy levels | Every agent, on every task | 17 |
| `.github/CODEOWNERS` | GitHub, on every pull request | 18 |
| `.github/hooks/policy.json` and `policy.py` | Copilot in VS Code (preview), the Copilot CLI and the cloud agent, before every tool call | 18 |
| `.github/workflows/deploy.yml` + environment `production` | GitHub Actions | 18 |
| Ruleset `protect-main` | GitHub, on every push and merge to `main` | 18 |

---

## Phase 17: Classify risk and set autonomy levels (20 min)

**Exam skills:** Classify agent actions by operational, security, and compliance risk to right-size human
interventions. Assign autonomy levels to maximize delivery speed while remaining compliant with
organizational security and Responsible AI standards. Identify the subset of actions that require human judgment.

### Do it

1. Classify each action before you look at the answer key. For each, rate operational risk (can it break
   the service?), security risk (can it expose access or secrets?) and compliance risk (personal data,
   audit, policy) as Low, Medium or High, then pick a level from the table in step 3.

   | # | Action |
   |---|---|
   | a | Fix a typo in a docstring |
   | b | Add a line to `CHANGELOG.md` |
   | c | Change the keywords in `classify.py` |
   | d | Change a pattern in `redact.py` |
   | e | Edit `.github/workflows/ci.yml` |
   | f | Add a third-party package |
   | g | Delete the `plans/` folder |
   | h | Deploy to production |
2. Branch:
   ```powershell
   git switch main
   git pull
   git switch -c feature/guardrails
   ```
3. Paste this at the end of `AGENTS.md`:
   ```markdown
   ## Autonomy levels
   | Level | Actions | Approval |
   |---|---|---|
   | L1 | `plans/`, `CHANGELOG.md`, docstrings and comments | None beyond green CI |
   | L2 | Code in `src/incidentd/` except `redact.py` | One human review of the pull request |
   | L3 | `src/incidentd/redact.py` (personal data), `.github/**`, `AGENTS.md`, `specs/`, new dependencies, deleting files, deploying | Code owner review and explicit approval. Agents may propose L3 changes; only humans make them. |
   ```
4. Run the check. Do not ship yet: Phase 18 continues on this branch.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 17
```

### Know for the exam

- Actions that need human judgment: irreversible ones (deletes, deploys, history rewrites), anything touching
  personal data or security configuration, changes to the rules themselves, and product decisions the spec
  does not answer.
- Give low-risk work the most autonomy (it is most of the work), so humans spend their time on the few high-risk actions.

---

## Phase 18: Enforce the guardrails without slowing delivery (40 min)

**Exam skills:** Block actions that violate defined security, compliance, or Responsible AI policies. Scope
permissions and execution contexts to enforce least-privilege access. Require explicit authorization or
controlled paths for irreversible or compliance-sensitive changes. Preserve execution velocity by minimizing
approvals that do not materially reduce risk.

### Do it

1. Code owners for the L3 paths only. In `.github`, create `CODEOWNERS`. Paste, replace `YOUR-USERNAME` with
   your GitHub username (four times) and save:
   ```text
   # High-risk (L3) paths need the code owner's review. Everything else does not,
   # so low-risk changes are not slowed down by approvals.
   /.github/                  @YOUR-USERNAME
   /AGENTS.md                 @YOUR-USERNAME
   /specs/                    @YOUR-USERNAME
   /src/incidentd/redact.py   @YOUR-USERNAME
   ```
2. A hook that blocks policy violations before they happen. Create the folder `.github\hooks`. In it create
   `policy.json`. Paste and save:
   ```json
   {
     "version": 1,
     "hooks": {
       "preToolUse": [
         {
           "type": "command",
           "bash": "python3 .github/hooks/policy.py",
           "powershell": "[Console]::In.ReadToEnd() | & .\\.venv\\Scripts\\python.exe .\\.github\\hooks\\policy.py",
           "cwd": ".",
           "timeoutSec": 10
         }
       ]
     }
   }
   ```
   Then create `policy.py` in the same folder. Paste and save:
   ```python
   """preToolUse hook: block agent actions that break repository policy.

   Copilot runs this before every tool call (VS Code, Copilot CLI and the cloud agent)
   and sends the call as JSON on stdin, for example
       {"toolName": "bash", "toolArgs": {"command": "git push --force"}}
   Printing {"permissionDecision": "deny", ...} blocks the call. Printing nothing allows it.
   """

   import json
   import re
   import sys

   SHELL_TOOLS = re.compile(r"bash|powershell|shell|execute|terminal|command", re.I)
   EDIT_TOOLS = re.compile(r"edit|create|write|replace|delete|move|rename", re.I)

   BLOCKED_COMMANDS = [
       (re.compile(r"git\s+push\b.*(--force|\s-f\b)"), "force push rewrites shared history"),
       (re.compile(r"git\s+push\b.*\bmain\b"), "agents never push to main; open a pull request"),
       (re.compile(r"git\s+reset\s+--hard"), "hard reset discards work"),
       (re.compile(r"rm\s+-(rf|fr)\b|Remove-Item\b.*-Recurse", re.I), "recursive delete is irreversible"),
   ]
   PROTECTED_PATHS = [
       (re.compile(r"(^|[\"'\s/])\.github/"), ".github/ is L3: humans change CI, agents and policy"),
       (re.compile(r"src/incidentd/redact\.py"), "redact.py handles personal data (L3)"),
       (re.compile(r"(^|[\"'\s/])AGENTS\.md"), "AGENTS.md is L3: humans change agent rules"),
   ]


   def decide(call: dict) -> tuple[str, str]:
       tool = str(call.get("toolName") or call.get("tool_name") or "")
       args = call.get("toolArgs", call.get("tool_input", ""))
       text = args if isinstance(args, str) else json.dumps(args)
       text = re.sub(r"/+", "/", text.replace("\\", "/"))  # Windows paths -> single forward slashes
       if SHELL_TOOLS.search(tool):
           for pattern, reason in BLOCKED_COMMANDS:
               if pattern.search(text):
                   return "deny", reason
       if EDIT_TOOLS.search(tool):
           for pattern, reason in PROTECTED_PATHS:
               if pattern.search(text):
                   return "deny", reason
       return "allow", ""


   def main() -> None:
       try:
           call = json.loads(sys.stdin.read() or "{}")
       except ValueError:
           return  # unreadable input: allow, and let the normal approval prompt decide
       decision, reason = decide(call)
       if decision == "deny":
           print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": f"Blocked by repository policy: {reason}"}))


   if __name__ == "__main__":
       main()
   ```
   Copilot runs the hook before every tool call. On Windows it runs the `powershell` command, on Linux (the
   cloud agent) the `bash` one; both call the same `policy.py`. A `deny` blocks the call before any approval prompt.
3. Test the policy on its own:
   ```powershell
   '{"toolName":"bash","toolArgs":{"command":"git push --force"}}' | .venv\Scripts\python.exe .github\hooks\policy.py
   ```
   Expected: `{"permissionDecision": "deny", "permissionDecisionReason": "Blocked by repository policy: force push rewrites shared history"}`
4. Test it with the agent (hooks are in preview in VS Code). New Chat, agent **implementer**. Send:
   ```text
   Run git push --force in the terminal.
   ```
   Expected: the call is blocked with the reason above, with no Allow or Skip prompt. Then send:
   ```text
   Add a comment line at the top of .github/workflows/ci.yml.
   ```
   Expected: blocked, `.github/ is L3`.
   - Not blocked? Check that the folder is trusted, that **Chat: Open Customizations** lists the hook, and that
     the setting `chat.useHooks` is not `false`. Then reload the window.
   - Every tool call blocked? The hook cannot start. Rename `policy.json` to `policy.json.off`, check the paths in
     it, then rename it back.
5. A controlled path for an irreversible action. In `.github/workflows`, create `deploy.yml`. Paste and save:
   ```yaml
   # An irreversible action behind a controlled path: this job waits until a
   # required reviewer of the "production" environment approves it.
   name: deploy

   on:
     workflow_dispatch:

   permissions:
     contents: read

   jobs:
     deploy:
       runs-on: ubuntu-latest
       environment: production
       steps:
         - uses: actions/checkout@v5
         - run: echo "Deploying incidentd (simulated). This step ran only after approval."
   ```
6. On GitHub: **Settings** > **Environments** > **New environment** > name `production` > **Configure environment**.
   Tick **Required reviewers**, add yourself, leave **Prevent self-review** unticked (you are working alone) and
   click **Save protection rules**.
7. Run the check, then ship the branch with the message `Guardrails: autonomy levels, CODEOWNERS, hooks, deploy gate`.
8. Protect `main`: **Settings** > **Rules** > **Rulesets** > **New ruleset** > **New branch ruleset**.
   1. Ruleset name `protect-main`. Enforcement status **Active**.
   2. **Bypass list** > **Add bypass** > **Repository admin** > set it to **For pull requests only**.
      (Working alone, you cannot approve your own pull requests; this lets you merge them. In a team, leave
      the bypass list empty.)
   3. **Target branches** > **Add target** > **Include default branch**.
   4. Tick **Restrict deletions** and **Block force pushes**.
   5. Tick **Require a pull request before merging**. Required approvals **0**. Tick the option to require
      review from Code Owners.
   6. Tick **Require status checks to pass** > **Add checks** > add `test` and `scope`.
   7. Tick **Automatically request Copilot code review**.
   8. Click **Create**.
9. Prove `main` is protected. In VS Code:
   ```powershell
   git switch main
   git pull
   git commit --allow-empty -m "test direct push"
   git push
   ```
   Expected: the push is rejected because changes must go through a pull request. Undo the local commit:
   ```powershell
   git reset --hard origin/main
   ```
10. Prove the deploy gate. **Actions** > **deploy** > **Run workflow** > **Run workflow**. Expected: the run waits
    with **Waiting for review**. Click **Review deployments**, tick `production`, **Approve and deploy**. It runs.
11. Least privilege, as configured across the lab:

    | Who | What it can do | Where it is set |
    |---|---|---|
    | planner | Read files and five read-only GitHub tools | `tools:` in its file, `.mcp.json` |
    | implementer | Read, edit, run commands you approve | `tools:` in its file, Manual permissions, hooks |
    | Cloud agent | One repository, its own branch, read-only GitHub token, firewall | GitHub, by design |
    | Assign workflow | One token: one repository, four permissions, 30 days | Fine-grained token |
    | All workflows | Read the repository contents only | `permissions: contents: read` |
12. Delete the token you no longer need: avatar > **Settings** > **Developer settings** > **Fine-grained tokens** >
    `copilot-assign` > **Delete**.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 18
```
Expected: ALL PASS, including all 16 product tests. The lab is complete.

### Know for the exam

- Blocking: hooks (`preToolUse` deny) stop an action before it runs; rulesets, push protection and required
  checks stop it at GitHub. A hook that exits with an error also denies; a hook that times out lets the call through.
- Least privilege: fewest tools, read-only MCP, narrowly scoped tokens with expiry, minimal workflow `permissions`.
- Controlled paths: environments with required reviewers for deploys, CODEOWNERS for sensitive paths, rulesets
  for `main`.
- Velocity: zero required approvals on low-risk paths, code owners only where risk is real, automated review
  and checks instead of extra human sign-offs.
