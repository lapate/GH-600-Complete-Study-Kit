# GH-600 Complete Study Kit

Everything for the GH-600 exam (Developing in Agentic AI Systems) in one place.

| Folder | What's inside | When to use it |
|---|---|---|
| `01-Start-Here` | This guide, the video list, and the change log | First |
| `02-Complete-Lab` | Seven labs (one per exam domain), the starter repository, worked solutions, answer key | Main hands-on study path |
| `03-Practice-Exam` | 100 practice questions and a separate answer key | After the labs |

## Suggested path

1. Watch the overview videos in `GH-600-Video-Resources.md`.
2. Do `02-Complete-Lab`, starting with `Lab-0-Setup.md`. Each lab covers one exam domain, so to drill a weak
   domain later, repeat just that lab.
3. Take the practice exam. Repeat the lab for any domain where you score under 80%.

## How the lab works

- Every configuration you create is a real file that GitHub Copilot, VS Code or GitHub reads. There are no
  documents to fill in for their own sake.
- Every step is one action with the result you should see.
- Every phase ends with `.venv\Scripts\python.exe scripts\labcheck.py <phase>`, which prints PASS or FAIL for each item.
- Every file you create exists, finished, in `02-Complete-Lab/solutions/` at the same path.

What changed since earlier versions: `LAB-CHANGE-LOG.md` in this folder.
