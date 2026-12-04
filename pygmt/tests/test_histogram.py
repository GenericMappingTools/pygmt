"""
Test Figure.histogram.
"""

import numpy as np
import pandas as pd
import pytest
from pygmt import Figure, makecpt
from pygmt.exceptions import GMTParameterError, GMTTypeError, GMTValueError
from pygmt.helpers import GMTTempFile
from pygmt.params import Axis


@pytest.fixture(scope="module", name="data", params=[list, pd.Series])
def fixture_data(request):
    """
    Return a list of integers to be used in the histogram.
    """
    data = [1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 4, 5, 6, 7, 8, 8, 8, 8, 8, 8]
    return request.param(data)


@pytest.fixture(scope="module", name="weights")
def fixture_weights():
    """
    Return a list of weights to be used in the histogram.
    """
    return [
        0.1,
        0.1,
        0.2,
        0.2,
        0.3,
        0.3,
        0.4,
        0.4,
        0.5,
        0.5,
        0.6,
        0.6,
        0.7,
        0.7,
        0.8,
        0.8,
        0.9,
        0.9,
        1.0,
        1.0,
    ]


@pytest.mark.benchmark
@pytest.mark.mpl_image_compare(filename="test_histogram.png")
def test_histogram(data):
    """
    Test plotting a histogram using a sequence of integers from a table.
    """
    fig = Figure()
    fig.histogram(
        data=data,
        projection="X10c/10c",
        region=[0, 9, 0, 6],
        series=1,
        frame=Axis(annot=True),
        fill="green",
    )
    return fig


@pytest.mark.mpl_image_compare(filename="test_histogram.png")
def test_histogram_series_nparray(data):
    """
    Test plotting a histogram with bin boundaries passed as a numpy array.
    """
    fig = Figure()
    fig.histogram(
        data=data,
        projection="X10c/10c",
        region=[0, 9, 0, 6],
        series=np.arange(0, 10),
        frame=Axis(annot=True),
        fill="green",
    )
    return fig


@pytest.mark.mpl_image_compare(
    filename="test_histogram_series_min_max_inc_with_region.png"
)
@pytest.mark.parametrize("series", [[2, 6, 1], "2/6/1"], ids=["minmax", "string"])
def test_histogram_series_min_max_inc_with_region(data, series):
    """
    Test that the min/max in 'series' are not overridden by 'region'.

    The first panel has no region, so the x-range of the plot is set by 'series'. The
    second panel uses the values as bin boundaries and the third panel centers the bins
    on the values (center=True).

    See https://github.com/GenericMappingTools/gmt/issues/9330.
    """
    fig = Figure()
    kwargs = {
        "projection": "X10c/10c",
        "series": series,
        "frame": True,
        "fill": "green",
    }
    fig.histogram(data=data, **kwargs)
    fig.shift_origin(xshift="w+2c")
    fig.histogram(data=data, region=[0, 9, 0, 6], **kwargs)
    fig.shift_origin(xshift="w+2c")
    fig.histogram(data=data, region=[0, 9, 0, 6], center=True, **kwargs)
    return fig


def test_histogram_baroffset(data):
    """
    Test passing bar_offset requires bar_width.
    """
    fig = Figure()
    with pytest.raises(GMTParameterError):
        fig.histogram(
            data=data,
            projection="X10c/10c",
            region=[0, 9, 0, 6],
            series=1,
            frame=Axis(annot=True),
            fill="green",
            bar_offset=0.25,
        )


@pytest.mark.mpl_image_compare(filename="test_histogram_fill.png")
def test_histogram_fill(data):
    """
    Test filling bars with constant color and lookup table values.
    """
    kwargs = {
        "data": data,
        "projection": "X5c/5c",
        "region": [0, 10, 0, 8],
        "series": 1,
        "frame": Axis(annot=True),
    }
    fig = Figure()
    # Constant fill
    fig.histogram(fill="green", **kwargs)
    fig.shift_origin(xshift=6)
    # Fill bars by bin position
    makecpt(cmap="viridis", series=[0, 9, 1])
    fig.histogram(fill="position", **kwargs)
    fig.colorbar(frame=True)
    # Fill bars by bin value
    fig.shift_origin(xshift=6)
    makecpt(cmap="viridis", series=[0, 6, 1])
    fig.histogram(fill="value", **kwargs)
    fig.colorbar(frame=True)
    return fig


@pytest.mark.mpl_image_compare(filename="test_histogram_fill.png")
def test_histogram_fill_old_cmap_syntax(data):
    """
    Test filling bars with constant color and lookup table values.
    """
    kwargs = {
        "data": data,
        "projection": "X5c/5c",
        "region": [0, 10, 0, 8],
        "series": 1,
        "frame": Axis(annot=True),
    }
    fig = Figure()
    # Constant fill
    fig.histogram(fill="green", **kwargs)
    fig.shift_origin(xshift=6)
    # Fill bars by bin position
    makecpt(cmap="viridis", series=[0, 9, 1])
    fig.histogram(cmap=True, **kwargs)
    fig.colorbar(frame=True)
    # Fill bars by bin value
    fig.shift_origin(xshift=6)
    makecpt(cmap="viridis", series=[0, 6, 1])
    fig.histogram(cmap="+b", **kwargs)
    fig.colorbar(frame=True)
    return fig


def test_histogram_fill_color_with_cmap(data):
    """
    Test that a constant fill color cannot be combined with cmap.
    """
    fig = Figure()
    with pytest.raises(GMTParameterError):
        fig.histogram(
            data=data,
            projection="X10c/10c",
            region=[0, 9, 0, 8],
            series=1,
            cmap=True,
            fill="green",
        )


@pytest.mark.mpl_image_compare(filename="test_histogram_weights.png")
def test_histogram_weights_file(data, weights):
    """
    Test weights given in the second column of a data file.
    """
    kwargs = {
        "series": 1,
        "region": [0, 10, 0, 6],
        "projection": "X8c/5c",
        "frame": Axis(annot=True),
        "fill": "lightblue",
    }
    with GMTTempFile() as tmpfile:
        np.savetxt(
            tmpfile.name, np.column_stack([data, weights]), header="data,weights"
        )
        fig = Figure()
        fig.histogram(data=tmpfile.name, weights=True, **kwargs)
        return fig


@pytest.mark.mpl_image_compare(filename="test_histogram_weights.png")
def test_histogram_weights_2darray(data, weights):
    """
    Test weights given in the second column of a 2-D sequence.
    """
    kwargs = {
        "series": 1,
        "region": [0, 10, 0, 6],
        "projection": "X8c/5c",
        "frame": Axis(annot=True),
        "fill": "lightblue",
    }
    _data = np.column_stack([data, weights])
    fig = Figure()
    fig.histogram(data=_data, weights=True, **kwargs)
    return fig


@pytest.mark.mpl_image_compare(filename="test_histogram_weights.png")
def test_histogram_weights_array(data, weights):
    """
    Test weights given as a 1-D array alongside 1-D data.
    """
    kwargs = {
        "series": 1,
        "region": [0, 10, 0, 6],
        "projection": "X8c/5c",
        "frame": Axis(annot=True),
        "fill": "lightblue",
    }
    fig = Figure()
    fig.histogram(data=data, weights=weights, **kwargs)
    return fig


def test_histogram_weights_array_invalid_data():
    """
    Test that passing weights as an array requires data to be a 1-D sequence.
    """
    fig = Figure()
    with pytest.raises(GMTTypeError):
        fig.histogram(data="input.txt", series=1, weights=[0.5, 1.0, 2.0])


@pytest.mark.mpl_image_compare(filename="test_histogram_weights.png")
def test_histogram_histtype_old_syntax(data, weights):
    """
    Test the legacy histtype syntax, which appends the "+w" modifier to the type.
    """
    kwargs = {
        "series": 1,
        "region": [0, 10, 0, 6],
        "projection": "X8c/5c",
        "frame": Axis(annot=True),
        "fill": "lightblue",
    }
    _data = np.column_stack([data, weights])
    fig = Figure()
    fig.histogram(data=_data, histtype="0+w", **kwargs)
    return fig


def test_histogram_histtype_old_syntax_with_weights(data):
    """
    Test that the legacy "+w" syntax cannot be combined with the weights parameter.
    """
    fig = Figure()
    with pytest.raises(GMTParameterError):
        fig.histogram(data=data, series=1, histtype="0+w", weights=True)


def test_histogram_histtype_invalid(data):
    """
    Test that an invalid histtype is still rejected, not passed through as legacy.
    """
    fig = Figure()
    with pytest.raises(GMTValueError):
        fig.histogram(data=data, series=1, histtype="bogus")
