# Solver-level comparison on intentionally shared arrays, not InputParser!/CLI.
include(joinpath(@__DIR__,"../tin-screen-v1/search.jl"))
using Logging
include(joinpath(@__DIR__,"console.jl"))
length(ARGS)==2 || error("Usage driver.jl TEMPERATURE OUTPUT")
t=parse(Float64,ARGS[1]);t in (4.2,10.) || error("Unregistered temperature")
out=abspath(ARGS[2]);isdir(out) || error("Parent-owned output required")
xraw,yraw=tin_raw();x,y=spectrum(xraw,yraw,200);cutoff=10last(xraw)
muad=.1;mume=mu_me(muad,10.)
write(joinpath(out,"omega.bin"),x);write(joinpath(out,"spectrum.bin"),y)
inp=IsoME.arguments(a2f_file=TIN_RAW,a2f_unit="THz",muc_AD=muad,muc_ME=mume,
    omega_c=cutoff,cDOS_flag=1,include_Weep=0,sparseSamplingTemp=2.,
    minGap=.01,conv_thr=1e-5,N_it=100000,min_it=15,nItFullCoul=10,
    mixing_beta=NaN,a2f_Nef=NaN,flag_figure=0,flag_writeSelfEnergy=0,
    flag_acon=false,outdir=out)
args_dict(a)=Dict(string(k)=>getproperty(a,k) for k in propertynames(a))
before=deepcopy(args_dict(inp));xb=copy(x);yb=copy(y)
ad=IsoME.calc_AD_Tc(x,y,muad);isfinite(ad[2]) && isfinite(ad[3]) && ad[3]>0 || error("Invalid native BCS seed")
# Unused cDOS/no-Weep fields carry explicit inert values; no parser/inference runs.
matval=(x,y,Float64[],Float64[],zeros(0,0),1.,1,0,ad[3])
warnings=IOBuffer();started=time_ns()
data=open(joinpath(out,"trace.log"),"w") do log
    with_logger(SimpleLogger(warnings,Logging.Warn)) do
        console=native_console(inp,log)
        IsoME.solve_eliashberg(t,inp,console,matval,log)
    end
end
elapsed=(time_ns()-started)/1e9
warning_text=String(take!(warnings));write(joinpath(out,"warnings.log"),warning_text)
isequal(before,args_dict(inp)) && isequal(x,xb) && isequal(y,yb) || error("Native argument/array mutation")
length(data)==2 || error("Native return shape")
linear=at_temperature(t,x,y,mume,cutoff,joinpath(out,"LINEAR.toml"))
result=Dict("temperature_K"=>t,"returned_Z0"=>data[1],"gap_meV"=>data[2],
    "native_seconds"=>elapsed,"arguments_unchanged"=>true,"spectrum_unchanged"=>true,
    "omega_sha256"=>bytes2hex(sha256(reinterpret(UInt8,x))),
    "spectrum_sha256"=>bytes2hex(sha256(reinterpret(UInt8,y))),
    "mu_AD"=>muad,"mu_ME"=>mume,"cutoff_meV"=>cutoff,"grid_points"=>200,
    "BCS_gap_meV"=>ad[3],"AD_K"=>ad[2]/KB,"warning_count_bytes"=>sizeof(warning_text),
    "pid"=>getpid(),"runtime"=>runtime("TiN-native-fixed",@__FILE__),
    "arguments_before"=>before,"arguments_after"=>args_dict(inp),"linear"=>linear)
save(joinpath(out,"POINT.toml"),result)
