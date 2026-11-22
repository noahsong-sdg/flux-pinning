# Prospectively registered V3Si-only cutoff follow-up; original panel is immutable.
include(joinpath(@__DIR__,"../public-panel-audit-v1/panel.jl"))
const FOLLOW_SETTINGS=((200,20.),(400,20.),(200,40.),(400,40.),(200,80.),(400,80.))
function follow_case(xraw,yraw,muad,count,factor,output)
    started=time_ns();x,y=spectrum(xraw,yraw,count);cutoff=factor*last(xraw);mu=mu_me(muad,factor)
    ad_start=time_ns();ad=IsoME.calc_AD_Tc(x,y,muad)[2]/KB;ad_seconds=(time_ns()-ad_start)/1e9
    result=Dict{String,Any}("status"=>"unresolved","material"=>"V3Si","mu_AD"=>muad,"mu_ME"=>mu,
        "grid_points"=>count,"cutoff_factor"=>factor,"cutoff_meV"=>cutoff,"raw_omega_max_meV"=>last(xraw),
        "AD_K"=>ad,"AD_seconds"=>ad_seconds,"points"=>Any[])
    try
        isfinite(ad) && ad>0 || error("Invalid AD");low,high=max(.1,.5ad),max(.1,2ad)
        high>low || error("Collapsed floor bracket");rows=result["points"]
        for index in 0:13
            (time_ns()-START)/1e9<155 || error("Follow-up active deadline")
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
    save(joinpath(output,"RUNTIME.toml"),runtime("V3Si-cutoff-followup",@__FILE__))
    x,y=raw("V3Si");attempted=0
    for (mi,mu) in enumerate(MUS),(si,(count,factor)) in enumerate(FOLLOW_SETTINGS)
        (time_ns()-START)/1e9<150 || break
        directory=joinpath(output,"case-$(mi)-$(si)");mkdir(directory)
        follow_case(x,y,mu,count,factor,directory);attempted+=1
    end
    save(joinpath(output,"COMPLETE.toml"),Dict("attempted_cases"=>attempted,"expected_cases"=>24,
        "whole_julia_seconds"=>(time_ns()-START)/1e9,"old_labels_changed"=>false))
end

if abspath(PROGRAM_FILE)==@__FILE__
    length(ARGS)==1 || error("Usage search.jl OUTPUT")
    main(ARGS[1])
end
