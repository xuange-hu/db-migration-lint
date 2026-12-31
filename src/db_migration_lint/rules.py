"""Rules: DM001 DROP without backup, DM002 DELETE without WHERE,
DM003 no down, DM004 type change, DM005 no locking."""
from __future__ import annotations

from dataclasses import dataclass

from .model import Migration


@dataclass
class Issue:
    rule: str
    severity: str
    message: str
    fix: str
    where: str = ""


def check_migration(m: Migration) -> list[Issue]:
    out: list[Issue] = []

    # DM001 — DROP TABLE without backup
    if m.has_drop:
        out.append(Issue(
            "DM001", "critical",
            "DROP TABLE without a backup step (data loss)",
            "add a backup step before the DROP, or use a soft-delete pattern",
            m.path,
        ))

    # DM002 — DELETE without WHERE
    if m.has_delete_without_where:
        out.append(Issue(
            "DM002", "critical",
            "DELETE without WHERE (mass data loss)",
            "add a WHERE clause or use a soft-delete pattern",
            m.path,
        ))

    # DM003 — no down/rollback
    if not m.has_down:
        out.append(Issue(
            "DM003", "high",
            "no down/rollback migration (one-way door)",
            "add a down migration that reverses this migration",
            m.path,
        ))

    # DM004 — column type change (data loss risk)
    if m.has_type_change:
        out.append(Issue(
            "DM004", "high",
            "column type change may lose data (e.g. VARCHAR→INT)",
            "add a data migration step that converts data before the type change",
            m.path,
        ))

    # DM005 — no locking
    if not m.has_locking:
        out.append(Issue(
            "DM005", "medium",
            "migration has no locking (concurrent migration risk)",
            "add LOCK TABLE or run inside a transaction",
            m.path,
        ))

    return out


RULES = [
    ("DM001", "critical", "DROP TABLE without backup (data loss)"),
    ("DM002", "critical", "DELETE without WHERE (mass data loss)"),
    ("DM003", "high", "no down/rollback migration"),
    ("DM004", "high", "column type change may lose data"),
    ("DM005", "medium", "migration has no locking"),
]
