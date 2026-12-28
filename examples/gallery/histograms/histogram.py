"""
Histogram
=========

The :meth:`pygmt.Figure.histogram` method can plot regular histograms. Using the
``series`` parameter allows to set the interval for the width of each bar. The quantity
each bar represents (a count or a percentage) can be selected via the ``histtype``
parameter.
"""

# %%
import numpy as np
import pygmt
from pygmt.params import Axis, Frame

# Generate random data from a normal distribution
rng = np.random.default_rng(seed=100)
mean, stddev = 100, 25  # mean and standard deviation of distribution
data = rng.normal(loc=mean, scale=stddev, size=521)


fig = pygmt.Figure()
fig.histogram(
    data=data,
    frame=Frame(
        axes="WSne",
        title="Histogram",
        fill="lightgray",
        xaxis=Axis(label="Elevation (m)"),
        yaxis=Axis(label="Counts"),
    ),
    series=5,  # Generate equal-width bins with bin width of 5
    fill="red3",  # Fill the bars with color "red3"
    pen="1p",  # Draw the bar outlines with a width of 1 point
)
fig.show()
