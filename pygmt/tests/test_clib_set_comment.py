"""
Test the Session.set_comment method.
"""

import ctypes as ctp

import pytest
from pygmt.clib import Session
from pygmt.exceptions import GMTCLibError, GMTValueError


def test_set_comment_writes_table_headers(tmp_path):
    """
    Check that GMT appends and replaces table headers and preserves UTF-8 text.
    """
    source = tmp_path / "input.txt"
    source.write_text("# Original header\n0\n1\n", encoding="utf-8")
    family = "GMT_IS_DATASET"
    geometry = "GMT_IS_POINT"

    with Session() as lib:
        data = lib.read_data(str(source), kind="dataset", geometry=geometry)
        table = data.contents.table[0].contents
        assert table.header[: table.n_headers] == [b"Original header"]

        lib.set_comment(family, "GMT_COMMENT_IS_TEXT", "LIST", data)
        assert table.header[: table.n_headers] == [b"Original header", b"LIST"]

        lib.set_comment(family, "GMT_COMMENT_IS_RESET", "Crête", data)
        assert table.header[: table.n_headers] == ["Crête".encode()]


@pytest.mark.parametrize(
    ("mode", "comment"),
    [
        ("GMT_COMMENT_IS_TITLE", "LIST"),
        ("GMT_COMMENT_IS_TEXT", "LIST\0header"),
        ("GMT_COMMENT_IS_TEXT", "\ud800"),
    ],
)
def test_set_comment_rejects_invalid_mode_or_text(mode, comment):
    """
    Check that invalid mode or text raises an exception.
    """
    with Session() as lib, pytest.raises(GMTValueError):
        lib.set_comment("GMT_IS_DATASET", mode, comment, ctp.c_void_p())


def test_set_comment_reports_gmt_error():
    """
    Check that setting a comment to an empty container raises an exception.
    """
    with Session() as lib, pytest.raises(GMTCLibError):
        lib.set_comment("GMT_IS_DATASET", "GMT_COMMENT_IS_TEXT", "LIST", ctp.c_void_p())
