# Root-supervised <=180s qualification, never a nonlinear/material Tc search.
include(joinpath(@__DIR__,"panel.jl"))
using Test
length(ARGS)==1 || error("Usage qualify.jl OUTPUT")
output=ARGS[1];!ispath(output) || error("Output exists");mkdir(output)
save(joinpath(output,"RUNTIME.toml"),runtime("qualification",@__FILE__))
@test interpolate([1.,2.],[3.,5.],.5)==0.
@test interpolate([1.,2.],[3.,5.],2.5)==0.
@test interpolate([1.,2.],[3.,5.],1.5)==4.
@test interpolate([1.,2.],[3.,5.],.5;legacy=true)==2.
@test_throws ErrorException grid(.1,1e8)
@test_throws ErrorException mu_me(.5,20.)
x=[1.,2.,3.];y=copy(x);m=moments(x,y)
@test m["lambda"]==4.
expectedlog=exp(.5*(log(2.)+.5log(3.)));expected2=sqrt(4.5)
@test m["omega_log_meV"]≈expectedlog rtol=1e-14
@test m["omega_2_meV"]≈expected2 rtol=1e-14
mu=.1;lam=4.;f1=(1+(lam/(2.46*(1+3.8mu)))^1.5)^(1/3)
f2=1+(expected2/expectedlog-1)*lam^2/(lam^2+(1.82*(1+6.3mu)*expected2/expectedlog)^2)
ad=f1*f2*expectedlog/1.2*exp(-1.04*(1+lam)/(lam-mu*(1+.62lam)))
@test IsoME.calc_AD_Tc(x,y,mu)[2]≈ad rtol=1e-14
materials=["Al","SOC-Pb","Nb","V3Si"]
for material in materials
    x,y=raw(material)
    @test length(x)==100 && all(diff(x).>0)
    @test count(v->v<0,y)==(material=="SOC-Pb" ? 1 : 0)
    line=split(readlines(joinpath(@__DIR__,RAW[material][1]))[2])
    @test first(x)==parse(Float64,line[1])*13605.662285137
    @test first(y)==parse(Float64,line[2])
    a,b=spectrum(x,y,200)
    @test length(a)==length(b)==200 && minimum(b)>=0
    @test first(a)==first(x) && last(a)==last(x)
    for mu in MUS,factor in (10.,20.)
        @test mu_me(mu,factor)==mu/(1-mu*log(factor))
    end
    directory=joinpath(output,material);mkdir(directory)
    benchmark(material,x,y,directory) # two alternating reps, full-vector bit identity
end
@test top_eigen(Matrix(Diagonal([-10.,.5,2.])))[1]==2.
save(joinpath(output,"QUALIFIED.toml"),Dict("accepted"=>true,"materials"=>materials,
    "whole_julia_seconds"=>(time_ns()-START)/1e9,"scope"=>"No material Tc searches; synthetic arithmetic and full physical grid vectors"))
