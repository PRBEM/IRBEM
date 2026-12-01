# SPDX-FileCopyrightText: 2025 GFZ Helmholtz Centre for Geosciences
#
# SPDX-License-Identifier: LGPL-3.0-only

"""Python wrapper for the IRBEM Fortran library.

The shared library is compiled from the bundled Fortran sources when the package is built,
so ``MagFields()`` and ``Coords()`` work without passing a library path.
"""

from irbem.irbem import (
    DEFAULT_LIBIRBEM_PATH,
    EXT_MODELS,
    FORTRAN_BAD_VALUE,
    IRBEM_SYSAXIS_GDZ,
    IRBEM_SYSAXIS_GEI,
    IRBEM_SYSAXIS_GEO,
    IRBEM_SYSAXIS_GSE,
    IRBEM_SYSAXIS_GSM,
    IRBEM_SYSAXIS_MAG,
    IRBEM_SYSAXIS_SM,
    IRBEM_SYSAXIS_SPH,
    Coords,
    DriftLossConeOutput,
    DriftLossConeStatus,
    DriftShellOutput,
    FindFootPointOutput,
    FindMagEquatorOutput,
    FindMirrorPointOutput,
    GetFieldMultiOutput,
    InternalFieldModel,
    IrbemOptions,
    LCDSResult,
    LCDSSearchParams,
    LstarQuantity,
    MagFields,
    MagInputKeys,
    MakeLstarOutput,
    MakeLstarShellSplittingOutput,
    TraceFieldLineOutput,
)

__all__ = [
    "DEFAULT_LIBIRBEM_PATH",
    "EXT_MODELS",
    "FORTRAN_BAD_VALUE",
    "IRBEM_SYSAXIS_GDZ",
    "IRBEM_SYSAXIS_GEI",
    "IRBEM_SYSAXIS_GEO",
    "IRBEM_SYSAXIS_GSE",
    "IRBEM_SYSAXIS_GSM",
    "IRBEM_SYSAXIS_MAG",
    "IRBEM_SYSAXIS_SM",
    "IRBEM_SYSAXIS_SPH",
    "Coords",
    "DriftLossConeOutput",
    "DriftLossConeStatus",
    "DriftShellOutput",
    "FindFootPointOutput",
    "FindMagEquatorOutput",
    "FindMirrorPointOutput",
    "GetFieldMultiOutput",
    "InternalFieldModel",
    "IrbemOptions",
    "LCDSResult",
    "LCDSSearchParams",
    "LstarQuantity",
    "MagFields",
    "MagInputKeys",
    "MakeLstarOutput",
    "MakeLstarShellSplittingOutput",
    "TraceFieldLineOutput",
]

__version__ = "1.0.0"
