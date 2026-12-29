"""Verify the line numbers shown next to submitted code and logs."""

import re

import pytest

from app.results import routes


@pytest.mark.parametrize("filename, content, expected", [
    ("empty.py", "", []),
    ("single.py", "print(1)", [1]),
    ("without_newline.py", "a\nb", [1, 2]),
    ("with_newline.py", "a\nb\n", [1, 2]),
    ("blank_line.py", "a\n\nb\n", [1, 2, 3]),
    ("log.txt", "\x1b[31merror\x1b[0m\nnext", [1, 2]),
])
def test_inspect_line_numbers(client, tmp_path, monkeypatch, filename, content, expected):
    """Count every source line once, starting with one."""
    monkeypatch.setattr(routes, "APP_BASE_PATH", str(tmp_path))
    directory = tmp_path / "correct" / "temp" / "submission"
    directory.mkdir(parents=True)
    (directory / filename).write_text(content, encoding="utf-8")

    response = client.get("/results/browse/submission/" + filename)

    assert response.status_code == 200
    numbers = re.findall(r'<span class="line">(\d+) \|</span>', response.get_data(as_text=True))
    assert [int(number) for number in numbers] == expected
