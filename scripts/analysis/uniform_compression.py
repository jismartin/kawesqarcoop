"""Appendix F: uniform compression of the social payoffs (EXP-025).

The mean social payoffs become 0.5 + d (hunt and help), 0.5 (one of the two) and 0.5 - d (neither), with d = 0.30
in the published model and d = 0.20, 0.10 and 0.05 in the compressed variants (theta x harm grid at steps of 0.05,
3 replicates, redistribution and hunting premium on, N = 200, mu = 0.5, m = 0.01, 50,000 ticks).
Majority behaviour: mean over replicates of the propensity (mean-last hist-*) > 0.5.

Writes, in results/analysis/uniform_compression/:
  cells.csv       one row per gap x theta x harm: means, SD, min and max over replicates
  frontiers.csv   largest theta with majority hunting / helping at each level of harm, per gap
  regimes.csv     share of the grid in each regime, per gap
  summary.md      the same tables, replicate dispersion, success of hunts at high harm and the consistency check
                  of d = 0.30 against EXP-012 (same model, different seeds)

Usage:  python uniform_compression.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402

GAPS = [0.30, 0.20, 0.10, 0.05]
THR = 0.5
RENAME = {'whaling-harm-prob': 'harm', 'social-gap': 'gap', 'mean-last hist-hunt': 'hunt',
          'mean-last hist-help': 'help', 'mean-last hist-disabled': 'disabled',
          'mean-last hist-success-prob': 'p_succ', 'run-seed': 'seed', '[run number]': 'run'}
OUT = os.path.join(paths.ANALYSIS, 'uniform_compression')


def read_bs(path):
    d = pd.read_csv(path, skiprows=6).rename(columns=RENAME)
    for c in ['theta', 'harm'] + (['gap'] if 'gap' in d else []):
        d[c] = d[c].astype(float).round(4)
    return d


def frontier(m, col):
    """Per harm level: largest theta with col > THR, and holes (theta <= theta_max that do not qualify)."""
    out = []
    thetas = np.sort(m.theta.unique())
    for h, g in m.groupby('harm'):
        ok = np.sort(g.loc[g[col] > THR, 'theta'].values)
        if len(ok) == 0:
            out.append((h, np.nan, ''))
            continue
        holes = [t for t in thetas if t <= ok.max() + 1e-9 and not np.any(np.isclose(ok, t))]
        out.append((h, ok.max(), ';'.join(f'{t:.2f}' for t in holes)))
    return out


def regimes(m):
    H, A = m.hunt > THR, m.help > THR
    return dict(hunt_and_help=(H & A).mean(), hunt_only=(H & ~A).mean(), neither=(~H & ~A).mean(),
                help_only=(~H & A).mean())


def border(P):
    """Boolean mask of cells with a 4-neighbour of a different majority class."""
    B = np.zeros_like(P)
    B[1:] |= P[1:] != P[:-1]; B[:-1] |= P[1:] != P[:-1]
    B[:, 1:] |= P[:, 1:] != P[:, :-1]; B[:, :-1] |= P[:, 1:] != P[:, :-1]
    return B


def compare(a, b, keys, L):
    """Cell-mean comparison of two sets of runs on common cells; border = border cell in either set."""
    j = a.merge(b, on=keys, suffixes=('_a', '_b'))
    L.append(f'Common cells: {len(j)}')
    L.append('| variable | mean abs diff | max | interior cells: mean abs diff | border cells: mean abs diff (n) '
             '| cells with different majority class (on border) |')
    L.append('|---|---|---|---|---|---|')
    for col in ['hunt', 'help']:
        Pa = j.pivot(index='harm', columns='theta', values=f'{col}_a')
        Pb = j.pivot(index='harm', columns='theta', values=f'{col}_b')
        D = (Pa - Pb).abs().values
        B = border(Pa.values > THR) | border(Pb.values > THR)
        cls = (Pa.values > THR) != (Pb.values > THR)
        L.append(f'| {col} | {np.nanmean(D):.3f} | {np.nanmax(D):.3f} | {np.nanmean(D[~B]):.3f} | '
                 f'{np.nanmean(D[B]):.3f} ({B.sum()}) | {cls.sum()} ({(cls & B).sum()}) |')
    return j


def main():
    os.makedirs(OUT, exist_ok=True)
    raw = read_bs(paths.netlogo_table('EXP-025'))
    L = ['# Uniform compression of the social payoffs (EXP-025)', '']
    n_exp = 21 * 21 * 4 * 3
    L.append(f'Runs read: {len(raw)} of {n_exp} expected; replicates per cell: '
             f'{raw.groupby(["gap", "theta", "harm"]).size().min()}-{raw.groupby(["gap", "theta", "harm"]).size().max()}; '
             f'seeds {raw.seed.min()}-{raw.seed.max()} (unique: {raw.seed.is_unique}).')
    for c in ['safety-net?', 'hunt-social-premium?', 'fitness-form', 'n-people', 'mu-logistic-whaling-success',
              'mutation-prob', '[step]']:
        L.append(f'- {c}: {sorted(raw[c].astype(str).unique())}')
    M = raw.groupby(['gap', 'theta', 'harm'])[['hunt', 'help', 'disabled', 'p_succ']].mean().reset_index()
    S = raw.groupby(['gap', 'theta', 'harm'])[['hunt', 'help']].agg(['std', 'min', 'max'])
    S.columns = ['_'.join(c) for c in S.columns]
    cells = M.merge(S.reset_index(), on=['gap', 'theta', 'harm'])
    cells.to_csv(os.path.join(OUT, 'cells.csv'), index=False)
    gaps = [g for g in GAPS if g in set(M.gap.round(2))]

    rows = []
    for g in gaps:
        m = M[np.isclose(M.gap, g)]
        for col in ['hunt', 'help']:
            for h, tmax, holes in frontier(m, col):
                rows.append(dict(gap=g, behaviour=col, harm=h, theta_max=tmax, holes=holes))
    fr = pd.DataFrame(rows)
    fr.to_csv(os.path.join(OUT, 'frontiers.csv'), index=False)
    for col, nm in [('hunt', 'hunting'), ('help', 'helping')]:
        t = fr[fr.behaviour == col].pivot(index='harm', columns='gap', values='theta_max')[sorted(gaps, reverse=True)]
        L += ['', f'## Largest theta with majority {nm} (mean of replicates > 0.5)', '',
              '| harm | ' + ' | '.join(f'gap {g:.2f}' for g in t.columns) + ' |', '|---|' + '---|' * len(t.columns)]
        for h, r in t.iterrows():
            L.append(f'| {h:.2f} | ' + ' | '.join('none' if np.isnan(x) else f'{x:.2f}' for x in r.values) + ' |')
        hh = fr[(fr.behaviour == col) & (fr.holes != '')]
        L.append('')
        if len(hh):
            L.append(f'Holes in the {nm} region (theta <= theta_max that do not qualify):')
            for _, r in hh.iterrows():
                L.append(f'- gap {r.gap:.2f}, harm {r.harm:.2f}: theta = {r.holes}')
        else:
            L.append(f'No holes: the {nm} region is [0, theta_max] at every harm level.')

    rg = pd.DataFrame([dict(gap=g, **regimes(M[np.isclose(M.gap, g)])) for g in gaps])
    rg.to_csv(os.path.join(OUT, 'regimes.csv'), index=False)
    L += ['', '## Share of the grid (441 cells) in each regime', '',
          '| gap | hunt and help | hunt only | neither | help only |', '|---|---|---|---|---|']
    for _, r in rg.iterrows():
        L.append(f'| {r.gap:.2f} | {r.hunt_and_help:.3f} | {r.hunt_only:.3f} | {r.neither:.3f} | {r.help_only:.3f} |')

    L += ['', '## Spread between replicates', '',
          '| gap | hunt: mean SD | hunt: cells with replicates on both sides of 0.5 | help: mean SD | help: cells split |',
          '|---|---|---|---|---|']
    for g in gaps:
        c = cells[np.isclose(cells.gap, g)]
        sh = ((c.hunt_min <= THR) & (c.hunt_max > THR)).sum(); sp = ((c.help_min <= THR) & (c.help_max > THR)).sum()
        L.append(f'| {g:.2f} | {c.hunt_std.mean():.3f} | {sh} | {c.help_std.mean():.3f} | {sp} |')

    L += ['', '## Context: success of hunts at harm >= 0.7', '',
          '| gap | p_succ (all cells) | p_succ (cells with hunt > 0.5) | cells with hunt > 0.5 | mean hunt |',
          '|---|---|---|---|---|']
    for g in gaps:
        m = M[np.isclose(M.gap, g) & (M.harm >= 0.7 - 1e-9)]; mh = m[m.hunt > THR]
        L.append(f'| {g:.2f} | {m.p_succ.mean():.3f} | {mh.p_succ.mean() if len(mh) else float("nan"):.3f} | '
                 f'{len(mh)} of {len(m)} | {m.hunt.mean():.3f} |')

    exp012 = os.path.join(paths.NETLOGO, f"{paths.EXPERIMENTS['EXP-012']}.csv")
    if 0.30 in gaps and os.path.exists(exp012):
        d5 = read_bs(exp012)
        d5 = d5[d5['safety-net?'].astype(str).str.lower() == 'true']
        d5m = d5.groupby(['theta', 'harm'])[['hunt', 'help']].mean().reset_index()
        L += ['', '## Consistency: gap 0.30 against EXP-012 (published model with redistribution, other seeds)', '']
        compare(M[np.isclose(M.gap, 0.30)][['theta', 'harm', 'hunt', 'help']], d5m, ['theta', 'harm'], L)
        for nm, m in [('EXP-025 gap 0.30', M[np.isclose(M.gap, 0.30)]), ('EXP-012 with redistribution', d5m)]:
            L.append(f'- {nm}: share of cells with majority hunting {(m.hunt > THR).mean():.3f}, '
                     f'majority helping {(m.help > THR).mean():.3f}')

    txt = '\n'.join(L)
    open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8').write(txt + '\n')
    print(txt)
    print(f'\nWritten to {OUT}')


if __name__ == '__main__':
    main()
