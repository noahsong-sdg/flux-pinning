# Loaded inside IsoME. This adds a separately named solver; it does not replace one.
include(joinpath(@__DIR__, "cached_kernel.jl"))
source_path = joinpath(@__DIR__, "..", "vendor", "IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a", "src", "TcSearch.jl")
source = read(source_path, String)
expected_sha = "207d067fd8f1b675bf0487a18f8aea9613fa6fcf9be310f6759b9574c0f1b3f0"
bytes2hex(Main.SHA.sha256(source)) == expected_sha || error("Changed nonlinear source")
body = join(split(source, '\n'; keepempty=true)[24:336], "\n") * "\n"
function replace_once(text, old, new)
    count(old, text) == 1 || error("Unexpected source anchor")
    replace(text, old => new; count=1)
end
body = replace_once(body, "function solve_eliashberg(", "function solve_eliashberg_cached(")
anchor = "    lambdai = calcLambda(itemp, M, a2f_omega_fine, a2f_fine)"
body = replace_once(body, anchor, anchor * "\n    cDOS_flag == 1 && include_Weep == 0 && sparse_sampling_flag == 0 || error(\"Unqualified cached model\")\n    phonon_cache = ScalarPhononCache(Float64(itemp), wsi, lambdai)")
body = replace_once(body,
    "new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, deltaip, muc_ME, wgCoulomb)",
    "new_data = cached_scalar(phonon_cache, deltaip, muc_ME, wgCoulomb)")
Base.include_string(@__MODULE__, body, "qualified_cached_solve_eliashberg.jl")
# The entry point retains this literal generated source before the timed solve.
const cached_solver_source = body
