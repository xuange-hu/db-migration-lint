"""Migration model: parse SQL migration files for destructive operations."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


class MigrationError(ValueError):
    """Raised when a migration file cannot be parsed."""


@dataclass
class Migration:
    path: str = ""
    has_drop: bool = False
    has_delete_without_where: bool = False
    has_down: bool = False
    has_type_change: bool = False
    has_locking: bool = False


DROP_RE = re.compile(r"\bDROP\s+TABLE\b", re.I)
DELETE_RE = re.compile(r"\bDELETE\s+FROM\b(?!\s+\w+\s+WHERE)", re.I)
WHERE_RE = re.compile(r"\bWHERE\b", re.I)
DOWN_RE = re.compile(r"(def\s+down|reverse|rollback|--\s*down)", re.I)
TYPE_CHANGE_RE = re.compile(r"(VARCHAR|TEXT|INT|BIGINT|DECIMAL)\s*[\(\d,\s]*\s*(INT|VARCHAR|TEXT|DECIMAL)", re.I)
LOCK_RE = re.compile(r"(LOCK\s+TABLE|FOR\s+UPDATE|BEGIN|TRANSACTION)", re.I)


def load(path: str | Path) -> Migration:
    p = Path(path)
    if not p.exists():
        raise MigrationError(f"no such file: {p}")
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise MigrationError(f"unreadable: {exc}") from exc
    m = Migration()
    m.has_drop = bool(DROP_RE.search(text))
    # DELETE without WHERE
    for dm in DELETE_RE.finditer(text):
        line_start = text.rfind("\n", 0, dm.start()) + 1
        line_end = text.find("\n", dm.end())
        line = text[line_start:line_end if line_end != -1 else len(text)]
        if not WHERE_RE.search(line):
            m.has_delete_without_where = True
            break
    m.has_down = bool(DOWN_RE.search(text))
    m.has_type_change = bool(TYPE_CHANGE_RE.search(text))
    m.has_locking = bool(LOCK_RE.search(text))
    m.path = str(p)
    return m
