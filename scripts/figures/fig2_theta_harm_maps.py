"""Figure 2: stationary propensities to hunt and to help over theta and the probability of harm, with and without
redistribution.

Data: EXP-012 (direct sweep; 21 x 21 grid at steps of 0.05; mu = 0.5; m = 0.01; N = 200; 50,000 ticks;
3 replicates per cell and variant). Variables: mean of the last 1,000 ticks (mean-last hist-hunt / hist-help /
hist-success-prob).
- Cells: mean of the 3 replicates.
- Thin solid line: propensity = 0.5 (majority), along cell edges (no interpolation or smoothing).
- Dashed line: expected success of a hunt = 0.1, only between cells in which most agents hunt. Above it hunts
  almost never succeed and hunting is sustained by the social payoff alone.
- Dots: cells whose replicates lie on both sides of 0.5.

Usage:  python fig2_theta_harm_maps.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe

from style import apply_style, save, panel_label, threshold_edges, CMAP_PROPENSITY, LABEL, INK, PAGE_WIDTH, paths

SUCCESS_THRESHOLD = 0.10


def load():
    d = pd.read_csv(paths.netlogo_table('EXP-012'), skiprows=6).rename(columns={
        'whaling-harm-prob': 'harm', 'safety-net?': 'net', 'mean-last hist-hunt': 'hunt',
        'mean-last hist-help': 'help', 'mean-last hist-success-prob': 'succ'})
    d['net'] = d['net'].astype(str).str.lower() == 'true'
    c = (d.groupby(['net', 'theta', 'harm'])
           .agg(hunt=('hunt', 'mean'), help=('help', 'mean'), succ=('succ', 'mean'),
                hunt_min=('hunt', 'min'), hunt_max=('hunt', 'max'),
                help_min=('help', 'min'), help_max=('help', 'max'), n=('hunt', 'size'))
           .reset_index())
    assert (c['n'] == 3).all() and c.groupby('net').size().eq(441).all()
    return c


def grid(g, var):
    return g.pivot(index='harm', columns='theta', values=var).sort_index().sort_index(axis=1)


def main():
    apply_style()
    c = load()
    step = 0.05
    th = np.round(np.arange(0, 1 + 1e-9, step), 2)
    edges = np.concatenate([th - step / 2, [th[-1] + step / 2]])

    fig, axs = plt.subplots(2, 2, figsize=(PAGE_WIDTH, 6.4), sharex=True, sharey=True,
                            gridspec_kw={'hspace': 0.16, 'wspace': 0.08})
    # success line: white dashes with a dark outline, legible on dark blue and on white
    halo = [pe.Stroke(linewidth=3.2, foreground=INK), pe.Normal()]
    DASH = (0, (3.2, 2.2))
    variants = [(True, 'With redistribution'), (False, 'Without redistribution')]
    variables = [('hunt', 'Hunting'), ('help', 'Helping')]

    for j, (net, title) in enumerate(variants):
        g = c[c['net'] == net]
        success = grid(g, 'succ').values
        majority_hunting = grid(g, 'hunt').values > 0.5   # success is marked only where most agents hunt
        for i, (var, row) in enumerate(variables):
            ax = axs[i, j]
            z = grid(g, var)
            im = ax.pcolormesh(edges, edges, z.values, cmap=CMAP_PROPENSITY, vmin=0, vmax=1,
                               shading='flat', rasterized=True)
            # Boundaries along cell edges: no interpolation or smoothing (each cell = 3 simulated replicates)
            threshold_edges(ax, z.values, edges, edges, 0.5, colors=INK, linewidths=1.0)
            threshold_edges(ax, success, edges, edges, SUCCESS_THRESHOLD, valid=majority_hunting,
                            colors='white', linewidths=1.8, linestyles=[DASH], path_effects=halo, zorder=4)
            lo, hi = grid(g, f'{var}_min'), grid(g, f'{var}_max')
            yy, xx = np.where((lo.values < 0.5) & (hi.values > 0.5))
            ax.scatter(th[xx], th[yy], s=9, facecolor='white', edgecolor=INK, linewidth=0.7, zorder=5)
            ax.set_xlim(edges[0], edges[-1]); ax.set_ylim(edges[0], edges[-1])
            ax.set_xticks(np.arange(0, 1.01, 0.2)); ax.set_yticks(np.arange(0, 1.01, 0.2))
            ax.set_aspect('equal')
            for s in ('top', 'right'):
                ax.spines[s].set_visible(True)
            if i == 0:
                ax.set_title(title, pad=8)
            if i == 1:
                ax.set_xlabel(LABEL['theta'])
            if j == 0:
                ax.set_ylabel(f'{row}\n\n' + LABEL['harm'])
            panel_label(ax, 'abcd'[2 * i + j])

    cb = fig.colorbar(im, ax=axs, shrink=0.75, pad=0.03, aspect=28)
    cb.set_label('Mean propensity (last 1,000 ticks)')
    cb.outline.set_linewidth(0.6)
    cb.set_ticks(np.arange(0, 1.01, 0.2))

    legend = [
        Line2D([], [], color=INK, lw=1.0, label='Propensity = 0.5'),
        Line2D([], [], color='white', lw=1.8, ls=DASH, path_effects=halo,
               label=f'Expected hunt success = {SUCCESS_THRESHOLD:g}'),
        Line2D([], [], ls='none', marker='o', ms=4, mfc='white', mec=INK, mew=0.7,
               label='Replicates on both sides of 0.5'),
    ]
    fig.legend(handles=legend, loc='lower center', ncol=3, bbox_to_anchor=(0.45, -0.035),
               columnspacing=1.8, handlelength=3.4)

    w = c[c['net']]
    notes = (f"Hunting > 0.5 in {100 * (w.hunt > 0.5).mean():.1f}% (with redistribution) and "
             f"{100 * (c[~c['net']].hunt > 0.5).mean():.1f}% (without) of the grid.")
    save(fig, 'Fig2_theta_harm_maps', notes)


if __name__ == '__main__':
    main()
