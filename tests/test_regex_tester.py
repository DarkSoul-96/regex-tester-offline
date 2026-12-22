import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from regex_tester import find_matches, main, parse_flags, replace  # noqa: E402


def test_finds_all_matches_with_spans():
    matches = find_matches(r"\d+", "a12 b345")
    assert [m["match"] for m in matches] == ["12", "345"]
    assert matches[0]["start"] == 1 and matches[0]["end"] == 3


def test_groups_and_named_groups():
    matches = find_matches(r"(?P<year>\d{4})-(\d{2})", "on 2026-12-22")
    assert matches[0]["groups"] == ["2026", "12"]
    assert matches[0]["named_groups"] == {"year": "2026"}


def test_ignore_case_and_multiline_flags():
    assert len(find_matches(r"^error", "Error\nerror", "im")) == 2


def test_arabic_text():
    matches = find_matches(r"\d+", "السعر 250 جنيه وخصم 30")
    assert [m["match"] for m in matches] == ["250", "30"]


def test_no_match_returns_empty():
    assert find_matches(r"xyz", "abc") == []


def test_invalid_regex_raises():
    with pytest.raises(ValueError, match="invalid regex"):
        find_matches(r"(", "abc")


def test_unknown_flag_raises():
    with pytest.raises(ValueError, match="unknown flag"):
        parse_flags("z")


def test_replace_preview_with_backreference():
    new_text, count = replace(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", "2026-12-22")
    assert new_text == "22/12/2026" and count == 1


def test_cli_exit_codes_and_json(capsys):
    assert main([r"\d+", "a1 b2", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["match_count"] == 2
    assert main([r"xyz", "abc"]) == 1
    assert main([r"(", "abc"]) == 2


def test_cli_runs_as_script():
    script = Path(__file__).resolve().parents[1] / "regex_tester.py"
    result = subprocess.run(
        [sys.executable, str(script), r"\w+@\w+\.\w+", "mail me at a@b.co"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "a@b.co" in result.stdout
