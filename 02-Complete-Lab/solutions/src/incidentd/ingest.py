"""Ingest: validate and normalize raw incidents."""

from __future__ import annotations

import hashlib

from .models import Incident, ValidationError

REQUIRED_FIELDS = ("source", "title", "description", "reporter")


def idempotency_key(raw: dict) -> str:
    """Stable 16-char key from the natural identity of an incident.

    Two payloads with the same source+title+reporter are the same incident.
    """
    basis = "|".join(str(raw.get(k, "")).strip().lower() for k in ("source", "title", "reporter"))
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]


def normalize(raw: dict) -> Incident:
    """Validate required fields and return a normalized Incident.

    Raises ValidationError if any required field is missing or blank.
    """
    missing = [k for k in REQUIRED_FIELDS if not str(raw.get(k, "")).strip()]
    if missing:
        raise ValidationError(f"missing required fields: {sorted(missing)}")
    return Incident(
        id=idempotency_key(raw),
        source=str(raw["source"]).strip(),
        title=str(raw["title"]).strip(),
        description=str(raw["description"]).strip(),
        reporter=str(raw["reporter"]).strip(),
    )
