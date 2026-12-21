"""Figure E1: robustness of the effect of redistribution. Propensity to hunt over theta x harm with and without
redistribution, for different mu and m.

Data (model/kawesqar_v02.nlogo):
- Baseline (mu = 0.5, m = 0.01): EXP-012, grid at steps of 0.05 -> only the cells on the 0.1 grid (3 replicates).
- mu = 0.25 (easier hunts):  EXP-015, steps of 0.1, 2 replicates.
- mu = 0.75 (harder hunts):  EXP-016, steps of 0.1, 2 replicates.
- m = 0.05 (more mutation):  EXP-017, steps of 0.1, 2 replicates.
N = 200 in all. Same encoding as Figure 2.

Usage:  python figE1_robustness.py
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D

from style import (apply_style, save, panel_label, threshold_edges, read_behaviorspace, CMAP_PROPENSITY, INK,
                   PAGE_WIDTH, paths)

COLUMNS = [('EXP-012', 'Baseline\n' + r'($\mu$ = 0.5, $m$ = 0.01)'), ('EXP-015', r'$\mu$ = 0.25' + '\n(easier hunts)'),
           ('EXP-016', r'$\mu$ = 0.75' + '\n(harder hunts)'), ('EXP-017', r'$m$ = 0.05' + '\n(more mutation)')]
STEP, SUCCESS_THRESHOLD = 0.1, 0.10


def main():
    apply_style()
    th = np.round(np.arange(0, 1 + 1e-9, STEP), 4)
    edges = np.concatenate([th - STEP / 2, [th[-1] + STEP / 2]])
    halo = [pe.Stroke(linewidth=3.0, foreground=INK), pe.Normal()]
    DASH = (0, (3.0, 2.0))
    fig, axs = plt.subplots(2, 4, figsize=(PAGE_WIDTH + 0.4, 4.1), sharex=True, sharey=True,
                            gridspec_kw={'wspace': 0.2, 'hspace': 0.08})
    summary = []
    for j, (exp, title) in enumerate(COLUMNS):
        d = read_behaviorspace(paths.netlogo_table(exp))
        d = d[np.isclose((d['theta'] / STEP) % 1, 0) | np.isclose((d['theta'] / STEP) % 1, 1)]
        d = d[np.isclose((d['harm'] / STEP) % 1, 0) | np.isclose((d['harm'] / STEP) % 1, 1)]
        for i, net in enumerate([True, False]):
            g = d[d['net'] == net].groupby(['harm', 'theta'])
            hunt = g['hunt'].mean().unstack().reindex(index=th, columns=th)
            succ = g['succ'].mean().unstack().reindex(index=th, columns=th)
            lo = g['hunt'].min().unstack().reindex(index=th, columns=th)
            hi = g['hunt'].max().unstack().reindex(index=th, columns=th)
            assert hunt.notna().all().all(), (exp, net)
            ax = axs[i, j]
            im = ax.pcolormesh(edges, edges, hunt.values, cmap=CMAP_PROPENSITY, vmin=0, vmax=1, shading='flat',
                               rasterized=True)
            threshold_edges(ax, hunt.values, edges, edges, 0.5, colors=INK, linewidths=1.0)
            threshold_edges(ax, succ.values, edges, edges, SUCCESS_THRESHOLD, valid=hunt.values > 0.5, colors='white',
                            linewidths=1.7, linestyles=[DASH], path_effects=halo, zorder=4)
            yy, xx = np.where((lo.values < 0.5) & (hi.values > 0.5))
            ax.scatter(th[xx], th[yy], s=8, facecolor='white', edgecolor=INK, linewidth=0.6, zorder=5)
            ax.set_xlim(edges[0], edges[-1]); ax.set_ylim(edges[0], edges[-1]); ax.set_aspect('equal')
            ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
            for s in ('top', 'right'):
                ax.spines[s].set_visible(True)
            letter = 'abcdefgh'[4 * i + j]
            if i == 0:
                ax.set_title(f'({letter}) ' + title, fontsize=9.5, pad=6)
            else:
                panel_label(ax, letter)
            if i == 1:
                ax.set_xlabel(r'$\theta$')
            if j == 0:
                ax.set_ylabel(('With redistribution' if net else 'Without redistribution') + '\n\nProbability of harm')
            high = hunt.loc[hunt.index >= 0.5]
            summary.append(f'{exp} redistribution={net}: hunting > 0.5 in {100 * (hunt.values > 0.5).mean():.1f}% '
                           f'of the grid; cells with harm >= 0.5 and theta > 0: '
                           f'{int((high.loc[:, high.columns > 0].values > 0.5).sum())}')
    cb = fig.colorbar(im, ax=axs, shrink=0.8, pad=0.02, aspect=25)
    cb.set_label('Mean propensity to hunt'); cb.outline.set_linewidth(0.6)
    halo_l = [pe.Stroke(linewidth=3.0, foreground=INK), pe.Normal()]
    legend = [Line2D([], [], color=INK, lw=1.0, label='Propensity = 0.5'),
              Line2D([], [], color='white', lw=1.7, ls=DASH, path_effects=halo_l,
                     label=f'Expected hunt success = {SUCCESS_THRESHOLD:g}'),
              Line2D([], [], ls='none', marker='o', ms=4, mfc='white', mec=INK, mew=0.6,
                     label='Replicates on both sides of 0.5')]
    fig.legend(handles=legend, loc='lower center', ncol=3, bbox_to_anchor=(0.45, -0.04), handlelength=3.2,
               columnspacing=1.8)
    save(fig, 'FigE1_robustness', '\n'.join(summary))


if __name__ == '__main__':
    main()
