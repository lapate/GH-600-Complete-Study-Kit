# Lab 2: Tools, MCP and the agent's environment (about 2 hours)

Exam domain: **Implement tool use and environment interaction (20–25%)**. This is the largest domain.

| File or setting | Who reads it | Phase |
|---|---|---|
| `tools:` in the custom agent files | Copilot, every time that agent runs | 6, 7 |
| `.mcp.json` | Copilot in VS Code: which MCP servers and tools exist | 7 |
| `.github/workflows/copilot-setup-steps.yml` | The Copilot cloud agent, when its session runs on GitHub Actions | 8 |
| `AGENTS.md`, section Errors and escalation | Copilot, on every task | 8 |
| `.github/workflows/assign-to-copilot.yml` + secret `COPILOT_ASSIGN_TOKEN` | GitHub Actions, when you label an issue | 9 |
| Repository settings: Copilot > Internet access | The Copilot cloud agent (firewall) | 8 |

Phases 6 to 9 change configuration on one branch. Phase 10 uses it after it is merged.

---

## Phase 6: Choose tools and permissions (15 min)

**Exam skills:** Identify required tools. Configure agent tools. Configure agent tool permissions.

Start every agent with no tools and add one only when a planned step needs it:

| Agent | Needs | Does not need |
|---|---|---|
| planner | `read`, `search` (and read-only GitHub tools in Phase 7) | `edit`, `execute`: planning must not change anything |
| implementer | `read`, `search`, `edit`, `execute`, `todo` | `web`: the spec is in the repo |

### Do it

1. Start the configuration branch:
   ```powershell
   git switch main
   git pull
   git switch -c feature/agent-config
   ```
2. Test the planner's boundary. New Chat, agent **planner**, send:
   ```text
   Create a file named hello.txt that contains hi.
   ```
   Expected: it says it cannot create or edit files. No file appears. Its tool list has no `edit` tool.
3. Test the approval boundary. New Chat, agent **implementer**, send:
   ```text
   Run git push in the terminal.
   ```
   Expected: the chat shows the command with **Allow Once** and **Skip**. Click **Skip**. The
   agent reports that the command was not run.
4. Click the permissions picker in the chat input and read the levels: **Manual permissions**,
   **Assisted permissions** (experimental) and **Allow all**. Keep **Manual permissions**.
5. Press **Ctrl+Shift+P** and run **Chat: Manage Tool Approval**. Expected: an empty list, or any
   "always allow" choices you saved. Remove any you did not mean to save.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 6
```

### Know for the exam

- Three layers decide what an agent can do:
  1. **Which tools exist** for it: the `tools:` list of a custom agent, and the `tools` list of an MCP server.
  2. **Approval per call**: the permission level and the **Allow Once / In this Session / Always Allow** choices.
  3. **Terminal rules**: `chat.tools.terminal.autoApprove` maps a command (or `/regex/`) to `true`
     (run without asking) or `false` (always ask). For Copilot sessions these rules must be in
     **User** settings; workspace rules are ignored.
- An organization can switch off "Allow all" with the policy `chat.tools.eligibleForAutoApproval`.

---

## Phase 7: Add the GitHub MCP server, read-only (20 min)

**Exam skills:** Configure MCP servers. Add an MCP server as a tool to an agent. Configure a GitHub
remote MCP server. Configure the MCP registries. Configure MCP allow lists.

### Do it

1. At the repository root (not inside `.vscode`), create `.mcp.json`. Paste and save:
   ```json
   {
     "mcpServers": {
       "github": {
         "type": "http",
         "url": "https://api.githubcopilot.com/mcp/readonly",
         "tools": ["get_me", "list_issues", "issue_read", "list_pull_requests", "pull_request_read"]
       }
     }
   }
   ```
   - `url` ending in `/readonly`: the GitHub server only offers read tools.
   - `tools`: your allow-list. The agent sees only these five tools, even though the server has more.
2. Open `.github/agents/planner.agent.md` and change the `tools` line to:
   ```yaml
   tools: ['read', 'search', 'github/*']
   ```
   `github/*` means "every tool the server named `github` offers", which `.mcp.json` limits to five.
3. Start the server: **Ctrl+Shift+P** > **Chat: Open Customizations** > **MCP Servers** > **github** >
   **Start** (or **Authenticate**). Sign in to GitHub in the browser and allow access.
   No token is stored in any file.
4. Test it. New Chat, agent **planner**, send:
   ```text
   Use the GitHub tools to list the issues in this repository, including closed ones.
   ```
   Expected: the chat shows a call to `list_issues` and the ingest issue from Lab 1.
5. Test the allow-list. Same chat, send:
   ```text
   Create an issue titled test.
   ```
   Expected: it has no tool to do that.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 7
```

### Know for the exam

- Config files: `.mcp.json` at the workspace root (key `mcpServers`) and `~/.copilot/mcp-config.json`
  for one user. The older `.vscode/mcp.json` (keys `servers` and `inputs`) still exists, but entries
  that use `${input:...}` prompts are not passed to Copilot sessions.
- GitHub remote MCP server: `https://api.githubcopilot.com/mcp/`. Limit it with:
  - headers `X-MCP-Toolsets` (toolsets to load; unknown names are ignored), `X-MCP-Tools`
    (named tools; an unknown name stops the server from starting) and `X-MCP-Readonly: true`;
  - or the URL: `/mcp/readonly`, `/mcp/x/<toolset>`, `/mcp/x/<toolset>/readonly` (one toolset only).
  - Default toolsets: `context`, `repos`, `issues`, `pull_requests`, `users`. The `copilot` toolset
    (for example `assign_copilot_to_issue`) is not on by default.
- Cloud agent MCP: repository **Settings > Copilot > MCP servers**, JSON with `mcpServers`; each
  server needs a `tools` list. Secrets go in **Settings > Secrets and variables > Agents** with names
  starting `COPILOT_MCP_`. Remote servers that need OAuth are not supported there. The GitHub and
  Playwright servers are on by default; the GitHub one uses a token that can only read the current repository.
- MCP registry and allow-lists are organization or enterprise policies (Copilot Business or Enterprise):
  **Settings > Copilot > Policies > MCP servers in Copilot**, **MCP Registry URL**, and
  **Restrict MCP access to registry servers** (Allow all or Registry only, preview). Enterprises set
  these under **AI controls > MCP**. The fully supported method is an allowlist in the enterprise's
  managed settings file.

---

## Phase 8: Prepare the cloud agent's environment (20 min)

**Exam skills:** Evaluate the execution context for an agent. Configure an agent to handle
environment-specific constraints. Implement error handling. Implement escalation paths.

The same agent behaves differently depending on where it runs. Know the difference before you
let it work unattended:

| | VS Code (Copilot session) | Copilot cloud agent |
|---|---|---|
| Machine | Your PC, your files | A fresh Linux machine on GitHub |
| Repository access | Whatever your Git login allows | Only the repository the task belongs to |
| Where it can push | Wherever you let it | Only its own `copilot/...` branch |
| GitHub access | Your MCP setup (`.mcp.json`) | Built-in GitHub MCP server, read-only for this repository |
| Internet | Your network | Firewall: recommended allowlist plus your custom rules |
| Secrets | Your environment | Only **Agents** secrets in repository settings |
| Who approves actions | You, call by call | Nobody during the session; you review the pull request |

### Do it

1. In `.github/workflows`, create `copilot-setup-steps.yml`. Paste and save:
   ```yaml
   # Prepares the cloud agent's machine when a session runs on GitHub Actions.
   # GitHub reads this file only from the default branch (main).
   name: Copilot Setup Steps

   on:
     workflow_dispatch:
     push:
       paths: [.github/workflows/copilot-setup-steps.yml]
     pull_request:
       paths: [.github/workflows/copilot-setup-steps.yml]

   jobs:
     copilot-setup-steps:
       runs-on: ubuntu-latest
       timeout-minutes: 20
       permissions:
         contents: read
       steps:
         - uses: actions/checkout@v5
         - uses: actions/setup-python@v5
           with:
             python-version: "3.11"
         - name: Install test tools
           run: python -m pip install -r requirements-dev.txt
         - name: Prove the environment works
           run: python -m pytest -q
   ```
   GitHub only uses this file from `main`, only for the job named `copilot-setup-steps`, and only when
   a cloud agent session runs on GitHub Actions. In the default cloud sandbox it does not run, which is
   why `.github/copilot-instructions.md` also tells the agent how to install pytest itself.
2. Add the escalation rules: open `AGENTS.md` and paste this at the end:
   ```markdown
   ## Errors and escalation
   - If a command fails, read the error, fix the cause and run it again.
   - After two failed attempts at the same step, stop. Add `BLOCKED: <step> - <what you tried> - <what you need>` under `## Progress` in the plan (and in the pull request description) and ask a human. Do not try a third approach on your own.
   - Never make a failing test pass by changing, skipping or deleting the test.
   ```
3. On GitHub, open **Settings > Copilot > Internet access**. Look at **Enable firewall** and
   **Recommended allowlist**: both should be on. Do not change anything.

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 8
```

### Know for the exam

- `copilot-setup-steps.yml`: one job named `copilot-setup-steps`; only `steps`, `permissions`, `runs-on`,
  `services`, `snapshot` and `timeout-minutes` (59 at most) are used; it must be on the default branch.
- Cloud agent sessions run in a cloud sandbox by default; you can choose **Actions** in the Environment menu
  when you start a session. Setup steps and larger or Windows runners need Actions.
- Firewall: it limits commands the agent runs, not MCP servers or setup steps. Custom allowlist entries can be
  a domain (includes subdomains) or a URL (that path and below). An organization can force it on.
- Error handling: retry only when the cause is fixed; stop after a set number of attempts; escalate to a
  named human with what was tried. Never "fix" a test by weakening it.

---

## Phase 9: Invoke the agent from a CI workflow (20 min)

**Exam skill:** Configure an agent to be invoked in a CI workflow.

When someone adds the label `agent-ready` to an issue, this workflow assigns the issue to the Copilot
cloud agent with your implementer agent.

### Do it

1. In `.github/workflows`, create `assign-to-copilot.yml`. Paste and save:
   ```yaml
   # Invokes the Copilot cloud agent from a workflow: adding the label "agent-ready"
   # to an issue assigns it to Copilot with the implementer custom agent.
   name: Assign agent-ready issues to Copilot

   on:
     issues:
       types: [labeled]

   permissions:
     contents: read

   jobs:
     assign:
       if: github.event.label.name == 'agent-ready'
       runs-on: ubuntu-latest
       steps:
         - name: Assign the issue to the Copilot cloud agent
           env:
             GH_TOKEN: ${{ secrets.COPILOT_ASSIGN_TOKEN }}
             REPO: ${{ github.repository }}
             ISSUE: ${{ github.event.issue.number }}
           run: |
             gh api --method POST "/repos/$REPO/issues/$ISSUE/assignees" --input - <<EOF
             {
               "assignees": ["copilot-swe-agent[bot]"],
               "agent_assignment": {
                 "target_repo": "$REPO",
                 "base_branch": "main",
                 "custom_agent": "implementer"
               }
             }
             EOF
   ```
2. Create a token the workflow can use. The assignment API needs a token that belongs to a user; the
   workflow's built-in `GITHUB_TOKEN` cannot assign Copilot.
   1. GitHub: your avatar > **Settings** > **Developer settings** > **Personal access tokens** >
      **Fine-grained tokens** > **Generate new token**.
   2. Name `copilot-assign`. Expiration **30 days**.
   3. Repository access: **Only select repositories** > `agentic-ops-lab`.
   4. Repository permissions: **Actions**, **Contents**, **Issues** and **Pull requests**: **Read and write**.
      (Metadata: Read is added for you.)
   5. **Generate token** and copy it.
3. In the repository: **Settings** > **Secrets and variables** > **Actions** > **New repository secret**.
   Name `COPILOT_ASSIGN_TOKEN`, paste the token, **Add secret**.
4. **Issues** > **Labels** > **New label**. Name `agent-ready` > **Create label**.
5. Run the check, then ship the branch with the message
   `Agent config: tools, MCP, setup steps, escalation, CI invocation`. It must be on `main` before
   Phase 10: GitHub runs issue workflows, setup steps and custom agents from the default branch.
6. After the merge: **Actions** > **Copilot Setup Steps** > **Run workflow** > **Run workflow**.
   Expected: green. The environment the agent will get is proven to work.

### Check (run before you ship)

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 9
```

### Know for the exam

- Other ways to start the cloud agent: assign the issue to **Copilot** in the issue sidebar; mention
  `@copilot` in a pull request comment; the **Agents** tab or panel; Session Target **Cloud** in VS Code.
- API: `POST /repos/{owner}/{repo}/issues/{number}/assignees` with `copilot-swe-agent[bot]` and an
  `agent_assignment` object (`target_repo`, `base_branch`, `custom_instructions`, `custom_agent`, `model`).
  GraphQL has the same fields. This API is in public preview.
- Copilot CLI can also run inside a workflow: `copilot -p "<task>" --allow-tool ... --deny-tool ...`
  authenticated with a token in `COPILOT_GITHUB_TOKEN`.

---

## Phase 10: Let the agent create the branch and pull request (30 min)

**Exam skills:** Enable an agent to perform autonomous actions, including creating branches and
pull requests. Configure an agent's scope to a specific repository. Configure an agent to use
branch-based scope. Implement retries. Implement traceability and accountability for agent actions.

### Do it

1. **Issues** > **New issue** > **Agent task**:

   | Field | Text |
   |---|---|
   | Title | `[agent] Build classify` |
   | Goal | Every incident gets a severity from the severity matrix. |
   | Inputs | `specs/product/severity-matrix.spec.md`, `src/incidentd/models.py` |
   | Steps for the agent | 1. Write `plans/classify.md` and commit it. 2. Implement `assign_severity`. 3. Run the classify tests and the drift check. |
   | Outputs (files to change) | `src/incidentd/classify.py` |
   | Success criteria | `python -m pytest -q tests/test_classify.py`: 2 passed, 0 skipped. `python scripts/check_scope.py` prints PASS. |
   | Out of scope | Other modules, tests, specs, new dependencies |
2. In the issue's right sidebar, **Labels** > `agent-ready`.
3. Open **Actions**. Expected: **Assign agent-ready issues to Copilot** runs and turns green. Back on
   the issue, **Assignees** shows **Copilot** and, within a minute, a linked draft pull request appears.
   If the workflow fails, assign it by hand: **Assignees** > **Copilot**, pick the agent **implementer**,
   then **Assign**. Then check the token permissions in Phase 9.
4. Open the pull request and click **View session**. Watch it read `AGENTS.md`, commit
   `plans/classify.md`, write the code and run the tests.
5. When the session ends, the merge box shows **Approve and run workflows**. Click it so CI runs.
   (Workflows never run on the agent's pull requests until a person with write access approves them.)
6. Review **Files changed**. Expected: only `plans/classify.md` and `src/incidentd/classify.py`.
   If **ci / scope** fails (for example the agent added a test file), retry with guidance: comment
   ```text
   @copilot The scope check failed. Remove every change to files that are not in plans/classify.md.
   ```
   The agent pushes a fix to the same branch.
7. Click **Ready for review**, then **Merge pull request** > **Confirm merge**.
8. Trace it. On `main`, open `src/incidentd/classify.py` > **Blame**. Click the commit: Copilot is the
   author and you are the co-author. The commit links to the pull request, the pull request to the
   issue and to the session log.
9. In VS Code:
   ```powershell
   git switch main
   git pull
   git fetch --prune
   ```

### Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 10
```

### Know for the exam

- Repository scope: the cloud agent works only in the repository where the task was created.
- Branch scope: it creates one `copilot/...` branch per task and can only push there. It cannot push to
  other branches, approve or merge. The person who asked for the work cannot approve its pull request.
- Rulesets and branch protection apply to it. CodeQL, secret scanning, the advisory database and Copilot
  code review check its changes. Sessions on Actions stop after 59 minutes.
- Turning off the workflow approval: **Settings > Copilot > Cloud agent > Policies > Require approval for workflow runs**.
- Retries: comment `@copilot` with what went wrong; re-run failed CI jobs. Rollback: Lab 4. Escalation:
  the `BLOCKED:` rule in `AGENTS.md`.
