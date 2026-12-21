"""Figure 4: behavioural regimes HH / HL / LL of the Latin hypercube (LHS).

Input: results/behaviour_clusters_by_experiment.csv (written by notebooks/lhs_analysis_clustering_behaviour.ipynb):
Ward partition with k = 3 on the mean propensities to hunt and to help only, for the 1,000 LHS experiments.
Experiments between regimes: individual silhouette < 0.25.
(a) parameter space theta x probability of harm (mu, m and N vary across the design); (b) behavioural space.

Usage:  python fig4_regimes.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from style import apply_style, save, panel_label, PALETTE, MARKER, LABEL, INK, PAGE_WIDTH, paths

LEGEND = {'HH': 'HH: high hunting, high helping',
          'HL': 'HL: high hunting, low helping',
          'LL': 'LL: low cooperation with transient bursts'}
ORDER = ['HH', 'HL', 'LL']


def main():
    apply_style()
    d = pd.read_csv(paths.lhs_table('behaviour_clusters_by_experiment.csv')).rename(columns={
        '(mean) average-whale-hunt': 'hunt', '(mean) average-help-others': 'help', 'whaling-harm-prob': 'harm'})
    assert len(d) == 1000 and set(d['regime']) == set(ORDER)
    n = d['regime'].value_counts()
    n_int = int(d['intermediate'].sum())

    fig, axs = plt.subplots(1, 2, figsize=(PAGE_WIDTH, 3.75), gridspec_kw={'wspace': 0.32})
    panels = [(axs[0], 'theta', 'harm', LABEL['theta'], LABEL['harm'], 'Parameter space'),
              (axs[1], 'hunt', 'help', 'Mean propensity to hunt', 'Mean propensity to help', 'Behavioural space')]
    for ax, x, y, xl, yl, title in panels:
        for r in ORDER:                                   # fixed order; intermediate experiments on top
            g = d[d['regime'] == r]
            ax.scatter(g[x], g[y], s=16, marker=MARKER[r], facecolor=PALETTE[r], edgecolor='white',
                       linewidth=0.4, zorder=2)
        g = d[d['intermediate']]
        for r in ORDER:
            h = g[g['regime'] == r]
            ax.scatter(h[x], h[y], s=16, marker=MARKER[r], facecolor=PALETTE[r], edgecolor='white',
                       linewidth=0.4, zorder=3)
        ax.scatter(g[x], g[y], s=55, marker='o', facecolor='none', edgecolor=INK, linewidth=1.0, zorder=4)
        ax.set_xlim(-0.03, 1.03); ax.set_ylim(-0.03, 1.03)
        ax.set_xticks(np.arange(0, 1.01, 0.2)); ax.set_yticks(np.arange(0, 1.01, 0.2))
        ax.set_aspect('equal')
        ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(title, pad=8)
    panel_label(axs[0], 'a'); panel_label(axs[1], 'b')

    legend = [Line2D([], [], ls='none', marker=MARKER[r], ms=6.5, mfc=PALETTE[r], mec='white', mew=0.4,
                     label=f'{LEGEND[r]} ({n[r]})') for r in ORDER]
    legend.append(Line2D([], [], ls='none', marker='o', ms=7.5, mfc='none', mec=INK, mew=1.0,
                         label=f'Between regimes: silhouette < 0.25 ({n_int})'))
    fig.legend(handles=legend, loc='lower center', ncol=2, bbox_to_anchor=(0.5, -0.1), columnspacing=2.0,
               handletextpad=0.5)

    notes = (f'Counts: HH {n["HH"]}, HL {n["HL"]}, LL {n["LL"]}; between regimes {n_int} '
             f'(HL {int(g[g.regime == "HL"].shape[0])}, LL {int(g[g.regime == "LL"].shape[0])}); '
             f'changed with respect to the original clustering {int(d["changed"].sum())}. '
             f'LL with hunting > 0.5: {int(((d.regime == "LL") & (d.hunt > 0.5)).sum())} '
             f'(max. {d.loc[d.regime == "LL", "hunt"].max():.2f}).')
    save(fig, 'Fig4_regimes', notes)


if __name__ == '__main__':
    main()
