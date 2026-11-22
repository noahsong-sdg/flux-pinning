using IsoME, SHA, TOML, LinearAlgebra, Test
BLAS.set_num_threads(1)
VERSION == v"1.10.10" || error("Runtime version")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Runtime threads")
realpath(pathof(IsoME)) == realpath(joinpath(@__DIR__, "vendor/IsoME/src/IsoME.jl")) || error("Foreign source")
!isdefined(IsoME, :solve_eliashberg_cached) || error("Generated adapter present")
using .IsoME: ScalarPhononCache, cached_scalar
include(joinpath(@__DIR__, "qualify_kernel.jl"))
hash_file(path) = bytes2hex(sha256(read(path)))
hash_vector(x) = bytes2hex(sha256(reinterpret(UInt8, collect(x))))
args_dict(inp) = Dict(string(k) => getproperty(inp, k) for k in propertynames(inp))

function prepare(destination; cache=false)
    spectrum = joinpath(@__DIR__, "inputs/nb-a2f-mev.dat")
    inp = arguments(cache_scalar_phonons=cache, a2f_file=spectrum, a2f_unit="meV", nheader_a2f=1,
        nfooter_a2f=0, nsmear=1, ind_smear=1, mu=.3, typEl=10000., omega_c=9000.,
        minGap=.01, conv_thr=1e-5, N_it=100000, min_it=15, nItFullCoul=10,
        sparseSamplingTemp=2., cDOS_flag=1, include_Weep=0, mu_flag=1,
        mixing_beta=NaN, a2f_Nef=NaN, flag_figure=0, flag_writeSelfEnergy=0,
        flag_acon=false, outdir=destination)
    log = open(joinpath(destination, "trace.log"), "w")
    try
        IsoME.checkInput!(inp)
        console, matval, _ = IsoME.InputParser!(inp, log)
        omega, spectrum_values = matval[1:2]
        parsed = Dict("mu"=>inp.mu, "typEl"=>inp.typEl, "omega_c"=>inp.omega_c,
            "minGap"=>inp.minGap, "conv_thr"=>inp.conv_thr, "N_it"=>inp.N_it,
            "min_it"=>inp.min_it, "nItFullCoul"=>inp.nItFullCoul,
            "sparseSamplingTemp"=>inp.sparseSamplingTemp, "cDOS_flag"=>inp.cDOS_flag,
            "include_Weep"=>inp.include_Weep, "mu_flag"=>inp.mu_flag,
            "mixing_schedule"=>[IsoME.mixing_parameter(inp, i) for i in 1:16],
            "unscaled_spectrum"=>isnan(inp.a2f_Nef), "native_mixing"=>isnan(inp.mixing_beta),
            "spectrum_points"=>length(omega), "lambda"=>2*IsoME.trapz(omega, spectrum_values./omega),
            "BCS_gap_meV"=>matval[9], "muc_ME"=>inp.muc_ME, "muc_AD"=>inp.muc_AD,
            "phonon_reference_meV"=>maximum(omega[spectrum_values .> .01]),
            "omega_sha256"=>hash_vector(omega), "spectrum_sha256"=>hash_vector(spectrum_values),
            "input_sha256"=>hash_file(spectrum))
        open(joinpath(destination, "parsed.toml"), "w") do io
            TOML.print(io, Dict("parameters"=>parsed, "arguments_before"=>args_dict(inp)))
        end
        return inp, console, matval, parsed, log
    catch
        close(log)
        rethrow()
    end
end

function qualified_parser(output)
    records = Any[]
    for i in 1:3
        destination = joinpath(output, "parser-"*string(i)); mkdir(destination)
        inp, _, matval, parsed, log = prepare(destination)
        try
            push!(records, parsed)
            if i == 1
                inp.mu = 99.
                matval[2][1] = -999.
            end
            if i == 3
                qualify(inp, matval, output)
            end
        finally
            close(log)
        end
    end
    @test isequal(records[1], records[2]) && isequal(records[2], records[3])
    open(joinpath(output, "QUALIFIED.toml"), "w") do io
        TOML.print(io, Dict("accepted"=>true, "parameters"=>records[1],
            "parser_requests"=>3, "module_sha256"=>hash_file(pathof(IsoME))))
    end
end

function material(arm, output, qualification)
    arm in ("original", "cached") || error("Unknown arm")
    expected = TOML.parsefile(joinpath(qualification, "QUALIFIED.toml"))["parameters"]
    low, high = 4., 16.
    for index in 0:8
        t = index == 0 ? low : index == 1 ? high : (low+high)/2
        destination = joinpath(output, "point-"*lpad(string(index),2,'0')); mkdir(destination)
        marker = joinpath(destination, "started.toml")
        open(marker*".tmp", "w") do io
            TOML.print(io, Dict("sequence"=>index+1, "temperature_K"=>t))
        end
        mv(marker*".tmp", marker)
        readline(stdin) == "GO "*string(index+1) || error("Missing point admission")
        inp, console, matval, parsed, log = prepare(destination; cache=arm == "cached")
        try
            isequal(parsed, expected) || error("Parsed context changed")
            before = args_dict(inp)
            data = IsoME.solve_eliashberg(t, inp, console, matval, log)
            isequal(before, args_dict(inp)) || error("Solver argument mutation")
            isfinite(data[1]) || error("Nonfinite Z")
            flush(log)
            trace = read(joinpath(destination,"trace.log"), String)
            any(occursin(word, lowercase(trace)) for word in ("warning", "self energy became nan", "convergence not achieved within")) && error("Invalid termination")
            converged = count("Convergence achieved for T =", trace)
            hot = count("gap value already smaller than", trace)
            converged + hot == 1 || error("Missing or ambiguous termination")
            hot == 1 ? isnan(data[2]) || error("Hot sentinel") : isfinite(data[2]) || error("Converged gap")
            cold = hot == 0 && data[2] >= inp.minGap
            index == 0 && !cold && error("Low endpoint not cold")
            index == 1 && cold && error("High endpoint not hot")
            if index >= 2
                if cold; low=t; else; high=t; end
            end
            open(joinpath(destination, "raw.toml"), "w") do io
                TOML.print(io, Dict("sequence"=>index+1, "temperature_K"=>t, "cold"=>cold,
                    "z"=>data[1], "gap_meV"=>data[2], "z_bits"=>string(reinterpret(UInt64,data[1])),
                    "gap_bits"=>string(reinterpret(UInt64,data[2])), "arguments_after"=>args_dict(inp)))
            end
        finally
            close(log)
        end
        GC.gc()
    end
    open(joinpath(output, "BRACKET.toml"), "w") do io
        TOML.print(io, Dict("bracket_K"=>[low,high], "arm"=>arm, "accepted"=>true))
    end
end

phase, output = ARGS[1:2]
write(joinpath(output, "SOLVER_SOURCE.jl"), read(joinpath(@__DIR__, "vendor/IsoME/src/TcSearch.jl"), String))
open(joinpath(output, "RUNTIME.toml"), "w") do io
    TOML.print(io, Dict("julia"=>string(VERSION), "julia_threads"=>Threads.nthreads(),
        "blas_threads"=>BLAS.get_num_threads(), "blas_configuration"=>string(BLAS.get_config()),
        "module_sha256"=>hash_file(pathof(IsoME)), "entrypoint_sha256"=>hash_file(@__FILE__),
        "pid"=>getpid(), "depots"=>DEPOT_PATH, "module_path"=>realpath(pathof(IsoME)),
        "generated_adapter_present"=>isdefined(IsoME, :solve_eliashberg_cached)))
end
phase == "qualify" ? qualified_parser(output) : material(phase, output, ARGS[3])
