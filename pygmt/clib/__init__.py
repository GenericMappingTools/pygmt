"""
Low-level wrapper for the GMT C API.

The pygmt.clib.Session class wraps the GMT C shared library (libgmt) with a Pythonic
interface. Access to the C library is done through ctypes.
"""

from collections.abc import Iterable

from packaging.specifiers import Specifier, SpecifierSet
from packaging.version import Version
from pygmt.clib.session import Session, __gmt_version__
from pygmt.exceptions import GMTVersionError

required_gmt_version = "6.5.0"


def _gmt_version_is(specifiers: str | Iterable[Specifier | str]) -> bool:
    """
    Check if the GMT version matches a version specifier.

    Parameters
    ----------
    specifier
        A PEP 440 version specifier, e.g., ``"<6.7.0"``, ``"<=6.7.0"``, or
        ``">=6.5.0,<6.7.0"`` (comma-separated clauses must all match). A bare version
        like ``"6.7.0"`` is invalid; use ``"==6.7.0"`` instead.

    Returns
    -------
    ``True`` if the GMT version matches the specifier. Otherwise, return ``False``.

    Examples
    --------
    >>> _gmt_version_is(">=6.5.0")
    True
    >>> _gmt_version_is(">=6.5.0,<=99.99.99")
    True
    >>> _gmt_version_is("<6.5.0")
    False
    """
    return Version(__gmt_version__) in SpecifierSet(specifiers)


# Check if the GMT version is older than the required version.
if _gmt_version_is(f"<{required_gmt_version}"):
    msg = (
        f"Using an incompatible GMT version {__gmt_version__}. "
        f"Must be equal or newer than {required_gmt_version}."
    )
    raise GMTVersionError(msg)
