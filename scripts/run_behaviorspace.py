"""Run BehaviorSpace experiments of model/kawesqar_v02.nlogo headless and write their tables to results/netlogo/.

Every experiment of the article is stored in the model with its random seeds (setup-seeded S + run number), so
the tables written here reproduce, row by row, the runs reported in the article (Appendix B, Table B1).

Usage:
  python scripts/run_behaviorspace.py --list                          # experiments stored in the model
  python scripts/run_behaviorspace.py EXP-012_direct-sweep_net-on-off # one experiment
  python scripts/run_behaviorspace.py EXP-029                         # every experiment whose name starts so
  python scripts/run_behaviorspace.py article                         # all experiments used in the article
Options:
  --netlogo DIR   NetLogo installation (default: $NETLOGO_HOME, else the newest NetLogo found in the usual places)
  --threads N     parallel runs (default: number of CPUs)
  --xmx SIZE      Java heap (default 4g)
  --force         run again even if the output table exists (it is overwritten)
  --model FILE    another model file (default: model/kawesqar_v02.nlogo)

Output: results/netlogo/<experiment>.csv (BehaviorSpace table format), or $KAWESQAR_RESULTS/netlogo/.
Requires NetLogo 6.4 or later (verified with NetLogo 7.0.4). Same seed, same results: NetLogo 6.4.0 and 7.0.4
give identical runs.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402

SEARCH = ['/Applications/NetLogo*', os.path.expanduser('~/NetLogo*'), os.path.expanduser('~/Applications/NetLogo*'),
          '/opt/NetLogo*', '/opt/netlogo*', '/usr/local/NetLogo*', 'C:/Program Files/NetLogo*']


def model_experiments(model):
    text = open(model, encoding='utf-8').read()
    return re.findall(r'<experiment name="([^"]+)"', text)


def find_netlogo(home=None):
    home = home or os.environ.get('NETLOGO_HOME')
    if not home:
        cands = sorted(c for pat in SEARCH for c in glob.glob(pat) if os.path.isdir(c))
        if not cands:
            sys.exit('NetLogo not found: pass --netlogo DIR or set NETLOGO_HOME')
        home = cands[-1]
    jars = [j for j in glob.glob(os.path.join(home, '**', 'netlogo-*.jar'), recursive=True)
            if re.match(r'netlogo-\d', os.path.basename(j))]
    if not jars:
        sys.exit(f'No netlogo-<version>.jar under {home}')
    jar = sorted(jars)[-1]
    javas = [os.path.join(home, 'runtime', 'Contents', 'Home', 'bin', 'java'),
             os.path.join(home, 'runtime', 'bin', 'java'), os.path.join(home, 'runtime', 'bin', 'java.exe')]
    if os.environ.get('JAVA_HOME'):
        javas.append(os.path.join(os.environ['JAVA_HOME'], 'bin', 'java'))
    javas.append('java')
    java = next((j for j in javas if works(j)), None)
    if java is None:
        sys.exit('No working Java found (NetLogo bundles one; otherwise install Java 17 or set JAVA_HOME)')
    return home, java, jar


def works(java):
    """True if this Java executable runs on this machine (a bundled runtime may be for another platform)."""
    try:
        return subprocess.run([java, '-version'], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def run(model, experiment, out, home, java, jar, threads, xmx):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = out + '.part'
    cmd = [java, f'-Xmx{xmx}', '-Djava.awt.headless=true', '-Dfile.encoding=UTF-8',
           f'-Dnetlogo.extensions.dir={os.path.join(home, "extensions")}',
           '-cp', os.path.join(os.path.dirname(jar), '*'), 'org.nlogo.headless.Main',
           '--model', model, '--experiment', experiment, '--table', tmp, '--threads', str(threads)]
    print(f'[{time.strftime("%H:%M:%S")}] {experiment} -> {out}', flush=True)
    t0 = time.time()
    r = subprocess.run(cmd)
    if r.returncode != 0 or not os.path.exists(tmp):
        sys.exit(f'NetLogo failed on {experiment} (exit {r.returncode})')
    os.replace(tmp, out)
    print(f'[{time.strftime("%H:%M:%S")}] done in {time.time() - t0:.0f} s', flush=True)


def main():
    ap = argparse.ArgumentParser(description='Run BehaviorSpace experiments of model/kawesqar_v02.nlogo headless.')
    ap.add_argument('experiments', nargs='*', help="experiment names or prefixes, or 'article'")
    ap.add_argument('--list', action='store_true', help='list the experiments stored in the model')
    ap.add_argument('--netlogo', default=None)
    ap.add_argument('--threads', type=int, default=os.cpu_count() or 1)
    ap.add_argument('--xmx', default='4g')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--model', default=paths.MODEL)
    a = ap.parse_args()
    available = model_experiments(a.model)
    if a.list or not a.experiments:
        used = set(paths.EXPERIMENTS.values())
        for e in available:
            print(('* ' if e in used else '  ') + e)
        print('\n* = used in the article (python scripts/run_behaviorspace.py article runs them all)')
        return
    todo = []
    for name in a.experiments:
        sel = [e for e in paths.EXPERIMENTS.values()] if name == 'article' else \
              [e for e in available if e == name or e.startswith(name)]
        if not sel:
            sys.exit(f'No experiment matches {name!r}; see --list')
        todo += [e for e in sel if e not in todo]
    home, java, jar = find_netlogo(a.netlogo)
    print(f'NetLogo: {home} ({os.path.basename(jar)}); model: {a.model}; threads: {a.threads}')
    for e in todo:
        out = os.path.join(paths.NETLOGO, f'{e}.csv')
        if os.path.exists(out) and not a.force:
            print(f'{out} exists: skipped (use --force to run it again)')
            continue
        run(a.model, e, out, home, java, jar, a.threads, a.xmx)


if __name__ == '__main__':
    main()
