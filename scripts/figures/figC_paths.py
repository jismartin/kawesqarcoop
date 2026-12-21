"""Figures C1 and C2 (Appendix C): paths to the regimes from three initial populations (EXP-029).

C1: paths to HH, HL and LL in the three interior settings.
C2: multiplicity near the regime boundaries: early lock-in (LHS experiment 569) and recurrent switching (boundary
setting). Panel (c) shows the first three random-start runs of the boundary setting, by run number, with two to
four switches of helping (switches as defined in scripts/analysis/paths_to_regimes.py).
Initial populations: random start (grey), everybody hunts and helps (blue, as HH), nobody hunts or helps (teal,
as LL).

Usage:  python figC_paths.py
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.ticker import FuncFormatter

from style import apply_style, save, panel_label, PALETTE, INK, INK_2, LINE_GREY

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'analysis'))
from paths_to_regimes import read_all, switching_table  # noqa: E402

HORIZON = 50000
IC_ORDER = ['R', 'C1', 'C0']
IC_LABEL = {'R': 'Random start', 'C1': 'Everybody hunts and helps', 'C0': 'Nobody hunts or helps'}
IC_COLOR = {'R': '#7a7a7a', 'C1': PALETTE['HH'], 'C0': PALETTE['LL']}
SETTING = {'HH': r'HH setting ($\theta$ = 0.2, harm = 0.7)', 'HL': r'HL setting ($\theta$ = 0.5, harm = 0.3)',
           'LL': r'LL setting ($\theta$ = 0.6, harm = 0.9)'}
COLUMNS = ['[run number]', '[step]', 'mean [whale-hunt] of people', 'mean [help-others] of people']


def log_axis(ax):
    ax.set_xscale('log'); ax.set_xlim(1, HORIZON + 1)
    lab = {1: '1', 10: '10', 100: '100', 1000: '1k', 10000: '10k'}
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: lab.get(int(round(v)), '')))


def runs(ax, d, x, y, color, lw=0.5, alpha=0.4):
    segs = [np.column_stack([g[x].to_numpy(), g[y].to_numpy()]) for _, g in d.groupby('run')]
    ax.add_collection(LineCollection(segs, colors=color, linewidths=lw, alpha=alpha, rasterized=True))


def ic_legend(fig, y):
    h = [plt.Line2D([], [], color=IC_COLOR[ic], lw=2, label=IC_LABEL[ic]) for ic in IC_ORDER]
    fig.legend(handles=h, loc='upper center', ncol=3, bbox_to_anchor=(0.5, y))


def fig_c1(df):
    fig, axes = plt.subplots(3, 3, figsize=(7.4, 7.6), gridspec_kw=dict(width_ratios=[1.3, 1.3, 1.0]))
    letters = iter('abcdefghi')
    for i, conf in enumerate(['HH', 'HL', 'LL']):
        d = df[df.conf == conf].assign(t=lambda z: z.tick + 1)
        for ic in IC_ORDER:
            q = d[d.ic == ic]
            runs(axes[i, 0], q, 't', 'hunt', IC_COLOR[ic])
            runs(axes[i, 1], q, 't', 'help', IC_COLOR[ic])
            runs(axes[i, 2], q, 'hunt', 'help', IC_COLOR[ic], lw=0.4, alpha=0.35)
            last = q[q.tick == q.tick.max()]
            axes[i, 2].scatter(last.hunt, last.help, s=10, color=IC_COLOR[ic], edgecolor='white', linewidth=0.4,
                               zorder=3)
        for j in range(3):
            ax = axes[i, j]
            ax.set_ylim(-0.03, 1.03); ax.axhline(0.5, color=LINE_GREY, lw=0.6, ls=':', zorder=0)
            ax.set_yticks([0, 0.5, 1])
            if j < 2:
                log_axis(ax)
            else:
                ax.set_xlim(-0.03, 1.03); ax.axvline(0.5, color=LINE_GREY, lw=0.6, ls=':', zorder=0)
                ax.set_xticks([0, 0.5, 1]); ax.set_aspect('equal', adjustable='box')
                ax.text(0.03, 0.97, 'only help', transform=ax.transAxes, fontsize=8.5, color=INK_2, va='top')
            if i < 2:
                ax.set_xticklabels([])
            panel_label(ax, next(letters))
        axes[i, 1].set_yticklabels([])
        axes[i, 0].set_ylabel('Mean propensity')
        axes[i, 2].set_ylabel('Mean helping')
        axes[i, 0].set_title(SETTING[conf], loc='left', fontsize=10, pad=14)
    for j, t in enumerate(['Hunting', 'Helping', 'Hunting–helping plane']):
        axes[0, j].annotate(t, (0.5, 1.36), xycoords='axes fraction', ha='center', weight='bold', fontsize=10)
    for j in (0, 1):
        axes[2, j].set_xlabel('Tick + 1 (log scale)')
    axes[2, 2].set_xlabel('Mean hunting')
    fig.tight_layout(rect=(0, 0, 1, 0.955), h_pad=1.8, w_pad=0.6)
    ic_legend(fig, 1.005)
    return fig


def frac_hh(d):
    return d.assign(HH=(d.hunt > 0.5) & (d.help > 0.5)).groupby(['ic', 'tick']).HH.mean()


def fig_c2(df, sw):
    fig = plt.figure(figsize=(7.4, 5.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1], hspace=0.62, wspace=0.3)
    ax_a = fig.add_subplot(gs[0, 0])
    d = df[df.conf == 'L569'].assign(t=lambda z: z.tick + 1)
    for ic in IC_ORDER:
        runs(ax_a, d[d.ic == ic], 't', 'help', IC_COLOR[ic], lw=0.45, alpha=0.35)
    log_axis(ax_a); ax_a.set_ylim(-0.03, 1.03); ax_a.axhline(0.5, color=LINE_GREY, lw=0.6, ls=':', zorder=0)
    ax_a.set_ylabel('Mean helping'); ax_a.set_xlabel('Tick + 1 (log scale)')
    ax_a.set_title('LHS exp. 569: helping locks in early', loc='left', fontsize=10)
    ax_b = fig.add_subplot(gs[0, 1])
    f = frac_hh(d)
    for ic in IC_ORDER:
        s = f.loc[ic]; ax_b.plot(s.index + 1, s.values, color=IC_COLOR[ic], lw=1.5)
    log_axis(ax_b); ax_b.set_ylim(-0.03, 1.03); ax_b.set_ylabel('Fraction of runs in HH')
    ax_b.set_xlabel('Tick + 1 (log scale)')
    ax_b.set_title('LHS exp. 569: shares fixed after ~1,000 ticks', loc='left', fontsize=10)
    q = sw[(sw.conf == 'FR') & (sw.ic == 'R') & sw.switches_help.between(2, 4)].sort_values('run').run.head(3).tolist()
    sub = gs[1, 0].subgridspec(len(q), 1, hspace=0.18)
    dfr = df[(df.conf == 'FR') & (df.ic == 'R')]
    axes_c = []
    for k, run in enumerate(q):
        ax = fig.add_subplot(sub[k]); axes_c.append(ax)
        g = dfr[dfr.run == run]
        ax.plot(g.tick, g.hunt, color=INK, lw=0.7, rasterized=True, label='hunting')
        ax.plot(g.tick, g.help, color=PALETTE['HL'], lw=0.7, rasterized=True, label='helping')
        ax.set_ylim(-0.05, 1.05); ax.set_xlim(0, HORIZON); ax.set_yticks([0, 1])
        ax.axhline(0.5, color=LINE_GREY, lw=0.6, ls=':', zorder=0)
        ax.text(1.01, 0.5, f'run {run}', transform=ax.transAxes, fontsize=8.5, color=INK_2, va='center')
        if k == 0:   # direct labels in the empty area of the first run (ticks 19k-34k, propensity > 0.4)
            ax.text(19500, 0.80, 'hunting', color=INK, fontsize=9, va='center')
            ax.text(19500, 0.42, 'helping', color=PALETTE['HL'], fontsize=9, va='center', weight='bold')
            ax.set_title('Boundary setting: three random-start runs', loc='left', fontsize=10)
        if k == len(q) // 2:
            ax.set_ylabel('Mean propensity')
        if k < len(q) - 1:
            ax.set_xticklabels([])
        else:
            ax.set_xticks([0, 10000, 20000, 30000, 40000, 50000])
            ax.set_xticklabels(['0', '10k', '20k', '30k', '40k', '50k'])
            ax.set_xlabel('Tick (linear scale, random start)')
    ax_d = fig.add_subplot(gs[1, 1])
    f = frac_hh(df[df.conf == 'FR'])
    for ic in IC_ORDER:
        s = f.loc[ic]; ax_d.plot(s.index + 1, s.values, color=IC_COLOR[ic], lw=1.2)
    log_axis(ax_d); ax_d.set_ylim(-0.03, 1.03); ax_d.set_ylabel('Fraction of runs in HH')
    ax_d.set_xlabel('Tick + 1 (log scale)')
    ax_d.set_title('Boundary setting: memory of the start fades', loc='left', fontsize=10)
    for ax, letter in zip([ax_a, ax_b, axes_c[0], ax_d], 'abcd'):
        panel_label(ax, letter, x=-0.13, y=1.06)
    ic_legend(fig, 1.01)
    fig.subplots_adjust(top=0.87, bottom=0.08, left=0.09, right=0.95)
    return fig, q


def main():
    apply_style()
    df = read_all(COLUMNS)
    sw = switching_table(df)
    n = df.groupby(['conf', 'ic']).run.nunique()
    save(fig_c1(df), 'FigC1_paths_to_regimes',
         'Runs by setting and initial population: ' + n.to_string().replace('\n', '; '))
    f2, q = fig_c2(df, sw)
    save(f2, 'FigC2_boundary_multiplicity', f'C2c: runs {q} (boundary setting, random start).')


if __name__ == '__main__':
    main()
