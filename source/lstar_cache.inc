! SPDX-FileCopyrightText: 2026 GFZ Helmholtz Centre for Geosciences
!
! SPDX-License-Identifier: LGPL-3.0-only
!
! Field line cache used by lstar_cached.f. All lines belong to one
! magnetic field configuration, identified by lc_key.
!
! Footpoints lie on the sphere r=1 in MAG coordinates, on lc_nphi
! longitudes and on a colatitude grid of step lc_dth. A drift shell
! starts with LC_NPHI0 of the longitudes and every
! LC_NSUB-th colatitude and adds nodes in between until it converges.
!
! lc_pool holds, for each line l, the refined field (lc_n(l)+1 values
! from lc_off(l)) and then x,y,z in GEO of the coarse samples.
      INTEGER*4 LC_MAXPHI,LC_NSUB,LC_MAXTH,LC_MAXLIN,LC_MAXPOOL
      INTEGER*4 LC_NS,LC_NREF,LC_NKEY,LC_MAXFLX,LC_NPHI0
      PARAMETER (LC_NPHI0=12)
      PARAMETER (LC_MAXPHI=96, LC_NSUB=16, LC_MAXTH=1600)
      PARAMETER (LC_MAXLIN=20000, LC_MAXPOOL=8000000)
! coarse samples per tracing direction, refinement of B(s)
      PARAMETER (LC_NS=2000, LC_NREF=8)
      PARAMETER (LC_NKEY=25, LC_MAXFLX=110)
! lowest radius lines are traced to, highest before they count as open,
! and radius below which |B| is allowed to have another maximum
      REAL*8 LC_RLOW,LC_ROWN,LC_RHIGH,LC_RTRIM
      PARAMETER (LC_RLOW=0.85D0, LC_RHIGH=20.D0, LC_RTRIM=1.03D0)
! the same for the line through the position: deep enough to find the
! mirror points of loss cone particles
      PARAMETER (LC_ROWN=0.6D0)
!
      INTEGER*4 lc_nphi,lc_jmax,lc_nline,lc_npool,lc_valid
      INTEGER*4 lc_idx(LC_MAXTH,LC_MAXPHI)
      INTEGER*4 lc_li(LC_MAXLIN),lc_lj(LC_MAXLIN)
      INTEGER*4 lc_off(LC_MAXLIN),lc_n(LC_MAXLIN),lc_kmin(LC_MAXLIN)
      INTEGER*4 lc_nflx(LC_MAXPHI)
      REAL*8 lc_dth,lc_dsfac,lc_tol
      REAL*8 lc_key(LC_NKEY)
      REAL*8 lc_h(LC_MAXLIN),lc_bmin(LC_MAXLIN),lc_bfoot(LC_MAXLIN)
      REAL*8 lc_flx(0:LC_MAXFLX,LC_MAXPHI)
      REAL*8 lc_pool(LC_MAXPOOL)
      COMMON /lstar_cache/ lc_key,lc_dth,lc_dsfac,lc_tol,lc_h,lc_bmin,
     & lc_bfoot,lc_flx,lc_pool,
     & lc_nphi,lc_jmax,lc_nline,lc_npool,lc_valid,lc_idx,
     & lc_li,lc_lj,lc_off,lc_n,lc_kmin,lc_nflx
!
! The line through the current position, see lc_own
      INTEGER*4 own_nf,own_ks,own_ok,own_ok1,own_ok2,own_j1,own_j2
      REAL*8 own_h,own_th,own_ph,own_bn,own_bs
      REAL*8 own_f(0:2*LC_NS*LC_NREF)
      COMMON /lstar_own/ own_f,own_h,own_th,own_ph,own_bn,own_bs,
     & own_nf,own_ks,own_ok,own_ok1,own_ok2,own_j1,own_j2
