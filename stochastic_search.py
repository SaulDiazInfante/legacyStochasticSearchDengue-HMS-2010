import numpy as np
import datetime
import yaml
from pathlib import Path
from scipy import integrate
import matplotlib
matplotlib.use('Qt5Agg')  # force interactive backend before pyplot is imported
import matplotlib.pyplot as plt

# All file I/O is resolved relative to this module's directory so the script
# works correctly regardless of the current working directory.
_BASE_DIR = Path(__file__).parent




class StochasticSearch():
    def __init__(self):
        self.number_of_samples = 30
        self.frecuency_per_week_DF = \
            np.loadtxt(_BASE_DIR / 'data' / 'frecuency_per_week_DF.dat',
                       dtype='int', delimiter=',')
        self.frecuency_per_week_DHF = \
            np.loadtxt(_BASE_DIR / 'data' / 'frecuency_per_week_DHF.dat',
                       dtype='int', delimiter=',')
        self.bound_error_FD = 100
        self.bound_error_FHD = 30
        self.bound_initial_error_FHD = 20
        self.bound_initial_error_FD = 10
        # Numeric initial parameters
        # TODO: Simulate with Montoya's parameters estimation
        self.Lambda_M = 30702.6139006
        self.beta_M = 0.001372700
        self.beta_H = 0.042837955
        self.b = 3.807142 * 7.0
        self.mu_M = 0.07521661385714286 * 7.0
        self.mu_H = 0.000039 * 7.0
        self.alpha_c = 0.059245826 * 7.0
        self.alpha_h = 0.132552790 * 7.0
        self.sigma = 0.42264415014285717 * 7.0
        self.p = 0.050000
        self.theta = 0.086764968
        self.z_max = 1000
        #
        #
        self.M_s0 = 120000.000000
        self.M_10 = 20.000000
        self.M_20 = 30.000000
        #
        #
        self.I_10 = 10.000000
        self.I_20 = 20.000000
        self.S_0 = 35600.000000 - (self.I_10 + self.I_20)
        self.S_m1_0 = 4400.000000
        self.Y_m1_c0 = 0.0
        self.Y_m1_h0 = 0.0
        self.Rec_0 = 0.0
        self.z0 = 1.050000
        self.N_H = self.S_0 + self.I_10 + self.I_20 + self.S_m1_0
        self.N_sm1 = self.S_m1_0 + self.Y_m1_c0 + self.Y_m1_h0
        self.Lambda_S_m1 = 0.1 * self.mu_H * self.N_H
        self.Lambda_S = 76.89246 # 0.9 * self.mu_H * self.N_H
        self.t0 = 25  # 25.0
        self.T = 53
        self.grid_size = np.int64(self.T - self.t0) * 10000
        self.h = np.float64(self.T) / np.float64(self.grid_size)
        self.r_01 = 0.0
        self.r_02 = 0.0
        self.r_zero = 0
        #
        self.t = np.linspace(self.t0, self.T, self.grid_size)
        self.solution = np.zeros([len(self.t), 13])
        #
        self.fitting_error_DF = 0.0
        self.fitting_error_DHF = 0.0
        self.r_zero_cond = False
        self.fitting_error_DF_cond = False
        self.fitting_error_DHF_cond = False
        self.stop_condition = False

    def update_conditions_search(self):
        r_zero_cond = (self.r_zero > 1)
        fitting_error_DF_cond = (self.fitting_error_DF < self.bound_error_FD)
        fitting_error_DHF_cond = (self.fitting_error_DHF
                                  < self.bound_error_FHD)
        max_infected_class_cond = (self.z_max < 700)
        stop_condition = (fitting_error_DF_cond and fitting_error_DHF_cond) \
                         and r_zero_cond and max_infected_class_cond

        self.stop_condition = stop_condition
        self.r_zero_cond = r_zero_cond
        self.fitting_error_DF_cond = fitting_error_DF_cond
        self.fitting_error_DHF_cond = fitting_error_DHF_cond
        return stop_condition

    def fitting_plot(self):
        """Draw (or update in-place) the 2×2 DF/DHF fitting figure.

        On the first accepted hit a new figure is created; on every subsequent
        hit the same window is cleared and redrawn so only one window is ever
        open at a time.
        """
        t = self.t
        Y_m1_h = self.solution[:, 8]
        z = self.solution[:, 9]

        t_data_DF  = self.frecuency_per_week_DF[3:, 0]
        t_data_DHF = self.frecuency_per_week_DHF[1:, 0]
        offset = 10000

        # --- DF sampled points ---
        t_z      = np.round(t[0:-1:offset]).astype(int)
        z_points = z[0:-1:offset]
        t_z      = np.delete(t_z,      [0, 1, 6, 9])
        z_points = np.delete(z_points, [0, 1, 6, 9])

        # --- DHF sampled points ---
        t_Y       = np.round(t[0:-1:offset]).astype(int)
        Y_points  = Y_m1_h[0:-1:offset]
        t_Y       = np.delete(t_Y,      [0, 1, 3, 4, 6, 7, 8])
        Y_points  = np.delete(Y_points, [0, 1, 3, 4, 6, 7, 8])

        freq_DF  = self.frecuency_per_week_DF[3:, 1]
        freq_DHF = self.frecuency_per_week_DHF[1:, 1]

        # --- Create figure once, reuse thereafter ---
        if not hasattr(self, '_fig_fitting') or not plt.fignum_exists(
                getattr(self, '_fig_fitting', None) and
                self._fig_fitting.number):
            plt.ion()
            self._fig_fitting, self._ax_fitting = plt.subplots(
                2, 2, figsize=(12, 8), sharex=True,
                gridspec_kw={'hspace': 0.35, 'wspace': 0.3}
            )
            self._fig_fitting.canvas.manager.set_window_title(
                'Stochastic Search — Fitting Monitor')

        fig = self._fig_fitting
        ax  = self._ax_fitting

        # Clear all axes for a fresh redraw
        for a in ax.flat:
            a.cla()

        _lbl = dict(fontsize=9)
        _box = dict(boxstyle='round,pad=0.3', fc='white', ec='grey', alpha=0.8)

        # --- [0,0]  DF model trajectory ---
        ax[0, 0].plot(t, z, color='steelblue', lw=1.5)
        ax[0, 0].set_title('DF — model trajectory', **_lbl)
        ax[0, 0].set_ylabel('Individuals', **_lbl)

        # --- [0,1]  DF fitting ---
        ax[0, 1].plot(t_data_DF, freq_DF,
                      ls='--', color='steelblue', marker='o', ms=7,
                      mfc='lightblue', alpha=0.85, label='Data')
        ax[0, 1].plot(t, z, ls=':', color='darkblue', alpha=0.4, label='Model')
        ax[0, 1].plot(t_z, z_points,
                      ls='none', color='navy', marker='*', ms=9,
                      mfc='navy', alpha=0.7, label='Sampled pts')
        ax[0, 1].text(0.05, 0.90,
                      f'err = {self.fitting_error_DF:.2f}',
                      transform=ax[0, 1].transAxes, fontsize=9, bbox=_box)
        ax[0, 1].set_ylim(0, 400)
        ax[0, 1].set_title('DF Fitting', **_lbl)
        ax[0, 1].legend(fontsize=7, loc='upper right')

        # --- [1,0]  DHF model trajectory ---
        ax[1, 0].plot(t, Y_m1_h, color='tomato', lw=1.5)
        ax[1, 0].set_title('DHF — model trajectory', **_lbl)
        ax[1, 0].set_xlabel('Week', **_lbl)
        ax[1, 0].set_ylabel('Individuals', **_lbl)

        # --- [1,1]  DHF fitting ---
        ax[1, 1].plot(t_data_DHF, freq_DHF,
                      ls='--', color='darkorange', marker='o', ms=7,
                      mfc='orange', alpha=0.75, label='Data')
        ax[1, 1].plot(t, Y_m1_h,
                      ls=':', color='crimson', alpha=0.5, label='Model')
        ax[1, 1].plot(t_Y, Y_points,
                      ls='none', color='crimson', marker='*', ms=9,
                      mfc='crimson', alpha=0.8, label='Sampled pts')
        ax[1, 1].text(0.05, 0.90,
                      f'err = {self.fitting_error_DHF:.2f}',
                      transform=ax[1, 1].transAxes, fontsize=9, bbox=_box)
        ax[1, 1].set_ylim(0, 60)
        ax[1, 1].set_title('DHF Fitting', **_lbl)
        ax[1, 1].set_xlabel('Week', **_lbl)
        ax[1, 1].legend(fontsize=7, loc='upper right')

        # --- Figure-level title with key metrics ---
        fig.suptitle(
            fr'$R_0={self.r_zero:.4f}$   '
            fr'err$_{{\rm DF}}={self.fitting_error_DF:.2f}$   '
            fr'err$_{{\rm DHF}}={self.fitting_error_DHF:.2f}$   '
            fr'$z_{{\rm max}}={self.z_max:.1f}$',
            fontsize=11, y=1.01
        )

        plt.savefig(_BASE_DIR / 'plots' / 'fitting_DF_DHF.png',
                    bbox_inches='tight', dpi=120)
        fig.canvas.draw_idle()
        plt.pause(0.05)


    def fitting_error(self):
        #
        #
        #
        t = self.t
        Y_m1_h = self.solution[:, 8]
        z = self.solution[:, 9]
        self.z_max = np.max(z)
        phase = 12
        #
        t_data_DF = self.frecuency_per_week_DF[3:, 0]
        t_data_DHF = self.frecuency_per_week_DHF[1:, 0]
        offset = 10000
        #
        t_z = t[0: -1: offset]
        t_z = np.round(t_z)
        t_z = t_z.astype(int)
        z_points = z[0:-1: offset]
        #
        #
        delete_index_t_z = [0, 1, 6, 9]
        t_z = np.delete(t_z, delete_index_t_z)
        z_points = np.delete(z_points, delete_index_t_z)
        #
        t_Y_m1_h = t[0: -1: offset]
        t_Y_m1_h = np.round(t_Y_m1_h)
        t_Y_m1_h = t_Y_m1_h.astype(int)
        delte_index_t_Y = [0, 1, 3, 4, 6, 7, 8]
        t_Y_m1_h = np.delete(t_Y_m1_h, delte_index_t_Y)
        Y_m1_h_points = Y_m1_h[0: -1: offset]
        Y_m1_h_points = np.delete(Y_m1_h_points, delte_index_t_Y)
        #
        #
        frecuency_per_week_DF = self.frecuency_per_week_DF[3:, 1]
        frecuency_per_week_DHF = self.frecuency_per_week_DHF[1:, 1]
        fitting_error_DF = \
            np.linalg.norm(frecuency_per_week_DF[0: phase]
                           - z_points[0: phase], ord=np.inf) \
            # / np.linalg.norm(frecuency_per_week_DF[0: phase], ord=2)
        self.fitting_error_DF = fitting_error_DF
        fitting_error_DHF = \
            np.linalg.norm(frecuency_per_week_DHF[0: phase]
                           - Y_m1_h_points[0: phase], ord=np.inf) \
            # / np.linalg.norm(frecuency_per_week_DHF[0: phase], ord=2)
        self.fitting_error_DHF = fitting_error_DHF

    @staticmethod
    def f_rhs(x, t, Lambda_M, Lambda_S, Lambda_S_m1, beta_M, beta_H, b,
              mu_M, mu_H, alpha_c, alpha_h, sigma, p, theta):
        """
        :param Lambda_M:
        :type mu_M: object
        :type alpha_h: float64
        """
        M_s = x[0]
        M_I1 = x[1]
        M_I2 = x[2]
        S = x[3]
        I_1 = x[4]
        I_2 = x[5]
        S_m1 = x[6]
        Y_m1_c = x[7]
        Y_m1_h = x[8]
        z = x[9]
        R = x[10]
        #
        #
        N_H = S + I_1 + I_2 + S_m1 + Y_m1_c + Y_m1_h + R
        c_M = (beta_M * b / N_H)
        c_H = (beta_H * b / N_H)
        A_I1 = c_M * I_1
        A_I2 = c_M * I_2
        A_Y_m1_c = c_M * Y_m1_c
        A_Y_m1_h = c_M * Y_m1_h
        B_M1 = c_H * M_I1
        B_M2 = c_H * M_I2
        #
        # rhs of the ODE
        #
        dM_s = Lambda_M - (A_I1 + A_I2 + A_Y_m1_c + A_Y_m1_h) * M_s \
               - mu_M * M_s
        dM_I1 = A_I1 * M_s - mu_M * M_I1
        dM_I2 = (A_I2 + A_Y_m1_c + A_Y_m1_h) * M_s - mu_M * M_I2
        #
        dS = Lambda_S - (B_M1 + B_M2) * S - mu_H * S
        dI_1 = B_M1 * S - (alpha_c + mu_H) * I_1
        dI_2 = B_M2 * S - (alpha_c + mu_H) * I_2
        #
        dS_m1 = Lambda_S_m1 - sigma * B_M2 * S_m1 - mu_H * S_m1
        #
        dY_m1_c = (1.0 - theta) * sigma * B_M2 * S_m1 \
                  - (alpha_c + mu_H) * Y_m1_c

        dY_m1_h = theta * sigma * B_M2 * S_m1 - (alpha_h + mu_H) * Y_m1_h
        #
        dz = p * (dI_1 + dI_2 + dY_m1_c)
        dR = alpha_c * (I_1 + I_2 + Y_m1_c) + alpha_h * Y_m1_h - mu_H * R
        dydt = np.array([dM_s, dM_I1, dM_I2,
                         dS, dI_1, dI_2,
                         dS_m1, dY_m1_c, dY_m1_h, dz, dR])
        dydt = dydt.astype('float64')
        return dydt

    #
    def ode_int_solution(self):
        T = self.T
        t0 = self.t0
        t = np.linspace(t0, T, self.grid_size)
        y_0 = np.array(
            [self.M_s0, self.M_10, self.M_20,
             self.S_0, self.I_10, self.I_20,
             self.S_m1_0, self.Y_m1_c0, self.Y_m1_h0,
             self.z0, self.Rec_0])
        Lambda_M = self.Lambda_M
        Lambda_S_m1 = self.Lambda_S_m1
        Lambda_S = self.Lambda_S
        beta_M = self.beta_M
        beta_H = self.beta_H
        b = self.b
        mu_M = self.mu_M
        mu_H = self.mu_H
        alpha_c = self.alpha_c
        alpha_h = self.alpha_h
        sigma = self.sigma
        p = self.p
        theta = self.theta
        #
        #
        #
        y = integrate.odeint(self.f_rhs, y_0, t,
                             args=(Lambda_M, Lambda_S, Lambda_S_m1,
                                   beta_M, beta_H, b, mu_M, mu_H, alpha_c,
                                   alpha_h, sigma, p, theta))
        self.solution = y
        self.t = t
        return y

    def parameters_sampling(self, flag_deterministic=False):
        #
        #
        if flag_deterministic:
            Lambda_M = 41933.0 * 7.0
            beta_M = 0.001372700
            beta_H = 0.042837955
            b = 3.807142 * 7.0
            mu_M = 0.07521661385714286 * 7.0
            Lambda_S = 1.4 * 7.0  # Modify to get N_H constant
            mu_H = 0.000039 * 7.0
            alpha_c = 0.059245826 * 7.0
            alpha_h = 0.132552790 * 7.0
            Lambda_S_m1 = 0.156 * 7
            sigma = 0.42264415014285717 * 7.0
            p = 0.250000
            theta = 0.086764968
            #
            #
            M_s0 = 120000.000000
            M_10 = 20.000000
            M_20 = 30.000000
            S_0 = 35600.000000
            I_10 = 1.000000
            I_20 = 20.000000
            S_m1_0 = 4400.000000
            Y_m1_c0 = 0.0
            Y_m1_h0 = 0.0
            Rec_0 = 0.0
            z0 = 1.050000
            #
            #
            self.N_H = S_0 + I_10 + I_20 + S_m1_0
            Y_m1_c0 = 0.0
            Y_m1_h0 = 0.0
            Rec_0 = 0.0
            z0 = p * (I_10 + I_20 + Y_m1_c0)
        else:
            Lambda_M = 7 * np.abs(6000 + 2000 * np.random.randn())
            beta_M = 0.05 * np.random.rand()
            b = np.abs(2 + np.random.randn()) * 7
            mu_M = (0.033 + 0.067 * np.random.rand()) * 7
            #
            # Human constants
            #
            beta_H = 0.05 * np.random.rand()
            # for recovering
            alpha_c = (0.0556 + .0444 * np.random.rand()) * 7
            alpha_h = (0.125 + 0.125 * np.random.rand()) * 7
            sigma = 0.5 + 4.5 * np.random.rand()
            #
            p = 0.1 + .2 * np.random.rand()
            # p = .05
            theta = 0.01 + 0.5 * np.random.rand()
            #
            # Initial condition mosquitoes
            p1 = 0.8 + .1 * np.random.rand()
            pj = np.random.rand(2)
            pj_hat = 0.8 * (1.0 - p1) / pj.sum() * pj
            #
            #
            # M_s0 = p1 * (Lambda_M / mu_M)
            M_s0 = 120000
            # M_10 = pj_hat[0] * (Lambda_M / mu_M)
            M_10 = 10
            # M_20 = pj_hat[1] * (Lambda_M / mu_M)
            M_20 = 10
            #
            # Initial condition humans
            #
            N_H = 37000 + 5000 * np.random.rand()
            N_S = .9 * N_H
            self.N_H = N_H
            mu_H = self.mu_H
            Lambda_S = mu_H * N_S
            Lambda_S_m1 = mu_H * (N_H - N_S)
            # partition

            I_10 = 1.000000
            I_20 = 1.000000
            S_0 = 35600.000000 - (I_10 + I_20)
            #
            Y_m1_c0 = 0.0
            Y_m1_h0 = 0.0
            S_m1_0 = 0.1 * N_H - (Y_m1_c0 + Y_m1_h0)
            N_H = S_0 + I_10 + I_20 + S_m1_0
            #
            #
            #
            #
            Rec_0 = 0.0
            z0 = p * (I_10 + I_20 + Y_m1_c0)
        #
        #
        # Numerical parameters
        #
        T = self.T
        h = np.float64(self.T) / np.float64(self.grid_size)
        #
        # Object parameters update
        #
        self.Lambda_M = Lambda_M
        self.Lambda_S = Lambda_S
        self.Lambda_S_m1 = Lambda_S_m1
        self.beta_M = beta_M
        self.beta_H = beta_H
        self.b = b
        self.mu_M = mu_M
        self.alpha_c = alpha_c
        self.alpha_h = alpha_h
        self.sigma = sigma
        self.p = p
        self.theta = theta
        #
        self.M_s0 = M_s0
        self.M_10 = M_10
        self.M_20 = M_20
        #
        self.S_0 = S_0
        self.I_10 = I_10
        self.I_20 = I_20
        #
        self.S_m1_0 = S_m1_0
        #
        self.Y_m1_c0 = Y_m1_c0
        self.Y_m1_h0 = Y_m1_h0
        self.Rec_0 = Rec_0
        self.z0 = z0
        #
        self.h = h
        self.T = T
        #
        new_parameters = [Lambda_M, beta_M,
                          beta_H, b, mu_M, alpha_c, alpha_h,
                          sigma, p, theta, M_s0, M_10, M_20, S_0, I_10, I_20,
                          S_m1_0, Y_m1_c0, Y_m1_h0, Rec_0, z0, h, T]
        new_parameters = np.array(new_parameters)
        return new_parameters

    def save_parameters(self,
                        file_name_prefix=str(_BASE_DIR / 'OutputParameters' / 'parameters'),
                        str_time=None):
        """Save the current parameter set to a YAML file.

        Parameters
        ----------
        str_time : str, optional
            Timestamp string to embed in the filename.  If None, a new
            timestamp is generated automatically.

        Returns
        -------
        str
            Full path of the YAML file that was written.
        """
        # Convert all numpy scalars to native Python types so PyYAML writes
        # plain numbers instead of !!python/object/apply:numpy.core... blobs.
        def _f(v):
            return float(v)

        parameters = {
            'Lambda_M':    _f(self.Lambda_M),
            'Lambda_S':    _f(self.Lambda_S),
            'Lambda_S_m1': _f(self.Lambda_S_m1),
            'beta_M':      _f(self.beta_M),
            'beta_H':      _f(self.beta_H),
            'b':           _f(self.b),
            'mu_M':        _f(self.mu_M),
            'mu_H':        _f(self.mu_H),
            'alpha_c':     _f(self.alpha_c),
            'alpha_h':     _f(self.alpha_h),
            'sigma':       _f(self.sigma),
            'p':           _f(self.p),
            'theta':       _f(self.theta),
            'M_s0':        _f(self.M_s0),
            'M_10':        _f(self.M_10),
            'M_20':        _f(self.M_20),
            'S_0':         _f(self.S_0),
            'I_10':        _f(self.I_10),
            'I_20':        _f(self.I_20),
            'S_m1_0':      _f(self.S_m1_0),
            'Y_m1_c0':     _f(self.Y_m1_c0),
            'Y_m1_h0':     _f(self.Y_m1_h0),
            'Rec_0':       _f(self.Rec_0),
            'z0':          _f(self.z0),
            'h':           _f(self.h),
            'T':           _f(self.T),
            'r_zero':      _f(self.r_zero),
        }

        if str_time is None:
            str_time = str(datetime.datetime.now())
        file_name = file_name_prefix + str_time + '.yml'
        with open(file_name, 'w') as outfile:
            yaml.dump(parameters, outfile, default_flow_style=False)
        return file_name

    def save_best_run(self, folder=None,
                      sample_index=None, total_error=None):
        """Save all artifacts for the current (best) accepted sample.

        Saves into *folder*:
          - ``parameters.yml``      — model parameters
          - ``t.npy``               — time grid (weeks)
          - ``solution.npy``        — full ODE solution  (shape: n_t × 11)
          - ``fitting_plot.png``    — 2×2 DF/DHF fitting figure
          - ``populations_grid.png``— 4×3 compartment grid figure
          - ``summary.txt``         — human-readable run record

        Parameters
        ----------
        folder : str
            Destination directory (created if absent).
        sample_index : int, optional
            Index of the accepted sample within the search run.
        total_error : float, optional
            Combined fitting error used as the ranking criterion.
        """
        import os, shutil

        if folder is None:
            folder = str(_BASE_DIR / 'BestSample')
        os.makedirs(folder, exist_ok=True)
        str_time = str(datetime.datetime.now())

        # ── 1. Parameters YAML ───────────────────────────────────────────────
        yml_dst = os.path.join(folder, 'parameters.yml')
        self.save_parameters(file_name_prefix=os.path.join(folder, 'parameters'),
                             str_time='')
        # save_parameters appends str_time to the prefix, so rename the result
        raw_yml = os.path.join(folder, 'parameters.yml')
        if not os.path.exists(raw_yml):
            # fallback: the generated name has an empty timestamp suffix
            candidates = [f for f in os.listdir(folder) if f.startswith('parameters')]
            if candidates:
                os.rename(os.path.join(folder, candidates[0]), yml_dst)

        # ── 2. Numeric solution arrays ───────────────────────────────────────
        np.save(os.path.join(folder, 't.npy'),        self.t)
        np.save(os.path.join(folder, 'solution.npy'), self.solution)

        # ── 3. Plots: generate via existing methods, copy to folder ──────────
        self.solution_plot()          # → <base>/plots/populations_grid.png
        self.fitting_plot()           # → <base>/plots/fitting_DF_DHF.png
        shutil.copy2(str(_BASE_DIR / 'plots' / 'populations_grid.png'),
                     os.path.join(folder, 'populations_grid.png'))
        shutil.copy2(str(_BASE_DIR / 'plots' / 'fitting_DF_DHF.png'),
                     os.path.join(folder, 'fitting_plot.png'))

        # ── 4. Human-readable summary ────────────────────────────────────────
        summary_path = os.path.join(folder, 'summary.txt')
        with open(summary_path, 'w') as f:
            f.write('Best accepted sample\n')
            f.write('=' * 40 + '\n')
            f.write(f'Saved at        : {str_time}\n')
            if sample_index is not None:
                f.write(f'Sample index    : {sample_index}\n')
            f.write(f'R_zero          : {float(self.r_zero):.6f}\n')
            f.write(f'error_DF        : {float(self.fitting_error_DF):.4f}\n')
            f.write(f'error_DHF       : {float(self.fitting_error_DHF):.4f}\n')
            if total_error is not None:
                f.write(f'total_error     : {float(total_error):.4f}\n')
            f.write(f'z_max           : {float(self.z_max):.4f}\n')
            f.write('\nFiles\n')
            f.write('-' * 40 + '\n')
            for fname in ('parameters.yml', 't.npy', 'solution.npy',
                          'fitting_plot.png', 'populations_grid.png'):
                f.write(f'  {fname}\n')

        return folder

    def compute_r_zero(self):

        # load parameters
        Lambda_M = self.Lambda_M
        beta_M = self.beta_M
        beta_H = self.beta_H
        b = self.b
        mu_M = self.mu_M
        mu_H = self.mu_H
        alpha_c = self.alpha_c
        alpha_h = self.alpha_h
        sigma = self.sigma
        theta = self.theta
        S_0 = self.S_0
        S_m1_0 = self.S_m1_0
        #
        # p = self.p
        # theta = self.theta
        #
        N_H = self.N_H
        N_sm1 = self.N_sm1
        #
        #
        #
        pi_r = (beta_H * beta_M * b ** 2 * Lambda_M) / (N_H ** 2 * mu_M ** 2)
        r_01 = pi_r * ((N_H - N_sm1) + + sigma * (1.0 - theta) * N_sm1) \
               * (alpha_c + mu_H) ** (-1)
        #
        #
        #
        r_02 = pi_r * sigma * theta * N_sm1 * (alpha_c + alpha_h) ** (-1)
        #
        #
        #
        self.r_01 = r_01
        self.r_02 = r_02
        r_zero = np.sqrt(self.r_01 + self.r_02)
        self.r_zero = r_zero
        return np.sqrt(r_01), np.sqrt(r_02), r_zero

    def solution_plot(self):

        M_s = self.solution[:, 0]
        M_1 = self.solution[:, 1]
        M_2 = self.solution[:, 2]
        S = self.solution[:, 3]
        I_1 = self.solution[:, 4]
        I_2 = self.solution[:, 5]
        S_m1 = self.solution[:, 6]
        Y_m1_c = self.solution[:, 7]
        Y_m1_h = self.solution[:, 8]
        z = self.solution[:, 9]
        recovers = self.solution[:, 10]
        #
        t = self.t
        N_H = S + I_1 + I_2 + S_m1 + Y_m1_c + Y_m1_h + recovers
        #
        f1, ax_array = plt.subplots(4, 3, sharex=True)
        #
        ax_array[0, 0].plot(t, M_s)
        ax_array[0, 0].set_title(r'$M_s$')
        #
        #
        ax_array[0, 1].plot(t, M_1)
        ax_array[0, 1].set_title(r'$M_1$')
        #
        #
        ax_array[0, 2].plot(t, M_2)
        ax_array[0, 2].set_title(r'$M_2$')
        #
        #   Infected humans first time
        ax_array[1, 0].plot(t, S)
        ax_array[1, 0].set_title(r'$S$')
        #
        #
        ax_array[1, 1].plot(t, I_1)
        ax_array[1, 1].set_title(r'$I_1$')
        #
        #
        ax_array[1, 2].plot(t, I_2)
        ax_array[1, 2].set_title(r'$I_2$')
        ##
        ##
        ax_array[2, 0].plot(t, S_m1)
        ax_array[2, 0].set_title(r'$S_{-1}$')
        ax_array[2, 1].plot(t, Y_m1_c)
        ax_array[2, 1].set_title(r'$Y_{-1}^{[c]}$')
        #
        #
        ax_array[2, 2].plot(t, Y_m1_h)
        ax_array[2, 2].set_title(r'$Y_{-1}^{[h]}$')
        #
        #
        ax_array[3, 0].plot(t, N_H)
        ax_array[3, 0].set_title(r'$N_H$')
        #
        #
        ax_array[3, 1].plot(t, recovers)
        ax_array[3, 1].set_title(r'$R$')
        #
        ax_array[3, 2].plot(t, z)
        ax_array[3, 2].set_title(r'$z$')
        #
        for i in np.arange(3):
            ax_array[3, i].set(xlabel='time')
        for j in np.arange(4):
            ax_array[j, 0].set(ylabel='Individuals')
        #
        plt.tight_layout(pad=0.4, w_pad=0.5, h_pad=1.0)
        plt.savefig(_BASE_DIR / 'plots' / 'populations_grid.png')
        plt.close(f1)
        #
        #
        plt.figure(2)
        #
        plt.subplot(211)
        plt.plot(t, z,
                 ls='-',
                 color='blue',
                 alpha=0.4
                 )
        plt.xlabel(r'time(weeks)')
        plt.ylabel(r'$p * (I_1 + I_2 + Y_{-1})$')
        #
        plt.subplot(212)
        plt.plot(t, Y_m1_h,
                 ls='-',
                 color='red',
                 alpha=0.4
                 )
        plt.xlabel(r'time(weeks)')
        plt.ylabel(r'$Y_{-1h}$')
        plt.tight_layout(pad=0.4, w_pad=0.5, h_pad=1.0)
        # plt.show()
        plt.savefig(_BASE_DIR / 'plots' / 'DF_DHF.png')
        plt.close(2)

    def load_parameters(self, file_name):
        with open(file_name, 'r') as f:
            parameter_data = yaml.load(f)
        # Set initial conditions
        #
        self.Lambda_M = np.float64(parameter_data.get('Lambda_M'))
        self.beta_M = np.float64(parameter_data.get('beta_M'))
        self.beta_H = np.float64(parameter_data.get('beta_H'))
        self.b = np.float64(parameter_data.get('b'))
        self.mu_M = np.float64(parameter_data.get('mu_M'))
        self.alpha_c = np.float64(parameter_data.get('alpha_c'))
        self.alpha_h = np.float64(parameter_data.get('alpha_h'))
        self.sigma = np.float64(parameter_data.get('sigma'))
        self.p = np.float64(parameter_data.get('p'))
        self.theta = np.float64(parameter_data.get('theta'))
        self.M_s0 = np.float64(parameter_data.get('M_s0'))
        self.M_10 = np.float64(parameter_data.get('M_10'))
        self.M_20 = np.float64(parameter_data.get('M_20'))
        #
        #
        self.S_0 = np.float64(parameter_data.get('S_0'))
        self.I_10 = np.float64(parameter_data.get('I_10'))
        self.I_20 = np.float64(parameter_data.get('I_20'))
        self.S_m1_0 = np.float64(parameter_data.get('S_m1_0'))
        self.Y_m1c_0 = np.float64(parameter_data.get('Y_m1c_0'))
        self.Y_m1h_0 = np.float64(parameter_data.get('Y_m1h_0'))
        self.Rec_0 = np.float64(parameter_data.get('Rec_0'))
        self.z0 = np.float64(parameter_data.get('z0'))
        self.h = np.float64(parameter_data.get('h'))
        self.T = np.float64(parameter_data.get('T'))
