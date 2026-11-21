using SHA, Test
package, destination = ARGS
include(joinpath(package, "worker", "cutoff-converted-v1", "worker.jl"))
include(joinpath(@__DIR__, "cached_kernel.jl"))
VERSION == v"1.10.10" || error("Expected Julia 1.10.10")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Thread mismatch")
realpath(pathof(IsoME)) == realpath(joinpath(package, "vendor", "IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a", "src", "IsoME.jl")) || error("Foreign IsoME")
bits(x) = reinterpret(UInt64, x)
vector_hash(x) = bytes2hex(sha256(reinterpret(UInt8, reduce(vcat, x))))

function qualify(inp, matval, destination)
    records, costs = Any[], Any[]
    for temperature in (10., 15.53125, 16.)
        M = ceil(Int, (inp.omega_c / (pi * IsoME.kb * temperature) - 1) / 2)
        frequencies = collect((2 .* (0:M) .+ 1) .* pi .* IsoME.kb .* temperature)
        n = length(frequencies)
        indices = collect(1:n)
        coupling = IsoME.calcLambda(temperature, M, matval[1], matval[2])
        # Warm constructor before measuring its independent build cost.
        ScalarPhononCache(temperature, frequencies, coupling)
        GC.gc()
        build = @timed ScalarPhononCache(temperature, frequencies, coupling)
        cache = build.value
        original_gap = fill(Float64(matval[9]), n)
        shapes = [zeros(n), original_gap, original_gap .* exp.(-frequencies ./ 50),
                  original_gap .* cos.(collect(1:n) ./ 7)]
        original(gap, mu, weight) = IsoME.eliashberg_eqn(temperature, n, frequencies,
            indices, 0, coupling, gap, mu, weight)
        cache_hash = vector_hash([cache.frequencies, vec(cache.minus), vec(cache.plus)])
        for (shape, gap) in enumerate(shapes), weight in (0., .1, .5, 1.), mu in (0., inp.muc_ME, .4)
            reference = original(gap, mu, weight)
            candidate = cached_scalar(cache, gap, mu, weight)
            @test all(x -> all(isfinite, x), reference)
            @test all(x -> all(isfinite, x), candidate)
            @test all(bits(reference[i]) == bits(candidate[i]) for i in 1:2)
            push!(records, Dict("temperature_K"=>temperature, "frequencies"=>n,
                "shape"=>shape, "weight"=>weight, "mu"=>mu,
                "max_absolute_error"=>maximum(maximum(abs.(reference[i] .- candidate[i])) for i in 1:2),
                "reference_sha256"=>vector_hash(reference), "candidate_sha256"=>vector_hash(candidate)))
        end
        @test cache_hash == vector_hash([cache.frequencies, vec(cache.minus), vec(cache.plus)])
        first = cached_scalar(cache, original_gap, inp.muc_ME, 1.)
        first[1][1] = -999.
        second = cached_scalar(cache, original_gap, inp.muc_ME, 1.)
        @test !Base.mightalias(first[1], second[1])
        @test !Base.mightalias(second[1], second[2])
        @test !Base.mightalias(second[1], cache.frequencies)
        @test all(bits(original(original_gap, inp.muc_ME, 1.)[i]) == bits(second[i]) for i in 1:2)
        owned = ScalarPhononCache(temperature, frequencies, coupling)
        saved_frequency, saved_coupling = frequencies[1], coupling[1]
        frequencies[1] = -100.
        coupling[1] = -100.
        @test all(bits(second[i]) == bits(cached_scalar(owned, original_gap, inp.muc_ME, 1.)[i]) for i in 1:2)
        frequencies[1], coupling[1] = saved_frequency, saved_coupling
        changed = copy(coupling)
        changed[1] += .125
        changed_cache = ScalarPhononCache(temperature, frequencies, changed)
        changed_result = cached_scalar(changed_cache, original_gap, inp.muc_ME, 1.)
        changed_reference = IsoME.eliashberg_eqn(temperature, n, frequencies, indices, 0,
                                               changed, original_gap, inp.muc_ME, 1.)
        @test all(bits(changed_result[i]) == bits(changed_reference[i]) for i in 1:2)
        @test vector_hash(changed_result) != vector_hash(second)
        @test_throws DimensionMismatch cached_scalar(cache, zeros(n-1), inp.muc_ME, 1.)
        @test_throws DimensionMismatch ScalarPhononCache(temperature, frequencies, coupling[1:end-1])
        bad = copy(frequencies)
        bad[1] += .1
        @test_throws ArgumentError ScalarPhononCache(temperature, bad, coupling)
        # Both functions have compiled and have passed comparisons before timing.
        original(original_gap, inp.muc_ME, 1.)
        cached_scalar(cache, original_gap, inp.muc_ME, 1.)
        allocation_reference = @allocated original(original_gap, inp.muc_ME, 1.)
        allocation_cached = @allocated cached_scalar(cache, original_gap, inp.muc_ME, 1.)
        timings = Any[]
        for round in 1:5
            for path in (isodd(round) ? ("original", "cached") : ("cached", "original"))
                elapsed = @elapsed for _ in 1:10
                    path == "original" ? original(original_gap, inp.muc_ME, 1.) : cached_scalar(cache, original_gap, inp.muc_ME, 1.)
                end
                push!(timings, Dict("round"=>round, "path"=>path, "calls"=>10, "seconds"=>elapsed))
            end
        end
        push!(costs, Dict("temperature_K"=>temperature, "frequencies"=>n,
            "cache_build_seconds"=>build.time, "cache_build_allocated_bytes"=>build.bytes,
            "cache_retained_array_bytes"=>sizeof(cache.frequencies)+sizeof(cache.minus)+sizeof(cache.plus),
            "reference_allocated_bytes_per_call"=>allocation_reference,
            "cached_allocated_bytes_per_call"=>allocation_cached, "timings"=>timings))
        open(joinpath(destination, "MEASUREMENTS.toml"), "w") do io
            TOML.print(io, Dict("comparisons"=>records, "costs"=>costs,
                "julia"=>string(VERSION), "julia_threads"=>Threads.nthreads(),
                "blas_threads"=>BLAS.get_num_threads(), "blas_configuration"=>string(BLAS.get_config()),
                "mu_ME"=>inp.muc_ME, "cutoff_meV"=>inp.omega_c,
                "all_bitwise_equal"=>true, "completed_contexts"=>length(costs)))
        end
        GC.gc()
    end
    @test length(records) == 144
end

open(joinpath(destination, "parser.log"), "w") do log
    inp = IsoME.checkInput(arguments(a2f_file=joinpath(package,"inputs","nb-a2f-mev.dat"),
        a2f_unit="meV", nheader_a2f=1, nfooter_a2f=0, nsmear=1, ind_smear=1,
        mu=.3, typEl=10000., omega_c=9000., minGap=.01, conv_thr=1e-5,
        N_it=5000, cDOS_flag=1, include_Weep=0, mu_flag=1,
        flag_figure=0, flag_writeSelfEnergy=0, outdir=destination))
    inp, console, matval, _ = IsoME.InputParser(inp, log)
    qualify(inp, matval, destination)
end
