"""Figure 3: terms of the EBM for theta, the probability of harm and their interaction, for hunting and helping.

Reads results/ebm_whale_hunt.json and results/ebm_help_others.json (written by ebm_fit.py).
- Main effects are drawn as what they are in an EBM, step functions, with their uncertainty band.
- The interaction is drawn on the actual edges of its bins (pcolormesh).
- Common scales: the four main effects share the y axis, and both interactions share a symmetric colour scale
  (red-grey-blue with 0 in grey), so that hunting and helping can be compared directly.

Usage:  python fig3_ebm_terms.py
"""
import json
import os

import numpy as np
import matplotlib.pyplot as plt

from style import (apply_style, save, panel_label, CMAP_CONTRIBUTION, COLOR_POSITIVE, COLOR_NEGATIVE, INK,
                   LINE_GREY, paths)

SOURCES = {s: os.path.join(paths.RESULTS, f'ebm_{s}.json') for s in ('whale_hunt', 'help_others')}
YLIM = (-0.5, 0.55)


def main_effect(ax, t, xlabel):
    b = np.asarray(t['edges']); s = np.asarray(t['scores'])
    lo, hi = np.asarray(t['lower']), np.asarray(t['upper'])
    x = np.repeat(b, 2)[1:-1]                       # steps
    rep = lambda v: np.repeat(v, 2)
    ax.fill_between(x, 0, rep(s), where=rep(s) >= 0, color=COLOR_POSITIVE, lw=0, step=None)
    ax.fill_between(x, 0, rep(s), where=rep(s) < 0, color=COLOR_NEGATIVE, lw=0)
    ax.fill_between(x, rep(lo), rep(hi), color='#9a9a9a', alpha=0.55, lw=0)
    ax.stairs(s, b, color=INK, lw=1.1)
    ax.axhline(0, color=LINE_GREY, lw=0.7)
    ax.set_xlim(0, 1); ax.set_ylim(*YLIM)
    ax.set_xticks(np.arange(0, 1.01, 0.2))
    ax.set_xlabel(xlabel)


def main():
    apply_style()
    for p in SOURCES.values():
        if not os.path.exists(p):
            raise FileNotFoundError(f'{p} not found: run ebm_fit.py first.')
    ebm = {k: json.load(open(v, encoding='utf-8')) for k, v in SOURCES.items()}
    inter = {k: np.asarray(e['terms']['whaling-harm-prob & theta']['scores']) for k, e in ebm.items()}
    vmax = max(np.abs(v).max() for v in inter.values())
    vmax = np.ceil(vmax * 20) / 20                  # rounded up to 0.05

    # Layout in inches: three equal square panels per row and a common colour bar
    W, H, L = 7.6, 4.9, 1.6
    fig = plt.figure(figsize=(W, H))
    xs, ys = [0.95, 2.80, 5.20], [0.55 + L + 0.75, 0.55]
    pos = lambda x, y, w=L, h=L: fig.add_axes([x / W, y / H, w / W, h / H])
    rows = [('whale_hunt', 'Hunting'), ('help_others', 'Helping')]
    letters = iter('abcdef')
    for i, (k, row) in enumerate(rows):
        t = ebm[k]['terms']
        ax1 = pos(xs[0], ys[i]); ax2 = pos(xs[1], ys[i]); ax2.sharey(ax1)
        ax3 = pos(xs[2], ys[i])
        main_effect(ax1, t['theta'], r'$\theta$')
        main_effect(ax2, t['whaling-harm-prob'], 'Probability of harm')
        ax1.set_ylabel(f'{row}\n\n' + 'Contribution')
        plt.setp(ax2.get_yticklabels(), visible=False)
        it = t['whaling-harm-prob & theta']
        im = ax3.pcolormesh(it['right_edges'], it['left_edges'], inter[k], cmap=CMAP_CONTRIBUTION,
                            vmin=-vmax, vmax=vmax, shading='flat', rasterized=True)
        ax3.set_xlim(0, 1); ax3.set_ylim(0, 1)
        ax3.set_xticks(np.arange(0, 1.01, 0.2)); ax3.set_yticks(np.arange(0, 1.01, 0.2))
        ax3.set_xlabel(r'$\theta$'); ax3.set_ylabel('Probability of harm')
        for s in ('top', 'right'):
            ax3.spines[s].set_visible(True)
        if i == 0:
            ax1.set_title(r'Main effect of $\theta$', pad=8)
            ax2.set_title('Main effect of harm', pad=8)
            ax3.set_title(r'$\theta$ × harm interaction', pad=8)
        for ax in (ax1, ax2, ax3):
            panel_label(ax, next(letters))
    cax = pos(xs[2] + L + 0.2, ys[1] + 0.4, 0.1, ys[0] + L - ys[1] - 0.8)
    cb = fig.colorbar(im, cax=cax)
    cb.set_label('Interaction contribution'); cb.outline.set_linewidth(0.6)

    notes = (f"EBM (interpret {ebm['whale_hunt']['versions']['interpret']}): "
             f"MSE {ebm['whale_hunt']['mse']:.4f} (hunting) / {ebm['help_others']['mse']:.4f} (helping); "
             f"intercepts {ebm['whale_hunt']['intercept']:.3f} (hunting) and {ebm['help_others']['intercept']:.3f} "
             f"(helping); interaction scale ±{vmax:g}.")
    save(fig, 'Fig3_EBM_terms', notes)


if __name__ == '__main__':
    main()
