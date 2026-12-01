# SPDX-FileCopyrightText: 2026 GFZ Helmholtz Centre for Geosciences
#
# SPDX-License-Identifier: LGPL-3.0-only

"""Smoke tests for the irbem package.

Reference values come from the original IRBEM Python wrapper test suite
(T89, Kp=40, 600 km altitude, 60N 50E, 2015-02-02T06:12:43).
"""

from datetime import datetime
from typing import Literal

import numpy as np
import pytest

import irbem

TIME = datetime(2015, 2, 2, 6, 12, 43)  # noqa: DTZ001 IRBEM takes naive UT times
POSITION: dict[Literal["x1", "x2", "x3"], np.floating] = {  # GDZ: alt km, lat, lon
    "x1": np.float64(600.0),
    "x2": np.float64(60.0),
    "x3": np.float64(50.0),
}
MAGINPUT: dict[irbem.MagInputKeys, np.number] = {"Kp": np.float64(40.0)}


@pytest.fixture(scope="module")
def t89() -> irbem.MagFields:
    """T89 model with geodetic (GDZ) input coordinates."""
    return irbem.MagFields(kext="T89", sysaxes=irbem.IRBEM_SYSAXIS_GDZ)


def test_library_is_bundled() -> None:
    """The compiled library ships inside the package."""
    assert irbem.DEFAULT_LIBIRBEM_PATH.is_file()


def test_version_matches_metadata() -> None:
    """``irbem.__version__`` matches the installed distribution version."""
    from importlib.metadata import version  # noqa: PLC0415

    assert irbem.__version__ == version("irbem-elpaso")


def test_ntime_max_is_positive(t89: irbem.MagFields) -> None:
    """NTIME_MAX is read back from the library."""
    assert t89.ntime_max.value > 0


def test_make_lstar_single(t89: irbem.MagFields) -> None:
    """A single point matches the original wrapper's reference values."""
    out = t89.make_lstar(TIME, POSITION, MAGINPUT)
    np.testing.assert_allclose(out.lm, [3.5597242229067536], rtol=1e-6)
    np.testing.assert_allclose(out.blocal, [42271.43059990003], rtol=1e-6)
    np.testing.assert_allclose(out.bmin, [626.2258295723121], rtol=1e-6)
    np.testing.assert_allclose(out.xj, [7.020585390925573], rtol=1e-6)
    np.testing.assert_allclose(out.mlt, [10.170297893176182], rtol=1e-6)


def test_make_lstar_array_and_string_time(t89: irbem.MagFields) -> None:
    """Array inputs with ISO time strings give the same result at every step."""
    n = 3
    position: dict[Literal["x1", "x2", "x3"], np.typing.NDArray[np.floating]] = {
        key: np.full(n, value) for key, value in POSITION.items()
    }
    maginput: dict[irbem.MagInputKeys, np.typing.NDArray[np.number]] = {"Kp": np.full(n, 40.0)}
    out = t89.make_lstar(n * ["2015-02-02T06:12:43"], position, maginput)
    np.testing.assert_allclose(out.lm, n * [3.5597242229067536], rtol=1e-6)


def test_coords_round_trip() -> None:
    """GEO to GSM and back returns the input and preserves the radius."""
    coords = irbem.Coords()
    pos = np.array([[6000.0, 2000.0, 1000.0]]) / 6371.2
    gsm = coords.transform(TIME, pos, irbem.IRBEM_SYSAXIS_GEO, irbem.IRBEM_SYSAXIS_GSM)
    back = coords.transform(TIME, gsm, irbem.IRBEM_SYSAXIS_GSM, irbem.IRBEM_SYSAXIS_GEO)
    assert not np.allclose(gsm, pos)
    np.testing.assert_allclose(back, pos, rtol=1e-8)
    np.testing.assert_allclose(np.linalg.norm(gsm), np.linalg.norm(pos), rtol=1e-8)
