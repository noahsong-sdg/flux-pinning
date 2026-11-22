module ScalarCacheColdTests
using IsoME, Test
bits(x) = reinterpret(UInt64,x)
function cold_native(t,cache,solver;hot=false)
    inp=arguments(a2f_file="unused",cache_scalar_phonons=cache,omega_c=20.,muc_ME=.1,
        minGap=hot ? 100. : .00001,conv_thr=1e-5,N_it=5000,min_it=15,
        sparseSamplingTemp=2.,flag_figure=0,flag_writeSelfEnergy=0,flag_acon=false)
    console=IsoME.Console()
    # Use the native console schema and initializer, not a fabricated parting line.
    console.cDOS=IsoME.TableSpec(["i_it","Z","gap","error"],[7,12,12,12],[0,4,4,5])
    log=IOBuffer()
    IsoME.printStartMessage(console,inp,log)
    matval=(collect(1.:.5:10.),fill(.5,19),Float64[],Float64[],zeros(0,0),1.,1,0,1.)
    data=solver(t,inp,console,matval,log)
    trace=String(take!(log))
    rows=join([m.match for m in eachmatch(r"(?m)^\s*\|\s*\d+\s*\|.*$",trace)],"\n")
    @test !isempty(rows)
    @test !occursin("Convergence not achieved",trace)
    @test occursin("Convergence achieved",trace)
    @test !occursin("gap value already smaller",trace)
    @test isfinite(data[2]) && data[2] > inp.minGap
    return data,rows
end


@testset "generated cold native exactness" begin
    for t in (2.,3.)
        default=cold_native(t,false,IsoME.solve_eliashberg)
        cached=cold_native(t,true,IsoME.solve_eliashberg)
        @test bits(default[1])==bits(cached[1])
        @test default[2]==cached[2]
    end
end
end
