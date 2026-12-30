"""Local checks. Additional runtime exercises require explicit selection."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / 'experiments'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def content():
    for md in ROOT.rglob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)', md.read_text(encoding='utf8')):
            if link.startswith(('https://', 'http://', '#')):
                continue
            target = (md.parent / link.split('#')[0]).resolve()
            require(target.is_relative_to(ROOT) and target.exists(), f'{md.name}: broken link {link}')
    skills = list((ROOT / 'skills').glob('*/SKILL.md'))
    require(skills, 'missing skills')
    for path in skills:
        lines = path.read_text(encoding='utf8').splitlines()
        require(len(lines) > 4 and lines[0] == lines[3] == '---'
                and lines[1] == 'name: ' + path.parent.name
                and lines[2].startswith('description: ') and lines[2][13:].strip(),
                f'check skill metadata: {path.parent.name}')
    pairs = EXAMPLES / 'decision-pairs'
    key = (pairs / 'KEY.md').read_text(encoding='utf8')
    entries = re.findall(r'^## (\d{2}) and (\d{2}) ', key, re.M)
    ids = [n for pair in entries for n in pair]
    require(len(ids) == len(set(ids)) == 14, 'expected seven disjoint pairs')
    require({p.stem for p in (pairs/'cases').glob('*.md')} == set(ids), 'case list differs')
    with (pairs/'scores.csv').open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    require(sorted(r['case_id'] for r in rows) == sorted('case-'+n for n in ids), 'worksheet IDs')
    for pair in entries:
        a, b = [(pairs/'cases'/f'{n}.md').read_text(encoding='utf8').splitlines() for n in pair]
        require(len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1,
                f'{pair}: expected one changed line')
    for name in ('boundary', 'held'):
        require(len(trace(name)) == 4, f'{name}: expected four records')
    print(f'Local links, {len(skills)} skill headers, {len(entries)} pairs, worksheet and trace shapes passed.', flush=True)


def trace(name):
    path = EXAMPLES / 'stop-and-continuation' / (name+'.jsonl')
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def pi(modules):
    modules = modules.resolve(strict=True)
    for name in ('boundary', 'held'):
        script = EXAMPLES / 'stop-and-continuation' / (name+'.mjs')
        out = subprocess.check_output(['node', '--permission', f'--allow-fs-read={modules}',
                                      f'--allow-fs-read={script}', script, modules/'@earendil-works'],
                                     cwd=script.parent, timeout=30)
        require([json.loads(line) for line in out.splitlines()] == trace(name), name+' trace changed')
        print(name + ': all four observations reproduced')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dotfiles', action='store_true')
    parser.add_argument('--pi-modules', type=Path)
    args = parser.parse_args()
    content()
    if args.dotfiles:
        subprocess.run([sys.executable, '-I', EXAMPLES/'dotfiles-under-contention/replay.py'],
                       check=True, timeout=120)
    if args.pi_modules:
        pi(args.pi_modules)
