"""
Test Figure.tilemap.
"""

import importlib.util
from unittest.mock import patch

import pytest
from pygmt import Figure
from pygmt.params import Axis

try:
    import contextily

    _HAS_CONTEXTILY = True
except ImportError:
    _HAS_CONTEXTILY = False

_HAS_RIOXARRAY = bool(importlib.util.find_spec("rioxarray"))


@pytest.mark.mpl_image_compare
@pytest.mark.skipif(not _HAS_CONTEXTILY, reason="contextily is not installed")
def test_tilemap_web_mercator():
    """
    Create a tilemap plot in Spherical Mercator projection (EPSG:3857).
    """
    fig = Figure()
    fig.tilemap(
        region=[-20000000.0, 20000000.0, -20000000.0, 20000000.0],
        zoom=0,
        source=contextily.providers.OpenStreetMap.Mapnik,
        lonlat=False,
        frame=Axis(annot=True, tick=True, grid=True),
    )
    return fig


@pytest.mark.benchmark
@pytest.mark.mpl_image_compare
@pytest.mark.skipif(
    not (_HAS_CONTEXTILY and _HAS_RIOXARRAY),
    reason="contextily and rioxarray are not installed",
)
def test_tilemap_ogc_crs84():
    """
    Create a tilemap plot using longitude/latitude coordinates (OGC:CRS84), centred on
    the international date line.
    """
    fig = Figure()
    fig.tilemap(
        region=[-180.0, 180.0, -90, 90],
        zoom=0,
        source=contextily.providers.OpenStreetMap.Mapnik,
        frame=Axis(annot=True, tick=True, grid=True),
        projection="R180/5c",
    )
    return fig


@pytest.mark.skipif(
    not (_HAS_CONTEXTILY and _HAS_RIOXARRAY),
    reason="contextily and rioxarray are not installed",
)
def test_tilemap_ogc_crs84_crosses_dateline():
    """Create a tilemap with a longitude range in the 0-360 convention."""
    fig = Figure()
    fig.tilemap(
        region=[120.0, 190.0, -48.0, -9.0],
        zoom=2,
        source=contextily.providers.OpenStreetMap.Mapnik,
        frame=Axis(annot=True, tick=True, grid=True),
        projection="R155/5c",
    )


@pytest.mark.skipif(
    not (_HAS_CONTEXTILY and _HAS_RIOXARRAY),
    reason="contextily and rioxarray are not installed",
)
def test_tilemap_ogc_crs84_single_0_360_region():
    """Create a tilemap for a single region in the 0-360 convention."""
    fig = Figure()
    fig.tilemap(
        region=[200.0, 250.0, -48.0, -9.0],
        zoom=2,
        source=contextily.providers.OpenStreetMap.Mapnik,
        frame=Axis(annot=True, tick=True, grid=True),
        projection="R225/5c",
    )


@pytest.mark.mpl_image_compare
@pytest.mark.parametrize("no_clip", [False, True])
@pytest.mark.skipif(
    not (_HAS_CONTEXTILY and _HAS_RIOXARRAY),
    reason="contextily and rioxarray are not installed",
)
def test_tilemap_no_clip(no_clip):
    """
    Create a tilemap plot clipped to the Southern Hemisphere when no_clip is False, but
    for the whole globe when no_clip is True.
    """
    fig = Figure()
    fig.tilemap(
        region=[-180.0, 180.0, -90, 0.6886],
        zoom=0,
        source=contextily.providers.OpenStreetMap.Mapnik,
        frame=Axis(annot=True, tick=True, grid=True),
        projection="H180/5c",
        no_clip=no_clip,
    )
    return fig


@pytest.mark.skipif(_HAS_CONTEXTILY, reason="contextily is installed.")
def test_tilemap_no_contextily():
    """
    Raise an ImportError when contextily is not installed.
    """
    fig = Figure()
    with pytest.raises(ImportError, match=r"Package `contextily` is required"):
        fig.tilemap(
            region=[-20000000.0, 20000000.0, -20000000.0, 20000000.0],
            zoom=0,
            lonlat=False,
            frame=Axis(annot=True, tick=True, grid=True),
        )


@pytest.mark.skipif(_HAS_RIOXARRAY, reason="rioxarray is installed.")
def test_tilemap_no_rioxarray():
    """
    Raise an ImportError when rioxarray is not installed and contextily is installed.
    """
    fig = Figure()
    # In our CI, contextily and rioxarray are installed together, so we will see the
    # error about contextily, not rioxarray. Here we mock contextily as installed, to
    # make sure that we see the rioxarray error message when rioxarray is not installed.
    with patch("pygmt.datasets.tile_map._HAS_CONTEXTILY", True):
        with pytest.raises(ImportError, match=r"Package `rioxarray` is required"):
            fig.tilemap(
                region=[-180.0, 180.0, -90, 90],
                zoom=0,
                lonlat=True,
                frame=Axis(annot=True, tick=True, grid=True),
            )
