"""Figures F1 and F2: structure of social payoffs, as theta x harm regime maps.

F1: egalitarian specification (EXP-028). The social payoff depends on sharing; p = residual premium for hunting
    (rows) and s = sanction on not sharing (columns). Grid at steps of 0.1; 3 replicates.
F2: uniform compression of the social payoffs (EXP-025). social-gap d: means 0.5 - d, 0.5, 0.5 + d
    (d = 0.30 is the published model). Grid at steps of 0.05; 3 replicates.
Both with redistribution, mu = 0.5, m = 0.01, N = 200. Regime of each cell by majority (threshold 0.5) of the
mean of the replicates; dot = replicates in different regimes. "Helping only" is hatched (no fourth colour passes
the colour-vision check together with the other three).

Usage:  python figF_social_payoffs.py
"""
import numpy as np
import matplotlib.pyplot as plt

from style import (apply_style, save, read_behaviorspace, regime_cells, regime_map, regime_legend, PAGE_WIDTH,
                   paths)

LETTERS = 'abcdefghijklmnop'


def pct(c, r):
    return 100 * (c['regime'] == r).mean()


def egalitarian():
    d = read_behaviorspace(paths.netlogo_table('EXP-028'))
    c = regime_cells(d, ['p', 's'])
    P, S = [0.0, 0.05, 0.1], [0.3, 0.2, 0.1, 0.0]
    fig, axs = plt.subplots(3, 4, figsize=(PAGE_WIDTH, 6.2), sharex=True, sharey=True,
                            gridspec_kw={'wspace': 0.16, 'hspace': 0.32})
    notes = []
    for i, p in enumerate(P):
        for j, s in enumerate(S):
            ax = axs[i, j]
            cc = c[np.isclose(c['p'], p) & np.isclose(c['s'], s)]
            assert len(cc) == 121 and (cc['n'] == 3).all()
            regime_map(ax, cc, 0.1)
            ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
            ax.set_title(f'({LETTERS[4 * i + j]}) HH {pct(cc, "HH"):.0f}%', fontsize=9, pad=4)
            if i == 2:
                ax.set_xlabel(r'$\theta$')
            if j == 0:
                ax.set_ylabel(('Premium ' if i == 0 else '') + f'$p$ = {p:g}\n\nHarm')
            if i == 0:
                ax.annotate(f'$s$ = {s:g}', xy=(0.5, 1.2), xycoords='axes fraction', ha='center', fontsize=10)
            notes.append(f'p={p:g} s={s:g}: ' + ', '.join(f'{r} {pct(cc, r):.1f}%' for r in ['HH', 'HL', 'LH', 'LL'])
                         + f'; split cells {int(cc["split"].sum())}')
    fig.text(0.52, 0.965, 'Sanction on not sharing ($s$)', ha='center', fontsize=10)
    fig.legend(handles=regime_legend(), loc='lower center', ncol=3, bbox_to_anchor=(0.5, -0.05))
    save(fig, 'FigF1_egalitarian', '\n'.join(notes))


def compression():
    d = read_behaviorspace(paths.netlogo_table('EXP-025'))
    c = regime_cells(d, ['gap'])
    G = [0.30, 0.20, 0.10, 0.05]
    fig, axs = plt.subplots(1, 4, figsize=(PAGE_WIDTH, 2.45), sharey=True, gridspec_kw={'wspace': 0.22})
    notes = []
    for j, g in enumerate(G):
        ax = axs[j]
        cc = c[np.isclose(c['gap'], g)]
        assert len(cc) == 441 and (cc['n'] == 3).all()
        regime_map(ax, cc, 0.05, dot_size=5)
        ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
        means = f'{0.5 - g:.2f} / 0.5 / {0.5 + g:.2f}'
        ax.set_title(f'({LETTERS[j]}) $d$ = {g:.2f}' + (' (baseline)' if g == 0.30 else '') +
                     f'\nHH {pct(cc, "HH"):.0f}%', fontsize=9, pad=4)
        ax.set_xlabel(r'$\theta$')
        notes.append(f'd={g:.2f} (means {means}): ' + ', '.join(f'{r} {pct(cc, r):.1f}%' for r in ['HH', 'HL', 'LH', 'LL'])
                     + f'; split cells {int(cc["split"].sum())}')
    axs[0].set_ylabel('Probability of harm')
    fig.legend(handles=regime_legend(include_lh=False), loc='lower center', ncol=2, bbox_to_anchor=(0.5, -0.18))
    save(fig, 'FigF2_uniform_compression', '\n'.join(notes))


if __name__ == '__main__':
    apply_style()
    egalitarian()
    compression()
