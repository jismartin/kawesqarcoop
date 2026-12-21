"""Values quoted in the text of the article, recomputed from the simulation outputs.

For every value the script prints what it computes next to the value as written in the article, and marks the
pair with 'ok' when they agree at the precision of the article. Sections whose inputs are missing are skipped.

Inputs (see scripts/paths.py):
  results/netlogo/EXP-*.csv                     BehaviorSpace tables (scripts/run_behaviorspace.py)
  results/stationary_summary.csv                LHS summaries (notebooks/lhs_analysis_clustering_behaviour.ipynb)
  results/behaviour_clusters_by_experiment.csv
  results/ebm_*.json                            EBM terms (scripts/figures/ebm_fit.py)
Output: results/analysis/reported_values.md (and the same table on screen).

Values that come only from the notebooks (silhouette, ARI and dendrogram heights of Appendix B, stationarity tests
of Appendix C.1) are printed by the notebooks themselves and are not repeated here.

Usage:  python reported_values.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'figures'))
import paths  # noqa: E402
from style import read_behaviorspace, regime_cells  # noqa: E402

ROWS = []


def report(section, what, value, article, ok=None):
    """Record one value. value and article are strings; 'ok' if they are equal (or if ok is True, for values that
    the article gives approximately)."""
    ok = (value == article) if ok is None else ok
    ROWS.append((section, what, value, article, 'ok' if ok else 'CHECK'))


def f2(x):
    return f'{x:.2f}'


def pct(x, nd=0):
    return f'{100 * x:.{nd}f}%'


def rng(a, b, fmt=f2):
    return fmt(a) if fmt(a) == fmt(b) else f'{fmt(a)}–{fmt(b)}'


def on_grid(d, step=0.1):
    k = lambda v: np.isclose(np.round(v / step) * step, v)
    return d[k(d.theta) & k(d.harm)]


def cells(d, keys=()):
    return d.groupby(list(keys) + ['theta', 'harm']).agg(
        hunt=('hunt', 'mean'), help=('help', 'mean'), succ=('succ', 'mean'), disabled=('disabled', 'mean'),
        hunt_min=('hunt', 'min'), hunt_max=('hunt', 'max')).reset_index()


def theta_max(c, harm, var='hunt'):
    g = c[np.isclose(c.harm, harm) & (c[var] > 0.5)]
    return g.theta.max() if len(g) else np.nan


def exists(exp):
    return os.path.exists(os.path.join(paths.NETLOGO, f'{paths.EXPERIMENTS[exp]}.csv'))


# ---------------------------------------------------------------------------------------------------------------
def results_sweep():
    S = 'Results (Fig. 2 and text)'
    d = read_behaviorspace(paths.netlogo_table('EXP-012'))
    c = cells(d, ['net'])
    w, wo = c[c.net], c[~c.net]
    report(S, 'theta = 1: largest harm with majority hunting, with / without redistribution',
           f'{theta1(w):.2f} / {theta1(wo):.2f}', '0.30 / 0.20')
    report(S, 'Without redistribution, harm >= 0.5, theta > 0: maximum propensity to hunt',
           f2(wo[(wo.harm >= 0.5) & (wo.theta > 0)].hunt.max()), '0.08')
    report(S, 'With redistribution: largest theta with majority hunting, harm 0.5-0.6',
           rng(min(theta_max(w, h) for h in (0.5, 0.55, 0.6)), max(theta_max(w, h) for h in (0.5, 0.55, 0.6))),
           '0.55–0.65')
    report(S, 'Share of the grid with majority hunting, with / without redistribution',
           f'{pct((w.hunt > 0.5).mean())} / {pct((wo.hunt > 0.5).mean())}', '71% / 39%')
    report(S, 'Same, counting only cells with expected success >= 0.1',
           f'{pct(((w.hunt > 0.5) & (w.succ >= 0.1)).mean())} / {pct(((wo.hunt > 0.5) & (wo.succ >= 0.1)).mean())}',
           '58% / 38%')
    succ = [w[np.isclose(w.harm, h) & (w.hunt > 0.5)].succ.mean() for h in (0.5, 0.6, 0.7, 0.8)]
    report(S, 'Mean success where most agents hunt, harm 0.5 / 0.6 / 0.7 / 0.8', ' / '.join(f2(s) for s in succ),
           '0.48 / 0.26 / 0.12 / 0.05')
    s70 = w[np.isclose(w.harm, 0.7) & (w.hunt > 0.5)].succ.mean()
    s75 = w[np.isclose(w.harm, 0.75) & (w.hunt > 0.5)].succ.mean()
    report(S, 'Success = 0.1 is crossed between harm 0.70 and 0.75 (article: harm of about 0.72)',
           'yes' if s70 > 0.1 > s75 else 'no', 'yes')
    report(S, 'Largest theta with majority hunting when harm is certain', f2(theta_max(w, 1.0)), '0.35')
    r = d.disabled / (d.harm * d.hunt)
    m = (d.harm * d.hunt > 0.05) & d.net
    report(S, 'Fraction harmed / (harm x hunting): mean (range)',
           f'{r[m].mean():.2f} ({r[m].min():.2f}–{r[m].max():.2f})', '1.00 (0.98–1.02)')
    report(S, 'Fraction harmed per tick stays below 0.45 when harm < 0.5 (with redistribution)',
           'yes' if w[w.harm < 0.5].disabled.max() < 0.45 else 'no', 'yes')
    sel = lambda x: x[(x.harm >= 0.5 - 1e-9) & (x.theta > 1e-9) & (x.theta <= 0.6 + 1e-9)]
    if exists('EXP-014'):
        e = cells(read_behaviorspace(paths.netlogo_table('EXP-014')))
        g = on_grid(c)
        report(S, 'Harm >= 0.5, 0 < theta <= 0.6: hunting without premium (EXP-014) / with premium / without pool',
               f'{f2(sel(e).hunt.mean())} / {f2(sel(g[g.net]).hunt.mean())} / {f2(sel(g[~g.net]).hunt.mean())}',
               '0.43 / 0.83 / 0.03')
    if exists('EXP-013'):
        f = cells(read_behaviorspace(paths.netlogo_table('EXP-013')), ['net'])
        t = f[f.net & np.isclose(f.theta, 0.5)]
        mx, at5 = t[t.harm <= 0.45].help.max(), t[np.isclose(t.harm, 0.5)].help.iloc[0]
        report(S, 'theta = 0.5 (EXP-013): maximum helping with harm <= 0.45; helping at harm 0.5',
               f'{mx:.3f}; {f2(at5)}', 'at or below 0.07; 0.85', ok=(mx <= 0.07 and f2(at5) == '0.85'))
        report(S, 'theta = 0.5 (EXP-013): hunting above 0.94 for harm <= 0.5',
               'yes' if t[t.harm <= 0.5].hunt.min() > 0.94 else 'no', 'yes')
    if exists('EXP-015'):
        e = cells(read_behaviorspace(paths.netlogo_table('EXP-015')), ['net'])
        ew = e[e.net]
        s = [ew[np.isclose(ew.harm, h) & (ew.hunt > 0.5)].succ.mean() for h in (0.6, 0.7, 0.8)]
        report(S, 'Easier hunts (EXP-015), harm 0.6-0.8: success where most hunt',
               f'{100 * min(s):.0f}–{100 * max(s):.0f}%', '35–80%')
        th = [theta_max(ew, h) for h in (0.6, 0.7, 0.8)]
        th0 = [theta_max(e[~e.net], h) for h in (0.6, 0.7, 0.8)]
        report(S, 'Easier hunts, harm 0.6-0.8: largest theta with majority hunting, with / without pool',
               f'{rng(min(th), max(th), lambda v: f"{v:g}")} / {rng(min(th0), max(th0), lambda v: f"{v:g}")}',
               '0.6–0.8 / 0')


def theta1(c):
    g = c[np.isclose(c.theta, 1.0) & (c.hunt > 0.5)]
    return g.harm.max()


# ---------------------------------------------------------------------------------------------------------------
def lhs_values():
    S = 'Results and App. B, D (LHS)'
    try:
        b = pd.read_csv(paths.lhs_table('behaviour_clusters_by_experiment.csv'))
    except FileNotFoundError as e:
        print(f'Skipped (LHS): {e}')
        return
    h, a = b['(mean) average-whale-hunt'], b['(mean) average-help-others']
    n = b.regime.value_counts()
    report(S, 'Regimes HH / HL / LL (number of experiments)', f"{n['HH']} / {n['HL']} / {n['LL']}", '473 / 257 / 270')
    report(S, 'Experiments with helping >= 0.5 and hunting <= 0.25', str(int(((a >= 0.5) & (h <= 0.25)).sum())), '0')
    report(S, 'Largest excess of mean helping over mean hunting', f'{(a - h).max():.3f}', '0.011')
    it = b[b.intermediate]
    ll = it[(it.regime == 'LL') & (it['(mean) average-whale-hunt'] > 0.5)]
    report(S, 'Experiments between regimes; of them in LL with hunting > 0.5 (max. hunting)',
           f"{len(it)}; {len(ll)} ({ll['(mean) average-whale-hunt'].max():.2f})", '26; 16 (0.73)')
    D = b[['D_hunt', 'D_help']].max(axis=1)
    report(S, 'Configurations with D <= 0.5 in both behaviours / with D > 0.5', f'{(D <= 0.5).sum()} / {(D > 0.5).sum()}',
           '963 / 37')
    low = b['mutation-prob'] <= 0.001
    report(S, 'Configurations with mutation probability <= 0.001; all with D <= 0.18',
           f"{low.sum()}; {'yes' if D[low].max() <= 0.18 else 'no'}", '10; yes')
    x = h * (1 - b['whaling-harm-prob'])
    p = 1 / (1 + np.exp(-(x - b['mu-logistic-whaling-success']) / 0.1))
    report(S, 'App. B: estimated success < 0.1 in HH / HL experiments (article: about half / a quarter)',
           f"{pct((p[b.regime == 'HH'] < 0.1).mean())} / {pct((p[b.regime == 'HL'] < 0.1).mean())}", '53% / 26%')
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'figures'))
        from figD_importance import random_forest
        res, _ = random_forest()
        report(S, 'Random forest importance of theta and harm, hunting',
               f"{f2(res['hunt']['theta'])} and {f2(res['hunt']['whaling-harm-prob'])}", '0.52 and 0.38')
        report(S, 'Random forest importance of theta and harm, helping',
               f"{f2(res['help']['theta'])} and {f2(res['help']['whaling-harm-prob'])}", '0.76 and 0.20')
    except FileNotFoundError as e:
        print(f'Skipped (random forest): {e}')
    ebm = {}
    for k in ('whale_hunt', 'help_others'):
        pth = os.path.join(paths.RESULTS, f'ebm_{k}.json')
        if os.path.exists(pth):
            ebm[k] = json.load(open(pth, encoding='utf-8'))
    if len(ebm) == 2:
        report(S, 'EBM intercepts, hunting / helping',
               f"{f2(ebm['whale_hunt']['intercept'])} / {f2(ebm['help_others']['intercept'])}", '0.74 / 0.50')
        imp = ebm['help_others']['importances']
        report(S, 'App. D: EBM importance for helping, harm x theta interaction / main effect of harm',
               f"{imp['whaling-harm-prob & theta']:.3f} / {imp['whaling-harm-prob']:.3f}", '0.108 / 0.110')
        ranks = [sorted(e['importances'], key=lambda t: -e['importances'][t]).index('whaling-harm-prob & theta') + 1
                 for e in ebm.values()]
        report(S, 'App. D: rank of the harm x theta interaction, hunting / helping', f'{ranks[0]} / {ranks[1]}', '3 / 3')
    else:
        print('Skipped (EBM): run scripts/figures/ebm_fit.py first.')


# ---------------------------------------------------------------------------------------------------------------
def appendix_c():
    S = 'App. C.2 (EXP-029)'
    try:
        from paths_to_regimes import read_all, summarise_runs, switching_table, perm_chi2, count_switches
        df = read_all()
    except FileNotFoundError as e:
        print(f'Skipped (App. C): {e}')
        return
    res = summarise_runs(df)
    sw = switching_table(df)
    q = lambda c, ic=None: res[(res.conf == c) & ((res.ic == ic) if ic else True)]
    report(S, 'Regime label fixed by tick (max.), HH / HL settings',
           f"{q('HH').t_commit.max():,.0f} / {q('HL').t_commit.max():,.0f}", '38 / 120')
    st = res[res.conf.isin(['HH', 'HL'])].groupby(['conf', 'ic']).t_stab.median()
    report(S, 'Within 0.1 of final values: median by setting and start below 1,000 ticks',
           'yes' if st.max() < 1000 else 'no', 'yes')
    report(S, 'Slowest case (HL setting, nobody hunts or helps): within 0.1 of final by tick (max.)',
           f"{q('HL', 'C0').t_stab.max():,.0f}", '15,900')
    ll = df[(df.conf == 'LL') & (df.tick >= 1000)]
    report(S, 'LL setting: mean hunting and helping over ticks 1,000-50,000 (all runs)',
           f'{ll.hunt.mean():.2f} and {ll.help.mean():.2f}', 'around 0.13',
           ok=abs(ll.hunt.mean() - 0.13) < 0.015 and abs(ll.help.mean() - 0.13) < 0.015)
    lls = sw[sw.conf == 'LL'].groupby('ic').switches_help.median() / 2
    report(S, 'LL setting: bursts per run (median switches / 2, by initial population)',
           f'{lls.min():g}–{lls.max():g}', 'about four to six', ok=lls.min() >= 4 and lls.max() <= 6)
    report(S, 'LL setting: share of time with helping > 0.7', pct((ll.help > 0.7).mean()), '1%')
    ho = df[(df.hunt <= 0.5) & (df.help > 0.5) & (df.conf != 'LL')]
    report(S, 'Last tick in the "only help" quadrant outside the LL setting (article: none after tick 220)',
           'yes' if ho.tick.max() < 220 else 'no', 'yes')
    l5 = q('L569')
    split = l5[l5.ic.isin(['R', 'C0'])]
    report(S, 'LHS exp. 569: regime fixed by tick, median of the starts that split (max. of all runs)',
           f'{split.t_commit.median():.0f} ({l5.t_commit.max():,.0f})', '18 (1,200)')
    c = lambda ic: f"{(q('L569', ic).regime == 'HH').sum()} and {(q('L569', ic).regime == 'HL').sum()}"
    report(S, 'LHS exp. 569: HH and HL runs, random / nobody hunts or helps', f"{c('R')}; {c('C0')}",
           '9 and 21; 11 and 19')
    report(S, 'LHS exp. 569: all-cooperative start, runs in HH', str((q('L569', 'C1').regime == 'HH').sum()), '30')
    p = perm_chi2(l5.regime, l5.ic)
    report(S, 'LHS exp. 569: permutation test, initial population vs regime', 'p < 0.001' if p < 0.001 else f'p = {p:.3f}',
           'p < 0.001')
    f = sw[sw.conf == 'FR']
    report(S, 'Boundary setting: runs that cross between helping > 0.7 and < 0.3', f'{(f.switches_help > 0).sum()} of {len(f)}',
           '72 of 90')
    fr = df[(df.conf == 'FR') & (df.tick >= 1000)]
    m = fr.help >= 0.3
    report(S, 'Boundary setting: recorded ticks with helping >= 0.3 and hunting <= 0.5',
           f'{((fr.hunt <= 0.5) & m).sum()} of {m.sum():,}', '3 of 28,835')
    t = f.groupby('ic').frac_HH.mean()
    report(S, 'Boundary setting: time in HH, all hunt and help / random / nobody',
           f"{pct(t['C1'])} / {pct(t['R'])} / {pct(t['C0'])}", '81% / 56% / 42%')
    kw = stats.kruskal(*[f[f.ic == ic].frac_HH for ic in ['R', 'C1', 'C0']]).pvalue
    report(S, 'Boundary setting: Kruskal-Wallis, time in HH', 'p < 0.001' if kw < 0.001 else f'p = {kw:.3f}', 'p < 0.001')
    fr = fr.assign(HH=(fr.hunt > 0.5) & (fr.help > 0.5))
    w = fr[fr.tick > 40000].groupby(['ic', 'run']).HH.mean().reset_index()
    kw2 = stats.kruskal(*[w[w.ic == ic].HH for ic in ['R', 'C1', 'C0']]).pvalue
    report(S, 'Boundary setting: Kruskal-Wallis, last 10,000 ticks', f'p = {kw2:.3f}', 'p = 0.053')
    pf = perm_chi2(q('FR').regime, q('FR').ic)
    report(S, 'Boundary setting: regime at tick 50,000 vs initial population (permutation)', f'p = {pf:.2f}', 'p = 0.15')
    win = df[(df.conf == 'FR') & (df.tick >= 1000)].assign(b=lambda z: (z.tick - 1) // 1000)
    full = win.groupby(['ic', 'run', 'b']).help.agg(lambda s: count_switches(s) > 0)
    last = win[win.tick > 49000].groupby(['ic', 'run']).help.agg(lambda s: count_switches(s) > 0)
    report(S, 'Boundary setting: 1,000-tick windows with a full transition of helping; runs with one in 49,001-50,000',
           f'{pct(full.mean(), 1)}; {int(last.sum())} of {len(last)}', '2.6%; 2 of 90')
    if exists('EXP-013'):
        from paths_to_regimes import vs_exp013
        v = vs_exp013(res, paths.netlogo_table('EXP-013'))
        v = v[v.ic == 'R']
        report(S, 'Random start against 20 independent runs (EXP-013): minimum Mann-Whitney p',
               f'p ≥ {min(v.p_mw_hunt.min(), v.p_mw_help.min()):.2f}', 'p ≥ 0.13')


# ---------------------------------------------------------------------------------------------------------------
def appendix_e():
    S = 'App. E'
    if not all(exists(e) for e in ('EXP-012', 'EXP-015', 'EXP-016', 'EXP-017')):
        print('Skipped (App. E): missing EXP-012, 015, 016 or 017.')
        return
    shares, none = [], True
    for exp in ('EXP-012', 'EXP-015', 'EXP-016', 'EXP-017'):
        c = on_grid(cells(read_behaviorspace(paths.netlogo_table(exp)), ['net']))
        shares.append(f"{pct((c[c.net].hunt > 0.5).mean(), 1)} / {pct((c[~c.net].hunt > 0.5).mean(), 1)}")
        x = c[~c.net & (c.harm >= 0.5) & (c.theta > 0)]
        none &= not (x.hunt > 0.5).any()
    report(S, 'Majority hunting with / without redistribution: baseline (0.1 grid), mu = 0.25, mu = 0.75, m = 0.05',
           '; '.join(shares), '71.1% / 41.3%; 78.5% / 48.8%; 67.8% / 38.0%; 72.7% / 41.3%')
    report(S, 'No cell with harm >= 0.5 and theta > 0 sustains hunting without redistribution, in every setting',
           'yes' if none else 'no', 'yes')
    e = cells(read_behaviorspace(paths.netlogo_table('EXP-015')), ['net'])
    ew = e[e.net]
    s = [ew[np.isclose(ew.harm, h) & (ew.hunt > 0.5)].succ.mean() for h in (0.6, 0.7, 0.8)]
    report(S, 'Easier hunts: expected success at harm 0.6 / 0.7 / 0.8', ' / '.join(f2(v) for v in s), '0.80 / 0.61 / 0.35')
    report(S, 'Easier hunts: largest theta with majority hunting, with pool, harm 0.6 / 0.7 / 0.8',
           ' / '.join(f'{theta_max(ew, h):g}' for h in (0.6, 0.7, 0.8)), '0.8 / 0.7 / 0.6')
    d = read_behaviorspace(paths.netlogo_table('EXP-012'))
    exp_ = d.harm * d.hunt
    m = (exp_ > 0.05) & d.net
    r = d.disabled[m] / exp_[m]
    report(S, 'Observed / expected fraction harmed: runs with redistribution and expected > 0.05; mean (range)',
           f'{m.sum()}; {r.mean():.3f} ({r.min():.3f}–{r.max():.3f})', '918; 1.000 (0.982–1.016)')
    w = d[d.net].groupby(['harm', 'theta']).disabled.mean()
    report(S, 'Fraction harmed with redistribution: range (median) over the cells',
           f'{w.min():.0f}–{w.max():.2f} ({w.median():.2f})', '0–0.99 (0.22)')


# ---------------------------------------------------------------------------------------------------------------
def appendix_f():
    S = 'App. F and Results'
    if exists('EXP-028'):
        c = regime_cells(read_behaviorspace(paths.netlogo_table('EXP-028')), ['p', 's'])
        sh = lambda p, s, r: (c[np.isclose(c.p, p) & np.isclose(c.s, s)].regime == r).mean()
        report(S, 'Egalitarian, p = 0, s = 0.3: majority sharing without majority hunting', pct(sh(0, 0.3, 'LH')), '32%')
        report(S, 'Egalitarian, p = 0.05: majority hunting and sharing for s = 0.3 / 0.2 / 0.1 / 0',
               ' / '.join(pct(sh(0.05, s, 'HH')) for s in (0.3, 0.2, 0.1, 0)), '57% / 42% / 30% / 13%')
        if exists('EXP-012'):
            g = on_grid(regime_cells(read_behaviorspace(paths.netlogo_table('EXP-012')).query('net')))
            report(S, 'Published specification on the same 0.1 grid (EXP-012): hunting and helping',
                   pct((g.regime == 'HH').mean()), '45%')
        out = []
        for s in (0.3, 0.2, 0.1, 0):
            cc = c[np.isclose(c.p, 0.05) & np.isclose(c.s, s)]
            t = [theta_max(cc, h, 'help') for h in (0.5, 0.6, 0.7, 0.8)]
            t = [0 if np.isnan(v) else v for v in t]
            out.append(rng(min(t), max(t), lambda v: f'{v:g}'))
        report(S, 'Egalitarian, p = 0.05, harm 0.5-0.8: largest theta with majority sharing, s = 0.3 / 0.2 / 0.1 / 0',
               ' / '.join(out), '0.5–0.7 / 0.4–0.5 / 0.2–0.3 / 0–0.1')
        lo = c[c.harm <= 0.2 + 1e-9]
        all_cond = all((lo[np.isclose(lo.p, p) & np.isclose(lo.s, s) & np.isclose(lo.theta, 1)].hunt > 0.5).all()
                       for p in (0, 0.05, 0.1) for s in (0.3, 0.2, 0.1, 0))
        pos = lo[lo.p > 0]
        report(S, 'Harm <= 0.2: majority hunting up to theta = 1 in every condition; with p > 0 at every theta',
               f"{'yes' if all_cond else 'no'}; {'yes' if (pos.hunt > 0.5).all() else 'no'}", 'yes; yes')
    if exists('EXP-025'):
        c = regime_cells(read_behaviorspace(paths.netlogo_table('EXP-025')), ['gap'])
        sh = [(c[np.isclose(c.gap, g)].regime == 'HH').mean() for g in (0.3, 0.2, 0.1, 0.05)]
        report(S, 'Uniform compression: hunting and helping, d = 0.30 / 0.20 / 0.10 / 0.05',
               ' / '.join(pct(v) for v in sh), '44% / 35% / 22% / 14%')
        tm = lambda g: [theta_max(c[np.isclose(c.gap, g)], h) for h in np.round(np.arange(0.5, 0.80001, 0.05), 2)]
        report(S, 'Uniform compression, harm 0.5-0.8: largest theta with majority hunting, d = 0.30 and d = 0.05',
               f'{rng(min(tm(0.3)), max(tm(0.3)))} and {rng(min(tm(0.05)), max(tm(0.05)))}', '0.50–0.65 and 0.15')


def main():
    os.makedirs(paths.ANALYSIS, exist_ok=True)
    sys.path.insert(0, HERE)
    for f in (results_sweep, lhs_values, appendix_c, appendix_e, appendix_f):
        try:
            f()
        except FileNotFoundError as e:
            print(f'Skipped ({f.__name__}): {e}')
    t = pd.DataFrame(ROWS, columns=['Section', 'Value', 'Computed', 'Article', 'Status'])
    md = ['# Values quoted in the article, recomputed', '',
          '| ' + ' | '.join(t.columns) + ' |', '|' + '---|' * len(t.columns)]
    md += ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in t.itertuples(index=False)]
    md += ['', f"{(t.Status == 'ok').sum()} of {len(t)} values agree with the article."]
    out = os.path.join(paths.ANALYSIS, 'reported_values.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    with pd.option_context('display.max_colwidth', 70, 'display.width', 250, 'display.max_rows', 200):
        print(t.to_string(index=False))
    print(f"\n{(t.Status == 'ok').sum()} of {len(t)} values agree with the article. Written to {out}")


if __name__ == '__main__':
    main()
