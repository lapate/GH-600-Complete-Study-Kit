"""Classify: assign a severity from the severity matrix."""

from __future__ import annotations

from .models import Incident, Severity

# Keyword matrix — highest matching tier wins (see specs/product/severity-matrix.spec.md).
SEV1_KEYWORDS = ("outage", "down", "breach", "data loss", "security incident", "unavailable")
SEV2_KEYWORDS = ("degraded", "elevated error", "partial", "latency", "high error rate")
SEV3_KEYWORDS = ("warning", "intermittent", "minor", "slow")


def assign_severity(incident: Incident) -> Severity:
    """Return the severity for an incident based on title + description keywords."""
    text = f"{incident.title} {incident.description}".lower()
    if any(k in text for k in SEV1_KEYWORDS):
        return Severity.SEV1
    if any(k in text for k in SEV2_KEYWORDS):
        return Severity.SEV2
    if any(k in text for k in SEV3_KEYWORDS):
        return Severity.SEV3
    return Severity.SEV4
