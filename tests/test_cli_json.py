"""`drill-sergeant check --format json`: the machine-readable report."""

import json

import pytest

pytestmark = pytest.mark.integration


def _report(result):
    """The JSON report a `--format json` run printed on stdout."""
    return json.loads(result.stdout)


@pytest.fixture
def warn_test(tmp_path):
    """A test file in `tmp_path`, `test_warn.py`, with one finding (DS101 on line 1)
    reported at the `warn` level by a `pytest.ini` beside it."""
    (tmp_path / "pytest.ini").write_text(
        "[pytest]\ndrill_sergeant_levels = DS101=warn\n"
    )
    path = tmp_path / "test_warn.py"
    path.write_text("def test_warn():\n    run()\n")
    return path


def test_format_json_prints_one_document_with_the_schema_version(
    cli, assertion_free_test
):
    result = cli("check", "--format", "json", "test_it.py")

    assert _report(result)["schema_version"] == 1


def test_format_json_lists_each_finding_with_its_rule_file_line_severity_and_message(
    cli, assertion_free_test
):
    result = cli("check", "--format", "json", "test_it.py")

    [finding] = _report(result)["findings"]
    assert finding["rule"] == "DS101"
    assert finding["file"] == "test_it.py"
    assert finding["line"] == 1
    assert finding["severity"] == "fail"
    assert finding["test"] == "test_it"
    assert finding["message"]
    assert finding["name"]
    assert finding["why"]
    assert finding["fix"]


def test_format_json_summarises_findings_by_severity_waived_and_files(
    cli, assertion_free_test, tmp_path
):
    (tmp_path / "test_waived.py").write_text(
        "def test_waived():  # drill: waive DS101 -- smoke test\n    run()\n"
    )

    result = cli("check", "--format", "json", "test_waived.py", "test_it.py")

    assert _report(result)["summary"] == {
        "total": 1,
        "fail": 1,
        "warn": 0,
        "waived": 1,
        "files": 1,
    }


def test_format_json_counts_a_warn_finding_as_a_warning(cli, warn_test):
    result = cli("check", "--format", "json", "test_warn.py")

    report = _report(result)
    assert [f["severity"] for f in report["findings"]] == ["warn"]
    assert report["summary"]["warn"] == 1
    assert report["summary"]["fail"] == 0
    assert result.exit_code == 0


def test_format_json_on_a_clean_file_is_an_empty_report(cli, clean_test):
    result = cli("check", "--format", "json", "test_ok.py")

    report = _report(result)
    assert report["findings"] == []
    assert report["summary"]["total"] == 0


def test_format_json_keeps_the_exit_codes(cli, assertion_free_test, clean_test):
    assert cli("check", "--format", "json", "test_ok.py").exit_code == 0
    assert cli("check", "--format", "json", "test_it.py").exit_code == 1
    assert cli("check", "--format", "json", "nowhere").exit_code == 2


def test_format_json_lists_waived_findings_with_their_reason(cli, waived_test):
    result = cli("check", "--format", "json", "test_waived.py")

    report = _report(result)
    [waived] = report["waived"]
    assert waived["rule"] == "DS101"
    assert waived["reason"] == "smoke test"
    assert report["findings"] == []


def test_format_json_is_the_same_bytes_on_every_run(cli, assertion_free_test):
    first = cli("check", "--format", "json", "test_it.py").stdout
    second = cli("check", "--format", "json", "test_it.py").stdout

    assert first == second


def test_format_json_keeps_the_fields_a_reader_depends_on(cli, assertion_free_test):
    report = _report(cli("check", "--format", "json", "test_it.py"))

    assert set(report) >= {"schema_version", "findings", "waived", "summary", "note"}
    assert set(report["summary"]) >= {"total", "fail", "warn", "waived", "files"}
    assert set(report["findings"][0]) >= {
        "rule",
        "file",
        "line",
        "severity",
        "message",
        "test",
    }


def test_format_text_is_the_default(cli, assertion_free_test):
    default = cli("check", "test_it.py").output

    assert cli("check", "--format", "text", "test_it.py").output == default
    assert "DS101" in default
    assert not default.lstrip().startswith("{")


def test_format_refuses_an_unknown_format(cli, clean_test):
    assert cli("check", "--format", "xml", "test_ok.py").exit_code == 2
