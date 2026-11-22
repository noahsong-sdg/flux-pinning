"""Reconstruct study gates from retained records, without running a solver."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import tomllib

ROOT=Path(__file__).resolve().parent


def runtime(output):
    data=read(Path(output)/"RUNTIME.toml")
    ref=ROOT.parent/"current-scalar-v1"
    expected={"julia":"1.10.10","julia_threads":1,"blas_threads":1,
              "module_sha256":hashlib.sha256((ref/"vendor/IsoME/src/IsoME.jl").read_bytes()).hexdigest(),
              "driver_sha256":hashlib.sha256((ROOT/"study.jl").read_bytes()).hexdigest()}
    if data!=expected: raise ValueError("Runtime/source identity")


def read(path):
    return tomllib.loads(Path(path).read_text())


def qualification(output):
    runtime(output)
    data = read(Path(output)/"QUALIFIED.toml")
    rows = data["derivative_cases"]
    expected = {(n,t,mu,s) for n in (8,32) for t in (10.,16.) for mu in (0.,.3) for s in (1,2)}
    if data.get("accepted") is not True or len(rows) != 16 or {
        (r["n"],r["temperature_K"],r["mu_ME"],r["shape"]) for r in rows} != expected:
        raise ValueError("Missing derivative cases")
    for row in rows:
        errors = row["derivative_errors"]
        if (len(errors) != 3 or not all(math.isfinite(x) and x >= 0 for x in errors)
                or not errors[-1] < min(1e-6, errors[0])
                or not 0 <= row["residual"] < 1e-10):
            raise ValueError("Derivative/eigenpair gate")
    return {"accepted": True, "derivative_cases": len(rows)}


def material(output):
    output = Path(output)
    runtime(output)
    if read(output/"COMPLETE.toml") != {"accepted": True, "case_count": 7}:
        raise ValueError("Incomplete study")
    cases = []
    configs = [("baseline",.3,9000.,100),("cutoff-2250",.3,2250.,100),
               ("cutoff-4500",.3,4500.,100),("quadrature-200",.3,9000.,200),
               ("quadrature-400",.3,9000.,400),("bare-mu-0.2",.2,9000.,100),
               ("bare-mu-0.4",.4,9000.,100)]
    for name,mu,cutoff,count in configs:
        data = read(output/(name+".toml"))
        if (data["mu_bare"],data["cutoff_meV"],data["spectrum_points"]) != (mu,cutoff,count):
            raise ValueError("Case settings")
        if not math.isclose(data["mu_ME"],mu/(1+mu*math.log(10000/cutoff)),rel_tol=1e-14):
            raise ValueError("Coulomb conversion")
        points=data["points"]
        if len(points)!=12: raise ValueError("Point count")
        low,high=4.,24.
        for i,row in enumerate(points):
            if read(output/(name+"-point-"+str(i).zfill(2)+".toml"))!=row:
                raise ValueError("Point evidence join")
            t = low if i==0 else high if i==1 else (low+high)/2
            if row["temperature_K"]!=t: raise ValueError("Bisection order")
            value=row["eigenvalue"]
            if (not math.isfinite(value) or abs(value-1)<=1e-9
                    or not 0<=row["eigenpair_residual"]<1e-10):
                raise ValueError("Unresolved point")
            if i<2:
                if (value>1)!=(i==0): raise ValueError("Endpoint sign")
            elif value>1: low=t
            else: high=t
            n=math.ceil((cutoff/(math.pi*.08617333262*t)-1)/2)+1
            if row["n"]!=n: raise ValueError("Matsubara count")
        ordered=sorted(points,key=lambda r:r["temperature_K"])
        if any(a["eigenvalue"]<b["eigenvalue"] for a,b in zip(ordered,ordered[1:])):
            raise ValueError("Nonmonotone samples")
        if data["bracket_K"]!=[low,high] or high-low!=20/1024:
            raise ValueError("Bracket summary")
        cases.append({k:data[k] for k in ("case","bracket_K","mu_bare","mu_ME","mu_AD",
                                          "cutoff_meV","spectrum_points","Allen_Dynes_K")})
    baseline=cases[0]["bracket_K"]
    midpoint=lambda interval: sum(interval)/2
    overlap=max(baseline[0],15.4375)<=min(baseline[1],15.53125)
    cutoff_change=abs(midpoint(cases[2]["bracket_K"])-midpoint(baseline))
    quadrature_change=abs(midpoint(cases[3]["bracket_K"])-midpoint(cases[4]["bracket_K"]))
    return {"accepted_saved_records": True,"cases":cases,"nonlinear_interval_overlap":overlap,
            "cutoff_midpoint_change_K":cutoff_change,"quadrature_midpoint_change_K":quadrature_change,
            "numerical_control_gate": cutoff_change<=.09375 and quadrature_change<=.09375,
            "scope":"continuous scalar-model instability; sampled monotonicity only"}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("qualify","material"))
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    print(json.dumps(qualification(args.output) if args.phase=="qualify" else material(args.output),indent=2))
