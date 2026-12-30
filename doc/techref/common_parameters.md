# Common Parameters

```{glossary}
``binary``
    Select native binary input (using ``binary="i"``) or output
    (using ``binary="o"``).

    **i**\|\ **o**\ [*ncols*][*type*][**w**][**+l**\|\ **b**], where *ncols* is
    the number of data columns of *type*, which must be one of:

    - **c**: int8_t (1-byte signed char)
    - **u**: uint8_t (1-byte unsigned char)
    - **h**: int16_t (2-byte signed int)
    - **H**: uint16_t (2-byte unsigned int)
    - **i**: int32_t (4-byte signed int)
    - **I**: uint32_t (4-byte unsigned int)
    - **l**: int64_t (8-byte signed int)
    - **L**: uint64_t (8-byte unsigned int)
    - **f**: 4-byte single-precision float
    - **d**: 8-byte double-precision float
    - **x**: use to skip *ncols* anywhere in the record

    For records with mixed types, append additional comma-separated combinations
    of *ncols* *type* (no space). The following modifiers are supported:

    - **w** after any item to force byte-swapping.
    - **+l**\|\ **b** to indicate that the entire data file should be read as
      little- or big-endian, respectively.

    Full documentation is at {gmt-docs}`gmt.html#bi-full`.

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
```
