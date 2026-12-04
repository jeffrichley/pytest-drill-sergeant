"""Shapes spelled like pytest's temp-dir fixtures that are not the fixture: only
a built-in fixture taken as the test's parameter is a temp dir. Analysed, never
run."""

from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

tmp_path = Path("src")


def test_module_name_is_not_the_fixture():
    assert "retry=True" in (tmp_path / "client.py").read_text()  # expect: DS603


def test_local_name_is_not_the_fixture():
    tmpdir = Path("src")
    source = (tmpdir / "client.py").read_text()
    assert "DEBUG = False" in source  # expect: DS603


def test_fixture_name_on_another_parameter_is_not_the_fixture(tmp_path_factory, root):
    assert "TODO" not in (tmp_path / "app.py").read_text()  # expect: DS603
