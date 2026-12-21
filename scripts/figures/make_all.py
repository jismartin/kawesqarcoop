"""Make every figure of the revised article (written to figures/revision/, or $KAWESQAR_FIGURES).

Run ebm_fit.py first (Figures 3 and D2 need its output). Figures whose inputs are missing are skipped with a message.
Figure A1 needs graphviz (the `dot` command).

Usage:  python make_all.py
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ['fig2_theta_harm_maps.py', 'fig3_ebm_terms.py', 'fig4_regimes.py', 'figA2_payoff_distributions.py',
           'figB1_replicate_dispersion.py', 'figC_paths.py', 'figD_importance.py', 'figE1_robustness.py',
           'figE2_harm_incidence.py', 'figF_social_payoffs.py']


def main():
    failed = []
    for s in SCRIPTS:
        print(f'=== {s}', flush=True)
        if subprocess.run([sys.executable, os.path.join(HERE, s)], cwd=HERE).returncode != 0:
            failed.append(s)
    print('=== figA1_flowchart.dot', flush=True)
    if shutil.which('dot'):
        os.makedirs(paths.FIGURES, exist_ok=True)
        dot = os.path.join(HERE, 'figA1_flowchart.dot')
        out = os.path.join(paths.FIGURES, 'FigA1_flowchart')
        ok = subprocess.run(['dot', '-Tpng', '-Gdpi=300', dot, '-o', out + '.png']).returncode == 0
        ok &= subprocess.run(['dot', '-Tsvg', dot, '-o', out + '.svg']).returncode == 0
        print('Saved:', out + '.svg/.png') if ok else failed.append('figA1_flowchart.dot')
    else:
        print('graphviz (dot) not found: Figure A1 skipped')
    print('\nFailed or skipped (missing inputs):', ', '.join(failed) if failed else 'none')


if __name__ == '__main__':
    main()
