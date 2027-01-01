
import os
import sys

import pytest

from repo_health_checker.checker import check_repository


def test_check_repository_finds_existing_files(tmp_path):
    (tmp_path / "README.md").touch()
    (tmp_path / ".gitignore").touch()
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_example.py").touch()
    (tmp_path / "src").mkdir()

    results = check_repository(tmp_path)

    assert results["README.md"] is True
    assert results["LICENSE"] is False
    assert results[".gitignore"] is True
    assert results["src/"] is True
    assert results["tests/"] is True


def test_check_repository_detects_missing_src(tmp_path):
    (tmp_path / "README.md").touch()
    (tmp_path / ".gitignore").touch()
    (tmp_path / "tests").mkdir()

    results = check_repository(tmp_path)

    assert results["src/"] is False


def test_check_repository_detects_empty_tests_directory(tmp_path):
    (tmp_path / "README.md").touch()
    (tmp_path / ".gitignore").touch()
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()

    results = check_repository(tmp_path)

    assert results["tests/"] is False


@pytest.mark.skipif(
    sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
    reason="POSIX chmod 000 does not restrict root or Windows",
)
def test_check_repository_handles_unreadable_tests_directory(tmp_path):
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_example.py").touch()
    os.chmod(tests_dir, 0o000)
    try:
        results = check_repository(tmp_path)
    finally:
        os.chmod(tests_dir, 0o755)

    assert results["tests/"] is False
