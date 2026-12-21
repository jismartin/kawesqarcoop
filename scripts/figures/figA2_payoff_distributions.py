"""Figure A2: per-tick distributions of resources and of the social payoff (Appendix A, ODD).

No simulation data: the figure follows from the model code (procedures truncated-normal, get-resources and
get-social-capital of model/kawesqar_v02.nlogo, unchanged from the published model). truncated-normal [mu] draws
random-normal mu 0.1 and sets values outside [0, 1] to the nearest bound, so there is a point mass at 0 and at 1:
a censored (not truncated) normal distribution. Means: low 0.2, medium 0.5, high 0.8. Resources: low (0.2) for
unharmed agents; high (0.8) for unharmed hunters if the hunt succeeds; 0 for harmed agents. Social payoff
(published model): high (0.8) hunting and helping; medium (0.5) one of the two; low (0.2) neither.

Usage:  python figA2_payoff_distributions.py
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

from style import apply_style, save, panel_label, CMAP_PROPENSITY, INK, PAGE_WIDTH

SD = 0.1
TONE = {'Low': CMAP_PROPENSITY(0.38), 'Medium': CMAP_PROPENSITY(0.66), 'High': CMAP_PROPENSITY(0.95)}
LINESTYLE = {'Low': '-', 'Medium': '--', 'High': '-'}


def curve(ax, mu, label, level):
    x = np.linspace(0, 1, 801)
    ax.plot(x, norm.pdf(x, mu, SD), color=TONE[level], lw=2, ls=LINESTYLE[level], label=label)
    for edge, mass in ((0, norm.cdf(0, mu, SD)), (1, norm.sf(1, mu, SD))):
        if mass > 1e-3:
            ax.vlines(edge, 0, 4.4 * mass / 0.0228 * 0.5, color=TONE[level], lw=2)
            ax.plot(edge, 4.4 * mass / 0.0228 * 0.5, 'o', color=TONE[level], ms=5)


def main():
    apply_style()
    fig, axs = plt.subplots(1, 2, figsize=(PAGE_WIDTH, 2.7), sharey=True, gridspec_kw={'wspace': 0.1})
    ax = axs[0]
    curve(ax, 0.2, 'Low: unharmed, no successful hunt (mean 0.2)', 'Low')
    curve(ax, 0.8, 'High: successful, unharmed hunter (mean 0.8)', 'High')
    ax.plot([0], [0], marker='D', color=INK, ms=6, ls='none', clip_on=False, zorder=5,
            label='Harmed: 0 (point mass)')
    ax.set_title('Resources', pad=6); ax.set_xlabel('Value per tick'); ax.set_ylabel('Density')
    ax.legend(loc='upper center', fontsize=8, bbox_to_anchor=(0.55, 1.0), numpoints=1)
    panel_label(ax, 'a')
    ax = axs[1]
    curve(ax, 0.2, 'Low: neither hunts nor helps (0.2)', 'Low')
    curve(ax, 0.5, 'Medium: hunts or helps (0.5)', 'Medium')
    curve(ax, 0.8, 'High: hunts and helps (0.8)', 'High')
    ax.set_title('Social payoff', pad=6); ax.set_xlabel('Value per tick')
    ax.legend(loc='upper center', fontsize=8, bbox_to_anchor=(0.5, 1.0))
    panel_label(ax, 'b', x=-0.03)
    for a in axs:
        a.set_xlim(-0.03, 1.03); a.set_ylim(0, 5.6); a.set_xticks(np.arange(0, 1.01, 0.2))
    notes = (f'Normal(mu, {SD}) censored to [0, 1] (mass at 0 with mu = 0.2: {norm.cdf(0, 0.2, SD):.4f}; at 1 with '
             f'mu = 0.8: {norm.sf(1, 0.8, SD):.4f}). Point masses are drawn as stems (height not on the density '
             'scale); their probability (0.023) is given in the caption.')
    save(fig, 'FigA2_payoff_distributions', notes)


if __name__ == '__main__':
    main()
