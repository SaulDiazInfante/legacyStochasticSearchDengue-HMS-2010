import numpy as np
import datetime
import shutil
from pathlib import Path
from tqdm import tqdm

from stochastic_search import StochasticSearch

# Resolve paths relative to this script's location, not the CWD
_BASE_DIR = Path(__file__).parent

# ── Configuration ─────────────────────────────────────────────────────────────
LOG_FILE        = _BASE_DIR / 'accepted_samples.txt'
BEST_FOLDER     = str(_BASE_DIR / 'BestSample')
N_SAMPLES       = 1000000
BOUND_ERROR_FD  = 60
BOUND_ERROR_FHD = 25

# ── Header / row templates (only printed when a sample is accepted) ────────────
_HDR = ('%-8s  %-12s%-12s%-12s%-12s%-12s%-12s  %s'
        % ('sample', 'R_01', 'R_02', 'R_zero',
           'error_DF', 'error_DHF', 'z_max', 'best?'))
_SEP = '-' * len(_HDR)
_ROW = '%-8d  %-12f%-12f%-12f%-12f%-12f%-12f  %s'

# ── Simulation setup ───────────────────────────────────────────────────────────
sim = StochasticSearch()
sim.number_of_samples = N_SAMPLES
sim.bound_error_FD    = BOUND_ERROR_FD
sim.bound_error_FHD   = BOUND_ERROR_FHD

n_accepted    = 0
header_shown  = False
best_error    = np.inf      # tracks minimum (error_DF + error_DHF)

# ── Main search loop with tqdm progress bar ────────────────────────────────────
with tqdm(total=N_SAMPLES,
          desc='Stochastic search',
          unit='sample',
          dynamic_ncols=True,
          bar_format=('{l_bar}{bar}| {n_fmt}/{total_fmt} '
                      '[{elapsed}<{remaining}, {rate_fmt}]  {postfix}')) as pbar:

    for i in range(N_SAMPLES):
        sim.parameters_sampling(flag_deterministic=False)
        sim.ode_int_solution()
        sim.fitting_error()

        error_DF  = sim.fitting_error_DF
        error_DHF = sim.fitting_error_DHF
        r01, r02, r0 = sim.compute_r_zero()
        sim.update_conditions_search()

        if sim.stop_condition:
            n_accepted += 1
            str_time     = str(datetime.datetime.now())
            total_error  = float(error_DF) + float(error_DHF)
            is_best      = total_error < best_error

            # ── generate and archive plots + parameters ────────────────────
            sim.solution_plot()
            sim.fitting_plot()
            yml_file = sim.save_parameters(str_time=str_time)

            fitting_file     = str(_BASE_DIR / 'plots' / ('fitting_DF_DHF'   + str_time + '.png'))
            populations_file = str(_BASE_DIR / 'plots' / ('populations_grid' + str_time + '.png'))
            shutil.copy2(str(_BASE_DIR / 'plots' / 'fitting_DF_DHF.png'),   fitting_file)
            shutil.copy2(str(_BASE_DIR / 'plots' / 'populations_grid.png'), populations_file)

            # ── update best sample if this one has lower total error ───────
            if is_best:
                best_error = total_error
                sim.save_best_run(folder=BEST_FOLDER,
                                  sample_index=i,
                                  total_error=total_error)

            # ── acceptance log ─────────────────────────────────────────────
            with open(LOG_FILE, 'a') as log:
                log.write(f'\n=== Accepted run  {str_time} ===\n')
                log.write(f'  sample          : {i}\n')
                log.write(f'  is_best         : {is_best}\n')
                log.write(f'  total_error     : {total_error:.4f}\n')
                log.write(f'  Parameters YAML : {yml_file}\n')
                log.write(f'  Fitting plot    : {fitting_file}\n')
                log.write(f'  Populations plot: {populations_file}\n')
                log.write(f'  R_zero          : {float(sim.r_zero):.6f}\n')
                log.write(f'  error_DF        : {float(error_DF):.4f}\n')
                log.write(f'  error_DHF       : {float(error_DHF):.4f}\n')
                log.write(f'  z_max           : {float(sim.z_max):.4f}\n')

            # ── print header once, then one row per acceptance ─────────────
            if not header_shown:
                tqdm.write('')
                tqdm.write(_HDR)
                tqdm.write(_SEP)
                header_shown = True

            flag = '*** BEST ***' if is_best else ''
            tqdm.write(_ROW % (i, r01, r02, r0,
                                error_DF, error_DHF, sim.z_max, flag))

        # ── live bar postfix ───────────────────────────────────────────────
        pbar.set_postfix(
            accepted=n_accepted,
            rate=f'{n_accepted / (i + 1) * 100:.2f}%',
            best_err=f'{best_error:.2f}' if best_error < np.inf else '-',
            refresh=False
        )
        pbar.update(1)

        sim.parameters_sampling(flag_deterministic=False)
