# Packaging entry point. The qualified native-conversion worker remains unchanged.
include(joinpath(@__DIR__, "worker", "cutoff-converted-v1", "worker.jl"))
using SHA

temperature, destination, spectrum = ARGS
VERSION == v"1.10.10" || error("Expected Julia 1.10.10")
Threads.nthreads() == 1 || error("Expected one Julia thread")
BLAS.get_num_threads() == 1 || error("Expected one BLAS thread")
expected_module = realpath(joinpath(@__DIR__, "vendor", "IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a", "src", "IsoME.jl"))
realpath(pathof(IsoME)) == expected_module || error("Loaded foreign IsoME source")
open(joinpath(destination, "runtime.toml"), "w") do io
    TOML.print(io, Dict("julia"=>string(VERSION), "julia_threads"=>Threads.nthreads(),
        "blas_threads"=>BLAS.get_num_threads(), "isome_path"=>pathof(IsoME),
        "isome_module_sha256"=>bytes2hex(sha256(read(pathof(IsoME)))),
        "blas_configuration"=>string(BLAS.get_config())))
end
converted_worker(parse(Float64, temperature), destination, spectrum)
