# Lab 0: Setup (30 minutes)

You build one small service, `incidentd`, with AI agents doing the coding. Your job is the
one the exam tests: plan the agents' work, give them the right tools, check their output,
and put guardrails around them. Every file you create in this lab is a real file that
GitHub Copilot, VS Code or GitHub Actions reads. Nothing is there just for show.

## How every phase is laid out

- **Exam skills**: the exact study-guide bullets the phase covers.
- **Do it**: numbered steps, one action each. "Expected" tells you what you should see.
- **Check**: one command that checks your work and prints PASS or FAIL for each item.
- **Know for the exam**: facts the exam asks about that you can't practise in a personal repo.

Commands are for Windows PowerShell in the VS Code terminal. Always run them from the
repository folder (`C:\labs\agentic-ops-lab`).

Read this guide in Markdown preview (open the file, then **Ctrl+Shift+V**) or on GitHub, and copy
code blocks from there so the indentation is right. Every file you create also exists, finished,
under the same path in `02-Complete-Lab\solutions\`. Compare with it when a step goes wrong.
`AGENTS.md` there is the final version: you build it up one section per lab.

## What you need

| Item | Notes |
|---|---|
| VS Code, latest version | Signed in to GitHub with the account that has Copilot |
| Git for Windows | https://git-scm.com |
| Python 3.10 or newer | From python.org. During setup tick **Add python.exe to PATH** |
| A GitHub account with a paid Copilot plan | The Copilot cloud agent is not part of Copilot Free |

## Do it

1. Unzip the study kit. Copy the folder `02-Complete-Lab\agentic-ops-lab` to `C:\labs\agentic-ops-lab`.
   If you have a repository from an earlier version of this lab, use a new folder and a new
   repository name (for example `agentic-ops-lab-v2`) and use that name wherever this guide says `agentic-ops-lab`.
2. On github.com, click **+** (top right) > **New repository**.
3. Repository name: `agentic-ops-lab`. Select **Public** (code scanning and environment approvals
   are free only on public repositories). Leave README, .gitignore and license **off**. Click **Create repository**.
4. In VS Code: **File > Open Folder** > `C:\labs\agentic-ops-lab` > **Select Folder**.
   If VS Code asks whether you trust the authors, click **Yes, I trust the authors**.
   (MCP servers and hooks only run in a trusted folder.)
5. **Terminal > New Terminal**. Expected: the prompt ends with `C:\labs\agentic-ops-lab>`.
6. Only if you have never used Git on this computer, set your name and email:
   ```powershell
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```
7. Put the starter files on GitHub. Replace `<you>` with your GitHub username:
   ```powershell
   git init -b main
   git add -A
   git commit -m "Starter repo"
   git remote add origin https://github.com/<you>/agentic-ops-lab.git
   git push -u origin main
   ```
   Expected: the first push opens a browser sign-in. Refresh the GitHub page: you see the files.
8. Check Python: `python --version`. Expected: `Python 3.10` or newer.
9. Create the project's own Python environment and install pytest into it:
   ```powershell
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   ```
10. Run the tests:
    ```powershell
    .venv\Scripts\python.exe -m pytest -q -rs
    ```
    Expected: six `SKIPPED ... not built yet` lines and `16 skipped`. Nothing is built yet.
    This guide always uses `.venv\Scripts\python.exe` so the right Python, with pytest, runs
    every time. Plain `python -m pytest` fails because pytest is only installed in `.venv`.
11. In VS Code press **Ctrl+Shift+P**, run **Python: Select Interpreter** and choose the one marked `.venv`.
12. On GitHub, open the repository's **Settings** > **General**. Under **Pull Requests**, tick
    **Automatically delete head branches**. Branches are then deleted for you after each merge.
13. Open Chat with **Ctrl+Alt+I** and click **+** (New Chat). Look at the controls in the chat input box:
    - **Session Target** should say **Copilot**. If it says Local, change it to Copilot.
    - The **agent picker** says **Agent**. You will add your own agents in Lab 1.
    - The **permissions picker** should say **Manual permissions**. Keep it that way for the whole lab:
      you approve every terminal command the agent wants to run.

## Check

```powershell
.venv\Scripts\python.exe scripts\labcheck.py 0
```
Expected: every line PASS and `ALL PASS: Phase 0`.

## How to ship a branch

You will do this at the end of most phases. One branch and one pull request (PR) per purpose:
configuration changes go in their own PR, and each agent task gets its own PR. This keeps the
drift check meaningful (Lab 3) and each change easy to review.

1. `git add -A`
2. `git commit -m "<message from the phase>"`
3. `git push -u origin <branch name>`
4. On GitHub, click **Compare & pull request** in the yellow bar, then **Create pull request**.
   If the phase gives you text for the description, paste it before you click.
5. Wait for the checks **ci / test** and **ci / scope** to turn green (one to two minutes).
   Click **Details** next to a check to see its log.
6. Click **Merge pull request** > **Confirm merge**. GitHub deletes the branch.
7. Back in VS Code:
   ```powershell
   git switch main
   git pull
   git branch -d <branch name>
   git fetch --prune
   ```
