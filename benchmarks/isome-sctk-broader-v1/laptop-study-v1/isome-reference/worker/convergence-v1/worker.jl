include(joinpath(@__DIR__, "..", "isome_worker.jl"))

arguments_dict(inp) = Dict{String,Any}(string(k)=>getproperty(inp,k) for k in propertynames(inp))

function convergence_worker(destination, spectrum; solver=IsoME.solve_eliashberg, kind="physics")
    ispath(joinpath(destination,"trace.log")) && error("Trace already exists")
    log = open(joinpath(destination,"trace.log"),"w")
    try
        inp, console, matval = prepare("central",destination,spectrum,"",log)
        before = arguments_dict(inp)
        inp.N_it = 100000
        parsed = parameters(inp,matval)
        native = arguments_dict(inp)
        open(joinpath(destination,"parsed.toml"),"w") do io
            TOML.print(io,Dict("parameters"=>parsed,"parser_arguments"=>before,
                               "solver_arguments"=>native))
        end
        data = solver(15.53125,inp,console,matval,log)
        open(joinpath(destination,"raw.toml"),"w") do io
            TOML.print(io,Dict("kind"=>kind,"arm"=>"central","temperature_K"=>15.53125,
                "z"=>data[1],"gap_meV"=>data[2],"parameters_after"=>parameters(inp,matval),
                "arguments_after"=>arguments_dict(inp)))
        end
    finally
        close(log)
    end
end

if abspath(PROGRAM_FILE)==@__FILE__
    destination,spectrum = ARGS
    convergence_worker(destination,spectrum)
end
