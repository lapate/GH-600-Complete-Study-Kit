"""Export incidents to CSV."""

from __future__ import annotations

import csv
import io
from typing import List

from .models import Incident

HEADER = ("id", "severity", "assignee", "status", "title")


def to_csv(incidents: List[Incident]) -> str:
    """Return the incidents as CSV text with the header id,severity,assignee,status,title."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for inc in incidents:
        writer.writerow([inc.id, inc.severity.value, inc.assignee or "", inc.status.value, inc.title])
    return buf.getvalue()
