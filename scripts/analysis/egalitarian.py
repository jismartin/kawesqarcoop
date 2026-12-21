"""Appendix F: egalitarian specification of the social payoffs (EXP-028).

The social payoff depends on sharing: mean 0.5 + p for agents who hunt and share, 0.5 for those who share without
hunting and 0.5 - s for those who do not share (p = residual premium for hunting, s = sanction on not sharing).
p in {0, 0.05, 0.1} x s in {0.3, 0.2, 0.1, 0}, theta x harm grid at steps of 0.1, 3 replicates, redistribution on,
N = 200, mu = 0.5, m = 0.01, 50,000 ticks. Majority behaviour: mean over replicates > 0.5. In drift zones the
range of the replicates matters more than the mean.

Writes, in results/analysis/egalitarian/:
  cells.csv       one row per (p, s) x theta x harm: mean, min and max over replicates
  frontiers.csv   largest theta with majority hunting / sharing at each level of harm, per condition
  regimes.csv     share of the grid in each regime, per condition
  summary.md      the same tables, and the check of p = 0, s = 0.3 against EXP-014 (no hunting premium)

Usage:  python egalitarian.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402

RENAME = {'whaling-harm-prob': 'harm', 'hunt-premium': 'p', 'sharing-sanction': 's',
          'mean-last hist-hunt': 'hunt', 'mean-last hist-help': 'help', 'run-seed': 'seed'}
SEED_OFFSET = 1102000000   # setup of EXP-028: setup-seeded (1102000000 + behaviorspace-run-number)
OUT = os.path.join(paths.ANALYSIS, 'egalitarian')


def read_table(path, seed_offset=None):
    d = pd.read_csv(path, skiprows=6).rename(columns=RENAME)
    if 'seed' not in d and seed_offset is not None:   # tables written before run-seed was recorded
        d['seed'] = seed_offset + d['[run number]']
    for c in ['theta', 'harm', 'p', 's']:
        if c in d:
            d[c] = d[c].astype(float).round(4)
    return d


def main():
    os.makedirs(OUT, exist_ok=True)
    d = read_table(paths.netlogo_table('EXP-028'), SEED_OFFSET)
    keys = ['p', 's', 'theta', 'harm']
    g = d.groupby(keys)
    cells = g[['hunt', 'help']].agg(['mean', 'min', 'max', 'count'])
    cells.columns = ['_'.join(c) for c in cells.columns]
    cells = cells.reset_index()
    cells.to_csv(os.path.join(OUT, 'cells.csv'), index=False)

    L = ['# Egalitarian specification (EXP-028)', '',
         f'Runs: {len(d)}; replicates per cell: {int(cells.hunt_count.min())}-{int(cells.hunt_count.max())}; '
         f'seeds {d.seed.min()}-{d.seed.max()} (unique: {d.seed.is_unique}).',
         'Fixed: ' + ', '.join(f'{c} {sorted(d[c].astype(str).unique())}' for c in
                               ['egalitarian?', 'safety-net?', 'n-people', 'mu-logistic-whaling-success',
                                'mutation-prob', '[step]'] if c in d) + '.', '',
         'Cell = mean over replicates. hunt / help = propensities, last 1,000 ticks.', '']
    conds = cells[['p', 's']].drop_duplicates().sort_values(['s', 'p'], ascending=[False, True]).values
    for p, s in conds:
        c = cells[(cells.p == p) & (cells.s == s)]
        L += [f'## p = {p:g}, s = {s:g}  (hunt and share {0.5 + p:.2f}; share only 0.50; '
              f'hunt only / neither {0.5 - s:.2f})', '',
              f'Cells with majority hunting: {(c.hunt_mean > 0.5).sum()} of {len(c)}; '
              f'majority sharing: {(c.help_mean > 0.5).sum()} of {len(c)}; '
              f'cells whose replicates fall on both sides of 0.5 (hunting): '
              f'{((c.hunt_min <= 0.5) & (c.hunt_max > 0.5)).sum()}', '']

    fr, rg = [], []
    for (p, s), c in cells.groupby(['p', 's']):
        H, A = c.hunt_mean > 0.5, c.help_mean > 0.5
        rg.append(dict(p=p, s=s, cells=len(c), hunt_and_share=(H & A).mean(), hunt_only=(H & ~A).mean(),
                       share_only=(~H & A).mean(), neither=(~H & ~A).mean()))
        for h, gg in c.groupby('harm'):
            row = dict(p=p, s=s, harm=h)
            for col, nm in [('hunt_mean', 'hunt'), ('help_mean', 'share')]:
                ok = gg.loc[gg[col] > 0.5, 'theta']
                row[f'theta_max_{nm}'] = ok.max() if len(ok) else np.nan
                holes = [t for t in gg.theta if len(ok) and t <= ok.max() and t not in set(ok)]
                row[f'holes_{nm}'] = ';'.join(f'{t:g}' for t in sorted(holes))
            fr.append(row)
    fr, rg = pd.DataFrame(fr), pd.DataFrame(rg)
    fr.to_csv(os.path.join(OUT, 'frontiers.csv'), index=False)
    rg.to_csv(os.path.join(OUT, 'regimes.csv'), index=False)
    L += ['## Share of the grid in each regime (majority = mean over replicates > 0.5)', '',
          '| p | s | hunt and share | hunt only | share only | neither |', '|---|---|---|---|---|---|']
    for r in rg.sort_values(['s', 'p'], ascending=[False, True]).itertuples():
        L.append(f'| {r.p:g} | {r.s:g} | {r.hunt_and_share:.2f} | {r.hunt_only:.2f} | {r.share_only:.2f} | {r.neither:.2f} |')
    for nm, lab in [('hunt', 'hunting'), ('share', 'sharing')]:
        t = fr.pivot_table(index='harm', columns=['s', 'p'], values=f'theta_max_{nm}', aggfunc='first')
        t = t[sorted(t.columns, key=lambda k: (-k[0], k[1]))]
        L += ['', f'## Largest theta with majority {lab} (blank = none)', '',
              '| harm | ' + ' | '.join(f's={s:g}, p={p:g}' for s, p in t.columns) + ' |',
              '|---|' + '---|' * t.shape[1]]
        for h, r in t.iterrows():
            L.append(f'| {h:g} | ' + ' | '.join('' if np.isnan(x) else f'{x:g}' for x in r.values) + ' |')
    L.append('')

    # p = 0, s = 0.3 against EXP-014 (same social payoffs, different seeds)
    a0 = cells[(cells.p == 0) & (cells.s == 0.3)]
    exp014 = os.path.join(paths.NETLOGO, f"{paths.EXPERIMENTS['EXP-014']}.csv")
    if len(a0) and os.path.exists(exp014):
        e = read_table(exp014)
        em = e.groupby(['theta', 'harm'])[['hunt', 'help']].mean().reset_index()
        j = a0.merge(em, on=['theta', 'harm'], how='inner')
        L += ['## p = 0, s = 0.3 against EXP-014 (no hunting premium; same social payoffs, different seeds)', '',
              f'Common cells: {len(j)}. Mean |difference|: hunting {np.abs(j.hunt_mean - j.hunt).mean():.3f}, '
              f'helping {np.abs(j.help_mean - j.help).mean():.3f}. Hunting is expected to drift (large replicate '
              f'spread), so differences in hunting are not a failure by themselves; sharing should agree.', '']
    else:
        L += ['EXP-014 table not found: check skipped.', '']
    open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    print(f'\nWritten to {OUT}')


if __name__ == '__main__':
    main()
