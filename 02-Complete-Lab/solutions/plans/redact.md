# Plan: Build redact

## Goal
Emails, SSNs and phone numbers are masked before an incident is stored.

## Inputs
- specs/product/pii-redaction.spec.md
- src/incidentd/models.py
- AGENTS.md

## Steps
1. Add the three patterns (email, SSN, phone) using the standard library re module.
2. Implement redact_pii applying them in spec order: email, SSN, phone.
3. Run the redact tests and the drift check.

## Files to change
- src/incidentd/redact.py

## Success criteria
- `python -m pytest -q tests/test_redact.py`: 3 passed, 0 failed, 0 skipped
- `scripts/check_scope.py` prints PASS

## Risks and open questions
- None

## Progress
- [x] Step 1
- [x] Step 2
- [x] Step 3

## Decisions
- The phone pattern starts with (?<!\w) instead of \b so that '(415) 555-1234' is matched.
