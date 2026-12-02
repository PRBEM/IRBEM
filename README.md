IRBEM Library
=============

The International Radiation Belt Environment Modeling (IRBEM) library is
a set of source codes dedicated to radiation belt modeling. The library
facilitates the calculation of magnetic coordinates and drift shells using
various external magnetic field models. Further routines are provided
for various spatial coordinate and time format transformations. The library
can be called from FORTRAN or C, and from Python through the `irbem` package
in this repository.

About this distribution
-----------------------
This is a modified version of [IRBEM](https://github.com/PRBEM/IRBEM),
maintained by the GFZ Helmholtz Centre for Geosciences. Compared with
upstream it:

 - keeps only the Fortran/C library sources, the build system (`Makefile`,
   `compile/`) and the runtime data files (`data/`);
   the IDL, MATLAB, Excel and original Python wrappers, the examples, the
   Sphinx documentation, the Windows build files, `README.install` and the
   TS07D data download script were removed on 2026-11-30 (installation
   instructions are below);
 - replaces the Python wrapper with the one developed in
   [EL_PASO](https://github.com/GFZ/EL_PASO) (`src/irbem/`);
 - packages everything as the `irbem-elpaso` Python distribution (imported
   as `irbem`), which compiles the library with `make` and gfortran at
   install time;
 - contains GFZ fixes to the Fortran sources (see the git history).

The original IRBEM project, documentation and other language wrappers are
available upstream.

IRBEM was first developed and released as "ONERA-DESP-LIB" in 2003 by the DESP
department (the space environment department) of the French aerospace lab,
ONERA. As the project has grown through the years, its development is now
an international collaborative effort. Following the 2008 COSPAR Assembly
held in Montreal, it was decided to change the library's name to "IRBEM-LIB"
to reflect this international collaboration, and to freely distribute the
library under the umbrella of the COSPAR Panel on Radiation Belt Environment
Modeling (PRBEM), a neutral scientific body.

Acknowledgments
---------------
### Publication Acknowledgment
When publishing research that used IRBEM, please provide appropriate credit
to the IRBEM team via acknowledgment:

> We acknowledge the use of the IRBEM library (XXX), the latest
version of which can be found at https://doi.org/10.5281/zenodo.6867552.

where the "XXX" is replaced by one of the following, depending on if you are
using an official release library or a repository version of the library:

* Official Release: XXX = "version X.Y.Z" where X.Y.Z is the version number of
the official release that was used (https://github.com/PRBEM/IRBEM/releases)

* Repository Version: XXX = "repository version YYY" where YYY is the output
of `git rev-parse --short HEAD`

### Community Contributors
The IRBEM team wishes to thank:

 - Daniel Boscher, Sebastien Bourdarie, Paul O'Brien, Tim Guild, Daniel
   Heynderickx, Steve Morley, Adam Kellerman, Christopher Roth, Hugh Evans,
   Antoine Brunet, Mykhaylo Shumko, Colby Lemon, Seth Claudepierre, Thomas
   Nilsson, Erwin De Donder, Reiner Friedel, Stu Huston, Kyungguk Min, Alexander Drozdov, and the IRBEM contributor community for general contributions
   to the IRBEM library.
 - K. Pfitzer, N. Tsyganenko, I. Alexeev and their co-authors for providing
   us magnetic field model source codes and for good discussions on how to
   use their model correctly.
 - R. Friedel, Y. Dotan and M. Redding for good discussions, advice and bug
   reports which are always very helpful  when one attempts to develop such
   a tool.
 - D. Bilitza for his help regarding the use of IGRF magnetic field model
   and MSIS models.
 - D. Brautigam for providing the CRRES models.
 - D. Vallado for providing free of use source code for the orbit propagator
   (SGP4).

Installation
------------
IRBEM builds on Linux and macOS and needs `make` and a Fortran compiler
([gfortran](https://fortran-lang.org/learn/os_setup/install_gfortran)):

```bash
# Debian/Ubuntu
sudo apt-get install make gfortran
# macOS (Homebrew)
brew install gcc
```

### Python package

```bash
pip install irbem-elpaso
```

The package is published as `irbem-elpaso` and imported as `irbem`.

Only a source distribution is published, so pip compiles the Fortran library
on your machine and puts `libirbem.so` inside the package. No library path is
needed afterwards:

```python
from datetime import datetime

import irbem

mag = irbem.MagFields(kext="T89", sysaxes=irbem.IRBEM_SYSAXIS_GDZ)
out = mag.make_lstar(
    datetime(2015, 2, 2, 6, 12, 43),
    {"x1": 600.0, "x2": 60.0, "x3": 50.0},  # altitude (km), latitude, longitude
    {"Kp": 40.0},
)
print(out.lm, out.mlt)
```

#### L\* calculation

`make_lstar`, `make_lstar_shell_splitting` and `drift_loss_cone` find drift shells on
a grid of field lines that all pitch angles and positions of one magnetic field
configuration share.
Consequences:

- Pass all pitch angles of a time series in one call. The lines are reused as long as
  time, model inputs and options stay the same, also across calls.
- Shells with a drift orbit bifurcation (two field minima on the dayside, both
  accessible to the particle) have no L\* and return NaN (`baddata` in Fortran).
- L\* is also NaN if the particle mirrors below 1 RE anywhere on its drift orbit
  (upstream IRBEM: 1.03 RE). `drift_loss_cone` uses the geodetic altitude `stop_alt` instead.
- Lines are added until L\* has converged to `IrbemOptions.lstar_tolerance` (relative,
  default 1e-3), so disturbed fields take longer than quiet ones. If a shell does not
  converge, the best value is returned.
- From Fortran, C or IDL, `options(3)` from 0 to 9 sets this accuracy for the `make_lstar`
  routines (3e-3 at 0, 3e-4 at 4, 2e-5 at 9) and `options(4)` is ignored.
  `drift_loss_cone1` and `drift_loss_cone_multi` take it as the argument `lstar_tol`.
- L\* differs slightly from upstream IRBEM, and from `drift_shell` and
  `drift_bounce_orbit`, which still use the original search.

The build reads these environment variables at install time:

| Variable | Effect |
| --- | --- |
| `IRBEM_MARCH_NATIVE` | Compile with `-march=native` (default on). Set to `0` if the installed package will be copied to other machines. |
| `IRBEM_NTIME_MAX` | Maximum number of time steps per library call (default 1000000). |
| `IRBEM_REBUILD` | Recompile even if a working library is already present (useful for editable installs). |
| `IRBEM_OS`, `IRBEM_ENV` | Override the make `OS`/`ENV` pair (see [Make variables](#make-variables)). |

### Shared library only (Fortran/C users)

```bash
git clone -b GFZ https://github.com/radiation-belts/IRBEM.git
cd IRBEM
make OS=linux64 ENV=gfortran64 all       # macOS: OS=osx64
make OS=linux64 ENV=gfortran64 install   # copies libirbem.so to the current directory
```

`make install INSTALLDIR=/some/path` installs the library elsewhere, and
`make clean` removes the object files and the compiled library.

#### Make variables

| Variable | Values | Meaning |
| --- | --- | --- |
| `OS` | `linux64` (default), `osx64` | Operating system. |
| `ENV` | `gfortran64` (default), `intel64` (Linux, `ifort`), `github` (macOS CI) | Compiler setup; `OS` and `ENV` select `compile/$(OS)-$(ENV).make`. |
| `IRBEM_NTIME_MAX` | integer, default `1000000` | Length of the time dimension of preallocated arrays. |
| `INSTALLDIR` | path, default `.` | Where `make install` puts `libirbem.so`. |
| `MYOWNMAGFIELD_DIR` | path, default `./src_desp` | Directory with your own `myOwnMagField*.f`, swapped in for the defaults during the build. |

`make all.help` and `make install.help` print more detail.

### Development

Development follows [EL_PASO](https://github.com/GFZ/EL_PASO) and uses
[uv](https://docs.astral.sh/uv/):

```bash
uv sync                    # builds libirbem and installs the dev dependency group
uv run pytest
uv run ruff check && uv run ruff format --check
uv run ty check
uv run pre-commit install  # run ruff, ty and the other checks on each commit
```

Contributions
-------------

Please report problems with this distribution (the `irbem` Python package,
its packaging and build, or the GFZ changes to the Fortran sources) on the
[Issues page](https://github.com/radiation-belts/IRBEM/issues) of this
repository. Questions about IRBEM itself (the magnetic field models and
the physics) can go to the upstream
[IRBEM Issues page](https://github.com/PRBEM/IRBEM/issues).

Pull Requests (PR) for bug fixes or new features are welcome. All
developments should be done on a dedicated branch and be submitted as a PR
against the `GFZ` branch. If you are not familiar with this process, see
[this guide](https://guides.github.com/activities/forking/). The overall
process is the following:

  - First fork the project on github using the *Fork* button at the top of
    this page.
  - Clone the forked repository or add it as a new remote on your local git
    repository.
  - Create a new branch for the new development.
  - *Modify the code*.
  - Push to your forked repository.
  - Submit a Pull Request on the [Pull requests
    page](https://github.com/radiation-belts/IRBEM/pulls).

License
-------
The IRBEM library is free software: you can redistribute it and/or modify it
under the terms of the GNU Lesser General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your
option) any later version. This library is distributed in the hope that it
will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty
of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Lesser
General Public License for more details. You should have received a copy of
the GNU Lesser General Public License along with this library. If not, see
http://www.gnu.org/licenses/.

COSPAR does not warrant or assume any legal liability or responsibility for
the accuracy, completeness, use, or usefulness of any information,
apparatus, product, or process disclosed in documents and software available
from the IRBEM library or developed as a result of the use of information or
software made available from the library.
