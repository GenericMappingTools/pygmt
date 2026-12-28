"""
Histogram - Calculate and plot histograms.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from packaging.version import Version
from pygmt._typing import PathLike, TableLike
from pygmt.alias import Alias, AliasSystem, _to_string
from pygmt.clib import Session, __gmt_version__
from pygmt.exceptions import GMTParameterError, GMTTypeError
from pygmt.helpers import (
    build_arg_list,
    data_kind,
    deprecate_parameter,
    fmt_docstring,
    is_given,
    is_nonstr_iter,
    use_alias,
)
from pygmt.params import Axis, Frame, Pattern
from pygmt.src import info
from pygmt.src._common import _parse_series

__doctest_skip__ = ["histogram"]


def _alias_option_D(  # ruff: ignore[non-lowercase-function-name]
    annot: bool = False,
    annot_position: Literal["start", "end"] = "end",
    annot_font: str | None = None,
    annot_offset: float | str | None = None,
    annot_orientation: Literal["horizontal", "vertical"] = "horizontal",
):
    """
    Helper function to build the -D option for the histogram module.

    >>> def parse(**kwargs):
    ...     return AliasSystem(D=_alias_option_D(**kwargs)).get("D")

    >>> parse(annot=False)
    >>> parse(annot=True)
    ''
    >>> parse(
    ...     annot=True,
    ...     annot_position="start",
    ...     annot_font="12p,Helvetica-Bold",
    ...     annot_offset="6p",
    ...     annot_orientation="vertical",
    ... )
    '+b+f12p,Helvetica-Bold+o6p+r'

    >>> # annot_* parameters are ignored if annot is not set
    >>> parse(annot_position="start")
    """
    # Ignore any annot_* parameter if annot is not set.
    if not annot:
        return Alias(False, name="annot")

    # If annot is set, return a list of Alias objects for the annot_* parameters.
    return [
        Alias(
            annot_position,
            name="annot_position",
            mapping={"start": "+b", "end": ""},
        ),
        Alias(annot_font, name="annot_font", prefix="+f"),
        Alias(annot_offset, name="annot_offset", prefix="+o"),
        Alias(
            annot_orientation,
            name="annot_orientation",
            mapping={"horizontal": "", "vertical": "+r"},
        ),
    ]


def _alias_option_N(  # ruff: ignore[non-lowercase-function-name]
    distribution=None, distribution_pen=None
):
    """
    Helper function to create the alias for the -N option.

    The ``-N`` option may be repeated to draw several distribution curves, so
    ``distribution`` also accepts a sequence of modes. ``distribution_pen`` is either a
    single pen, used for every curve, or one pen per curve.

    Examples
    --------
    >>> def parse(**kwargs):
    ...     return build_arg_list(AliasSystem(N=_alias_option_N(**kwargs)))
    >>> parse()
    []
    >>> # A single curve
    >>> parse(distribution="mean")
    ['-N0']
    >>> parse(distribution="median", distribution_pen="1p,blue")
    ['-N1+p1p,blue']

    >>> # Multiple curves
    >>> parse(distribution=["mean", "lms"])
    ['-N0', '-N2']

    >>> # A single pen is used for every curve
    >>> parse(distribution=["mean", "lms"], distribution_pen="1p,red")
    ['-N0+p1p,red', '-N2+p1p,red']

    >>> # Several curves, each with its own pen
    >>> parse(
    ...     distribution=["mean", "median", "lms"],
    ...     distribution_pen=["1p,red", "1p,blue", "1p,green"],
    ... )
    ['-N0+p1p,red', '-N1+p1p,blue', '-N2+p1p,green']

    >>> # A pen alone without distribution is ignored.
    >>> parse(distribution_pen="1p,red")
    []

    >>> # Backward compatibility: the old syntax combines the mode and the pen into a
    >>> # single string, and is passed through as is.
    >>> parse(distribution="0+p1p,blue")
    ['-N0+p1p,blue']
    >>> parse(distribution=["0+p1p,blue", "1+p1p,red"])
    ['-N0+p1p,blue', '-N1+p1p,red']
    >>> parse(distribution="+p1p,blue")
    ['-N+p1p,blue']
    >>> parse(distribution="1")
    ['-N1']
    >>> parse(distribution=True)
    ['-N']

    >>> # The old syntax cannot be mixed with 'distribution_pen'.
    >>> parse(distribution="0+p1p,blue", distribution_pen="1p,red")
    Traceback (most recent call last):
        ...
    pygmt.exceptions.GMTParameterError: Conflicting parameters: 'distribution_pen' ...

    >>> parse(distribution="invalid")
    Traceback (most recent call last):
        ...
    pygmt.exceptions.GMTValueError: Invalid value for parameter 'distribution': ...

    >>> parse(distribution=["mean", "lms"], distribution_pen=["1p,red"])
    Traceback (most recent call last):
        ...
    pygmt.exceptions.GMTParameterError: 'distribution_pen' must be a single pen or ...
    """
    # Do nothing if distribution is not specified. Ignoring distribution_pen.
    if distribution is None:
        return Alias(None, name="distribution")

    modes = distribution if is_nonstr_iter(distribution) else [distribution]
    # The old syntax gives the mode and the pen as a single string (e.g., "1+p1p,red"
    # or "+p1p,red"), or the mode as a string (e.g. "1"). Pass it as is.
    if any(isinstance(mode, str) and ("+" in mode or mode.isdigit()) for mode in modes):
        if distribution_pen is not None:
            raise GMTParameterError(
                conflicts_with=("distribution_pen", ["distribution"]),
                reason="'distribution' is using the old syntax.",
            )
        return Alias(distribution, name="distribution")

    pens = (
        distribution_pen
        if is_nonstr_iter(distribution_pen)
        else [distribution_pen] * len(modes)
    )
    if len(pens) != len(modes):
        raise GMTParameterError(
            reason=(
                "'distribution_pen' must be a single pen or one pen per curve, but "
                f"got {len(pens)} pen(s) for {len(modes)} curve(s)."
            )
        )

    values = []
    for mode, pen in zip(modes, pens, strict=True):
        _mode = _to_string(
            mode, mapping={"mean": 0, "median": 1, "lms": 2}, name="distribution"
        )
        _pen = _to_string(pen, prefix="+p", name="distribution_pen")
        if _mode is None:  # e.g. distribution=False means no curve at all.
            continue
        values.append(_mode if _pen is None else f"{_mode}{_pen}")
    return Alias(values, name="distribution")


@fmt_docstring
# TODO(PyGMT>=0.22.0): Remove the deprecated "extreme" parameter.
# TODO(PyGMT>=0.22.0): Remove the deprecated "annotate" parameter.
@deprecate_parameter("extreme", "out_range", "0.20.0", remove_version="0.22.0")
@deprecate_parameter("annotate", "annot", "0.20.0", remove_version="0.22.0")
@use_alias(b="binary", d="nodata", e="find", h="header", l="label", w="wrap")
def histogram(  # ruff: ignore[too-many-branches]
    self,
    data: PathLike | TableLike,
    weights: bool | Sequence[float] = False,
    histtype: Literal[
        "count", "percent", "count_log", "percent_log", "count_log10", "percent_log10"
    ] = "count",
    bar_width: float | str | None = None,
    bar_offset: float | str | None = None,
    series: float | str | Sequence[float] | None = None,
    cmap: str | bool = False,
    pen: str | None = None,
    fill: str | Pattern | Literal["position", "value"] | None = None,
    annot: bool = False,
    annot_position: Literal["start", "end"] = "end",
    annot_font: str | None = None,
    annot_offset: float | str | None = None,
    annot_orientation: Literal["horizontal", "vertical"] = "horizontal",
    horizontal: bool = False,
    center: bool = False,
    out_range: Literal["first", "last", "both"] | None = None,
    stairs: bool = False,
    cumulative: bool | Literal["reverse"] = False,
    distribution: Literal["mean", "median", "lms"]
    | Sequence[Literal["mean", "median", "lms"]]
    | None = None,
    distribution_pen: str | Sequence[str] | None = None,
    projection: str | None = None,
    region: Sequence[float | str] | str | None = None,
    frame: Frame | Axis | Literal["none"] | str | Sequence[str] | bool = False,
    verbose: Literal["quiet", "error", "warning", "timing", "info", "compat", "debug"]
    | bool = False,
    panel: int | Sequence[int] | bool = False,
    incols: int | str | Sequence[int | str] | None = None,
    perspective: float | Sequence[float] | str | bool = False,
    transparency: float | None = None,
    **kwargs,
):
    r"""
    Calculate and plot histograms.

    Full GMT docs at :gmt-docs:`histogram.html`.

    $aliases
       - A = horizontal
       - B = frame
       - C = cmap, **+b**: fill
       - D = annot, **+b**: annot_position, **+f**: annot_font, **+o**: annot_offset,
         **+r**: annot_orientation
       - E = bar_width, **+o**: bar_offset
       - G = fill
       - J = projection
       - L = out_range
       - N = distribution, **+p**: distribution_pen
       - Q = cumulative
       - R = region
       - S = stairs
       - T = series
       - V = verbose
       - W = pen
       - Z = histtype, **+w**: weights
       - c = panel
       - i = incols
       - p = perspective
       - t = transparency

    Parameters
    ----------
    data
        Pass in either a file name to an ASCII data table, a Python list, a 2-D
        $table_classes.
    series
        Set the histogram binning. It can take one of four forms:

        - A list/tuple of three values to set the minimum, maximum, and increment for
          the binning.
        - A single float value to set the bin increment only, with the minimum and
          maximum automatically determined from the data or ``region``.
        - A sequence of any other length to set the bin boundaries explicitly.
        - A string for any GMT CLI syntax.
    weights
        Use weighted counts instead of pure counts [Default is ``False``, i.e., pure
        counts are used]. It can be:

        - ``True``: Weights are provided in the second column of ``data``, if ``data``
          is a file name or a 2-D sequence.
        - A 1-D array of weights, one per data point, requiring that ``data`` is a 1-D
          sequence of values.
    histtype
        The quantity each bar represents:

        - ``"count"``: number of values in the bin [Default]
        - ``"percent"``: percentage of values in the bin, i.e., the bar heights sum
          to 100
        - ``"count_log"``: natural logarithm of (1 + count)
        - ``"percent_log"``: natural logarithm of (1 + percent)
        - ``"count_log10"``: base-10 logarithm of (1 + count)
        - ``"percent_log10"``: base-10 logarithm of (1 + percent)
    pen
        Draw bar outline (or stair-case curve) using the specified pen thickness
        [Default is no outline].
    fill
        Set color or pattern for filling bars [Default is no fill]. Set it to one of
        two special values to fill the bars based on a CPT instead of a constant color:

        - ``"position"``: look up the color using the mid-coordinate of the bin. This is
          the default when ``cmap`` is set.
        - ``"value"``: look up the color using the bin value, i.e., count or frequency.

        The special values require a CPT (either the current CPT or explicitly set by
        ``cmap``).
    $cmap

        .. note::
            For GMT <= 6.7.0, directly using the master CPTs provided by GMT is not
            supported. Use :func:`Figure.makecpt` to set up an appropriate CPT and set
            ``cmap=True``, or pass the filename (with extension) of a CPT previously
            generated and saved via :func:`Figure.makecpt` to ``cmap``.

    annot
        If ``True``, annotate each bar with the value it represents. The remaining
        ``annot_*`` parameters control how the annotations look and are ignored if
        ``annot`` is not set.
    annot_position
        Position of the annotations relative to the bars. Valid values are ``"start"``
        and ``"end"``.
    annot_font
        Font of the annotations [Default is :gmt-term:`FONT_ANNOT_PRIMARY`].
    annot_offset
        Offset between a bar and its annotation, with an optional
        :ref:`dimension unit <dimension-units>` [Default is ``"6p"``].
    annot_orientation
        Orientation of the annotations. Valid values are ``"horizontal"`` and
        ``"vertical"``.
    bar_width
        Use an alternative histogram bar width than the default set via ``series``. Give
        either an alternative width in data units, or the user may append a
        :ref:`dimension unit <dimension-units>` for a fixed dimension instead.
    bar_offset
        Shift all bars along the axis by a constant value. It may be given in data units
        of plot dimension units by appending the relevant unit. Requires ``bar_width``.
    center
        Center bin on each value specified via ``series`` [Default uses the values to
        define the left edge of each bin].
    out_range
        Handle values that fall outside the range set by ``series``. By default, these
        values are ignored. Valid values are:

        - ``"first"``: only include values below first bin into the first bin
        - ``"last"``: only include values above the last bin into that last bin
        - ``"both"``: include values into the first or last bins
    cumulative
        Pass ``True`` to draw a cumulative histogram, or set it to ``"reverse"`` to draw
        a reverse cumulative histogram instead.
    stairs
        Draw a stairs-step diagram which does not include the internal bars of the
        default histogram.
    horizontal
        Plot the histogram horizontally from x = 0 [Default is vertically from y = 0].
        The plot dimensions remain the same, but the two axes are flipped, i.e., the
        x-axis is plotted vertically and the y-axis is plotted horizontally.
    distribution
        Draw the equivalent normal distribution. Select which central location and scale
        to use:

        - ``"mean"``: mean and standard deviation
        - ``"median"``: median and L1 scale (1.4826 \* median absolute deviation)
        - ``"lms"``: least median of squares (LMS) mode and scale

        Pass a sequence of modes to draw several curves at once, e.g.,
        ``["mean", "lms"]``.

        **Note**: If ``wrap`` is used, only ``"mean"`` is available and the circular
        von Mises distribution is determined instead.
    distribution_pen
        Pen used to draw the distribution curve [Default is ``"0.25p,black,solid"``].
        Pass a sequence of pens to use a different pen for each curve; a single pen is
        used for all of them. If ``distribution`` is not set, this parameter is ignored.
    $projection
    $region
    $frame
    $verbose
    $binary
    $panel
    $nodata
    $find
    $header
    $incols
    $label
    $perspective
    $transparency
    $wrap

    Examples
    --------
    Plot a histogram of randomly generated data with custom fill color and pen style.

    >>> import numpy as np
    >>> import pygmt
    >>> # Generate random data from a normal distribution
    >>> rng = np.random.default_rng(seed=100)
    >>> data = rng.normal(loc=100, scale=25, size=1024)
    >>> fig = pygmt.Figure()
    >>> fig.histogram(data=data, frame=True, series=5, fill="red3", pen="1p")
    >>> fig.show()
    """
    if bar_offset is not None and bar_width is None:
        raise GMTParameterError(
            required="bar_width", reason="Required when 'bar_offset' is set."
        )

    # "position" and "value" are special values that fill bars by values and cmap.
    match fill:
        case "position":
            _fill_color, _fill_lookup = None, ""
        case "value":
            _fill_color, _fill_lookup = None, "+b"
        case _:
            _fill_color, _fill_lookup = fill, None  # type: ignore[assignment]
    if _fill_color is not None and is_given(cmap):
        raise GMTParameterError(
            at_most_one=["cmap", "fill"],
            reason="Cannot use 'cmap' when 'fill' is a constant color or pattern.",
        )

    # The old syntax gives the histogram type as a string, optionally with the "+w"
    # modifier (e.g., "1" or "1+w"). Pass such values through to GMT as is.
    _old_histtype_syntax = isinstance(histtype, str) and (
        "+" in histtype or histtype.isdigit()
    )
    if _old_histtype_syntax and weights is not False:
        raise GMTParameterError(
            conflicts_with=("weights", ["histtype"]),
            reason="'histtype' is using the old syntax.",
        )

    # weights can be given as a 1-D array, or as a boolean to indicate that the second
    # column of data contains weights. If weights is an array, then data must be a 1-D
    # sequence of values.
    _weight_is_array = is_nonstr_iter(weights)
    if data_kind(data) == "file" and _weight_is_array:
        raise GMTTypeError(
            type(weights),
            reason="'weights' must be boolean when 'data' is a file name.",
        )

    aliasdict = AliasSystem(
        A=Alias(horizontal, name="horizontal"),
        C=[
            Alias(cmap, name="cmap"),
            Alias(_fill_lookup, name="fill"),
        ],
        D=_alias_option_D(
            annot=annot,
            annot_position=annot_position,
            annot_font=annot_font,
            annot_offset=annot_offset,
            annot_orientation=annot_orientation,
        ),
        E=[
            Alias(bar_width, name="bar_width"),
            Alias(bar_offset, name="bar_offset", prefix="+o"),
        ],
        F=Alias(center, name="center"),
        G=Alias(_fill_color, name="fill"),
        L=Alias(
            out_range,
            name="out_range",
            mapping={"first": "l", "last": "h", "both": "b"},
        ),
        N=_alias_option_N(distribution, distribution_pen),
        Q=Alias(cumulative, name="cumulative", mapping={"reverse": "r"}),
        S=Alias(stairs, name="stairs"),
        W=Alias(pen, name="pen"),
        Z=Alias(
            histtype,
            name="histtype",
            mapping=None
            if _old_histtype_syntax
            else {
                "count": 0,
                "percent": 1,
                "count_log": 2,
                "percent_log": 3,
                "count_log10": 4,
                "percent_log10": 5,
            },
        ),
    ).add_common(
        B=frame,
        J=projection,
        R=region,
        V=verbose,
        c=panel,
        i=incols,
        p=perspective,
        t=transparency,
    )
    aliasdict.merge(kwargs)
    if weights is not False:
        aliasdict["Z"] = f"{aliasdict.get('Z', '')}+w"

    _series = _parse_series(series)
    # TODO(GMT>6.7.0): Remove this workaround for GMT issue #9330.
    if Version(__gmt_version__) <= Version("6.7.0") and _series is not None:
        # Check if region is set or was set previously.
        _auto_region = aliasdict.get("R") is None and self.region is None
        _min_max_inc = isinstance(_series, str) and _series.count("/") == 2

        # Workaround for upstream bug that -Tmin/max/inc is ignored when -R was/is set.
        if _min_max_inc and not _auto_region:
            with Session() as lib, lib.virtualfile_out(kind="dataset") as vouttbl:
                lib.call_module(
                    module="math", args=[f"-T{_series}", "-o0", "T", "=", vouttbl]
                )
                _series = lib.virtualfile_to_dataset(
                    vfname=vouttbl, output_type="numpy"
                )[:, 0]
        # Workaround for upstream bug that x-limits are incorrectly determined from the
        # input data when -T<file> is given and -R is/was not set.
        # PyGMT uses virtual files for a series of values, so it's also affected.
        if _auto_region:
            if is_nonstr_iter(_series):
                aliasdict["R"] = f"{min(_series)}/{max(_series)}/0/0"
            elif Path(_series).is_file():  # type: ignore[arg-type]
                _xmin, _xmax = info(_series, per_column=True, incols=0)
                aliasdict["R"] = f"{_xmin}/{_xmax}/0/0"

    self._activate_figure()
    with Session() as lib:
        vfargs = {"x": data, "y": weights} if _weight_is_array else {"data": data}
        with (
            lib.virtualfile_in(check_kind="vector", **vfargs) as vintbl,
            lib.virtualfile_in(
                check_kind="vector", data=_series, required=False
            ) as vseries,
        ):
            aliasdict["T"] = vseries
            lib.call_module(
                module="histogram", args=build_arg_list(aliasdict, infile=vintbl)
            )
