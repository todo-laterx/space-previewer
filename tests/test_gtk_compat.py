"""Source checks for GTK 4 APIs newer than the oldest supported release.

Ubuntu 22.04 and Linux Mint 21 ship GTK 4.6. Calling a method added in a later
GTK release raises AttributeError there, so these checks do not require GTK.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"

# method -> GTK version that added it, and the 4.6-safe replacement.
NEWER_THAN_GTK_4_6 = {
    "set_placeholder_text": (
        "4.10 (Gtk.SearchEntry)",
        'set_property("placeholder-text", ...)',
    ),
}


@pytest.mark.parametrize("method", sorted(NEWER_THAN_GTK_4_6))
def test_no_calls_to_gtk_apis_newer_than_4_6(method):
    if not SRC.is_dir():
        pytest.skip("src/ is not present in this checkout")

    pattern = re.compile(rf"\.{method}\(")
    found = [
        f"{path.relative_to(SRC.parent)}:{lineno}"
        for path in sorted(SRC.rglob("*.py"))
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if pattern.search(line)
    ]

    added_in, replacement = NEWER_THAN_GTK_4_6[method]
    assert not found, (
        f"{method}() needs GTK {added_in}; use {replacement} instead: {found}"
    )
