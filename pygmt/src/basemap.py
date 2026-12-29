"""
basemap - Plot base maps and frames.
"""

import warnings
from collections.abc import Sequence
from typing import Literal

from pygmt.alias import Alias, AliasSystem
from pygmt.clib import Session
from pygmt.helpers import build_arg_list, fmt_docstring, is_given
from pygmt.params import Axis, Box, Frame


@fmt_docstring
def basemap(
    self,
    projection: str | None = None,
    region: Sequence[float | str] | str | None = None,
    frame: Frame | Axis | Literal["none"] | str | Sequence[str] | bool = False,
    zscale: float | str | None = None,
    zsize: float | str | None = None,
    verbose: Literal["quiet", "error", "warning", "timing", "info", "compat", "debug"]
    | bool = False,
    panel: int | Sequence[int] | bool = False,
    coltypes: str | None = None,
    perspective: float | Sequence[float] | str | bool = False,
    transparency: float | None = None,
    map_scale: str | None = None,
    compass: str | None = None,
    rose: str | None = None,
    box: Box | str | bool = False,
    **kwargs,
):
    """
    Plot base maps and frames.

    Creates a basic or fancy basemap with axes, fill, and title. Several map projections
    are available, and separate tick-mark intervals for axis annotation, ticks, and
    gridlines can be specified.

    If not in subplot mode (see :meth:`pygmt.Figure.subplot`), the ``frame`` parameter
    must be specified.

    Full GMT docs at :gmt-docs:`basemap.html`.

    Aliases
    -------
    .. hlist::
       :columns: 3

       - B = frame
       - F = box
       - J = projection
       - Jz = zscale
       - JZ = zsize
       - L = map_scale
       - R = region
       - Td = rose
       - Tm = compass
       - V = verbose
       - c = panel
       - f = coltypes
       - p = perspective
       - t = transparency

    Parameters
    ----------
    $projection
    $region
        *Required if this is the first plot command.*
    $frame
    zscale, zsize
        Set z-axis scaling or z-axis size.
    $verbose
    $panel
    coltypes
        Specify the types of the coordinates given via ``region``. See
        :gmt-docs:`gmt.html#f-full` for details.
    $perspective
    $transparency

    Deprecated Parameters
    ---------------------
    map_scale
        Draw a map scale bar on the plot.

        .. deprecated:: 0.19.0

            Use :meth:`pygmt.Figure.scalebar` instead. This parameter is maintained for
            backward compatibility and accepts raw GMT CLI strings for the ``-L``
            option.
    compass
        Draw a magnetic rose on the map.

        .. deprecated:: 0.19.0

            Use :meth:`pygmt.Figure.magnetic_rose` instead. This parameter is maintained
            for backward compatibility and accepts raw GMT CLI strings for the ``-Tm``
            option.
    rose
        Draw a directional rose on the map.

        .. deprecated:: 0.19.0

            Use :meth:`pygmt.Figure.directional_rose` instead. This parameter is
            maintained for backward compatibility and accepts raw GMT CLI strings for
            the ``-Td`` option.
    box
        Draw a background box behind the scale bar, directional rose, or magnetic rose.

        .. deprecated:: 0.19.0

            Use the ``box`` parameter in :meth:`pygmt.Figure.scalebar`,
            :meth:`pygmt.Figure.directional_rose`, or :meth:`pygmt.Figure.magnetic_rose`
            instead. This parameter is maintained for backward compatibility and accepts
            either a :class:`pygmt.params.Box` object, a raw GMT CLI string, or ``True``
            for the ``-F`` option. It can only be used together with the deprecated
            ``map_scale``, ``rose``, or ``compass`` parameters.

    See Also
    --------
    pygmt.Figure.directional_rose
        Add a map directional rose.
    pygmt.Figure.magnetic_rose
        Add a map magnetic rose.
    pygmt.Figure.scalebar
        Add a scale bar.

    Examples
    --------
    Plot a basic map with a specified region, projection, and default frame settings.

    >>> import pygmt
    >>> fig = pygmt.Figure()
    >>> fig.basemap(region="g", projection="H15c", frame=True)
    >>> fig.show()

    Create a Cartesian plot, with customized frame settings via the
    :class:`pygmt.params.Frame` and :class:`pygmt.params.Axis` classes.

    >>> from pygmt.params import Axis, Frame
    >>> fig = pygmt.Figure()
    >>> fig.basemap(
    ...     region=[0, 10, 0, 100],
    ...     projection="X10c/6c",
    ...     frame=Frame(
    ...         axes="WSen",
    ...         title="Cartesian plot",
    ...         xaxis=Axis(annot=2, tick=1, label="Distance (km)"),
    ...         yaxis=Axis(annot=20, tick=10, label="Elevation (m)"),
    ...     ),
    ... )
    >>> fig.show()
    """
    for name, value, recommendation in (
        ("map_scale", map_scale, "Figure.scalebar"),
        ("compass", compass, "Figure.magnetic_rose"),
        ("rose", rose, "Figure.directional_rose"),
    ):
        if is_given(value):
            warnings.warn(
                f"The {name!r} parameter has been deprecated since 0.19.0. Use {recommendation!r} instead.",
                category=FutureWarning,
                stacklevel=2,
            )

    aliasdict = AliasSystem(
        F=Alias(box, name="box"),  # Deprecated.
        Jz=Alias(zscale, name="zscale"),
        JZ=Alias(zsize, name="zsize"),
        L=Alias(map_scale, name="map_scale"),  # Deprecated.
        Td=Alias(rose, name="rose"),  # Deprecated.
        Tm=Alias(compass, name="compass"),  # Deprecated.
    ).add_common(
        B=frame,
        J=projection,
        R=region,
        V=verbose,
        c=panel,
        f=coltypes,
        p=perspective,
        t=transparency,
    )
    aliasdict.merge(kwargs)

    self._activate_figure()
    with Session() as lib:
        lib.call_module(module="basemap", args=build_arg_list(aliasdict))
