"""Fit the explainable boosting machine (EBM) surrogate models and export their terms to JSON (Figure 3, Figure D2).

Same model as notebooks/lhs_analysis_interpretation.ipynb: ExplainableBoostingRegressor(random_state=1234,
smoothing_rounds=5000) fitted to the per-experiment means of the last 1,000 ticks of the 1,000 LHS experiments
(predictors: the five parameters; outputs: (mean) average-whale-hunt and (mean) average-help-others).

Input:  results/stationary_summary.csv (written by notebooks/lhs_analysis_clustering_behaviour.ipynb)
Output: results/ebm_whale_hunt.json, results/ebm_help_others.json

Checked with interpret 0.7.8: MSE 0.0077 (hunting) and 0.0049 (helping), and the importances of the 15 terms equal
those of the original notebook to three decimals.

Usage:  python ebm_fit.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from interpret.glassbox import ExplainableBoostingRegressor
from sklearn.metrics import mean_squared_error
import interpret
import sklearn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402

NAMES = ['mu-logistic-whaling-success', 'whaling-harm-prob', 'theta', 'mutation-prob', 'n-people']
OUTPUTS = {'whale_hunt': '(mean) average-whale-hunt', 'help_others': '(mean) average-help-others'}
MSE_ORIGINAL = {'whale_hunt': 0.0077, 'help_others': 0.0049}


def term_name(t):
    for k, n in enumerate(NAMES):
        t = t.replace(f'feature_{k:04d}', n)
    return t


def main():
    d = pd.read_csv(paths.lhs_table('stationary_summary.csv')).sort_values('experiment').set_index('experiment')
    assert list(d.columns[:5]) == NAMES and len(d) == 1000
    X = d[NAMES].values
    os.makedirs(paths.RESULTS, exist_ok=True)
    for tag, col in OUTPUTS.items():
        path = os.path.join(paths.RESULTS, f'ebm_{tag}.json')
        y = d[col].values
        m = ExplainableBoostingRegressor(random_state=1234, smoothing_rounds=5000).fit(X, y)
        mse = mean_squared_error(y, m.predict(X))
        if round(mse, 4) != MSE_ORIGINAL[tag]:
            print(f'WARNING: {tag} MSE {mse:.4f} differs from the original {MSE_ORIGINAL[tag]} '
                  f'(interpret {interpret.__version__})')
        g = m.explain_global()
        terms = [term_name(t) for t in g.feature_names]
        out = {'output': col, 'mse': mse, 'intercept': float(m.intercept_),
               'versions': {'interpret': interpret.__version__, 'scikit-learn': sklearn.__version__},
               'importances': dict(zip(terms, map(float, g.data()['scores']))), 'terms': {}}
        for i, t in enumerate(terms):
            dt = g.data(i)
            if ' & ' in t:
                out['terms'][t] = {'left_edges': list(map(float, dt['left_names'])),
                                   'right_edges': list(map(float, dt['right_names'])),
                                   'scores': np.asarray(dt['scores'], float).tolist()}
            else:
                out['terms'][t] = {'edges': list(map(float, dt['names'])),
                                   'scores': list(map(float, dt['scores'])),
                                   'lower': list(map(float, dt['lower_bounds'])),
                                   'upper': list(map(float, dt['upper_bounds']))}
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(out, f)
        print(tag, 'MSE %.4f' % mse, '->', path)


if __name__ == '__main__':
    main()
