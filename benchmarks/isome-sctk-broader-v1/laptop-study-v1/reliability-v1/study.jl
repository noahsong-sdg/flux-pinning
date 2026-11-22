using IsoME, LinearAlgebra, SHA, TOML, Test
BLAS.set_num_threads(1)
const REF = joinpath(@__DIR__, "../current-scalar-v1")
const KB = IsoME.kb
VERSION == v"1.10.10" || error("Unqualified Julia version")
Threads.nthreads() == BLAS.get_num_threads() == 1 || error("Thread count")
realpath(pathof(IsoME)) == realpath(joinpath(REF,"vendor/IsoME/src/IsoME.jl")) || error("Foreign module")

function stability(t, w, coupling, mu)
    n = length(w)
    length(coupling) == 2n || error("Coupling shape")
    z = ones(n)
    k = Matrix{Float64}(undef,n,n)
    for i in 1:n
        z[i] += pi*KB*t/w[i] * sum(coupling[abs(i-j)+1]-coupling[i+j] for j in 1:n)
    end
    all(isfinite,z) && minimum(z)>0 || error("Invalid normal Z")
    for j in 1:n, i in 1:n
        a = coupling[abs(i-j)+1]+coupling[i+j]-2mu
        k[i,j] = pi*KB*t*a/sqrt(z[i]*w[i]*z[j]*w[j])
    end
    all(isfinite,k) || error("Nonfinite stability matrix")
    return k,z
end

function top_eigen(k)
    # Largest algebraic, not largest magnitude. Negative modes are not pairing onset.
    n = size(k,1)
    eig = eigen(Symmetric(k),n:n)
    value, v = only(eig.values), eig.vectors[:,1]
    residual = norm(k*v-value*v)/max(norm(k*v),abs(value)*norm(v),eps())
    isfinite(value) && residual<1e-10 || error("Eigenpair residual")
    return value,residual
end

function qualify(output)
    rows = Any[]
    for n in (8,32), t in (10.,16.), mu in (0.,.3), shape in 1:2
        w = collect((2 .* (0:n-1) .+ 1) .* pi .* KB .* t)
        coupling = [1.3/(1+(2pi*KB*t*m/20)^2) for m in 0:2n-1]
        k,z = stability(t,w,coupling,mu)
        native_z = IsoME.eliashberg_eqn(t,n,w,collect(1:n),0,coupling,zeros(n),mu,1.)[1]
        @test norm(z-native_z)/norm(z)<1e-12
        @test norm(k-k')/norm(k)<1e-12
        jmap = [pi*KB*t*(coupling[abs(i-j)+1]+coupling[i+j]-2mu)/(z[i]*w[j]) for i in 1:n,j in 1:n]
        transform = sqrt.(w./z)
        @test norm(k-jmap.*(transform'./transform))/norm(k)<1e-12
        direction = shape==1 ? [sin(i*.7) for i in 1:n] : [(-1.)^i/(i+.3) for i in 1:n]
        direction ./= maximum(abs,direction)
        errors = Float64[]
        for scale in (1e-2,1e-3,1e-4)
            h = scale*w[1]
            plus = IsoME.eliashberg_eqn(t,n,w,collect(1:n),0,coupling,h*direction,mu,1.)[2]
            minus = IsoME.eliashberg_eqn(t,n,w,collect(1:n),0,coupling,-h*direction,mu,1.)[2]
            push!(errors,norm((plus-minus)/(2h)-jmap*direction)/norm(jmap*direction))
        end
        @test errors[end]<1e-6 && errors[end]<errors[1]
        value,residual = top_eigen(k)
        push!(rows,Dict("n"=>n,"temperature_K"=>t,"mu_ME"=>mu,"shape"=>shape,
                       "derivative_errors"=>errors,"eigenvalue"=>value,"residual"=>residual))
    end
    # An exactly solvable eigenproblem verifies selection and residual accounting.
    v = [1.,2.,3.]; rankone = v*v'
    @test abs(top_eigen(rankone)[1]-dot(v,v))<1e-12
    @test top_eigen(Matrix(Diagonal([-10.,.5,2.])))[1] == 2.
    w = collect((2 .* (0:7) .+ 1) .* pi .* KB .* 10.)
    k,z = stability(10.,w,zeros(16),0.)
    @test iszero(k) && z==ones(8)
    open(joinpath(output,"QUALIFIED.toml"),"w") do io
        TOML.print(io,Dict("accepted"=>true,"derivative_cases"=>rows,
            "scope"=>"finite-dimensional native-map derivative, not material validation"))
    end
end

function parse_nb(output)
    inp = arguments(a2f_file=joinpath(REF,"inputs/nb-a2f-mev.dat"), a2f_unit="meV",
        nheader_a2f=1,nfooter_a2f=0,nsmear=1,ind_smear=1,mu=.3,typEl=10000.,omega_c=9000.,
        cDOS_flag=1,include_Weep=0,mu_flag=1,mixing_beta=NaN,a2f_Nef=NaN,
        flag_figure=0,flag_writeSelfEnergy=0,flag_acon=false,outdir=output)
    open(joinpath(output,"parser.log"),"w") do log
        IsoME.checkInput!(inp)
        _,matval,_ = IsoME.InputParser!(inp,log)
        omega,spectrum = matval[1:2]
        expected=TOML.parsefile(joinpath(REF,"qualification-001/qualify/QUALIFIED.toml"))["parameters"]
        for (array,key) in ((omega,"omega_sha256"),(spectrum,"spectrum_sha256"))
            bytes2hex(sha256(reinterpret(UInt8,collect(array))))==expected[key] || error("Parser drift")
        end
        inp.muc_ME==expected["muc_ME"] || error("Coulomb drift")
        open(joinpath(output,"processed-spectrum.dat"),"w") do io
            for (x,y) in zip(omega,spectrum); println(io,x," ",y); end
        end
        return omega,spectrum
    end
end

function sample(t,omega,spectrum,mu,cutoff,path)
    started=time_ns()
    m=ceil(Int,(cutoff/(pi*KB*t)-1)/2)
    w=collect((2 .* (0:m) .+ 1) .* pi .* KB .* t)
    coupling=IsoME.calcLambda(t,m,omega,spectrum)
    k,z=stability(t,w,coupling,mu)
    value,residual=top_eigen(k)
    result = Dict("temperature_K"=>t,"eigenvalue"=>value,"eigenpair_residual"=>residual,
        "n"=>length(w),"last_frequency_meV"=>last(w),"normal_Z_min"=>minimum(z),
        "wall_seconds"=>(time_ns()-started)/1e9)
    open(path,"w") do io; TOML.print(io,result); end
    abs(value-1)>1e-9 || error("Unresolved eigenvalue near unity")
    return result
end

function search(name,omega,spectrum,mu_bare,cutoff,output)
    mu=mu_bare/(1+mu_bare*log(10000/cutoff))
    muad=mu_bare/(1+mu_bare*log(10000/IsoME.a2fSupportMax(omega,spectrum)))
    low,high=4.,24.
    saved(t,i)=sample(t,omega,spectrum,mu,cutoff,joinpath(output,name*"-point-"*lpad(string(i),2,'0')*".toml"))
    rows=Any[saved(low,0),saved(high,1)]
    rows[1]["eigenvalue"]>1 && rows[2]["eigenvalue"]<1 || error("Endpoints do not bracket instability")
    for index in 2:11
        t=(low+high)/2
        row=saved(t,index);push!(rows,row)
        if row["eigenvalue"]>1; low=t; else; high=t; end
    end
    sorted=sort(rows,by=r->r["temperature_K"])
    monotone=all(sorted[i]["eigenvalue"]>=sorted[i+1]["eigenvalue"] for i in 1:length(sorted)-1)
    monotone || error("Nonmonotone sampled eigenvalues")
    result=Dict("case"=>name,"bracket_K"=>[low,high],"cutoff_meV"=>cutoff,
        "mu_bare"=>mu_bare,"mu_ME"=>mu,"mu_AD"=>muad,"spectrum_points"=>length(omega),
        "Allen_Dynes_K"=>IsoME.calc_AD_Tc(omega,spectrum,muad)[2]/KB,
        "points"=>rows,"sampled_monotone"=>monotone)
    open(joinpath(output,name*".toml"),"w") do io; TOML.print(io,result); end
    GC.gc()
    return result
end

function material(output)
    omega,spectrum=parse_nb(output)
    cases=Any[]
    push!(cases,search("baseline",omega,spectrum,.3,9000.,output))
    for cutoff in (2250.,4500.)
        push!(cases,search("cutoff-"*string(Int(cutoff)),omega,spectrum,.3,cutoff,output))
    end
    for count in (200,400)
        grid=collect(range(first(omega),last(omega),length=count))
        values=IsoME.linear_interpolation(omega,spectrum)(grid)
        push!(cases,search("quadrature-"*string(count),grid,values,.3,9000.,output))
    end
    for mu in (.2,.4)
        push!(cases,search("bare-mu-"*string(mu),omega,spectrum,mu,9000.,output))
    end
    open(joinpath(output,"COMPLETE.toml"),"w") do io
        TOML.print(io,Dict("accepted"=>true,"case_count"=>length(cases)))
    end
end

phase,output=ARGS
open(joinpath(output,"RUNTIME.toml"),"w") do io
    TOML.print(io,Dict("julia"=>string(VERSION),"julia_threads"=>Threads.nthreads(),
        "blas_threads"=>BLAS.get_num_threads(),"module_sha256"=>bytes2hex(sha256(read(pathof(IsoME)))),
        "driver_sha256"=>bytes2hex(sha256(read(@__FILE__)))))
end
phase=="qualify" ? qualify(output) : phase=="material" ? material(output) : error("Unknown phase")
