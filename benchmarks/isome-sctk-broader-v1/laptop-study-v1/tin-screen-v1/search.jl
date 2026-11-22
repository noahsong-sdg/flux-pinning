# Prospective TiN producer-generalization fixed-screen pilot; no nonlinear solve.
include(joinpath(@__DIR__,"../public-panel-audit-v1/panel.jl"))
const TIN_RAW=normpath(joinpath(@__DIR__,"../public-panel-audit-v1/nbn-followup-v1/TiN-prim-a2f-phdos.dat"))
const TIN_SHA="291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd"
const THZ_MEV=4.13566553853599
const TIN_SETTINGS=((200,10.),(400,10.),(200,20.))
function tin_raw()
    filesize(TIN_RAW)==49049 && bytes2hex(sha256(read(TIN_RAW)))==TIN_SHA || error("TiN raw drift")
    lines=readlines(TIN_RAW);split(strip(lines[1]))==["#E","(THz)","a^2F","PhDOS","(st/THz)"] || error("Ordered TiN header")
    rows=[parse.(Float64,split(line)) for line in lines[2:end] if !isempty(strip(line))]
    length(rows)==1000 && all(length(row)==3 for row in rows) || error("TiN rows/columns")
    x=[row[1]*THZ_MEV for row in rows];y=[row[2] for row in rows]
    all(isfinite,x) && all(isfinite,y) && all(diff(x).>0) && minimum(y)>=0 || error("TiN domain")
    first(x)==0 && first(y)==0 && x[2]>0 && y[2]==0 || error("Zero row contract")
    # The omitted [0,first-positive] raw linear segment is identically zero.
    return x[2:end],y[2:end]
end
function follow_case(xraw,yraw,muad,count,factor,output)
    started=time_ns();x,y=spectrum(xraw,yraw,count);cutoff=factor*last(xraw);mu=mu_me(muad,factor)
    ad_start=time_ns();ad=IsoME.calc_AD_Tc(x,y,muad)[2]/KB;ad_seconds=(time_ns()-ad_start)/1e9
    result=Dict{String,Any}("status"=>"unresolved","material"=>"TiN","mu_AD"=>muad,"mu_ME"=>mu,
        "grid_points"=>count,"cutoff_factor"=>factor,"cutoff_meV"=>cutoff,"raw_omega_max_meV"=>last(xraw),
        "AD_K"=>ad,"AD_seconds"=>ad_seconds,"points"=>Any[])
    try
        isfinite(ad) && ad>0 || error("Invalid AD");low,high=max(.1,.5ad),max(.1,2ad)
        high>low || error("Collapsed floor bracket");rows=result["points"]
        for index in 0:13
            (time_ns()-START)/1e9<280 || error("Follow-up active deadline")
            index>=2 && high-low<=.05 && break
            t=index==0 ? low : index==1 ? high : (low+high)/2
            row=at_temperature(t,x,y,mu,cutoff,joinpath(output,"point-"*lpad(string(index),2,'0')*".toml"));push!(rows,row)
            if index==0;row["eigenvalue"]>1 || error("Unbracketed low; no widening")
            elseif index==1;row["eigenvalue"]<1 || error("Unbracketed high; no widening")
            elseif row["eigenvalue"]>1;low=t
            else;high=t
            end
        end
        ordered=sort(rows,by=r->r["temperature_K"])
        all(ordered[i]["eigenvalue"]>=ordered[i+1]["eigenvalue"] for i in 1:length(ordered)-1) || error("Nonmonotone")
        high-low<=.05 || error("Unresolved precision")
        result["bracket_K"]=[low,high];result["status"]="resolved_numerical_candidate"
    catch err
        result["failure"]=sprint(showerror,err)
    end
    result["wall_seconds"]=(time_ns()-started)/1e9;save(joinpath(output,"CASE.toml"),result);GC.gc()
end

function main(output)
    !ispath(output) || error("Output exists");mkdir(output)
    save(joinpath(output,"RUNTIME.toml"),runtime("TiN-fixed-screen",@__FILE__))
    x,y=tin_raw();attempted=0
    save(joinpath(output,"INPUT.toml"),Dict("raw_sha256"=>TIN_SHA,"raw_bytes"=>49049,"THz_to_meV"=>THZ_MEV,
        "raw_rows"=>1000,"positive_rows"=>999,"first_positive_meV"=>first(x),"raw_omega_max_meV"=>last(x),
        "zero_row_omitted"=>true,"amplitude_scale"=>1.,"outside_support"=>"zero"))
    for (mi,mu) in enumerate(MUS),(si,(count,factor)) in enumerate(TIN_SETTINGS)
        (time_ns()-START)/1e9<270 || break
        directory=joinpath(output,"case-$(mi)-$(si)");mkdir(directory)
        follow_case(x,y,mu,count,factor,directory);attempted+=1
    end
    save(joinpath(output,"COMPLETE.toml"),Dict("attempted_cases"=>attempted,"expected_cases"=>12,
        "whole_julia_seconds"=>(time_ns()-START)/1e9,"nonlinear_solves"=>0))
end

if abspath(PROGRAM_FILE)==@__FILE__
    length(ARGS)==1 || error("Usage search.jl OUTPUT")
    main(ARGS[1])
end
