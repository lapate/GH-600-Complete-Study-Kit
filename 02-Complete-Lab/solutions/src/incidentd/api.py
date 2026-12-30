"""API layer: an in-memory store wiring the full pipeline.

create -> normalize -> redact PII -> classify severity -> route -> store (idempotent).
Stdlib only; no web framework required. The spec describes a FastAPI mapping as
an extension, but the reference layer is framework-free so tests run anywhere.
"""

from __future__ import annotations

from typing import List, Optional

from .classify import assign_severity
from .ingest import normalize
from .models import Incident, Severity, Status
from .redact import redact_pii
from .route import route


class Store:
    def __init__(self) -> None:
        self._by_id: dict[str, Incident] = {}

    def create_incident(self, payload: dict) -> Incident:
        inc = normalize(payload)
        # Idempotency: a repeat of the same incident returns the stored one.
        if inc.id in self._by_id:
            return self._by_id[inc.id]
        inc.description = redact_pii(inc.description)  # compliance: redact before storage
        inc.severity = assign_severity(inc)
        inc.assignee = route(inc)
        inc.status = Status.ASSIGNED
        self._by_id[inc.id] = inc
        return inc

    def get_incident(self, incident_id: str) -> Optional[Incident]:
        return self._by_id.get(incident_id)

    def list_incidents(self, *, severity: Optional[Severity] = None, limit: int = 50, offset: int = 0) -> List[Incident]:
        items = [i for i in self._by_id.values() if severity is None or i.severity == severity]
        items.sort(key=lambda i: i.id)
        return items[offset : offset + limit]
