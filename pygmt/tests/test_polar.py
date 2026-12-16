"""
Test Figure.polar.
"""

from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pygmt import Figure
from pygmt.clib import Session
from pygmt.exceptions import (
    GMTCLibError,
    GMTParameterError,
    GMTTypeError,
    GMTValueError,
)
from pygmt.helpers.testing import check_figures_equal

# Synthetic observations for a single earthquake. Include both numeric-looking
# and alphanumeric station codes, all three polarity classes, and angles on
# either side of 90 degrees.
RECORDS = [
    ("0042", 11.0, 147.0, "c"),
    ("B123", 247.0, 120.0, "d"),
    ("C345", 288.0, 74.0, "+"),
    ("D456", 223.0, 112.0, "-"),
    ("E789", 212.0, 109.0, "."),
]
TEXT = "\n".join(" ".join(map(str, row)) for row in RECORDS) + "\n"


@pytest.fixture(name="station_file")
def fixture_station_file(tmp_path):
    """
    Write a valid GMT station table to a path containing a space.
    """
    path = tmp_path / "station observations.txt"
    path.write_text(TEXT, encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "input_type", ["path", "str", "stringio", "array", "dataframe"]
)
@check_figures_equal()
def test_polar_input_types(station_file, input_type):
    """
    Compare native GMT plotting with each documented wrapper input type.

    Comparing against the native module avoids requiring a new binary image baseline.
    Visible station labels also make the leading zeros in station 0042 significant.
    """
    if input_type == "path":
        data = station_file
    elif input_type == "str":
        data = str(station_file)
    elif input_type == "stringio":
        data = StringIO("# station azimuth takeoff polarity\n\n" + TEXT)
    elif input_type == "array":
        data = np.array(RECORDS, dtype=object)
    else:
        data = pd.DataFrame(
            RECORDS,
            columns=["station", "azimuth", "takeoff", "polarity"],
            index=[100, 200, 300, 400, 500],
        )

    fig_ref = Figure()
    with Session() as lib:
        lib.call_module(
            module="polar",
            args=[
                str(station_file),
                "-Baf",
                "-D239.5/34.5",
                "-Ewhite",
                "-Flightgray",
                "-Gblack",
                "-JM8c",
                "-M2.8c",
                "-N",
                "-Qe0.5p,black",
                "-Qf0.5p,black",
                "-Qg0.5p,black",
                "-R239/240/34/35.2",
                "-Sc0.18c",
                "-T+f7p",
                "-W0.5p",
            ],
        )

    fig_test = Figure()
    fig_test.polar(
        data=data,
        region=[239, 240, 34, 35.2],
        projection="M8c",
        frame="af",
        center=[239.5, 34.5],
        size="2.8c",
        style="c0.18c",
        compression_fill="black",
        extension_fill="white",
        background_fill="lightgray",
        pen="0.5p",
        outline=["e0.5p,black", "f0.5p,black", "g0.5p,black"],
        station_labels="+f7p",
        no_clip=True,
    )
    return fig_ref, fig_test


@check_figures_equal()
def test_polar_inherit_region_projection(station_file):
    """
    Overlay polar observations on an existing map without repeating its settings.
    """
    fig_ref = Figure()
    fig_ref.basemap(region=[239, 240, 34, 35.2], projection="M8c", frame=True)
    with Session() as lib:
        lib.call_module(
            module="polar",
            args=[
                str(station_file),
                "-D239.5/34.5",
                "-M2c",
                "-Qf",
                "-Sc0.18c",
                "-T",
            ],
        )

    fig_test = Figure()
    fig_test.basemap(region=[239, 240, 34, 35.2], projection="M8c", frame=True)
    fig_test.polar(
        data=StringIO(TEXT),
        center="239.5/34.5",
        size="2c",
        style="c0.18c",
        outline="f",
        station_labels=True,
    )
    return fig_ref, fig_test


def test_polar_serialized_station_code(monkeypatch):
    """
    Confirm mixed table inputs reach GMT as text with no header or DataFrame index.
    """
    fig = Figure()
    original_call_module = Session.call_module
    observed = []
    paths = []

    def capture_call_module(self, module, args):
        """
        Capture only the polar call; forward figure activation to GMT.
        """
        if module == "polar":
            # Read the temporary table while it exists during the GMT call.
            path = Path(args[0])
            paths.append(path)
            observed.append(path.read_text(encoding="utf-8"))
        else:
            original_call_module(self, module, args)

    monkeypatch.setattr(Session, "call_module", capture_call_module)

    data = pd.DataFrame(RECORDS, index=[100, 200, 300, 400, 500])
    fig.polar(data=data, center=[239.5, 34.5], size="2c", style="c0.18c")

    assert len(observed) == 1
    assert not paths[0].exists()
    rows = [line.split() for line in observed[0].splitlines()]
    assert all(len(row) == 4 for row in rows)
    assert [row[0] for row in rows] == [record[0] for record in RECORDS]
    assert [row[3] for row in rows] == [record[3] for record in RECORDS]
    np.testing.assert_allclose(
        np.asarray([row[1:3] for row in rows], dtype=float),
        np.asarray([record[1:3] for record in RECORDS], dtype=float),
    )


def test_polar_temp_file_cleanup_on_error(monkeypatch):
    """
    Clean up an in-memory input file even when the native GMT module fails.
    """
    fig = Figure()
    original_call_module = Session.call_module
    paths = []

    def fail_call_module(self, module, args):
        """
        Simulate a failed native polar call after the temporary file is created.
        """
        if module == "polar":
            path = Path(args[0])
            assert path.is_file()
            paths.append(path)
            msg = "Simulated polar module failure."
            raise GMTCLibError(msg)
        original_call_module(self, module, args)

    monkeypatch.setattr(Session, "call_module", fail_call_module)

    with pytest.raises(GMTCLibError, match="Simulated polar module failure"):
        fig.polar(data=StringIO(TEXT), center=[239.5, 34.5], size="2c", style="c0.18c")

    assert len(paths) == 1
    assert not paths[0].exists()


@pytest.mark.parametrize("missing_parameter", ["center", "size", "style"])
def test_polar_missing_required_parameter(missing_parameter):
    """
    Reject None for each required plotting parameter.
    """
    fig = Figure()
    kwargs = {
        "data": StringIO(TEXT),
        "center": [239.5, 34.5],
        "size": "2c",
        "style": "c0.18c",
    }
    kwargs[missing_parameter] = None
    with pytest.raises(GMTParameterError, match=missing_parameter):
        fig.polar(**kwargs)


@pytest.mark.parametrize(
    "data",
    [
        np.array(["AA", 0, 90, "c"], dtype=object),
        np.empty((0, 4)),
        np.array([["AA", 0, 90]], dtype=object),
        pd.DataFrame([["AA", 0, 90, "c", "extra"]]),
        StringIO(""),
        StringIO("# comments only\n"),
        StringIO("AA 0 90\n"),
        StringIO("AA 0 90 c extra\n"),
        StringIO("> segment\nAA 0 90 c\n"),
        np.array([["two words", 0, 90, "c"]], dtype=object),
        np.array([["X" * 64, 0, 90, "c"]], dtype=object),
        np.array([["AA", "bad", 90, "c"]], dtype=object),
        np.array([["AA", np.nan, 90, "c"]], dtype=object),
        np.array([["AA", 0, np.inf, "c"]], dtype=object),
        np.array([["AA", 0, -1, "c"]], dtype=object),
        np.array([["AA", 0, 181, "c"]], dtype=object),
        np.array([["AA", 0, 90, "up"]], dtype=object),
        np.array([["AA", 0, 90, " "]], dtype=object),
    ],
)
def test_polar_invalid_records(data):
    """
    Reject incorrect shapes or unsafe/malformed in-memory records before native GMT.
    """
    fig = Figure()
    with pytest.raises(GMTValueError):
        fig.polar(data=data, center=[239.5, 34.5], size="2c", style="c0.18c")


@pytest.mark.parametrize("data", [45, None])
def test_polar_invalid_data_type(data):
    """
    Reject an unsupported data type.
    """
    fig = Figure()
    with pytest.raises(GMTTypeError):
        fig.polar(data=data, center=[239.5, 34.5], size="2c", style="c0.18c")


def test_polar_empty_input_path():
    """
    Reject an empty input file name before invoking GMT.
    """
    fig = Figure()
    with pytest.raises(GMTValueError, match="input file name"):
        fig.polar(data="", center=[239.5, 34.5], size="2c", style="c0.18c")
