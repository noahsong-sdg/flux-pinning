clear
close all 

disp('');

wavelengths = 1.064;
bias_currents = 0.5; % [0.1, 0.25, 0.65, 0.80, 0.95, 0.50]; 
T_factors = 0.2;
% bias_currents = 0.5;
Des = [50]; % nm^2/ps

plotting = 1;
animate = 0;
DEBYE = 0;
saving = 0;

alpha_list = zeros(size(wavelengths));
energy_cons = zeros(size(wavelengths));
dEs = 15;

for T_factor = T_factors
for photon_wavelength = wavelengths
    for De = Des
        for bias_current = bias_currents
            for pii=1:1
                Q_VALUES = readtable(['q_values.csv']).Var1;
                CURRENTVALUES = readtable(['currents.csv']).Var1;
                CURRENTVALUES = CURRENTVALUES/max(CURRENTVALUES);
                QI_DERIVATIVE = diff(CURRENTVALUES)./diff(Q_VALUES);
                CURRENTVALUES = CURRENTVALUES(QI_DERIVATIVE > 0);
                Q_VALUES = Q_VALUES(QI_DERIVATIVE > 0);
                bias_Q = interp1(CURRENTVALUES, Q_VALUES, bias_current);
                % generate_DOS(bias_Q, T_factor);
            % Initial conditions and parameters
            dE = dEs(pii);
            p.dE = dE;
            p.n = 60;
            
            p.N0 = 15;
            
            
            t0 = 0.0;        % Initial time
            % t_end = 0.5;    % End time
            dt = 1e-2;       % Time step size
            p.tol = -1e-8;
            
            p.kB = 86.17*1e-6; % eV / K
            % p.hbar = 6.582e-10; % / p.kB_SI; % eV s
            p.hbar = 658.2*1e-6; % eV ps
                
            if DEBYE == 0
                p.Tc = 10; % K
                % p.Tc = 9.2;
                T = T_factor*p.Tc; % K 
                % E_final = 27;
                E_final = 25; % 7.5; % 55;  % 25;
                EE_final = 15; % 15;
            else
                % p.Tc = 10; % K
                p.Tc = 10;
                % p.Tc = 9.2;
                T = T_factor*p.Tc; % K 
                E_final = 25; % 60;
                EE_final = 15; % 15;
            end
            
            p.QP_DOS = readtable('QP_DOS.csv').Var1;
            p.QP_DOS_E = readtable('QP_DOS_E.csv').Var1 * p.kB * p.Tc * 2.1 / 1.76; % rescale for NbN
            p.R2 = readtable('R2.csv').Var1;
            
            [~, idx] = max(diff(p.QP_DOS)./diff(p.QP_DOS_E));
            p.Gap = p.QP_DOS_E(idx+1); 
            p.Gap0 = p.Gap/tanh(1.74*sqrt(p.Tc/T-1)); 
            t_end = p.hbar/p.Gap*10;
            
            p.De = De; % electronic diffusion coefficient
            p.xi = sqrt(p.hbar*p.De/p.Gap); % coherence length
            p.d = 5; % thickness
            Vinit = pi*p.xi^2*p.d; % initial hotspot volue
            
            p.w_D = 30e-3;
            p.N = 50; % nm^-3
            p.m = 0.00568563006; % e mass in eV/c^2
            
            R2 = @(x) interp1(p.QP_DOS_E, p.R2, min(x, max(p.QP_DOS_E)));
            p.delta = 1e-1*p.Gap; % p.hbar / p.tau_R; % p.Gap/(1000*p.dE); % 1.25e-5*p.Gap; % K
            p.lambda = 1.2;
            p.Z1 = 1 + p.lambda; % 2.84;
            p.b = p.lambda/(p.w_D)^2;
            p.a = 9*p.Z1/(p.w_D)^3; % * p.Z1; % 9 or 3 ?

            p.h = 2*pi*p.hbar;
            data = readtable('nbn-a2f-ph_2.dat'); % Epitaxial NbN
            freq = p.h*data.x_E_THz_A_2F; % eV ps * THz -> eV
            if DEBYE == 0
                a2F = data.Var2; 
                F = data.PhDOS_states_THz_/p.h;
            else
                a2F = p.b * (freq).^2 .* (p.w_D > freq); % unitless 
                F = p.a * (freq).^2 .* (p.w_D > freq);  % states/THz / (eV ps) -> states / eV
            end
            
            K = (1/sum(0:1:500))*(0:1:500);
            
            [~, ii]= unique(freq, 'stable');
            freq = freq(ii);
            a2F = a2F(ii);
            F = F(ii);
            
            a2 = a2F ./ F;
            
            a2(F < 1e-8) = 0;
            F(F < 1e-8) = 0;     

            phonon_DOS = @(x) interp1(freq, F, min(x, max(freq)));
            theta = @(x) (x >= 0);
 
            p.rho = @(x) interp1(p.QP_DOS_E, p.QP_DOS, min(x, max(p.QP_DOS_E))); %  @(x) real((x - 1i*p.delta) ./ sqrt((x-1i*p.delta).^2 - (p.Gap).^2));  %  % %  % theta(x-p.Gap) .* real(x ./ sqrt(x.^2 - (p.Gap + 1i*p.delta).^2));
            rho = @(x) p.rho(x);
            del = @(x) (x >= -abs(p.tol)) & (x <= abs(p.tol));
            
            evaluated_rho = rho(freq);
            % save(['QP_DOS_FILES\QP_DOS_IB_',num2str(bias_current*100),'.mat'],"freq","evaluated_rho","bias_current")
            
            Ex = p.Gap:p.Gap/dE:EE_final*p.Gap; % linspace(p.Gap, EE_final*p.Gap, EE_final*p.Gap*p.dE); % 
            Wy = p.Gap/dE:p.Gap/dE:E_final*p.Gap; % linspace(p.Gap/p.dE, E_final*p.Gap, E_final*p.Gap*p.dE); % 
      
            feq = @(x) 1 ./ (exp(x / (p.kB * T)) + 1);
            neq = @(x) 1 ./ (exp(x / (p.kB * T)) - 1);
            p.neq = @(x) neq(x);
            p.tau_esc = 10;
            
            a2_func = @(x) interp1(freq, a2, min(x, max(freq)));
            F_func = @(x) interp1(freq, F, min(x, max(freq)));
            
            % binary search for initial condition
            tol = 1e-4;
            iter = 1;
            energy_factor_high = 10;
            energy_factor_low = 1e-32;
            energy_factor = energy_factor_high;
            photon_wavelength_um = inf;
            while abs(photon_wavelength_um - photon_wavelength) > tol 
                f0 = feq(Ex); % Initial values of f (e.g., a 2D vector)
                n0 = neq(Wy); % Initial values of n (e.g., a 2D vector)
                
                min_f0 = dE*E_final;
                max_f0 = dE*E_final;
                n0 = energy_factor*ones(size(n0)).*a2_func(Wy) + n0;
            
                % determine photon wavelength from initial disturbance
                % integrate over E * DoS(E) * g(E), where g is the distribution function
                Ee = 4*Vinit*trapz(Ex, Ex.*p.N0.*rho(Ex).*f0)-p.N0*Vinit*p.Gap^2*(1/2+log(p.Gap0/p.Gap));
                Eph = Vinit*trapz(Wy, Wy .* p.N .* phonon_DOS(Wy) .* n0);
                
                % equilibrium energies
                Ee0 = 4*Vinit*trapz(Ex, Ex.*p.N0.*rho(Ex).*feq(Ex))-p.N0*Vinit*p.Gap^2*(1/2+log(p.Gap0/p.Gap));
                Eph0 = Vinit*trapz(Wy, Wy .* p.N .* phonon_DOS(Wy) .* neq(Wy));
                
                init_energy = (Eph-Eph0); 
                c = 299792; % 0.02998; % cm/ps
                photon_wavelength_um = (c)/(init_energy/(p.h))*1e-3;
                
                if photon_wavelength_um > photon_wavelength
                    energy_factor_low = energy_factor;
                    energy_factor = (energy_factor_low+energy_factor_high)/2;
                else
                    energy_factor_high = energy_factor;
                    energy_factor = (energy_factor_low+energy_factor_high)/2;
                end
            
                iter = iter + 1;
                if iter > 1000
                    break
                end
            end
            
            disp(['λ = ',num2str(photon_wavelength_um),' [μm] \n'])
                        
            tic
            % Call the explicit Euler function
            [t_values, f_values, y_values] = explicit_euler(f0, n0, t0, t_end, dt, p, Ex, Wy, freq, a2, F, a2_func);
            toc
            
            % Calculate phi
            phi_vec = zeros(1,length(t_values));
            for t = 1:length(t_values) 
                delta_f = f_values(:,t)-feq(Ex)';
                phi_vec(t) = 2*trapz(Ex, R2(Ex')/p.Gap .* delta_f);
               end
            
            [phi_max, phi_i] = min(phi_vec); 
            alpha = (1 - T/p.Tc - phi_vec)/(1 - T/p.Tc);
            
            [dif, idx] = min(abs(t_values-2*p.hbar/p.Gap));
            [tdif, tidx] = min(abs(t_values-1*p.hbar/p.Gap));
            tau_delta_alpha = alpha(idx);
            disp("α = "+num2str(tau_delta_alpha)+" at time "+num2str(2*p.hbar/p.Gap) + " ps");
            
            %nexttile;
            Ex_mat = repelem(Ex',1,length(t_values));
            Wy_mat = repelem(Wy',1,length(t_values));
            
            % integrate over E * DoS(E) * g(E), where g is the distribution function
            E_electronic = 4*p.N0*Vinit*trapz(Ex, Ex_mat.*rho(Ex_mat).*f_values); % -p.N0*Vinit*p.Gap^2*(1/2+log(p.Gap0/p.Gap));
            E_ph = Vinit*trapz(Wy, Wy_mat .* p.N .* phonon_DOS(Wy_mat) .* y_values);
            
            % equilibrium energies
            E_electronic0 = 4*p.N0*Vinit*trapz(Ex, Ex_mat.*rho(Ex_mat).*feq(Ex_mat)); % -p.N0*Vinit*p.Gap^2*(1/2+log(p.Gap0/p.Gap));
            E_ph0 = Vinit*trapz(Wy, Wy_mat .* p.N .* phonon_DOS(Wy_mat) .* neq(Wy_mat));
                        
            % compute total energy in system
            total_energy = (E_ph) + (E_electronic); 
            
            total_E_2 = sum(y_values .* Wy_mat) + sum(f_values .* Ex_mat); 
            
            [max_E_deviation,max_idx] = max(abs(1 - total_energy./total_energy(1)));
            e_deviation = 1 - total_energy./total_energy(1);
            
            alpha_list(pii) = tau_delta_alpha;
            energy_cons(pii) = e_deviation(max_idx);
            
            E_dev = abs(1 - total_energy./total_energy(1));
            disp(['energy loss at τ_Δ = ',num2str(E_dev(tidx))])
            disp(['total energy loss = ',num2str(energy_cons)])
            
            % plot
            if plotting == 1
                figure; yyaxis left; plot(freq/p.Gap, F); ylabel('$F(\Omega)$',Interpreter='latex'); 
                xlabel('$\Omega/\Delta$',Interpreter='latex'); hold on; plot(freq/p.Gap, p.a*(freq).^2.*theta(p.w_D - freq));
                legend(["DFT","Debye","",""]); yyaxis right; plot(freq/p.Gap, a2F); hold on; plot(freq./p.Gap, p.b.*(freq).^2.*theta(p.w_D-freq)); 
                ylabel('$\alpha^2(\Omega)F(\Omega)$',Interpreter='latex');
                axes('Position', [0.4 0.6 0.3 0.3]); box on; yyaxis left; plot(freq/p.Gap, F); hold on; 
                plot(freq/p.Gap, p.b*(freq).^2.*theta(p.w_D-freq)); yyaxis right; 
                plot(freq/p.Gap, a2F); hold on; plot(freq./p.Gap, p.b.*(freq).^2.*theta(p.w_D-freq)); 
                xlim([0,10]); ylim([0,0.5]); hold off;

                figure; yyaxis left; plot(Wy/p.Gap, F_func(Wy)); ylabel('$F(\Omega)$',Interpreter='latex'); 
                xlabel('$\Omega/\Delta$',Interpreter='latex'); yyaxis right; plot(Wy/p.Gap, a2_func(Wy).*F_func(Wy)); 
                ylabel('$\alpha^2(\Omega)F(\Omega)$',Interpreter='latex'); hold off;
            
                figure; plot(t_values,total_E_2)
            
                figure;
                tiledlayout(2,1);
                nexttile;
                imagesc([t_values(1) t_values(end)], [Ex(1) Ex(end)], log(abs(f_values)));
                title('$\delta f(E, t)$',Interpreter='latex')
                % xticks(t_values(1:round(length(t_values)/10):end)*1e12)
                % xtickangle(45)
                % yticks(Ex(1:length(Ex)/10:end)*1e-3)
                ylabel('$E~[\mathrm{m}e\mathrm{V}]$',Interpreter='latex')
                % xlabel('$t/\tau_0$',Interpreter='latex')
                xlabel('$t~[\mathrm{ps}]$',Interpreter='latex')
                fontsize(16,"points")
                colorbar
                
                nexttile;
                imagesc([t_values(1) t_values(end)], [Wy(1) Wy(end)], log(abs(y_values)));
                title('$\delta n(\Omega, t)$',Interpreter='latex')
                % xticks(t_values(1:round(length(t_values)/10):end)*1e12)
                % xtickangle(45)
                %yticks((Wy(1:round(length(t_values)/10):end)-Wy(1))*1e-3)
                ylabel('$\Omega~[\mathrm{m}e\mathrm{V}]$',Interpreter='latex')
                % xlabel('$t/\tau_0$',Interpreter='latex')
                xlabel('$t~[\mathrm{ps}]$',Interpreter='latex')
                fontsize(16,"points")
                colorbar
            
                figure;
                tiledlayout(2,1);
                
                nexttile;
                % figure;
                plot(t_values,phi_vec,color='black',LineWidth=2)
                hold on;
                plot([p.hbar/p.Gap p.hbar/p.Gap], [min(phi_vec) max(phi_vec)],'--',color='blue',LineWidth=2)
                legend(["$\Phi$", "$\tau_{\Delta}$"],Interpreter='latex')
                % title('$\lambda = 750\,\mathrm{nm}$ ',Interpreter='latex')
                xlabel('$t~[\mathrm{ps}]$',Interpreter='latex')
                ylabel('$\Phi$',Interpreter='latex')
                fontsize(16,"points")
                
                nexttile;
                alpha = (1 - T/p.Tc - phi_vec)/(1 - T/p.Tc);
                plot(t_values, alpha,color='black',LineWidth=2)
                hold on;
                plot([2*p.hbar/p.Gap 2*p.hbar/p.Gap], [min(alpha) max(alpha)],'--',color='blue',LineWidth=2)
                legend(["$\epsilon$", "$2\tau_{\Delta}$"],Interpreter='latex')
                xlabel('$t~[\mathrm{ps}]$',Interpreter='latex')
                ylabel('$\alpha$',Interpreter='latex')
                fontsize(16,"points")
                
                figure;
                % tiledlayout(3,1);
                
                % nexttile; 
                plot(Ex/p.Gap,f_values(:,1:10:end)-f_values(:,1))
                ylabel("$\delta f(E)$",Interpreter="latex");
                xlabel("$E/\Delta$",Interpreter="latex")
                
                figure;
                % nexttile; 
                plot(Wy/p.Gap,(y_values(:,1:10:end)-y_values(:,1)))% .*phonon_DOS(Wy').*p.N)
                ylabel("$\delta N(\Omega)$",Interpreter="latex")
                xlabel("$\Omega/\Delta$",Interpreter="latex")
                
                figure;
                plot(t_values, total_energy./total_energy(1))
                xlabel('$t~\mathrm{[ps]}$',Interpreter='latex')
                ylabel('$E/E_0$',Interpreter='latex')
                
                axis tight manual
                ax = gca;
                ax.NextPlot = 'replaceChildren';
                
                if animate == 1
                    fig = figure;
                    gifFile = 'myAnimation.gif';
                    exportgraphics(fig, gifFile);
                
                    loops = length(t_values);
                    F1(loops) = struct('cdata',[],'colormap',[]);
                    for j = 1:loops
                        yyaxis left;
                        plot(Ex/p.Gap,f_values(:,j)-feq(Ex)',color='black')
                        ylim([min(min(f_values-feq(Ex)')), max(max(f_values-feq(Ex)'))+1e-3])
                        xlabel('$E / \Delta$',Interpreter='latex')
                        ylabel('$\delta f(E)$',Interpreter='latex',color='black')
                        yyaxis right;
                        plot(Wy/p.Gap,(y_values(:,j)-y_values(:,1)).*p.N.*phonon_DOS(Wy').*1e3,color='blue')
                        ylim([min(min((y_values-y_values(:,1)).*p.N.*phonon_DOS(Wy').*1e3)), max(max((y_values-y_values(:,1)).*p.N.*phonon_DOS(Wy').*1e3))])
                        ylabel('$\delta N(\Omega)~[e\mathrm{V}^{-1} nm^{-3}]$',Interpreter='latex',color='blue')
                        fontsize(16,"points")
                        txt = ['$t =~$',num2str(t_values(j)),'$\,\mathrm{ps}$'];
                        legend(txt,Interpreter='latex')
                        % text(13,0.1,txt,'HorizontalAlignment','right')
                        ax = gca;
                        ax.YAxis(1).Color = 'k';
                        ax.YAxis(2).Color = 'blue';
                        drawnow
                        F1(j) = getframe(gcf);
                        exportgraphics(fig, gifFile, Append=true);
                    end                                                                                                                                                                         
                end
            end
            %{
            
            % fig1 = figure;
            % fig1 = movie(fig1,F1,250);
            %}
            if DEBYE == 0
                device = 'DFT';
            else
                device = 'Debye';
            end
      
            if p.tau_esc ~= Inf
                save_end = ['-tau_esc-',num2str(p.tau_esc)];
            else
                save_end = '';
            end

            if saving == 1
                filename = ['data\',num2str(device),'-D-',num2str(p.De),'-',num2str(photon_wavelength*1e3),'-Ib-',num2str(bias_current),'dE',num2str(p.dE),'-T-',num2str(T/p.Tc*100),save_end,'N-50','.mat'];
                save(filename);
            end
            end
        end
    end
end
end