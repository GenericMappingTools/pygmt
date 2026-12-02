"""
sphdistance - Create Voronoi distance, node, or natural nearest-neighbor grid on a
sphere.
"""

from collections.abc import Sequence
from typing import Literal

import xarray as xr
from pygmt._typing import PathLike, TableLike
from pygmt.alias import Alias, AliasSystem
from pygmt.clib import Session
from pygmt.exceptions import GMTParameterError
from pygmt.helpers import build_arg_list, fmt_docstring, use_alias

__doctest_skip__ = ["sphdistance"]


@fmt_docstring
@use_alias(
    C="single_form",
    D="duplicate",
    E="quantity",
    L="unit",
    N="node_table",
    Q="voronoi",
)
def sphdistance(
    data: PathLike | TableLike | None = None,
    x=None,
    y=None,
    outgrid: PathLike | None = None,
    spacing: Sequence[float | str] | None = None,
    region: Sequence[float | str] | str | None = None,
    verbose: Literal["quiet", "error", "warning", "timing", "info", "compat", "debug"]
    | bool = False,
    **kwargs,
) -> xr.DataArray | None:
    r"""
    Create Voronoi distance, node, or natural nearest-neighbor grid on a sphere.

    Reads a table containing *lon, lat* columns and performs
    the construction of Voronoi polygons. These polygons are
    then processed to calculate the nearest distance to each
    node of the lattice and written to the specified grid.

    Full GMT docs at :gmt-docs:`sphdistance.html`.

    $aliases
       - G = outgrid
       - I = spacing
       - R = region
       - V = verbose

    Parameters
    ----------
    data
        Pass in (x, y) or (longitude, latitude) values by
        providing a file name to an ASCII data table, a 2-D
        $table_classes. Must not be combined with ``voronoi``.
    x/y : 1-D arrays
        Arrays of x and y coordinates. Must not be combined with ``voronoi``.
    $outgrid
    $spacing
    single_form : bool
        For large data sets you can save some memory (at the expense of more
        processing) by only storing one form of location coordinates
        (geographic or Cartesian 3-D vectors) at any given time, translating
        from one form to the other when necessary [Default keeps both arrays
        in memory]. Not applicable with ``voronoi``.
    duplicate : bool
        Used to skip duplicate points since the algorithm cannot handle them.
        [Default assumes there are no duplicates].
    quantity : str
        **d**\|\ **n**\|\ **z**\ [*dist*].
        Specify the quantity that should be assigned to the grid nodes [Default
        is **d**]:

        - **d**: compute distances to the nearest data point
        - **n**: assign the ID numbers of the Voronoi polygons that each
          grid node is inside
        - **z**: assign all nodes inside the polygon the z-value of the center
          node for a natural nearest-neighbor grid.

        Optionally, append the resampling interval along Voronoi arcs in
        spherical degrees.
    unit : str
        Specify the unit used for distance calculations. Valid values are **d**, **e**,
        **f**, **k**, **M**, **n**, and **u**. See :ref:`distance-units` for meanings of
        the units.
    node_table : str or pathlib.Path
        Read the information pertaining to each Voronoi
        polygon (the unique node lon, lat and polygon area) from a separate
        file [Default acquires this information from the ASCII segment
        headers of the output file]. Required if binary input via `voronoi`
        is used.
    voronoi : str or pathlib.Path
        File with precomputed Voronoi polygons, such as the output of
        :gmt-docs:`sphtriangulate.html` with ``-Qv``. By default, Voronoi polygons
        are constructed from the input coordinates. Must not be combined with
        ``data``, ``x``, or ``y``, because input data is ignored when this parameter
        is set.
    $region
    $verbose

    Returns
    -------
    ret
        Return type depends on whether the ``outgrid`` parameter is set:

        - :class:`xarray.DataArray` if ``outgrid`` is not set
        - None if ``outgrid`` is set (grid output will be stored in file set by
          ``outgrid``)

    Examples
    --------
    >>> import numpy as np
    >>> import pygmt
    >>> # Create an array of longitude/latitude coordinates
    >>> coords_list = [[85.5, 22.3], [82.3, 22.6], [85.8, 22.4], [86.5, 23.3]]
    >>> coords_array = np.array(coords_list)
    >>> # Perform a calculation of the distance to
    >>> # each point from Voronoi polygons
    >>> grid = pygmt.sphdistance(
    ...     data=coords_array, spacing=[1, 2], region=[82, 87, 22, 24]
    ... )
    """
    if kwargs.get("I", spacing) is None or kwargs.get("R", region) is None:
        raise GMTParameterError(required=["region", "spacing"])

    aliasdict = AliasSystem(
        I=Alias(spacing, name="spacing", sep="/", size=2),
    ).add_common(
        R=region,
        V=verbose,
    )
    aliasdict.merge(kwargs)

    # GMT ignores any input table when -Q is given, so reject calls that would
    # silently discard the position data. An empty string is not a polygon file
    # and keeps its previous behaviour: it is passed on as a bare -Q.
    voronoi = aliasdict.get("Q")
    voronoi_file = isinstance(voronoi, PathLike) and voronoi
    if voronoi_file and (data is not None or x is not None or y is not None):
        raise GMTParameterError(
            conflicts_with=("voronoi", ["data", "x", "y"]),
            reason="Input data is ignored when Voronoi polygons are given.",
        )

    with Session() as lib:
        with (
            lib.virtualfile_in(
                check_kind="vector",
                data=data,
                x=x,
                y=y,
                required=x is not None or not voronoi_file,
            ) as vintbl,
            lib.virtualfile_out(kind="grid", fname=outgrid) as voutgrd,
        ):
            aliasdict["G"] = voutgrd
            lib.call_module(
                module="sphdistance", args=build_arg_list(aliasdict, infile=vintbl)
            )
            return lib.virtualfile_to_raster(vfname=voutgrd, outgrid=outgrid)
