from db_migration_lint.model import Migration
from db_migration_lint.rules import RULES, check_migration


def _mig(**kw):
    base = dict(path="t.sql")
    base.update(kw)
    return Migration(**base)


def test_clean_migration_is_silent():
    m = _mig(has_drop=False, has_delete_without_where=False, has_down=True,
             has_type_change=False, has_locking=True)
    assert check_migration(m) == []


def test_dm001_drop():
    assert any(i.rule == "DM001" for i in check_migration(_mig(has_drop=True)))


def test_dm002_delete_no_where():
    assert any(i.rule == "DM002" for i in check_migration(_mig(has_delete_without_where=True)))


def test_dm003_no_down():
    assert any(i.rule == "DM003" for i in check_migration(_mig(has_down=False)))


def test_dm004_type_change():
    assert any(i.rule == "DM004" for i in check_migration(_mig(has_type_change=True)))


def test_dm005_no_locking():
    assert any(i.rule == "DM005" for i in check_migration(_mig(has_locking=False)))


def test_rules_table_complete():
    ids = {r[0] for r in RULES}
    assert {"DM001", "DM002", "DM003", "DM004", "DM005"} == ids
