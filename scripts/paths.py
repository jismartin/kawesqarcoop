"""Shared paths and experiment names for the scripts of this repository.

Simulation outputs and derived tables are not stored in the repository. By default they are read from and written
to ``<repository>/results`` (ignored by git); set the environment variable ``KAWESQAR_RESULTS`` to use another
folder. Figures are written to ``<repository>/figures/revision`` (``KAWESQAR_FIGURES`` to change it).

Layout of the results folder:

    results/netlogo/<experiment>.csv     BehaviorSpace table of each experiment of model/kawesqar_v02.nlogo,
                                         written by scripts/run_behaviorspace.py
    results/stationary_summary.csv       per-experiment summary of the Latin hypercube (LHS) runs, written by
    results/behaviour_clusters_by_experiment.csv   notebooks/lhs_analysis_clustering_behaviour.ipynb
    results/ebm_whale_hunt.json          EBM terms, written by scripts/figures/ebm_fit.py
    results/ebm_help_others.json
    results/analysis/                    tables and summaries written by scripts/analysis/*.py
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(REPO, 'model', 'kawesqar_v02.nlogo')
RESULTS = os.environ.get('KAWESQAR_RESULTS', os.path.join(REPO, 'results'))
NETLOGO = os.path.join(RESULTS, 'netlogo')
ANALYSIS = os.path.join(RESULTS, 'analysis')
FIGURES = os.environ.get('KAWESQAR_FIGURES', os.path.join(REPO, 'figures', 'revision'))

# BehaviorSpace experiments of model/kawesqar_v02.nlogo used in the article (Appendix B, Table B1)
EXPERIMENTS = {
    'EXP-012': 'EXP-012_direct-sweep_net-on-off',          # Figure 2; Appendix E
    'EXP-013': 'EXP-013_focal-points_net-on-off',          # Results (focal points)
    'EXP-014': 'EXP-014_no-hunting-premium',               # Results
    'EXP-015': 'EXP-015_easier-hunts_mu025',               # Results; Appendix E
    'EXP-016': 'EXP-016_harder-hunts_mu075',               # Appendix E
    'EXP-017': 'EXP-017_higher-mutation_m005',             # Appendix E
    'EXP-025': 'EXP-025_uniform-compression_social-gap',   # Appendix F
    'EXP-028': 'EXP-028_egalitarian-specification',        # Appendix F
}
# Paths to the regimes (Appendix C): 3 initial populations x 5 parameter settings = 15 experiments
INITIAL_POPULATIONS = ['R', 'C1', 'C0']      # random, everybody hunts and helps, nobody hunts or helps
SETTINGS = ['HH', 'HL', 'LL', 'FR', 'L569']  # interior HH, HL, LL settings, boundary setting, LHS experiment 569
for _ic in INITIAL_POPULATIONS:
    for _s in SETTINGS:
        EXPERIMENTS[f'EXP-029 {_ic}-{_s}'] = f'EXP-029_paths_{_ic}-{_s}'


def netlogo_table(exp):
    """Path of the BehaviorSpace table of an experiment ('EXP-012', 'EXP-029 R-HH' or the full name)."""
    name = EXPERIMENTS.get(exp, exp)
    path = os.path.join(NETLOGO, f'{name}.csv')
    if not os.path.exists(path):
        raise FileNotFoundError(f'{path} not found. Run the experiment first:\n'
                                f'    python scripts/run_behaviorspace.py {name}')
    return path


def lhs_table(name):
    """Path of a table derived from the LHS runs (written by the notebooks)."""
    path = os.path.join(RESULTS, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f'{path} not found. It is written by notebooks/lhs_analysis_clustering_behaviour.ipynb '
                                'from the raw output of the Latin hypercube runs (see README).')
    return path
