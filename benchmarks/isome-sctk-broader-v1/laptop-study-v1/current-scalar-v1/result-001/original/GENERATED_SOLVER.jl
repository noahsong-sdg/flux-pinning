function solve_eliashberg_cached(itemp, inp, console, matval, log_file)
    # destruct inputs
    (a2f_omega_fine, a2f_fine, dos_en, dos, Weep, dosef, idx_ef, ndos, BCS_gap) = matval
    (; cDOS_flag, include_Weep, omega_c, nItFullCoul, muc_ME, mu_flag, outdir, sparseSamplingTemp, flag_acon, min_it) = inp

    # active output table (mode 0 populates cDOS or vDOS by cDOS_flag)
    table = cDOS_flag == 1 ? console.cDOS : console.vDOS

    ### Matsubara frequencies ###
    beta = 1 / (kb * itemp)
    M = ceil(Int, (omega_c / (pi * kb * itemp) - 1) / 2)
    wsi = collect((2 * (0:M) .+ 1) .* π .* kb .* itemp)
    nsiw = size(wsi, 1)

    ### sparse sampling
    if itemp < sparseSamplingTemp    
        sparse_sampling_flag = 1
        ind_mat_freq = initSparseSampling(beta, omega_c, M)       

        # write to console
        printTextCentered("T = "*string(itemp)*" K ", console.partingLine, file = log_file, bold = true)
        printstyled("\n - Number of Matsubara Frequencies = ", length(ind_mat_freq), " / ", nsiw)
        println("\n")

        # write to log file
        printstyled(log_file, "\n - Number of Matsubara Frequencies = ", length(ind_mat_freq), " / ", nsiw)
        println(log_file, "\n")
    else
        sparse_sampling_flag = 0
        ind_mat_freq = collect(1:M+1)

        # write to console
        printTextCentered("T = "*string(itemp)*" K ", console.partingLine, file = log_file, bold = true)
        printstyled("\n - Number of Matsubara Frequencies = ", nsiw)
        println("\n")

        # write to log file
        printstyled(log_file, "\n - Number of Matsubara Frequencies = ", nsiw)
        println(log_file, "\n")
    end


    ### calc electron-phonon coupling ###
    lambdai = calcLambda(itemp, M, a2f_omega_fine, a2f_fine)
    cDOS_flag == 1 && include_Weep == 0 && sparse_sampling_flag == 0 || error("Unqualified cached model")
    phonon_cache = ScalarPhononCache(Float64(itemp), wsi, lambdai)


    ##### Initialize variables #####
    # the mode branches below are exhaustive in these two flags; checkInput! rejects
    # anything else, so this only triggers if `inp` was modified afterwards
    cDOS_flag ∈ (0, 1) || error("Invalid cDOS_flag value. Use 0 for a variable density of states (vDOS) or 1 for a constant density of states (cDOS).")
    include_Weep ∈ (0, 1) || error("Invalid include_Weep value. Use 0 for the μ approximation or 1 for the W(ε, ε′) interaction.")

    # χ(iω_n) and μ exist in vDOS only, φ_ph/φ_c only with W. Initialized for every mode
    # so that each variable is defined on every path - the mode is tested again further
    # down and the compiler can not correlate those tests with the branches below
    shifti = zeros(nsiw)
    fermi_level = 0.0
    phici = Float64[]
    phiphi = Float64[]

    if include_Weep == 1
        if cDOS_flag == 0
            ### Initialize
            deltai = ones(nsiw) .* BCS_gap
            znormi = ones(nsiw)
            phici = -ones(ndos).*0.1
            phiphi = ones(nsiw) .* maximum([BCS_gap, 2*phici[1]])

            ### Print to console & log file
            initValues = [0 phici[idx_ef] phiphi[1] znormi[1] shifti[1] -fermi_level deltai[1] nothing]
            printTableHeader(table, initValues, log_file)

        else
            ### Initialize
            deltai = ones(nsiw) .* BCS_gap
            znormi = ones(nsiw)
            phici = -ones(ndos).*0.1
            phiphi = ones(nsiw) .* maximum([BCS_gap, 2*phici[1]])

            ### Print to console & log file
            initValues = [0 phici[idx_ef] phiphi[1] znormi[1] deltai[1] nothing]
            printTableHeader(table, initValues, log_file)

        end

    else

        if cDOS_flag == 0
            ### Initialize
            deltai = ones(nsiw) .* BCS_gap
            znormi = ones(nsiw)

            ### Print to console & log file
            initValues = [0 znormi[1] shifti[1] -fermi_level deltai[1] nothing]
            printTableHeader(table, initValues, log_file)

        else
            ### Initialize
            deltai = ones(nsiw) .* BCS_gap
            znormi = ones(nsiw)

            ### Print to console & log file
            initValues = [0 znormi[1] deltai[1] nothing]
            printTableHeader(table, initValues, log_file)

        end

    end




    ##### Start iterations #####
    err_delta = 0
    # declared here so that the `return data` after the loop is reachable for the compiler.
    # Assigned in every iteration below; if it were local to the loop, solve_eliashberg
    # would return Union{Nothing, Vector{Float64}} and every data[...] in findTc would be
    # a possible MethodError on Nothing
    data = Float64[]
    for i_it in 1:inp.N_it
        # previous iteration. No copies and no branching: the components are only ever
        # rebound below, never written into, and the ones a mode does not use keep their
        # initial value
        deltaip = deltai
        znormip = znormi
        shiftip = shifti
        phiphip = phiphi
        phicip  = phici


        # mixing beta
        beta_mix = mixing_parameter(inp, i_it)

        # weight coulomb interaction
        wgCoulomb = minimum([1, i_it / nItFullCoul])

        if include_Weep == 1
            ### Variable DoS ###
            if cDOS_flag == 0
                ### mu update 
                if mu_flag == 1 && i_it > 1
                    fermi_level = update_mu_own(itemp, wsi, dos_en, dos, znormip, phiphip, phicip, shiftip, fermi_level, outdir, testMode = inp.testMode)
                end

                new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, dosef, ndos, dos_en, dos, Weep, znormip, phiphip, phicip, shiftip, wgCoulomb, fermi_level)
                shifti = (1.0 - beta_mix) .* shiftip .+ beta_mix .* new_data[4]

                ### Constant DoS ###
            else
                new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, ndos, dos_en, dos, Weep, znormip, phiphip, phicip, idx_ef, wgCoulomb)
            end

            # linear mixing
            znormi = (1.0 - beta_mix) .* znormip .+ beta_mix .* new_data[1]
            phiphi = (1.0 - beta_mix) .* phiphip .+ beta_mix .* new_data[2]
            phici  = (1.0 - beta_mix) .* phicip  .+ beta_mix .* new_data[3]
            deltai = (phiphi .+ phici[idx_ef]) ./ znormi

            rel_delta = sum(abs.(deltai .- deltaip))
            abs_delta = sum(abs.(deltai))
            err_delta = rel_delta / abs_delta


            ### Console Output ###
            if cDOS_flag == 0
                # Console output
                outputVec = [i_it, phici[idx_ef], phiphi[1], znormi[1], shifti[1], -fermi_level, deltai[1], err_delta]

                # data for return
                data = [znormi[1], deltai[1], shifti[1], -fermi_level]

            else
                # Console output
                outputVec = [i_it, phici[idx_ef], phiphi[1], znormi[1], deltai[1], err_delta]

                # data for return
                data = [znormi[1], deltai[1]]

            end # cDOS_flag


        ##### No Weep #####
        else

            if cDOS_flag == 0
                ### mu update
                if mu_flag == 1 && i_it > 1
                    fermi_level = update_mu_own(itemp, wsi, dos_en, dos, znormip, znormip .* deltaip, Float64[], shiftip, fermi_level, outdir, testMode = inp.testMode)
                end

                new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, dos_en, dos, dosef, znormip, deltaip, shiftip, muc_ME, fermi_level, wgCoulomb)
                shifti = (1.0 - beta_mix) .* shiftip .+ beta_mix .* new_data[3]

            else
                new_data = cached_scalar(phonon_cache, deltaip, muc_ME, wgCoulomb)
            end

            znormi = (1.0 - beta_mix) .* znormip .+ beta_mix .* new_data[1]
            deltai = (1.0 - beta_mix) .* deltaip .+ beta_mix .* new_data[2]

            rel_delta = sum(abs.(deltai - deltaip))
            abs_delta = sum(abs.(deltai))
            err_delta = rel_delta / abs_delta


            ### Console Output ###
            if cDOS_flag == 0
                # Console output
                outputVec = [i_it, znormi[1], shifti[1], -fermi_level, deltai[1], err_delta]

                # data for return
                data = [znormi[1], deltai[1], shifti[1], -fermi_level]

            else
                # Console output
                outputVec = [i_it, znormi[1], deltai[1], err_delta]

                # data for return
                data = [znormi[1], deltai[1]]

            end # cDOS_flag

        end # include_Weep


        ##### Print to console #####
        nan_state = any(isnan, outputVec)    # checked before formatTableRow overwrites outputVec
        outputVec, strConsole, format = formatTableRow(outputVec, table.width, table.precision)
        printTableRow(stdout, outputVec, strConsole, format)

        ### print to log file ###
        printTableRow(log_file, outputVec, strConsole, format)


        ##### check convergence & termination criterion #####
        # both solvers honour min_it; the Coulomb ramp still has to have finished
        if err_delta < inp.conv_thr && i_it > maximum([min_it, inp.nItFullCoul+1])
            println(replace(table.Hline, "." => " "))
            printstyled("\nConvergence achieved for T = " * string(itemp) * " K\n"; bold=false)

            println(log_file, replace(table.Hline, "." => " "))
            printstyled(log_file, "\nConvergence achieved for T = " * string(itemp) * " K\n"; bold=false)

            # save + plot Z, Delta, chi, phi (.dat + .png)
            if inp.flag_writeSelfEnergy == 1
                try
                    if include_Weep == 1
                        if inp.cDOS_flag == 0
                            saveSelfEnergy_matsubara(itemp, inp, wsi, deltai, znormi, fermi_level, epsilon=dos_en, chi=shifti, phiph=phiphi, phic=phici)
                        elseif inp.cDOS_flag == 1
                            saveSelfEnergy_matsubara(itemp, inp, wsi, deltai, znormi, fermi_level, epsilon=dos_en, phiph=phiphi, phic=phici)
                        end
                    elseif inp.include_Weep == 0
                        if inp.cDOS_flag == 0
                            saveSelfEnergy_matsubara(itemp, inp, wsi, deltai, znormi, fermi_level, chi=shifti)
                        elseif inp.cDOS_flag == 1
                            saveSelfEnergy_matsubara(itemp, inp, wsi, deltai, znormi, fermi_level)
                        end
                    end
                catch ex
                    ex isa InterruptException && rethrow(ex)

                    # crash file
                    writeToCrashFile(inp)

                    # console / log file
                    printWarning("Error while saving self energy components.", log_file, ex=ex)
                end
            end

            ### Analytic Continuation ###
            if flag_acon
                try
                    if cDOS_flag == 0
                        acon(inp, itemp, wsi, nsiw, deltai, znormi, log_file, shifti = shifti)
                    else
                        acon(inp, itemp, wsi, nsiw, deltai, znormi, log_file)
                    end
                catch ex
                    ex isa InterruptException && rethrow(ex)

                    # crash file
                    writeToCrashFile(inp)

                    # console / log file
                    printWarning("Error in analytic continuation.", log_file, ex=ex)
                end
            end 


            break
        end

        # Gap too small
        if data[2] < inp.minGap && i_it > maximum([min_it, inp.nItFullCoul+1])
            println(replace(table.Hline, "." => " "))
            printstyled("\nTemperature (T = " * string(itemp) * " K) too high, gap value already smaller than "*string(round(inp.minGap, digits=2))*" meV!\n\n"; bold=false)

            println(log_file, replace(table.Hline, "." => " "))
            printstyled(log_file, "\nTemperature (T = " * string(itemp) * " K) too high, gap value already smaller than "*string(round(inp.minGap, digits=2))*" meV!\n\n"; bold=false)

            data[2] = NaN
            break
        end

        # max number iterations reached, or the self energy turned NaN. Every component is
        # built from sums over the whole Matsubara grid, so a single NaN entry contaminates
        # all of them within one iteration and iterating on is pointless. Both cases return
        # Δ = NaN, which makes the Tc search continue at a lower temperature.
        if i_it == inp.N_it || nan_state
            msg = nan_state ?
                  "\nSelf energy became NaN at T = " * string(itemp) * " K, skipping this temperature!\n" :
                  "\nConvergence not achieved within " * string(inp.N_it) * " iterations\n"

            println(replace(table.Hline, "." => " "))
            printstyled(msg; bold=true)
            println("\n")

            # log file
            println(log_file, replace(table.Hline, "." => " "))
            printstyled(log_file, msg; bold=true)
            println(log_file, "\n")


            data[2] = NaN
            break
        end


    end

    return data
end
