"""
Test pygmt.sphdistance.
"""

from pathlib import Path

import numpy as np
import numpy.testing as npt
import pytest
import xarray as xr
from pygmt import sphdistance
from pygmt.clib import Session
from pygmt.enums import GridRegistration, GridType
from pygmt.exceptions import GMTCLibError, GMTInvalidInput, GMTParameterError
from pygmt.helpers import GMTTempFile


@pytest.fixture(scope="module", name="array")
def fixture_array():
    """
    Load the table data.
    """
    coords_list = [[85.5, 22.3], [82.3, 22.6], [85.8, 22.4], [86.5, 23.3]]
    return np.array(coords_list)


@pytest.fixture(scope="module", name="polygons")
def fixture_polygons(array, tmp_path_factory):
    """
    Precompute Voronoi polygons from the coordinate table.
    """
    polygons = tmp_path_factory.mktemp("voronoi") / "polygons.txt"
    # Precompute Voronoi polygons using sphtriangulate.
    with Session() as lib:
        with lib.virtualfile_in(check_kind="vector", data=array) as vintbl:
            lib.call_module("sphtriangulate", [vintbl, "-Qv", f"->{polygons}"])
    return polygons


@pytest.mark.parametrize("voronoi", [None, False])
def test_sphdistance_xy_inputs(voronoi):
    """
    Test inputs using separate xy arguments.
    """
    y = [22.3, 22.6, 22.4, 23.3]
    x = [85.5, 82.3, 85.8, 86.5]
    temp_grid = sphdistance(
        x=x, y=y, voronoi=voronoi, spacing=[1, 2], region=[82, 87, 22, 24]
    )
    assert temp_grid.dims == ("lat", "lon")
    assert temp_grid.gmt.gtype is GridType.GEOGRAPHIC
    assert temp_grid.gmt.registration is GridRegistration.GRIDLINE
    npt.assert_allclose(temp_grid.max(), 232977.546875)
    npt.assert_allclose(temp_grid.min(), 0)
    npt.assert_allclose(temp_grid.median(), 0)
    npt.assert_allclose(temp_grid.mean(), 62469.17)


def test_sphdistance_outgrid(array):
    """
    Test sphdistance with a set outgrid.
    """
    with GMTTempFile(suffix=".nc") as tmpfile:
        result = sphdistance(
            data=array, outgrid=tmpfile.name, spacing=1, region=[82, 87, 22, 24]
        )
        assert result is None  # return value is None
        assert Path(tmpfile.name).stat().st_size > 0  # check that outgrid exists


@pytest.mark.benchmark
def test_sphdistance_no_outgrid(array):
    """
    Test sphdistance with no set outgrid.
    """
    temp_grid = sphdistance(data=array, spacing=[1, 2], region=[82, 87, 22, 24])
    assert temp_grid.dims == ("lat", "lon")
    assert temp_grid.gmt.gtype is GridType.GEOGRAPHIC
    assert temp_grid.gmt.registration is GridRegistration.GRIDLINE
    npt.assert_allclose(temp_grid.max(), 232977.546875)
    npt.assert_allclose(temp_grid.min(), 0)
    npt.assert_allclose(temp_grid.median(), 0)
    npt.assert_allclose(temp_grid.mean(), 62469.17)


@pytest.mark.parametrize("with_node_table", [False, True])
def test_sphdistance_voronoi(array, polygons, tmp_path, with_node_table):
    """
    Use precomputed Voronoi polygons in place of a coordinate table.
    """
    nodes = tmp_path / "nodes.txt" if with_node_table else None
    if nodes is not None:
        # Write the node table for the polygons computed from the same coordinates.
        with Session() as lib:
            with lib.virtualfile_in(check_kind="vector", data=array) as vintbl:
                lib.call_module("sphtriangulate", [vintbl, "-Qv", "-A", f"-N{nodes}"])

    expected = sphdistance(data=array, spacing=[1, 1], region=[82, 87, 22, 24])
    actual = sphdistance(
        voronoi=polygons, node_table=nodes, spacing=[1, 1], region=[82, 87, 22, 24]
    )
    assert actual is not None
    assert expected is not None
    xr.testing.assert_allclose(a=actual, b=expected, rtol=1e-6, atol=0)


def test_sphdistance_fails(array):
    """
    Check that sphdistance fails correctly when neither increment nor region is given.
    """
    with pytest.raises(GMTParameterError):
        sphdistance(data=array)


@pytest.mark.parametrize(
    ("params", "match"),
    [
        ({}, "No input data provided"),
        ({"node_table": "nodes.txt"}, "No input data provided"),
        ({"x": [85.5]}, "Must provide both x and y"),
        ({"y": [22.3]}, "Must provide both x and y"),
    ],
)
def test_sphdistance_fails_without_position_data(params, match):
    """
    Check that a coordinate table is required when Voronoi polygons are not given.
    """
    with pytest.raises(GMTInvalidInput, match=match):
        sphdistance(**params, spacing=[1, 1], region=[82, 87, 22, 24])


@pytest.mark.parametrize("position", ["matrix", "file", "xy", "x"])
def test_sphdistance_fails_with_voronoi(array, polygons, tmp_path, position):
    """
    Check that Voronoi polygons cannot be combined with position data.
    """
    path = tmp_path / "sites.txt"
    np.savetxt(path, array)
    params = {
        "matrix": {"data": array},
        "file": {"data": path},
        "xy": {"x": array[:, 0], "y": array[:, 1]},
        "x": {"x": array[:, 0]},
    }[position]
    # Raised by PyGMT before GMT is called, so no input is silently discarded.
    with pytest.raises(GMTParameterError, match="Conflicting parameters"):
        sphdistance(voronoi=polygons, **params, spacing=[1, 1], region=[82, 87, 22, 24])


def test_sphdistance_empty_voronoi():
    """
    An empty -Q is not a Voronoi file and still requires a coordinate table.
    """
    with pytest.raises(GMTInvalidInput, match="No input data provided"):
        sphdistance(voronoi="", spacing=[1, 1], region=[82, 87, 22, 24])


def test_sphdistance_empty_voronoi_with_data(array):
    """
    An empty -Q reaches GMT unchanged, which rejects the bare option.
    """
    with pytest.raises(GMTCLibError, match="No argument provided"):
        sphdistance(data=array, voronoi="", spacing=[1, 1], region=[82, 87, 22, 24])
