# Common Parameters

```{glossary}
``distcalc``
    Determine how spherical distances are calculated. Valid values are:

    - ``"g"``: Perform great circle distance calculations, with parameters such as
      distance increments or radii compared against calculated great circle distances
      [Default].
    - ``"e"``: Select ellipsoidal (or geodesic) mode for the highest precision but
      slowest calculation time.
    - ``"f"``: Select Flat Earth mode, which gives a more approximate but faster result.

    **Note:** (1) All spherical distance calculations depend on the current ellipsoid
    ({gmt-term}`PROJ_ELLIPSOID`), the definition of the mean radius
    ({gmt-term}`PROJ_MEAN_RADIUS`), and the specification of the latitude type
    ({gmt-term}`PROJ_AUX_LATITUDE`). Geodesic distance calculations are also controlled
    by the algorithm to use for geodesic calculations ({gmt-term}`PROJ_GEODESIC`).
    (2) Coordinate transformations that can use ellipsoidal or spherical forms will
    first consult this parameter if given.

``verbose``
    Select verbosity level, which modulates the messages written to stderr.

    Choose among 7 levels of verbosity [Default is ``"warning"``]:

    - ``"quiet"``: Quiet, not even fatal error messages are produced
    - ``"error"``: Error messages only
    - ``"warning"``: Warnings [Default]
    - ``"timing"``: Timings (report runtimes for time-intensive algorithms)
    - ``"info"``: Informational messages (same as ``verbose=True``)
    - ``"compat"``: Compatibility warnings
    - ``"debug"``: Debugging messages

``wrap``
    Convert the input x-coordinate to a cyclical coordinate, or a different input
    column if selected via the **+c** modifier.

    Temporal data (i.e., regular time series) can be analyzed for periods via standard
    spectral analysis. However, it is often of interest to examine aspects of such
    periodicities in the time domain. To enable such analyses, monotonically increasing
    time coordinates must be converted to periodic or cyclic coordinates so that data
    from many cycles can be stacked, binned, displayed in histograms, etc. The
    conversion from input x, y, or z coordinates to wrapped, periodic coordinates
    follows the equation

    :::{math}
    t' = (t - \tau) \;\mathrm{mod}\; T,
    :::

    where {math}`t` is the input coordinate, {math}`\tau` is a phase shift [Default is
    ``0``], and {math}`T` is the desired period for the modulus operator, yielding
    cyclic coordinates {math}`t'`. GMT offers several standard time cycles in
    prescribed units plus a custom cycle for other types of Cartesian coordinates.
    Specify the wrapping code as
    ``"y"|"a"|"w"|"d"|"h"|"m"|"s"|"c<period>[/<phase>][+c<col>]"``:

    | Code | Purpose (unit) | Period | Phase | Range |
    | --- | --- | --- | --- | --- |
    | ``"y"`` | Yearly cycle (normalized) | 1 year | 0 | 0–1 |
    | ``"a"`` | Annual cycle (month) | 1 year | 0 | 0–12 |
    | ``"w"`` | Weekly cycle (day) | 1 week | 0 | 0–7 |
    | ``"d"`` | Daily cycle (hour) | 1 day | 0 | 0–24 |
    | ``"h"`` | Hourly cycle (minute) | 1 hour | 0 | 0–60 |
    | ``"m"`` | Minute cycle (second) | 1 minute | 0 | 0–60 |
    | ``"s"`` | Second cycle (second) | 1 second | 0 | 0–1 |
    | ``"c"`` | Custom cycle (normalized) | {math}`T` | {math}`\tau` | 0–1 |

    Optionally, append **+c**_col_ to select the input column containing the
    coordinates to be wrapped [Default *col* is ``0``, i.e., the first column]. If the
    custom cycle ``"c"`` is chosen, you must also supply the *period* and optionally
    any *phase* [Default is ``0``] in the same units as your data (i.e., no units
    should be appended to ``wrap``).

    **Note:** (1) Coordinates for ``"w"`` in the range 0–1 correspond to the first day
    of the week [Default is Monday] and can be changed via
    {gmt-term}`TIME_WEEK_START`. (2) If a temporal cycle is indicated, ``coltypes``
    is implicitly set to indicate absolute time (unless already set separately).
```
