# db-migration-lint

Audit **database migration files** (SQL, Django/Alembic/ActiveRecord) for
the operational risks that cause outages: destructive operations
(`DROP TABLE`, `DELETE` without `WHERE`), missing down migrations
(no rollback), data loss from column type changes, and missing table
locking.

A migration without a rollback is a one-way door. `db-migration-lint`
is the lint for it.

## Install

```bash
pip install db-migration-lint
```

## Quick start (中文)

```bash
# 审计一个数据库迁移文件（SQL/YAML）
db-migration-lint scan migrations/001_create_users.sql

# 列出规则
db-migration-lint rules
```

退出码：0 干净 · 1 有发现 · 2 解析错误。

## Usage (English)

```bash
# audit one migration file
db-migration-lint scan migrations/001_create_users.sql

# list the rule set
db-migration-lint rules
```

Exit codes: 0 clean · 1 findings · 2 parse error.

## Rules

| ID | Severity | What it catches |
|----|----------|-----------------|
| DM001 | critical | `DROP TABLE` without a backup step (data loss) |
| DM002 | critical | `DELETE` without `WHERE` (mass data loss) |
| DM003 | high | No down/rollback migration (one-way door) |
| DM004 | high | Column type change that may lose data (e.g. VARCHAR→INT) |
| DM005 | medium | Migration has no locking (concurrent migration risk) |

## Test

```bash
python -m pytest -q
```

## Known limits

- Audits the *migration text*, not the running database.
- Destructive operation detection is SQL-pattern based; ORM-specific
  constructs need a mapping file (planned).
