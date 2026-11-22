module ScalarCacheTests
using IsoME, Test, LinearAlgebra
bits(x) = reinterpret(UInt64,x)
exact(a,b) = length(a)==length(b) && all(bits(a[i])==bits(b[i]) for i in eachindex(a))
@testset "public keyword and domain" begin
    inp = arguments(a2f_file="unused") # An old keyword-only call is still valid.
    @test inp.cache_scalar_phonons === false
    @test arguments(a2f_file="unused",cache_scalar_phonons=true).cache_scalar_phonons === true
    @test_throws Exception arguments(a2f_file="unused",cache_scalar_phonons="yes")
    @test_throws ArgumentError RealAxisSolver(arguments(a2f_file="unused",cache_scalar_phonons=true))
    matval = ([1.,2.],[.1,.1],Float64[],Float64[],zeros(0,0),1.,1,0,1.)
    for (dos,w,t,sparse) in ((0,0,10.,2.),(1,1,10.,2.),(1,0,1.,2.))
        inp=arguments(a2f_file="unused",cache_scalar_phonons=true,cDOS_flag=dos,
                      include_Weep=w,sparseSamplingTemp=sparse)
        @test_throws ArgumentError IsoME.solve_eliashberg(t,inp,nothing,matval,devnull)
    end
end

@testset "exact generated kernel vectors and ownership" begin
    for t in (2.,10.,15.53125), n in (1,8,32)
        w=collect((2 .* (0:n-1) .+ 1) .* pi .* IsoME.kb .* t)
        coupling=[.8/(1+i^2/10) for i in 0:2n-1]
        cache=IsoME.ScalarPhononCache(t,w,coupling)
        @test sizeof(cache.minus)+sizeof(cache.plus)==16n^2
        for shape in (zeros(n),fill(.1,n),.1 .* cos.(collect(1:n))), mu in (0.,.3), weight in (0.,.1,.5,1.)
            gap=copy(shape)
            for _ in 1:4
                a=IsoME.eliashberg_eqn(t,n,w,collect(1:n),0,coupling,gap,mu,weight)
                b=IsoME.cached_scalar(cache,gap,mu,weight)
                @test exact(a,b)
                gap=a[2]
            end
        end
        saved=IsoME.cached_scalar(cache,fill(.1,n),.3,1.)
        w[1]=-1.;coupling[1]=-1.
        @test exact(saved,IsoME.cached_scalar(cache,fill(.1,n),.3,1.))
        saved[1][1]=-99.
        @test IsoME.cached_scalar(cache,fill(.1,n),.3,1.)[1][1]!=-99.
        @test_throws DimensionMismatch IsoME.cached_scalar(cache,zeros(n+1),.3,1.)
        @test_throws ArgumentError IsoME.ScalarPhononCache(t,w,coupling)
    end
end

function native(t,cache,solver;hot=false)
    inp=arguments(a2f_file="unused",cache_scalar_phonons=cache,omega_c=20.,muc_ME=.1,
        minGap=hot ? 100. : .00001,conv_thr=1e-5,N_it=5000,min_it=15,
        sparseSamplingTemp=2.,flag_figure=0,flag_writeSelfEnergy=0,flag_acon=false)
    console=IsoME.Console()
    # Use the native console schema and initializer, not a fabricated parting line.
    console.cDOS=IsoME.TableSpec(["i_it","Z","gap","error"],[7,12,12,12],[0,4,4,5])
    log=IOBuffer()
    IsoME.printStartMessage(console,inp,log)
    matval=(collect(1.:.5:10.),fill(.06,19),Float64[],Float64[],zeros(0,0),1.,1,0,1.)
    data=solver(t,inp,console,matval,log)
    trace=String(take!(log))
    rows=join([m.match for m in eachmatch(r"(?m)^\s*\|\s*\d+\s*\|.*$",trace)],"\n")
    @test !isempty(rows)
    @test !occursin("Convergence not achieved",trace)
    @test occursin("Convergence achieved",trace)||occursin("gap value already smaller",trace)
    return data,rows
end

@testset "native integration exactness" begin
    for (t,hot) in ((2.,false),(10.,false),(10.,true))
        default=native(t,false,IsoME.solve_eliashberg;hot)
        cached=native(t,true,IsoME.solve_eliashberg;hot)
        @test bits(default[1])==bits(cached[1])
        @test default[2]==cached[2]
    end
end

end
