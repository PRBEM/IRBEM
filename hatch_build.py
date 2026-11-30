# SPDX-FileCopyrightText: 2026 GFZ Helmholtz Centre for Geosciences
# SPDX-FileContributor: Sahil Jhawar
#
# SPDX-License-Identifier: LGPL-3.0-only

"""Hatchling build hook that compiles the IRBEM Fortran library into the wheel.

Ported from EL_PASO's ``_irbem_build.py``/``hatch_build.py``. The Fortran sources live in
this repository, so instead of cloning IRBEM it runs ``make`` in place and installs
``libirbem.so`` into the ``irbem`` package (Linux and macOS). The hook runs
for regular and editable wheel builds; the sdist only carries the sources, so the
library is compiled on the machine that installs the package.

Environment variables:
    IRBEM_REBUILD: if truthy, rebuild even when a loadable library already exists.
    IRBEM_MARCH_NATIVE: compile with ``-march=native`` (default on, as in EL_PASO). Set
        it to 0/false/no/off when building a wheel that will be installed on other machines.
    IRBEM_OS, IRBEM_ENV: override the make OS/ENV pair (see compile/*.make).
    IRBEM_NTIME_MAX: forwarded to make (default set in the Makefile).
"""

from __future__ import annotations

import ctypes
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import packaging.tags
from hatchling.builders.hooks.plugin.interface import BuildHookInterface

_PACKAGE_DIR = Path("src") / "irbem"
_LIB_NAME = "libirbem.so"
_MARCH_NATIVE_FLAG = "-march=native"
_FALSY_ENV_VALUES = frozenset({"", "0", "false", "no", "off"})


class IrbemBuildError(Exception):
    """Raised when the IRBEM library cannot be built."""


def _env_flag(name: str, *, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() not in _FALSY_ENV_VALUES


def _is_loadable(path: Path) -> bool:
    try:
        ctypes.CDLL(str(path))
    except OSError:
        return False
    return True


def _make_args() -> list[str]:
    default_os = "osx64" if sys.platform == "darwin" else "linux64"
    return [
        f"OS={os.environ.get('IRBEM_OS', default_os)}",
        f"ENV={os.environ.get('IRBEM_ENV', 'gfortran64')}",
    ]


def _run_make(args: list[str], root: Path) -> None:
    """Run make in the repository root, optionally appending -march=native to the flags."""
    if _env_flag("IRBEM_MARCH_NATIVE", default=True):
        cmd = ["make", "-f", "Makefile", "-f", "-", *args]
        fragment = f"FFLAGS += {_MARCH_NATIVE_FLAG}\nCFLAGS += {_MARCH_NATIVE_FLAG}\n"
    else:
        cmd = ["make", *args]
        fragment = None
    try:
        subprocess.run(cmd, cwd=root, input=fragment, text=True, check=True)  # noqa: S603
    except FileNotFoundError as exc:
        msg = "'make' not found; make and gfortran are required to build IRBEM."
        raise IrbemBuildError(msg) from exc
    except subprocess.CalledProcessError as exc:
        msg = f"IRBEM build step failed: {' '.join(cmd)} (exit code {exc.returncode})"
        raise IrbemBuildError(msg) from exc


def ensure_libirbem_built(root: Path) -> Path:
    """Build the IRBEM library into the irbem package unless a loadable one already exists."""
    lib_path = root / _PACKAGE_DIR / _LIB_NAME

    if not _env_flag("IRBEM_REBUILD", default=False) and lib_path.exists() and _is_loadable(lib_path):
        return lib_path

    if shutil.which("make") is None:
        msg = "'make' not found; make and gfortran are required to build IRBEM."
        raise IrbemBuildError(msg)

    make_args = _make_args()
    # Start clean so objects never mix compiler flags from an earlier build.
    _run_make([*make_args, "clean"], root)
    _run_make([*make_args, "all"], root)
    _run_make([*make_args, f"INSTALLDIR={_PACKAGE_DIR.as_posix()}", "install"], root)

    if not lib_path.is_file():
        msg = f"{lib_path.name} was not produced by the IRBEM build. Check that gfortran and make are on PATH."
        raise IrbemBuildError(msg)
    # make can exit 0 and still leave a broken or incomplete library.
    if not _is_loadable(lib_path):
        msg = f"{lib_path} was built but is not loadable."
        raise IrbemBuildError(msg)
    return lib_path


class IrbemBuildHook(BuildHookInterface):  # noqa: D101
    PLUGIN_NAME = "custom"

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:  # noqa: ARG002
        if self.target_name != "wheel":
            return

        lib_path = ensure_libirbem_built(Path(self.root))

        # The library is loaded with ctypes and has no Python ABI dependency, so one wheel per
        # platform serves every Python 3 version.
        build_data["pure_python"] = False
        build_data["tag"] = f"py3-none-{next(packaging.tags.sys_tags()).platform}"
        build_data["force_include"][str(lib_path)] = f"irbem/{lib_path.name}"
