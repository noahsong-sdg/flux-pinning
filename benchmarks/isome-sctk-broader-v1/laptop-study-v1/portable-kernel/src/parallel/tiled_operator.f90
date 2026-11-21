MODULE tiled_operator
CONTAINS
SUBROUTINE build_tile(first,last,block,slab_width)
  !
  USE kinds, ONLY : DP
  USE parallel_controls, ONLY: kernel_workers
  USE omp_lib, ONLY: omp_get_num_threads
  USE mp_world, ONLY : world_comm
  USE modes, ONLY : nmodes
  USE el_phon, ONLY : elph_nbnd_min, elph_nbnd_max
  !
  USE sctk_val, ONLY : beta, zero_kelvin, bindx, gg, kindx, ngap, &
  &                    omg, Vc, xi, nci, freq_min
  !
  USE sctk_kernel_weight, ONLY : Kweight
  USE cached_phonon, ONLY : Kweight_cached, begin_phonon_context
  USE cached_kel, ONLY : calc_Kel_cached, begin_kel_context
  USE slab_operator, ONLY : ensure_slab
  !
  IMPLICIT NONE
  INTEGER,INTENT(IN) :: first,last,slab_width
  REAL(dp),INTENT(OUT) :: block(ngap(2),first:last,2)
  !
  INTEGER :: igap, ik, ib, jgap, jk, jb, imode, ngap1(2)
  REAL(dp) :: x, xp, om, Kph(2), Kel
  !
  CALL start_clock("build_tile")
  !
  IF(first<1 .OR. last>ngap(1) .OR. last<first) ERROR STOP 'Invalid tile range'
  ngap1=[first,last]
  ! Each worker initializes its own complete cache context inside the region.

  !
  !
  DO igap = ngap1(1), ngap1(2)
     !
     x = xi(igap,1)
     ik = kindx(igap,1)
     CALL ensure_slab(ik,slab_width)
     ib = bindx(igap,1)
     !
     !$omp parallel num_threads(kernel_workers) default(shared) private(jgap,jk,jb,imode,xp,om,Kph,Kel)
     IF(omp_get_num_threads()/=kernel_workers) ERROR STOP "Wrong kernel team"
     CALL begin_kel_context()
     CALL begin_phonon_context(beta)
     !$omp do schedule(static)
     DO jgap = 1, ngap(2)
        !
        xp = xi(jgap,2)
        jk = kindx(jgap,2)
        jb = bindx(jgap,2)
        !
        ! Electron-phonon
        !
        Kph(1:2) = 0.0_dp
        !
        IF(ALL((/elph_nbnd_min <= ib, ib <= elph_nbnd_max, &
        &        elph_nbnd_min <= jb, jb <= elph_nbnd_max/))) THEN
           !
           DO imode = 1, nmodes
              !
              om = omg(imode,jk,ik)
              IF(om < freq_min) CYCLE
              !
              IF(zero_kelvin) THEN
              Kph(1) = Kph(1) + gg(imode,jb,jk,ib,ik) * Kweight(beta, ABS(x), ABS(xp), om)
              Kph(2) = Kph(2) + gg(imode,jb,jk,ib,ik) * Kweight(beta, ABS(xp), ABS(x), om)
              ELSE
              Kph(1) = Kph(1) + gg(imode,jb,jk,ib,ik) * Kweight_cached(beta, ABS(x), ABS(xp), om)
              Kph(2) = Kph(2) + gg(imode,jb,jk,ib,ik) * Kweight_cached(beta, ABS(xp), ABS(x), om)
              END IF
              !       
           END DO ! imode
           !
        END IF
        !
        ! Coulomb (+ spin-fluctuation)
        !
        Kel = calc_Kel_cached(ABS(x)+ABS(xp),Vc(1:nci,jb,jk,ib,ik))
        !
        block(jgap,igap,1:2) = Kph(1:2) + Kel
        !
     END DO ! jgap
     !$omp end do
     !$omp end parallel
     !
  END DO ! igap
  !
  CALL stop_clock("build_tile")
  !
END SUBROUTINE build_tile
END MODULE
