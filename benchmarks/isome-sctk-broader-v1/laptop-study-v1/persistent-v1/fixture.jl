# No Eliashberg kernel or nonlinear solver is called by this reset fixture.
include(joinpath(@__DIR__, "server.jl"))
function corrupting_fixture(t, inp, console, matval, log)
    point = inp.outdir
    observed = parameters(inp, matval)
    open(joinpath(point, "fresh.toml"), "w") do io
        TOML.print(io, Dict("temperature_K"=>t, "parameters"=>observed,
            "first_frequency"=>matval[1][1], "first_coupling"=>matval[2][1],
            "worker_pid"=>getpid(), "console_had_poison"=>haskey(console, "poison")))
    end
    inp.mu = -123.
    inp.N_it = 1
    matval[2][1] = -999.
    console["poison"] = true
    Float64[1., .1]
end
serve(corrupting_fixture, "fixture")
