using IsoME, Test, TOML, SHA, LinearAlgebra

arm, output = ARGS
root = @__DIR__
vendor = joinpath(root, arm, "vendor/IsoME")
realpath(pathof(IsoME)) == realpath(joinpath(vendor, "src/IsoME.jl")) || error("Foreign module")
VERSION == v"1.10.10" || error("Julia version")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Thread count")
!isdefined(IsoME, :solve_eliashberg_cached) || error("Generated adapter")
sha(path) = bytes2hex(sha256(read(path)))
testpath = joinpath(vendor, "test/runtests.jl")
read(testpath) == read(joinpath(root, "released-runtests.jl")) || error("Test source")
probe = arguments(a2f_file="")
cache_present = hasproperty(probe, :cache_scalar_phonons)
cache_present == (arm == "patched") || error("Cache field")
cache_present && probe.cache_scalar_phonons !== false && error("Cache default")
function record(name, data)
    path = joinpath(output, name)
    ispath(path) && error("Existing record")
    open(path, "w") do io
        TOML.print(io, data)
    end
end
record("RUNTIME.toml", Dict("pid"=>getpid(), "julia"=>string(VERSION),
    "julia_threads"=>Threads.nthreads(), "blas_threads"=>BLAS.get_num_threads(),
    "module_path"=>realpath(pathof(IsoME)), "module_sha256"=>sha(pathof(IsoME)),
    "driver_sha256"=>sha(@__FILE__), "test_sha256"=>sha(testpath),
    "depots"=>DEPOT_PATH, "cache_field_present"=>cache_present,
    "cache_default_false"=>!cache_present || probe.cache_scalar_phonons === false))
# Include the complete, byte-exact released suite. No AST rewriting or solver wrapping.
suite = include(testpath)
counts = Test.get_test_counts(suite)
collect(counts[1:8]) == [6,0,0,0,0,0,0,0] || error("Released test counts")
record("COMPLETE.toml", Dict("passed"=>true, "test_counts"=>collect(counts[1:8]),
    "module_sha256"=>sha(pathof(IsoME)), "test_sha256"=>sha(testpath)))
