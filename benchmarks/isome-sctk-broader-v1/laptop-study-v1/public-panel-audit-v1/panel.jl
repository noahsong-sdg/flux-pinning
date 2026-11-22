# Prospective scalar panel; no nonlinear endpoint solve or implicit fit.
const START = time_ns()
using IsoME, LinearAlgebra, SHA, TOML
const REF = normpath(joinpath(@__DIR__, "../current-scalar-v1"))
include(joinpath(REF,"cached_kernel.jl"))
BLAS.set_num_threads(1)
const KB = IsoME.kb
const RY_MEV = 13605.662285137
const MUS = (.10,.08,.13,.15)
const SETTINGS = ((200,10.),(400,10.),(200,20.))
const MAX_N = 4096
VERSION == v"1.10.10" || error("Julia version")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Threads")
realpath(pathof(IsoME)) == realpath(joinpath(REF,"vendor/IsoME/src/IsoME.jl")) || error("Foreign module")
checktime() = (time_ns()-START)/1e9 < 850 || error("Batch active deadline")
function save(path,value)
    ispath(path) && error("Output collision")
    open(path,"w") do io; TOML.print(io,value); end
end
const RAW = Dict(
    "Al" => ("raw/Al.a2F.dat", "370c36e5d9eb9524e41227b2124d13008c76d0cc2cc4b3629ed4f611d6f36f59", 10170),
    "SOC-Pb" => ("raw/SOC-Pb.a2F.dat", "2a6d09be356624abcda01ccf723f00863b21a9a218723bb41b03cf5f7e00f9df", 10170),
    "Nb" => ("raw/Nb.a2F.dat", "073acfb3f21156e043baadcab0e11c250ffb2a20af94579e0976da287746693a", 10170),
    "V3Si" => ("raw/V3Si.a2F.dat", "1f49106cafa7ce89d2be416bea1280879d2df59bd1a6a7a2745c012369a52a30", 27670)
)
function stability(t, w, coupling, mu)
    n = length(w)
    length(coupling) == 2n || error("Coupling shape")
    z = ones(n)
    k = Matrix{Float64}(undef,n,n)
    for i in 1:n
        z[i] += pi*KB*t/w[i] * sum(coupling[abs(i-j)+1]-coupling[i+j] for j in 1:n)
    end
    all(isfinite,z) && minimum(z)>0 || error("Invalid normal Z")
    for j in 1:n, i in 1:n
        a = coupling[abs(i-j)+1]+coupling[i+j]-2mu
        k[i,j] = pi*KB*t*a/sqrt(z[i]*w[i]*z[j]*w[j])
    end
    all(isfinite,k) || error("Nonfinite stability matrix")
    return k,z
end

function top_eigen(k)
    # Largest algebraic, not largest magnitude. Negative modes are not pairing onset.
    n = size(k,1)
    eig = eigen(Symmetric(k),n:n)
    value, v = only(eig.values), eig.vectors[:,1]
    residual = norm(k*v-value*v)/max(norm(k*v),abs(value)*norm(v),eps())
    isfinite(value) && residual<1e-10 || error("Eigenpair residual")
    return value,residual
end


function runtime(material,driver)
    return Dict("pid"=>getpid(),"entrypoint"=>driver,"julia"=>string(VERSION),"threads"=>Threads.nthreads(),"blas_threads"=>BLAS.get_num_threads(),
        "driver_sha256"=>bytes2hex(sha256(read(driver))),"panel_sha256"=>bytes2hex(sha256(read(@__FILE__))),
        "module_sha256"=>bytes2hex(sha256(read(pathof(IsoME)))),"material"=>material)
end

function raw(material)
    name,digest,count = RAW[material]; path=joinpath(@__DIR__,name)
    filesize(path)==count && bytes2hex(sha256(read(path)))==digest || error("Raw drift")
    lines=readlines(path)
    occursin("Frequency[Ry], a2F",lines[1]) || error("Header")
    data=[parse.(Float64,split(line)[1:2]) for line in lines[2:end] if !isempty(strip(line))]
    length(data)==100 || error("Row count")
    x=[v[1]*RY_MEV for v in data]; y=[v[2] for v in data]
    all(isfinite,x) && all(isfinite,y) && minimum(x)>.01 && all(diff(x).>0) || error("Spectrum domain")
    return x,y
end

function interpolate(x,y,t;legacy=false)
    t>last(x) && return 0.
    t<first(x) && !legacy && return 0.
    j=clamp(searchsortedlast(x,t),1,length(x)-1)
    return y[j]+(y[j+1]-y[j])*(t-x[j])/(x[j+1]-x[j])
end

function moments(x,y)
    lam=2*IsoME.trapz(x,y./x)
    lam>0 || error("Nonpositive lambda")
    logw=exp(2/lam*IsoME.trapz(x,y.*log.(x)./x))
    second=sqrt(2/lam*IsoME.trapz(x,y.*x))
    return Dict("lambda"=>lam,"omega_log_meV"=>logw,"omega_2_meV"=>second)
end

function spectrum(x,y,count;clip=true,legacy=false)
    grid=collect(range(legacy ? .01 : first(x),last(x),length=count))
    ordinates=clip ? max.(y,0.) : y
    return grid,[interpolate(x,ordinates,t;legacy=legacy) for t in grid]
end

function grid(t,cutoff)
    checktime()
    m=ceil(Int,(cutoff/(pi*KB*t)-1)/2); n=m+1
    1<=n<=MAX_N || error("Unresolved dense domain n=$n exceeds $MAX_N")
    return m,collect((2 .* (0:m) .+ 1) .* pi .* KB .* t)
end

function at_temperature(t,x,y,mu,cutoff,path)
    checktime(); started=time_ns();m,w=grid(t,cutoff)
    coupling=IsoME.calcLambda(t,m,x,y);k,z=stability(t,w,coupling,mu)
    value,residual=top_eigen(k);checktime()
    row=Dict("temperature_K"=>t,"eigenvalue"=>value,"eigenpair_residual"=>residual,
        "n"=>length(w),"last_frequency_meV"=>last(w),"normal_Z_min"=>minimum(z),
        "wall_seconds"=>(time_ns()-started)/1e9)
    save(path,row)
    abs(value-1)>1e-9 || error("Unresolved near-unity eigenvalue")
    return row
end

function mu_me(muad,factor)
    denominator=1-muad*log(factor)
    denominator>0 && isfinite(denominator) || error("Invalid Coulomb scale denominator")
    return muad/denominator
end

function case(material,xraw,yraw,muad,setting,output)
    started=time_ns();count,factor=SETTINGS[setting];x,y=spectrum(xraw,yraw,count)
    omega_max=last(xraw);cutoff=factor*omega_max;mu=mu_me(muad,factor);ad_start=time_ns();ad=IsoME.calc_AD_Tc(x,y,muad)[2]/KB;ad_seconds=(time_ns()-ad_start)/1e9
    result=Dict{String,Any}("status"=>"unresolved","material"=>material,"mu_AD"=>muad,
        "mu_ME"=>mu,"cutoff_factor"=>factor,"cutoff_meV"=>cutoff,"raw_omega_max_meV"=>omega_max,
        "grid_points"=>count,"AD_K"=>ad,"AD_seconds"=>ad_seconds,"moments"=>moments(x,y),"points"=>Any[])
    try
        isfinite(ad) && ad>0 || error("AD nonpositive/nonfinite")
        low,high=max(.1,.5ad),max(.1,2ad);high>low || error("Collapsed floor bracket")
        rows=result["points"]
        push!(rows,at_temperature(low,x,y,mu,cutoff,joinpath(output,"point-00.toml")))
        push!(rows,at_temperature(high,x,y,mu,cutoff,joinpath(output,"point-01.toml")))
        rows[1]["eigenvalue"]>1 && rows[2]["eigenvalue"]<1 || error("Unbracketed endpoints; no widening")
        for index in 2:13
            high-low<=.05 && break
            t=(low+high)/2;row=at_temperature(t,x,y,mu,cutoff,joinpath(output,"point-"*lpad(string(index),2,'0')*".toml"));push!(rows,row)
            row["eigenvalue"]>1 ? (low=t) : (high=t)
        end
        sorted=sort(rows,by=r->r["temperature_K"])
        all(sorted[i]["eigenvalue"]>=sorted[i+1]["eigenvalue"] for i in 1:length(sorted)-1) || error("Nonmonotone eigenvalues")
        high-low<=.05 || error("Unresolved bracket precision")
        result["bracket_K"]=[low,high];result["status"]="resolved_numerical_candidate"
    catch err
        result["failure"]=sprint(showerror,err)
    end
    result["wall_seconds"]=(time_ns()-started)/1e9;save(joinpath(output,"CASE.toml"),result)
    GC.gc();return result
end

function benchmark(material,xraw,yraw,output)
    checktime();x,y=spectrum(xraw,yraw,200);muad=.1;mu=muad/(1-muad*log(10.))
    ad=IsoME.calc_AD_Tc(x,y,muad)[2]/KB;t=max(ad,.1);m,w=grid(t,10*last(xraw));n=length(w)
    started=time_ns();coupling=IsoME.calcLambda(t,m,x,y);coupling_time=(time_ns()-started)/1e9
    started=time_ns();cache=ScalarPhononCache(t,w,coupling);cache_time=(time_ns()-started)/1e9
    gap=[.05*first(w)*sin(.7i)/(i+1) for i in 1:n]
    native()=IsoME.eliashberg_eqn(t,n,w,collect(1:n),0,coupling,gap,mu,1.)
    cached()=cached_scalar(cache,gap,mu,1.)
    started=time_ns();native();cached();warmup=(time_ns()-started)/1e9;GC.gc();rows=Any[]
    for rep in 1:2
        outputs=Dict();times=Dict()
        for name in (rep==1 ? ("native","cache") : ("cache","native"))
            checktime();started=time_ns();outputs[name]=name=="native" ? native() : cached();times[name]=(time_ns()-started)/1e9
        end
        a,b=outputs["native"],outputs["cache"]
        all(isequal(reinterpret(UInt64,a[k]),reinterpret(UInt64,b[k])) for k in 1:2) || error("Full-vector bitwise inequivalence")
        refs=Dict()
        for name in ("native","cache")
            path=joinpath(output,name*"-"*string(rep)*".bin")
            open(path,"w") do io;write(io,vcat(outputs[name]...));end
            refs[name]=Dict("file"=>basename(path),"sha256"=>bytes2hex(sha256(read(path))),"bytes"=>filesize(path))
        end
        push!(rows,Dict("repetition"=>rep,"native_seconds"=>times["native"],"cache_seconds"=>times["cache"],"vectors"=>refs))
    end
    save(joinpath(output,"BENCHMARK.toml"),Dict("material"=>material,"temperature_K"=>t,"n"=>n,"mu_AD"=>muad,"mu_ME"=>mu,"grid_points"=>200,"cutoff_meV"=>10*last(xraw),"gap_rule"=>".05*w0*sin(.7*i)/(i+1)",
        "bitwise_equal"=>true,"coupling_setup_seconds"=>coupling_time,"cache_setup_seconds"=>cache_time,
        "warmup_seconds"=>warmup,"maximum_two_cache_matrix_bytes"=>16*n*n,"repetitions"=>rows))
end

function panel(material,output)
    haskey(RAW,material) || error("Material");!ispath(output) || error("Output exists");mkdir(output)
    save(joinpath(output,"RUNTIME.toml"),runtime(material,@__FILE__))
    started=time_ns();x,y=raw(material);raw_seconds=(time_ns()-started)/1e9
    started=time_ns();preprocessing=Dict()
    for (name,clip,legacy) in (("primary",true,false),("unclipped",false,false),("legacy_left_clipped",true,true))
        a,b=spectrum(x,y,200;clip=clip,legacy=legacy);preprocessing[name]=moments(a,b)
    end
    save(joinpath(output,"PREPROCESSING.toml"),preprocessing)
    save(joinpath(output,"SETUP.toml"),Dict("raw_read_seconds"=>raw_seconds,"preprocessing_seconds"=>(time_ns()-started)/1e9))
    try
        benchmark(material,x,y,output)
    catch err
        save(joinpath(output,"BENCHMARK_UNRESOLVED.toml"),Dict("failure"=>sprint(showerror,err)))
    end
    count=0
    for (mi,mu) in enumerate(MUS),setting in 1:3
        (time_ns()-START)/1e9<845 || break
        directory=joinpath(output,"case-$(mi)-$(setting)");mkdir(directory)
        case(material,x,y,mu,setting,directory);count+=1
    end
    save(joinpath(output,"COMPLETE.toml"),Dict("material"=>material,"case_count"=>count,"all_cases_attempted"=>count==12,
        "whole_julia_seconds"=>(time_ns()-START)/1e9,"decision_labels_qualified"=>false))
end

if abspath(PROGRAM_FILE)==@__FILE__
    length(ARGS)==2 || error("Usage panel.jl MATERIAL OUTPUT")
    panel(ARGS[1],ARGS[2])
end
