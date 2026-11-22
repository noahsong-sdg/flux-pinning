# Offline synthetic qualification candidate; root must approve before running Julia.
include(joinpath(@__DIR__,"panel.jl"))
using Test
@test interpolate([1.,2.],[3.,5.],.5)==0.
@test interpolate([1.,2.],[3.,5.],2.5)==0.
@test interpolate([1.,2.],[3.,5.],1.5)==4.
@test interpolate([1.,2.],[3.,5.],.5;legacy=true)==2.
@test_throws ErrorException grid(.1,1e8)
for (material,(_,digest,bytes)) in RAW
    x,y=raw(material)
    @test length(x)==100 && all(diff(x).>0)
    @test count(v->v<0,y)==(material=="SOC-Pb" ? 1 : 0)
    a,b=spectrum(x,y,200)
    @test length(a)==length(b)==200 && minimum(b)>=0
    @test first(a)==first(x) && last(a)==last(x)
    @test isfinite(IsoME.calc_AD_Tc(a,b,.1)[2])
end
for mu in MUS,factor in (10.,20.)
    @test 1-mu*log(factor)>0
end
n=8;t=10.;w=collect((2 .* (0:n-1) .+ 1) .* pi .* KB .* t)
coupling=[1.3/(1+(2pi*KB*t*m/20)^2) for m in 0:2n-1]
gap=[.05first(w)*sin(.7i)/(i+1) for i in 1:n]
a=IsoME.eliashberg_eqn(t,n,w,collect(1:n),0,coupling,gap,.1,1.)
b=cached_scalar(ScalarPhononCache(t,w,coupling),gap,.1,1.)
@test all(isequal(reinterpret(UInt64,a[k]),reinterpret(UInt64,b[k])) for k in 1:2)
@test top_eigen(Matrix(Diagonal([-10.,.5,2.])))[1]==2.
