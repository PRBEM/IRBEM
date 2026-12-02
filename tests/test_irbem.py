# SPDX-FileCopyrightText: 2026 GFZ Helmholtz Centre for Geosciences
#
# SPDX-License-Identifier: LGPL-3.0-only

"""Smoke tests for the irbem package.

Reference case: T89, Kp=40, 600 km altitude, 60N 50E, 2015-02-02T06:12:43. Lm and XJ differ
by about 0.1% from the original IRBEM values; XJ agrees with an integration at 0.001 RE step to 1e-5.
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
    """A single point matches the reference values."""
    out = t89.make_lstar(TIME, POSITION, MAGINPUT)
    np.testing.assert_allclose(out.lm, [3.5634525216958752], rtol=1e-6)
    np.testing.assert_allclose(out.blocal, [42271.43059990003], rtol=1e-6)
    np.testing.assert_allclose(out.bmin, [626.2258956611914], rtol=1e-6)
    np.testing.assert_allclose(out.xj, [7.030766510927287], rtol=1e-6)
    np.testing.assert_allclose(out.mlt, [10.170297893176182], rtol=1e-6)


def test_make_lstar_array_and_string_time(t89: irbem.MagFields) -> None:
    """Array inputs with ISO time strings give the same result at every step."""
    n = 3
    position: dict[Literal["x1", "x2", "x3"], np.typing.NDArray[np.floating]] = {
        key: np.full(n, value) for key, value in POSITION.items()
    }
    maginput: dict[irbem.MagInputKeys, np.typing.NDArray[np.number]] = {"Kp": np.full(n, 40.0)}
    out = t89.make_lstar(n * ["2015-02-02T06:12:43"], position, maginput)
    np.testing.assert_allclose(out.lm, n * [3.5634525216958752], rtol=1e-6)


def test_coords_round_trip() -> None:
    """GEO to GSM and back returns the input and preserves the radius."""
    coords = irbem.Coords()
    pos = np.array([[6000.0, 2000.0, 1000.0]]) / 6371.2
    gsm = coords.transform(TIME, pos, irbem.IRBEM_SYSAXIS_GEO, irbem.IRBEM_SYSAXIS_GSM)
    back = coords.transform(TIME, gsm, irbem.IRBEM_SYSAXIS_GSM, irbem.IRBEM_SYSAXIS_GEO)
    assert not np.allclose(gsm, pos)
    np.testing.assert_allclose(back, pos, rtol=1e-8)
    np.testing.assert_allclose(np.linalg.norm(gsm), np.linalg.norm(pos), rtol=1e-8)


ALPHA = np.array([20.0, 50.0, 70.0, 90.0])
SM_TIME = "2015-03-17T12:00:00"


def _sm_fields(kext: str, internal: irbem.InternalFieldModel = irbem.InternalFieldModel.IGRF) -> irbem.MagFields:
    options = irbem.IrbemOptions(internal_field_model=internal)
    return irbem.MagFields(kext=kext, sysaxes=irbem.IRBEM_SYSAXIS_SM, options=options)


def _sm_x(x: float) -> dict[Literal["x1", "x2", "x3"], np.floating]:
    return {"x1": np.float64(x), "x2": np.float64(0.0), "x3": np.float64(0.0)}


@pytest.mark.parametrize("x_sm", [-3.0, 4.0, -6.0, 8.0])
def test_cached_lstar_matches_exact_dipole(x_sm: float) -> None:
    """In a centered dipole, L* is the dipole L for every pitch angle."""
    mag = _sm_fields("None", irbem.InternalFieldModel.CENTERED_DIPOLE)
    # This dipole is aligned with the GEO z axis, not with SM.
    geo = irbem.Coords().transform(SM_TIME, np.array([[x_sm, 0.0, 0.0]]), 4, 1)[0]
    exact = np.linalg.norm(geo) ** 3 / (geo[0] ** 2 + geo[1] ** 2)
    out = mag.make_lstar_shell_splitting(SM_TIME, _sm_x(x_sm), {"Kp": np.float64(0.0)}, ALPHA)
    np.testing.assert_allclose(out.lstar[:, 0], exact, rtol=2e-4)
    np.testing.assert_allclose(out.lm[:, 0], exact, rtol=2e-4)


def test_cached_lstar_does_not_reuse_lines_of_another_field() -> None:
    """Changing inputs between and within calls gives the same result as separate fresh calls."""
    mag = _sm_fields("T89")
    kp = [10.0, 50.0, 10.0]
    single = [
        mag.make_lstar_shell_splitting(SM_TIME, _sm_x(-5.0), {"Kp": np.float64(k)}, ALPHA).lstar[:, 0] for k in kp
    ]
    assert np.nanmax(np.abs(single[0] / single[1] - 1)) > 1e-2
    np.testing.assert_array_equal(single[0], single[2])
    # Same field model inputs, but another external model in between
    _sm_fields("OPQ77").make_lstar_shell_splitting(SM_TIME, _sm_x(-5.0), {"Kp": np.float64(10.0)}, ALPHA)
    position: dict[Literal["x1", "x2", "x3"], np.typing.NDArray[np.floating]] = {
        "x1": np.full(3, -5.0),
        "x2": np.zeros(3),
        "x3": np.zeros(3),
    }
    series = mag.make_lstar_shell_splitting(3 * [SM_TIME], position, {"Kp": np.array(kp)}, ALPHA)
    assert series.lstar.shape == (ALPHA.size, 3)
    np.testing.assert_array_equal(series.lstar, np.stack(single, axis=1))
