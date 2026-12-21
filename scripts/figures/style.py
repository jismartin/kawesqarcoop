"""Common style and helpers for the figures of the article.

Usage in any figure script:

    from style import apply_style, save, panel_label, PALETTE, CMAP_PROPENSITY
    apply_style()
    fig, ax = plt.subplots(...)
    ...
    save(fig, 'Fig2_theta_harm_maps')

Conventions:
- Text of at least 9-10 pt at final size; figures 7 in (about 17.8 cm) wide.
- Quantities in [0, 1] (propensities): one sequential single-hue colour map, light to dark, identical in every
  figure (CMAP_PROPENSITY with vmin=0, vmax=1). Its lightness is strictly monotonic with normal vision and with
  simulated deuteranopia, protanopia and tritanopia, so it also reads in grey.
- Behavioural regimes (HH / HL / LL): three colours in a fixed order (PALETTE), checked for colour-vision
  deficiency in every pair, always combined with different markers (MARKER).
- Signed contributions (EBM): diverging red-grey-blue map with 0 in grey and symmetric limits; blue = higher
  propensity, as in the simulation maps.
- No smoothing: simulation maps are drawn cell by cell and boundaries follow cell edges (threshold_edges); the
  only smoothing in the article is that of the EBM surrogate model.
- Output: SVG (editable text) and PNG at 300 dpi, in the folder given by paths.FIGURES.
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402

# Figure widths (inches)
PAGE_WIDTH = 7.0
COLUMN_WIDTH = 3.4

# Text and neutral elements
INK = '#191919'          # main text
INK_2 = '#555555'        # secondary text, axes
LINE_GREY = '#8a8a8a'

# Behavioural regimes. Fixed order; do not reassign.
PALETTE = {
    'HH': '#257de0',     # blue: high hunting, high helping
    'HL': '#f47230',     # orange: high hunting, low helping
    'LL': '#00b894',     # teal: low hunting, low helping
}
MARKER = {'HH': 'o', 'HL': 's', 'LL': '^'}   # secondary encoding (not colour alone)
COLOR_INTERMEDIATE = '#7a7a7a'

# Sequential single-hue map for propensities in [0, 1] (bluish white -> very dark blue)
CMAP_PROPENSITY = LinearSegmentedColormap.from_list(
    'propensity', ['#f4f8fd', '#c6dbf3', '#8fb8e8', '#4f8fd6', '#1f66b8', '#0d3f7a', '#06244a'])

# Diverging map for signed contributions (EBM): red (negative) - neutral grey (0) - blue (positive).
# Always use symmetric limits (vmin = -vmax).
CMAP_CONTRIBUTION = LinearSegmentedColormap.from_list(
    'contribution', ['#76141a', '#d8403f', '#f2a79c', '#efefef', '#a6c6ec', '#3f82d4', '#0d3f7a'])
# Sequential map for the fraction of harmed agents (a different quantity: a different hue, violet)
CMAP_HARM = LinearSegmentedColormap.from_list(
    'harm', ['#f6f4fb', '#d9d1f2', '#b3a4e6', '#8a72d6', '#6a4ce2', '#4a2fa8', '#2a1766'])
COLOR_POSITIVE = '#a6c6ec'   # light fill of positive contributions
COLOR_NEGATIVE = '#f2a79c'   # light fill of negative contributions

# Common axis labels
LABEL = {
    'theta': r'$\theta$ (weight of material resources)',
    'harm': 'Probability of harm',
    'hunt': 'Propensity to hunt',
    'help': 'Propensity to help',
    'contrib': 'Contribution to predicted\npropensity',
}


def apply_style():
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans', 'DejaVu Sans'],
        'font.size': 10,
        'axes.titlesize': 11,
        'axes.labelsize': 10,
        'xtick.labelsize': 9,
        'ytick.labelsize': 9,
        'legend.fontsize': 9,
        'legend.frameon': False,
        'axes.edgecolor': INK_2,
        'axes.labelcolor': INK,
        'axes.linewidth': 0.8,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'xtick.color': INK_2,
        'ytick.color': INK_2,
        'xtick.major.width': 0.8,
        'ytick.major.width': 0.8,
        'xtick.major.size': 3,
        'ytick.major.size': 3,
        'text.color': INK,
        'lines.linewidth': 1.5,
        'figure.dpi': 100,
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.03,
        'svg.fonttype': 'none',      # editable text in the SVG
        'svg.hashsalt': 'kawesqar',  # reproducible SVG ids
        'pdf.fonttype': 42,
        'mathtext.default': 'regular',
    })


def panel_label(ax, letter, x=-0.02, y=1.02):
    """Bold panel letter, top left, outside the axes: (a), (b)..."""
    ax.text(x, y, f'({letter})', transform=ax.transAxes, fontsize=11, fontweight='bold',
            ha='right', va='bottom', color=INK)


def save(fig, name, notes=''):
    """Write <name>.svg and <name>.png to paths.FIGURES (overwriting them) and print the notes."""
    os.makedirs(paths.FIGURES, exist_ok=True)
    base = os.path.join(paths.FIGURES, name)
    fig.savefig(base + '.svg', metadata={'Date': None})
    fig.savefig(base + '.png')
    plt.close(fig)
    print('Saved:', base + '.svg/.png')
    if notes:
        print(notes)
    return base


def threshold_edges(ax, z, bx, by, threshold, valid=None, **kw):
    """Draw the boundary z = threshold along cell edges (as a staircase), without interpolation or smoothing.

    z: array (ny, nx) with rows = y axis; bx, by: cell edges (nx + 1, ny + 1).
    valid: optional boolean array; only edges between two valid cells are drawn.
    Returns the LineCollection (accepts path_effects, linestyle, etc. in **kw).
    """
    import numpy as np
    from matplotlib.collections import LineCollection
    z = np.asarray(z, dtype=float)
    ok = ~np.isnan(z) if valid is None else (np.asarray(valid, bool) & ~np.isnan(z))
    above = z >= threshold
    horiz, vert = {}, {}
    ny, nx = z.shape
    for i in range(ny):                      # vertical edges (between columns j and j+1)
        for j in range(nx - 1):
            if ok[i, j] and ok[i, j + 1] and above[i, j] != above[i, j + 1]:
                vert.setdefault(bx[j + 1], []).append((by[i], by[i + 1]))
    for i in range(ny - 1):                  # horizontal edges (between rows i and i+1)
        for j in range(nx):
            if ok[i, j] and ok[i + 1, j] and above[i, j] != above[i + 1, j]:
                horiz.setdefault(by[i + 1], []).append((bx[j], bx[j + 1]))

    def join(pieces):                        # join contiguous pieces so that the line is not broken
        pieces = sorted(pieces)
        out = [list(pieces[0])]
        for a, b in pieces[1:]:
            if abs(a - out[-1][1]) < 1e-9:
                out[-1][1] = b
            else:
                out.append([a, b])
        return out

    segs = [[(a, y), (b, y)] for y, t in horiz.items() for a, b in join(t)]
    segs += [[(x, a), (x, b)] for x, t in vert.items() for a, b in join(t)]
    kw.setdefault('capstyle', 'projecting')
    lc = LineCollection(segs, **kw)
    ax.add_collection(lc)
    return lc


# ---------------------------------------------------------------------------------------------------------------
# NetLogo grids (BehaviorSpace): reading, regime of each cell and regime maps
# ---------------------------------------------------------------------------------------------------------------
REGIME_ORDER = ['HH', 'HL', 'LH', 'LL']
# Same names as in the text and in Figure 4 (regime of each cell by majority, propensity > 0.5)
REGIME_LABEL = {'HH': 'HH: high hunting, high helping', 'HL': 'HL: high hunting, low helping',
                'LH': 'LH: low hunting, high helping', 'LL': 'LL: low hunting, low helping'}
HATCH_LH = '////'   # "helping only": no colour of its own (no 4th colour passes the CVD check), hatched


def read_behaviorspace(path):
    """Read a BehaviorSpace table and normalise names: theta, harm, hunt, help, disabled, succ, net, ..."""
    import pandas as pd
    d = pd.read_csv(path, skiprows=6)
    d = d.rename(columns={'whaling-harm-prob': 'harm', 'mean-last hist-hunt': 'hunt', 'mean-last hist-help': 'help',
                          'mean-last hist-disabled': 'disabled', 'mean-last hist-success-prob': 'succ',
                          'safety-net?': 'net', 'hunt-social-premium?': 'premium', 'social-gap': 'gap',
                          'hunt-premium': 'p', 'sharing-sanction': 's', 'mu-logistic-whaling-success': 'mu',
                          'mutation-prob': 'm', 'n-people': 'N'})
    for c in ('net', 'premium', 'egalitarian?'):
        if c in d:
            d[c] = d[c].astype(str).str.lower() == 'true'
    for c in ('theta', 'harm'):
        d[c] = d[c].round(4)
    return d


def regime(hunt, help_):
    """Regime by majority (threshold 0.5)."""
    import numpy as np
    hunt, help_ = np.asarray(hunt), np.asarray(help_)
    return np.where(hunt > 0.5, np.where(help_ > 0.5, 'HH', 'HL'), np.where(help_ > 0.5, 'LH', 'LL'))


def regime_cells(d, keys=()):
    """Mean per cell (keys + theta, harm), regime of the mean, and whether replicates disagree on the regime."""
    d = d.copy()
    d['regime_rep'] = regime(d['hunt'], d['help'])
    g = d.groupby(list(keys) + ['theta', 'harm'])
    c = g.agg(hunt=('hunt', 'mean'), help=('help', 'mean'), n=('hunt', 'size'),
              n_reg=('regime_rep', 'nunique')).reset_index()
    if 'succ' in d:
        c['succ'] = g['succ'].mean().values
    c['regime'] = regime(c['hunt'], c['help'])
    c['split'] = c['n_reg'] > 1
    return c


def regime_map(ax, c, step, mark=True, dot_size=7):
    """Draw the theta x harm regime map of one condition (DataFrame from regime_cells, filtered)."""
    import numpy as np
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Rectangle
    th = np.round(np.arange(0, 1 + 1e-9, step), 4)
    edges = np.concatenate([th - step / 2, [th[-1] + step / 2]])
    code = {'HH': 0, 'HL': 1, 'LL': 2, 'LH': 3}
    z = (c.assign(k=c['regime'].map(code))
          .pivot(index='harm', columns='theta', values='k').reindex(index=th, columns=th).values)
    cmap = ListedColormap([PALETTE['HH'], PALETTE['HL'], PALETTE['LL'], 'white'])
    ax.pcolormesh(edges, edges, z, cmap=cmap, vmin=-0.5, vmax=3.5, shading='flat', rasterized=True,
                  edgecolor='white', linewidth=0.15)
    for _, r in c[c['regime'] == 'LH'].iterrows():
        ax.add_patch(Rectangle((r['theta'] - step / 2, r['harm'] - step / 2), step, step, facecolor='white',
                               edgecolor=INK_2, hatch=HATCH_LH, linewidth=0, zorder=2))
    if mark:
        dd = c[c['split']]
        ax.scatter(dd['theta'], dd['harm'], s=dot_size, facecolor='white', edgecolor=INK, linewidth=0.6, zorder=5)
    ax.set_xlim(edges[0], edges[-1]); ax.set_ylim(edges[0], edges[-1])
    ax.set_aspect('equal')
    for s in ('top', 'right'):
        ax.spines[s].set_visible(True)
    return edges


def regime_legend(include_lh=True, include_split=True, extra=()):
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    h = [Patch(facecolor=PALETTE['HH'], label=REGIME_LABEL['HH']),
         Patch(facecolor=PALETTE['HL'], label=REGIME_LABEL['HL']),
         Patch(facecolor=PALETTE['LL'], label=REGIME_LABEL['LL'])]
    if include_lh:
        h.append(Patch(facecolor='white', edgecolor=INK_2, hatch=HATCH_LH, label=REGIME_LABEL['LH']))
    if include_split:
        h.append(Line2D([], [], ls='none', marker='o', ms=4, mfc='white', mec=INK, mew=0.6,
                        label='Replicates in different regimes'))
    return h + list(extra)
