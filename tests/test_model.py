import pytest

from db_migration_lint.model import Migration, MigrationError, load


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_load_sql(tmp_path):
    p = _write(tmp_path, "001.sql", (
        "CREATE TABLE users (id INT, name VARCHAR(100));\n"
        "INSERT INTO users VALUES (1, 'alice');\n"
    ))
    m = load(p)
    assert isinstance(m, Migration)
    assert m.has_drop is False


def test_load_drop(tmp_path):
    p = _write(tmp_path, "002.sql", "DROP TABLE users;\n")
    m = load(p)
    assert m.has_drop is True


def test_missing_file(tmp_path):
    with pytest.raises(MigrationError):
        load(tmp_path / "gone.sql")
