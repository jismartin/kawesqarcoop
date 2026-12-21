"""Appendix C.2: paths to the behavioural regimes from three initial populations (EXP-029), and Table C1.

Reads the BehaviorSpace tables of the 15 experiments EXP-029_paths_<IC>-<SETTING> (one per file) and writes, in
results/analysis/paths_to_regimes/:
  runs.csv          one row per run: final values, regime, convergence ticks
  regimes.csv       regime counts by setting x initial population, with 95% Wilson intervals
  switching.csv     per run: switches of helping and share of time in each regime (ticks 1,000-50,000)
  vs_EXP013.csv     final means with random start against the focal points of EXP-013 (if available)
  TableC1.csv/.md   Table C1 of the article
  summary.md        summary tables and tests quoted in Appendix C

Initial populations: R = random propensities (as in the LHS runs), C1 = everybody hunts and helps (both
propensities = 1), C0 = nobody hunts or helps (both = 0).
Settings: HH, HL, LL (well inside each regime), FR (boundary between HH and LL) and L569 (parameters of LHS
experiment 569: theta = 0.325, harm = 0.325, mu = 0.0095, m = 0.090, N = 168).

Definitions
  final value  = in-model mean of the last 1,000 ticks (metrics 'mean-last hist-*'), read on the last row
                 (tick 50,000).
  regime       = HH if hunt > 0.5 and help > 0.5; HL if hunt > 0.5 only; LL if neither;
                 'help only' if help > 0.5 only.
  t_stab       = first recorded tick after which hunting and helping stay within 0.1 of their final values.
  t_commit     = first recorded tick after which the run's regime label (same 0.5 thresholds, applied tick by
                 tick) no longer differs from its final regime.
  switches     = crossings of helping between > 0.7 and < 0.3 (with hysteresis); with recording every 100 ticks
                 this is a lower bound.
Recording: every tick for ticks < 1,000, then every 100 ticks.

Usage:
  python paths_to_regimes.py [--lhs569 PATH/result_table_exp_569.csv]
--lhs569: optional per-replicate output of LHS experiment 569 (raw LHS output, not in the repository), used to
compare the random-start split with the 30 original replicates.
"""
import argparse
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402

TOL = 0.1
HORIZON = 50000
CONF_ORDER = ['HH', 'HL', 'LL', 'FR', 'L569']
IC_ORDER = ['R', 'C1', 'C0']
IC_LABEL = {'R': 'random start', 'C1': 'all hunt and help', 'C0': 'nobody hunts or helps'}
SETTING_SHORT = {'HH': 'HH setting', 'HL': 'HL setting', 'LL': 'LL setting', 'FR': 'Boundary setting',
                 'L569': 'LHS exp. 569'}
REGIMES = ['HH', 'HL', 'LL', 'help only']
OUT = os.path.join(paths.ANALYSIS, 'paths_to_regimes')


def read_paths(path, ic, conf, columns=None):
    """Read one EXP-029 table; columns renamed to run, tick, hunt, help, disabled, ml_hunt, ml_help, ..."""
    with open(path, encoding='utf-8') as f:
        head = [next(f) for _ in range(12)]
    hdr = next(i for i, line in enumerate(head) if line.startswith('"[run number]"'))
    df = pd.read_csv(path, skiprows=hdr, usecols=columns)
    df = df.rename(columns={'[run number]': 'run', '[step]': 'tick',
                            'mean [whale-hunt] of people': 'hunt', 'mean [help-others] of people': 'help',
                            'average-disabled': 'disabled', 'whaling-harm-prob': 'harm',
                            'mean-last hist-hunt': 'ml_hunt', 'mean-last hist-help': 'ml_help',
                            'mean-last hist-disabled': 'ml_disabled'})
    df['ic'], df['conf'] = ic, conf
    return df


def read_all(columns=None):
    frames = [read_paths(paths.netlogo_table(f'EXP-029 {ic}-{conf}'), ic, conf, columns)
              for ic in IC_ORDER for conf in CONF_ORDER]
    return pd.concat(frames, ignore_index=True)


def regime(h, a):
    if h > 0.5 and a > 0.5:
        return 'HH'
    if h > 0.5:
        return 'HL'
    if a > 0.5:
        return 'help only'
    return 'LL'


def first_tick_after_last(mask, ticks):
    """First recorded tick after the last True in mask (ticks[0] if never True, NaN if the last one is True)."""
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return int(ticks[0])
    k = idx[-1] + 1
    return int(ticks[k]) if k < len(ticks) else np.nan


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def perm_chi2(labels, groups, n_perm=20000, seed=1):
    """Permutation p-value of the chi-square statistic for independence (r x c table)."""
    labels = np.asarray(labels); groups = np.asarray(groups)
    if len(set(labels)) < 2:
        return np.nan

    def chi(lab):
        t = pd.crosstab(groups, lab).to_numpy().astype(float)
        e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum()
        return ((t - e) ** 2 / e).sum()
    obs = chi(labels); rng = np.random.default_rng(seed)
    cnt = sum(chi(rng.permutation(labels)) >= obs - 1e-12 for _ in range(n_perm))
    return (cnt + 1) / (n_perm + 1)


def summarise_runs(df):
    rows = []
    for (conf, ic, run), g in df.groupby(['conf', 'ic', 'run']):
        g = g.sort_values('tick'); last = g.iloc[-1]
        fh, fa, fd = last['ml_hunt'], last['ml_help'], last['ml_disabled']
        reg = regime(fh, fa); t = g['tick'].to_numpy()
        dev = np.maximum((g['hunt'] - fh).abs(), (g['help'] - fa).abs()).to_numpy()
        lab = np.array([regime(h, a) for h, a in zip(g['hunt'], g['help'])])
        rows.append(dict(conf=conf, ic=ic, run=int(run), seed=int(g['run-seed'].iloc[-1]),
                         theta=last['theta'], harm=last['harm'], n_people=int(last['n-people']),
                         hunt_final=fh, help_final=fa, disabled_final=fd, harm_x_hunt=last['harm'] * fh,
                         regime=reg, t_stab=first_tick_after_last(dev > TOL, t),
                         t_commit=first_tick_after_last(lab != reg, t), max_tick=int(t.max()), n_rows=len(g)))
    return pd.DataFrame(rows)


def regime_table(res):
    rows = []
    for conf in CONF_ORDER:
        for ic in IC_ORDER:
            r = res[(res.conf == conf) & (res.ic == ic)]
            if r.empty:
                continue
            row = dict(conf=conf, ic=ic, n=len(r))
            for reg in REGIMES:
                k = int((r.regime == reg).sum()); lo, hi = wilson(k, len(r))
                row[reg] = k; row[f'{reg}_ci95'] = f'{lo:.2f}-{hi:.2f}'
            rows.append(row)
    return pd.DataFrame(rows)


def count_switches(s, lo=0.3, hi=0.7):
    """Crossings between the 'high' (> hi) and 'low' (< lo) states, with hysteresis."""
    state, n = None, 0
    for v in s:
        new = 'H' if v > hi else ('L' if v < lo else state)
        if state is not None and new != state:
            n += 1
        state = new
    return n


def switching_table(df, t0=1000):
    rows = []
    for (conf, ic, run), g in df[df.tick >= t0].groupby(['conf', 'ic', 'run']):
        hh = (g.hunt > 0.5) & (g.help > 0.5)
        hl = (g.hunt > 0.5) & (g.help <= 0.5)
        rows.append(dict(conf=conf, ic=ic, run=int(run), switches_help=count_switches(g.help),
                         switches_hunt=count_switches(g.hunt), frac_HH=hh.mean(), frac_HL=hl.mean(),
                         frac_LL=((g.hunt <= 0.5) & (g.help <= 0.5)).mean()))
    return pd.DataFrame(rows)


def vs_exp013(res, path):
    f = pd.read_csv(path, skiprows=6)
    f = f[f['safety-net?'].astype(str).str.lower() == 'true']
    out = []
    for conf in ['HH', 'HL', 'LL', 'FR']:
        r = res[res.conf == conf]
        if r.empty:
            continue
        th, hm = r.theta.iloc[0], r.harm.iloc[0]
        e = f[np.isclose(f.theta, th) & np.isclose(f['whaling-harm-prob'], hm)]
        eh, ea = e['mean-last hist-hunt'].to_numpy(), e['mean-last hist-help'].to_numpy()
        ereg = pd.Series([regime(h, a) for h, a in zip(eh, ea)]).value_counts().to_dict()
        for ic in IC_ORDER:
            q = r[r.ic == ic]
            if q.empty:
                continue
            out.append(dict(conf=conf, ic=ic, theta=th, harm=hm, n_exp029=len(q), n_exp013=len(e),
                            hunt_exp029=q.hunt_final.mean(), hunt_exp013=eh.mean(),
                            help_exp029=q.help_final.mean(), help_exp013=ea.mean(),
                            p_mw_hunt=stats.mannwhitneyu(q.hunt_final, eh).pvalue,
                            p_mw_help=stats.mannwhitneyu(q.help_final, ea).pvalue,
                            regimes_exp029=dict(q.regime.value_counts()), regimes_exp013=ereg))
    return pd.DataFrame(out)


def fmt_counts(d):
    return ', '.join(f'{k} {v}' for k, v in d.items() if v)


def med_max(s):
    s = s.dropna()
    return '—' if s.empty else f'{s.median():,.0f} ({s.max():,.0f})'


def table_c1(res, sw):
    rows = []
    for conf in CONF_ORDER:
        for ic in IC_ORDER:
            r = res[(res.conf == conf) & (res.ic == ic)]; s = sw[(sw.conf == conf) & (sw.ic == ic)]
            if r.empty:
                continue
            cnt = r.regime.value_counts()
            switching = conf in ('LL', 'FR')
            rows.append({'Setting': SETTING_SHORT[conf], 'Initial population': IC_LABEL[ic], 'Runs': len(r),
                         'Final regime HH / HL / LL': f"{cnt.get('HH', 0)} / {cnt.get('HL', 0)} / {cnt.get('LL', 0)}",
                         'Regime fixed by tick, median (max)': 'n.a.' if switching else med_max(r.t_commit),
                         'Within 0.1 of final by tick, median (max)':
                             'n.a.' if switching or conf == 'L569' else med_max(r.t_stab),
                         'Time in HH / HL / LL, % (ticks 1,000-50,000)':
                             f'{100 * s.frac_HH.mean():.0f} / {100 * s.frac_HL.mean():.0f} / {100 * s.frac_LL.mean():.0f}',
                         'Switches per run, median (max)': f'{s.switches_help.median():.0f} ({s.switches_help.max()})'})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, 'TableC1.csv'), index=False)
    md = ['| ' + ' | '.join(t.columns) + ' |', '|' + '---|' * len(t.columns)]
    md += ['| ' + ' | '.join(str(v) for v in row) + ' |' for row in t.itertuples(index=False)]
    open(os.path.join(OUT, 'TableC1.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    return t


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--lhs569', default=None, help='raw LHS output results/tables/result_table_exp_569.csv')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    df = read_all()

    res = summarise_runs(df)
    res.to_csv(os.path.join(OUT, 'runs.csv'), index=False)
    reg = regime_table(res)
    reg.to_csv(os.path.join(OUT, 'regimes.csv'), index=False)

    out = ['# Paths to the regimes (EXP-029): summary', '',
           f'Runs: {len(res)} · last recorded tick: {res.max_tick.min()}-{res.max_tick.max()} · '
           f'rows per run: {res.n_rows.min()}-{res.n_rows.max()}.',
           'Final value = in-model mean of the last 1,000 ticks (`mean-last hist-*`). '
           f't_stab = first tick after which hunting and helping stay within {TOL} of their final value; '
           't_commit = first tick after which the regime label (0.5 thresholds) no longer changes. '
           'In LL and FR fluctuations exceed 0.1 until the end, so t_stab is not interpretable there.', '',
           '| setting | initial population | n | final hunting (min-max) | final helping (min-max) | regimes | '
           't_stab median (max) | t_commit median (max) | harmed per tick | harm x hunting |',
           '|---|---|---|---|---|---|---|---|---|---|']
    for conf in CONF_ORDER:
        for ic in IC_ORDER:
            r = res[(res.conf == conf) & (res.ic == ic)]
            if r.empty:
                continue
            out.append(f'| {conf} | {IC_LABEL[ic]} | {len(r)} | {r.hunt_final.mean():.2f} ({r.hunt_final.min():.2f}-'
                       f'{r.hunt_final.max():.2f}) | {r.help_final.mean():.2f} ({r.help_final.min():.2f}-'
                       f'{r.help_final.max():.2f}) | {fmt_counts(r.regime.value_counts().to_dict())} | '
                       f'{r.t_stab.median():.0f} ({r.t_stab.max():.0f}) | {r.t_commit.median():.0f} '
                       f'({r.t_commit.max():.0f}) | {r.disabled_final.mean():.3f} | {r.harm_x_hunt.mean():.3f} |')

    out += ['', '## Does the final regime depend on the initial population?', '',
            'Regime counts by initial population, with the 95% Wilson interval of the fraction in HH; p = permutation '
            'test (chi-square statistic, 20,000 permutations) of independence between initial population and regime.',
            '', '| setting | random start | all hunt and help | nobody hunts or helps | p |', '|---|---|---|---|---|']
    for conf in CONF_ORDER:
        r = res[res.conf == conf]
        if r.empty:
            continue
        cells = []
        for ic in IC_ORDER:
            q = reg[(reg.conf == conf) & (reg.ic == ic)]
            if q.empty:
                cells.append('—'); continue
            q = q.iloc[0]
            cells.append(fmt_counts({k: q[k] for k in REGIMES}) + f" (HH: {q['HH_ci95']})")
        p = perm_chi2(r.regime, r.ic)
        out.append(f'| {conf} | ' + ' | '.join(cells) + f" | {'—' if np.isnan(p) else f'{p:.3g}'} |")

    sw = switching_table(df)
    sw.to_csv(os.path.join(OUT, 'switching.csv'), index=False)
    out += ['', '## Time in each regime and switches (ticks 1,000-50,000, recorded every 100 ticks)', '',
            'Switches = crossings of helping between > 0.7 and < 0.3 (hysteresis; a lower bound). '
            'Time = share of recorded ticks in each regime.', '',
            '| setting | initial population | runs with a switch | switches per run, median (max) | time in HH | '
            'time in HL | time in LL |', '|---|---|---|---|---|---|---|']
    for conf in CONF_ORDER:
        for ic in IC_ORDER:
            q = sw[(sw.conf == conf) & (sw.ic == ic)]
            if q.empty:
                continue
            out.append(f'| {conf} | {IC_LABEL[ic]} | {(q.switches_help > 0).sum()} of {len(q)} | '
                       f'{q.switches_help.median():.0f} ({q.switches_help.max()}) | {q.frac_HH.mean():.2f} | '
                       f'{q.frac_HL.mean():.2f} | {q.frac_LL.mean():.2f} |')
    fr = df[(df.conf == 'FR') & (df.tick >= 1000)].copy()
    fr['HH'] = (fr.hunt > 0.5) & (fr.help > 0.5)
    fr['win'] = pd.cut(fr.tick, [999, 10000, 25000, 40000, HORIZON + 1],
                       labels=['1k-10k', '10k-25k', '25k-40k', '40k-50k'])
    tab = fr.groupby(['ic', 'win'], observed=True).HH.mean().unstack()
    out += ['', 'Boundary setting: share of time in HH by window (mean over runs).', '',
            '| initial population | ' + ' | '.join(tab.columns) + ' |', '|---|' + '---|' * len(tab.columns)]
    for ic in IC_ORDER:
        if ic in tab.index:
            out.append(f'| {IC_LABEL[ic]} | ' + ' | '.join(f'{v:.2f}' for v in tab.loc[ic]) + ' |')
    q = sw[sw.conf == 'FR']
    w = fr[fr.win == '40k-50k'].groupby(['ic', 'run']).HH.mean().reset_index()
    out.append('')
    out.append(f'Kruskal-Wallis test of the time in HH between initial populations: ticks 1,000-50,000 p = '
               f'{stats.kruskal(*[q[q.ic == ic].frac_HH for ic in IC_ORDER]).pvalue:.2g}; ticks 40,000-50,000 only '
               f'p = {stats.kruskal(*[w[w.ic == ic].HH for ic in IC_ORDER]).pvalue:.2g}.')
    c1 = df[(df.conf == 'FR') & (df.ic == 'C1')]
    ex = c1[c1.help < 0.3].groupby('run').tick.min()
    out.append(f'Start "all hunt and help": {len(ex)} of {c1.run.nunique()} runs leave HH (helping < 0.3) at least '
               f'once; first exit, median {ex.median():.0f} ticks (range {ex.min():.0f}-{ex.max():.0f}).')
    # transitions within 1,000-tick windows in the boundary setting
    win = df[(df.conf == 'FR') & (df.tick >= 1000)].assign(b=lambda z: (z.tick - 1) // 1000)
    full = win.groupby(['ic', 'run', 'b']).help.agg(lambda s: count_switches(s) > 0)
    last = win[win.tick > HORIZON - 1000].groupby(['ic', 'run']).help.agg(lambda s: count_switches(s) > 0)
    out.append(f'Boundary setting: 1,000-tick windows (ticks 1,001-50,000) with a full transition of helping: '
               f'{100 * full.mean():.1f}%; runs with a transition in ticks 49,001-50,000: {int(last.sum())} of '
               f'{len(last)}.')

    exp013 = os.path.join(paths.NETLOGO, f"{paths.EXPERIMENTS['EXP-013']}.csv")
    if os.path.exists(exp013):
        v = vs_exp013(res, exp013)
        v.to_csv(os.path.join(OUT, 'vs_EXP013.csv'), index=False)
        rv = v[v.ic == 'R']
        out += ['', '## Random start against EXP-013 (focal points with redistribution, 20 replicates)', '',
                '| setting | initial population | hunting EXP-029 / EXP-013 | helping EXP-029 / EXP-013 | p MW hunting | '
                'p MW helping | regimes EXP-029 | regimes EXP-013 |', '|---|---|---|---|---|---|---|---|']
        for _, x in v.iterrows():
            out.append(f'| {x.conf} | {IC_LABEL[x.ic]} | {x.hunt_exp029:.2f} / {x.hunt_exp013:.2f} | '
                       f'{x.help_exp029:.2f} / {x.help_exp013:.2f} | {x.p_mw_hunt:.2g} | {x.p_mw_help:.2g} | '
                       f'{fmt_counts(x.regimes_exp029)} | {fmt_counts(x.regimes_exp013)} |')
        out.append(f'Random start: minimum Mann-Whitney p = {min(rv.p_mw_hunt.min(), rv.p_mw_help.min()):.2f}.')
    else:
        out += ['', f'EXP-013 table not found ({exp013}): comparison skipped.']

    if a.lhs569:
        t = pd.read_csv(a.lhs569, skiprows=6, usecols=['[run number]', '[step]', 'average-whale-hunt',
                                                       'average-help-others'])
        t.columns = ['run', 'tick', 'hunt', 'help']
        fin = t[t.tick > HORIZON - 1000].groupby('run')[['hunt', 'help']].mean()
        lreg = pd.Series([regime(h, b) for h, b in zip(fin.hunt, fin.help)]).value_counts().to_dict()
        blk = t.assign(b=(t.tick - 30001) // 1000).groupby(['run', 'b'])[['hunt', 'help']].mean().reset_index()
        blk['reg'] = [regime(h, b) for h, b in zip(blk.hunt, blk.help)]
        n_switch = int((blk.groupby('run').reg.nunique() > 1).sum())
        out += ['', '## LHS experiment 569 (original LHS output, ticks 30,001-50,000)', '',
                f'Regimes (mean of ticks 49,001-50,000): {fmt_counts(lreg)}. '
                f'Replicates that change regime between 1,000-tick blocks: {n_switch} of {fin.shape[0]}.']
        r = res[res.conf == 'L569']
        allr = pd.concat([r[['regime']].assign(src='EXP-029-' + r.ic),
                          pd.DataFrame({'regime': [regime(h, b) for h, b in zip(fin.hunt, fin.help)], 'src': 'LHS'})])
        q = allr[allr.src.isin(['EXP-029-R', 'LHS'])]
        out.append(f'Random start of EXP-029 against the LHS (permutation test): p = {perm_chi2(q.regime, q.src):.3g}.')

    out += ['', '## Check of the fraction harmed', '',
            'The fraction harmed per tick must be close to harm x mean hunting, because each hunter is harmed with '
            'probability whaling-harm-prob (a control, true by construction).',
            f'Ratio harmed / (harm x hunting): median {np.nanmedian(res.disabled_final / res.harm_x_hunt):.3f}, '
            f'range {np.nanmin(res.disabled_final / res.harm_x_hunt):.3f}-'
            f'{np.nanmax(res.disabled_final / res.harm_x_hunt):.3f}.']

    t = table_c1(res, sw)
    out += ['', '## Table C1', ''] + open(os.path.join(OUT, 'TableC1.md'), encoding='utf-8').read().splitlines()
    open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out))
    print(f'\nWritten to {OUT}')


if __name__ == '__main__':
    main()
