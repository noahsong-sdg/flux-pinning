program exact_parallel_fixture
  use kinds
  use iso_fortran_env,only:int64
  use ieee_arithmetic,only:ieee_is_finite
  use omp_lib
  use parallel_controls
  use sctk_val
  use cached_kel,only:begin_kel_context,reset_kel_cache,calc_Kel_cached,kel_slot,cache_slots, &
    kh=>hits,km=>misses,kbytes=>cache_bytes
  use cached_phonon,only:begin_phonon_context,reset_phonon_cache,Kweight_cached,phonon_slot,phonon_slots, &
    ph=>phonon_hits,pm=>phonon_misses,pbytes=>phonon_cache_bytes
  use tiled_operator,only:build_tile
  use block_linear_operator,only:apply_linear_block
  implicit none
  real(dp),allocatable::vectors(:,:,:),images(:,:,:),block(:,:,:),coeff(:)
  integer::i,j,side,case_id,repeat,first,last,unit,worker,active,collision_count=0
  integer(int64)::telemetry(6,4),a_bits,b_bits
  real(dp)::cold,warm,discard
  character(20)::argument
  call get_command_argument(1,argument);read(argument,*)kernel_workers
  if(.not.any(kernel_workers==[1,2,4])) error stop 'Worker bound'
  call omp_set_dynamic(.false.)
  call omp_set_max_active_levels(1)
  active=0
  !$omp parallel num_threads(kernel_workers) shared(active)
  !$omp single
  active=omp_get_num_threads()
  !$omp end single
  !$omp end parallel
  if(active/=kernel_workers) error stop 'Requested worker team absent'
  allocate(kindx(ngapmax,2),bindx(ngapmax,2),xi(ngapmax,2),dk(ngapmax,2),dxq(ngapmax,2),Z(ngapmax,2))
  allocate(vectors(ngapmax,2,16),images(ngapmax,2,16))
  dxq=0;Z=.1_dp;vectors=0
  do side=1,2
    do i=1,ngapmax
      kindx(i,side)=1+mod(i/3+side,4);bindx(i,side)=1+mod(i+side,3)
      xi(i,side)=.00037_dp*(i+side);if(mod(i,3)==0)xi(i,side)=-xi(i,side)
      if(i==1)xi(i,side)=0
      dk(i,side)=.003_dp*(1._dp+.1_dp*sin(real(i+side,dp)))
      Z(i,side)=.1_dp+.01_dp*cos(real(i+side,dp))
      if(i<=ngap(side))then
        do j=1,16
          vectors(i,side,j)=sin(real(i+3*j+side,dp))*.03_dp
        end do
      end if
    end do
  end do
  open(newunit=unit,file='payload.bin',status='new',access='stream',form='unformatted')
  do case_id=1,4
    if(allocated(mf))deallocate(mf,wmf,coeff)
    nmf=10;nci=10;beta=150._dp;scdft_kernel=1;freq_min=0
    if(case_id==2)then
      beta=1.e5_dp;scdft_kernel=2;freq_min=.002_dp
    else if(case_id==3)then
      nmf=12;beta=400._dp
    else if(case_id==4)then
      nci=11;beta=250._dp;scdft_kernel=2
    end if
    allocate(mf(nmf),wmf(nmf,2),coeff(nci))
    do i=1,nmf
      mf(i)=(i-.5_dp)/(nmf+.5_dp-i);wmf(i,1)=.1_dp/(1+mf(i)**2);wmf(i,2)=0
    end do
    coeff=.003_dp
    ! Context changes are exercised before explicit cold reset.
    !$omp parallel num_threads(kernel_workers) private(worker,cold,warm,discard,a_bits,b_bits)
    call begin_kel_context();call begin_phonon_context(beta)
    cold=calc_Kel_cached(.0123_dp,coeff);warm=Kweight_cached(beta,.001_dp,.003_dp,.002_dp)
    call reset_kel_cache();call reset_phonon_cache()
    discard=calc_Kel_cached(.0123_dp,coeff)
    if(transfer(discard,0_int64)/=transfer(cold,0_int64))error stop 'Kel context invalidation'
    discard=Kweight_cached(beta,.001_dp,.003_dp,.002_dp)
    if(transfer(discard,0_int64)/=transfer(warm,0_int64))error stop 'Phonon context invalidation'
    call collisions(coeff)
    call reset_kel_cache();call reset_phonon_cache()
    !$omp end parallel
    do repeat=1,2
      do first=1,ngap(1),32
        last=min(first+31,ngap(1));allocate(block(ngap(2),first:last,2))
        call build_tile(first,last,block,1)
        if(.not.all(ieee_is_finite(block)))error stop 'Nonfinite tile'
        write(unit)block;deallocate(block)
      end do
      do j=1,3
        select case(j)
        case(1);i=1
        case(2);i=8
        case(3);i=16
        end select
        call apply_linear_block(vectors(:,:,:i),images(:,:,:i),i,32,1)
        if(.not.all(ieee_is_finite(images(:,:,:i))))error stop 'Nonfinite AQ'
        if(any(images(ngap(1)+1:ngapmax,1,:i)/=0))error stop 'Padding'
        write(unit)images(:,:,:i)
      end do
    end do
    telemetry=0
    !$omp parallel num_threads(kernel_workers) private(worker)
    worker=omp_get_thread_num()+1
    telemetry(:,worker)=[kh,km,ph,pm,kbytes(),pbytes()]
    !$omp end parallel
    write(*,'(a,3i8,6i18)')'AGGREGATE_WORKER_CACHE ',case_id,kernel_workers,active,sum(telemetry,dim=2)
    if(sum(telemetry(1,:kernel_workers))==0.or.sum(telemetry(3,:kernel_workers))==0)error stop 'No warm cache hits'
  end do
  close(unit)
  write(*,'(a,4i8)')'PASSED ',kernel_workers,4,2,collision_count
contains
  subroutine collisions(vc)
    real(dp),intent(in)::vc(:)
    integer::seen(phonon_slots),k,slot,prior
    real(dp)::x,y,v1,v2,scratch
    seen=0
    do k=1,cache_slots+1
      x=.00031_dp*k;slot=kel_slot(x);prior=seen(slot)
      if(prior>0)then
        y=.00031_dp*prior;v1=calc_Kel_cached(y,vc);scratch=calc_Kel_cached(x,vc);v2=calc_Kel_cached(y,vc)
        if(transfer(v1,0_int64)/=transfer(v2,0_int64))error stop 'Kel collision mismatch'
        exit
      end if
      seen(slot)=k
    end do
    if(k>cache_slots+1)error stop 'No Kel collision witness'
    seen=0
    do k=1,phonon_slots+1
      x=.00031_dp*k;slot=phonon_slot(x,.003_dp,.002_dp);prior=seen(slot)
      if(prior>0)then
        y=.00031_dp*prior;v1=Kweight_cached(beta,y,.003_dp,.002_dp)
        scratch=Kweight_cached(beta,x,.003_dp,.002_dp);v2=Kweight_cached(beta,y,.003_dp,.002_dp)
        if(transfer(v1,0_int64)/=transfer(v2,0_int64))error stop 'Phonon collision mismatch'
        exit
      end if
      seen(slot)=k
    end do
    if(k>phonon_slots+1)error stop 'No phonon collision witness'
    !$omp atomic update
    collision_count=collision_count+2
  end subroutine
end program
