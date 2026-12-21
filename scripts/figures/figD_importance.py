"""Figures D1 and D2: importance of the parameters (D1, random forest; D2, EBM).

D1: same model as notebooks/lhs_analysis_interpretation.ipynb: RandomForestRegressor(n_estimators=100,
random_state=1234) inside MultiOutputRegressor, KFold(5) without shuffling, mean importance over the 5 folds.
Input: results/stationary_summary.csv.
D2: importances of the 15 terms of the EBM (results/ebm_*.json, written by ebm_fit.py).
Same order of terms for hunting and helping so that they can be compared.

Usage:  python figD_importance.py
"""
import json
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold
from sklearn.multioutput import MultiOutputRegressor

from style import apply_style, save, panel_label, INK, PAGE_WIDTH, paths

EBM = {s: os.path.join(paths.RESULTS, f'ebm_{s}.json') for s in ('whale_hunt', 'help_others')}
PARAM = ['mu-logistic-whaling-success', 'whaling-harm-prob', 'theta', 'mutation-prob', 'n-people']
NAME = {'theta': r'$\theta$', 'whaling-harm-prob': 'Harm', 'mu-logistic-whaling-success': r'$\mu$',
        'mutation-prob': r'$m$', 'n-people': r'$N$'}
# Importances of the original notebook (lhs_analysis_interpretation.ipynb), for comparison
RF_ORIGINAL = {'hunt': {'theta': 0.515997, 'whaling-harm-prob': 0.380793, 'mu-logistic-whaling-success': 0.073332,
                        'mutation-prob': 0.021128, 'n-people': 0.008750},
               'help': {'theta': 0.757362, 'whaling-harm-prob': 0.197612, 'mu-logistic-whaling-success': 0.022740,
                        'mutation-prob': 0.014200, 'n-people': 0.008085}}
BAR = '#4f6d8f'   # neutral: identity is given by the label, not by colour


def term_name(t):
    return ' × '.join(NAME[x] for x in t.split(' & '))


def bars(ax, names, values, xmax, ylabels=True):
    y = np.arange(len(names))[::-1]
    ax.barh(y, values, color=BAR, height=0.62)
    for yi, v in zip(y, values):
        ax.text(v + xmax * 0.015, yi, f'{v:.3f}', va='center', fontsize=8.5, color=INK)
    ax.set_yticks(y); ax.set_yticklabels(names if ylabels else [])
    ax.set_xlim(0, xmax); ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    ax.grid(axis='x', color='#e3e3e3', lw=0.6); ax.set_axisbelow(True)


def random_forest():
    d = pd.read_csv(paths.lhs_table('stationary_summary.csv')).sort_values('experiment').set_index('experiment')
    X = d[PARAM].values
    y = d[['(mean) average-whale-hunt', '(mean) average-help-others']].values
    imp = []
    for tr, _ in KFold(n_splits=5).split(X, y):
        m = MultiOutputRegressor(RandomForestRegressor(n_estimators=100, random_state=1234)).fit(X[tr], y[tr])
        imp.append([e.feature_importances_ for e in m.estimators_])
    imp = np.asarray(imp).mean(axis=0)           # (2 outputs, 5 parameters)
    res = {k: dict(zip(PARAM, imp[i])) for i, k in enumerate(['hunt', 'help'])}
    diff = max(abs(res[k][p] - RF_ORIGINAL[k][p]) for k in res for p in PARAM)
    return res, diff


def main():
    apply_style()
    # --- D1 ---
    res, diff = random_forest()
    order = sorted(PARAM, key=lambda p: -(res['hunt'][p] + res['help'][p]))
    fig, axs = plt.subplots(1, 2, figsize=(PAGE_WIDTH, 2.4), gridspec_kw={'wspace': 0.12})
    for ax, k, t, letter in [(axs[0], 'hunt', 'Hunting', 'a'), (axs[1], 'help', 'Helping', 'b')]:
        bars(ax, [NAME[p] for p in order], [res[k][p] for p in order], 0.9, ylabels=(k == 'hunt'))
        ax.set_title(t, pad=6); ax.set_xlabel('Importance (mean decrease in impurity)')
        panel_label(ax, letter, x=-0.03 if k == 'help' else -0.12)
    notes = (f'Random forest (scikit-learn); maximum difference with the importances of the original notebook: '
             f'{diff:.4f}. ' + '; '.join(f'{k}: ' + ', '.join(f'{p} {res[k][p]:.3f}' for p in order) for k in res))
    save(fig, 'FigD1_RF_importance', notes)
    # --- D2 ---
    for p in EBM.values():
        if not os.path.exists(p):
            raise FileNotFoundError(f'{p} not found: run ebm_fit.py first.')
    e = {k: json.load(open(v, encoding='utf-8'))['importances'] for k, v in EBM.items()}
    terms = sorted(e['whale_hunt'], key=lambda t: -(e['whale_hunt'][t] + e['help_others'][t]))
    fig, axs = plt.subplots(1, 2, figsize=(PAGE_WIDTH, 4.2), gridspec_kw={'wspace': 0.12})
    for ax, k, t, letter in [(axs[0], 'whale_hunt', 'Hunting', 'a'), (axs[1], 'help_others', 'Helping', 'b')]:
        bars(ax, [term_name(x) for x in terms], [e[k][x] for x in terms], 0.37, ylabels=(k == 'whale_hunt'))
        ax.set_title(t, pad=6); ax.set_xlabel('Importance (mean |contribution|)')
        panel_label(ax, letter, x=-0.03 if k == 'help_others' else -0.2)
    save(fig, 'FigD2_EBM_importance',
         '; '.join(f'{k}: ' + ', '.join(f'{x} {e[k][x]:.3f}' for x in terms[:4]) for k in e))


if __name__ == '__main__':
    main()
