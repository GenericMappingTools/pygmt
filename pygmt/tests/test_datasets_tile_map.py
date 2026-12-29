"""
Test loading XYZ tiles across the dateline without contacting a tile server.
"""

from unittest.mock import patch

import numpy as np
import numpy.testing as npt
import pytest
from pygmt.datasets import load_tile_map

contextily = pytest.importorskip("contextily")
pytest.importorskip("rioxarray")


def _fetch_tile(url, *_args, **_kwargs):
    """
    Encode longitude hemisphere and zoom in each tile's RGB values.
    """
    zoom, x, _ = map(int, url.split("/")[-3:])
    tile = np.full((128, 128, 4), [0, zoom, 0, 255], dtype=np.uint8)
    if zoom == 0:
        tile[:, :64, 0] = 1
        tile[:, 64:, 0] = 2
    else:
        tile[:, :, 0] = 1 if x < 2 ** (zoom - 1) else 2
    return tile


@pytest.mark.parametrize(
    ("region", "zoom", "zoom_adjust", "expected_zoom"),
    [
        ([120, 190, -48, -9], "auto", None, 4),
        ([141, 181, -2, 3], "auto", 1, 6),
        ([180, 210, -20, 10], 4, None, 4),
        ([210, 250, -20, 10], 4, None, 4),
        ([0, 360, -60, 60], 0, None, 0),
        ([180, 220, -6, 12], 0, None, 0),
        ([0, 360, -60, 60], "auto", None, 1),
    ],
)
def test_load_tile_map_longitude_360(
    monkeypatch, region, zoom, zoom_adjust, expected_zoom
):
    """
    Request real XYZ tile indices and reproject the mosaic onto one continuous axis.
    """
    monkeypatch.setattr(contextily.tile, "_fetch_tile", _fetch_tile)
    raster = load_tile_map(
        region=region,
        source="https://example.invalid/{z}/{x}/{y}",
        crs="OGC:CRS84",
        zoom=zoom,
        zoom_adjust=zoom_adjust,
    )
    west, east, south, north = region
    left, bottom, right, top = raster.rio.bounds()
    assert -1e-8 <= left <= west + 1e-8
    assert east - 1e-8 <= right <= 360 + 1e-8
    assert bottom <= south < north <= top
    assert raster.rio.crs == "OGC:CRS84"
    assert np.all(np.diff(raster.x) > 0)
    # Sample near both edges and just to either side of the dateline.
    row = raster.sel(y=(south + north) / 2, method="nearest")
    positions = [west + 0.5, east - 0.5]
    if west < 180 < east:
        dx = raster.rio.resolution()[0]
        positions.extend([180 - dx, 180 + dx])
    for longitude in positions:
        pixel = row.sel(x=longitude, method="nearest")
        npt.assert_array_equal(pixel, [2 if longitude < 180 else 1, expected_zoom, 0])


@pytest.mark.parametrize(
    ("region", "lonlat", "crs"),
    [
        ([-150, -140, 15, 35], True, "OGC:CRS84"),
        ([120, 190, -48, -9], True, "EPSG:3857"),
        ([120, 190, -48, -9], False, "OGC:CRS84"),
    ],
)
def test_load_tile_map_unwrapped(region, lonlat, crs):
    """
    Pass ordinary regions and projected coordinates to Contextily unchanged.
    """
    with patch("contextily.bounds2img") as fetch:
        fetch.return_value = np.zeros((16, 16, 4), dtype=np.uint8), (0, 1000, 0, 1000)
        load_tile_map(region=region, lonlat=lonlat, crs=crs)
    fetch.assert_called_once()
    assert fetch.call_args.kwargs["ll"] is lonlat
    assert [fetch.call_args.kwargs[k] for k in ("w", "e", "s", "n")] == region
