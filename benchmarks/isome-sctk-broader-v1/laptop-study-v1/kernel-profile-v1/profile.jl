# Exact pinned scalar function, fixed input; no nonlinear solve or modified equations.
using Profile
package, destination = ARGS
include(joinpath(package, "worker", "cutoff-converted-v1", "worker.jl"))
VERSION == v"1.10.10" || error("Expected Julia 1.10.10")
realpath(pathof(IsoME)) == realpath(joinpath(package, "vendor", "IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a", "src", "IsoME.jl")) || error("Foreign source")
function run_profile(inp, matval, destination)
    temperature = 15.53125
    M = ceil(Int, (inp.omega_c / (pi * IsoME.kb * temperature) - 1) / 2)
    frequencies = collect((2 * (0:M) .+ 1) .* pi .* IsoME.kb .* temperature)
    indices = collect(1:M+1)
    coupling = IsoME.calcLambda(temperature, M, matval[1], matval[2])
    initial_gap = ones(length(frequencies)) .* matval[9]
    kernel() = IsoME.eliashberg_eqn(temperature, length(frequencies), frequencies,
        indices, 0, coupling, initial_gap, inp.muc_ME, 1.)
    sample = kernel()  # Compile before measurement.
    allocated = @allocated kernel()
    elapsed = @elapsed for i in 1:50
        kernel()
    end
    Profile.init(n=1000000, delay=.001)
    Profile.clear()
    @profile for i in 1:200
        kernel()
    end
    open(joinpath(destination, "PROFILE.txt"), "w") do stream
        Profile.print(stream; format=:flat, sortedby=:count)
    end
    open(joinpath(destination, "MEASUREMENTS.toml"), "w") do stream
        TOML.print(stream, Dict("temperature_K"=>temperature, "frequencies"=>length(frequencies),
            "sampled_frequencies"=>length(indices), "sparse_sampling"=>false,
            "coulomb_ramp_weight"=>1., "initial_gap_meV"=>matval[9],
            "mu_ME"=>inp.muc_ME, "cutoff_meV"=>inp.omega_c,
            "allocated_bytes_per_call"=>allocated, "timed_calls"=>50,
            "timed_wall_seconds"=>elapsed, "profiled_calls"=>200,
            "julia"=>string(VERSION), "julia_threads"=>Threads.nthreads(),
            "blas_threads"=>BLAS.get_num_threads(), "sample_z_first"=>sample[1][1],
            "sample_gap_first_meV"=>sample[2][1]))
    end
end

open(joinpath(destination, "parser.log"), "w") do log
    inp = IsoME.checkInput(arguments(a2f_file=joinpath(package,"inputs","nb-a2f-mev.dat"),
        a2f_unit="meV", nheader_a2f=1, nfooter_a2f=0, nsmear=1, ind_smear=1,
        mu=.3, typEl=10000., omega_c=9000., minGap=.01, conv_thr=1e-5,
        N_it=5000, cDOS_flag=1, include_Weep=0, mu_flag=1,
        flag_figure=0, flag_writeSelfEnergy=0, outdir=destination))
    inp, console, matval, _ = IsoME.InputParser(inp, log)
    run_profile(inp, matval, destination)
end

