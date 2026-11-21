using IsoME, TOML, LinearAlgebra
BLAS.set_num_threads(1)

function parameters(inp, matval)
    omega, spectrum = matval[1:2]
    values = Dict{String,Any}(string(k) => getproperty(inp, k) for k in
        (:mu, :omega_c, :minGap, :conv_thr, :typEl, :N_it, :cDOS_flag,
         :include_Weep, :mu_flag, :muc_ME, :muc_AD))
    merge!(values, Dict("BCS_gap_meV"=>matval[9], "spectrum_points"=>length(omega),
        "phonon_reference_meV"=>maximum(omega[spectrum .> .01]),
        "lambda"=>2*IsoME.trapz(omega, spectrum ./ omega),
        "zero_extrapolation"=>all(spectrum[omega .< parse(Float64,split(readlines(inp.a2f_file)[2])[1])] .== 0),
        "julia"=>string(VERSION), "threads"=>Threads.nthreads(),
        "blas_threads"=>BLAS.get_num_threads()))
end

function prepare(arm, destination, spectrum, reference, log)
    arm in ("central", "low_mu", "high_mu", "threshold", "tolerance", "cutoff") || error("Unknown arm")
    kwargs = Dict{Symbol,Any}(:a2f_file=>spectrum, :a2f_unit=>"meV", :nheader_a2f=>1,
        :nfooter_a2f=>0, :nsmear=>1, :ind_smear=>1, :mu=>arm=="low_mu" ? .2 : arm=="high_mu" ? .4 : .3,
        :typEl=>10000., :omega_c=>arm=="cutoff" ? 9000. : 7000.,
        :minGap=>arm=="threshold" ? .0021286 : .01, :conv_thr=>arm=="tolerance" ? 1e-6 : 1e-5,
        :N_it=>5000, :cDOS_flag=>1, :include_Weep=>0, :mu_flag=>1,
        :flag_figure=>0, :flag_writeSelfEnergy=>0, :outdir=>destination)
    if arm=="cutoff"
        central = TOML.parsefile(reference)
        kwargs[:muc_ME], kwargs[:muc_AD] = central["muc_ME"], central["muc_AD"]
    end
    inp = IsoME.checkInput(arguments(;kwargs...))
    inp, console, matval, _ = IsoME.InputParser(inp, log)
    return inp, console, matval
end

function worker(mode, arm, temperature, destination, spectrum, reference;
                solver=IsoME.solve_eliashberg, kind="physics")
    mode in ("preflight", "point") || error("Unknown worker mode")
    ispath(joinpath(destination,"trace.log")) && error("Trace already exists")
    log = open(joinpath(destination, "trace.log"), "w")
    try
        inp, console, matval = prepare(arm, destination, spectrum, reference, log)
        parsed = parameters(inp, matval)
        open(joinpath(destination,"parsed.toml"),"w") do io
            TOML.print(io, parsed)
        end
        mode=="preflight" && return parsed
        data = solver(temperature, inp, console, matval, log)
        raw = Dict("kind"=>kind, "arm"=>arm, "temperature_K"=>temperature,
                   "z"=>data[1], "gap_meV"=>data[2], "parameters_after"=>parameters(inp,matval))
        open(joinpath(destination,"raw.toml"),"w") do io
            TOML.print(io,raw)
        end
        return raw
    finally
        close(log)
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    mode, arm, t, destination, spectrum, reference = ARGS
    worker(mode, arm, parse(Float64,t), destination, spectrum, reference)
end
