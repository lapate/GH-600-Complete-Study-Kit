# Plan: Build route

## Goal
Every incident gets the assignee that matches its severity.

## Inputs
- specs/product/incident-service.spec.md
- src/incidentd/models.py
- AGENTS.md

## Steps
1. Add ROUTING_TABLE mapping each Severity to its assignee from the spec.
2. Implement route() as a lookup in ROUTING_TABLE.
3. Run the route tests and the drift check.

## Files to change
- src/incidentd/route.py

## Success criteria
- `python -m pytest -q tests/test_route.py`: 1 passed, 0 failed, 0 skipped
- `scripts/check_scope.py` prints PASS

## Risks and open questions
- None

## Progress
- [x] Step 1
- [x] Step 2
- [x] Step 3

## Decisions
- A dict lookup instead of if/elif: one place to change when the table changes.
- Resumed in a new chat at Step 2; Step 1 was not redone.
