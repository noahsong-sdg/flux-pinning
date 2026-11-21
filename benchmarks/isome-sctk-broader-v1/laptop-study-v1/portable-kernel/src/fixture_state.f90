module kinds
  use iso_fortran_env,only:real64
  integer,parameter::dp=real64
end module
module constants
  use kinds
  real(dp),parameter::pi=3.1415926535897932384626433832795_dp
end module
module mp_world
  integer::nproc=1,world_comm=0
end module
module modes
  integer::nmodes=3
end module
module el_phon
  integer::elph_nbnd_min=1,elph_nbnd_max=3
end module
module parallel_controls
  integer::kernel_workers=1
end module
module sctk_val
  use kinds
  integer::ngapmax=103,ngap(2)=[67,103],nmf=10,nci=10,scdft_kernel=1
  logical::zero_kelvin=.false.
  real(dp)::beta=150._dp,xic=-1._dp,freq_min=0._dp
  integer,allocatable::kindx(:,:),bindx(:,:)
  real(dp),allocatable::xi(:,:),dk(:,:),dxq(:,:),Z(:,:),mf(:),wmf(:,:)
  real(dp),allocatable::gg(:,:,:,:,:),Vc(:,:,:,:,:),omg(:,:,:)
end module
module slab_operator
  use kinds
  use sctk_val
  use modes
  use omp_lib,only:omp_in_parallel
  integer::slab=-1,reloads=0
contains
  subroutine clear_slab()
    if(omp_in_parallel()) error stop 'Slab mutation in worker region'
    if(allocated(Vc)) deallocate(Vc,gg,omg)
    slab=-1
  end subroutine
  subroutine ensure_slab(ik,width)
    integer,intent(in)::ik,width
    integer::jk,ib,jb,m,k
    if(omp_in_parallel()) error stop 'Slab expansion in worker region'
    if(width/=1.or.ik<1.or.ik>4) error stop 'Fixture slab identity'
    if(slab==ik) return
    call clear_slab()
    allocate(Vc(nci,3,4,3,ik:ik),gg(nmodes,3,4,3,ik:ik),omg(nmodes,4,ik:ik))
    do jk=1,4
      do m=1,nmodes
        omg(m,jk,ik)=.0013_dp*m+.000017_dp*(ik+jk)
      end do
      do ib=1,3
        do jb=1,3
          do k=1,nci
            Vc(k,jb,jk,ib,ik)=.003_dp/(k*k)*(1._dp+.17_dp*sin(real(3*ib+jb+7*ik+11*jk+k,dp)))
          end do
          do m=1,nmodes
            gg(m,jb,jk,ib,ik)=.000003_dp*(1._dp+.13_dp*cos(real(m+3*ib+7*jb+11*ik+13*jk,dp)))
          end do
        end do
      end do
    end do
    slab=ik;reloads=reloads+1
  end subroutine
end module
subroutine start_clock(label)
  use omp_lib,only:omp_in_parallel
  character(*),intent(in)::label
  if(omp_in_parallel()) error stop 'Timing inside worker region'
end subroutine
subroutine stop_clock(label)
  use omp_lib,only:omp_in_parallel
  character(*),intent(in)::label
  if(omp_in_parallel()) error stop 'Timing inside worker region'
end subroutine
