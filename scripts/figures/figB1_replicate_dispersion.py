"""Figure B1: between-replicate dispersion of the LHS experiments that lie between regimes.

Input: results/behaviour_clusters_by_experiment.csv (written by notebooks/lhs_analysis_clustering_behaviour.ipynb).
D = (mean over ticks of the standard deviation across replicates) / sqrt(P(1 - P)): about 0 when replicates behave
alike, about 1 when they split between the extremes. Between regimes = individual silhouette < 0.25
(26 experiments). Colour map: cividis (designed for colour-vision deficiency, monotonic lightness; different from
the blues of the propensities). Shape = assigned regime (as in Figure 4).

Usage:  python figB1_replicate_dispersion.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from style import apply_style, save, panel_label, MARKER, INK, paths


def main():
    apply_style()
    d = pd.read_csv(paths.lhs_table('behaviour_clusters_by_experiment.csv')).rename(columns={
        '(mean) average-whale-hunt': 'hunt', '(mean) average-help-others': 'help'})
    it = d[d['intermediate']]
    W, H, L = 7.2, 3.3, 2.5
    fig = plt.figure(figsize=(W, H))
    axs = [fig.add_axes([x / W, 0.6 / H, L / W, L / H]) for x in (0.75, 3.55)]
    cax = fig.add_axes([(3.55 + L + 0.2) / W, 0.6 / H, 0.1 / W, L / H])
    for ax, var, title, letter in [(axs[0], 'D_hunt', 'Dispersion of hunting', 'a'),
                                   (axs[1], 'D_help', 'Dispersion of helping', 'b')]:
        ax.scatter(d['hunt'], d['help'], s=8, color='#d4d4d4', edgecolor='none', zorder=1, rasterized=True)
        for r in ('HL', 'LL'):
            g = it[it['regime'] == r]
            sc = ax.scatter(g['hunt'], g['help'], c=g[var], cmap='cividis', vmin=0, vmax=1, s=55, marker=MARKER[r],
                            edgecolor=INK, linewidth=0.6, zorder=3)
        ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.02); ax.set_aspect('equal')
        ax.set_xticks(np.arange(0, 1.01, 0.2)); ax.set_yticks(np.arange(0, 1.01, 0.2))
        ax.set_xlabel('Mean propensity to hunt'); ax.set_title(title, pad=6)
        panel_label(ax, letter)
    axs[0].set_ylabel('Mean propensity to help'); axs[1].set_yticklabels([])
    cb = fig.colorbar(sc, cax=cax); cb.set_label('Between-replicate dispersion D'); cb.outline.set_linewidth(0.6)
    h = [Line2D([], [], ls='none', marker=MARKER[r], ms=7, mfc='#bdbdbd', mec=INK, mew=0.6,
                label=f'Intermediate, assigned to {r}') for r in ('HL', 'LL')]
    h.append(Line2D([], [], ls='none', marker='o', ms=4, mfc='#d4d4d4', mec='none', label='Other experiments'))
    fig.legend(handles=h, loc='lower center', ncol=3, bbox_to_anchor=(0.47, -0.08))
    res = it.groupby('regime')[['D_hunt', 'D_help']].agg(['min', 'median', 'max']).round(3)
    save(fig, 'FigB1_replicate_dispersion',
         f'Experiments between regimes: {len(it)}. D by assigned regime (min./median/max.):\n{res.to_string()}')


if __name__ == '__main__':
    main()
