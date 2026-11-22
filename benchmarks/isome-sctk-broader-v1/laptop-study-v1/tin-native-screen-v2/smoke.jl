# Numerical-free real native console regression; no solve/coupling/eigenproblem.
include(joinpath(@__DIR__,"../tin-screen-v1/search.jl"))
include(joinpath(@__DIR__,"console.jl"))
using Test
length(ARGS)==1 || error("Usage smoke.jl OUTPUT")
out=abspath(ARGS[1]);isdir(out) || error("Parent-owned output")
xraw,yraw=tin_raw();x,y=spectrum(xraw,yraw,200);xb=copy(x);yb=copy(y)
inp=IsoME.arguments(a2f_file=TIN_RAW,muc_AD=.1,muc_ME=mu_me(.1,10.),
    omega_c=10last(xraw),cDOS_flag=1,include_Weep=0,
    minGap=.01,conv_thr=1e-5,N_it=100000,min_it=15,nItFullCoul=10,
    sparseSamplingTemp=2.,mixing_beta=NaN,a2f_Nef=NaN,
    flag_figure=0,flag_writeSelfEnergy=0,flag_acon=false,outdir=out)
args_dict(a)=Dict(string(k)=>getproperty(a,k) for k in propertynames(a))
before=deepcopy(args_dict(inp));old=IsoME.initOutputTable(inp);old=IsoME.formatTableHeader(old)
open(joinpath(out,"trace.log"),"w") do log
    @test isempty(old.partingLine)
    for t in (4.2,10.)
        @test_throws ArgumentError IsoME.printTextCentered("T = $(t) K ",old.partingLine,file=log,bold=true)
    end
    console=native_console(inp,log)
    @test !isempty(console.partingLine)
    @test console.partingLine==console.cDOS.partingLine
    for t in (4.2,10.)
        IsoME.printTextCentered("T = $(t) K ",console.partingLine,file=log,bold=true)
    end
    @test isequal(before,args_dict(inp))
    @test isequal(x,xb) && isequal(y,yb)
end
save(joinpath(out,"SMOKE.toml"),Dict("status"=>"passed","pid"=>getpid(),"old_failure_reproduced"=>true,
    "native_initialization_passed"=>true,"arguments_unchanged"=>true,"arrays_unchanged"=>true,
    "nonlinear_solves"=>0,"runtime"=>runtime("TiN-native-console-smoke",@__FILE__)))
