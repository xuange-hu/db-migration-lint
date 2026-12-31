from db_migration_lint.cli import main


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


VULN_SQL = (
    "DROP TABLE users;\n"
    "DELETE FROM logs;\n"
)


def test_scan_reports_and_exit_code(tmp_path, capsys):
    p = _write(tmp_path, "001.sql", VULN_SQL)
    assert main(["scan", str(p)]) == 1
    out = capsys.readouterr().out
    assert "DM001" in out and "DM002" in out


def test_scan_clean_exit_zero(tmp_path, capsys):
    p = _write(tmp_path, "001.sql", (
        "CREATE TABLE users (id INT);\n"
        "-- down: remove table users\n"
        "LOCK TABLE users;\n"
    ))
    assert main(["scan", str(p)]) == 0
    assert "no findings" in capsys.readouterr().out


def test_missing_file_exit_two(tmp_path, capsys):
    assert main(["scan", str(tmp_path / "gone.sql")]) == 2
    assert "no such file" in capsys.readouterr().err


def test_rules_subcommand(tmp_path, capsys):
    assert main(["rules"]) == 0
    out = capsys.readouterr().out
    assert "DM001" in out and "DM005" in out


def test_no_command_is_usage_error(capsys):
    import pytest

    with pytest.raises(SystemExit):
        main([])
