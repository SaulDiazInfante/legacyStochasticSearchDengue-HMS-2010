# legacyStochasticSearchDengue-HMS-2010

Legacy stochastic parameter estimation for a two-strain Dengue
Host–Mosquito–Host (HMS) model fitted to Hermosillo 2010 epidemiological data.

---

## Background

This project implements a stochastic random-search algorithm to estimate
parameters of an ODE-based two-strain Dengue transmission model.
The model distinguishes classic Dengue Fever (DF) and Dengue Hemorrhagic Fever (DHF)
in a host–mosquito–host (HMS) framework.

Original code developed ca. 2018.  The search was applied to weekly incidence
data from Hermosillo, Sonora, Mexico (epidemiological year 2010).

---

## Repository structure

```
legacyStochasticSearchDengue-HMS-2010/
├── stochastic_search.py      # Core model class (ODE RHS, sampling, fitting, plots)
├── stochastic_searchPy.py    # Main runner — launches the parameter search
├── solver_test_debPy.py      # Minimal test: single ODE integration + parameter save
├── data/
│   ├── frecuency_per_week_DF.dat   # Weekly DF incidence (Hermosillo 2010)
│   └── frecuency_per_week_DHF.dat  # Weekly DHF incidence (Hermosillo 2010)
├── BestSample/               # Reference result from a previous accepted run
│   ├── parameters.yml        # Accepted parameter set
│   ├── summary.txt           # Run metrics (R₀, errors, z_max)
│   ├── fitting_plot.png      # DF/DHF fitting figure
│   ├── populations_grid.png  # Compartment trajectories
│   ├── t.npy                 # Time grid (numpy array, weeks)
│   └── solution.npy          # ODE solution (numpy array, shape n_t × 11)
├── plots/                    # Runtime output directory (auto-populated)
├── OutputParameters/         # Runtime output directory (auto-populated)
└── requirements.txt
```

---

## Model overview

State variables (11 compartments):

| Symbol     | Description                                       |
|------------|---------------------------------------------------|
| Mₛ         | Susceptible mosquitoes                            |
| M₁, M₂     | Mosquitoes infected with strain 1 / strain 2      |
| S          | Susceptible humans (naïve)                        |
| I₁, I₂     | Humans infected for the first time (DF)           |
| S₋₁        | Previously exposed humans (susceptible to DHF)    |
| Y₋₁ᶜ       | Secondary infection — classic                     |
| Y₋₁ʰ       | Secondary infection — hemorrhagic (DHF)           |
| z          | Observed DF proxy  p·(I₁ + I₂ + Y₋₁ᶜ)           |
| R          | Recovered / immune                                |

The basic reproduction number R₀ = √(R₀₁ + R₀₂) is computed analytically
at each sampled parameter set.

---

## Installation

```bash
pip install -r requirements.txt
```

A `conda` environment is recommended:

```bash
conda create -n dengue-hms python=3.10
conda activate dengue-hms
pip install -r requirements.txt
```

---

## Running the parameter search

```bash
python stochastic_searchPy.py
```

The script runs `N_SAMPLES = 1_000_000` stochastic trials.  Each accepted
sample (those satisfying the error bounds and R₀ > 1) is:

- logged to `accepted_samples.txt`
- saved as a YAML file under `OutputParameters/`
- plotted under `plots/`

The best (lowest combined DF+DHF error) sample is additionally saved to `BestSample/`.

### Acceptance criteria (configurable at top of `stochastic_searchPy.py`)

| Criterion             | Default threshold |
|-----------------------|-------------------|
| `BOUND_ERROR_FD`      | 60                |
| `BOUND_ERROR_FHD`     | 25                |
| R₀ > 1                | required          |
| z_max < 700           | required          |

---

## Quick solver test

```bash
python solver_test_debPy.py
```

Integrates the ODE once with default initial parameters and saves `parameters.yml`
in the current directory.

---

## Reference result

`BestSample/` contains a previously accepted parameter set.  See
`BestSample/summary.txt` for key metrics.

---

## Citation / acknowledgements

If you use this code, please cite the original work on Dengue HMS modelling
by S. Díaz-Infante et al.

---

Co-Authored-By: Oz <oz-agent@warp.dev>
