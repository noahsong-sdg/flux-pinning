using IsoME, Test, LinearAlgebra, SHA, TOML
BLAS.set_num_threads(1)
const ROOT = @__DIR__
@test realpath(pathof(IsoME)) == realpath(joinpath(ROOT,"vendor/IsoME/src/IsoME.jl"))
@test VERSION == v"1.10.10"
@test Threads.nthreads() == BLAS.get_num_threads() == 1
const BASE = joinpath(ROOT,"../../current-scalar-v1/vendor/IsoME/src/TcSearch.jl")
original = join(split(read(BASE,String),'\n';keepempty=true)[23:355],"\n")*"\n"
original = replace(original,"function solve_eliashberg("=>"function original_solve_eliashberg("; count=1)
Base.include_string(IsoME,original,"pinned_original_solver.jl")
include(joinpath(ROOT,"vendor/IsoME/test/scalar_cache_cold.jl"))
@testset "cold default versus pinned original" begin
    for t in (2.,3.)
        a=ScalarCacheColdTests.cold_native(t,false,IsoME.original_solve_eliashberg)
        b=ScalarCacheColdTests.cold_native(t,false,IsoME.solve_eliashberg)
        @test ScalarCacheColdTests.bits(a[1])==ScalarCacheColdTests.bits(b[1])
        @test a[2]==b[2]
    end
end
println("COLD_TESTS_PASSED")
