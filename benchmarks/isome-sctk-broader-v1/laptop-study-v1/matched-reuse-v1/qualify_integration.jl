using SHA, Test
package, destination = ARGS
include(joinpath(package, "worker", "cutoff-converted-v1", "worker.jl"))
Base.include(IsoME, joinpath(package, "variant", "load_solver.jl"))
VERSION == v"1.10.10" || error("Wrong Julia")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Wrong threads")
realpath(pathof(IsoME)) == realpath(joinpath(package,"vendor","IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a","src","IsoME.jl")) || error("Foreign IsoME")
write(joinpath(destination, "generated_solver.jl"), IsoME.cached_solver_source)
function qualify(inp, matval, destination)
    t = 4.
    M = ceil(Int, (inp.omega_c / (pi * IsoME.kb * t) - 1) / 2)
    w = collect((2 .* (0:M) .+ 1) .* pi .* IsoME.kb .* t)
    n = length(w)
    indices = collect(1:n)
    coupling = IsoME.calcLambda(t, M, matval[1], matval[2])
    cache = IsoME.ScalarPhononCache(t, w, coupling)
    gap = fill(Float64(matval[9]), n)
    shapes = [zeros(n), gap, gap .* exp.(-w ./ 50), gap .* cos.(collect(1:n) ./ 7)]
    records = Any[]
    for (shape, delta) in enumerate(shapes), weight in (0., .1, .5, 1.), mu in (0., inp.muc_ME, .4)
        reference = IsoME.eliashberg_eqn(t, n, w, indices, 0, coupling, delta, mu, weight)
        candidate = IsoME.cached_scalar(cache, delta, mu, weight)
        @test all(x -> all(isfinite, x), reference)
        @test all(x -> all(isfinite, x), candidate)
        @test all(reinterpret(UInt64, reference[i]) == reinterpret(UInt64, candidate[i]) for i in 1:2)
        digest(x) = bytes2hex(sha256(reinterpret(UInt8, reduce(vcat, x))))
        push!(records, Dict("shape"=>shape, "weight"=>weight, "mu"=>mu,
            "reference_sha256"=>digest(reference), "candidate_sha256"=>digest(candidate)))
    end
    open(joinpath(destination,"QUALIFICATION.toml"),"w") do io
        TOML.print(io, Dict("temperature_K"=>t,"frequencies"=>n,"comparisons"=>records,
            "julia"=>string(VERSION),"julia_threads"=>Threads.nthreads(),"blas_threads"=>BLAS.get_num_threads(),
            "cache_retained_array_bytes"=>sizeof(cache.frequencies)+sizeof(cache.minus)+sizeof(cache.plus),
            "generated_solver_sha256"=>bytes2hex(sha256(IsoME.cached_solver_source)),
            "mu_ME"=>inp.muc_ME,"cutoff_meV"=>inp.omega_c,"all_bitwise_equal"=>true))
    end
end
open(joinpath(destination,"parser.log"),"w") do log
    inp = IsoME.checkInput(arguments(a2f_file=joinpath(package,"inputs","nb-a2f-mev.dat"),
        a2f_unit="meV",nheader_a2f=1,nfooter_a2f=0,nsmear=1,ind_smear=1,
        mu=.3,typEl=10000.,omega_c=9000.,minGap=.01,conv_thr=1e-5,N_it=5000,
        cDOS_flag=1,include_Weep=0,mu_flag=1,flag_figure=0,flag_writeSelfEnergy=0,outdir=destination))
    inp,console,matval,_ = IsoME.InputParser(inp,log)
    qualify(inp,matval,destination)
end
