# Loaded inside IsoME. Preserve the original solver and add a separate method name.
include(joinpath(@__DIR__, "cached_kernel.jl"))
source_path = joinpath(@__DIR__, "vendor", "IsoME", "src", "TcSearch.jl")
source = read(source_path, String)
bytes2hex(Main.SHA.sha256(source)) == "0289c2a8ae392455eb7e3a759773acc3e7bc79fc72be98954b3601dfc4e371d7" || error("Changed current nonlinear source")
body = join(split(source, '\n'; keepempty=true)[23:355], "\n") * "\n"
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
Base.include_string(@__MODULE__, body, "qualified_current_cached_solver.jl")
const cached_solver_source = body
