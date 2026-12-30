# Plan: Build ingest

## Goal
Incoming payloads are validated and normalized into Incident objects with a stable id.

## Inputs
- specs/product/incident-service.spec.md
- src/incidentd/models.py
- AGENTS.md

## Steps
1. Implement idempotency_key: sha256 of source|title|reporter, each stripped and lowercased; first 16 hex characters.
2. Implement normalize: raise ValidationError naming missing or blank required fields; return a trimmed Incident whose id is the key.
3. Run the ingest tests and the drift check.

## Files to change
- src/incidentd/ingest.py

## Success criteria
- `python -m pytest -q tests/test_ingest.py`: 4 passed, 0 failed, 0 skipped
- `scripts/check_scope.py` prints PASS

## Risks and open questions
- None

## Progress
- [x] Step 1
- [x] Step 2
- [x] Step 3

## Decisions
- Key uses hashlib.sha256 (standard library and stable across runs; the built-in hash() is not).
