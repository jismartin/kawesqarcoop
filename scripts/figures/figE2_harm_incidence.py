"""Figure E2: incidence of harm per tick, as the fraction of the population harmed in each tick.

Data: EXP-012 (theta x harm grid at steps of 0.05; mu = 0.5; m = 0.01; N = 200; 3 replicates per cell and
variant). hist-disabled = fraction of the whole population harmed in the tick; mean of the last 1,000 ticks.
(a, b) mean per cell with and without redistribution; (c) observed against expected (probability of harm x mean
propensity to hunt) for each run.

Usage:  python figE2_harm_incidence.py
"""
import numpy as np
import matplotlib.pyplot as plt

from style import (apply_style, save, panel_label, read_behaviorspace, CMAP_HARM, LABEL, INK, PALETTE, paths)

STEP = 0.05


def main():
    apply_style()
    d = read_behaviorspace(paths.netlogo_table('EXP-012'))
    th = np.round(np.arange(0, 1 + 1e-9, STEP), 4)
    edges = np.concatenate([th - STEP / 2, [th[-1] + STEP / 2]])
    W, H, L = 8.0, 2.75, 1.75
    fig = plt.figure(figsize=(W, H))
    pos = lambda x, w=L: fig.add_axes([x / W, 0.55 / H, w / W, L / H])
    ax1, ax2 = pos(0.55), pos(2.5)
    cax = fig.add_axes([(2.5 + L + 0.1) / W, 0.55 / H, 0.08 / W, L / H])
    ax3 = pos(5.95)
    for ax, net, title, letter in [(ax1, True, 'With redistribution', 'a'), (ax2, False, 'Without redistribution', 'b')]:
        z = d[d['net'] == net].groupby(['harm', 'theta'])['disabled'].mean().unstack().reindex(index=th, columns=th)
        im = ax.pcolormesh(edges, edges, z.values, cmap=CMAP_HARM, vmin=0, vmax=1, shading='flat', rasterized=True)
        ax.set_xlim(edges[0], edges[-1]); ax.set_ylim(edges[0], edges[-1]); ax.set_aspect('equal')
        ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
        for s in ('top', 'right'):
            ax.spines[s].set_visible(True)
        ax.set_title(title, fontsize=10, pad=6); ax.set_xlabel(r'$\theta$')
        panel_label(ax, letter)
    ax1.set_ylabel(LABEL['harm']); ax2.set_yticklabels([])
    cb = fig.colorbar(im, cax=cax); cb.set_label('Fraction harmed per tick'); cb.outline.set_linewidth(0.6)
    cb.set_ticks([0, 0.25, 0.5, 0.75, 1])

    expected = d['harm'] * d['hunt']
    for net, mk in [(True, 'o'), (False, 's')]:
        k = d['net'] == net
        ax3.scatter(expected[k], d.loc[k, 'disabled'], s=6, marker=mk, facecolor=PALETTE['HH'] if net else PALETTE['HL'],
                    edgecolor='none', alpha=0.6, label='With redistribution' if net else 'Without redistribution',
                    rasterized=True)
    ax3.plot([0, 1], [0, 1], color=INK, lw=0.9, zorder=0)
    ax3.set_xlim(0, 1); ax3.set_ylim(0, 1); ax3.set_aspect('equal')
    ax3.set_xticks([0, 0.5, 1]); ax3.set_yticks([0, 0.5, 1])
    ax3.set_xlabel('Expected: harm × hunting'); ax3.set_ylabel('Observed fraction harmed')
    ax3.set_title('Observed vs expected', fontsize=10, pad=6)
    ax3.legend(loc='upper left', markerscale=2, handletextpad=0.2, borderaxespad=0.2, fontsize=8)
    panel_label(ax3, 'c')

    m = expected > 0.05
    r = d.loc[m, 'disabled'] / expected[m]
    w = d[d['net']].groupby(['harm', 'theta'])['disabled'].mean()
    w_low = d[d['net'] & (d.harm < 0.5)].groupby(['harm', 'theta'])['disabled'].mean()
    notes = (f'With redistribution: fraction harmed from {w.min():.3f} to {w.max():.3f} (median per cell '
             f'{w.median():.3f}); max. with harm < 0.5: {w_low.max():.3f}. Observed/expected in {int(m.sum())} runs '
             f'with expected > 0.05: median {r.median():.3f} (min. {r.min():.3f}, max. {r.max():.3f}).')
    save(fig, 'FigE2_harm_incidence', notes)


if __name__ == '__main__':
    main()
