"""
Test the region property of the Figure class.
"""

import numpy as np
import numpy.testing as npt
from pygmt import Figure


def test_figure_region():
    """
    Extract the plot region for the figure.
    """
    region = [0, 1, 2, 3]
    fig = Figure()
    fig.basemap(region=region, projection="X1id/1id", frame=True)
    npt.assert_allclose(fig.region, np.array(region))


def test_figure_region_not_set():
    """
    Make sure the region property is None if not set.
    """
    fig = Figure()
    assert fig.region is None


def test_figure_region_multiple_figures():
    """
    Make sure the region argument is for the current figure.
    """
    region1 = [-10, 2, 0.355, 67]
    fig1 = Figure()
    fig1.basemap(region=region1, projection="X1id/1id", frame=True)

    fig2 = Figure()
    fig2.basemap(region="g", projection="X3id/3id", frame=True)

    npt.assert_allclose(fig1.region, np.array(region1))
    npt.assert_allclose(fig2.region, np.array([0.0, 360.0, -90.0, 90.0]))


def test_figure_region_country_codes():
    """
    Extract the plot region for the figure using country codes.
    """
    fig = Figure()
    fig.basemap(region="JP", projection="M3i", frame=True)
    npt.assert_allclose(
        fig.region, np.array([122.938515, 145.820877, 20.528774, 45.523136])
    )
    fig = Figure()
    fig.basemap(region="g", projection="X3id/3id", frame=True)
    npt.assert_allclose(fig.region, np.array([0.0, 360.0, -90.0, 90.0]))


def test_figure_region_current_plot():
    """
    Make sure the region is for the current plot, not the first plot of the figure.
    """
    fig = Figure()
    fig.basemap(region=[0, 10, 0, 10], projection="X4c", frame=True)
    fig.shift_origin(xshift="w+1c")
    # Ensure region is for the 2nd plot.
    fig.basemap(region=[0, 100, 0, 50], projection="X4c", frame=True)
    npt.assert_allclose(fig.region, [0, 100, 0, 50])
    # Ensure region is for the plot in the inset.
    with fig.inset(position="TR", width="2c", height="2c"):
        fig.basemap(region=[50, 60, 50, 60], projection="M?", frame=True)
        npt.assert_allclose(fig.region, [50, 60, 50, 60])
    npt.assert_allclose(fig.region, [0, 100, 0, 50])

    # Ensure region is correct in subplots.
    with fig.subplot(nrows=1, ncols=2, subsize=("4c", "4c"), frame="af"):
        fig.basemap(region=[0, 10, 0, 10], projection="X?", frame=True, panel=0)
        npt.assert_allclose(fig.region, [0, 10, 0, 10])
        fig.basemap(region=[0, 100, 0, 50], projection="X?", frame=True, panel=1)
        npt.assert_allclose(fig.region, [0, 100, 0, 50])
        with fig.set_panel(panel=0):
            npt.assert_allclose(fig.region, [0, 10, 0, 10])
