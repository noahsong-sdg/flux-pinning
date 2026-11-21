include(joinpath(@__DIR__, "..", "convergence-v1", "worker.jl"))

function converted_worker(t, destination, spectrum;
                          solver=IsoME.solve_eliashberg, kind="physics")
    ispath(joinpath(destination,"trace.log")) && error("Trace already exists")
    open(joinpath(destination,"trace.log"),"w") do log_io
        # Same explicit native inputs as prepare("central"), except the cutoff.
        # Neither effective coupling is supplied: conversion occurs in InputParser.
        inp=IsoME.checkInput(arguments(a2f_file=spectrum,a2f_unit="meV",
            nheader_a2f=1,nfooter_a2f=0,nsmear=1,ind_smear=1,mu=.3,
            typEl=10000.,omega_c=9000.,minGap=.01,conv_thr=1e-5,N_it=5000,
            cDOS_flag=1,include_Weep=0,mu_flag=1,flag_figure=0,
            flag_writeSelfEnergy=0,outdir=destination))
        inp,console,matval,_=IsoME.InputParser(inp,log_io)
        before=arguments_dict(inp)
        inp.N_it=100000
        parsed=parameters(inp,matval)
        native=arguments_dict(inp)
        open(joinpath(destination,"parsed.toml"),"w") do io
            TOML.print(io,Dict("parameters"=>parsed,"parser_arguments"=>before,
                               "solver_arguments"=>native))
        end
        data=solver(t,inp,console,matval,log_io)
        open(joinpath(destination,"raw.toml"),"w") do io
            TOML.print(io,Dict("kind"=>kind,"arm"=>"cutoff_converted","temperature_K"=>t,
                "z"=>data[1],"gap_meV"=>data[2],"parameters_after"=>parameters(inp,matval),
                "arguments_after"=>arguments_dict(inp)))
        end
    end
end

if abspath(PROGRAM_FILE)==@__FILE__
    t,destination,spectrum=ARGS
    converted_worker(parse(Float64,t),destination,spectrum)
end
