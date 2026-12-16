"""
polar - Plot polarities on the lower hemisphere of the focal sphere.
"""

import io
import os
from collections.abc import Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from pygmt._typing import PathLike
from pygmt.alias import Alias, AliasSystem
from pygmt.clib import Session
from pygmt.exceptions import GMTParameterError, GMTTypeError, GMTValueError
from pygmt.helpers import GMTTempFile, build_arg_list, fmt_docstring
from pygmt.params import Axis, Frame, Pattern

__doctest_skip__ = ["polar"]


def _format_record(row) -> str:
    """
    Validate a standard polar observation and format it as one text record.
    """
    if len(row) != 4:
        raise GMTValueError(
            row,
            description="polar record",
            reason="Expected station code, azimuth, takeoff angle, and polarity.",
        )
    station, azimuth, takeoff, polarity = row
    if not all(pd.api.types.is_scalar(value) and not pd.isna(value) for value in row):
        raise GMTValueError(
            row,
            description="polar record",
            reason="Fields must be non-missing scalars.",
        )
    station = str(station)
    polarity = str(polarity)
    # GMT reads the station code into a fixed-length 64-byte buffer.
    if (
        not station
        or not station.isascii()
        or not station.isprintable()
        or any(char.isspace() for char in station)
        or station.startswith(("#", ">"))
        or len(station) > 63
    ):
        raise GMTValueError(
            station,
            description="station code",
            reason="Use one printable ASCII token of at most 63 characters.",
        )
    if (
        len(polarity) != 1
        or not polarity.isascii()
        or not polarity.isprintable()
        or polarity.isspace()
    ):
        raise GMTValueError(
            polarity,
            description="polarity",
            reason="Use a single printable non-whitespace ASCII character.",
        )
    try:
        azimuth, takeoff = float(azimuth), float(takeoff)
    except (TypeError, ValueError, OverflowError) as error:
        raise GMTValueError(
            row,
            description="polar record",
            reason="Azimuth and takeoff angle must be finite numbers.",
        ) from error
    if not np.isfinite(azimuth) or not np.isfinite(takeoff):
        raise GMTValueError(
            row,
            description="polar record",
            reason="Azimuth and takeoff angle must be finite numbers.",
        )
    if not 0 <= takeoff <= 180:
        raise GMTValueError(
            takeoff,
            description="takeoff angle",
            reason="Expected an angle between 0 and 180 degrees.",
        )
    return f"{station} {azimuth} {takeoff} {polarity}"


def _serialize_observations(data: io.StringIO | np.ndarray | pd.DataFrame) -> str:
    """
    Serialize standard station observations without treating text as numeric columns.
    """
    if isinstance(data, io.StringIO):
        records = [
            _format_record(line.split())
            for line in data.getvalue().splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
    else:
        if data.ndim != 2 or data.shape[1] != 4:
            raise GMTValueError(
                data.shape,
                description="polar data shape",
                reason="Expected a two-dimensional array with four columns.",
            )
        rows = (
            data.itertuples(index=False, name=None)
            if isinstance(data, pd.DataFrame)
            else data
        )
        records = [_format_record(row) for row in rows]
    if not records:
        raise GMTValueError(data, description="polar data", reason="No observations.")
    return "\n".join(records) + "\n"


@contextmanager
def _polar_input(data: PathLike | io.StringIO | np.ndarray | pd.DataFrame):
    """
    Yield a native GMT text file with observations.

    The polar module uses text-only records, including the first and last columns.
    Use a temporary ASCII file for structured or in-memory input instead of the
    generic numeric table interface.
    """
    if isinstance(data, str | os.PathLike):
        if not os.fspath(data):
            raise GMTValueError(data, description="input file name")
        yield data
    elif isinstance(data, io.StringIO | np.ndarray | pd.DataFrame):
        records = _serialize_observations(data)
        with GMTTempFile() as tmpfile:
            Path(tmpfile.name).write_text(records, encoding="ascii")
            yield tmpfile.name
    else:
        raise GMTTypeError(
            type(data),
            reason="Expected a file path, StringIO, NumPy array, or pandas DataFrame.",
        )


@fmt_docstring
def polar(
    self,
    data: PathLike | io.StringIO | np.ndarray | pd.DataFrame,
    center: Sequence[float | str] | str | None = None,
    size: float | str | None = None,
    style: str | None = None,
    compression_fill: str | Pattern | None = None,
    extension_fill: str | Pattern | None = None,
    background_fill: str | Pattern | None = None,
    pen: str | None = None,
    outline: str | Sequence[str] | None = None,
    station_labels: bool | str = False,
    no_clip: bool = False,
    projection: str | None = None,
    region: Sequence[float | str] | str | None = None,
    frame: Frame | Axis | Literal["none"] | str | Sequence[str] | bool = False,
    verbose: Literal["quiet", "error", "warning", "timing", "info", "compat", "debug"]
    | bool = False,
    transparency: float | None = None,
    **kwargs,
):
    r"""
    Plot seismic first-motion polarities on the lower hemisphere of the focal sphere.

    Plot observations of one earthquake from different seismic stations. The focal
    sphere is centered at the earthquake location. Each symbol represents a station's
    measured azimuth, takeoff angle, and first-motion polarity. This method plots the
    observations; it does not invert them to determine a focal mechanism.

    Full GMT docs at :gmt-docs:`supplements/seis/polar.html`.

    Aliases
    -------
    .. hlist::
       :columns: 3

       - B = frame
       - D = center
       - E = extension_fill
       - F = background_fill
       - G = compression_fill
       - J = projection
       - M = size
       - N = no_clip
       - Q = outline
       - R = region
       - S = style
       - T = station_labels
       - V = verbose
       - W = pen
       - t = transparency

    Parameters
    ----------
    data
        A path to an ASCII file containing observations in GMT polar format, an
        :class:`io.StringIO` object, a two-dimensional :class:`numpy.ndarray`, or a
        :class:`pandas.DataFrame`. For standard observations, supply four columns in
        the following order (DataFrame column names are not used):

        - Station code (one token; use strings to retain leading zeros).
        - Azimuth in degrees.
        - Takeoff angle in degrees, between 0 and 180.
        - A polarity character: ``c/C/u/U/+`` for compression, ``d/D/r/R/-`` for
          extension, or another single character for an undefined polarity.

        In-memory observations are restricted to this four-column format, with
        finite angles and printable ASCII station codes and polarity characters.
        Empty and comment lines are ignored in StringIO input. File paths are
        passed directly to GMT, which supports additional native input formats.
    center
        Longitude and latitude of the focal sphere center. Give a pair of
        coordinates or a slash-separated GMT coordinate string. Required.
    size
        *size*\ [**+m**\ *magnitude*].
        Size of the focal sphere in plot units. Append ``c``, ``i`` or ``p`` for
        centimeters, inches or points. The optional **+m** modifier scales the size
        linearly with earthquake magnitude relative to magnitude 5. Required.
    style
        Symbol code and size for each station observation, e.g., ``"c0.2c"``.
        Supported codes are ``a`` (star), ``c`` (circle), ``d`` (diamond), ``h``
        (hexagon), ``i`` (inverted triangle), ``p`` (point), ``s`` (square), ``t``
        (triangle), and ``x`` (cross). Required.
    compression_fill
        Fill of compressional symbols [Default is black].
    extension_fill
        Fill of extensional symbols [Default is gray level 250].
    background_fill
        Fill of the focal sphere [Default is no fill].
    pen
        Set the current pen attributes.
    outline
        Outline extensional symbols (``"e"``), the focal sphere (``"f"``), and/or
        compressional symbols (``"g"``). Append an optional pen to each code, e.g.,
        ``["e0.5p,black", "f1p,black"]``. Use a sequence for multiple outlines.
    station_labels
        Write station codes near the observation symbols. Use ``True`` for default
        labels or pass GMT modifiers as a string: ``+a`` for angle, ``+f`` for font,
        ``+j`` for justification, and ``+o`` for offset (dx or dx/dy).
    no_clip
        Do not skip symbols outside the map border [Default is ``False``].
    $projection
    $region
        Specify the map region explicitly or inherit it from a previous plotting
        command. The input station measurements are not map coordinates.
    $frame
    $verbose
    $transparency

    See Also
    --------
    pygmt.Figure.meca
        Plot earthquake focal mechanisms.

    Examples
    --------
    Plot synthetic first-motion observations at a single focal sphere:

    >>> import io
    >>> import pygmt
    >>> observations = io.StringIO("STA01 25 55 +\nSTA02 210 70 -\nSTA03 310 40 .\n")
    >>> fig = pygmt.Figure()
    >>> fig.basemap(region=[-2, 2, -2, 2], projection="M8c", frame=True)
    >>> fig.polar(
    ...     data=observations,
    ...     center=[0, 0],
    ...     size="3c",
    ...     style="c0.25c",
    ...     outline=["e0.5p,black", "f0.5p,black"],
    ...     station_labels="+f8p",
    ... )
    >>> fig.show()
    """
    aliasdict = AliasSystem(
        D=Alias(center, name="center", sep="/", size=2),
        E=Alias(extension_fill, name="extension_fill"),
        F=Alias(background_fill, name="background_fill"),
        G=Alias(compression_fill, name="compression_fill"),
        M=Alias(size, name="size"),
        N=Alias(no_clip, name="no_clip"),
        Q=Alias(outline, name="outline"),
        S=Alias(style, name="style"),
        T=Alias(station_labels, name="station_labels"),
        W=Alias(pen, name="pen"),
    ).add_common(B=frame, J=projection, R=region, V=verbose, t=transparency)
    aliasdict.merge(kwargs)
    for option, name in (("D", "center"), ("M", "size"), ("S", "style")):
        if not aliasdict.get(option) or aliasdict[option] is True:
            raise GMTParameterError(required=name)

    with _polar_input(data) as infile:
        self._activate_figure()
        with Session() as lib:
            lib.call_module(
                module="polar", args=build_arg_list(aliasdict, infile=infile)
            )
