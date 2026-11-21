using Pkg, TOML, LinearAlgebra

started = time_ns()
length(DEPOT_PATH) == 1 || error("More than one depot")
isempty(readdir(only(DEPOT_PATH))) || error("Depot was not empty")
Pkg.instantiate(; allow_autoprecomp=false)
installed = time_ns()
using IsoME
BLAS.set_num_threads(1)
loaded = time_ns()
expected = realpath(joinpath(dirname(Base.active_project()), "../vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/IsoME.jl"))
realpath(pathof(IsoME)) == expected || error("Foreign IsoME source")
VERSION == v"1.10.10" || error("Unexpected Julia")
Threads.nthreads() == 1 || error("Unexpected Julia thread count")
BLAS.get_num_threads() == 1 || error("Unexpected BLAS thread count")
packages = Pkg.dependencies()
missing = [string(id) for (id, info) in packages if info.source === nothing || !isdir(info.source)]
isempty(missing) || error("Missing dependency sources: " * join(missing, ","))
open(ARGS[1], "w") do io
    TOML.print(io, Dict("accepted" => true, "julia" => string(VERSION),
        "module_path" => pathof(IsoME), "depot_path" => DEPOT_PATH,
        "load_path" => LOAD_PATH, "package_count" => length(packages),
        "install_seconds" => (installed-started)/1e9,
        "load_seconds" => (loaded-installed)/1e9,
        "julia_threads" => Threads.nthreads(), "blas_threads" => BLAS.get_num_threads()))
end
