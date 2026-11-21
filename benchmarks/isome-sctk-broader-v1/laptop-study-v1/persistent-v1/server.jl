# One process; each converted_worker call owns fresh parser and solve state.
using SHA, Base64
const PACKAGE, DESTINATION = ARGS
include(joinpath(PACKAGE, "worker", "cutoff-converted-v1", "worker.jl"))
Base.include(IsoME, joinpath(PACKAGE, "variant", "load_solver.jl"))
VERSION == v"1.10.10" || error("Wrong Julia version")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Wrong thread count")
const MODULE_PATH = realpath(joinpath(PACKAGE, "vendor", "IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a", "src", "IsoME.jl"))
realpath(pathof(IsoME)) == MODULE_PATH || error("Foreign IsoME source")

function atomic_toml(path, data)
    ispath(path) && error("Marker already exists")
    ispath(path * ".tmp") && error("Partial marker already exists")
    open(path * ".tmp", "w") do io
        TOML.print(io, data)
    end
    mv(path * ".tmp", path)
end

function runtime_record(kind, sequence)
    Dict("julia"=>string(VERSION), "julia_threads"=>Threads.nthreads(),
        "blas_threads"=>BLAS.get_num_threads(), "blas_configuration"=>string(BLAS.get_config()),
        "isome_path"=>MODULE_PATH, "isome_module_sha256"=>bytes2hex(sha256(read(MODULE_PATH))),
        "algorithm_variant"=>"exact-scalar-reuse-v1", "execution_kind"=>kind,
        "worker_pid"=>getpid(), "sequence"=>sequence,
        "server_path"=>realpath(@__FILE__), "entrypoint_path"=>realpath(PROGRAM_FILE),
        "entrypoint_sha256"=>bytes2hex(sha256(read(PROGRAM_FILE))),
        "server_sha256"=>bytes2hex(sha256(read(joinpath(@__DIR__, "server.jl")))),
        "cache_sha256"=>bytes2hex(sha256(read(joinpath(PACKAGE, "variant", "cached_kernel.jl")))),
        "loader_sha256"=>bytes2hex(sha256(read(joinpath(PACKAGE, "variant", "load_solver.jl")))),
        "generated_solver_sha256"=>bytes2hex(sha256(IsoME.cached_solver_source)))
end

function serve(solver, kind)
    atomic_toml(joinpath(DESTINATION, "ready.toml"), runtime_record(kind, 0))
    for (sequence, line) in enumerate(eachline(stdin))
        sequence <= 9 || error("Too many requests")
        request = TOML.parse(String(base64decode(line)))
        request["sequence"] == sequence || error("Request sequence mismatch")
        point = joinpath(DESTINATION, "point-" * lpad(string(sequence-1), 2, '0'))
        request["destination"] == point || error("Wrong destination")
        request["spectrum"] == joinpath(PACKAGE, "inputs", "nb-a2f-mev.dat") || error("Foreign spectrum")
        isfile(joinpath(point, "request.toml")) || error("Missing request record")
        TOML.parsefile(joinpath(point, "request.toml")) == request || error("Request record mismatch")
        ispath(joinpath(point, "runtime.toml")) && error("Runtime record already exists")
        open(joinpath(point, "runtime.toml"), "w") do io
            TOML.print(io, runtime_record(kind, sequence))
        end
        write(joinpath(point, "generated_solver.jl"), IsoME.cached_solver_source)
        converted_worker(request["temperature_K"], point, request["spectrum"]; solver=solver, kind=kind)
        GC.gc() # Release unreachable point arrays; collection is part of measured cost.
        atomic_toml(joinpath(point, "complete.toml"), Dict("sequence"=>sequence,
            "temperature_K"=>request["temperature_K"], "destination"=>point, "worker_pid"=>getpid(),
            "request_sha256"=>bytes2hex(sha256(read(joinpath(point, "request.toml"))))))
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    serve(IsoME.solve_eliashberg_cached, "physics")
end
