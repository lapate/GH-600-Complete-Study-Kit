"""Route: assign an owner from severity."""

from __future__ import annotations

from .models import Incident, Severity

ROUTING_TABLE = {
    Severity.SEV1: "oncall-primary",
    Severity.SEV2: "oncall-secondary",
    Severity.SEV3: "team-triage",
    Severity.SEV4: "backlog",
}


def route(incident: Incident) -> str:
    """Return the assignee for an incident's severity."""
    return ROUTING_TABLE[incident.severity]
