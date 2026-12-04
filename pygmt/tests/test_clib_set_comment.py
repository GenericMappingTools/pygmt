"""
Test the Session.set_comment method.
"""

import ctypes as ctp
from pathlib import Path

import pytest
from pygmt.clib import Session
from pygmt.exceptions import GMTCLibError, GMTValueError


@pytest.mark.parametrize(
    ("mode", "expected_headers"),
    [
        ("GMT_COMMENT_IS_TEXT", ["# Original header", "# LIST", "# Crête"]),
        ("GMT_COMMENT_IS_RESET", ["# Crête"]),
    ],
)
def test_set_comment_writes_table_headers(
    tmp_path, monkeypatch, mode, expected_headers
):
    """
    Check that GMT appends or replaces table headers and preserves UTF-8 text.
    """
    monkeypatch.chdir(tmp_path)
    source = Path("input.txt")
    source.write_text("# Original header\n0\n1\n", encoding="utf-8")
    output = Path("output.txt")
    family = "GMT_IS_DATASET"
    geometry = "GMT_IS_POINT"

    with Session() as lib:
        data = lib.read_data(source.name, kind="dataset", geometry=geometry)
        lib.set_comment(family, "GMT_COMMENT_IS_TEXT", "LIST", data)
        lib.set_comment(family, mode, "Crête", data)
        with lib.open_virtualfile(family, geometry, "GMT_IN", data) as vfname:
            lib.call_module("gmtconvert", args=[vfname, "-ho", f"->{output.name}"])

    lines = output.read_text(encoding="utf-8").splitlines()
    assert [line for line in lines if not line.startswith("# Command :")] == [
        *expected_headers,
        "0",
        "1",
    ]


@pytest.mark.parametrize(
    ("mode", "comment"),
    [
        ("GMT_COMMENT_IS_OPTION", "LIST"),
        ("GMT_COMMENT_IS_TEXT", "LIST\0header"),
        ("GMT_COMMENT_IS_TEXT", "\ud800"),
    ],
)
def test_set_comment_rejects_non_text_input(mode, comment):
    """
    Check that invalid text input raises a Python error before calling GMT.
    """
    with Session() as lib, pytest.raises(GMTValueError):
        lib.set_comment("GMT_IS_DATASET", mode, comment, ctp.c_void_p())


def test_set_comment_reports_gmt_error():
    """
    Check that a non-zero return code from GMT raises GMTCLibError.
    """
    with Session() as lib, pytest.raises(GMTCLibError):
        lib.set_comment("GMT_IS_DATASET", "GMT_COMMENT_IS_TEXT", "LIST", ctp.c_void_p())
