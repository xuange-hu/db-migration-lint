"""db-migration-lint — database migration auditor."""
__version__ = "0.1.0"

from db_migration_lint.model import Migration, MigrationError, load
from db_migration_lint.rules import RULES, check_migration
from db_migration_lint.engine import Report, exit_code, scan_file, scan_paths, summary_line

__all__ = [
    "Migration", "MigrationError", "load",
    "RULES", "check_migration",
    "Report", "exit_code", "scan_file", "scan_paths", "summary_line",
]
